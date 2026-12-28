import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOOKS = ROOT / "books"
SERIES = BOOKS / "ontology-kg-in-practice-series"
SHARED = SERIES / "shared"
COMPANION = BOOKS / "companions" / "llm-explained-visually"
MIGRATION = BOOKS / "migration"
LINK_RE = re.compile(r'(?<!!)\[([^\]]+)\]\(([^)\s]+)(?:\s+"[^"]*")?\)')
SCENARIO_RE = re.compile(r"\bscn-[a-z0-9]+-[a-z0-9-]+-v[0-9]+\b")


def markdown_files(include_migration: bool = True) -> list[Path]:
    files = [p for p in BOOKS.rglob("*.md") if "diagrams/build" not in p.as_posix()]
    if not include_migration:
        files = [p for p in files if MIGRATION not in p.parents]
    files.extend([ROOT / "README.md", ROOT / "PUBLICATION.md"])
    return sorted(set(files))


def links_without_fences(text: str):
    in_fence = False
    fence = ""
    for line_no, line in enumerate(text.splitlines(), 1):
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            if not in_fence:
                in_fence = True
                fence = stripped[:3]
            elif stripped[:3] == fence:
                in_fence = False
            continue
        if in_fence:
            continue
        for match in LINK_RE.finditer(line):
            yield line_no, match.group(1), match.group(2).strip()


class CrossVolumeConsistencyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.registry = json.loads((SHARED / "identity-registry.json").read_text(encoding="utf-8"))
        cls.scenario_ids = {item["scenario_id"] for item in cls.registry["scenarios"]}

    def test_all_internal_cross_volume_links_resolve(self) -> None:
        broken = []
        for path in markdown_files():
            text = path.read_text(encoding="utf-8")
            for line_no, label, target in links_without_fences(text):
                if target.startswith(("http://", "https://", "mailto:", "#", "data:")):
                    continue
                path_part = target.split("#", 1)[0].split("?", 1)[0]
                if not path_part:
                    continue
                resolved = (path.parent / path_part).resolve()
                if not resolved.exists():
                    broken.append((str(path.relative_to(ROOT)), line_no, label, target))
        self.assertEqual(broken, [])

    def test_public_manuscripts_contain_no_local_absolute_paths(self) -> None:
        for path in markdown_files(include_migration=True):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("/home/", text, str(path.relative_to(ROOT)))
            self.assertNotRegex(text, r"~/workspace/", str(path.relative_to(ROOT)))

    def test_internal_product_strategy_is_not_published(self) -> None:
        forbidden = (
            "Internal product statement",
            "The right first promise",
            "Insurance Knowledge Intelligence turns fragmented",
            "Expansion path",
            "commercial differentiation claims",
        )
        for path in markdown_files(include_migration=False):
            text = path.read_text(encoding="utf-8")
            for phrase in forbidden:
                self.assertNotIn(phrase, text, f"{path.relative_to(ROOT)}: {phrase}")

    def test_ownership_matrix_report_and_series_map_exist(self) -> None:
        matrix = (MIGRATION / "chapter-ownership-matrix.md").read_text(encoding="utf-8")
        report = (MIGRATION / "cross-volume-consistency-report.md").read_text(encoding="utf-8")
        series_plan = (SERIES / "series-plan.md").read_text(encoding="utf-8")
        for required in (
            "Publication-level ownership",
            "Concept-level ownership matrix",
            "Reader-path ownership checks",
            "LLMs as a Rail Yard — Explained Visually",
            "Volume I",
            "Volume II",
            "Volume III",
            "Volume IV",
        ):
            self.assertIn(required, matrix, required)
        for required in (
            "Concept ownership audit",
            "Reader-path audit",
            "Shared terminology",
            "Technical consistency",
            "Evidence integrity",
            "Cross-references",
            "Publication quality",
            "Release integrity",
            "Publication boundaries",
        ):
            self.assertIn(required, report, required)
        for required in ("Series map (reader-facing)", "Representative reader journeys", "LLMs as a Rail Yard — Explained Visually"):
            self.assertIn(required, series_plan, required)

    def test_shared_terminology_and_evidence_labels_are_consistent(self) -> None:
        evidence_status = (SHARED / "evidence-status.md").read_text(encoding="utf-8")
        chapter_contract = (SHARED / "chapter-contract.md").read_text(encoding="utf-8")
        terminology = (SHARED / "terminology-and-evidence-contract.md").read_text(encoding="utf-8")
        v2_index = (SERIES / "volume-2-synanton" / "index.md").read_text(encoding="utf-8")
        companion_contract = (COMPANION / "editorial-contract.md").read_text(encoding="utf-8")
        for text in (evidence_status, chapter_contract):
            self.assertIn("Reproduced result", text)
        self.assertIn("Volume I teaching profile (`nfc-lf-v1`)", terminology)
        self.assertIn("not a shared offset unit", terminology)
        self.assertIn("developer-walkthrough workflow labels", v2_index)
        self.assertIn("supplement—and do not replace—the shared claim evidence labels", v2_index)
        for label in ("primary research", "research synthesis", "recorded result", "reproduced result"):
            self.assertIn(label, companion_contract, label)
        self.assertIn("literature-reported", companion_contract)

    def test_identity_and_experiment_consistency(self) -> None:
        chapter_text = []
        for path in sorted(
            list((SERIES / "volume-1-generic-demo" / "chapters").glob("*.md"))
            + list((SERIES / "volume-2-synanton" / "chapters").glob("*.md"))
            + list((SERIES / "volume-4-domain-adaptive-intelligence" / "chapters").glob("*.md"))
        ):
            chapter_text.append((path, path.read_text(encoding="utf-8")))
        for path, text in chapter_text:
            for scenario_id in SCENARIO_RE.findall(text):
                self.assertIn(scenario_id, self.scenario_ids, f"{path.name}: {scenario_id}")
        v2_ch19 = (SERIES / "volume-2-synanton" / "chapters" / "19-experimental-evidence.md").read_text(encoding="utf-8")
        v4_ch14 = (
            SERIES / "volume-4-domain-adaptive-intelligence" / "chapters" / "14-evaluation-and-error-analysis.md"
        ).read_text(encoding="utf-8")
        self.assertIn("distinct versioned experiments", v2_ch19)
        self.assertIn("distinct versioned experiments", v4_ch14)
        self.assertIn("Recorded result — not independently reproduced in this book", v4_ch14)
        provenance = json.loads((COMPANION / "PROVENANCE.json").read_text(encoding="utf-8"))
        self.assertEqual(provenance["experiments"]["tokenizer_comparison"]["result_status"], "recorded-result")
        self.assertEqual(provenance["experiments"]["attention_head_probes"]["result_status"], "recorded-result")
        self.assertEqual(
            provenance["experiments"]["multimodal_token_budget"]["result_status"],
            "deterministic-parameterized-calculation",
        )

    def test_owner_links_for_companion_and_cross_volume_boundaries(self) -> None:
        for index_name in (
            "volume-1-generic-demo/index.md",
            "volume-2-synanton/index.md",
            "volume-3-enterprise-context-ecosystem/index.md",
            "volume-4-domain-adaptive-intelligence/index.md",
        ):
            text = (SERIES / index_name).read_text(encoding="utf-8")
            self.assertIn("companions/llm-explained-visually/book.md", text, index_name)
            self.assertIn("companions/llm-explained-visually/editorial-contract.md", text, index_name)
        ch19 = (SERIES / "volume-2-synanton" / "chapters" / "19-experimental-evidence.md").read_text(encoding="utf-8")
        self.assertIn("../../../companions/llm-explained-visually/book.md", ch19)
        self.assertIn("volume-4-domain-adaptive-intelligence/chapters/14-evaluation-and-error-analysis.md", ch19)
        for chapter_name in (
            "07-teacher-hitl-source-rights.md",
            "16-security-derived-knowledge.md",
            "17-ontology-retrieval-enterprise-rag.md",
            "19-experimental-evidence.md",
            "22-insurance-developer-guide.md",
        ):
            text = (SERIES / "volume-2-synanton" / "chapters" / chapter_name).read_text(encoding="utf-8")
            self.assertIn("volume-3-enterprise-context-ecosystem/index.md", text, chapter_name)


if __name__ == "__main__":
    unittest.main()
