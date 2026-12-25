# Inference Routing, Fallback, and Operational Economics

## Learning objectives and prerequisites

After this chapter, you should be able to:

- route document tasks across a specialized SLM, teacher model, validators, and human review;
- define explicit escalation and abstention thresholds rather than relying on one confidence score;
- model cost per accepted assertion including retries, teacher calls, review, and corrections;
- evaluate routing quality with shadow traffic and slice-aware monitoring.

Prerequisites are Chapters 6–15 and basic service-reliability/cost concepts.


## Background and source context

**Why it matters.** No single component is best for every document. A small specialized model may handle routine schedules cheaply; a teacher model may help with unusual endorsements; a validator may catch unsupported fields; and a person may need to decide high-impact conflicts. Routing decides which component sees each request, so it directly affects quality, latency, cost, and safety.

**Where the ideas come from.** DocuSign's vendor engineering case illustrates the economic motivation for using a smaller model where it is adequate [RES-DOCUSIGN-SLM]. Evaluation tooling such as MLflow Evaluation helps compare model behavior across runs and slices [DOC-MLFLOW-EVAL]. Risk frameworks such as NIST AI 600-1 encourage documented thresholds and human oversight for higher-impact cases [STD-NIST-GENAI]. This chapter turns those motivations into field-level routing rules, explicit fallback chains, and cost accounting per accepted field.

## Why routing is a product decision

A production document service rarely uses one model for every page. A small specialized model may handle routine policy schedules cheaply; a teacher handles novel endorsements or uncertain cases; a validator rejects malformed or unsupported candidates; a reviewer resolves high-impact conflicts. The routing layer decides which component sees which document, and that decision is part of the product's quality and cost envelope [RES-DOCUSIGN-SLM] [DOC-MLFLOW-EVAL].

Bad routing hides risk: a single global "confidence > 0.8" rule can auto-accept a wrong high-impact exclusion while sending easy scanned pages to an expensive teacher. Design routing around task risk, field criticality, evidence validity, document family, and observed slice performance. NIST AI 600-1 risk-management expectations provide context for documenting thresholds and human oversight [STD-NIST-GENAI].

## Data trace: routing a packet through fast path and escalation

### Input

A request arrives with task/document metadata and model/validator outputs from the fast path:

```json
{
  "requestId": "route-2026-01-11-017",
  "documentId": "doc-00421",
  "family": "commercial-policy-packet",
  "task": "policy-field-extraction@2.1.0",
  "riskTier": "high",
  "fastPath": {
    "model": "policy-slm@4.2.0",
    "fields": [
      {"name": "policyNumber", "status": "FOUND", "evidenceValid": true, "confidence": 0.99, "criticality": "low"},
      {"name": "coverageLimit", "status": "FOUND", "evidenceValid": true, "confidence": 0.94, "criticality": "medium"},
      {"name": "effectivePeriod", "status": "FOUND", "evidenceValid": true, "confidence": 0.91, "criticality": "medium"},
      {"name": "waterDamageCoverage", "status": "CONFLICT", "evidenceValid": true, "confidence": 0.52, "criticality": "high"},
      {"name": "floodExclusion", "status": "AMBIGUOUS", "evidenceValid": true, "confidence": 0.61, "criticality": "high"}
    ]
  },
  "policy": {
    "fastPathAccept": {"allFieldsAccepted": true, "evidenceValidRequired": true, "minConfidenceLowCriticality": 0.85},
    "escalateOn": ["CONFLICT", "AMBIGUOUS", "highCriticalityBelow0.90", "schemaFailure", "evidenceFailure"],
    "humanReviewOn": ["CONFLICT", "high-risk-unresolved", "two-model-disagreement"]
  }
}
```

### Intermediate

The router emits a route decision with reasons and a budget estimate before invoking any expensive component:

```json
{
  "requestId": "route-2026-01-11-017",
  "decision": "ESCALATE_TEACHER",
  "acceptedFastPathFields": ["policyNumber", "coverageLimit", "effectivePeriod"],
  "escalatedFields": [
    {"field": "waterDamageCoverage", "reason": "CONFLICT", "route": "TEACHER"},
    {"field": "floodExclusion", "reason": "AMBIGUOUS", "route": "TEACHER"}
  ],
  "budgetEstimate": {"fastPathCostUsd": 0.004, "teacherMaxCostUsd": 0.12, "reviewMinutes": 6},
  "fallbackChain": ["FAST_PATH_SLM", "TEACHER_MODEL", "VALIDATED_HUMAN_REVIEW"],
  "stopConditions": ["evidenceValid==false", "conflictUnresolved", "teacherCostExceeded"]
}
```

The teacher returns validated candidate modifications; the router chooses final actions. If the teacher cannot resolve a conflict, it routes to review instead of forcing acceptance:

```json
{
  "teacherResult": {
    "waterDamageCoverage": {"status": "FOUND", "value": "EXCLUDED_UNLESS_SUDDEN_BURST", "evidence": [{"page": 3, "quote": "Water damage caused by seepage is excluded unless caused by a sudden pipe burst."}], "validation": "pass"},
    "floodExclusion": {"status": "AMBIGUOUS", "value": null, "evidence": [{"page": 2, "quote": "Flood damage is excluded for locations outside Zone X."}], "validation": "pass", "reason": "missing location zone"}
  },
  "finalRouting": [
    {"field": "waterDamageCoverage", "route": "ACCEPT_AFTER_VALIDATION", "value": "EXCLUDED_UNLESS_SUDDEN_BURST"},
    {"field": "floodExclusion", "route": "HUMAN_REVIEW", "reason": "missing location zone"}
  ]
}
```

Shadow mode lets a candidate router run on live-like traffic without affecting production. The shadow record compares accepted value/evidence with the current production decision:

```json
{
  "shadowRun": "shadow-2026-01-11",
  "candidateRouter": "router-2.1.0",
  "documents": 500,
  "agreementWithProduction": 0.91,
  "disagreements": [{"documentId": "doc-00432", "field": "floodExclusion", "production": "AUTO_ACCEPT", "candidate": "HUMAN_REVIEW", "expected": "HUMAN_REVIEW", "reason": "candidate catches missing scope"}],
  "cost": {"productionUsd": 1.20, "candidateRouterUsd": 1.05, "teacherCalls": 17, "humanReviewMinutes": 34}
}
```

### Output

The router returns one response envelope containing accepted fields, routed items, evidence, and economics. The economics table exposes why routing choices matter:

| Route | Documents | Fast-path cost | Teacher cost | Review min | Accepted fields | Cost/ accepted field |
|---|---:|---:|---:|---:|---:|---:|
| Auto-accept | 380 | 1.52 USD | 0 | 0 | 2,280 | 0.0007 USD |
| Teacher escalation | 96 | 0.38 USD | 4.80 USD | 0 | 505 | 0.0103 USD |
| Human review | 24 | 0.10 USD | 0.72 USD | 84 | 63 | 0.0130 USD |
| Total | 500 | 2.00 USD | 5.52 USD | 84 | 2,848 | 0.0026 USD |

(Values are synthetic teaching data.)

The final response for `doc-00421`:

```json
{
  "requestId": "route-2026-01-11-017",
  "documentId": "doc-00421",
  "results": [
    {"field": "policyNumber", "value": "PL-2048", "route": "FAST_PATH", "evidenceValid": true},
    {"field": "coverageLimit", "value": {"amount": 2500000, "currency": "USD"}, "route": "FAST_PATH", "evidenceValid": true},
    {"field": "waterDamageCoverage", "value": "EXCLUDED_UNLESS_SUDDEN_BURST", "route": "TEACHER_VALIDATED", "evidenceValid": true},
    {"field": "floodExclusion", "status": "AMBIGUOUS", "route": "HUMAN_REVIEW", "reason": "missing location zone"}
  ],
  "cost": {"fastPathUsd": 0.004, "teacherUsd": 0.034, "estimatedReviewMinutes": 6},
  "audit": {"routerVersion": "router-2.1.0", "modelVersions": ["policy-slm@4.2.0", "teacher-large@2026-01-01"], "policyVersion": "route-policy-2026-01"}
}
```

![Figure 16.1 — Routing, fallback, and drift feedback loop](../../shared/diagrams/build/v4-routing-drift.svg)

*Figure 16.1. Route each field by risk and evidence validity; teacher and human escalation are governed steps with cost and stop conditions. Source: `shared/diagrams/v4-routing-drift.dot`.*

## Designing fallback and economics

- **Field-level routing:** accept low-risk fields from the fast path while escalating one conflict field; do not re-run the whole document unnecessarily.
- **Explicit stop conditions:** maximum teacher calls, schema failure, evidence failure, cost budget, and timeout must route to review or fail closed.
- **Retries:** distinguish transient API/schema retry from a candidate that failed semantic validation; repeated retries with same input usually do not fix semantic errors.
- **Caching:** cache stable parsed evidence, not final decisions, so policy/model/prompt updates can re-evaluate the source.
- **Idempotency:** request IDs prevent duplicate billing/side effects on retry; record version and result digest.
- **Measurement:** cost per document, accepted field, and correct business decision; track teacher/review burden separately.
- **Shadow/canary:** compare router versions against production on held/parallel traffic before changing thresholds; roll back if high-risk slice performance drops.

## Verification and review

1. Replay a fixture with a conflict field and verify only the affected field escalates.
2. Force a teacher failure/timeout and verify the router stops and queues review; no unreviewed value is accepted.
3. Compare cost per accepted field and per correct business decision across routes.
4. Run a shadow evaluation and inspect disagreements, especially where production accepts and candidate escalates.
5. Verify request idempotency and audit fields (router/model/policy versions, evidence IDs, route reasons).

## Implementation notes: routing pseudocode and pricing

A router should be deterministic and testable. Reduced pseudocode:

```python
def route(field_result, policy):
    if not field_result.evidenceValid:
        return decision("REVIEW", "evidence_invalid")
    if field_result.status in {"CONFLICT", "AMBIGUOUS", "ABSTAIN"}:
        return decision("TEACHER_OR_REVIEW", field_result.status)
    if field_result.criticality == "high" and field_result.confidence < policy.high_threshold:
        return decision("TEACHER", "high_criticality_low_confidence")
    if field_result.confidence < policy.low_threshold:
        return decision("REVIEW", "low_confidence")
    return decision("ACCEPT", "fast_path")
```

Cost per accepted field must include: fast-path inference, teacher tokens for escalated fields, validator compute, human review time multiplied by loaded cost per minute, retry overhead, and storage/logging. Monitor both average and tail cost; one pathological document with repeated teacher retries can erase savings from hundreds of fast-path decisions. Enforce hard ceilings (`max_teacher_calls_per_document`, `max_cost_per_document`, timeout) and record a routing decision event with policy version and reasons. When comparing routing policies, use the same document sample and compute correct-decision cost, not raw token cost. Keep an offline replay harness with synthetic documents for policy changes and shadow mode for live comparisons.

## From model routing to deterministic document dispatch

Production routing is broader than choosing between a small model and a teacher. DocuSign describes an AI Orchestrator with pre-processing cache reuse, context compression (reducing full-document inputs to focused spans), model-tier routing, live/bulk/workflow-specific queues and hybrid reserved/on-demand capacity; the vendor reports large per-document cost improvements [RES-DOCUSIGN-SCALE-ARCH]. Octus reports per-document fan-out jobs with isolated failures and explicit OCR/parser cost trade-offs [RES-OCTUS-DOC-PIPELINE]. TDS recommends deterministic dispatch with explicit, logged routes: classify the document/question first, filter with structure and SQL, use embeddings as fallback, and route generation to typed output contracts rather than opaque agent loops [RES-TDS-DOC-INTEL]. This chapter's model-routing table and economics model should therefore be extended to include deterministic document dispatch: route column/count questions to SQL/index filtering, content questions to parsed-evidence retrieval, extraction to schema-guided models, and uncertain/high-impact cases to teacher or human review. Cost should be measured per accepted/correct decision, including cache/preprocessing reuse and review, not just per model call.

## Common mistakes and trade-offs

- One global confidence threshold across fields and document families.
- Routing on cost alone; cheap wrong exclusions create expensive human corrections.
- Automatic teacher fallback without stop conditions or cost ceilings.
- Retrying schema failures endlessly instead of fixing the prompt/schema mismatch.
- Tracking aggregate API spend but omitting review and downstream correction cost.
- Changing routing thresholds without shadow evaluation and rollback plan.

## Exercises with expected outcomes

1. Define a field-level routing table for `doc-00421` with thresholds and escalation conditions. **Expected:** conflict/high-criticality fields escalate while low-risk accepted fields stay on fast path.
2. Add a teacher timeout to the fallback chain and specify the output behavior. **Expected:** timeout routes to human review with no accepted value for the affected field.
3. Compute cost per accepted field for two routing policies using the sample table. **Expected:** report includes teacher/review cost, not just model inference cost, and a justified choice.

## Summary

Inference routing balances quality, evidence validity, risk, latency, and cost across specialized models, teachers, validators, and human review. Field-level decisions, explicit stop conditions, shadow/canary evaluation, and audit records make routing governable. Cost per accepted field and per correct decision is more meaningful than raw inference cost per call.

## References

- **[DOC-MLFLOW-EVAL]** MLflow, "MLflow Model Evaluation," https://mlflow.org/docs/latest/ml/evaluation (project documentation; verify current APIs).
- **[RES-DOCUSIGN-SLM]** DocuSign, "How a Small Model Learned to Do a Large Model's Job at DocuSign's Scale," vendor engineering case study, https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale (retrieved 2026-12-24; vendor-reported).
- **[STD-NIST-GENAI]** NIST, "Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile (AI 600-1)," https://doi.org/10.6028/NIST.AI.600-1 (government framework).
- **[RES-DOCUSIGN-SCALE-ARCH]** DocuSign AI Team, "Architecting for Millions: How Docusign Processes Contracts at Scale," vendor engineering blog, 2026, https://www.docusign.com/blog/architecting-for-millions-how-docusign-processes-agreements-at-scale (vendor-reported).
- **[RES-OCTUS-DOC-PIPELINE]** Yihnew Eshetu and Jhonatan Acelas, "Inside the document extraction pipeline behind CreditAI," Octus engineering blog, Aug 2026, https://octus.com/resources/blog/inside-the-document-extraction-pipeline-behind-credit-ai/ (vendor-reported).
- **[RES-TDS-DOC-INTEL]** Angela Shi and Kezhan Shi, "Enterprise Document Intelligence: A Series on Building RAG Brick by Brick, from Minimal to Corpus scale," Towards Data Science, May 2026, https://towardsdatascience.com/document-intelligence-a-series-on-building-rag-brick-by-brick-from-minimal-to-corpus-scale/ (practitioner series; local snapshot reviewed).
