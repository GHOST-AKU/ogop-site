"""Verify the public site's search and sharing metadata without rendering it."""
from html.parser import HTMLParser
from pathlib import Path
from struct import unpack
from urllib.parse import urlsplit
from xml.etree import ElementTree
import unittest

ROOT = Path(__file__).resolve().parents[1]
CANONICAL = "https://ogop.openoasis.space/"
SITEMAP_NS = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}


class HeadParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta = {}
        self.links = {}
        self.title = ""
        self.in_title = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta":
            key = attrs.get("name") or attrs.get("property")
            if key:
                self.meta.setdefault(key, []).append(attrs.get("content", ""))
        if tag == "link" and attrs.get("rel"):
            self.links[attrs["rel"]] = attrs.get("href")
        if tag == "title":
            self.in_title = True

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


class SeoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (ROOT / "index.html").read_text(encoding="utf-8")
        cls.head = HeadParser()
        cls.head.feed(cls.html)

    def test_homepage_metadata(self):
        self.assertIn("OGOP", self.head.title)
        self.assertIn("游戏", self.head.title)
        self.assertTrue(self.head.meta["description"][0])
        self.assertEqual(self.head.links["canonical"], CANONICAL)
        self.assertEqual(self.head.meta["og:url"], [CANONICAL])
        self.assertEqual(self.head.meta["og:type"], ["website"])
        self.assertEqual(self.head.meta["twitter:card"], ["summary_large_image"])
        self.assertNotIn("noindex", self.head.meta.get("robots", []))
        self.assertIn('class="home-summary"', self.html)

    def test_share_image_and_favicon(self):
        url = CANONICAL + "assets/ogop-social.png"
        self.assertEqual(self.head.meta["og:image"], [url])
        self.assertEqual(self.head.meta["twitter:image"], [url])
        self.assertEqual(self.head.meta["og:image:width"], ["1200"])
        self.assertEqual(self.head.meta["og:image:height"], ["630"])
        png = (ROOT / "assets/ogop-social.png").read_bytes()
        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
        self.assertEqual(unpack(">II", png[16:24]), (1200, 630))
        self.assertTrue(self.head.meta["og:image:alt"][0])
        self.assertEqual(self.head.links["icon"], "assets/favicon.svg")
        ElementTree.parse(ROOT / "assets/favicon.svg")

    def test_robots_and_sitemap(self):
        robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
        self.assertIn("User-agent: *", robots)
        self.assertIn("Sitemap: " + CANONICAL + "sitemap.xml", robots)
        tree = ElementTree.parse(ROOT / "sitemap.xml")
        urls = [el.text for el in tree.findall("./s:url/s:loc", SITEMAP_NS)]
        self.assertEqual(urls, [
            CANONICAL,
            CANONICAL + "whitepaper/ogop-independent-game-ownership.pdf",
            CANONICAL + "whitepaper/ogop-independent-game-ownership.en.pdf",
        ])
        for url in urls:
            parsed = urlsplit(url)
            self.assertEqual(parsed.hostname, "ogop.openoasis.space")
            self.assertFalse(parsed.fragment)
            if parsed.path != "/":
                self.assertTrue((ROOT / parsed.path.lstrip("/")).is_file())

    def test_protocol_edition(self):
        self.assertIn("<span>OGOP v0.1</span>", self.html)

    def test_custom_404_exists_and_links_home(self):
        page = (ROOT / "404.html").read_text(encoding="utf-8")
        self.assertIn('content="noindex"', page)
        self.assertIn('href="' + CANONICAL + '"', page)


if __name__ == "__main__":
    unittest.main()
