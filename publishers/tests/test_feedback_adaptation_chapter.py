import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SERIES = ROOT / "books" / "ontology-kg-in-practice-series"
V4 = SERIES / "volume-4-domain-adaptive-intelligence"
CHAPTER = V4 / "chapters" / "21-feedback-driven-adaptation.md"
CATALOG = ROOT / "knowledge-base" / "sources" / "source-catalog.jsonl"
JSON_FENCE_RE = re.compile(r"```json\n(.*?)\n```", re.DOTALL)
SOURCE_ID_RE = re.compile(r"\[(RES-[A-Z0-9-]+)\]")


class FeedbackAdaptationChapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.chapter = CHAPTER.read_text(encoding="utf-8")
        cls.source_ids = {
            item["source_id"]
            for item in (
                json.loads(line)
                for line in CATALOG.read_text(encoding="utf-8").splitlines()
                if line.strip()
            )
        }

    def test_chapter_is_linked_from_volume_index(self) -> None:
        index = (V4 / "index.md").read_text(encoding="utf-8")
        self.assertIn("chapters/21-feedback-driven-adaptation.md", index)

    def test_research_citations_resolve_in_source_catalog(self) -> None:
        used = set(SOURCE_ID_RE.findall(self.chapter))
        self.assertTrue(used)
        self.assertEqual(used - self.source_ids, set())

    def test_json_examples_are_valid(self) -> None:
        blocks = list(JSON_FENCE_RE.finditer(self.chapter))
        self.assertGreaterEqual(len(blocks), 5)
        for number, match in enumerate(blocks, 1):
            with self.subTest(block=number):
                json.loads(match.group(1))

    def test_feedback_families_and_release_controls_are_covered(self) -> None:
        lowered = self.chapter.lower()
        for term in (
            "human correction",
            "teacher–student",
            "verifier-guided critique",
            "multi-agent critique",
            "preference optimization",
            "pseudo-label",
            "training eligibility",
            "frozen",
            "rollback",
            "common mistakes",
        ):
            self.assertIn(term, lowered)


if __name__ == "__main__":
    unittest.main()
