#!/usr/bin/env python3
"""Audit Volume IV citations, source catalog, and claim-register consistency."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "knowledge-base" / "sources" / "source-catalog.jsonl"
CLAIMS = ROOT / "knowledge-base" / "claims" / "claim-register.jsonl"
V4_CHAPTERS = ROOT / "books" / "ontology-kg-in-practice-series" / "volume-4-domain-adaptive-intelligence" / "chapters"
CITATION_RE = re.compile(r"\[([A-Z][A-Z0-9]+(?:-[A-Z0-9]+)+)\]")
V4_SOURCE_IDS = {
    "RES-DOCUSIGN-SLM", "RES-SNORKEL-DISTILL", "RES-SNORKEL-PROGRAMMATIC",
    "RES-SLIMDOC", "RES-LAYOUTLMV3", "RES-DONUT", "RES-LORA", "RES-QLORA",
    "DOC-HF-PEFT", "STD-NIST-GENAI", "DOC-MLFLOW-REGISTRY", "DOC-MLFLOW-EVAL",
    "RES-DATASHEETS", "RES-RAGAS",
    "RES-DOCUSIGN-SCALE-ARCH", "RES-DOCUSIGN-CUSTOM-EXTRACTIONS",
    "RES-OCTUS-DOC-PIPELINE", "RES-TDS-DOC-INTEL", "RES-DOCPARSING-SURVEY-2026",
    "RES-STRUCTURED-IE-2024", "RES-SCORE-2024", "RES-MULTICRITIQUE-2025",
    "RES-SIPF-2025", "RES-REFINE-JUDGE-2025", "RES-VDS-TTT-2025",
    "RES-MADP-2026", "RES-DATA-CENTRIC-SLM-2025",
}


def read_jsonl(path: Path) -> list[dict]:
    if not path.is_file():
        raise SystemExit(f"missing registry: {path}")
    records = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise SystemExit(f"{path}:{number}: invalid JSON: {exc}") from exc
    return records


def strip_code_fences(text: str) -> str:
    output = []
    fenced = False
    marker = ""
    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            candidate = stripped[:3]
            if not fenced:
                fenced = True
                marker = candidate
            elif candidate == marker:
                fenced = False
            output.append("")
            continue
        output.append("" if fenced else line)
    return "\n".join(output)


def main() -> int:
    errors: list[str] = []
    sources = read_jsonl(CATALOG)
    claims = read_jsonl(CLAIMS)

    source_ids: set[str] = set()
    for source in sources:
        sid = source.get("source_id")
        if not sid:
            errors.append("source catalog record missing source_id")
            continue
        if sid in source_ids:
            errors.append(f"duplicate source_id: {sid}")
        source_ids.add(sid)
        for key in ("type", "name", "authority"):
            if not source.get(key):
                errors.append(f"source {sid}: missing {key}")

    claim_ids: set[str] = set()
    claim_source_ids: set[str] = set()
    for claim in claims:
        cid = claim.get("claim_id")
        if not cid:
            errors.append("claim record missing claim_id")
            continue
        if cid in claim_ids:
            errors.append(f"duplicate claim_id: {cid}")
        claim_ids.add(cid)
        if not claim.get("claim") or not claim.get("verification_status"):
            errors.append(f"claim {cid}: missing claim or verification_status")
        for sid in claim.get("source_ids", []):
            claim_source_ids.add(sid)
            if sid not in source_ids:
                errors.append(f"claim {cid}: unknown source_id {sid}")

    missing_v4_sources = sorted(V4_SOURCE_IDS - source_ids)
    if missing_v4_sources:
        errors.append(f"Volume IV catalog sources missing: {missing_v4_sources}")

    chapter_files = sorted(V4_CHAPTERS.glob("*.md"))
    if len(chapter_files) != 21:
        errors.append(f"expected 21 Volume IV chapters; found {len(chapter_files)}")

    cited_all: set[str] = set()
    for path in chapter_files:
        text = path.read_text(encoding="utf-8")
        marker = "\n## References"
        if marker not in text:
            errors.append(f"{path.name}: missing References section")
            continue
        body, refs = text.rsplit(marker, 1)
        body_cites = set(CITATION_RE.findall(strip_code_fences(body)))
        ref_cites = set(CITATION_RE.findall(refs))
        cited_all |= body_cites | ref_cites
        if not body_cites:
            errors.append(f"{path.name}: no bracketed citations in body")
        if not ref_cites:
            errors.append(f"{path.name}: no bracketed source IDs in References")
        missing_refs = sorted(body_cites - ref_cites)
        if missing_refs:
            errors.append(f"{path.name}: citations missing from References: {missing_refs}")
        unresolved = sorted((body_cites | ref_cites) - source_ids)
        if unresolved:
            errors.append(f"{path.name}: unresolved source IDs: {unresolved}")

    uncited_v4 = sorted(V4_SOURCE_IDS - cited_all)
    if uncited_v4:
        errors.append(f"Volume IV source catalog entries never cited: {uncited_v4}")

    unclaimed_v4 = sorted(V4_SOURCE_IDS - claim_source_ids)
    if unclaimed_v4:
        errors.append(f"Volume IV source entries without claim-register coverage: {unclaimed_v4}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"Volume IV evidence audit failed with {len(errors)} error(s).", file=sys.stderr)
        return 1

    print(
        "Volume IV evidence audit passed: "
        f"{len(chapter_files)} chapters, {len(cited_all)} cited IDs, "
        f"{len(V4_SOURCE_IDS)} Volume IV sources, {len(claims)} claim records."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
