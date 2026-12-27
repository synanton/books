# Model Registry, Provenance, and Release Management

## Learning objectives and prerequisites

After this chapter, you should be able to:

- define a model artifact as a reproducible bundle of weights/adapters, tokenizer, configs, data, evaluation, and governance records;
- record model lineage and approvals in a registry;
- design staged promotion with shadow, canary, rollback, and deprecation;
- prevent untracked model changes from bypassing evaluation and security gates.

Prerequisites are Chapters 1–14 and basic CI/CD/release-engineering concepts.


## Background and source context

**Why it matters.** A trained model is not just a weights file. It depends on a base model version, tokenizer, prompt, training dataset, configuration, runtime, evaluation, and approvals. Without a registry, a team cannot reliably answer which model produced a given assertion, what changed between releases, or how to roll back safely. Release management turns model adaptation into an auditable engineering lifecycle.

**Where the ideas come from.** Model-registry systems such as MLflow Model Registry provide standard concepts such as model versions, stages or aliases, lineage, and transitions [DOC-MLFLOW-REGISTRY]. NIST AI 600-1 emphasizes documented risk management and human review for generative AI systems [STD-NIST-GENAI], while provenance standards such as PROV-O offer a vocabulary for linking artifacts to their sources and activities [STD-PROV-O]. This chapter applies those ideas to a policy-extraction model family and a small, testable promotion workflow.

## Why a registry is not just a file store

A model is not only a set of weights. For document intelligence it is a bundle of: base model revision, tokenizer, task prompt/decoder config, training dataset and preprocessing, adapters, evaluation results, security/privacy review, license status, runtime dependencies, and approved routing policy. Without a registry, teams cannot answer "which model produced this assertion?" or "what changed between Tuesday and Friday?" [DOC-MLFLOW-REGISTRY] [STD-PROV-O].

A registry supports lineage and promotion, not truth. A registered model can still be wrong; the registry ensures the evidence needed to evaluate, compare, roll back, and audit is attached. Governance should tie model promotion to risk management and human approval for high-impact uses [STD-NIST-GENAI].

## Data trace: registering and promoting a policy SLM

### Input

A candidate model artifact from Chapter 12/13 has a reproducible configuration and evaluation report:

```json
{
  "candidate": {
    "modelName": "policy-slm",
    "version": "4.2.0-rc1",
    "baseModel": {"name": "small-instruct-2", "revision": "abc123", "license": "verify-commercial-use"},
    "tokenizer": {"revision": "tok-456"},
    "adapter": {"method": "LoRA", "path": "runs/run-lora-r16/adapter", "rank": 16, "alpha": 32},
    "taskContract": "policy-field-extraction@2.1.0",
    "ontologyRelease": "insurance-core:2026-04",
    "dataset": {"version": "ds-2026-12-22", "digest": "sha256:aa31..."},
    "trainingConfigDigest": "sha256:4c91...",
    "evaluationReport": "eval-report-2026-12-24-01",
    "evaluationResult": "BLOCKED_PENDING_FIX",
    "artifactDigest": "sha256:7d2f..."
  }
}
```

### Intermediate

The registry stores immutable versions and stage transitions. A blocked evaluation must prevent promotion, not remain only a dashboard warning:

```json
{
  "registry": "northstar-model-registry",
  "modelName": "policy-slm",
  "version": "4.2.0-rc1",
  "artifact": {
    "digest": "sha256:7d2f...",
    "baseModel": "small-instruct-2@abc123",
    "adapter": "lora-r16@sha256:3b90...",
    "tokenizer": "tok-456",
    "runtime": {"python": "3.11", "inferenceStack": "transformers-x.y", "quantization": "none"}
  },
  "lineage": {
    "dataset": "ds-2026-12-22",
    "trainingRun": "ft-2026-12-22-01",
    "trainingConfigDigest": "sha256:4c91...",
    "evaluationReport": "eval-report-2026-12-24-01",
    "codeCommit": "git:1a2b3c4"
  },
  "stage": "CANDIDATE",
  "stageTransitions": [
    {"from": "TRAINING", "to": "CANDIDATE", "at": "2026-12-24T09:00:00Z", "actor": "ml-pipeline"},
    {"from": "CANDIDATE", "to": "STAGING", "blocked": true, "reason": "evaluation gate blocked on floodExclusion high-risk slice"}
  ],
  "approvals": [
    {"role": "model-risk", "status": "pending"},
    {"role": "security-privacy", "status": "pending"},
    {"role": "domain-steward", "status": "pending"}
  ],
  "rollback": {"previousProduction": "policy-slm@4.1.3", "activationPointer": "production"}
}
```

A corrected candidate `4.2.0` with a fixed scope-checking policy and passing evaluation enters `STAGING`, then shadow/canary:

```json
{
  "version": "4.2.0",
  "stage": "CANARY",
  "evaluationReport": "eval-report-2026-12-26-01",
  "gateResult": "PASS",
  "canary": {
    "trafficPercent": 5,
    "comparisonBaseline": "policy-slm@4.1.3",
    "routes": ["printed-text", "clean-table"],
    "excludedRoutes": ["high-risk-exclusion"],
    "metrics": {"fieldF1": 0.92, "evidenceSupport": 0.94, "p95LatencyMs": 805, "errorRate": 0.012},
    "rollbackTrigger": {"highRiskFalsePositiveRate": ">0.02", "schemaFailureRate": ">0.005"}
  }
}
```

### Output

The release record links the production pointer, approvals, traffic policy, and monitoring to the model artifact. Promotion is an auditable event, not a mutable tag without history:

```json
{
  "releaseId": "rel-2026-12-27-policy-slm-4.2.0",
  "model": "policy-slm@4.2.0",
  "artifactDigest": "sha256:7d2f...",
  "previousProduction": "policy-slm@4.1.3",
  "promotionDecision": "PROMOTED",
  "approvals": {
    "model-risk": {"status": "approved", "actor": "risk-reviewer-3", "at": "2026-12-27T08:00:00Z"},
    "security-privacy": {"status": "approved", "actor": "privacy-reviewer-2", "at": "2026-12-27T08:20:00Z"},
    "domain-steward": {"status": "approved", "actor": "expert-07", "at": "2026-12-27T08:40:00Z"}
  },
  "rollbackPlan": {"to": "policy-slm@4.1.3", "tested": true, "owner": "ml-platform"},
  "routingPolicy": {"fastPath": "policy-slm@4.2.0", "escalation": ["teacher", "human-review"]},
  "monitoring": {"dashboard": "policy-slm-eval", "alerts": ["drift", "highRiskFalsePositive", "evidenceSupportDrop"]},
  "releasedAt": "2026-12-27T09:00:00Z"
}
```

![Figure 15.1 — Evaluation gates, registry promotion, canary, and rollback](../../shared/diagrams/build/v4-eval-release.svg)

*Figure 15.1. A registry links immutable artifacts, evaluation, approvals, canary routing, and rollback pointers. Source: `shared/diagrams/v4-eval-release.dot`.*

## Registry fields and promotion gates

At minimum, record:

- **Identity:** model name, semantic version, artifact digest, base model/tokenizer revisions.
- **Data lineage:** dataset version/digest, split policy, label-status counts, license/rights.
- **Code/config:** training code commit, config digest, seed, hardware, inference stack.
- **Evaluation:** frozen test set, per-slice metrics, gate results, error analysis links.
- **Governance:** approver roles, risk tier, privacy/security review, intended use, limitations.
- **Operations:** routing policy, canary metrics, alerts, rollback version, owner, deprecation date.

No candidate should reach production merely because it passed overall field F1. High-impact slice failures, missing evidence-support checks, unverified licenses, or missing rollback tests are promotion blockers.

## Verification and review

- Recompute artifact digest and verify it matches the registry record.
- Confirm training/eval code and dataset versions resolve from the registry.
- Audit approval roles and timestamps; verify no self-approval where separation is required.
- Test rollback to previous production version and confirm routing pointer update.
- Check canary monitors include slice-level and evidence metrics, not only latency/error rate.
- Confirm deprecation/retention policy for old model versions and consumer notice.

## Implementation notes: registry event schema and approval matrix

Registry mutations should be append-only events with actor, reason, and digest:

```json
{
  "eventId": "evt-reg-2026-12-27-004",
  "model": "policy-slm",
  "version": "4.2.0",
  "event": "STAGE_TRANSITION",
  "from": "CANARY",
  "to": "PRODUCTION",
  "actor": {"id": "release-manager-2", "role": "release-manager"},
  "evidence": {"evalReport": "eval-report-2026-12-26-01", "canaryReport": "canary-2026-12-27-01", "rollbackTest": "rollback-2026-12-27"},
  "artifactDigest": "sha256:7d2f...",
  "createdAt": "2026-12-27T09:00:00Z"
}
```

A minimal approval matrix for this volume:

| Change | Required reviewer(s) | Evidence |
|---|---|---|
| New model from candidate to staging | ML reviewer | Eval report, dataset lineage |
| Staging to canary | Model-risk + domain owner | Slice metrics, limitations, rollback test |
| Canary to production | Release manager + privacy/security | Canary report, incident plan, access review |
| Emergency rollback | On-call + release manager | Incident ID, previous digest, routing change event |
| Schema-only/prompt-only update | Task owner + eval reviewer | Regression report, version bump |

Separate deployment permission from model-training permission; otherwise an engineer can promote their own untested artifact. Keep `latest` mutable label only as a convenience alias that resolves through an audited pointer; production code must reference an immutable version/digest. Store retention/deprecation dates and notify downstream consumers before deleting artifacts.

## Versioning the whole document pipeline

In a production document system, a model version is only one of many artifacts that affect answer quality. DocuSign's vendor reports show iterative prompt/teacher/student generations and evaluation-platform changes [RES-DOCUSIGN-SLM]; Octus reports per-document processing jobs with observable state and idempotent re-runs as extraction improves [RES-OCTUS-DOC-PIPELINE]; TDS recommends relational storage of query logs, raw LLM JSON and typed results so cost, evaluation and audit read from one base [RES-TDS-DOC-INTEL]. A registry that stops at model weights is therefore incomplete. Record parser/OCR/layout versions, extraction schema/task versions, teacher prompt and SME guideline versions, evaluation dataset/test-set hashes, synthetic-judge models, routing policy, queue/lane configuration and review policy. These extra lineage fields let an incident reviewer answer "which version of which stage produced this value?" and let teams safely re-run an archive when a parser or model improves.

## Engineering methodology: reproducible bundles, promotion gates and rollback

A model registry is the control plane between experimentation and production. It should answer four questions without reading chat logs or asking an engineer: what exactly is running, what produced it, why was it allowed to run, and how do we safely stop or replace it? The answer is an immutable artifact bundle plus an append-only event history and executable policies.

### What belongs in a model artifact bundle

Treat the deployable unit as a bundle rather than a single weights file. At minimum record:

| Component | Example | Why it must be pinned |
|---|---|---|
| Base model | name + revision/commit/digest | Same adapter on a different base behaves differently |
| Adapter/weights | file hashes, merge status, rank/config | Defines the learned change actually shipped |
| Tokenizer | revision, vocabulary files, special tokens | Chat-template or tokenization drift changes outputs |
| Prompt/task config | prompt template hash, task contract, ontology release, output schema | Inference is a function of prompt + contract, not weights alone |
| Runtime | Python, framework/library versions, quantization, device settings | Kernel/quantization differences can shift outputs/latency |
| Training data | dataset version + manifest hashes, split policy | Needed to reproduce and audit lineage |
| Training config | config digest, seed, optimizer/scheduler, code commit | Explains how the artifact was produced |
| Evaluation | frozen set version, report digest, gate policy version, slice metrics | Evidence that gates were applied to the exact artifact |
| Governance | license/terms review, privacy/security approval, approver roles/timestamps | Authority to operate in a given environment |
| Serving policy | routing thresholds, fallbacks, batch limits, canary plan, rollback target | Defines safe deployment envelope |

A manifest can reference an OCI image, model-weights checksum and external configs rather than copying bytes, but every reference must be immutable (digest or commit, never a floating tag). Hashing the manifest itself gives a compact release identity:

```json
{
  "bundleId": "policy-slm@4.2.0",
  "manifestVersion": "1.0.0",
  "artifactDigest": "sha256:7d2f...",
  "components": {
    "baseModel": {"name": "small-instruct-2", "revision": "abc123", "digest": "sha256:aa11..."},
    "adapter": {"path": "adapters/policy-slm-4.2.0", "method": "lora", "digest": "sha256:3b90..."},
    "tokenizer": {"revision": "tok-456", "digest": "sha256:cc22..."},
    "runtimeImage": "registry.example/policy-slm@sha256:de33...",
    "promptTemplate": {"id": "extract-policy-fields", "version": "3.1.0", "digest": "sha256:ee44..."}
  },
  "contracts": {
    "task": "policy-field-extraction@2.1.0",
    "ontology": "insurance-core:2026-04",
    "outputSchema": "extraction-result@2.0.0"
  },
  "lineage": {
    "dataset": {"version": "ds-2027-01-15", "manifestDigest": "sha256:ff55..."},
    "trainingRun": "ft-2027-01-14-01",
    "trainingConfigDigest": "sha256:4c91...",
    "codeCommit": "git:1a2b3c4"
  },
  "evaluation": {
    "reportId": "eval-report-2027-01-15-01",
    "reportDigest": "sha256:7788...",
    "gatePolicy": "volume4-release-gates@1.0.0",
    "result": "PASS"
  }
}
```

A **model card** is the human-readable companion, not a replacement for the manifest. Include intended use, out-of-scope uses, training/evaluation data summary, slice metrics, calibration/abstention behaviour, known limitations, security/privacy notes, license and contact/owner. Version the model card with the bundle; if an evaluation is added later, append a new report rather than editing old claims silently.

### Registry state machine and approval matrix

Stages should be monotonic for an artifact revision; promoting a new model creates a new artifact/version pair rather than mutating an old one. A practical state machine:

```text
TRAINING -> CANDIDATE -> VALIDATED -> STAGED -> SHADOW -> CANARY -> PRODUCTION
                                  \-> REJECTED
PRODUCTION -> DEPRECATED -> RETIRED (or ROLLED_BACK to previous production)
```

Every transition records actor/service identity, timestamp, reason, evidence references (evaluation report, approval IDs) and policy version. A transition that requires an unsatisfied gate fails closed; dashboards can show warnings, but the registry API must reject promotion.

Example approval matrix for high-impact extraction:

| Promotion step | Required evidence | Approval authority | Automatic checks |
|---|---|---|---|
| TRAINING → CANDIDATE | reproducible training record, dataset hash | ML engineer/service account | artifact integrity, schema/semantic validators |
| CANDIDATE → VALIDATED | frozen evaluation report | Model-risk reviewer | all hard gates, evidence support, high-risk slices |
| VALIDATED → STAGED | security/privacy review, license check | Security/privacy + domain steward | no unreviewed PII/retention issue; contracts pinned |
| STAGED → SHADOW | deployment manifest, rollback target | Release owner | image/config digest, resource limits, baseline version exists |
| SHADOW → CANARY | shadow comparison acceptable, monitoring ready | Release owner + model-risk | latency/error budget, canary traffic policy |
| CANARY → PRODUCTION | canary metrics pass, incident/rollback plan validated | Release owner + business/domain owner | canary duration, guardrail metrics, rollback controller healthy |
| PRODUCTION → ROLLBACK | alert/incident/manual decision | On-call + release owner (as policy) | rollback target ready, traffic switch succeeds |

Separate roles prevent self-approval. For low-risk internal experiments, governance can be lighter, but the same evidence fields should exist so a later promotion does not need archaeology.

### Shadow, canary and rollback mechanics

**Shadow deployment** runs the candidate on a copy of live traffic without affecting user-visible results. Compare candidate and baseline on the same documents, recording field/status/evidence differences, validator failures, latency and cost. Shadow is useful for detecting schema/model mismatches before exposing users to errors; it must still respect data access and retention rules even if outputs are discarded.

**Canary deployment** sends a small, controlled fraction of eligible traffic to the candidate. Define:

- eligible routes/slices and excluded high-risk routes;
- traffic fraction and ramp schedule (for example 1% → 5% → 25% → 100%);
- guardrail metrics and windows: high-risk false-positive rate, evidence support, schema failure rate, abstention/conflict routing, p95 latency, error/timeout rate;
- minimum sample size per guardrail before ramp-up;
- automated and manual rollback triggers;
- comparison baseline and a feedback channel for reviewers.

Measurements must compare canary and baseline on comparable traffic, accounting for route mix; sending only easy printed pages to canary makes quality look better than production. Keep high-risk exclusions in place until separate evidence supports them.

A rollback is a first-class tested operation, not an emergency guess. The registry keeps the previous production bundle, tokenizer/config, routing policy and database/feature compatibility notes. Practice rollback before launch: switch traffic to previous production, verify requests succeed, verify in-flight queue behavior and confirm telemetry shows the baseline version. Model rollback may also require reverting prompt/parser/schema versions if the candidate bundle changed them; version the entire serving configuration, not only weights.

```yaml
# canary-policy.yaml (illustrative)
releaseId: rel-2027-01-16-policy-slm-4.3.0
baseline: policy-slm@4.2.0
candidate: policy-slm@4.3.0
trafficSchedule: [0.01, 0.05, 0.25, 1.0]
eligibleRoutes: [printed-text, clean-table]
excludedRoutes: [high-risk-exclusion, low-ocr-confidence]
guardrails:
  highRiskFalsePositiveRate: "<= 0.02"
  evidenceSupport: ">= 0.95"
  schemaFailureRate: "<= 0.005"
  p95LatencyMs: "<= 900"
  timeoutRate: "<= 0.002"
rollback:
  automaticOn: [guardrailBreachFor5m, errorBudgetExhausted]
  target: policy-slm@4.2.0
  restorePromptVersion: "3.0.0"
```

### Reproducibility, artifact hygiene and failure scenarios

A release is reproducible when rebuilding from the recorded inputs produces an equivalent bundle and evaluation. Check:

- no mutable `latest` tags or unpinned model downloads;
- dataset manifests and code commits referenced by digest/commit;
- training/evaluation random seeds and deterministic data ordering where expected;
- container/runtime version plus hardware assumptions for latency-sensitive claims;
- evaluation scripts and gate policy versioned with the release;
- checksums verified at load time before serving traffic;
- access controls on registry/production promotion; audit log immutable.

Common failure scenarios and controls:

| Failure | Early signal | Control |
|---|---|---|
| Adapter trained against different tokenizer/base | Smoke test output drift; tokenizer hash mismatch | Verify bundle component digests before staging |
| Evaluation report edited or reused from old artifact | Report digest mismatch; artifact digest differs | Registry stores report hash and artifact hash; gate checks equality |
| Stale parser/prompt in serving container | Outputs change after deploy despite same weights | Bundle includes prompt/template/parser profile and image digest |
| Canary accidentally gets only easy routes | Route mix skew; no hard-case signal | Compare route distribution; predefine eligible/excluded routes and sample |
| Rollback target incompatible with new schema | Rollback requests fail validation | Test previous bundle against current request/contract before canary |
| Silent provider/model update | Output or latency shift; version metadata missing | Pin where possible; record provider version; monitor distribution |

### Audit queries the registry should answer

At any time, an engineer or auditor should be able to query:

1. Which model bundle and routing policy served document `doc-00421` at a given timestamp?
2. Which dataset version, training config and code commit produced that bundle?
3. Which evaluation report and gate results authorised promotion, and who approved it?
4. Which documents were processed during canary and what differences were observed versus baseline?
5. What was the previous production bundle during rollout, and was rollback tested?
6. Which models remain in production/staging/canary, and are any deprecated with unsafe dependencies?

If answering any of these requires manual reconstruction from notebooks or chat history, the registry is incomplete. Provenance standards such as PROV-O provide a vocabulary for these links [STD-PROV-O], and NIST AI 600-1 motivates documenting risk controls and human oversight [STD-NIST-GENAI]; the practical implementation is a typed, append-only registry whose transitions are enforced by code.

### Model card template and a complete release record

The model card should let a new engineer or auditor understand fitness without reading training notebooks:

```yaml
# model-card.yaml (illustrative)
bundleId: policy-slm@4.3.0
task: policy-field-extraction@2.1.0
ontology: insurance-core:2026-04
intendedUse:
  - extract evidence-backed policy fields from commercial policy packets
  - auto-accept only fields passing configured validators and risk policy
outOfScope:
  - legal advice or coverage decisions
  - documents outside approved families/languages
trainingData:
  datasetVersion: ds-2027-01-15
  labelOrigins: {human_gold: 380, teacher_silver: 1480, synthetic: 120}
evaluation:
  report: eval-report-2027-01-15-01
  frozenSet: ds-2026-12-22/test/gold
  sliceHighlights:
    highRiskFalsePositiveRate: 0.011
    evidenceSupport: 0.956
    scannedSliceF1: 0.85
limitations:
  - handwriting slice not represented
  - low-OCR-confidence regions require review
security:
  piiHandling: "document evidence may contain personal data; use approved storage/retention"
  dataResidency: "approved-region-only"
license:
  baseModel: "verified-commercial"
  adapter: "internal"
ownership: {owner: "document-intelligence-team", escalation: "ml-platform-oncall"}
```

The release record in the registry links this card to the exact artifact digest, previous production version, approvals, canary schedule, monitoring dashboard and tested rollback target. If the canary requires a different prompt/parser profile than staging, create a new bundle/release record; do not mutate the evaluated bundle in place.

### Deprecation, migration and compatibility

Retiring a model version is as important as promoting one. Before deprecating production `policy-slm@4.2.0` in favour of `@4.3.0`:

1. Confirm no active requests/routes still pin the old version; move remaining eligible traffic gradually and record the route map.
2. Keep a read-only archived bundle (weights/adapter, tokenizer, configs, image digest) and its evaluation reports for audit and rollback.
3. Announce contract changes: if the new bundle requires `taskContract@2.2.0` or a new output schema, update consumers and migration tests before switching traffic.
4. Retain data-lineage mappings; deleting source documents under retention rules must not orphan the model's provenance record.
5. Set a deprecation date and owner; remove credentials/serving capacity only when rollback and audit windows expire.

For pipeline-wide versioning, pin one compatibility set per request: parser profile, task/ontology/schema, prompt template, model bundle, router policy and retrieval index version. A request that mixes a new parser with an old prompt/model may produce valid-looking JSON with different meaning. Registry checks and integration tests should reject incompatible combinations before they reach production.

### Implementation checklist

Before approving promotion, verify: the bundle manifest includes base model, adapter, tokenizer, prompt/template, runtime image, task/ontology/schema versions and all component digests; the evaluation report hash is linked to that exact bundle; dataset lineage and training config are immutable; required role approvals are present without self-approval conflicts; a previous production rollback target has been tested against the current request contract; canary routing excludes high-risk routes until separately validated; guardrail metrics have sample-size rules and automatic rollback triggers; and audit queries can reconstruct the serving version for any past request. After promotion, keep deprecated artifacts readable and review rollback readiness on a schedule. The registry is trustworthy only when every production transition passes through these checks rather than around them. Schedule periodic rollback drills and manifest audits so the controls remain exercised before an incident forces them to be used. Back up registry metadata and artifact references under the same retention policy as audit logs, and test restoration so provenance survives storage failures.

### Registering a recorded research case study

A recorded research result is not a production model release. When the Qwen3-4B graph-first candidate-matching PoC from Chapter 14 is referenced in a registry or audit trail, register its frozen identity as a **research artifact record**:

- base model and activation revision (`Qwen/Qwen3-4B-Instruct-2507` at `cdbee75f17c01a7cc42f958dc650907174af0554`);
- adapter SHA-256 `b19c0786fd55275ce18dc04b4c15be40eb5b3e773f860f8701c0d776341baa0b` and tokenizer/artifact references;
- training corpus `graph-first-training-v1.1` (93/21), dataset/split manifests, QLoRA/LoRA configuration, seed;
- sealed evaluation protocol/report ID, frozen test-set digest, and authorization/one-time-run record;
- source report revision `[RES-ONTONY-QWEN-POC]` and limitations (synthetic shared construction, clustered scenarios, no paired sealed baseline, containment vs exact span, narrow task scope).

Do not promote the research record to `PRODUCTION` or use its recorded scores as a release gate for another checkpoint. A production promotion requires a new candidate bundle, independent frozen evaluation, approvals, canary/routing checks, and rollback evidence. The original artifacts remain authoritative in Ontony; the registry record points to their stable path and revision rather than copying weights or raw evaluation data into the book.

## Common mistakes and trade-offs

- Uploading weights without tokenizer/config/base-model/dataset lineage.
- Treating a mutable tag such as `latest` as a reproducible release.
- Blocking only in dashboards while CI or manual scripts can bypass the registry.
- Promoting after overall metric pass despite a blocked high-risk slice.
- Missing rollback testing until an incident.
- Forgetting license/privacy approvals for base models, adapters, and training data.
- Leaving old unsafe models routable after promotion.

## Exercises with expected outcomes

1. Write a registry record for a candidate including artifact digest, dataset lineage, eval report, and approvals. **Expected:** every field needed to reproduce and audit the model is present.
2. Add a promotion gate that blocks when `highRiskFalsePositiveRate` exceeds threshold. **Expected:** candidate remains in `CANDIDATE`/`STAGING` and transition event records reason.
3. Design a canary+rollback scenario for a high-risk slice regression. **Expected:** routing rollback pointer returns traffic to previous version and an alert/event is recorded.

## Summary

Model registry and release management make a model an auditable, reproducible artifact rather than a loose file. Link artifacts to data, code, evaluation, approvals, routing, monitoring, and rollback; enforce slice and evidence gates in the promotion path; and make every transition an event that can be inspected after an incident.

## References

- **[DOC-MLFLOW-REGISTRY]** MLflow, "MLflow Model Registry," https://mlflow.org/docs/latest/ml/model-registry (project documentation; verify current APIs).
- **[STD-NIST-GENAI]** NIST, "Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile (AI 600-1)," https://doi.org/10.6028/NIST.AI.600-1 (government framework).
- **[STD-PROV-O]** W3C, "PROV-O: The PROV Ontology," https://www.w3.org/TR/prov-o/ (normative standard).
- **[RES-DOCUSIGN-SLM]** DocuSign AI Team, "How a Small Model Learned to Do a Large Model's Job at Docusign's Scale," vendor engineering blog, 2026, https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale (vendor-reported).
- **[RES-OCTUS-DOC-PIPELINE]** Yihnew Eshetu and Jhonatan Acelas, "Inside the document extraction pipeline behind CreditAI," Octus engineering blog, Aug 2026, https://octus.com/resources/blog/inside-the-document-extraction-pipeline-behind-credit-ai/ (vendor-reported).
- **[RES-TDS-DOC-INTEL]** Angela Shi and Kezhan Shi, "Enterprise Document Intelligence: A Series on Building RAG Brick by Brick, from Minimal to Corpus scale," Towards Data Science, May 2026, https://towardsdatascience.com/document-intelligence-a-series-on-building-rag-brick-by-brick-from-minimal-to-corpus-scale/ (practitioner series; local snapshot reviewed).
- **[RES-ONTONY-QWEN-POC]** Ontony, "Qwen3-4B graph-first insurance candidate-matching PoC reports and frozen artifacts," `synanton/ontony` at pinned revision recorded in `knowledge-base/sources/source-catalog.jsonl`; recorded result, not independently reproduced in this book.
