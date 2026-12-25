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
