from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from publish import FEED, MAX_BYTES, WORLD, build, fetch_catalog


SITE = {"id": 7, "author": "Sam <Smith>", "page": {
    "title": "Ferry times", "intro": "All aboard", "heading": "A voyage",
    "body": "Winding rivers", "signoff": "Bon voyage!", "theme": "forest"}}


class PressTest(unittest.TestCase):
    def test_static_index_and_links_work_under_the_repository_path(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "site"
            build([SITE, {**SITE, "id": 8}], output)
            index = (output / "index.html").read_text()
            for key in (7, 8):
                self.assertIn(f'href="{key}.html"', index)
                page = (output / f"{key}.html").read_text()
                self.assertIn('href="./"', page)
                self.assertIn(f'href="{WORLD}"', page)
                self.assertIn("Sam &lt;Smith&gt;", page)
                self.assertIn("Winding rivers", page)
                self.assertNotIn("<script", page)

    def test_empty_catalog_has_a_landing_page_without_old_editions(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "site"
            build([], output)
            self.assertEqual(list(output.iterdir()), [output / "index.html"])
            self.assertIn("first edition", (output / "index.html").read_text())
            with self.assertRaises(FileExistsError):
                build([SITE], output)

    def test_reject_entire_batch_before_writing(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "site"
            other = {**SITE, "id": 8}
            for invalid in (SITE, {**other, "id": "../file"}, {**other, "draft": True},
                            {**other, "page": {**SITE["page"], "body": "<script>"}},
                            {**other, "page": {**SITE["page"], "theme": "unknown"}}):
                with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                    build([SITE, invalid], output)
                self.assertFalse(output.exists())

    @patch("publish.urlopen")
    def test_fetch_approved_public_catalog_only(self, open_url):
        response = open_url.return_value.__enter__.return_value
        response.geturl.return_value = FEED
        response.headers.get_content_type.return_value = "application/json"
        response.read.return_value = b"[]"
        self.assertEqual(fetch_catalog(), [])
        request = open_url.call_args.args[0]
        self.assertEqual(request.full_url, "https://atlas.mikegulik.com/sites/catalog.json")
        self.assertFalse(request.has_header("Authorization"))
        self.assertFalse(request.has_header("Cookie"))
        for url, content_type, body in ((WORLD, "application/json", b"[]"),
                                        (FEED, "text/html", b"[]"),
                                        (FEED, "application/json", b" " * MAX_BYTES + b"[]")):
            response.geturl.return_value = url
            response.headers.get_content_type.return_value = content_type
            response.read.return_value = body
            with self.assertRaises(ValueError):
                fetch_catalog()
