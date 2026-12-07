import unittest

from apphub_backend import APP_VERSION, CATALOG


class CatalogTests(unittest.TestCase):
    def test_version_is_current_minor_release(self):
        self.assertEqual(APP_VERSION, "1.1.0")

    def test_catalog_ids_are_unique(self):
        ids = [item["id"] for item in CATALOG]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_item_has_required_metadata(self):
        for item in CATALOG:
            with self.subTest(app=item["id"]):
                self.assertTrue(item["name"])
                self.assertTrue(item["category"])
                self.assertTrue(item["description"])
                self.assertTrue(item["icon"].startswith("https://"))

    def test_direct_download_urls_are_https(self):
        for item in CATALOG:
            url = item.get("download")
            if url:
                with self.subTest(app=item["id"]):
                    self.assertTrue(url.startswith("https://"))


if __name__ == "__main__":
    unittest.main()
