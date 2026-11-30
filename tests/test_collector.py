import hashlib
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "collector"))

from collect import to_beijing_iso, main  # noqa: E402
from boards import SITES, fetch  # noqa: E402
from reading import enrich  # noqa: E402

BJ_SUFFIX = "+08:00"

BBC_ZH_RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <item>
      <title>测试标题</title>
      <link>https://www.bbc.com/zhongwen/articles/test123</link>
      <pubDate>Sat, 29 Nov 2025 10:00:00 GMT</pubDate>
      <description><![CDATA[<p>摘要内容</p>]]></description>
    </item>
  </channel>
</rss>""".encode("utf-8")

GNEWS_FALLBACK_RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <item>
      <title>回退标题 - BBC中文</title>
      <link>https://news.google.com/rss/articles/abc</link>
      <pubDate>Sat, 29 Nov 2025 08:00:00 GMT</pubDate>
      <source url="https://www.bbc.com/zhongwen/articles/fallback">BBC中文</source>
    </item>
  </channel>
</rss>""".encode("utf-8")


class CollectorBeijingTests(unittest.TestCase):
    def test_to_beijing_iso_z(self):
        self.assertEqual(to_beijing_iso("2026-01-01T00:00:00Z"), "2026-01-01T08:00:00+08:00")

    def test_to_beijing_iso_utc_offset(self):
        self.assertEqual(to_beijing_iso("2026-01-01T00:00:00+00:00"), "2026-01-01T08:00:00+08:00")

    def test_to_beijing_iso_negative_offset(self):
        self.assertEqual(to_beijing_iso("2026-01-01T00:00:00-05:00"), "2026-01-01T13:00:00+08:00")

    def test_to_beijing_iso_already_beijing(self):
        self.assertEqual(to_beijing_iso("2026-01-01T08:00:00+08:00"), "2026-01-01T08:00:00+08:00")

    def test_to_beijing_iso_sqlite_naive(self):
        self.assertEqual(to_beijing_iso("2026-01-01 00:00:00"), "2026-01-01T08:00:00+08:00")

    def test_to_beijing_iso_empty(self):
        self.assertEqual(to_beijing_iso(""), "")
        self.assertEqual(to_beijing_iso(None), "")

    def test_to_beijing_iso_invalid(self):
        self.assertEqual(to_beijing_iso("not-a-date"), "")

    @patch("collect.collect")
    def test_collect_main_outputs_beijing_times(self, mock_collect):
        fp = hashlib.sha256(b"https://example.com/a").hexdigest()
        mock_collect.return_value = ([
            {
                "fingerprint": fp,
                "title": "测试",
                "published_at": "2026-01-01T00:00:00Z",
                "collected_at": "2026-01-01T12:00:00-05:00",
            }
        ], [])
        tmp = ROOT / "collector" / "_test_latest_run.json"
        try:
            with patch("collect.OUT", tmp):
                main()
            report = json.loads(tmp.read_text(encoding="utf-8"))
        finally:
            tmp.unlink(missing_ok=True)
        self.assertTrue(report["run_at"].endswith(BJ_SUFFIX))
        self.assertNotIn("+00:00", report["run_at"])
        self.assertNotIn("Z", report["run_at"])
        for item in report["items"]:
            self.assertTrue(item["published_at"].endswith(BJ_SUFFIX))
            self.assertTrue(item["collected_at"].endswith(BJ_SUFFIX))

    def test_fingerprint_is_deterministic(self):
        url = "https://example.com/story"
        self.assertEqual(hashlib.sha256(url.encode()).hexdigest(),
                         hashlib.sha256(url.encode()).hexdigest())

    def test_fingerprint_changes_for_different_urls(self):
        a = hashlib.sha256(b"https://example.com/a").hexdigest()
        b = hashlib.sha256(b"https://example.com/b").hexdigest()
        self.assertNotEqual(a, b)


class BbcChineseTests(unittest.TestCase):
    def test_sites_config(self):
        self.assertEqual(
            SITES["BBC中文"],
            ("bbc.com", "https://feeds.bbci.co.uk/zhongwen/simp/rss.xml"),
        )

    @patch("boards.read")
    def test_fetch_official_rss_beijing_time(self, mock_read):
        mock_read.return_value = BBC_ZH_RSS
        result = fetch(("BBC中文", SITES["BBC中文"]))
        self.assertTrue(result)
        self.assertEqual(result[0][0], "测试标题")
        self.assertTrue(result[0][4].endswith(BJ_SUFFIX))
        mock_read.assert_called_with("https://feeds.bbci.co.uk/zhongwen/simp/rss.xml")

    @patch("boards.read")
    def test_fetch_google_fallback_zhongwen_scope(self, mock_read):
        feed_url = SITES["BBC中文"][1]

        def side_effect(url):
            if url == feed_url:
                raise OSError("feed unavailable")
            return GNEWS_FALLBACK_RSS

        mock_read.side_effect = side_effect
        result = fetch(("BBC中文", SITES["BBC中文"]))
        self.assertTrue(result)
        urls = [c.args[0] for c in mock_read.call_args_list]
        fallback = next(u for u in urls if "news.google.com" in u)
        self.assertIn("site%3Abbc.com%2Fzhongwen", fallback)
        self.assertIn("hl=zh-CN", fallback)

    def test_enrich_allows_bbc_com_domain(self):
        items = [{
            "title": "测试",
            "url": "https://www.bbc.com/zhongwen/articles/test",
            "source_name": "BBC中文",
            "reading_text": "",
            "image_url": "",
        }]
        html = """<html><head>
<meta property='og:image' content='https://ichef.bbci.co.uk/image.jpg'>
<meta property='og:description' content='这是BBC中文正文描述内容'>
</head><body><p>这是BBC中文正文段落，长度足以通过正文提取校验。</p></body></html>""".encode("utf-8")

        def fake_read(url):
            return html

        with patch("reading.socket.getaddrinfo", return_value=[(2, 1, 6, "", ("151.101.1.140", 0))]):
            enrich(items, SITES, fake_read, lambda t: t)
        self.assertTrue(items[0].get("reading_text"))
        self.assertIn("ichef.bbci.co.uk", items[0].get("image_url", ""))

    def test_enrich_allows_bbc_co_uk_domain(self):
        items = [{
            "title": "测试",
            "url": "https://www.bbc.co.uk/zhongwen/articles/test",
            "source_name": "BBC中文",
            "reading_text": "",
            "image_url": "",
        }]
        html = """<html><head>
<meta property='og:image' content='https://ichef.bbci.co.uk/uk-image.jpg'>
<meta property='og:description' content='BBC co uk 正文描述'>
</head><body><p>这是来自 bbc.co.uk 域名的BBC中文正文段落内容。</p></body></html>""".encode("utf-8")

        def fake_read(url):
            return html

        with patch("reading.socket.getaddrinfo", return_value=[(2, 1, 6, "", ("151.101.1.140", 0))]):
            enrich(items, SITES, fake_read, lambda t: t)
        self.assertTrue(items[0].get("reading_text"))
        self.assertIn("ichef.bbci.co.uk", items[0].get("image_url", ""))


if __name__ == "__main__":
    unittest.main()