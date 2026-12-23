"""Download one video into a movie-named folder using yt-dlp."""

import argparse
import importlib.util
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit


def safe_folder_name(title):
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", title).strip(" .")[:120].rstrip(" .")
    if not name or name in (".", ".."):
        raise ValueError("Movie title must contain a valid folder name")
    if re.match(r"^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)", name, re.I):
        name = "_" + name
    return name


def default_root():
    if os.name != "nt" or not Path("D:/").is_dir():
        raise ValueError("D: drive unavailable. Specify a destination with --output.")
    return Path("D:/Movies")


def build_command(url, output, height, selector=None, list_formats=False, title=None, manifest=None):
    parsed = urlsplit(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("URL must be an absolute HTTP or HTTPS URL")
    if height < 1:
        raise ValueError("Height must be a positive integer")
    command = [sys.executable, "-m", "yt_dlp", "--ignore-config", "--no-playlist", "--continue"]
    if list_formats:
        return command + ["--list-formats", "--", url]
    quality = selector or f"bv*[height<=?{height}]+ba/b[height<=?{height}]"
    root = Path(output)
    if title:
        root = root / safe_folder_name(title)
        template = "%(title).180B [%(id)s].%(ext)s"
    else:
        template = "%(title).120B/%(title).180B [%(id)s].%(ext)s"
    command += [
        "--windows-filenames", "--no-overwrites", "--merge-output-format", "mkv",
        "--format", quality, "--paths", str(root), "--output", template,
    ]
    if manifest:
        command += ["--no-simulate", "--print-to-file", "after_move:filepath", str(manifest)]
    return command + ["--", url]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--output", "--root", type=Path, help="Root folder (default: D:/Movies on Windows)")
    parser.add_argument("--title", help="Movie folder name; defaults to source title")
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--format", dest="selector", help="yt-dlp format selector")
    parser.add_argument("--list-formats", action="store_true")
    args = parser.parse_args()
    try:
        root = args.output or (Path(".") if args.list_formats else default_root())
        command = build_command(args.url, root.resolve(), args.height, args.selector, args.list_formats, args.title)
    except ValueError as exc:
        parser.error(str(exc))
    if importlib.util.find_spec("yt_dlp") is None:
        print("Missing yt-dlp. Install it with: python -m pip install -U yt-dlp", file=sys.stderr)
        return 2
    if not args.list_formats:
        root.mkdir(parents=True, exist_ok=True)
    return subprocess.run(command, check=False).returncode


if __name__ == "__main__":
    sys.exit(main())

