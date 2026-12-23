import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location(
    "download", Path(__file__).resolve().parents[1] / "scripts" / "download.py"
)
download = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(download)


class CommandTests(unittest.TestCase):
    def test_default_quality_and_url_are_separate_arguments(self):
        url = "https://example.com/video?a=1&b=2"
        command = download.build_command(url, "downloads", 1080)
        self.assertIn("bv*[height<=?1080]+ba/b[height<=?1080]", command)
        self.assertEqual(command[-2:], ["--", url])
        self.assertIn("--no-playlist", command)

    def test_list_formats_does_not_set_output(self):
        command = download.build_command("https://example.com/v", "downloads", 720, list_formats=True)
        self.assertIn("--list-formats", command)
        self.assertNotIn("--output", command)

    def test_custom_selector(self):
        command = download.build_command("https://example.com/v", "downloads", 720, "137+140")
        self.assertEqual(command[command.index("--format") + 1], "137+140")

    def test_invalid_inputs(self):
        for url, height in [("file:///tmp/video", 1080), ("https://example.com", 0)]:
            with self.assertRaises(ValueError):
                download.build_command(url, "downloads", height)


if __name__ == "__main__":
    unittest.main()

