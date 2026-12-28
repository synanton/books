import hashlib
import inspect
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SERIES = ROOT / "books" / "ontology-kg-in-practice-series"
COMPANION = ROOT / "books" / "companions" / "llm-explained-visually"
MIGRATION = ROOT / "books" / "migration" / "llm-explained-visually-migration-log.md"
sys.path.insert(0, str(ROOT / "publishers"))

import build_books  # noqa: E402


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class CompanionIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.provenance = json.loads((COMPANION / "PROVENANCE.json").read_text(encoding="utf-8"))
        cls.book = (COMPANION / "book.md").read_text(encoding="utf-8")
        cls.chapters, cls.figures, cls.primary, cls.docs = build_books.companion_inventory(cls.book)
        cls.editorial = (COMPANION / "editorial-contract.md").read_text(encoding="utf-8")

    def test_canonical_location_and_source_provenance(self) -> None:
        self.assertTrue((COMPANION / "book.md").is_file())
        self.assertTrue((COMPANION / "metadata.yaml").is_file())
        self.assertTrue((COMPANION / "README.md").is_file())
        self.assertTrue((COMPANION / "editorial-contract.md").is_file())
        source = self.provenance["source"]
        self.assertEqual(source["repository"], "synanton/ontony")
        self.assertEqual(source["branch"], "book/llm-explained-visually")
        self.assertEqual(source["revision"], "e0e83197c6e4b021e7d43584d152d813fb4c1b4d")
        self.assertEqual(self.provenance["canonical"]["book_sha256"], sha256(COMPANION / "book.md"))
        self.assertEqual(
            self.provenance["canonical"]["metadata_sha256"],
            sha256(COMPANION / "metadata.yaml"),
        )

    def test_technical_body_preserved_and_preface_aligned_with_series(self) -> None:
        marker = "# Part I. The Yard and the Incoming Train"
        self.assertIn(marker, self.book)
        technical_body = marker + self.book.split(marker, 1)[1]
        normalized_body = technical_body.replace(
            "books/companions/llm-explained-visually/",
            "docs/books/llm-explained-visually/",
        )
        current_body_hash = hashlib.sha256(normalized_body.encode("utf-8")).hexdigest()
        # The upstream source hash remains recorded as provenance; reader-feedback
        # editorial changes are tracked separately under canonical/post-migration data.
        self.assertEqual(
            self.provenance["source"]["technical_body_sha256"],
            "77442d81fedf6330b7c919d0db1be40d4c269207d23b33d4534f4bd7047b4098",
        )
        self.assertEqual(self.provenance["canonical"]["technical_body_sha256"], current_body_hash)
        self.assertNotEqual(current_body_hash, self.provenance["source"]["technical_body_sha256"])
        latest_update = self.provenance["post_migration_editorial_updates"][-1]
        self.assertFalse(latest_update["technical_body_preserved"])
        self.assertEqual(latest_update["technical_body_sha256"], current_body_hash)
        self.assertNotIn("docs/books/llm-explained-visually/", self.book)
        self.assertNotIn("Ontony Research", self.book)
        metadata = (COMPANION / "metadata.yaml").read_text(encoding="utf-8")
        self.assertNotIn("Ontony Research", metadata)
        self.assertIn('author: "Andrei Minin"', metadata)
        self.assertIn('email: "aminin@synanton.org"', metadata)
        self.assertIn('publisher: "Andrei Minin"', metadata)
        preface = self.book.split("## About the Book", 1)[0]
        for needle in (
            "# About This Companion",
            "**Author:** Andrei Minin",
            "[aminin@synanton.org](mailto:aminin@synanton.org)",
            "**Series:** Ontology and Knowledge Graph Engineering in Practice",
            "**Publication:** Companion to Volumes I–IV",
            "**Status:** Technical draft",
            "**Edition:** 0.5 · 27 December 2026",
            "**Build date:** 2026-12-27",
        ):
            self.assertIn(needle, preface, needle)

    def test_chapter_figure_and_reference_inventories(self) -> None:
        self.assertEqual(len(self.chapters), 21)
        self.assertEqual([item["number"] for item in self.chapters], list(range(1, 22)))
        self.assertEqual(self.provenance["chapter_inventory"], self.chapters)
        self.assertEqual(len(self.figures), 16)
        self.assertEqual(len({item["id"] for item in self.figures}), 16)
        self.assertEqual(self.provenance["figure_inventory"], self.figures)
        for figure in self.figures:
            for key in ("dot", "svg"):
                asset = COMPANION / figure[key]
                self.assertTrue(asset.is_file(), asset)
                self.assertGreater(asset.stat().st_size, 0, asset)
            ET.fromstring((COMPANION / figure["svg"]).read_text(encoding="utf-8"))
        self.assertEqual(len(self.primary), 28)
        self.assertEqual(len(self.docs), 6)
        self.assertEqual(self.provenance["reference_inventory"]["recommended_primary_sources"], self.primary)
        self.assertEqual(self.provenance["reference_inventory"]["useful_documentation"], self.docs)

    def test_imported_images_links_and_editorial_contract(self) -> None:
        for target in re.findall(r"!\[[^\]]*\]\(([^)\s]+)\)", self.book):
            if target.startswith(("http://", "https://", "data:")):
                continue
            self.assertTrue((COMPANION / target).is_file(), target)
        for label, target in build_books.local_links(self.book):
            path_part = target.split("#", 1)[0]
            if not path_part:
                continue
            self.assertTrue((COMPANION / path_part).resolve().exists(), (label, target))
        for text in (
            "literature-reported",
            "recorded result",
            "reproduced result",
            "evidence-status.md",
            "terminology-and-evidence-contract.md",
            "Volume I",
            "Volume II",
            "Volume III",
            "Volume IV",
            "Independent evolution",
        ):
            self.assertIn(text, self.editorial, text)
        self.assertEqual(build_books.COMPANION_ID, "llm-explained-visually")
        self.assertEqual(build_books.COMPANION_EXPECTED_CHAPTERS, 21)
        self.assertEqual(build_books.COMPANION_EXPECTED_FIGURES, 16)

    def test_experiment_provenance_is_preserved_not_rerun_claim(self) -> None:
        experiments = self.provenance["experiments"]
        self.assertIn("not executed", experiments["status"])
        self.assertEqual(experiments["tokenizer_comparison"]["result_status"], "recorded-result")
        self.assertEqual(experiments["attention_head_probes"]["result_status"], "recorded-result")
        self.assertEqual(experiments["multimodal_token_budget"]["result_status"], "deterministic-parameterized-calculation")
        attention = json.loads(
            (COMPANION / "experiments" / "attention_head_experiment_results.json").read_text(encoding="utf-8")
        )
        tokenizer = json.loads(
            (COMPANION / "experiments" / "tokenizer_experiment_results.json").read_text(encoding="utf-8")
        )
        self.assertIn("607a30d783dfa663caf39e06633721c8d4cfcd7e", json.dumps(attention))
        self.assertIn("tokens_per_char", json.dumps(tokenizer))
        # Recorded result JSON retains historical source-repository path literals.
        self.assertIn("docs/books/llm-explained-visually/", json.dumps(attention))
        self.assertIn("docs/books/llm-explained-visually/", json.dumps(tokenizer))
        for relative in (
            "experiments/README.md",
            "experiments/run_tokenizer_experiment.py",
            "experiments/run_attention_head_experiment.py",
            "experiments/run_multimodal_token_budget.py",
        ):
            text = (COMPANION / relative).read_text(encoding="utf-8")
            self.assertNotIn("docs/books/llm-explained-visually/", text, relative)
        for relative in (
            "experiments/README.md",
            "experiments/run_tokenizer_experiment.py",
            "experiments/run_attention_head_experiment.py",
        ):
            text = (COMPANION / relative).read_text(encoding="utf-8")
            self.assertIn("books/companions/llm-explained-visually/", text, relative)

    def test_all_volume_references_and_release_integration(self) -> None:
        for index_name in (
            "volume-1-generic-demo/index.md",
            "volume-2-synanton/index.md",
            "volume-3-enterprise-context-ecosystem/index.md",
            "volume-4-domain-adaptive-intelligence/index.md",
        ):
            index = SERIES / index_name
            text = index.read_text(encoding="utf-8")
            self.assertIn("companions/llm-explained-visually/book.md", text, index_name)
            for match in re.finditer(r"\[[^\]]+\]\(([^)]+companions/llm-explained-visually/[^)]+)\)", text):
                target = (index.parent / match.group(1)).resolve()
                self.assertTrue(target.exists(), f"{index_name}: {match.group(1)}")
        v4_ch6 = (
            SERIES / "volume-4-domain-adaptive-intelligence" / "chapters" / "06-choosing-specialized-slms.md"
        ).read_text(encoding="utf-8")
        self.assertIn("../../../companions/llm-explained-visually/book.md", v4_ch6)
        self.assertTrue(
            (SERIES / "volume-4-domain-adaptive-intelligence" / "chapters" / "06-choosing-specialized-slms.md")
            .parent.joinpath("../../../companions/llm-explained-visually/book.md").resolve().is_file()
        )
        self.assertTrue(MIGRATION.is_file())
        migration = MIGRATION.read_text(encoding="utf-8")
        self.assertIn("e0e83197c6e4b021e7d43584d152d813fb4c1b4d", migration)
        self.assertIn("16 figures", migration)
        self.assertIn("20 publication assets", migration)
        build_workflow = (ROOT / ".github" / "workflows" / "build-books.yml").read_text(encoding="utf-8")
        release_workflow = (ROOT / ".github" / "workflows" / "release-books.yml").read_text(encoding="utf-8")
        self.assertIn("llm-explained-visually", build_workflow)
        self.assertIn("20 publication outputs", build_workflow)
        self.assertIn("llm-explained-visually", release_workflow)
        self.assertIn("validate_release_manifest.py", release_workflow)
        self.assertIn("--assets-dir release-assets", release_workflow)
        self.assertIn("companions", (ROOT / "publishers" / "build_books.py").read_text(encoding="utf-8"))

    def test_reader_feedback_title_section_math_and_diagram(self) -> None:
        title = "LLMs as a Rail Yard — Explained Visually"
        self.assertEqual(build_books.COMPANION_TITLE, title)
        self.assertEqual(self.provenance["title"], title)
        metadata = (COMPANION / "metadata.yaml").read_text(encoding="utf-8")
        self.assertIn(f'title: "{title}"', metadata)
        self.assertIn("## 1. The Rail Yard as a Model of an LLM Transformer", self.book)
        self.assertNotIn("The Yard as a Model of a Computing System", self.book)
        self.assertIn("not every component of a production LLM system", self.book)
        render_source = inspect.getsource(build_books.build_companion_formats)
        self.assertGreaterEqual(render_source.count('"--mathml"'), 2)
        dot = (COMPANION / "assets" / "diagrams" / "initially-uncommitted-heads.dot").read_text(encoding="utf-8")
        svg = (COMPANION / "assets" / "diagrams" / "initially-uncommitted-heads.svg").read_text(encoding="utf-8")
        self.assertIn("<SUB>", dot)
        self.assertIn("<SUP>", dot)
        self.assertIn('baseline-shift="sub"', svg)
        self.assertIn('baseline-shift="super"', svg)


if __name__ == "__main__":
    unittest.main()
