#!/usr/bin/env python3
"""Audit cross-chapter document/field/dataset/model consistency for Volume IV."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
V4 = (
    ROOT
    / "books"
    / "ontology-kg-in-practice-series"
    / "volume-4-domain-adaptive-intelligence"
)
CHAPTERS = V4 / "chapters"
SCHEMAS = ROOT / "books" / "ontology-kg-in-practice-series" / "shared" / "schemas"
IDENTITY_REGISTRY = (
    ROOT / "books" / "ontology-kg-in-practice-series" / "shared" / "identity-registry.json"
)
DIAGRAM = (
    ROOT
    / "books"
    / "ontology-kg-in-practice-series"
    / "shared"
    / "diagrams"
    / "v4-artifact-handoffs.dot"
)


def _load_identity_sets() -> tuple[set[str], set[str], set[str]]:
    registry = json.loads(IDENTITY_REGISTRY.read_text(encoding="utf-8"))
    published_documents: set[str] = set()
    all_registered_documents: set[str] = set()
    for scenario in registry["scenarios"]:
        scenario_documents = {document["document_id"] for document in scenario["documents"]}
        all_registered_documents.update(scenario_documents)
        if scenario["status"] == "published-example":
            published_documents.update(scenario_documents)
    for fixture in registry.get("unassigned_volume_local_fixtures", []):
        published_documents.update(fixture["ids"])
        all_registered_documents.update(fixture["ids"])
    permitted_aliases: set[str] = set()
    retired_aliases: set[str] = set()
    for alias in registry.get("historical_document_aliases", []):
        literal = alias["literal"]
        all_registered_documents.add(literal)
        if alias.get("permitted_in_chapters"):
            permitted_aliases.add(literal)
        else:
            retired_aliases.add(literal)
    return (
        published_documents | permitted_aliases,
        all_registered_documents,
        retired_aliases,
    )


ALLOWED_DOC_IDS, REGISTERED_DOC_IDS, RETIRED_DOC_IDS = _load_identity_sets()
ALLOWED_DATASETS = {"ds-2026-12-22", "ds-2026-12-23", "ds-2027-01-15"}
ALLOWED_MODEL_VERSIONS = {"4.1.3", "4.2.0", "4.3.0", "4.3.0-rc1"}
CANONICAL_FIELDS = {
    "policyNumber", "insuredName", "effectivePeriod",
    "coverageLimit", "waterDamageCoverage",
}
REQUIRED_SCHEMA_FILES = {
    "README.md",
    "evidence-ref.schema.json",
    "task-contract.schema.json",
    "extraction-result.schema.json",
}
DOC_RE = re.compile(r"\bdoc-\d{5}\b")
DATASET_RE = re.compile(r"\bds-\d{4}-\d{2}-\d{2}\b")
MODEL_RE = re.compile(r"policy-slm@(\d+\.\d+\.\d+(?:-rc\d+)?)")
NONCANONICAL_MODEL_RE = re.compile(r"policy-slm-\d+\.\d+\.\d+(?:-rc\d+)?")


def main() -> int:
    errors: list[str] = []
    chapter_files = sorted(CHAPTERS.glob("*.md"))
    if len(chapter_files) != 20:
        errors.append(f"expected 20 chapters; found {len(chapter_files)}")
    texts = {path.name: path.read_text(encoding="utf-8") for path in chapter_files}

    doc_counts: dict[str, int] = {}
    dataset_counts: dict[str, int] = {}
    model_versions: set[str] = set()
    all_text = "\n".join(texts.values())

    for name, text in texts.items():
        for doc_id in DOC_RE.findall(text):
            doc_counts[doc_id] = doc_counts.get(doc_id, 0) + 1
            if doc_id in RETIRED_DOC_IDS:
                errors.append(f"{name}: retired document alias {doc_id} is not permitted in chapters")
            elif doc_id not in ALLOWED_DOC_IDS:
                errors.append(f"{name}: unexpected document ID {doc_id}")
        for registered_id in sorted(REGISTERED_DOC_IDS - ALLOWED_DOC_IDS - RETIRED_DOC_IDS):
            if re.search(rf"(?<![A-Za-z0-9_-]){re.escape(registered_id)}(?![A-Za-z0-9_-])", text):
                errors.append(
                    f"{name}: registered document alias {registered_id} is not permitted in published chapters"
                )
        for dataset in DATASET_RE.findall(text):
            dataset_counts[dataset] = dataset_counts.get(dataset, 0) + 1
            if dataset not in ALLOWED_DATASETS:
                errors.append(f"{name}: unexpected dataset version {dataset}")
        for match in MODEL_RE.finditer(text):
            version = match.group(1)
            model_versions.add(version)
            if version not in ALLOWED_MODEL_VERSIONS:
                errors.append(f"{name}: unexpected policy-slm version {version}")
        for line in text.splitlines():
            for match in NONCANONICAL_MODEL_RE.finditer(line):
                # Release IDs and adapter paths intentionally use hyphenated names.
                if any(marker in line for marker in ("releaseId", "eventId", "adapters/")):
                    continue
                errors.append(
                    f"{name}: model identifier should use policy-slm@version: {match.group(0)}"
                )

    if "doc-00421" not in doc_counts:
        errors.append("canonical document doc-00421 is missing")
    for chapter_name in (
        "01-domain-adaptive-intelligence.md",
        "02-documents-as-multimodal-evidence.md",
        "05-schema-guided-extraction.md",
        "19-deterministic-dispatch-corpus-intelligence.md",
        "20-adaptive-insurance-capstone.md",
    ):
        if "doc-00421" not in texts.get(chapter_name, ""):
            errors.append(f"{chapter_name}: canonical doc-00421 example missing")
    for field in sorted(CANONICAL_FIELDS):
        if field not in all_text:
            errors.append(f"canonical field {field!r} missing from Volume IV chapters")
    if "coverage_limit_cgl" in all_text:
        errors.append("stale field alias coverage_limit_cgl remains in Volume IV")

    for filename in sorted(REQUIRED_SCHEMA_FILES):
        if not (SCHEMAS / filename).is_file():
            errors.append(f"shared schema file missing: {filename}")

    if not DIAGRAM.is_file():
        errors.append(f"artifact handoff diagram source missing: {DIAGRAM.relative_to(ROOT)}")
    else:
        dot = DIAGRAM.read_text(encoding="utf-8")
        mentioned: set[int] = set()
        for token in re.findall(r"\bCh(\d+)(?:–Ch?(\d+))?", dot):
            start = int(token[0])
            end = int(token[1]) if token[1] else start
            if 1 <= start <= end <= 20:
                mentioned.update(range(start, end + 1))
        missing = sorted(set(range(1, 21)) - mentioned)
        if missing:
            errors.append(
                "artifact handoff diagram missing chapter(s): "
                + ", ".join(f"Ch{number}" for number in missing)
            )
        if dot.count("Introduced:") < 9 or dot.count("Consumed:") < 9:
            errors.append("artifact handoff diagram must label introduced/consumed chapters")
        ch1 = texts.get("01-domain-adaptive-intelligence.md", "")
        if "v4-artifact-handoffs.svg" not in ch1:
            errors.append("Chapter 1 does not embed the artifact handoff diagram")
        if "v4-artifact-handoffs.dot" not in ch1:
            errors.append("Chapter 1 does not cite the artifact handoff diagram source")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(
            f"Volume IV cross-chapter consistency audit failed with {len(errors)} error(s).",
            file=sys.stderr,
        )
        return 1

    print(
        "Volume IV cross-chapter consistency audit passed: "
        f"{len(chapter_files)} chapters, {len(doc_counts)} document IDs, "
        f"{len(dataset_counts)} dataset versions, {len(model_versions)} model versions, "
        f"{len(CANONICAL_FIELDS)} canonical fields."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
