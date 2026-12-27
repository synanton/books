import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SERIES = ROOT / "books" / "ontology-kg-in-practice-series"
SHARED = SERIES / "shared"
V2 = SERIES / "volume-2-synanton"
V2_CHAPTERS = V2 / "chapters"
MIGRATION = ROOT / "books" / "migration"


class IkiVolume2MigrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = json.loads((SHARED / "identity-registry.json").read_text(encoding="utf-8"))
        cls.scenario = next(
            item for item in cls.registry["scenarios"]
            if item["scenario_id"] == "scn-v2-iki-warehouse-v1"
        )
        cls.chapter22 = (V2_CHAPTERS / "22-insurance-developer-guide.md").read_text(encoding="utf-8")
        cls.terminology = (SHARED / "terminology-and-evidence-contract.md").read_text(encoding="utf-8")

    def test_registry_contains_canonical_iki_identities(self) -> None:
        self.assertEqual(self.scenario["status"], "design-only-example")
        self.assertIn("Volume II", self.scenario["volume"])
        self.assertEqual([p["policy_id"] for p in self.scenario["policies"]], ["P-100"])
        documents = {
            (doc["document_id"], doc["revision"]): doc
            for doc in self.scenario["documents"]
        }
        for key in (
            ("P-100", "v3"),
            ("S-100", "v2"),
            ("E-17", "issued-after-inception"),
            ("FNOL-900", "v1"),
            ("ENG-44", "v1"),
            ("EMAIL-31", "v1"),
        ):
            self.assertIn(key, documents)
            self.assertEqual(documents[key]["policy_id"], "P-100")
        self.assertEqual(documents[("P-100", "v3")]["family"], "policy-wording")
        self.assertEqual(documents[("EMAIL-31", "v1")]["family"], "broker-email")
        self.assertEqual([claim["claim_id"] for claim in self.scenario["claims"]], ["C-900"])

    def test_e17_collision_has_qualified_resolution(self) -> None:
        collision = next(
            item for item in self.registry["historical_references"]
            if item["literal"] == "E-17"
        )
        self.assertEqual(
            set(collision["resolves_to"]),
            {
                "scn-v4-fg-graphfirst-v1:document:E-17",
                "scn-v2-iki-warehouse-v1:document:E-17",
            },
        )
        self.assertIn("scn-v2-iki-warehouse-v1:document:E-17@issued-after-inception", self.chapter22)

    def test_chapter22_uses_canonical_registered_iki_ids(self) -> None:
        for required in (
            "scn-v2-iki-warehouse-v1",
            "P-100",
            "S-100",
            "FNOL-900",
            "ENG-44",
            "EMAIL-31",
            "C-900",
            "design-only business scenario",
            "commercial-property water-damage",
            "Claims-workbench answer package",
            "Staged implementation and exit gates",
            "Insurance concept families and epistemic status",
        ):
            self.assertIn(required, self.chapter22, required)
        registered_ids = {
            doc["document_id"] for doc in self.scenario["documents"]
        } | {"P-100", "C-900"}
        for token in ("P-100", "S-100", "E-17", "FNOL-900", "ENG-44", "EMAIL-31", "C-900"):
            self.assertIn(token, registered_ids | {"C-900"})
            self.assertRegex(self.chapter22, rf"\b{re.escape(token)}\b")

    def test_shared_epistemic_contract_is_reused_not_parallel_defined(self) -> None:
        for status in (
            "alleged", "observed", "asserted", "expert_opinion",
            "contractual_text", "derived", "reviewed",
            "accepted_for_workflow", "disputed", "unknown",
        ):
            self.assertIn(f"`{status}`", self.terminology)
        self.assertIn("Domain epistemic qualifiers (meaning, not lifecycle)", self.terminology)
        self.assertIn("`unknown` is not equivalent to false or `NOT_FOUND`", self.terminology)
        self.assertIn("terminology-and-evidence-contract.md", self.chapter22)
        self.assertIn("identity-registry.md", self.chapter22)

    def test_internal_product_material_is_not_published(self) -> None:
        for chapter in sorted(V2_CHAPTERS.glob("*.md")):
            text = chapter.read_text(encoding="utf-8")
            for forbidden in (
                "Insurance Knowledge Intelligence turns fragmented",
                "Internal product statement",
                "Expansion path",
                "The right first promise",
                "Product blueprint; not a claim of production readiness",
            ):
                self.assertNotIn(forbidden, text, f"{chapter.name}: {forbidden}")

    def test_migration_log_records_source_sections_and_retained_material(self) -> None:
        log = (MIGRATION / "volume-2-iki-migration-log.md").read_text(encoding="utf-8")
        self.assertIn("12a281e6abfd48d5a615a1fb839c8739219d6c20", log)
        for marker in (
            "§1 The insurance problem",
            "§3 A representative case: commercial property water damage",
            "§4.4 Epistemic status",
            "§6 The Synanton processing lifecycle",
            "§7.3 Example answer fragment",
            "§8.4 Agent boundaries",
            "§10 A staged implementation plan",
            "§11 Example: from documents to a reviewable claim graph",
            "§13 Positioning and expansion",
            "Conclusion — The right first promise",
            "Appendix A — Glossary",
            "Appendix B — Research and implementation references",
        ):
            self.assertIn(marker, log, marker)
        self.assertIn("EXCLUDED / RETAINED", log)

    def test_cross_volume_reference_targets_exist(self) -> None:
        volume3_index = SERIES / "volume-3-enterprise-context-ecosystem" / "index.md"
        volume4_index = SERIES / "volume-4-domain-adaptive-intelligence" / "index.md"
        self.assertTrue(volume3_index.is_file())
        self.assertTrue(volume4_index.is_file())
        for chapter_name in (
            "07-teacher-hitl-source-rights.md",
            "16-security-derived-knowledge.md",
            "19-experimental-evidence.md",
            "22-insurance-developer-guide.md",
        ):
            text = (V2_CHAPTERS / chapter_name).read_text(encoding="utf-8")
            self.assertIn("volume-3-enterprise-context-ecosystem/index.md", text)
        self.assertIn("volume-4-domain-adaptive-intelligence/index.md", self.chapter22)


if __name__ == "__main__":
    unittest.main()
