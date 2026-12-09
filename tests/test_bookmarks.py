import json
import os
import tempfile
import unittest
from unittest.mock import patch

from src.bookmarks import AgencyBookmarkStore


class AgencyBookmarkStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.temp_dir.name, "config", "agency-bookmarks.json")
        self.store = AgencyBookmarkStore(self.path)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_load_returns_empty_list_when_file_is_missing(self):
        self.assertEqual(self.store.load(), [])

    def test_save_and_load_filter_excluded_and_duplicate_names(self):
        self.store.save(
            [
                " Northline Studio ",
                "abc",
                "AA",
                "aaa",
                "bb",
                "Test",
                "experiment",
                "northline studio",
                "Atelier Sol",
            ]
        )

        self.assertEqual(
            self.store.load(),
            ["Northline Studio", "Atelier Sol"],
        )

    def test_load_normalizes_existing_bookmark_data(self):
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, "w", encoding="utf-8") as bookmark_file:
            json.dump(
                {
                    "bookmarks": [
                        "Test",
                        "Cedar Works",
                        " cedar works ",
                        "River Studio",
                    ]
                },
                bookmark_file,
            )

        self.assertEqual(
            self.store.load(),
            ["Cedar Works", "River Studio"],
        )

    def test_load_rejects_invalid_bookmark_data(self):
        os.makedirs(os.path.dirname(self.path))
        with open(self.path, "w", encoding="utf-8") as bookmark_file:
            json.dump({"companies": []}, bookmark_file)

        with self.assertRaises(ValueError):
            self.store.load()

    def test_default_path_uses_xdg_config_home(self):
        with patch.dict(os.environ, {"XDG_CONFIG_HOME": self.temp_dir.name}):
            self.assertEqual(
                AgencyBookmarkStore.default_path(),
                os.path.join(
                    self.temp_dir.name,
                    "apdirs",
                    "agency-bookmarks.json",
                ),
            )


if __name__ == "__main__":
    unittest.main()
