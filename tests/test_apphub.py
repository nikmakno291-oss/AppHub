import tempfile
import unittest
from pathlib import Path

from main import (APPS, APP_BY_ID, Database, valid_download_url, version_tuple, is_version_newer, APP_VERSION)


class VersionTests(unittest.TestCase):
    def test_release_version_is_1_0_0(self):
        self.assertEqual(APP_VERSION, "1.0.0")

    def test_version_comparison(self):
        self.assertTrue(is_version_newer("1.1.0", "1.0.0"))
        self.assertTrue(is_version_newer("2.0.0", "1.9.9"))
        self.assertFalse(is_version_newer("1.0.0", "1.0.0"))
        self.assertFalse(is_version_newer("0.9.9", "1.0.0"))
        self.assertFalse(is_version_newer("latest", "1.0.0"))

    def test_version_parser(self):
        self.assertEqual(version_tuple("v1.2.3"), (1, 2, 3))
        self.assertIsNone(version_tuple("1.2"))
        self.assertIsNone(version_tuple("one.two.three"))


class CatalogTests(unittest.TestCase):
    def test_catalog_ids_are_unique(self):
        ids = [app["id"] for app in APPS]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), set(APP_BY_ID))

    def test_catalog_links_use_https(self):
        for app in APPS:
            with self.subTest(app=app["name"]):
                self.assertTrue(valid_download_url(app["url"]))

    def test_rejects_non_https_urls(self):
        self.assertFalse(valid_download_url("http://example.com"))
        self.assertFalse(valid_download_url("javascript:alert(1)"))
        self.assertFalse(valid_download_url("not-a-url"))

    def test_favorites_and_history_persist(self):
        with tempfile.TemporaryDirectory() as folder:
            database = Database(Path(folder) / "test.db")
            self.assertTrue(database.toggle_favorite("steam"))
            self.assertIn("steam", database.favorites())
            self.assertFalse(database.toggle_favorite("steam"))
            self.assertNotIn("steam", database.favorites())

            self.assertFalse(database.legacy_install)
            database.set_meta("last_seen_version", "1.0.0")
            self.assertEqual(database.get_meta("last_seen_version"), "1.0.0")

            database.add_history("steam")
            database.add_history("obs")
            self.assertEqual(database.recent_history(), ["obs", "steam"])
            database.clear_history()
            self.assertEqual(database.recent_history(), [])
            database.close()

    def test_existing_legacy_history_database_is_supported(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "legacy.db"
            import sqlite3
            connection = sqlite3.connect(path)
            connection.execute("CREATE TABLE favorites (app_id TEXT PRIMARY KEY)")
            connection.execute(
                "CREATE TABLE history (app_id TEXT, opened_at TEXT DEFAULT CURRENT_TIMESTAMP)"
            )
            connection.execute("INSERT INTO history(app_id) VALUES ('steam')")
            connection.commit()
            connection.close()

            database = Database(path)
            self.assertTrue(database.legacy_install)
            database.add_history("obs")
            self.assertEqual(database.recent_history()[:2], ["obs", "steam"])
            database.close()


if __name__ == "__main__":
    unittest.main()
