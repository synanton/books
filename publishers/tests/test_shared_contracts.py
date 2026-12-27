import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHARED = ROOT / "books" / "ontology-kg-in-practice-series" / "shared"
V4 = ROOT / "books" / "ontology-kg-in-practice-series" / "volume-4-domain-adaptive-intelligence"
SCHEMAS = SHARED / "schemas"
sys.path.insert(0, str(ROOT / "publishers"))

import audit_volume4_consistency  # noqa: E402


class IdentityRegistryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.registry = json.loads((SHARED / "identity-registry.json").read_text(encoding="utf-8"))
        self.scenarios = self.registry["scenarios"]

    def test_scenario_ids_and_qualified_entities_are_unique(self) -> None:
        pattern = re.compile(self.registry["id_scheme"]["scenario_pattern"])
        scenario_ids = [scenario["scenario_id"] for scenario in self.scenarios]
        self.assertEqual(len(scenario_ids), len(set(scenario_ids)))
        for scenario_id in scenario_ids:
            self.assertRegex(scenario_id, pattern)

        qualified: set[str] = set()
        for scenario in self.scenarios:
            scenario_id = scenario["scenario_id"]
            policy_ids = {policy["policy_id"] for policy in scenario["policies"]}
            for entity_type, items in (
                ("policy", scenario["policies"]),
                ("document", scenario["documents"]),
                ("claim", scenario["claims"]),
            ):
                local_keys: set[str] = set()
                for item in items:
                    local_id = item[f"{entity_type}_id"]
                    if entity_type == "document":
                        key = f"{local_id}@{item['revision']}"
                        reference = f"{scenario_id}:document:{local_id}@{item['revision']}"
                    else:
                        key = local_id
                        reference = f"{scenario_id}:{entity_type}:{local_id}"
                    self.assertNotIn(key, local_keys, f"duplicate {entity_type} key {key} in {scenario_id}")
                    local_keys.add(key)
                    self.assertNotIn(reference, qualified, f"duplicate qualified reference {reference}")
                    qualified.add(reference)
                    if entity_type in {"document", "claim"} and item["policy_id"] is not None:
                        self.assertIn(item["policy_id"], policy_ids, reference)

    def test_v4_canonical_document_mapping_is_unambiguous(self) -> None:
        scenario = next(s for s in self.scenarios if s["scenario_id"] == "scn-v4-northstar-v1")
        documents = {doc["document_id"]: doc for doc in scenario["documents"]}
        self.assertEqual(documents["doc-00421"]["policy_id"], "PL-2048")
        self.assertEqual(documents["doc-00422"]["policy_id"], "PL-2048")
        self.assertEqual(documents["doc-00423"]["policy_id"], "PL-2049")
        self.assertEqual(documents["doc-00423"]["family"], "commercial-policy-packet")
        self.assertNotIn("doc-00424", documents)

    def test_historical_conflicts_are_recorded(self) -> None:
        literals = "\n".join(
            f"{item['literal']} {item['context']}"
            for item in self.registry["historical_references"]
        )
        self.assertIn("doc-00422 with policyNumber PL-2049", literals)
        self.assertIn("doc-00424", literals)
        self.assertIn("E-17", literals)

    def test_v4_chapters_use_canonical_document_identifiers(self) -> None:
        chapter10 = (V4 / "chapters" / "10-dataset-engineering-lineage.md").read_text(encoding="utf-8")
        chapter13 = (V4 / "chapters" / "13-knowledge-distillation.md").read_text(encoding="utf-8")
        self.assertNotIn("doc-00424", chapter10)
        self.assertIn('"documentId": "doc-00423", "sha256": "77de...1f02", "family": "commercial-policy-packet", "policyCluster": "policy-PL-2049"', chapter10)
        self.assertNotIn("doc-00422", chapter13)
        self.assertIn("doc-00423", chapter13)
        self.assertIn("PL-2049", chapter13)

    def test_no_chapter_uses_retired_identifier(self) -> None:
        for chapter in sorted((V4 / "chapters").glob("*.md")):
            self.assertNotIn("doc-00424", chapter.read_text(encoding="utf-8"), chapter.name)

    def test_registered_document_ids_in_chapters_are_canonical_or_permitted_alias(self) -> None:
        self.assertIn("doc-00424", audit_volume4_consistency.RETIRED_DOC_IDS)
        self.assertNotIn("doc-00424", audit_volume4_consistency.ALLOWED_DOC_IDS)
        for canonical in ("doc-00421", "doc-00422", "doc-00423"):
            self.assertIn(canonical, audit_volume4_consistency.ALLOWED_DOC_IDS)
        for chapter in sorted((V4 / "chapters").glob("*.md")):
            text = chapter.read_text(encoding="utf-8")
            for document_id in audit_volume4_consistency.REGISTERED_DOC_IDS:
                if re.search(
                    rf"(?<![A-Za-z0-9_-]){re.escape(document_id)}(?![A-Za-z0-9_-])",
                    text,
                ):
                    self.assertIn(
                        document_id,
                        audit_volume4_consistency.ALLOWED_DOC_IDS,
                        f"{chapter.name}: {document_id}",
                    )


class TerminologyEvidenceContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.contract = (SHARED / "terminology-and-evidence-contract.md").read_text(encoding="utf-8")

    def test_required_terms_and_status_semantics_are_present(self) -> None:
        for term in (
            "Source evidence",
            "Evidence span",
            "Candidate assertion",
            "Accepted assertion / accepted fact",
            "Provenance",
            "Validation status",
            "Exact evidence equality",
            "Evidence containment",
        ):
            self.assertIn(term, self.contract, term)

    def test_schema_statuses_and_routes_are_documented(self) -> None:
        extraction_schema = json.loads(
            (SCHEMAS / "extraction-result.schema.json").read_text(encoding="utf-8")
        )
        candidate = extraction_schema["properties"]["candidates"]["items"]["properties"]
        for status in candidate["status"]["enum"]:
            self.assertIn(f"`{status}`", self.contract)
        for route in candidate["route"]["enum"]:
            self.assertIn(f"`{route}`", self.contract)

    def test_coordinate_spaces_are_explicit_and_not_conflated(self) -> None:
        for coordinate in ("UTF-8 byte", "UTF-16 code-unit", "Unicode code-point", "1-based"):
            self.assertIn(coordinate, self.contract)
        self.assertIn("utf8-nfc-lf-v1", self.contract)
        self.assertIn("A quote that looks similar after whitespace normalization is not an exact source span", self.contract)

    def test_shared_documents_link_to_the_contracts(self) -> None:
        chapter_contract = (SHARED / "chapter-contract.md").read_text(encoding="utf-8")
        evidence_status = (SHARED / "evidence-status.md").read_text(encoding="utf-8")
        schemas_readme = (SCHEMAS / "README.md").read_text(encoding="utf-8")
        for text in (chapter_contract, evidence_status, schemas_readme):
            self.assertIn("terminology-and-evidence-contract.md", text)
            self.assertIn("identity-registry.md", text)


if __name__ == "__main__":
    unittest.main()
