#!/usr/bin/env python3
"""Run the synthetic Volume IV lifecycle from SLM to model promotion.

This is a deterministic local fixture simulation, not a model training run.
Each stage writes an artifact and the next stage validates the prior stage's
version/evidence links before proceeding.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
BUILD = ROOT / "build" / "lifecycle"


class LifecycleError(ValueError):
    pass


def load_json(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def load_jsonl(name: str) -> list[dict]:
    return [json.loads(line) for line in (DATA / name).read_text(encoding="utf-8").splitlines() if line.strip()]


def digest_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def write_artifact(name: str, payload: dict | list) -> dict:
    BUILD.mkdir(parents=True, exist_ok=True)
    path = BUILD / name
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    path.write_text(text, encoding="utf-8")
    return {"file": str(path.relative_to(ROOT)), "sha256": digest_text(text)}


def simulate_slm_extraction(parse: dict) -> list[dict]:
    """Deterministic stand-in for a specialized SLM extraction pass."""

    pages = {page["page"]: page for page in parse["pages"]}
    page1 = pages[1]["text"]
    candidates = []

    def field(name: str, value, pattern: str, criticality: str) -> dict:
        match = re.search(pattern, page1, re.MULTILINE)
        if not match:
            return {"field": name, "value": None, "status": "NOT_FOUND", "evidence": [], "criticality": criticality}
        quote = match.group(0).strip()
        return {
            "field": name,
            "value": value,
            "status": "FOUND",
            "evidence": [{"page": 1, "quote": quote}],
            "criticality": criticality,
        }

    candidates.append(field("policyNumber", "PL-2048", r"^Policy Number:\s*(PL-\d{4})$", "low"))
    candidates.append(field("insuredName", "Northstar Manufacturing GmbH", r"^Insured:\s*(.+)$", "low"))
    period = field("effectivePeriod", {"start": "2026-01-01", "end": "2026-12-31"}, r"^Policy Period:\s*(.+)$", "medium")
    candidates.append(period)

    table = pages[1]["table"]
    row_index = next(i for i, row in enumerate(table["rows"]) if row[0] == "Commercial General Liability")
    row = table["rows"][row_index]
    candidates.append({
        "field": "coverageLimit",
        "value": {"amount": 2_500_000, "currency": "USD"},
        "status": "FOUND",
        "evidence": [{"page": 1, "tableId": table["tableId"], "row": row_index, "coverage": row[0], "quote": "Commercial General Liability | " + row[1]}],
        "criticality": "medium",
    })

    flood_evidence = [
        {"page": 2, "quote": "Endorsement END-7: Flood damage is excluded for locations outside Zone X."},
        {"page": 3, "quote": "Water damage caused by seepage is excluded unless caused by a sudden pipe burst."},
    ]
    for ev in flood_evidence:
        if ev["quote"] not in pages[ev["page"]]["text"]:
            raise LifecycleError(f"source evidence quote not found: {ev}")
    candidates.append({
        "field": "floodExclusion",
        "value": None,
        "status": "CONFLICT",
        "evidence": flood_evidence,
        "criticality": "high",
        "reason": "missing location zone; endorsement and seepage exception both relevant",
        "route": "HUMAN_REVIEW",
    })
    return candidates


def validate_teacher(teacher: dict, candidates: list[dict]) -> dict:
    conflict_fields = {c["field"] for c in candidates if c["status"] == "CONFLICT"}
    if teacher.get("field") not in conflict_fields:
        raise LifecycleError("teacher escalation must target a conflict field")
    response = teacher.get("response", {})
    if response.get("status") not in {"AMBIGUOUS", "CONFLICT", "NOT_FOUND", "ABSTAIN"}:
        raise LifecycleError("teacher must not force a value for unresolved conflict")
    if response.get("value") is not None:
        raise LifecycleError("unresolved teacher candidate must not contain a value")
    if teacher.get("validation", {}).get("disposition") != "SILVER_REVIEW":
        raise LifecycleError("teacher output must remain SILVER_REVIEW until human adjudication")
    return teacher


def validate_review(review: dict, candidates: list[dict], pages: dict[int, dict]) -> dict:
    if review.get("reviewer", {}).get("role") not in {"insurance-expert", "policy-owner", "domain-steward"}:
        raise LifecycleError("reviewer role lacks domain authority")
    if not review.get("reviewer", {}).get("authority"):
        raise LifecycleError("review event missing authority scope")
    if review.get("taskId") is None:
        raise LifecycleError("review event missing task link")
    target = next((c for c in candidates if c["field"] == review.get("field")), None)
    if target is None or target.get("status") != "CONFLICT":
        raise LifecycleError("review must target a conflicting candidate")
    if review.get("decision") not in {"GOLD_ACCEPT", "GOLD_EDIT", "AMBIGUOUS", "REJECT"}:
        raise LifecycleError("invalid review decision")
    if not review.get("reasonCodes"):
        raise LifecycleError("review event requires reason codes")
    for ev in review.get("evidenceUsed", []):
        if ev.get("page") not in pages or ev.get("quote") not in pages[ev["page"]]:
            raise LifecycleError(f"review evidence does not resolve: {ev}")
    return review


def validate_dataset(dataset: dict) -> dict:
    if dataset.get("taskVersion") is None or dataset.get("ontologyRelease") is None:
        raise LifecycleError("dataset missing task/ontology version pins")
    seen: dict[str, str] = {}
    for split, info in dataset.get("splits", {}).items():
        for group in info.get("groups", []):
            if group in seen:
                raise LifecycleError(f"group {group} crosses splits: {seen[group]} and {split}")
            seen[group] = split
    checks = {check["check"]: check["result"] for check in dataset.get("leakageChecks", [])}
    for required in ("policyClusterCrossSplit", "templateFamilyCrossTrainTest", "goldTestInTraining"):
        if checks.get(required) != "pass":
            raise LifecycleError(f"dataset leakage check not passed: {required}")
    return dataset


def evaluate_gates(evaluation: dict) -> dict:
    results = {row["metric"]: row for row in evaluation.get("results", [])}
    if not results:
        raise LifecycleError("evaluation has no metric rows")
    if results["fieldF1"]["candidate"] <= results["fieldF1"]["baseline"]:
        raise LifecycleError("candidate does not improve fieldF1 over baseline")
    if results["evidenceSupport"]["candidate"] <= results["evidenceSupport"]["baseline"]:
        raise LifecycleError("candidate does not improve evidence support")
    if results["highRiskFalsePositiveRate"]["candidate"] > 0.02:
        raise LifecycleError("candidate exceeds high-risk false-positive gate")
    if results["newTemplateFieldF1"]["candidate"] < 0.85:
        raise LifecycleError("candidate fails new-template gate")
    if not evaluation.get("gates") or any(g.get("result") != "pass" for g in evaluation["gates"]):
        raise LifecycleError("evaluation gate report contains a failing gate")
    if evaluation.get("decision") != "ELIGIBLE_FOR_CANARY":
        raise LifecycleError("evaluation decision is not eligible for canary")
    return evaluation


def validate_promotion(registry: dict, evaluation: dict, dataset: dict, training: dict) -> dict:
    evaluate_gates(evaluation)
    if registry.get("dataset") != dataset.get("datasetId"):
        raise LifecycleError("release does not reference the versioned dataset")
    if registry.get("evaluationReport") != evaluation.get("evaluationReportId"):
        raise LifecycleError("release does not reference the evaluation report")
    if registry.get("model") != "policy-slm@4.3.0":
        raise LifecycleError("unexpected release model")
    if training.get("candidateModel") != evaluation.get("candidate"):
        raise LifecycleError("evaluation candidate does not match training candidate")
    approvals = registry.get("approvals", {})
    if not approvals or any(value != "approved" for value in approvals.values()):
        raise LifecycleError("release approvals incomplete")
    if not registry.get("rollback", {}).get("tested"):
        raise LifecycleError("rollback has not been tested")
    return registry


def run_lifecycle() -> dict:
    BUILD.mkdir(parents=True, exist_ok=True)
    parse = load_json("parse_evidence.json")
    pages = {page["page"]: page for page in parse["pages"]}

    # 1. SLM extraction
    candidates = simulate_slm_extraction(parse)
    if candidates != load_jsonl("candidates.jsonl"):
        raise LifecycleError("SLM fixture output does not match candidates.jsonl")
    stage1 = write_artifact("01_slm_candidates.jsonl", candidates)

    # 2. LLM teacher escalation on the conflict field
    teacher = validate_teacher(load_json("teacher_response.json"), candidates)
    stage2 = write_artifact("02_teacher_escalation.json", teacher)

    # 3. Human adjudication creates a separate gold event
    review = validate_review(load_json("review_event.json"), candidates, {n: p["text"] for n, p in pages.items()})
    stage3 = write_artifact("03_human_review.json", review)

    # 4. Versioned dataset links candidates, teacher and review events
    dataset = validate_dataset(load_json("dataset_card.json"))
    dataset_manifest = dict(dataset)
    dataset_manifest["includedEvents"] = [
        {"stage": "slm", "artifact": stage1["file"], "sha256": stage1["sha256"]},
        {"stage": "teacher", "artifact": stage2["file"], "sha256": stage2["sha256"]},
        {"stage": "review", "artifact": stage3["file"], "sha256": stage3["sha256"]},
    ]
    dataset_manifest["datasetDigest"] = digest_text(json.dumps(dataset_manifest, sort_keys=True))
    stage4 = write_artifact("04_dataset_manifest.json", dataset_manifest)

    # 5. Fine-tuning candidate linked to the frozen dataset digest
    training = {
        "experimentId": "learn-2027-01-15",
        "candidateModel": "policy-slm@4.3.0-rc1",
        "baseModel": "small-instruct-2@abc123",
        "method": "LoRA",
        "config": {"rank": 16, "alpha": 32, "dropout": 0.05, "seed": 17, "epochs": 3},
        "dataset": dataset["datasetId"],
        "datasetDigest": dataset_manifest["datasetDigest"],
        "trainingMode": "deterministic-synthetic-fixture-simulation",
    }
    stage5 = write_artifact("05_training_run.json", training)

    # 6. Frozen-gold evaluation and gates
    evaluation = dict(load_json("evaluation_report.json"))
    evaluation["trainingExperiment"] = training["experimentId"]
    evaluation["evaluationMode"] = "deterministic-synthetic-fixture-simulation"
    evaluation["frozenTestSetDigest"] = dataset_manifest["datasetDigest"]
    evaluate_gates(evaluation)
    stage6 = write_artifact("06_evaluation_report.json", evaluation)

    # 7. Model promotion after evaluation, approvals and rollback proof
    registry = validate_promotion(load_json("registry_release.json"), evaluation, dataset, training)
    promotion = dict(registry)
    promotion["promotedCandidate"] = training["candidateModel"]
    promotion["evaluationReport"] = evaluation["evaluationReportId"]
    promotion["datasetDigest"] = dataset_manifest["datasetDigest"]
    promotion["evidenceChain"] = {
        "slm": stage1["sha256"],
        "teacher": stage2["sha256"],
        "review": stage3["sha256"],
        "dataset": stage4["sha256"],
        "training": stage5["sha256"],
        "evaluation": stage6["sha256"],
    }
    stage7 = write_artifact("07_model_promotion.json", promotion)

    # 8. Publication response uses only accepted fields; unresolved conflict stays review-only
    accepted = [c for c in candidates if c["status"] == "FOUND"]
    conflict = [c for c in candidates if c["status"] == "CONFLICT"]
    publication = {
        "lifecycle": "SLM -> teacher -> human -> dataset -> fine-tune -> frozen-gold eval -> promotion",
        "acceptedFields": [{"field": c["field"], "value": c["value"], "evidence": c["evidence"]} for c in accepted],
        "reviewItems": [{"field": c["field"], "status": c["status"], "reason": c["reason"], "route": c["route"]} for c in conflict],
        "floodExclusionPublished": False,
        "promotedModel": promotion["model"],
        "rollbackModel": promotion["rollback"]["to"],
        "stages": [stage1, stage2, stage3, stage4, stage5, stage6, stage7],
        "status": "promoted",
        "notes": "Synthetic deterministic fixture simulation; no real model training or production deployment.",
    }
    stage8 = write_artifact("08_service_response.json", publication)
    manifest = {
        "lifecycle": "domain-adaptive-insurance",
        "status": "completed",
        "stages": [
            {"name": "slm_extraction", **stage1},
            {"name": "teacher_escalation", **stage2},
            {"name": "human_adjudication", **stage3},
            {"name": "versioned_dataset", **stage4},
            {"name": "fine_tune_candidate", **stage5},
            {"name": "frozen_gold_evaluation", **stage6},
            {"name": "model_promotion", **stage7},
            {"name": "service_response", **stage8},
        ],
        "versions": {
            "task": dataset["taskVersion"],
            "ontology": dataset["ontologyRelease"],
            "dataset": dataset["datasetId"],
            "candidate": training["candidateModel"],
            "release": promotion["model"],
        },
        "limitations": publication["notes"],
    }
    manifest_path = BUILD / "lifecycle_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


if __name__ == "__main__":
    try:
        result = run_lifecycle()
    except LifecycleError as exc:
        raise SystemExit(f"LIFECYCLE FAILED: {exc}")
    print("PASS: complete synthetic domain-adaptive lifecycle")
    print(f"- Stages: {len(result['stages'])}")
    print(f"- Candidate: {result['versions']['candidate']} -> release: {result['versions']['release']}")
    print(f"- Dataset: {result['versions']['dataset']}")
    print(f"- Artifacts: {BUILD}")
