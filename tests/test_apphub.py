import tempfile
import unittest
from pathlib import Path

from main import APPS, APP_BY_ID, Database, valid_download_url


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
            connection.execute(
                "CREATE TABLE history (app_id TEXT, opened_at TEXT DEFAULT CURRENT_TIMESTAMP)"
            )
            connection.execute("INSERT INTO history(app_id) VALUES ('steam')")
            connection.commit()
            connection.close()

            database = Database(path)
            database.add_history("obs")
            self.assertEqual(database.recent_history()[:2], ["obs", "steam"])
            database.close()


if __name__ == "__main__":
    unittest.main()
