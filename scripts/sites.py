"""List installed yt-dlp extractors or inspect one authorized video URL."""

import argparse
import importlib.util
import subprocess
import sys
from urllib.parse import urlsplit


def build_command(url=None):
    command = [sys.executable, "-m", "yt_dlp", "--ignore-config"]
    if url is None:
        return command + ["--extractor-descriptions"]
    parsed = urlsplit(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("URL must be an absolute HTTP or HTTPS URL")
    return command + [
        "--no-playlist", "--simulate", "--print",
        "%(title)s | %(extractor_key)s | %(resolution)s", "--", url,
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--list", action="store_true", help="List installed extractors")
    group.add_argument("--check", metavar="URL", help="Inspect a video without downloading")
    args = parser.parse_args()
    try:
        command = build_command(args.check)
    except ValueError as exc:
        parser.error(str(exc))
    if importlib.util.find_spec("yt_dlp") is None:
        print("Missing yt-dlp. Install it with: python -m pip install -U yt-dlp", file=sys.stderr)
        return 2
    return subprocess.run(command, check=False).returncode


if __name__ == "__main__":
    sys.exit(main())
