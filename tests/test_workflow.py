import hashlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import download
import download_file
import queries
import try_sources


class Response(io.BytesIO):
    def __init__(self, data, status=200, headers=None):
        super().__init__(data)
        self.status = status
        self.headers = headers or {}

    def geturl(self):
        return "https://example.com/file"


class WorkflowTests(unittest.TestCase):
    def test_folder_and_template(self):
        self.assertEqual(download.safe_folder_name("CON.txt"), "_CON.txt")
        self.assertNotIn("/", download.safe_folder_name("../a/b"))
        command = download.build_command("https://example.com/v", "root", 1080, title="Film")
        self.assertEqual(command[command.index("--paths") + 1], str(Path("root") / "Film"))

    def test_queries_include_requested_sites_and_broad_search(self):
        result = queries.make_queries("Film 2025")
        self.assertIn('site:filmyfly.immo "Film 2025"', result)
        self.assertIn('"Film 2025" video download', result)

    def test_title_checks(self):
        self.assertTrue(try_sources.title_matches("Film 2", "Film 2 full movie"))
        self.assertFalse(try_sources.title_matches("Film 2", "Film 3"))
        self.assertFalse(try_sources.title_matches("Film", "Film trailer"))

    def test_fallback_skips_mismatch_and_verifies_file(self):
        with tempfile.TemporaryDirectory() as temp:
            def fake_run(command, **kwargs):
                manifest = Path(command[command.index("--print-to-file") + 2])
                file = Path(temp) / "Film" / "movie.mkv"
                file.write_bytes(b"video")
                manifest.write_text(str(file), encoding="utf-8")
                return type("Result", (), {"returncode": 0})()

            with patch.object(try_sources, "probe", side_effect=[
                {"title": "Other", "duration": 5000}, {"title": "Film", "duration": 5000}
            ]), patch.object(try_sources.subprocess, "run", side_effect=fake_run):
                result = try_sources.try_sources("Film", ["https://a.test", "https://b.test"],
                                                 temp, min_minutes=60)
            self.assertEqual(result.read_bytes(), b"video")

    def test_direct_resume_and_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            url = "https://example.com/file"
            key = hashlib.sha256(url.encode()).hexdigest()[:12]
            (Path(temp) / ("movie.mkv." + key + ".part")).write_bytes(b"abc")
            response = Response(b"def", 206, {"Content-Range": "bytes 3-5/6", "Content-Length": "3"})
            with patch.object(download_file, "urlopen", return_value=response) as open_url:
                dest = download_file.download_file(url, temp, "movie.mkv", hashlib.sha256(b"abcdef").hexdigest())
            self.assertEqual(dest.read_bytes(), b"abcdef")
            self.assertEqual(open_url.call_args.args[0].get_header("Range"), "bytes=3-")

    def test_direct_rejects_html_and_existing_file(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(download_file, "urlopen", return_value=Response(b"page", headers={"Content-Type": "text/html"})):
                with self.assertRaises(ValueError):
                    download_file.download_file("https://example.com/file", temp, "movie.mkv")
            (Path(temp) / "movie.mkv").write_bytes(b"original")
            with self.assertRaises(FileExistsError):
                download_file.download_file("https://example.com/file", temp, "movie.mkv")


if __name__ == "__main__":
    unittest.main()

