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

## Engineering methodology: routing policies, capacity and operational economics

A router is a latency- and cost-sensitive decision service. It must be deterministic enough to test, fast enough to sit in the request path, and auditable enough to explain why one document received a different treatment than another. Design it as a sequence of policy layers with explicit budgets and stop conditions rather than a single threshold scattered across prompts.

### Routing decision layers

A practical request path has five ordered layers:

1. **Pre-checks and deterministic gates.** Validate tenant, authentication, file type/size, document family, task contract availability, schema version and policy version. Reject or queue before any model work if prerequisites fail.
2. **Cheap deterministic processing.** Classify pages with native text vs scan, route column/count queries to the corpus index/SQL, reuse parser cache keyed by source hash plus parser profile. Many requests should never reach a generative model.
3. **Specialized model fast path.** Run the production SLM on focused evidence/units. Validate schema, evidence resolution and semantic rules before considering confidence.
4. **Escalation layer.** Route only flagged fields/documents to a stronger model, specialized parser or second pass. Budget teacher calls, document bytes, latency and cost. Teacher outputs still pass validators.
5. **Human/abstention layer.** Conflicts, missing authority, high-impact unresolved evidence and exhausted budgets go to review or an explicit abstention with searched scope. Never auto-accept because the budget ran out.

Each layer emits a decision event with input/output versions, route, reason codes, elapsed time, token/page cost and next action. The event is the audit trail that lets operations compare policies and reproduce complaints.

### Confidence, evidence and risk are separate signals

Do not build routing on a raw model confidence alone. Use multiple independent gates:

| Signal | What it means | Routing use |
|---|---|---|
| Status (`FOUND`, `NOT_FOUND`, `AMBIGUOUS`, `CONFLICT`, `ABSTAIN`) | Candidate uncertainty/type | `CONFLICT`/`AMBIGUOUS` never auto-accepted; route to teacher/review |
| Evidence validity | Does the quote resolve to pinned source/page/table header? | Invalid evidence overrides high confidence; retry retrieval/re-parse or review |
| Field criticality | Business impact if wrong | High-impact requires stricter threshold/second approval |
| Calibrated model score | Probability of correctness on held-out slices | Useful only after calibration by field/slice; not transferable raw across models |
| Slice/known failure flags | Document family, page quality, novel template | Triggers extra checks even when score looks good |
| Risk policy | Contract/regulatory constraints | Hard gates; cannot be overridden by confidence |

This separation prevents the classic failure where a model confidently accepts a syntactically valid value from the wrong table row: evidence alignment and field criticality stop it even if model confidence is 0.99. It also makes routing testable with fixtures that force each gate.

### Queueing, concurrency and capacity

Model latency and capacity determine whether routing is viable. Use simple operational math to size queues and workers:

```text
arrival_rate (λ)       = documents per second reaching a stage
service_time (S)       = measured p50/p95 seconds per document at that stage
utilization (ρ)        = λ × S / workers
queue wait grows nonlinearly as ρ approaches 1
required_workers       ≈ ceil(λ × S / target_utilization)
```

Target utilization should leave headroom for retries, spikes and p95 latency (for example 0.6–0.7, depending on variability). Measure service time on representative pages and model routes, not only fast-path averages. A stage with high variance—long teacher calls or OCR retries—needs either more capacity, admission control or a bulk lane that trades latency for throughput.

Separate interactive and bulk lanes. Interactive requests need bounded queue wait, strict timeouts and an immediate fallback (fast model result with review route or explicit temporary deferral). Bulk/re-index/retrain pipelines can batch pages, use cheaper hardware or spot capacity, cache aggressively and retry with backoff. Mixing them in one queue lets a large re-index starve live traffic or lets expensive teacher calls consume the same worker pool as cheap parsing. Route classes explicitly (`live`, `bulk`, `reprocess`) with separate budgets and metrics.

Batching can improve GPU utilization but increases per-request latency and complicates fairness; group by similar sequence length and task route, enforce max batch size/timeout, and measure p95/p99 rather than only throughput. Cache parsed artifacts, page renders and validated extractions keyed by source digest + parser/profile + contract/schema versions; never cache a final acceptance decision across model/policy versions. Cache hits must still record the version that produced the cached artifact and be invalidated on policy/schema changes.

### Fallback chains and retry budgets

A useful fallback policy is an explicit state machine:

```yaml
# routing-policy.yaml (illustrative)
version: "2.2.0"
defaultBudget:
  maxLatencyMs: 2500
  maxTeacherCallsPerDocument: 2
  maxRetriesPerStage: 1
  maxCostUsdPerDocument: 0.15
layers:
  - name: deterministic_prechecks
    onFail: REJECT_OR_QUEUE
  - name: fast_path_slm
    maxAttempts: 1
    onSchemaFail: RETRY_WITH_ERROR_ONCE
    onSemanticFail: ESCALATE_SELECTED_FIELDS
    onEvidenceFail: RETRY_EXTRACTION_WITH_CONTEXT
  - name: teacher_escalation
    eligibleFields: [waterDamageCoverage, floodExclusion]
    onTimeout: HUMAN_REVIEW
    onBudgetExhausted: HUMAN_REVIEW
    onUnresolvedConflict: HUMAN_REVIEW
  - name: human_review
    queue: high_risk
    requireEvidence: true
```

Retries must be bounded and reason-aware. A transient timeout or rate-limit can retry with backoff; a schema failure can retry once with validator feedback; a semantic/evidence mismatch should not be retried blindly with the same context because it usually requires better retrieval, a different model or review. Track retry amplification (`total calls / requests`) and cost per completed request; retries without budgets can turn a cheap route into an expensive loop.

Timeouts should return a controlled partial or deferred response, not an unhandled failure or half-accepted document. If some fields were already validated and accepted while another timed out, preserve the accepted fields and route only unresolved fields; record the document status as partial/review as policy requires. Idempotency keys ensure a client retry doesn't duplicate billing, reviewer tasks or side effects.

### Worked cost-latency comparison

Suppose 100,000 documents per month contain mostly clean schedules and 8% require escalation. Compare two policies:

| Metric | Fast SLM first | Teacher first |
|---|---:|---:|
| Teacher calls / month | 8,000 (escalated fields) | 100,000 |
| Fast-path model cost | 0.004 USD × 100,000 = 400 USD | 0 |
| Teacher cost | 0.08 USD × 8,000 = 640 USD | 0.08 × 100,000 = 8,000 USD |
| Review minutes | 300 min × 1.5 USD = 450 USD | 200 min × 1.5 USD = 300 USD |
| Total monthly cost | 1,490 USD | 8,300 USD |
| p95 latency (interactive) | ~0.9 s typical, ~2.4 s escalated | ~2.2 s typical |
| Accepted fields / doc | 3.6 | 3.8 |

The illustrative fast-first policy is far cheaper, but if teacher-first resolves more high-impact fields without review, its cost per **correct business decision** might still matter for a small critical slice. Compare both using the same frozen sample and risk-adjusted outcomes; the cheapest route that silently accepts wrong high-risk fields is not cheaper after correction. Also include review capacity constraints: if review queue cannot absorb 300 minutes within SLA, route more low-risk cases to wait or staff appropriately.

### Routing observability and acceptance checks

Monitor per route and slice: request volume, latency percentiles, timeout/error rate, schema/evidence failure rate, teacher/review rate, cost per document and per correct accepted field, cache hit rate, queue wait and abandoned/deferred requests. Alert on shifts in route mix, not just aggregate error rate: a new parser may make many fields fail evidence alignment and flood teacher escalation.

Before changing a routing policy:

1. Replay a frozen fixture set covering clean/scanned/conflicted/high-risk documents; compare old vs new decisions and costs.
2. Run shadow mode on production-like traffic; inspect disagreements, especially where new policy auto-accepts something old policy reviewed.
3. Calibrate/validate thresholds on a held-out set; never tune from live incidents without versioning policy.
4. Deploy with canary traffic and explicit rollback to previous policy version.
5. Verify budgets, timeout behavior and audit events under failure injection (teacher down, parser slow, cache stale).

The router's success metric is not the fraction of requests sent to the smallest model; it is the quality, latency and total cost per accepted/correct business decision within risk constraints.

### Routing acceptance checklist

Before enabling a routing policy, verify: every request carries tenant, document family, task/contract and risk tier; deterministic pre-checks run before model calls; evidence validity and status gates cannot be overridden by confidence; budgets and timeouts are enforced per document and per stage; idempotency keys prevent duplicate teacher/review side effects; caches are keyed by tenant and version; parser/model/prompt/policy versions appear in audit events; conflict/high-impact paths always reach teacher or human review as required; shadow/canary results compare accepted and reviewed cases, not only averages; and rollback to the previous routing policy is tested. Monitor route mix and queue age alongside quality so an escalated traffic shift is detected early rather than appearing as a sudden billing surprise.

### Additional economics insight: cost per business decision

Raw inference price can be misleading when a model's wrong accept creates downstream rework. Suppose a fast-path error on `coverageLimit` costs 25 USD in human correction and potential business impact, while a teacher call costs 0.08 USD and review costs 1.50 USD per minute. A small increase in escalation rate for high-impact fields can be cheaper than even a modest false-auto-accept rate. Estimate expected cost:

```text
expected_cost = inference_cost
              + p_escalate * escalation_cost
              + p_accepted_error * downstream_error_cost
              + review_load * loaded_review_minute_cost
```

The probabilities must come from frozen slice evaluation and production monitoring, not intuition. This model also reveals when adding calibration or a better evidence validator is more valuable than buying a stronger generation model: reducing accepted-error rate often saves more than reducing token price. Track expected cost by field/risk tier and revisit when document mix, teacher pricing or review staffing changes.

### Capacity example

Suppose peak interactive arrival is 12 documents/second, and measured p95 service time at the fast-path stage is 0.20 seconds per document with four workers. At target utilization 0.70, each worker handles about 3.5 documents/second, giving roughly 14 documents/second capacity before headroom is consumed by retries and bulk traffic; queueing approaches the limit quickly during spikes. If 8% of documents escalate to a teacher stage with 1.8 seconds average service time, projected teacher load is about 0.96 documents/second, so two teacher workers are needed to retain headroom. Measure these numbers under realistic page lengths and concurrency; capacity plans based on single-request benchmarks underestimate queue wait.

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
