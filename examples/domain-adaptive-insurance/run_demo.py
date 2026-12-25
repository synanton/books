#!/usr/bin/env python3
"""Validate the synthetic Domain Adaptive Intelligence capstone fixtures."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"


def load_json(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def load_jsonl(name: str) -> list[dict]:
    return [json.loads(line) for line in (DATA / name).read_text(encoding="utf-8").splitlines() if line.strip()]


def validate() -> dict:
    source = (DATA / "policy_packet.txt").read_text(encoding="utf-8")
    parse = load_json("parse_evidence.json")
    candidates = load_jsonl("candidates.jsonl")
    teacher = load_json("teacher_response.json")
    review = load_json("review_event.json")
    dataset = load_json("dataset_card.json")
    evaluation = load_json("evaluation_report.json")
    registry = load_json("registry_release.json")

    pages = {page["page"]: page for page in parse["pages"]}
    for page in pages.values():
        assert page["text"].strip() in source or page["text"].splitlines()[0] in source
    assert parse["parser"]["version"]
    assert any(w["code"] == "OCR_LOW_CONFIDENCE_TOKEN" for w in pages[3]["warnings"])

    accepted = [c for c in candidates if c["status"] == "FOUND"]
    conflicts = [c for c in candidates if c["status"] == "CONFLICT"]
    assert len(accepted) == 4
    assert len(conflicts) == 1 and conflicts[0]["field"] == "floodExclusion"
    assert conflicts[0]["route"] == "HUMAN_REVIEW"
    for candidate in accepted:
        assert candidate["evidence"], candidate["field"]
        for ev in candidate["evidence"]:
            assert ev["page"] in pages
            assert ev["quote"] in pages[ev["page"]]["text"], (candidate["field"], ev["quote"])
    coverage = next(c for c in accepted if c["field"] == "coverageLimit")
    ev = coverage["evidence"][0]
    row = pages[1]["table"]["rows"][ev["row"]]
    assert row[0] == ev["coverage"] == "Commercial General Liability"
    assert row[1] in ev["quote"]
    assert coverage["value"] == {"amount": 2500000, "currency": "USD"}

    assert teacher["validation"]["disposition"] == "SILVER_REVIEW"
    assert teacher["response"]["status"] == "AMBIGUOUS"
    assert teacher["response"]["value"] is None
    assert "location zone" in teacher["response"]["reason"].lower()

    assert review["reviewer"]["authority"] == "high-impact-scope"
    assert review["decision"] == "GOLD_EDIT"
    assert review["reasonCodes"] == ["MISSING_LOCATION_ZONE"]
    assert review["requiresSecondReview"] is True
    for ev in review["evidenceUsed"]:
        assert ev["quote"] in pages[ev["page"]]["text"]

    seen_groups: dict[str, str] = {}
    for split, item in dataset["splits"].items():
        for group in item["groups"]:
            assert group not in seen_groups, (group, seen_groups[group], split)
            seen_groups[group] = split
    assert all(c["result"] == "pass" for c in dataset["leakageChecks"])

    baseline = {r["metric"]: r["baseline"] for r in evaluation["results"]}
    candidate = {r["metric"]: r["candidate"] for r in evaluation["results"]}
    assert candidate["fieldF1"] > baseline["fieldF1"]
    assert candidate["evidenceSupport"] > baseline["evidenceSupport"]
    assert candidate["highRiskFalsePositiveRate"] <= 0.02
    assert candidate["newTemplateFieldF1"] >= 0.85
    assert all(g["result"] == "pass" for g in evaluation["gates"])

    assert all(v == "approved" for v in registry["approvals"].values())
    assert registry["rollback"]["tested"] is True
    assert registry["dataset"] == dataset["datasetId"]

    return {
        "status": "passed",
        "source_sha256": hashlib.sha256(source.encode()).hexdigest(),
        "pages": len(pages),
        "accepted_fields": [c["field"] for c in accepted],
        "review_fields": [c["field"] for c in conflicts],
        "dataset": dataset["datasetId"],
        "evaluation": evaluation["evaluationReportId"],
        "release": registry["releaseId"],
        "checks": {
            "evidence_spans_resolved": sum(len(c["evidence"]) for c in accepted),
            "high_impact_conflict_not_published": True,
            "dataset_leakage_checks": len(dataset["leakageChecks"]),
            "evaluation_gates": len(evaluation["gates"]),
            "release_approvals": len(registry["approvals"]),
        },
        "limitations": [
            "Synthetic fixtures only; not a production Synanton deployment or insurer compliance claim.",
            "Evaluation numbers are illustrative teaching data.",
            "External teacher/model behavior is represented by recorded synthetic fixtures, not live calls.",
        ],
    }


if __name__ == "__main__":
    BUILD = ROOT / "build"
    BUILD.mkdir(exist_ok=True)
    report = validate()
    (BUILD / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("PASS: Domain Adaptive Intelligence synthetic capstone fixtures")
    print(f"- Accepted fields: {', '.join(report['accepted_fields'])}")
    print(f"- Review fields: {', '.join(report['review_fields'])}")
    print(f"- Dataset: {report['dataset']}; release: {report['release']}")
    print(f"- Report: {BUILD / 'report.json'}")
