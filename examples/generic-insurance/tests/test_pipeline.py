"""Executable positive and negative gates for the generic insurance capstone."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from rdflib import Graph, Literal, URIRef
from rdflib.namespace import RDF

from run_demo import DATA, INS, ROOT, GateError, run_pipeline


class PipelineTests(unittest.TestCase):
    """Every negative case invokes the same run_pipeline promotion entry point."""

    @classmethod
    def setUpClass(cls) -> None:
        (ROOT / "build").mkdir(exist_ok=True)
        cls.valid_temp = tempfile.TemporaryDirectory(prefix="valid-", dir=ROOT / "build")
        cls.valid_output = Path(cls.valid_temp.name) / "out"
        cls.valid_report = run_pipeline(cls.valid_output)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.valid_temp.cleanup()

    def temporary_output(self, prefix: str) -> tuple[tempfile.TemporaryDirectory, Path]:
        temporary = tempfile.TemporaryDirectory(prefix=prefix, dir=ROOT / "build")
        self.addCleanup(temporary.cleanup)
        return temporary, Path(temporary.name) / "out"

    def assert_blocked(self, output: Path, expected_gate: str, **mutators) -> None:
        with self.assertRaises(GateError) as caught:
            run_pipeline(output, **mutators)
        self.assertEqual(expected_gate, caught.exception.code)
        self.assertFalse(
            (output / "trusted_graph.ttl").exists(),
            "a failed gate must not emit a trusted graph",
        )

    def test_valid_pipeline_and_candidate_trusted_separation(self) -> None:
        report = self.valid_report
        self.assertEqual("passed", report["status"])
        self.assertEqual(["P-001", "P-002", "P-003", "P-004"], report["promoted_proposals"])
        self.assertEqual(["P-005"], report["held_proposals"])
        self.assertEqual(8, report["checks"]["evidence_spans_verified"])
        self.assertEqual([1, 1, 2, 7, 1], [query["row_count"] for query in report["queries"]])

        trusted = Graph().parse(self.valid_output / "trusted_graph.ttl", format="turtle")
        candidate = Graph().parse(ROOT / "candidate_graph.ttl", format="turtle")
        self.assertEqual(0, len(list(trusted.subjects(RDF.type, INS.CandidateAssertion))))
        self.assertEqual(0, len(list(trusted.subjects(RDF.type, INS.ReviewItem))))
        self.assertEqual(4, len(list(trusted.subjects(RDF.type, INS.TrustedAssertion))))
        self.assertEqual(0, len(list(candidate.subjects(RDF.type, INS.TrustedAssertion))))
        self.assertNotIn(
            (DATA["review-P005"], RDF.type, INS.ReviewItem),
            trusted,
            "ontology-gap evidence must not become a trusted assertion",
        )

    def test_invalid_evidence_cannot_be_promoted(self) -> None:
        fixture = json.loads((ROOT / "tests/fixtures/invalid_evidence.json").read_text())

        def mutate(proposals) -> None:
            proposal = next(item for item in proposals if item["proposal_id"] == fixture["proposal_id"])
            proposal["evidence"].update(fixture["evidence_patch"])

        _, output = self.temporary_output("bad-evidence-")
        self.assert_blocked(output, fixture["expected_gate"], proposal_mutator=mutate)

    def test_shacl_failure_cannot_be_promoted_even_when_accepted(self) -> None:
        fixture = json.loads((ROOT / "tests/fixtures/shacl_failure.json").read_text())
        subject, predicate = URIRef(fixture["subject"]), URIRef(fixture["predicate"])
        patch = Graph().parse(ROOT / fixture["replacement_ttl"], format="turtle")

        def mutate(candidate) -> None:
            candidate.remove((subject, predicate, None))
            for triple in patch:
                candidate.add(triple)

        _, output = self.temporary_output("bad-shacl-")
        self.assert_blocked(output, fixture["expected_gate"], candidate_mutator=mutate)

    def test_ontology_gap_cannot_be_accepted(self) -> None:
        def mutate(interpretations) -> None:
            item = next(item for item in interpretations if item["proposal_id"] == "P-005")
            self.assertEqual("ontology_gap", item["outcome"])
            item["disposition"]["decision"] = "accept"

        _, output = self.temporary_output("bad-disposition-")
        self.assert_blocked(output, "disposition_gate", interpretation_mutator=mutate)

    def test_ontology_digest_pin_cannot_be_bypassed(self) -> None:
        def mutate(interpretations) -> None:
            interpretations[0]["ontology"]["sha256"] = "0" * 64

        _, output = self.temporary_output("bad-ontology-pin-")
        self.assert_blocked(output, "ontology_reference", interpretation_mutator=mutate)

    def test_contract_digest_pin_cannot_be_bypassed(self) -> None:
        def mutate(interpretations) -> None:
            interpretations[0]["contract"]["sha256"] = "f" * 64

        _, output = self.temporary_output("bad-contract-pin-")
        self.assert_blocked(output, "contract_reference", interpretation_mutator=mutate)


if __name__ == "__main__":
    unittest.main()
