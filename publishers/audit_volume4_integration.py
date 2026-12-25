#!/usr/bin/env python3
"""Final Volume IV integration gate: consistency, schemas, labs and capstone."""

from __future__ import annotations

import contextlib
import io
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "publishers"))

import audit_volume4_consistency  # noqa: E402
import schema_validation  # noqa: E402

V4 = ROOT / "books" / "ontology-kg-in-practice-series" / "volume-4-domain-adaptive-intelligence"
CHAPTERS = V4 / "chapters"
EXAMPLES = ROOT / "examples"
COMPANION_LABS = {
    "generic-insurance": ["run_demo.py"],
    "enterprise-context-ecosystem": ["run_lab.py"],
    "domain-adaptive-insurance": ["run_lifecycle.py", "run_dispatch_lab.py", "run_demo.py"],
}
CH20_REQUIRED_ARTIFACTS = [
    "doc-00421", "ds-2026-12-22", "ds-2027-01-15",
    "policy-slm@4.2.0", "policy-slm@4.3.0-rc1", "policy-slm@4.3.0",
    "eval-report-2027-01-20-01", "rel-2027-01-20-policy-slm-4.3.0",
    "rev-00421-008", "v4-capstone-service.svg", "v4-capstone-sequence.svg",
]
CH20_EARLIER_ECHOES = [
    "doc-00421", "ds-2026-12-22", "ds-2027-01-15",
    "policy-slm@4.2.0", "policy-slm@4.3.0-rc1", "eval-report-2027-01-20-01",
]
JSON_FENCE_RE = re.compile(r"```json\n(.*?)\n```", re.DOTALL)


def collect_errors() -> list[str]:
    errors: list[str] = []
    chapter_files = sorted(CHAPTERS.glob("*.md"))
    if len(chapter_files) != 20:
        errors.append(f"expected 20 chapters; found {len(chapter_files)}")
    texts = {path.name: path.read_text(encoding="utf-8") for path in chapter_files}

    # 1) Cross-chapter consistency audit (canonical IDs/versions/fields/diagram).
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        consistency_rc = audit_volume4_consistency.main()
    if consistency_rc != 0:
        errors.append("cross-chapter consistency audit failed")

    # 2) Schema fixtures and JSON example syntax.
    schema_errors = schema_validation.validate_examples()
    errors.extend(f"schema validation: {error}" for error in schema_errors)
    json_count = 0
    for name, text in texts.items():
        for index, match in enumerate(JSON_FENCE_RE.finditer(text), 1):
            json_count += 1
            try:
                json.loads(match.group(1))
            except json.JSONDecodeError as exc:
                errors.append(f"{name} JSON block {index}: {exc}")

    # 3) Companion labs have prerequisites, expected outputs and verification docs.
    for lab, scripts in COMPANION_LABS.items():
        lab_dir = EXAMPLES / lab
        readme = lab_dir / "README.md"
        verification = lab_dir / "VERIFICATION.md"
        if not readme.is_file():
            errors.append(f"{lab}: missing README.md")
            continue
        if not verification.is_file():
            errors.append(f"{lab}: missing VERIFICATION.md")
        readme_text = readme.read_text(encoding="utf-8")
        verification_text = verification.read_text(encoding="utf-8") if verification.is_file() else ""
        combined = readme_text + "\n" + verification_text
        for script in scripts:
            if not (lab_dir / script).is_file():
                errors.append(f"{lab}: missing script {script}")
        if "prerequisite" not in readme_text.lower():
            errors.append(f"{lab}: README missing Prerequisites guidance")
        if "expected" not in readme_text.lower():
            errors.append(f"{lab}: README missing expected outputs/outcomes")
        if "verification" not in readme_text.lower() and "VERIFICATION.md" not in readme_text:
            errors.append(f"{lab}: README missing verification instructions")
        if not ("command" in verification_text.lower() or "run" in verification_text.lower()):
            errors.append(f"{lab}: VERIFICATION missing commands/run instructions")
        if not ("result" in verification_text.lower() or "expected" in verification_text.lower()):
            errors.append(f"{lab}: VERIFICATION missing recorded/expected results")
        if "limit" not in combined.lower():
            errors.append(f"{lab}: missing explicit limitations/simulation boundary")

    # 4) Chapter 20 corresponds to canonical artifacts from earlier chapters.
    ch20 = texts.get("20-adaptive-insurance-capstone.md", "")
    if not ch20:
        errors.append("Chapter 20 missing")
    else:
        for token in CH20_REQUIRED_ARTIFACTS:
            if token not in ch20:
                errors.append(f"Chapter 20 missing canonical artifact {token}")
        earlier = "\n".join(
            text for name, text in texts.items()
            if name != "20-adaptive-insurance-capstone.md"
        )
        for token in CH20_EARLIER_ECHOES:
            if token not in earlier:
                errors.append(f"Chapter 20 artifact not established earlier: {token}")
        lowered = ch20.lower()
        for term in ("simulation", "synthetic", "illustrative", "production"):
            if term not in lowered:
                errors.append(f"Chapter 20 missing explicit production/simulation boundary term: {term}")
        for heading in ("Integration test walkthrough", "API contracts", "Failure injection", "Operational metrics"):
            if heading.lower() not in lowered:
                errors.append(f"Chapter 20 missing integration section: {heading}")

    return errors


def main() -> int:
    errors = collect_errors()
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(
            f"Volume IV final integration gate failed with {len(errors)} error(s).",
            file=sys.stderr,
        )
        return 1
    chapter_files = sorted(CHAPTERS.glob("*.md"))
    schema_examples = sorted(
        (ROOT / "books" / "ontology-kg-in-practice-series" / "shared" / "schemas" / "examples").glob("*.json")
    )
    print(
        "Volume IV final integration gate passed: "
        f"{len(chapter_files)} chapters, {len(schema_examples)} schema fixtures, "
        f"{len(COMPANION_LABS)} companion labs, end-to-end capstone artifacts and simulation boundary verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
