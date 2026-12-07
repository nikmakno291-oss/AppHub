import unittest
from pathlib import Path

from apphub_backend import APP_VERSION, CATALOG

ROOT = Path(__file__).resolve().parents[1]


class CatalogTests(unittest.TestCase):
    def test_version_is_current_minor_release(self):
        self.assertEqual(APP_VERSION, "1.5.0")

    def test_legacy_hardware_profile_is_enabled(self):\n        main_source = (ROOT / "main.py").read_text(encoding="utf-8")\n        css_source = (ROOT / "web" / "styles.css").read_text(encoding="utf-8")\n        self.assertIn("disable-gpu-compositing", main_source)\n        self.assertIn("AA_UseSoftwareOpenGL", main_source)\n        self.assertIn(".performance-mode", css_source)\n\n    def test_catalog_ids_are_unique(self):
        ids = [item["id"] for item in CATALOG]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_item_has_required_metadata(self):
        for item in CATALOG:
            with self.subTest(app=item["id"]):
                self.assertTrue(item["name"])
                self.assertTrue(item["category"])
                self.assertTrue(item["description"])
                self.assertTrue(item["icon"].startswith("https://"))

    def test_programming_catalog_is_separate(self):
        programming = [item for item in CATALOG if item["category"] == "Программирование"]
        self.assertGreaterEqual(len(programming), 15)
        self.assertTrue(any(item["id"] == "docker" for item in programming))

    def test_direct_download_urls_are_https(self):
        for item in CATALOG:
            url = item.get("download")
            if url:
                with self.subTest(app=item["id"]):
                    self.assertTrue(url.startswith("https://"))

    def test_frontend_source_files_exist_and_are_not_empty(self):
        sources = {
            "HTML": ROOT / "web" / "index.html",
            "CSS": ROOT / "web" / "styles.css",
            "JavaScript": ROOT / "web" / "app.js",
        }
        for language, path in sources.items():
            with self.subTest(language=language):
                self.assertTrue(path.is_file(), f"{language} source is missing")
                self.assertGreater(path.stat().st_size, 0, f"{language} source is empty")

    def test_linguist_config_includes_frontend_sources(self):
        attributes = (ROOT / ".gitattributes").read_text(encoding="utf-8")
        expected = {
            "web/index.html": "HTML",
            "web/styles.css": "CSS",
            "web/app.js": "JavaScript",
        }
        for path, language in expected.items():
            with self.subTest(path=path):
                line = next((x for x in attributes.splitlines() if x.startswith(path + " ")), "")
                self.assertIn(f"linguist-language={language}", line)
                self.assertIn("linguist-vendored=false", line)
                self.assertIn("linguist-generated=false", line)


if __name__ == "__main__":
    unittest.main()
