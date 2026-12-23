"""Download one authorized video using yt-dlp."""

import argparse
import importlib.util
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit


def build_command(url, output, height, selector=None, list_formats=False):
    parsed = urlsplit(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("URL must be an absolute HTTP or HTTPS URL")
    if height < 1:
        raise ValueError("Height must be a positive integer")
    command = [sys.executable, "-m", "yt_dlp", "--no-playlist", "--continue"]
    if list_formats:
        return command + ["--list-formats", "--", url]
    quality = selector or f"bv*[height<=?{height}]+ba/b[height<=?{height}]"
    return command + [
        "--windows-filenames", "--no-overwrites", "--merge-output-format", "mkv",
        "--format", quality, "--paths", str(output),
        "--output", "%(title).180B [%(id)s].%(ext)s", "--", url,
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--output", default="downloads", type=Path)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--format", dest="selector", help="yt-dlp format selector")
    parser.add_argument("--list-formats", action="store_true")
    args = parser.parse_args()
    try:
        command = build_command(args.url, args.output, args.height, args.selector, args.list_formats)
    except ValueError as exc:
        parser.error(str(exc))
    if importlib.util.find_spec("yt_dlp") is None:
        print("Missing yt-dlp. Install it with: python -m pip install -U yt-dlp", file=sys.stderr)
        return 2
    if not args.list_formats:
        args.output.mkdir(parents=True, exist_ok=True)
    return subprocess.run(command, check=False).returncode


if __name__ == "__main__":
    sys.exit(main())

