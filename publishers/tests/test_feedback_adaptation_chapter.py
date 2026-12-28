import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SERIES = ROOT / "books" / "ontology-kg-in-practice-series"
V4 = SERIES / "volume-4-domain-adaptive-intelligence"
CHAPTER = V4 / "chapters" / "21-feedback-driven-adaptation.md"
CATALOG = ROOT / "knowledge-base" / "sources" / "source-catalog.jsonl"
CLAIMS = ROOT / "knowledge-base" / "claims" / "claim-register.jsonl"
JSON_FENCE_RE = re.compile(r"```json\n(.*?)\n```", re.DOTALL)
SOURCE_ID_RE = re.compile(r"\[(RES-[A-Z0-9-]+)\]")

sys.path.insert(0, str(ROOT / "publishers"))

import audit_evidence  # noqa: E402

# The eight research sources introduced by Chapter 21.
NEW_SOURCE_IDS = {
    "RES-STRUCTURED-IE-2024",
    "RES-SCORE-2024",
    "RES-MULTICRITIQUE-2025",
    "RES-SIPF-2025",
    "RES-REFINE-JUDGE-2025",
    "RES-VDS-TTT-2025",
    "RES-MADP-2026",
    "RES-DATA-CENTRIC-SLM-2025",
}

# Keywords a substantiated claim is expected to mention (task, dataset, or metric).
EVIDENCE_KEYWORDS = (
    "benchmark", "dataset", "task", "annotation", "documents", "f1", "accuracy",
    "reduction", "reasoning", "coding", "mathematics", "critique", "invoice",
    "materials-science", "technical-requirement",
)


def _load_claims() -> list[dict]:
    return [
        json.loads(line)
        for line in CLAIMS.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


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
        cls.claims = _load_claims()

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

    # --- Source governance: every new Chapter 21 source is in audit scope,
    # cited in the chapter, and backed by a registered claim. ---

    def test_new_sources_are_in_v4_evidence_scope(self) -> None:
        self.assertLessEqual(NEW_SOURCE_IDS, audit_evidence.V4_SOURCE_IDS)

    def test_new_sources_are_cited_in_chapter(self) -> None:
        used = set(SOURCE_ID_RE.findall(self.chapter))
        self.assertLessEqual(NEW_SOURCE_IDS, used)

    def test_new_sources_have_registered_claims(self) -> None:
        claimed: set[str] = set()
        for claim in self.claims:
            self.assertTrue(claim.get("claim"), claim.get("claim_id"))
            self.assertTrue(claim.get("verification_status"), claim.get("claim_id"))
            claimed.update(claim.get("source_ids", []))
        self.assertEqual(NEW_SOURCE_IDS - claimed, set())

    def test_new_source_claims_identify_task_or_metric(self) -> None:
        claims_by_source: dict[str, list[str]] = {}
        for claim in self.claims:
            for source_id in claim.get("source_ids", []):
                if source_id in NEW_SOURCE_IDS:
                    claims_by_source.setdefault(source_id, []).append(claim["claim"])
        for source_id in sorted(NEW_SOURCE_IDS):
            texts = claims_by_source.get(source_id, [])
            self.assertTrue(texts, source_id)
            self.assertTrue(
                any(keyword in text.lower() for text in texts for keyword in EVIDENCE_KEYWORDS),
                source_id,
            )


if __name__ == "__main__":
    unittest.main()
