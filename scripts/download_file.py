"""Save a direct HTTP(S) file to a named folder without running it."""

import argparse
import hashlib
from http.client import HTTPException
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from download import default_root, safe_folder_name


def download_file(url, folder, name, expected_sha256=None, allow_html=False):
    parsed = urlsplit(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("URL must be an absolute HTTP or HTTPS URL")
    if expected_sha256 and not re.fullmatch(r"[a-fA-F0-9]{64}", expected_sha256):
        raise ValueError("SHA-256 must be 64 hexadecimal characters")
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / safe_folder_name(name)
    if dest.exists():
        raise FileExistsError(f"Destination already exists: {dest}")
    key = hashlib.sha256(url.encode()).hexdigest()[:12]
    part = folder / (dest.name + "." + key + ".part")
    offset = part.stat().st_size if part.exists() else 0
    headers = {"Accept-Encoding": "identity"}
    if offset:
        headers["Range"] = f"bytes={offset}-"
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        if urlsplit(response.geturl()).scheme not in ("http", "https"):
            raise ValueError("Redirect did not lead to an HTTP(S) file")
        if not allow_html and "text/html" in response.headers.get("Content-Type", "").lower():
            raise ValueError("Received a web page. Use the direct file URL.")
        status = response.status
        if status == 206:
            match = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+|\*)", response.headers.get("Content-Range", ""))
            if not match or int(match.group(1)) != offset:
                raise ValueError("Unexpected Content-Range")
        elif status == 200:
            offset = 0  # Server ignored the range; restart this URL's partial file.
        else:
            raise ValueError(f"Unexpected HTTP status: {status}")
        length = response.headers.get("Content-Length")
        received = 0
        with part.open("ab" if offset else "wb") as out:
            while chunk := response.read(1024 * 1024):
                out.write(chunk)
                received += len(chunk)
        if length is not None and received != int(length):
            raise OSError("Incomplete transfer; partial file retained")
        if status == 206 and match.group(3) != "*" and part.stat().st_size != int(match.group(3)):
            raise OSError("Incomplete range; partial file retained")
    if expected_sha256:
        digest = hashlib.sha256()
        with part.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest().lower() != expected_sha256.lower():
            raise ValueError("SHA-256 mismatch; partial file retained")
    if dest.exists():
        raise FileExistsError(f"Destination already exists: {dest}")
    part.rename(dest)
    return dest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--title", required=True, help="Folder name")
    parser.add_argument("--name", required=True, help="Filename including extension")
    parser.add_argument("--root", type=Path, help="Default: D:/Movies on Windows")
    parser.add_argument("--sha256", help="Optional expected file hash")
    parser.add_argument("--allow-html", action="store_true")
    args = parser.parse_args()
    try:
        root = args.root or default_root()
        result = download_file(args.url, root / safe_folder_name(args.title),
                               args.name, args.sha256, args.allow_html)
    except (ValueError, OSError, HTTPException) as exc:
        print(f"Download failed: {exc}", file=sys.stderr)
        return 1
    print(f"Saved: {result}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

