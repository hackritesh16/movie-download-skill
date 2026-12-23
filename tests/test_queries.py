import importlib.util
from pathlib import Path
import unittest

SPEC = importlib.util.spec_from_file_location(
    "queries", Path(__file__).resolve().parents[1] / "scripts" / "queries.py"
)
queries = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(queries)


class QueryTests(unittest.TestCase):
    def test_source_queries(self):
        result = queries.make_queries("Big Buck Bunny", 2008, "English", 1080)
        self.assertIn('"Big Buck Bunny" 2008 English 1080p official download', result)
        self.assertTrue(any(q.startswith("site:youtube.com ") for q in result))
        self.assertTrue(any(q.startswith("site:commons.wikimedia.org ") for q in result))

    def test_invalid_values(self):
        for args in [(" ",), ("Title", 22), ("Title", None, None, 0)]:
            with self.assertRaises(ValueError):
                queries.make_queries(*args)


if __name__ == "__main__":
    unittest.main()

