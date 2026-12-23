import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location(
    "sites", Path(__file__).resolve().parents[1] / "scripts" / "sites.py"
)
sites = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sites)


class SiteTests(unittest.TestCase):
    def test_list(self):
        self.assertIn("--extractor-descriptions", sites.build_command())

    def test_check_does_not_download(self):
        url = "https://example.com/movie?a=1&b=2"
        command = sites.build_command(url)
        self.assertIn("--simulate", command)
        self.assertEqual(command[-2:], ["--", url])

    def test_invalid_url(self):
        with self.assertRaises(ValueError):
            sites.build_command("file:///movie.mkv")


if __name__ == "__main__":
    unittest.main()
