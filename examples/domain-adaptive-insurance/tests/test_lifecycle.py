"""Tests for the complete synthetic Volume IV lifecycle."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import run_lifecycle as lifecycle  # noqa: E402


class LifecycleTests(unittest.TestCase):
    def test_complete_lifecycle_runs_and_writes_manifest(self) -> None:
        manifest = lifecycle.run_lifecycle()
        self.assertEqual(manifest["status"], "completed")
        self.assertEqual(len(manifest["stages"]), 8)
        self.assertTrue((ROOT / "build" / "lifecycle" / "lifecycle_manifest.json").is_file())
        self.assertTrue((ROOT / "build" / "lifecycle" / "07_model_promotion.json").is_file())
        response = json.loads((ROOT / "build" / "lifecycle" / "08_service_response.json").read_text())
        self.assertFalse(response["floodExclusionPublished"])
        self.assertEqual(response["reviewItems"][0]["field"], "floodExclusion")
        self.assertIn("policyNumber", [item["field"] for item in response["acceptedFields"]])

    def test_teacher_cannot_promote_gold_or_force_value(self) -> None:
        parse = lifecycle.load_json("parse_evidence.json")
        candidates = lifecycle.simulate_slm_extraction(parse)
        teacher = lifecycle.load_json("teacher_response.json")
        bad = copy.deepcopy(teacher)
        bad["response"]["value"] = "EXCLUDED"
        with self.assertRaises(lifecycle.LifecycleError):
            lifecycle.validate_teacher(bad, candidates)
        bad = copy.deepcopy(teacher)
        bad["validation"]["disposition"] = "GOLD_ACCEPT"
        with self.assertRaises(lifecycle.LifecycleError):
            lifecycle.validate_teacher(bad, candidates)

    def test_review_requires_authority_and_resolving_evidence(self) -> None:
        parse = lifecycle.load_json("parse_evidence.json")
        pages = {p["page"]: p["text"] for p in parse["pages"]}
        candidates = lifecycle.simulate_slm_extraction(parse)
        review = lifecycle.load_json("review_event.json")
        bad = copy.deepcopy(review)
        bad["reviewer"]["role"] = "anonymous-intern"
        with self.assertRaises(lifecycle.LifecycleError):
            lifecycle.validate_review(bad, candidates, pages)
        bad = copy.deepcopy(review)
        bad["evidenceUsed"][0]["quote"] = "not in the source"
        with self.assertRaises(lifecycle.LifecycleError):
            lifecycle.validate_review(bad, candidates, pages)

    def test_dataset_leakage_and_version_pins_rejected(self) -> None:
        dataset = lifecycle.load_json("dataset_card.json")
        bad = copy.deepcopy(dataset)
        bad["splits"]["test"]["groups"].append("policy-PL-2048")
        with self.assertRaises(lifecycle.LifecycleError):
            lifecycle.validate_dataset(bad)
        bad = copy.deepcopy(dataset)
        bad.pop("ontologyRelease")
        with self.assertRaises(lifecycle.LifecycleError):
            lifecycle.validate_dataset(bad)

    def test_evaluation_and_promotion_gates_block_bad_candidate(self) -> None:
        evaluation = lifecycle.load_json("evaluation_report.json")
        bad = copy.deepcopy(evaluation)
        for row in bad["results"]:
            if row["metric"] == "highRiskFalsePositiveRate":
                row["candidate"] = 0.05
        with self.assertRaises(lifecycle.LifecycleError):
            lifecycle.evaluate_gates(bad)

        dataset = lifecycle.load_json("dataset_card.json")
        training = {"candidateModel": evaluation["candidate"]}
        registry = lifecycle.load_json("registry_release.json")
        with self.assertRaises(lifecycle.LifecycleError):
            lifecycle.validate_promotion(registry, bad, dataset, training)
        bad_registry = copy.deepcopy(registry)
        bad_registry["rollback"]["tested"] = False
        with self.assertRaises(lifecycle.LifecycleError):
            lifecycle.validate_promotion(bad_registry, evaluation, dataset, training)

    def test_lifecycle_links_versions_and_evidence_chain(self) -> None:
        manifest = lifecycle.run_lifecycle()
        versions = manifest["versions"]
        self.assertEqual(versions["task"], "policy-field-extraction@2.1.0")
        self.assertEqual(versions["ontology"], "insurance-core:2026-04")
        promotion = json.loads((ROOT / "build" / "lifecycle" / "07_model_promotion.json").read_text())
        self.assertTrue(promotion["rollback"]["tested"])
        self.assertEqual(len(promotion["evidenceChain"]), 6)
        self.assertTrue(all(len(value) == 64 for value in promotion["evidenceChain"].values()))


if __name__ == "__main__":
    unittest.main()
