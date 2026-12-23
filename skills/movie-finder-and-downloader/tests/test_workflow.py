import io
import json
from email.message import Message
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import download
import search


def box(kind, data):
    return struct.pack(">I4s", len(data) + 8, kind) + data


def video_mp4():
    tkhd = box(b"tkhd", b"\0" * 12 + struct.pack(">II", 320 << 16, 180 << 16))
    hdlr = box(b"hdlr", b"\0" * 8 + b"vide")
    stsd = box(b"stsd", b"\0" * 4 + struct.pack(">I", 1) + box(b"avc1", b"\0" * 78))
    mdia = box(b"mdia", hdlr + box(b"minf", box(b"stbl", stsd)))
    return box(b"ftyp", b"isom\0\0\0\0") + box(b"moov", box(b"trak", tkhd + mdia)) + box(b"mdat", b"data")


class Response(io.BytesIO):
    def __init__(self, data, status=200, **headers):
        super().__init__(data)
        self.status = status
        self.headers = Message()
        for key, value in headers.items():
            self.headers[key.replace("_", "-")] = value


class WorkflowTests(unittest.TestCase):
    def test_movie_and_episode_paths(self):
        self.assertEqual(str(download.library_path("Movies", "Example", 2020)),
                         str(Path("Movies/Example (2020)/Example (2020).mp4")))
        p = download.library_path("Movies", "Episode", 2020, "episode", "Series", 1, 2, "Pilot")
        self.assertEqual(p, Path("Movies/Series (2020)/Season 01/Series - S01E02 - Pilot.mp4"))
        with self.assertRaises(ValueError):
            download.library_path("Movies", "Episode", None, "episode")

    def test_names_and_existing_files(self):
        self.assertEqual(download.safe_name("CON"), "_CON")
        self.assertNotIn("/", download.safe_name("../a/b"))
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "Movie.mp4"
            dest.write_bytes(b"existing")
            final, _, _ = download.candidate_path(dest, "https://example.org/a")
            self.assertEqual(final.name, "Movie (2).mp4")
            self.assertEqual(dest.read_bytes(), b"existing")

    def test_mp4_structure_and_rejection(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sample.part"
            p.write_bytes(video_mp4())
            self.assertEqual(download.inspect_mp4(p)["height"], 180)
            p.write_bytes(b"<html>not a video</html>")
            with self.assertRaises(ValueError):
                download.inspect_mp4(p)

    def test_resume_matching_range(self):
        with tempfile.TemporaryDirectory() as tmp:
            part, meta = Path(tmp) / "file.part", Path(tmp) / "file.part.json"
            url = "https://example.org/video.mp4"
            part.write_bytes(b"abc")
            meta.write_text(json.dumps({"url": url, "etag": '"version1"'}))
            response = Response(b"def", 206, Content_Type="video/mp4",
                                Content_Range="bytes 3-5/6", ETag='"version1"')
            with patch.object(download, "request", return_value=response) as request:
                download.transfer(url, part, meta)
            self.assertEqual(part.read_bytes(), b"abcdef")
            self.assertEqual(request.call_args.args[1]["Range"], "bytes=3-")

    def test_server_ignoring_range_restarts(self):
        with tempfile.TemporaryDirectory() as tmp:
            part, meta = Path(tmp) / "file.part", Path(tmp) / "file.part.json"
            url = "https://example.org/video.mp4"
            part.write_bytes(b"old")
            meta.write_text(json.dumps({"url": url, "etag": '"version1"'}))
            response = Response(b"new video", Content_Type="video/mp4", Content_Length="9")
            with patch.object(download, "request", return_value=response):
                download.transfer(url, part, meta)
            self.assertEqual(part.read_bytes(), b"new video")

    def test_publish_does_not_replace(self):
        with tempfile.TemporaryDirectory() as tmp:
            part, final = Path(tmp) / "part", Path(tmp) / "final"
            part.write_bytes(b"new")
            final.write_bytes(b"old")
            with self.assertRaises(OSError):
                download.publish(part, final)
            self.assertEqual(final.read_bytes(), b"old")

    def test_reject_html_and_incomplete_response(self):
        with tempfile.TemporaryDirectory() as tmp:
            part, meta = Path(tmp) / "file.part", Path(tmp) / "file.part.json"
            with patch.object(download, "request", return_value=Response(b"<html>", Content_Type="text/html")):
                with self.assertRaises(ValueError):
                    download.transfer("https://example.org/a", part, meta)
            with patch.object(download, "request", return_value=Response(b"abc", Content_Type="video/mp4", Content_Length="6")):
                with self.assertRaises(IOError):
                    download.transfer("https://example.org/a", part, meta)

    def test_catalog_ranking(self):
        items = [{"year": "2019", "language": "en", "height": 720},
                 {"year": "2020", "language": "en", "height": 1080}]
        self.assertEqual(search.rank(items, 2020, "en", 1080)[0]["year"], "2020")

    def test_url_requires_https(self):
        for url in ("file:///tmp/file", "http://example.org/a", "https://user:pass@example.org/a"):
            with self.assertRaises(ValueError):
                download.https_url(url)


if __name__ == "__main__":
    unittest.main()
