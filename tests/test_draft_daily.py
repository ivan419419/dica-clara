import importlib.util
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("draft_daily", ROOT / "scripts" / "draft_daily.py")
draft_daily = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(draft_daily)


class DraftDailyTests(unittest.TestCase):
    def test_topics_have_unique_ids_and_https_sources(self):
        topics = draft_daily.load_topics()
        ids = [topic["id"] for topic in topics]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(topics), 5)
        self.assertTrue(all(topic["source_url"].startswith("https://") for topic in topics))

    def test_markdown_is_labeled_as_unpublished_and_keeps_source(self):
        topic = next(t for t in draft_daily.load_topics() if t["id"] == "ha-a")
        md = draft_daily.render_markdown(topic, "27/11/2026", "teste local")
        self.assertIn("PRÉVIA — NÃO PUBLICADA", md)
        self.assertIn(topic["source_url"], md)
        self.assertIn("Só publique depois de aprovação humana", md)

    def test_svg_is_valid_and_labeled_as_draft(self):
        topic = next(t for t in draft_daily.load_topics() if t["id"] == "ha-a")
        svg = draft_daily.render_card(topic, "27/11/2026")
        root = ET.fromstring(svg)
        self.assertEqual(root.attrib["width"], "1080")
        self.assertIn("RASCUNHO", "".join(root.itertext()))
        self.assertIn("HÁ ou A?", "".join(root.itertext()))


if __name__ == "__main__":
    unittest.main()
