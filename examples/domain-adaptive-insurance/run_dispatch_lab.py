#!/usr/bin/env python3
"""Deterministic dispatch, corpus indexing, custom-field and cost lab."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "dispatch_fixtures.json"
BUILD = ROOT / "build" / "dispatch"


class DispatchError(ValueError):
    pass


def load() -> dict:
    return json.loads(DATA.read_text(encoding="utf-8"))


def normalize_question(text: str, ontology: dict) -> dict:
    lowered = text.lower()
    filters = []
    m = re.search(r"\b(20\d{2})\b", text)
    if m:
        filters.append({"field": "effectiveYear", "op": "=", "value": int(m.group(1))})
    for region in ("EMEA", "APAC", "AMER"):
        if region.lower() in lowered:
            filters.append({"field": "region", "op": "=", "value": region})
    concepts = []
    for entry in ontology["conceptKeywords"]:
        if any(term.lower() in lowered for term in entry["terms"]):
            concepts.append(entry["concept"])
    for item in ontology["nomenclature"]:
        if item["raw"].lower() in lowered:
            concepts.append(item["canonical"])
    # typo/pseudonym normalization against curated keyword list
    if "cgl" in lowered and "coverageLimit" not in concepts:
        concepts.append("coverageLimit")
    intent = "docs"
    if any(word in lowered for word in ("how many", "count", "number of")):
        intent = "column"
    elif any(word in lowered for word in ("which document", "which policy", "find the")):
        intent = "docs"
    elif "summarize" in lowered or "explain" in lowered:
        intent = "hybrid"
    return {
        "intent": intent,
        "filters": filters,
        "concepts": sorted(set(concepts)),
        "keywords": [term for entry in ontology["conceptKeywords"] for term in entry["terms"] if term.lower() in lowered],
        "outputShape": "count" if intent == "column" and any(w in lowered for w in ("how many", "count")) else "typed_fields",
    }


def route_question(parsed: dict, corpus: list[dict], parsed_docs: dict) -> dict:
    filters = parsed["filters"]
    def matches(row: dict) -> bool:
        return all(row.get(f["field"]) == f["value"] for f in filters)
    candidates = [row for row in corpus if matches(row)]
    if parsed["intent"] == "column":
        # SQL-style filter and aggregation in local Python
        matching = [row for row in candidates if row.get("cglLimitUsd") is not None]
        return {
            "route": "SQL_FILTER",
            "candidateFileIds": [r["fileId"] for r in candidates],
            "result": {"count": len(matching), "fileIds": [r["fileId"] for r in matching]},
            "usedEmbeddingSearch": False,
            "reasons": [f["field"] + "=" + str(f["value"]) for f in filters],
        }
    # docs retrieval via keywords, then controlled extraction from parsed evidence
    keywords = parsed.get("keywords", [])
    doc_hits = []
    for row in candidates:
        if any(k.lower() in " ".join(row.get("keywords", [])).lower() for k in keywords):
            doc_hits.append(row["fileId"])
    evidence = []
    for doc_id in doc_hits:
        doc = parsed_docs.get(doc_id)
        if not doc:
            continue
        for page in doc.get("pages", []):
            for line in page.get("lines", []):
                if any(k.lower() in line.lower() for k in keywords):
                    evidence.append({"documentId": doc_id, "page": page["page"], "quote": line, "parsingMethod": doc.get("parsingMethod")})
    if not evidence:
        return {
            "route": "ABSTAIN",
            "status": "NOT_FOUND",
            "answer": None,
            "evidence": {
                "documentsSearched": len(candidates),
                "pagesParsed": sum(len(parsed_docs.get(r["fileId"], {}).get("pages", [])) for r in candidates),
                "vocabularySearched": keywords,
                "candidatesReviewed": [r["fileId"] for r in candidates],
                "reason": "No supporting span found for the requested concept in the filtered corpus.",
            },
            "usedEmbeddingSearch": False,
        }
    return {
        "route": "STRUCTURE_FIRST_RETRIEVAL",
        "candidateFileIds": doc_hits,
        "result": [{"field": parsed["concepts"][0] if parsed["concepts"] else "unknown", "status": "FOUND", "evidence": evidence}],
        "usedEmbeddingSearch": False,
        "reasons": ["docType/keyword match", "page line evidence"],
    }


def validate_table_failures(cases: list[dict]) -> dict:
    high = [c["caseId"] for c in cases if c["severity"] == "HIGH"]
    blocked = [c["caseId"] for c in cases if c["expectedBlock"] and c["severity"] == "HIGH"]
    if set(high) != set(blocked):
        raise DispatchError("high-severity table failures must be blocked")
    return {"highSeverity": high, "blocked": blocked, "lowSeverityAllowed": [c["caseId"] for c in cases if c["severity"] == "LOW"]}


def evaluate_custom_field(spec: dict) -> dict:
    if not spec.get("refinedSpec", {}).get("evidenceRequired"):
        raise DispatchError("custom field spec must require evidence")
    if spec["refinedSpec"].get("type") not in {"text", "number", "date", "money", "dropdown"}:
        raise DispatchError("unsupported custom field type")
    tfa_results = []
    for item in spec.get("tfa", []):
        ok = item.get("modelOutput") == item.get("humanCorrected")
        tfa_results.append({"documentId": item["documentId"], "passed": ok, "status": item.get("status")})
        if not ok:
            raise DispatchError(f"TFA sample mismatch: {item['documentId']}")
    return {"field": spec["field"], "type": spec["refinedSpec"]["type"], "tfa": tfa_results, "bulkActivationAllowed": all(r["passed"] for r in tfa_results)}


def cost_table(cm: dict) -> dict:
    pages_cost = cm["documents"] * cm["pagesPerDocument"] * cm["ocrCostPerPage"]
    small = cm["documents"] * (cm["smallModelCostPerDocument"] + cm["expectedReviewItemsPerDocument"] * cm["reviewCostPerItem"])
    frontier = cm["documents"] * (cm["frontierModelCostPerDocument"] + cm["expectedReviewItemsPerDocument"] * cm["reviewCostPerItem"])
    total_common = pages_cost
    return {
        "preprocessingCost": round(pages_cost, 2),
        "routes": {
            "small_model_total": round(total_common + small, 2),
            "small_model_cost_per_correct": round((total_common + small) / (cm["documents"] * cm["routing"]["small_model"]["correctnessRate"]), 4),
            "frontier_total": round(total_common + frontier, 2),
            "frontier_cost_per_correct": round((total_common + frontier) / (cm["documents"] * cm["routing"]["frontier"]["correctnessRate"]), 4),
        },
    }


def run_lab() -> dict:
    data = load()
    parsed_questions = []
    routes = []
    for q in data["questions"]:
        parsed = normalize_question(q["text"], data["curatedOntology"])
        dispatch = route_question(parsed, data["corpusIndex"], data["parsedDocs"])
        parsed_questions.append({"questionId": q["questionId"], "parsed": parsed})
        routes.append({"questionId": q["questionId"], **dispatch})
        if q["questionId"] == "q-none-003":
            if dispatch.get("route") != "ABSTAIN" or not dispatch.get("evidence", {}).get("reason"):
                raise DispatchError("unanswerable question must return auditable abstention")
        if q["questionId"] == "q-count-001":
            if dispatch.get("route") != "SQL_FILTER" or dispatch.get("result", {}).get("count") != 1:
                raise DispatchError("column/count question did not use SQL filter")
        if q["questionId"] == "q-doc-002":
            if not any(e["page"] == 2 for e in dispatch["result"][0]["evidence"]):
                raise DispatchError("content question missing flood evidence")
    table_check = validate_table_failures(data["tableFailureCases"])
    custom = evaluate_custom_field(data["customField"])
    costs = cost_table(data["costModel"])
    if costs["routes"]["small_model_cost_per_correct"] >= costs["routes"]["frontier_cost_per_correct"]:
        raise DispatchError("expected small-model route to be cheaper per correct decision")
    result = {
        "status": "passed",
        "parsedQuestions": parsed_questions,
        "routes": routes,
        "tableFailureCheck": table_check,
        "customField": custom,
        "economics": costs,
        "limitations": [
            "Synthetic fixtures; not a production query engine or real insurer dataset.",
            "Costs are illustrative teaching values, not vendor quotes.",
            "SQL/retrieval behavior is simulated with local Python over typed fixtures.",
        ],
    }
    BUILD.mkdir(parents=True, exist_ok=True)
    (BUILD / "report.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    try:
        r = run_lab()
    except DispatchError as exc:
        raise SystemExit(f"DISPATCH LAB FAILED: {exc}")
    print("PASS: deterministic dispatch, corpus index, custom-field and cost lab")
    print(f"- Routes: {[x['route'] for x in r['routes']]}")
    print(f"- Table high-severity blocked: {r['tableFailureCheck']['highSeverity']}")
    print(f"- Custom field TFA bulk activation: {r['customField']['bulkActivationAllowed']}")
    print(f"- Report: {BUILD / 'report.json'}")
