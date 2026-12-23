"""Download a verified, authorized direct video URL into a media library."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid

CONFIG = json.loads((Path(__file__).resolve().parents[1] / "config.json").read_text(encoding="utf-8"))
AGENT = "MovieFinderDownloader/1.0 (authorized media downloader)"


def https_url(value):
    p = urllib.parse.urlsplit(value)
    if p.scheme != "https" or not p.hostname or p.username or p.password:
        raise ValueError("Expected an HTTPS URL without embedded credentials")
    return value


class HTTPSRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        https_url(urllib.parse.urljoin(req.full_url, newurl))
        return super().redirect_request(req, fp, code, msg, headers, newurl)


OPENER = urllib.request.build_opener(HTTPSRedirect())


def request(url, headers=None):
    h = {"User-Agent": AGENT, "Accept-Encoding": "identity"}
    h.update(headers or {})
    return OPENER.open(urllib.request.Request(https_url(url), headers=h),
                       timeout=CONFIG["request_timeout_seconds"])


def safe_name(value):
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", value).strip(" .")
    name = re.sub(r"\s+", " ", name)[:160].rstrip(" .") or "Untitled"
    if re.match(r"^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.|$)", name, re.I):
        name = "_" + name
    return name


def library_path(root, title, year, kind="movie", series=None, season=None, episode=None,
                 episode_title=None, extension="mp4"):
    if kind == "episode":
        if not series or season is None or episode is None or season < 0 or episode < 1:
            raise ValueError("Episodes require a series, nonnegative season and positive episode")
        folder = safe_name(f"{series} ({year})" if year else series)
        label = f"{series} - S{season:02d}E{episode:02d}"
        if episode_title:
            label += f" - {episode_title}"
        return Path(root) / folder / f"Season {season:02d}" / f"{safe_name(label)}.{extension}"
    label = safe_name(f"{title} ({year})" if year else title)
    return Path(root) / label / f"{label}.{extension}"


def candidate_path(path, url):
    """Reuse only a partial belonging to the same URL. Never replace a finished file."""
    for n in range(1, 10000):
        p = path if n == 1 else path.with_name(f"{path.stem} ({n}){path.suffix}")
        part = Path(str(p) + ".part")
        meta = Path(str(part) + ".json")
        if p.exists():
            continue
        if not part.exists() and not meta.exists():
            return p, part, meta
        try:
            if part.is_file() and json.loads(meta.read_text(encoding="utf-8")).get("url") == url:
                return p, part, meta
        except (OSError, ValueError):
            pass
    raise OSError("Could not find an unused filename")


def transfer(url, part, meta):
    previous = {}
    if part.exists() and meta.exists():
        try:
            previous = json.loads(meta.read_text(encoding="utf-8"))
        except ValueError:
            pass
    size = part.stat().st_size if part.exists() else 0
    validator = previous.get("etag") or previous.get("last_modified")
    resume = bool(size and previous.get("url") == url and validator
                  and not validator.startswith("W/"))
    headers = {"Range": f"bytes={size}-", "If-Range": validator} if resume else {}
    try:
        response = request(url, headers)
    except urllib.error.HTTPError as exc:
        if resume and exc.code == 416:
            response = request(url)
            resume = False
        else:
            raise
    with response as r:
        content_type = r.headers.get_content_type()
        if not (content_type.startswith("video/") or content_type == "application/octet-stream"):
            raise ValueError(f"Expected a video response, received {content_type}")
        status = r.status
        total = None
        if status == 206:
            match = re.fullmatch(r"bytes (\d+)-(\d+)/(\d+)", r.headers.get("Content-Range", ""))
            current_validator = r.headers.get("ETag") or r.headers.get("Last-Modified")
            if not resume or not match or int(match[1]) != size or current_validator != validator:
                raise ValueError("Resume response did not match the partial file; retry after removing the partial")
            total = int(match[3])
        elif status == 200:
            resume = False
            size = 0
            if r.headers.get("Content-Length"):
                total = int(r.headers["Content-Length"])
        else:
            raise ValueError(f"Unexpected HTTP status {status}")
        if not resume:
            with part.open("wb"):
                pass
        meta.write_text(json.dumps({"url": url, "etag": r.headers.get("ETag"),
                                    "last_modified": r.headers.get("Last-Modified")}), encoding="utf-8")
        with part.open("ab" if resume else "wb") as f:
            shutil.copyfileobj(r, f, length=1024 * 1024)
        if total is not None and part.stat().st_size != total:
            raise IOError(f"Incomplete transfer: expected {total} bytes, got {part.stat().st_size}")


def boxes(f, start, end):
    pos = start
    while pos < end:
        f.seek(pos)
        header = f.read(8)
        if len(header) != 8:
            raise ValueError("Truncated MP4 box")
        length, kind = struct.unpack(">I4s", header)
        head = 8
        if length == 1:
            raw = f.read(8)
            if len(raw) != 8:
                raise ValueError("Truncated extended MP4 box")
            length = struct.unpack(">Q", raw)[0]
            head = 16
        elif length == 0:
            length = end - pos
        if length < head or pos + length > end:
            raise ValueError("Invalid MP4 box size")
        yield kind, pos + head, pos + length
        pos += length


def children(f, box):
    return list(boxes(f, box[1], box[2]))


def first(items, kind):
    return next((b for b in items if b[0] == kind), None)


def read_at(f, offset, count):
    f.seek(offset)
    return f.read(count)


def inspect_mp4(path):
    """Check MP4 structure and a video track. This does not decode every frame."""
    with path.open("rb") as f:
        top = list(boxes(f, 0, path.stat().st_size))
        if not first(top, b"ftyp") or not any(k == b"mdat" and e > s for k, s, e in top):
            raise ValueError("Missing MP4 file type or media data")
        ftyp = first(top, b"ftyp")
        if read_at(f, ftyp[1], 4) == b"qt  ":
            raise ValueError("QuickTime requires ffprobe and remuxing to MP4")
        moov = first(top, b"moov")
        if not moov:
            raise ValueError("Missing MP4 movie metadata")
        for track in (b for b in children(f, moov) if b[0] == b"trak"):
            parts = children(f, track)
            mdia, tkhd = first(parts, b"mdia"), first(parts, b"tkhd")
            if not mdia or not tkhd:
                continue
            media = children(f, mdia)
            hdlr, minf = first(media, b"hdlr"), first(media, b"minf")
            if not hdlr or read_at(f, hdlr[1] + 8, 4) != b"vide" or not minf:
                continue
            stbl = first(children(f, minf), b"stbl")
            stsd = first(children(f, stbl), b"stsd") if stbl else None
            if not stsd:
                continue
            description = read_at(f, stsd[1], 8)
            if len(description) != 8 or struct.unpack(">I", description[4:8])[0] < 1:
                continue
            entries = list(boxes(f, stsd[1] + 8, stsd[2]))
            if not entries or entries[0][2] - entries[0][1] < 78:
                continue
            raw = read_at(f, tkhd[2] - 8, 8)
            if len(raw) != 8:
                continue
            w, h = struct.unpack(">II", raw)
            if w >> 16 and h >> 16:
                return {"container": "mp4", "width": w >> 16, "height": h >> 16,
                        "validation": "MP4 structure"}
    raise ValueError("No valid MP4 video track found")


def container_type(path, fallback):
    with path.open("rb") as f:
        header = f.read(4096)
    if header[4:8] == b"ftyp":
        return "mov" if header[8:12] == b"qt  " else "mp4"
    if header.startswith(b"\x1aE\xdf\xa3"):
        if b"webm" in header:
            return "webm"
        if b"matroska" in header:
            return "matroska"
    return fallback


def probe(path):
    executable = shutil.which("ffprobe")
    if executable:
        cmd = [executable, "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)]
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        data = json.loads(result.stdout)
        video = next((s for s in data.get("streams", []) if s.get("codec_type") == "video"
                      and not s.get("disposition", {}).get("attached_pic")), None)
        if not video or not video.get("width") or not video.get("height"):
            raise ValueError("No video stream found")
        return {"container": container_type(path, data.get("format", {}).get("format_name")),
                "width": video["width"], "height": video["height"],
                "duration": data.get("format", {}).get("duration"),
                "audio_languages": [s.get("tags", {}).get("language", "unknown")
                                    for s in data["streams"] if s.get("codec_type") == "audio"],
                "subtitle_languages": [s.get("tags", {}).get("language", "unknown")
                                       for s in data["streams"] if s.get("codec_type") == "subtitle"],
                "validation": "ffprobe"}
    return inspect_mp4(path)


def publish(part, final):
    # Both operations refuse to replace an existing destination on their platform.
    if os.name == "nt":
        os.rename(part, final)
    else:
        os.link(part, final)
        part.unlink()


def subtitle(url, final, language):
    suffix = Path(urllib.parse.urlsplit(url).path).suffix.lower()
    if suffix not in (".srt", ".vtt"):
        raise ValueError("Subtitle URL must identify an SRT or VTT file")
    with request(url) as r:
        data = r.read(10 * 1024 * 1024 + 1)
    if len(data) > 10 * 1024 * 1024:
        raise ValueError("Subtitle is too large")
    text = data.decode("utf-8-sig")
    if not (text.lstrip().startswith("WEBVTT") or
            re.search(r"\d{2}:\d{2}:\d{2},\d{3}\s+-->", text)):
        raise ValueError("Response is not a recognized subtitle file")
    path = final.with_name(f"{final.stem}.{safe_name(language)}{suffix}")
    with path.open("xb") as f:
        f.write(data)
    return str(path)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--title", required=True)
    p.add_argument("--year", type=int)
    p.add_argument("--kind", choices=["movie", "episode", "documentary", "video"], default="movie")
    p.add_argument("--series")
    p.add_argument("--season", type=int)
    p.add_argument("--episode", type=int)
    p.add_argument("--episode-title")
    p.add_argument("--url", required=True, help="Authorized direct HTTPS media URL")
    p.add_argument("--source-page", required=True, help="Page establishing download permission")
    p.add_argument("--license", required=True, help="License or permission description")
    p.add_argument("--root", type=Path, default=None)
    p.add_argument("--format", choices=["mp4", "mkv", "webm"], default=CONFIG["default_format"])
    p.add_argument("--max-height", type=int)
    p.add_argument("--subtitle-url")
    p.add_argument("--subtitle-language", default="und")
    a = p.parse_args()
    try:
        https_url(a.url)
        https_url(a.source_page)
        if a.subtitle_url:
            https_url(a.subtitle_url)
        if a.max_height is not None and a.max_height < 1:
            raise ValueError("Maximum height must be positive")
        root = a.root or (Path(CONFIG["windows_root"]) if os.name == "nt" else Path(CONFIG["other_root"]))
        dest = library_path(root, a.title, a.year, a.kind, a.series, a.season,
                            a.episode, a.episode_title, a.format)
        dest.parent.mkdir(parents=True, exist_ok=True)
        final, part, meta = candidate_path(dest, a.url)
        transfer(a.url, part, meta)
        info = probe(part)
        if a.max_height and info["height"] > a.max_height:
            raise ValueError(f"Video height {info['height']} exceeds requested maximum")
        container = str(info["container"] or "")
        matches = container == {"mp4": "mp4", "mkv": "matroska", "webm": "webm"}[a.format]
        ready = part
        if not matches:
            ffmpeg = shutil.which("ffmpeg")
            if not ffmpeg:
                raise ValueError("Container differs; ffmpeg is required to remux")
            ready = part.with_name(part.name + "." + uuid.uuid4().hex + "." + a.format)
            cmd = [ffmpeg, "-nostdin", "-v", "error", "-n", "-i", str(part),
                   "-map", "0:v:0", "-map", "0:a?", "-map", "0:s?", "-c", "copy"]
            if a.format == "mp4":
                cmd += ["-c:s", "mov_text"]
            subprocess.run(cmd + [str(ready)], check=True)
            info = probe(ready)
        publish(ready, final)
        if ready != part:
            part.unlink()
        meta.unlink(missing_ok=True)
        report = {"path": str(final.resolve()), "bytes": final.stat().st_size,
                  "source_page": a.source_page, "media_url": a.url, "license": a.license,
                  "media": info}
        if a.subtitle_url:
            try:
                report["subtitle"] = subtitle(a.subtitle_url, final, a.subtitle_language)
            except (OSError, ValueError, UnicodeError) as exc:
                report["subtitle_warning"] = str(exc)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0
    except (OSError, ValueError, subprocess.SubprocessError, KeyError) as exc:
        print(f"Download failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
