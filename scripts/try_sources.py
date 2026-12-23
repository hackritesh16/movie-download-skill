"""Try a list of authorized video URLs and save the first matching download."""

import argparse
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unicodedata

from download import build_command, default_root, safe_folder_name


def tokens(text):
    normalized = unicodedata.normalize("NFKC", text).casefold()
    return set(re.findall(r"[^\W_]+", normalized))


def title_matches(wanted, found):
    a, b = tokens(wanted), tokens(found or "")
    if (b & {"trailer", "teaser", "review", "explained"}) - a:
        return False
    if not a or not b:
        return False
    numbers = {word for word in a if word.isdigit()}
    return numbers <= b and len(a & b) / len(a) >= 0.8


def read_sources(path):
    seen = set()
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        url = line.strip()
        if url and not url.startswith("#") and url not in seen:
            seen.add(url)
            yield url


def probe(url):
    # Validate the URL with the same rules used for downloads.
    build_command(url, ".", 1080, list_formats=True)
    command = [sys.executable, "-m", "yt_dlp", "--ignore-config", "--no-playlist",
               "--flat-playlist", "--simulate", "--dump-single-json", "--socket-timeout", "20", "--", url]
    result = subprocess.run(command, capture_output=True, text=True, timeout=90, check=True)
    data = json.loads(result.stdout)
    if data.get("_type", "video") != "video" or data.get("is_live"):
        raise ValueError("Source is not a single recorded video")
    return data


def try_sources(title, sources, root, height=1080, max_attempts=8, skip_title_check=False, min_minutes=0):
    folder = Path(root).resolve() / safe_folder_name(title)
    if height < 1 or max_attempts < 1 or min_minutes < 0:
        raise ValueError("Height and max attempts must be positive")
    for index, url in enumerate(sources, 1):
        if index > max_attempts:
            break
        print(f"Checking source {index}...", file=sys.stderr, flush=True)
        try:
            info = probe(url)
            if min_minutes and (info.get("duration") or 0) < min_minutes * 60:
                print("Duration too short or unknown; skipping.", file=sys.stderr)
                continue
            found_title = info.get("title") or ""
            if info.get("release_year"):
                found_title += f" {info['release_year']}"
            if not skip_title_check and not title_matches(title, found_title):
                print("Title did not match; skipping.", file=sys.stderr)
                continue
            folder.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory() as temp:
                manifest = Path(temp) / "finished.txt"
                command = build_command(url, folder.parent, height, title=title, manifest=manifest)
                result = subprocess.run(command, check=False)
                if result.returncode or not manifest.is_file():
                    print("Download failed; trying next source.", file=sys.stderr)
                    continue
                for line in manifest.read_text(encoding="utf-8").splitlines():
                    file = Path(line).resolve()
                    if file.is_relative_to(folder) and file.is_file() and file.stat().st_size:
                        return file
        except (ValueError, OSError, subprocess.SubprocessError) as exc:
            print(f"Source unavailable ({type(exc).__name__}); trying next.", file=sys.stderr)
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--title", required=True, help="Requested movie title")
    parser.add_argument("--sources", required=True, type=Path, help="UTF-8 file, one URL per line")
    parser.add_argument("--root", type=Path, help="Default: D:/Movies on Windows")
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--max-attempts", type=int, default=8)
    parser.add_argument("--min-minutes", type=int, default=0, help="Minimum duration; unknown durations are skipped")
    parser.add_argument("--skip-title-check", action="store_true", help="Only for manually verified titles")
    args = parser.parse_args()
    if importlib.util.find_spec("yt_dlp") is None:
        print("Install yt-dlp: python -m pip install -U yt-dlp", file=sys.stderr)
        return 2
    try:
        root = args.root or default_root()
        file = try_sources(args.title, read_sources(args.sources), root, args.height,
                           args.max_attempts, args.skip_title_check, args.min_minutes)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    except KeyboardInterrupt:
        print("Cancelled.", file=sys.stderr)
        return 130
    if file:
        print(f"Saved: {file}")
        return 0
    print("No matching download completed. Search for more sources.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())

