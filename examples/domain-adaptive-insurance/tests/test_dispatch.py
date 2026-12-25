"""Tests for the deterministic dispatch/corpus-index lab."""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import run_dispatch_lab as lab  # noqa: E402


class DispatchTests(unittest.TestCase):
    def test_count_question_routes_to_sql_filter(self) -> None:
        data = lab.load()
        q = data["questions"][0]
        parsed = lab.normalize_question(q["text"], data["curatedOntology"])
        result = lab.route_question(parsed, data["corpusIndex"], data["parsedDocs"])
        self.assertEqual(result["route"], "SQL_FILTER")
        self.assertFalse(result["usedEmbeddingSearch"])
        self.assertEqual(result["result"]["count"], 1)
        self.assertEqual(result["candidateFileIds"], ["doc-00421", "doc-00422"])

    def test_document_question_returns_cited_evidence(self) -> None:
        data = lab.load()
        q = data["questions"][1]
        parsed = lab.normalize_question(q["text"], data["curatedOntology"])
        result = lab.route_question(parsed, data["corpusIndex"], data["parsedDocs"])
        self.assertEqual(result["route"], "STRUCTURE_FIRST_RETRIEVAL")
        evidence = result["result"][0]["evidence"]
        self.assertTrue(evidence)
        self.assertEqual(evidence[0]["documentId"], "doc-00421")
        self.assertEqual(evidence[0]["page"], 2)
        self.assertIn("Flood damage is excluded", evidence[0]["quote"])
        self.assertEqual(evidence[0]["parsingMethod"], "text-layer+layout-v1.4.2")

    def test_unanswerable_question_has_auditable_abstention(self) -> None:
        data = lab.load()
        q = data["questions"][2]
        parsed = lab.normalize_question(q["text"], data["curatedOntology"])
        result = lab.route_question(parsed, data["corpusIndex"], data["parsedDocs"])
        self.assertEqual(result["route"], "ABSTAIN")
        self.assertEqual(result["status"], "NOT_FOUND")
        self.assertIsNone(result["answer"])
        self.assertTrue(result["evidence"]["reason"])
        self.assertEqual(result["evidence"]["documentsSearched"], 3)

    def test_expert_dictionary_resolves_cgl_pseudonym(self) -> None:
        data = lab.load()
        parsed = lab.normalize_question("Which CGL limit applies?", data["curatedOntology"])
        self.assertIn("coverageLimit", parsed["concepts"])

    def test_custom_field_spec_and_tfa_gate(self) -> None:
        data = lab.load()
        spec = data["customField"]
        result = lab.evaluate_custom_field(spec)
        self.assertTrue(result["bulkActivationAllowed"])
        self.assertEqual(result["type"], "money")
        bad = copy.deepcopy(spec)
        bad["tfa"][1]["humanCorrected"] = {"amount": 4500, "currency": "USD"}
        with self.assertRaises(lab.DispatchError):
            lab.evaluate_custom_field(bad)
        bad = copy.deepcopy(spec)
        bad["refinedSpec"]["evidenceRequired"] = False
        with self.assertRaises(lab.DispatchError):
            lab.evaluate_custom_field(bad)

    def test_table_failure_severity_and_template_escalation(self) -> None:
        data = lab.load()
        result = lab.validate_table_failures(data["tableFailureCases"])
        self.assertEqual(result["highSeverity"], ["TF-01", "TF-02", "TF-03", "TF-04"])
        self.assertEqual(result["blocked"], result["highSeverity"])
        self.assertEqual(result["lowSeverityAllowed"], ["TF-05"])

    def test_cost_model_and_complete_dispatch_lifecycle(self) -> None:
        result = lab.run_lab()
        self.assertEqual(result["status"], "passed")
        self.assertLess(
            result["economics"]["routes"]["small_model_cost_per_correct"],
            result["economics"]["routes"]["frontier_cost_per_correct"],
        )
        self.assertTrue(result["customField"]["bulkActivationAllowed"])
        self.assertEqual(result["tableFailureCheck"]["blocked"], result["tableFailureCheck"]["highSeverity"])
        self.assertTrue((ROOT / "build" / "dispatch" / "report.json").is_file())


if __name__ == "__main__":
    unittest.main()
