# End-to-End Capstone: An Adaptive Insurance Document Service

## Learning objectives and prerequisites

After this chapter, you should be able to:

- assemble the previous chapters into a coherent, evidence-backed document-intelligence service;
- trace one synthetic insurance packet through parsing, candidate extraction, escalation, review, dataset update, training, evaluation, registry, and production routing;
- identify where each stage records evidence, versions, decisions, and failure routes;
- explain the acceptance criteria and limitations of the synthetic capstone without claiming a deployed production system.

Prerequisites are Chapters 1–19; Chapter 19 provides the deterministic dispatch and corpus-scale pipeline complement to this model-adaptation lifecycle. The capstone uses the synthetic packet `doc-00421`, policy `PL-2048`, and model identifiers introduced earlier; no real insurer or customer data is involved.


## Background and source context

**Why it matters.** Individual chapters show pieces of the puzzle: parsing, contracts, extraction, teacher supervision, human review, datasets, fine-tuning, evaluation, registry, routing, drift, and security. The capstone brings them together on one synthetic insurance packet so a reader can see how the pieces hand evidence and versions to one another—and where an implementation must stop rather than guess.

**Where the ideas come from.** The capstone is an engineering reference for Synanton's domain-adaptive document-intelligence capability, bounded by the Synanton component responsibilities recorded in Volume II [CE-REPO] [ON-REPO] [GL-REPO] [SYN-MATURITY]. It is also informed by vendor-reported small-model and distillation practice from DocuSign and Snorkel [RES-DOCUSIGN-SLM], model-registry concepts from MLflow [DOC-MLFLOW-REGISTRY], and risk-management guidance from NIST AI 600-1 [STD-NIST-GENAI]. It intentionally remains a synthetic design and verification exercise, not a claim of deployed production behavior.

## Service scope and boundary

The capstone is an **adaptive commercial-insurance document service** that processes synthetic policy packets and endorsements. It has four business outputs:

1. accepted, evidence-backed policy fields;
2. review tasks for ambiguous or conflicting fields;
3. versioned gold/silver datasets and candidate model releases;
4. a governed production routing policy with rollback.

It explicitly does **not** claim to have executed a production Synanton pipeline, prove legal compliance, or generalize benchmark numbers to real insurers. It is an engineering design and verification trace. The overall lifecycle and evidence-first design draw on the same principles discussed earlier, including vendor-reported small-model practice and risk-management guidance [RES-DOCUSIGN-SLM] [STD-NIST-GENAI].

## Data trace: one complete service cycle

### Input

A policy packet and request enter the service with an immutable source digest:

```json
{
  "requestId": "cap-2026-12-25-00421",
  "document": {
    "documentId": "doc-00421",
    "filename": "policy_packet.pdf",
    "mime": "application/pdf",
    "sha256": "9b1e...c72a",
    "pages": 3,
    "receivedAt": "2026-12-25T09:00:00Z"
  },
  "task": {
    "name": "policy-field-extraction",
    "version": "2.1.0",
    "ontologyRelease": "insurance-core:2026-04",
    "fields": ["policyNumber", "insuredName", "effectivePeriod", "coverageLimit", "floodExclusion"],
    "evidenceRequired": true,
    "highImpactFields": ["coverageLimit", "floodExclusion"]
  },
  "caller": {"tenant": "northstar-demo", "role": "document-intake-service", "purpose": "policy-onboarding"}
}
```

### Intermediate: parse and evidence

The parser produces page/segment/table evidence and explicit warnings for the scanned page 3:

```json
{
  "stage": "PARSE",
  "documentId": "doc-00421",
  "parser": "pdf-layout-1.4.2",
  "sourceSha256": "9b1e...c72a",
  "status": "PARSED_WITH_WARNINGS",
  "segments": [
    {"segmentId": "seg-p1", "page": 1, "text": "POLICY SCHEDULE ... Policy Number: PL-2048 ... Policy Period: 2026-01-01 to 2026-12-31 ... Commercial General Liability | USD 2,500,000"},
    {"segmentId": "seg-p2", "page": 2, "text": "ENDORSEMENTS ... Endorsement END-7: Flood damage is excluded for locations outside Zone X."},
    {"segmentId": "seg-p3", "page": 3, "text": "EXCLUSIONS ... Water damage caused by seepage is excluded unless caused by a sudden pipe burst."}
  ],
  "tableEvidence": {"tableId": "p1-t1", "header": ["Coverage", "Limit"], "rows": [{"coverage": "Commercial General Liability", "limit": "USD 2,500,000"}]},
  "warnings": [{"code": "OCR_LOW_CONFIDENCE_TOKEN", "page": 3, "token": "Seepage", "confidence": 0.62}]
}
```

### Intermediate: candidate extraction and validation

The specialized model extracts candidates with evidence and status. The coverage limit is correctly bound to the table row; the high-impact flood exclusion cannot be resolved automatically:

```json
{
  "stage": "CANDIDATE_EXTRACTION",
  "model": "policy-slm@4.2.0",
  "taskVersion": "2.1.0",
  "candidates": [
    {"field": "policyNumber", "value": "PL-2048", "status": "FOUND", "evidence": [{"page": 1, "segment": "seg-p1", "quote": "Policy Number: PL-2048"}]},
    {"field": "insuredName", "value": "Northstar Manufacturing GmbH", "status": "FOUND", "evidence": [{"page": 1, "segment": "seg-p1", "quote": "Insured: Northstar Manufacturing GmbH"}]},
    {"field": "effectivePeriod", "value": {"start": "2026-01-01", "end": "2026-12-31"}, "status": "FOUND", "evidence": [{"page": 1, "segment": "seg-p1", "quote": "Policy Period: 2026-01-01 to 2026-12-31"}]},
    {"field": "coverageLimit", "value": {"amount": 2500000, "currency": "USD"}, "status": "FOUND", "evidence": [{"page": 1, "tableId": "p1-t1", "row": 0, "quote": "Commercial General Liability | USD 2,500,000"}]},
    {"field": "floodExclusion", "value": null, "status": "CONFLICT", "evidence": [{"page": 2, "segment": "seg-p2", "quote": "Endorsement END-7: Flood damage is excluded for locations outside Zone X."}, {"page": 3, "segment": "seg-p3", "quote": "Water damage caused by seepage is excluded unless caused by a sudden pipe burst."}], "reason": "missing insured location zone; endorsements and seepage exception both relevant"}
  ],
  "validation": [
    {"validator": "schema", "result": "pass"},
    {"validator": "evidenceSpans", "result": "pass", "resolved": 5, "attempted": 5},
    {"validator": "semanticDateOrder", "result": "pass"},
    {"validator": "policyScope", "result": "review", "field": "floodExclusion", "route": "HUMAN_REVIEW"}
  ]
}
```

### Intermediate: teacher escalation and human review

The teacher is called only for the conflict field with a minimized evidence payload. It returns a scoped conflict, not a guessed value:

```json
{
  "stage": "TEACHER_ESCALATION",
  "teacher": {"model": "large-model-x@2026-01-01", "promptVersion": "extract-with-ontology@3.2"},
  "request": {"field": "floodExclusion", "evidenceSegments": ["seg-p2", "seg-p3"], "ontologySubset": ["Endorsement", "Exclusion", "Coverage"]},
  "response": {"status": "AMBIGUOUS", "value": null, "evidence": [{"page": 2, "quote": "Flood damage is excluded for locations outside Zone X."}], "reason": "location zone missing"},
  "validation": {"schema": "pass", "evidence": "pass", "scope": "pass", "disposition": "SILVER_REVIEW"}
}
```

Expert review produces a gold event and clarifies that the packet retains a scope qualifier:

```json
{
  "stage": "HUMAN_REVIEW",
  "reviewEventId": "rev-00421-008",
  "reviewer": {"id": "expert-07", "role": "insurance-expert", "authority": "high-impact-scope"},
  "task": "rt-00421-001",
  "decision": "GOLD_EDIT",
  "value": {"floodExclusion": "EXCLUDED_OUTSIDE_ZONE_X", "locationZone": null},
  "reasonCodes": ["MISSING_LOCATION_ZONE"],
  "evidenceUsed": ["seg-p2#end-7", "seg-p3#seepage"],
  "requiresSecondReview": true,
  "reviewBatch": "review-batch-2026-01-10"
}
```

### Intermediate: dataset update and model learning cycle

The reviewed event enters a candidate dataset version with split/leakage checks; the old frozen test set remains intact, and a new-template holdout is added:

```json
{
  "stage": "DATASET_UPDATE",
  "baseDataset": "ds-2026-12-22",
  "newDataset": "ds-2027-01-15",
  "newGoldEvents": 56,
  "newSilverEvents": 18,
  "split": {"train": 82, "dev": 19, "test": 24, "newTemplateHoldout": 6},
  "leakageChecks": {"policyCluster": "pass", "templateFamily": "pass", "goldTestInTraining": "pass"},
  "frozenOldTest": "ds-2026-12-22/test/gold",
  "trainingRun": {
    "experimentId": "learn-2027-01-15",
    "baseModel": "small-instruct-2@abc123",
    "method": "LoRA",
    "config": {"rank": 16, "alpha": 32, "dropout": 0.05, "seed": 17, "epochs": 3},
    "datasetDigest": "sha256:7e10..."
  }
}
```

### Intermediate: evaluation return and release gate

The evaluation report shows improvement on the targeted slices while retaining a regression check on high-risk false positives:

```json
{
  "stage": "EVALUATION",
  "candidate": "policy-slm@4.3.0-rc1",
  "baseline": "policy-slm@4.2.0",
  "testSet": "ds-2026-12-22/test/gold",
  "results": [
    {"metric": "fieldF1", "baseline": 0.90, "candidate": 0.915},
    {"metric": "evidenceSupport", "baseline": 0.92, "candidate": 0.93},
    {"metric": "highRiskFalsePositiveRate", "baseline": 0.03, "candidate": 0.015},
    {"metric": "newTemplateFieldF1", "baseline": 0.73, "candidate": 0.89},
    {"metric": "evidenceSupportOnFloodExclusion", "baseline": 0.80, "candidate": 0.91}
  ],
  "gateResults": [
    {"gate": "overallF1>=baseline", "result": "pass"},
    {"gate": "highRiskFalsePositiveRate<=0.02", "result": "pass"},
    {"gate": "newTemplate>=0.85", "result": "pass"},
    {"gate": "evidenceSupport>=0.90", "result": "pass"}
  ],
  "decision": "ELIGIBLE_FOR_CANARY"
}
```

Registry promotion records artifact digests, data/model lineage, approvals, canary routing, and rollback:

```json
{
  "stage": "REGISTRY_RELEASE",
  "releaseId": "rel-2027-01-20-policy-slm-4.3.0",
  "model": "policy-slm@4.3.0",
  "artifactDigest": "sha256:...",
  "dataset": "ds-2027-01-15",
  "evaluationReport": "eval-report-2027-01-20-01",
  "approvals": {"model-risk": "approved", "privacy": "approved", "domain-steward": "approved"},
  "routing": {"canaryPercent": 5, "fastPath": "policy-slm@4.3.0", "escalation": ["teacher", "human-review"]},
  "rollback": {"to": "policy-slm@4.2.0", "tested": true}
}
```

### Output

The service returns a response for `doc-00421` plus a routing/review plan:

```json
{
  "responseId": "resp-cap-2026-12-25-00421",
  "documentId": "doc-00421",
  "sourceSha256": "9b1e...c72a",
  "acceptedAssertions": [
    {"field": "policyNumber", "value": "PL-2048", "evidence": ["seg-p1#policy-number"], "validators": ["schema:pass", "evidence:pass"]},
    {"field": "insuredName", "value": "Northstar Manufacturing GmbH", "evidence": ["seg-p1#insured-name"], "validators": ["schema:pass", "evidence:pass"]},
    {"field": "effectivePeriod", "value": {"start": "2026-01-01", "end": "2026-12-31"}, "evidence": ["seg-p1#policy-period"], "validators": ["schema:pass", "evidence:pass", "dateOrder:pass"]},
    {"field": "coverageLimit", "value": {"amount": 2500000, "currency": "USD"}, "evidence": ["p1-t1#row-0"], "validators": ["schema:pass", "evidence:pass", "tableBinding:pass"]}
  ],
  "reviewItems": [
    {"field": "floodExclusion", "status": "CONFLICT", "route": "HUMAN_REVIEW", "reason": "missing location zone", "evidence": ["seg-p2#end-7", "seg-p3#seepage"]}
  ],
  "versions": {"task": "2.1.0", "ontology": "insurance-core:2026-04", "parser": "pdf-layout-1.4.2", "model": "policy-slm@4.2.0", "router": "router-2.1.0"},
  "nextActions": ["queue floodExclusion for expert review", "do not publish floodExclusion assertion until adjudicated"]
}
```

Readable summary for the service operator:

```text
Document doc-00421: 4 accepted fields (policyNumber, insuredName, effectivePeriod, coverageLimit);
all have verified direct evidence. 1 high-impact field (floodExclusion) is CONFLICT due to
missing location zone and queued for expert review. No flood assertion is published.
Model policy-slm@4.2.0; parser pdf-layout-1.4.2; source version 9b1e...c72a.
Evaluation/release loop: synchronized candidate 4.3.0-rc1 canary pending; rollback 4.2.0 ready.
```

![Figure 20.1 — End-to-end adaptive insurance document service](../../shared/diagrams/build/v4-capstone-service.svg)

*Figure 20.1. The capstone connects parse, SLM, teacher escalation, review, dataset, training, registry, production routing, and drift. Source: `shared/diagrams/v4-capstone-service.dot`.*

![Figure 20.2 — Operational event sequence for the integrated service cycle](../../shared/diagrams/build/v4-capstone-sequence.svg)

*Figure 20.2. From document arrival through parser fallback, field routing, review, dataset update, candidate release, monitoring and rollback. Source: `shared/diagrams/v4-capstone-sequence.dot`.*

## Integration test walkthrough: seven operational events

The earlier data trace shows the happy-path artifacts. A capstone is more convincing as an integration test when it also exercises deviations and feedback: an unfamiliar parser layout, an uncertain model field, a reviewer correction, a dataset update, a candidate release and a production regression followed by rollback. The following walkthrough uses only canonical identifiers from the volume: `doc-00421`, `policy-slm@4.2.0`, `ds-2026-12-22`, `ds-2027-01-15`, `policy-slm@4.3.0-rc1`, `policy-slm@4.3.0`, `eval-report-2027-01-20-01`, and rollback target `policy-slm@4.2.0`.

### Event 1 — A new document arrives

The intake service receives a synthetic commercial policy packet and validates prerequisites before any model sees text:

```json
{
  "eventId": "evt-2027-01-12-0001",
  "type": "DOCUMENT_RECEIVED",
  "tenant": "northstar-demo",
  "requestId": "cap-2026-12-25-00421",
  "documentId": "doc-00421",
  "filename": "policy_packet.pdf",
  "sourceSha256": "9b1e...c72a",
  "mime": "application/pdf",
  "pages": 3,
  "taskContract": "policy-field-extraction@2.1.0",
  "ontologyRelease": "insurance-core:2026-04",
  "parserProfile": "pdf-layout-1.4.2",
  "routePolicy": "route-policy-2026-01-11",
  "receivedAt": "2027-01-12T09:00:00Z"
}
```

Intake checks authentication/tenant scope, file type/size, duplicate request/idempotency key, source digest, supported document family and availability of the pinned task/ontology/schema versions. It stores immutable source bytes, records the digest and emits the event. If the task or ontology version is unavailable, the request fails before parsing; it is not silently evaluated under a different contract. If the same request retries with the same idempotency key, it returns the original request trail rather than creating duplicate work.

### Event 2 — The parser encounters an unfamiliar layout

Page 3 matches an unseen layout signature (the synthetic analogue of the new endorsement/scan template from Chapter 17). The parser cannot safely rely on native text alone; it records the trip through recovery layers:

```json
{
  "eventId": "evt-2027-01-12-0002",
  "type": "PARSE_FALLBACK",
  "documentId": "doc-00421",
  "sourceSha256": "9b1e...c72a",
  "templateSignature": "layout-tmpl-2026-C",
  "route": ["pdf-text-layout", "layout-fallback-v2", "ocr-region"],
  "status": "PARSED_WITH_WARNINGS",
  "pagesPartial": [3],
  "warnings": [
    {"code": "UNKNOWN_LAYOUT_SIGNATURE", "page": 3, "severity": "medium"},
    {"code": "OCR_LOW_CONFIDENCE_TOKEN", "page": 3, "token": "Seepage", "confidence": 0.62}
  ],
  "criticalFieldRisk": ["floodExclusion", "waterDamageCoverage"],
  "retryable": false
}
```

The parser preserves page/block/bbox provenance, keeps the original page render, records parser component versions and emits the warning; it does not mark the document clean. Because the layout is unfamiliar and the warning affects a high-impact field, the parser result sets an additional routing flag. A deterministic pre-check could route affected fields directly to review; in this trace, extraction still runs to isolate which fields are sound, and only flagged fields escalate. Page 1/2 evidence remains usable, so a single bad page does not force a total failure. If no usable text is produced for a required page, the parser returns `PARSING_PARTIAL` for that field and blocks acceptance; it never fabricates a negative `NOT_FOUND` from an unread page.

### Event 3 — The extraction model is uncertain

The fast model runs on focused evidence. Low-risk fields pass schema/evidence/semantic validation and are eligible for fast-path acceptance; high-impact fields are not accepted because of conflict/ambiguity and elevated criticality:

```json
{
  "eventId": "evt-2027-01-12-0003",
  "type": "CANDIDATES_VALIDATED",
  "model": "policy-slm@4.2.0",
  "taskVersion": "2.1.0",
  "fields": [
    {"field": "policyNumber", "status": "FOUND", "evidenceValid": true, "route": "FAST_ACCEPT"},
    {"field": "insuredName", "status": "FOUND", "evidenceValid": true, "route": "FAST_ACCEPT"},
    {"field": "effectivePeriod", "status": "FOUND", "evidenceValid": true, "route": "FAST_ACCEPT"},
    {"field": "coverageLimit", "status": "FOUND", "evidenceValid": true, "tableBinding": "pass", "route": "FAST_ACCEPT"},
    {"field": "floodExclusion", "status": "CONFLICT", "evidenceValid": true, "criticality": "high", "route": "TEACHER_ESCALATION"},
    {"field": "waterDamageCoverage", "status": "AMBIGUOUS", "evidenceValid": true, "criticality": "high", "route": "TEACHER_ESCALATION"}
  ],
  "budget": {"teacherCallsUsed": 0, "maxTeacherCalls": 2, "maxCostUsd": 0.15}
}
```

The router sends only the two unresolved high-impact fields to the teacher with minimized evidence, prompt/contract versions and stop conditions. The teacher returns a candidate for `waterDamageCoverage` that passes validation and can be accepted after the required policy check; for `floodExclusion` it returns `AMBIGUOUS` because the location zone is missing. The teacher output remains silver/review, never gold. If the teacher times out or exceeds budget, both fields route to human review; no value is filled in because the budget ended.

### Event 4 — A reviewer corrects the result

The review task shows the source page crop, exact evidence, definitions, candidate/teacher proposals and reason codes. The expert records an append-only adjudication event with authority and evidence:

```json
{
  "eventId": "rev-00421-008",
  "type": "REVIEW_ADJUDICATION",
  "documentId": "doc-00421",
  "sourceSha256": "9b1e...c72a",
  "task": "rt-00421-001",
  "reviewer": {"id": "expert-07", "role": "insurance-expert", "authority": "high-impact-scope"},
  "field": "floodExclusion",
  "decision": "GOLD_EDIT",
  "priorCandidate": {"status": "CONFLICT", "value": null},
  "correctedValue": {
    "status": "FOUND",
    "value": {"disposition": "EXCLUDED_OUTSIDE_ZONE_X", "locationZone": null},
    "evidence": [
      {"page": 2, "quote": "Flood damage is excluded for locations outside Zone X."},
      {"page": 3, "quote": "Water damage caused by seepage is excluded unless caused by a sudden pipe burst."}
    ]
  },
  "reasonCodes": ["MISSING_LOCATION_ZONE", "SCOPE_QUALIFIER_REQUIRED"],
  "requiresSecondReview": true,
  "secondReview": {"reviewer": "expert-12", "decision": "CONCUR", "at": "2027-01-12T11:20:00Z"}
}
```

The reviewer cannot overwrite the earlier candidate or invent evidence; the event links to prior candidate version, authoritatively sets the corrected disposition, and queues a second review because the field is high-impact. Until the second review concurs, the result remains review-pending; no new gold label is emitted. After concurrence, the service response includes the accepted field with reason codes and both evidence spans, and the review event becomes eligible for dataset assembly. This is the key boundary from Chapters 5 and 9: a plausible teacher answer or a single reviewer edit is not automatically ground truth.

### Event 5 — The corrected example enters a future training dataset

Dataset assembly reads eligible review events and creates a new candidate dataset rather than mutating the frozen previous one:

```json
{
  "eventId": "ds-2027-01-15",
  "type": "DATASET_FROZEN",
  "baseDataset": "ds-2026-12-22",
  "taskVersion": "2.1.0",
  "ontologyRelease": "insurance-core:2026-04",
  "sources": {"goldReviewEvents": 56, "silverTeacher": 18, "synthetic": 0},
  "groups": {"groupBy": ["policyCluster", "templateFamily", "time"], "newTemplateSlice": "layout-tmpl-2026-C"},
  "splits": {"train": 82, "dev": 19, "test": 24, "newTemplateHoldout": 6},
  "leakageChecks": {"goldTestInTraining": "pass", "samePacketAcrossSplits": "pass", "templateLeak": "pass"},
  "frozenOldTestSet": "ds-2026-12-22/test/gold",
  "manifestDigest": "sha256:7e10...",
  "labelOrigins": {"human_gold": 380, "teacher_silver_filtered": 1480, "synthetic": 120}
}
```

The reviewed correction is linked to the source document/version, parser profile, reviewer authority, second review and evidence span. The old test set remains unchanged; the new layout slice is held out from training so the next evaluation actually measures generalization to the unfamiliar template. Duplicate packets and template-family leakage are checked before freezing. Only after these checks does `ds-2027-01-15` become eligible for a training run; if leakage fails or sample sizes are insufficient, the dataset remains candidate and the cycle returns to review/data collection.

### Event 6 — A new model passes evaluation and is deployed

A LoRA fine-tune using `ds-2027-01-15` (plus the retained baseline source/contract versions) produces candidate `policy-slm@4.3.0-rc1`. Evaluation compares it with `policy-slm@4.2.0` on the old frozen test and new-template holdout; gates include grounded F1, evidence support, high-risk false positives and slice regressions. On pass, the candidate is trained/tagged as release bundle `policy-slm@4.3.0` with manifest/lineage/approvals from Chapter 15:

```json
{
  "eventId": "rel-2027-01-20-policy-slm-4.3.0",
  "type": "MODEL_PROMOTED",
  "bundle": "policy-slm@4.3.0",
  "previousProduction": "policy-slm@4.2.0",
  "dataset": "ds-2027-01-15",
  "evaluationReport": "eval-report-2027-01-20-01",
  "gatePolicy": "volume4-release-gates@1.0.0",
  "approvals": ["model-risk", "privacy", "domain-steward"],
  "canary": {"initialPercent": 5, "eligibleRoutes": ["printed-text", "clean-table", "new-endorsement-template-2026-C"], "excludedRoutes": ["high-risk-unresolved"]},
  "rollback": {"target": "policy-slm@4.2.0", "tested": true, "loadTested": true},
  "artifactDigest": "sha256:...",
  "promptTemplate": "extract-policy-fields@3.2.0",
  "parserProfile": "pdf-layout-1.5.0"
}
```

The registry enforces the promotion state machine: training → candidate → validated → staged → shadow → canary → production. Shadow/canary traffic is compared on the same route mix; high-risk routes stay on the baseline/review path until specific evidence supports them. The release is not complete merely because offline gates passed; canary guardrails and rollback readiness must be verified. The bundle records the parser/prompt changes alongside weights so rollback restores a coherent set of versions rather than swapping only model weights.

### Event 7 — Production monitoring detects a regression and triggers rollback

After broader rollout, monitoring compares live-like canary and baseline on slices. Suppose the new template routing behaves well on average, but a low-frequency scanned-endorsement slice produces an elevated high-risk false-positive rate on `floodExclusion`; telemetry shows the route mix and evidence support, not raw sensitive text:

```json
{
  "eventId": "mon-2027-02-03-0042",
  "type": "GUARDRAIL_BREACH",
  "bundle": "policy-slm@4.3.0",
  "baseline": "policy-slm@4.2.0",
  "window": "2027-02-02T00:00Z/2027-02-03T00:00Z",
  "slice": "scanned-endorsement",
  "metrics": {
    "highRiskFalsePositiveRate": {"candidate": 0.034, "baseline": 0.014, "threshold": 0.02},
    "evidenceSupport": {"candidate": 0.88, "baseline": 0.92, "threshold": 0.90},
    "sampleSize": 240
  },
  "action": "ROLLBACK",
  "rollbackTarget": "policy-slm@4.2.0",
  "freezePromotion": true,
  "incidentId": "inc-2027-02-03-01"
}
```

The controller immediately shifts traffic back to `policy-slm@4.2.0` (and restores its prompt/parser/router policy versions), freezes promotion for `4.3.0`, and marks affected auto-accepted fields for review/correction if policy requires. The incident runbook preserves logs/audit events and the failing evaluation/canary evidence; root-cause analysis updates the regression fixture with the scanned-endorsement pattern and adds a holdout slice before the next training cycle. Retraining is not automatic: the next cycle must collect reviewed gold, test parser/retrieval/contract hypotheses, evaluate against old and new holdouts, and pass registry/canary/rollback gates again. This closes the loop from production observation back to safe adaptation.

## API contracts and failure injection

The service's external contract can remain small even while internal components evolve. A minimal illustrative API surface:

| Operation | Request boundary | Success/response boundary | Failure behavior |
|---|---|---|---|
| `POST /documents` | authenticated tenant, idempotency key, file/source reference, task/ontology/schema versions | `202` with `documentId`, `requestId`, immutable digest and version pins | `400` unsupported input, `409` duplicate/idempotency conflict, `403` tenant/policy denial |
| `GET /documents/{id}/trace` | tenant scope + document ID | append-only stage events, warnings, route/version metadata; redacted according to role | `404`/`403` without leaking other tenants |
| `GET /reviews/{taskId}` | reviewer role/field permissions | evidence crops/spans, candidate versions, definitions, reason codes | `403` for restricted fields; stale-source banner if digest/version changed |
| `POST /reviews/{taskId}/events` | reviewer identity, decision, evidence reference, reason codes | new append-only review event ID and current task state | reject edit without evidence/authority; require second review for high-impact |
| `GET /models/{bundleId}` and `/releases/{id}` | approved role | manifest, lineage, evaluation summary, approvals, canary/rollback target | never expose secrets; unapproved artifact download denied |
| `POST /releases/{id}/rollback` | incident/on-call role + reason | traffic switch event, verified baseline bundle, audit event | fail if rollback target incompatible/unavailable; alert operator |

An example error envelope should avoid leaking restricted content while remaining actionable:

```json
{
  "error": {
    "code": "PARSING_PARTIAL",
    "message": "Required page could not be parsed with sufficient confidence.",
    "requestId": "cap-2026-12-25-00421",
    "field": "floodExclusion",
    "failedPage": 3,
    "retryable": false,
    "nextAction": "REVIEW_OR_REPROCESS_WITH_APPROVED_PARSER",
    "auditEventId": "evt-2027-01-12-0002"
  }
}
```

Failure-injection tests should be part of the integration gate:

| Injection | Expected behavior | Evidence written |
|---|---|---|
| Corrupt/unreadable page or unsupported file | Reject or `PARSING_PARTIAL`; no fabricated negative/positive | Parser warning/error event, request trace |
| Unfamiliar layout | Fallback parse with warning and partial flags; affected fields route away from auto-accept | Layout signature, parser component versions, evidence coordinates |
| Model timeout/schema-invalid output | Bounded retry once; then teacher/review or controlled partial | Raw/error summary, retry budget, route decision |
| Teacher timeout/budget exhaustion | Stop escalation; route unresolved fields to review; accepted low-risk fields remain | Budget ledger, audit event, no unreviewed value accepted |
| Stale source hash during review | Invalidate/reissue task; never write gold against stale evidence | Review event rejection/staleness record |
| Dataset leakage check failure | Do not freeze/use dataset; return to data collection/split repair | Leakage report and owner action |
| Canary high-risk guardrail breach | Automatic rollback to verified baseline; freeze candidate promotion | Incident/rollback event, affected slice/metrics, preserved evidence |
| Rollback target missing/incompatible | Fail closed, alert on-call, hold traffic if safe mode exists | Deployment/incident event and operator notification |

## Operational metrics and acceptance criteria

The service's operating dashboard should separate quality, safety, reliability and economics:

| Dimension | Metric | Illustrative acceptance target |
|---|---|---|
| Grounded quality | Grounded field F1 and evidence support by field/slice | No high-risk slice below agreed gate; overall evidence support ≥0.90 in synthetic release gate |
| Safety/routing | High-risk false-positive rate; unresolved conflict auto-accept rate | High-risk false-positive ≤0.02 and unresolved conflict auto-accept = 0 |
| Review operations | Queue age/SLA, reviewer disagreement, stale-review rate | High-risk tasks within SLA; disagreement adjudicated; stale tasks rejected |
| Reliability | p95 latency, timeout/error rate, retry amplification, rollback time | Within service SLO; rollback target validated; no unbounded retries |
| Economics | Cost per accepted/correct decision, teacher/review share | Tracked by route/slice and budget ceilings; no untracked escalation spend |
| Governance | Audit completeness, approval coverage, security/negative-test pass, deletion propagation | Release blockers if missing; all exceptions documented with owner/expiry |

For the capstone as a **book integration test**, acceptance means: the synthetic replay exits successfully; every chapter artifact referenced in the trace exists in the earlier chapter map; canonical schemas validate the example records; identifiers/versions match the consistency audit; and the security/simulation boundary is explicit. For a **real deployment**, acceptance additionally requires independent editorial/legal/privacy review, real-data evaluation, verified provider/license terms, production security tests and operational ownership. The next section states that boundary plainly.

## Integration test map to companion fixtures

The capstone's synthetic trace has a local, offline counterpart in `examples/domain-adaptive-insurance/`. The mapping is deliberate: the book's artifacts and the executable fixtures use the same IDs and status vocabulary, while the lab remains explicit about what it does and does not simulate.

| Capstone artifact/event | Companion fixture/script | What the replay verifies | Simulation boundary |
|---|---|---|---|
| Source packet and parser evidence | `data/policy_packet.txt`, `data/parse_evidence.json` | Evidence spans resolve; OCR warning routes review | No live OCR/layout service |
| Candidate extraction | `data/candidates.jsonl` | Four accepted fields + one high-impact conflict; schema/evidence checks | Recorded model output, not inference |
| Teacher escalation | `data/teacher_response.json` | Teacher result stays silver/review; no auto-gold | Recorded teacher response |
| Reviewer adjudication | `data/review_event.json` | Authority, reason codes, evidence and second-review flag | Deterministic fixture event |
| Dataset lineage | `data/dataset_card.json` | Versioned split/leakage checks; old test retained | Synthetic counts/splits |
| Evaluation and gates | `data/evaluation_report.json`, `data/registry_release.json` | Gate decisions, lineage, canary/rollback fields | Illustrative metrics, not benchmark claims |
| Lifecycle orchestration | `run_lifecycle.py` | Stages 1–8 produce manifest/artifacts in order | Local Python, no production services |
| Dispatch/corpus bridge | `run_dispatch_lab.py`, `data/dispatch_fixtures.json` | SQL-first routing, citations, TFA, table severity, abstention and cost | Synthetic corpus, no real vector/SQL store |

Run the replay from `examples/domain-adaptive-insurance/` using the commands in its README, then inspect `build/lifecycle/lifecycle_manifest.json`, `build/report.json`, and `build/dispatch/report.json`. The expected output must include the accepted/review split for `doc-00421`, the `ds-2027-01-15` dataset update, the candidate/release/rollback versions and the deterministic dispatch outcomes. If a reader changes one fixture (for example changes a hash or removes an evidence span), the replay should fail at the relevant gate rather than silently producing a response. This is the practical meaning of the book as one system test: the same canonical identifiers and evidence rules are exercised end to end, while every production-only control is named rather than implied.

## Acceptance checklist and limitations

**Acceptance checklist for the synthetic capstone:**

- [ ] Every accepted assertion has source version, evidence span, and validator results.
- [ ] High-impact conflict is routed to review; no assertion is accepted from an unresolved conflict.
- [ ] Candidate and teacher outputs preserve raw evidence and model/prompt versions.
- [ ] Dataset update has version, split/leakage checks, and old frozen test retained.
- [ ] Release uses registry lineage, approvals, canary route, and tested rollback.
- [ ] Security review covers tenant boundary, external teacher, retention, and access controls.
- [ ] Evaluation reports slices, evidence support, abstention/conflict behavior, latency, cost.

**Limitations and simulation boundary:** all data, metrics, model outputs, registry entries and incident events in this chapter are synthetic/illustrative; no production deployment, real insurer compliance, or independent evaluation is claimed. The companion `examples/domain-adaptive-insurance` scripts are deterministic offline simulations/fixture checks, not production OCR, model training, serving, identity, or incident systems. OCR/layout parser versions and model/provider licenses must be verified before any real use; the synthetic packet omits location zone, so the capstone's correct behavior is conflict routing, not a guessed flood assertion. Any production claim must be backed by environment-specific security tests, real reviewed data, operational telemetry and governance approval as described in Chapters 15–18.

| Layer | Simulated in this capstone | Required for a production claim |
|---|---|---|
| Parser/OCR | Recorded synthetic parse fixture and warning | Versioned parser/OCR service with real page geometry, retry/error handling and benchmark |
| Extraction/teacher | Recorded candidates and response fixtures | Deployed model/teacher services with version pins, latency/cost telemetry and validators |
| Review | Synthetic review event/UI contract | Authenticated reviewer workflow, field permissions, SLA and audit storage |
| Dataset/training/evaluation | Deterministic fixtures and illustrative metrics | Immutable data snapshots, real training/evaluation runs, leakage/quality audits |
| Registry/routing/canary/rollback | Documented contracts and fixture events | Immutable artifact registry, traffic controller, monitoring and tested rollback |
| Security/privacy | Threat model and synthetic checks | Tenant isolation, PII/retention controls, provider review, penetration/negative tests and incident drills |

## Implementation notes: replay and release checklist

A capstone replay script should run the flow over fixtures without calling production systems:

1. load `doc-00421` bytes and verify `sha256`;
2. run parser fixture and assert page/table/warning outputs;
3. run candidate extraction fixture and assert field/evidence/status values;
4. run validators and assert `floodExclusion` routes to human review;
5. apply teacher fixture and assert it remains silver/review, not accepted gold;
6. apply reviewer fixture and assert gold event has authority, evidence, reason code;
7. build dataset split fixture and assert leakage checks pass;
8. run evaluation fixture and assert high-risk and new-template gate checks pass;
9. verify registry record includes artifact digest, lineage, approvals, canary/rollback;
10. write a final audit bundle containing only synthetic records and version pins.

Expected replay output should include:

```text
PASS: parsed 3 pages, 1 table, 2 warnings
PASS: 4 accepted fields with resolved evidence; 1 conflict routed to review
PASS: teacher candidate remains silver; no gold assertion without review event
PASS: dataset ds-2027-01-15 split/leakage checks passed
PASS: candidate policy-slm@4.3.0-rc1 gates passed; rollback policy-slm@4.2.0 tested
```

Keep this replay deterministic and independent of external model providers; provider-dependent paths use recorded fixtures with explicit `recorded`/`not rerun` labels. Production deployment still requires real data review, security/privacy approval, and provider/license verification.

## Synanton boundary mapping for the capstone

The capstone trace is a contract-level engineering reference for Synanton's domain-adaptive capability, not evidence that an integrated Synanton deployment exists. Each stage maps to a bounded responsibility:

| Capstone stage | Synanton boundary | Required handoff evidence |
|---|---|---|
| Parse and evidence | SCEP / Content Extractor | Source digest, page/bbox/table evidence, parser version/profile [CE-REPO] |
| Semantic candidate extraction | Ontony extraction/interpretation contracts | Task/ontology version pins, candidate status/evidence, model revision [ON-REPO] |
| Teacher escalation | Ontony teacher/review artifacts; external teacher contract | Prompt/model/prompt version, raw response, validation disposition, silver boundary [RES-DOCUSIGN-SLM] |
| Human adjudication | Domain authority workflow around Ontony artifacts | Reviewer role/authority, reason codes, evidence used, append-only event; no auto-gold |
| Versioned dataset | Experiment Factory / dataset governance | Source/annotation digests, split policy, gold/silver/synthetic eligibility, leakage checks |
| Fine-tune/distill/evaluate | Volume IV engineering contracts; Platform model-execution meaning; GPU Runtime physical execution | Base revision, adapter/config/seed, frozen test set, slice/evidence metrics, gate decisions |
| Registry and promotion | Volume IV registry contract; Experiment Factory reproducibility | Artifact digest, dataset/eval links, approvals, canary config, tested rollback [DOC-MLFLOW-REGISTRY] |
| Graph/projection consumption | GraphLab / Relix boundary | Only accepted assertions with source/revision/interpretation provenance; no automatic promotion of silver or teacher output [GL-REPO] |
| Change/drift learning | Resolutor/Equalix impact and execution boundaries plus Volume IV drift cycle | Drift report, reviewed new examples, dataset version, re-evaluation before promotion |

This mapping deliberately leaves the status of each Synanton component at the evidence level established in Volume II: SCEP/GraphLab offline slices and Ontony utilities have implemented/test-backed pieces, while full integration, canonical construction, production adaptive training, and platform-wide temporal/security conformance are not claimed [SYN-MATURITY]. A real implementation should fail closed at each missing handoff rather than presenting the synthetic trace as deployed behavior.

## Combining deterministic dispatch with the adaptive lifecycle

The capstone can run in two complementary modes that share evidence and version pins. In the **deterministic dispatch mode** (Chapter 19), a question/task is parsed into typed filters, a curated corpus index narrows candidates, tables/TOC/keywords retrieve evidence, and controlled extraction returns typed fields with citations; a count/aggregation question may be answered by SQL over the index, while content questions use cited passages. In the **adaptive lifecycle mode** (Chapters 1–18), reviewed field examples update a versioned dataset, a specialized model is trained/evaluated against frozen gold, and registry/canary/routing controls decide when it serves production traffic. The two modes meet at the accepted-assertion boundary: deterministic parsing and custom-field retrieval can improve coverage and evidence without a new training run, while the learned model handles residual recognition/normalization that survives good parsing and retrieval [RES-TDS-DOC-INTEL] [RES-DOCUSIGN-CUSTOM-EXTRACTIONS]. Vendor architecture examples show how the operational layers can be orchestrated at scale [RES-DOCUSIGN-SCALE-ARCH] [RES-OCTUS-DOC-PIPELINE], and the parsing survey provides the broader method context [RES-DOCPARSING-SURVEY-2026].

## Relationship to the graph-first corpus and recorded Qwen case study

Two research artifacts intentionally sit beside the capstone rather than being merged into its synthetic service trace:

- **Graph-first corpus construction (Chapter 11).** The capstone's fixed `doc-00421` packets are a curated synthetic fixture set. The graph-first method is the generative complement: construct hidden scenario truth from the bounded ontology/task contract, render original document templates with fact-to-span provenance, derive positive/negative/unknown labels from scenario truth, hold out template families, and validate the corpus factory before scaling. It is a practical way to generate new controlled training/evaluation variants, but template holdout is not proof of real-document understanding.
- **Recorded Qwen3-4B case study (Chapter 14).** The field-guide's frozen QLoRA candidate-matching experiment is a narrow, versioned research baseline with a one-time 180-record synthetic evaluation, not the capstone model or a release gate. Its frozen identity, recorded metrics, exact-vs-containment distinction, and limitations remain traceable to Ontony artifacts [RES-ONTONY-QWEN-POC]; the capstone defines a broader document-service lifecycle and does not inherit those recorded scores as its own results.

If a future capstone version uses a graph-first corpus or a fine-tuned adapter from that research line, treat it as a new versioned experiment with new dataset manifests, independent evaluation, and explicit authorization; do not overwrite the recorded v0.1 evidence or silently promote its numbers into the service claim.

## Common mistakes and trade-offs

- Publishing the flood-exclusion assertion despite the missing location zone; the capstone's correct output is a review item, not a guess.
- Letting teacher responses bypass schema/evidence validation or entry into the silver layer.
- Reusing the old frozen test set after adding a new template without a separate holdout and leakage check.
- Promoting a candidate model without registry lineage, approvals, canary routing, and tested rollback [DOC-MLFLOW-REGISTRY].
- Treating synthetic improvement as evidence of real-world production accuracy.

## Exercises with expected outcomes

1. Add a missing location-zone page to the synthetic packet and rerun the trace. **Expected:** the flood exclusion evidence now supports a scope-qualified value or a narrower review item; neither unstructured guessing nor silent acceptance occurs.
2. Introduce a stale-source test by changing the pinned `sourceSha256` after candidate extraction. **Expected:** evidence validation fails, the candidate is quarantined, and no assertion is published.
3. Add a second reviewer to `floodExclusion` with a different decision. **Expected:** disagreement is stored as a review event requiring adjudication; neither label silently overwrites the other.

## Summary

The capstone ties together immutable evidence, multimodal parsing, versioned ontology/task contracts, evidence-bearing extraction, teacher escalation, structured expert review, leakage-safe datasets, measured fine-tuning/distillation, registry release, routing, drift, and security controls. Its purpose is to show how each intermediate artifact makes the next decision inspectable—not to present an unverified production system.

## References

- **[RES-DOCUSIGN-SLM]** DocuSign, "How a Small Model Learned to Do a Large Model's Job at DocuSign's Scale," vendor engineering case study, https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale (retrieved 2026-12-24; vendor-reported).
- **[STD-NIST-GENAI]** NIST, "Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile (AI 600-1)," https://doi.org/10.6028/NIST.AI.600-1 (government framework).
- **[DOC-MLFLOW-REGISTRY]** MLflow, "MLflow Model Registry," https://mlflow.org/docs/latest/ml/model-registry (project documentation; verify current APIs).
- **[CE-REPO]** Synanton Content Extractor / SCEP, pinned repository baseline recorded in `knowledge-base/repository-status/status.json`.
- **[ON-REPO]** Synanton Ontony, pinned repository baseline recorded in `knowledge-base/repository-status/status.json`.
- **[GL-REPO]** Synanton GraphLab, pinned repository baseline recorded in `knowledge-base/repository-status/status.json`.
- **[SYN-MATURITY]** Synanton, "Uniqueness, Strengths, and Comparison," local architecture review document, `synanton/` collection.
- **[RES-TDS-DOC-INTEL]** Angela Shi and Kezhan Shi, "Enterprise Document Intelligence: A Series on Building RAG Brick by Brick, from Minimal to Corpus scale," Towards Data Science, May 2026, https://towardsdatascience.com/document-intelligence-a-series-on-building-rag-brick-by-brick-from-minimal-to-corpus-scale/ (practitioner series; local snapshot reviewed).
- **[RES-DOCUSIGN-CUSTOM-EXTRACTIONS]** DocuSign AI Team, "Turning a Loose Field Definition Into a Reliable Contract Extraction," vendor engineering blog, 2026, https://www.docusign.com/blog/how-docusign-enables-custom-extractions (vendor-reported).
- **[RES-DOCUSIGN-SCALE-ARCH]** DocuSign AI Team, "Architecting for Millions: How Docusign Processes Contracts at Scale," vendor engineering blog, 2026, https://www.docusign.com/blog/architecting-for-millions-how-docusign-processes-agreements-at-scale (vendor-reported).
- **[RES-OCTUS-DOC-PIPELINE]** Yihnew Eshetu and Jhonatan Acelas, "Inside the document extraction pipeline behind CreditAI," Octus engineering blog, Aug 2026, https://octus.com/resources/blog/inside-the-document-extraction-pipeline-behind-credit-ai/ (vendor-reported).
- **[RES-DOCPARSING-SURVEY-2026]** Qintong Zhang et al., "Document Parsing Unveiled: Techniques, Challenges, and Prospects for Structured Data Extraction," arXiv:2410.21169v5, 2026, https://arxiv.org/html/2410.21169v5 (research survey/preprint).
- **[RES-ONTONY-QWEN-POC]** Ontony, "Qwen3-4B graph-first insurance candidate-matching PoC reports and frozen artifacts," `synanton/ontony` at pinned revision recorded in `knowledge-base/sources/source-catalog.jsonl`; recorded result, not independently reproduced in this book.
