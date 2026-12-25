"""Tests for the Domain Adaptive Intelligence synthetic capstone fixtures."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from run_demo import load_json, load_jsonl, validate  # noqa: E402


class CapstoneFixtureTests(unittest.TestCase):
    def test_evidence_quotes_resolve_to_pages(self) -> None:
        parse = load_json("parse_evidence.json")
        pages = {p["page"]: p["text"] for p in parse["pages"]}
        for candidate in load_jsonl("candidates.jsonl"):
            for ev in candidate.get("evidence", []):
                self.assertIn(ev["quote"], pages[ev["page"]], candidate["field"])

    def test_high_impact_conflict_is_routed_to_review(self) -> None:
        candidates = load_jsonl("candidates.jsonl")
        conflicts = [c for c in candidates if c["status"] == "CONFLICT"]
        self.assertEqual(len(conflicts), 1)
        self.assertEqual(conflicts[0]["field"], "floodExclusion")
        self.assertEqual(conflicts[0]["route"], "HUMAN_REVIEW")
        self.assertIsNone(conflicts[0]["value"])

    def test_teacher_stays_silver_until_review(self) -> None:
        teacher = load_json("teacher_response.json")
        self.assertEqual(teacher["validation"]["disposition"], "SILVER_REVIEW")
        self.assertEqual(teacher["response"]["status"], "AMBIGUOUS")
        review = load_json("review_event.json")
        self.assertEqual(review["decision"], "GOLD_EDIT")
        self.assertTrue(review["requiresSecondReview"])

    def test_dataset_groups_do_not_cross_splits(self) -> None:
        dataset = load_json("dataset_card.json")
        seen: dict[str, str] = {}
        for split, item in dataset["splits"].items():
            for group in item["groups"]:
                self.assertNotIn(group, seen)
                seen[group] = split
        self.assertTrue(all(c["result"] == "pass" for c in dataset["leakageChecks"]))

    def test_evaluation_and_release_gates(self) -> None:
        evaluation = load_json("evaluation_report.json")
        self.assertTrue(all(g["result"] == "pass" for g in evaluation["gates"]))
        registry = load_json("registry_release.json")
        self.assertTrue(all(v == "approved" for v in registry["approvals"].values()))
        self.assertTrue(registry["rollback"]["tested"])

    def test_full_validation_report(self) -> None:
        report = validate()
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["review_fields"], ["floodExclusion"])
        self.assertEqual(report["dataset"], "ds-2027-01-15")


if __name__ == "__main__":
    unittest.main()
