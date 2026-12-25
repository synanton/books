# Drift Detection and Periodic Fine-Tuning

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish input, label, concept, evidence, and operational drift;
- design monitoring signals for document pipelines without storing unnecessary sensitive text;
- diagnose drift causes before retraining;
- run an evidence-driven periodic learning cycle with frozen evaluation and rollback.

Prerequisites are Chapters 9–16 and basic monitoring/statistics.


## Background and source context

**Why it matters.** Document populations change: insurers issue new endorsement templates, scanners vary, rules evolve, and business definitions get clarified. A model that was accurate on a frozen test set can become less reliable simply because the inputs no longer look like the training data. Drift monitoring helps distinguish "we need new examples" from "a parser changed" or "the definition is ambiguous."

**Where the ideas come from.** Model registries such as MLflow Model Registry track released versions and lineage, making comparisons across time possible [DOC-MLFLOW-REGISTRY]. NIST AI 600-1 frames ongoing monitoring, risk review, and human oversight as parts of the generative-AI lifecycle [STD-NIST-GENAI]. This chapter builds a diagnostic drift report and a periodic learning-cycle record so teams can decide between monitoring, parser repair, definition clarification, or retraining instead of treating every alert as a request to fine-tune.

## Why drift is more than "the model got worse"

Document pipelines encounter several kinds of change:

- **Input drift:** new policy templates, scanned page quality, languages, layouts, or field distributions.
- **Label/definition drift:** the ontology or task contract changes, e.g., a new coverage definition or endorsement rule.
- **Evidence drift:** source pages arrive with different coordinates, parser versions, or attachment structures.
- **Concept drift:** the mapping from document text to correct business decision changes.
- **Operational drift:** latency, cost, provider model revision, or capacity changes.

Retraining on all new traffic without diagnosis can reinforce parser errors or teacher mistakes. Weekly/quarterly fine-tuning should start from monitoring signals and error analysis, not from a calendar alone [STD-NIST-GENAI] [DOC-MLFLOW-REGISTRY]. Model versions and dataset lineage must connect each learning cycle to the evidence that motivated it.

## Data trace: detecting drift and deciding whether to retrain

### Input

A monitoring window compares current traffic with the frozen evaluation baseline. Counts and slices are recorded without exposing raw sensitive text in metrics:

```json
{
  "monitoringWindow": "2026-12-01..2026-12-31",
  "model": "policy-slm@4.2.0",
  "baseline": {"window": "2026-10-01..2026-11-30", "documents": 4800, "fieldF1": 0.90, "evidenceSupport": 0.92, "conflictRate": 0.04, "ocrLowConfidenceRate": 0.06},
  "current": {"documents": 5200, "fieldF1": 0.87, "evidenceSupport": 0.90, "conflictRate": 0.08, "ocrLowConfidenceRate": 0.11},
  "slices": [
    {"slice": "commercial-policy-packet", "documents": 3100, "fieldF1": 0.91, "delta": "stable"},
    {"slice": "new-endorsement-template-2026-C", "documents": 620, "fieldF1": 0.73, "delta": "-0.17", "evidenceSupport": 0.70, "baselineSupport": 0.92},
    {"slice": "scanned-low-quality", "documents": 480, "fieldF1": 0.68, "delta": "-0.09", "ocrLowConfidenceRate": 0.24},
    {"slice": "floodExclusion", "documents": 410, "fieldF1": 0.72, "delta": "-0.13", "reviewQueueRate": 0.19}
  ],
  "errorTaxonomy": [
    {"type": "scope_error", "count": 61, "slice": "new-endorsement-template-2026-C"},
    {"type": "evidence_mismatch", "count": 23, "slice": "scanned-low-quality"},
    {"type": "missed_abstention", "count": 14, "slice": "floodExclusion"}
  ]
}
```

### Intermediate

The drift analysis separates causes and proposes actions. It can be "monitor" if a slice is small/noisy; "parser fix" if evidence fails; "prompt/schema change" if teacher/label definitions changed; or "dataset/training update" if new templates are real and reviewed. A drift record with hypotheses:

```json
{
  "driftReportId": "drift-2026-12-31-01",
  "model": "policy-slm@4.2.0",
  "signals": [
    {"type": "new_template", "slice": "new-endorsement-template-2026-C", "confidence": 0.86, "evidence": ["parser family distribution shifted", "610 unseen layout hashes", "scope-error count 61"]},
    {"type": "input_quality", "slice": "scanned-low-quality", "confidence": 0.78, "evidence": ["OCR low-confidence tokens +18%", "evidence_mismatch count 23"]},
    {"type": "definition_ambiguity", "slice": "floodExclusion", "confidence": 0.64, "evidence": ["review reason MISSING_LOCATION_ZONE increased", "task contract unchanged"]}
  ],
  "diagnosis": "template shift plus scan-quality shift; floodExclusion errors largely unresolved definition ambiguity, not retraining alone",
  "recommendedActions": [
    {"action": "collect_reviewed_examples", "slice": "new-endorsement-template-2026-C", "minimum": 40, "owner": "domain-steward"},
    {"action": "parser_ocr_review", "slice": "scanned-low-quality", "owner": "document-platform"},
    {"action": "task_contract_clarification", "field": "floodExclusion", "owner": "ontology-owner"},
    {"action": "schedule_eval_rerun", "when": "after data+parser fixes", "not": "automatic retrain_now"}
  ],
  "retrainEligibility": {"eligible": false, "reason": "need reviewed gold for new template and parser fix before training; otherwise new errors would be learned"}
}
```

After collecting reviewed gold examples and updating the parser/task contract, a candidate dataset and model can be prepared:

```json
{
  "learningCycleId": "learn-2027-01-15",
  "trigger": "drift-2026-12-31-01 + domain-rule clarification",
  "newReviewedExamples": {"gold": 56, "fields": 224, "families": ["new-endorsement-template-2026-C"], "reviewEvents": 56},
  "datasetUpdate": {"base": "ds-2026-12-22", "newVersion": "ds-2027-01-15", "splitPolicy": "policyCluster+templateFamily+time"},
  "candidateTraining": {"baseModel": "small-instruct-2@abc123", "method": "LoRA", "configDigest": "sha256:9f20...", "baseline": "policy-slm@4.2.0"},
  "frozenEval": {"testSet": "ds-2026-12-22/test/gold + new-template-holdout", "mustBeat": ["overall fieldF1", "new-template fieldF1", "evidenceSupport", "high-risk false positive rate"]}
}
```

### Output

The learning-cycle output is a model candidate and a decision record; retraining is only one possible action and must still pass evaluation/registry gates:

```json
{
  "learningCycleId": "learn-2027-01-15",
  "actionTaken": "TRAIN_AND_EVALUATE_CANDIDATE",
  "candidate": {"model": "policy-slm@4.3.0-rc1", "dataset": "ds-2027-01-15", "evalReport": "eval-report-2027-01-20-01"},
  "results": [
    {"slice": "overall", "baseline": 0.90, "candidate": 0.915, "gate": "pass"},
    {"slice": "new-endorsement-template-2026-C", "baseline": 0.73, "candidate": 0.89, "gate": "pass"},
    {"slice": "scanned-low-quality", "baseline": 0.68, "candidate": 0.76, "gate": "pass-with-review"},
    {"slice": "high-risk false positive", "baseline": 0.03, "candidate": 0.015, "gate": "pass"}
  ],
  "rollback": {"to": "policy-slm@4.2.0", "tested": true},
  "monitoringUpdate": ["new-template drift alert", "high-risk false-positive alert", "evidence-support drop alert"],
  "nextReview": "2027-02-15"
}
```

![Figure 17.1 — Drift signals, diagnosis, learning cycle, and routing feedback](../../shared/diagrams/build/v4-routing-drift.svg)

*Figure 17.1. Drift monitoring feeds diagnosis and selective learning; a scheduled retrain is not automatically authorized. Source: `shared/diagrams/v4-routing-drift.dot`.*

## Monitoring and learning practices

- **Measure slices with denominators:** document family, template hash, language, page quality, table presence, field, and risk tier.
- **Separate parser/drift/definition causes:** a new layout or unclear rule is not fixed by retraining alone.
- **Privacy-safe telemetry:** counts, hashes, distances, and redacted examples; avoid storing raw sensitive documents in monitoring logs.
- **Drift thresholds and alerts:** input distribution, evidence failure rate, review reason distribution, confidence/calibration, cost/latency.
- **Human-in-the-loop for new slices:** collect reviewed gold before training; teacher/silver data not sufficient for drift correction alone.
- **Frozen eval:** reuse original test set plus a new holdout for the changed slice; report both, never replace old test set silently.
- **Controlled promotion:** registry, canary, rollback, and monitoring update; document the causal link between drift signal and change.

## Verification and review

1. Simulate a new template batch and confirm drift detection flags the slice and recommends review, not automatic training.
2. Inspect error taxonomy and confirm scope errors are not misclassified as OCR errors.
3. Verify a new dataset version has split/leakage checks and a new holdout; check old frozen test still intact.
4. Confirm candidate evaluation compares baseline and candidate on the same slices and high-risk gate.
5. Confirm privacy-safe telemetry has no raw customer text in logs/dashboards.

## Implementation notes: drift metrics and alert configuration

Use explicit, privacy-safe metrics with thresholds and minimum sample counts:

```python
DRIFT_ALERTS = [
    {
        "name": "new_template_share",
        "window": "7d",
        "metric": "share_of_documents_with_unseen_template_hash",
        "warn": 0.05,
        "page": 0.10,
        "min_documents": 100,
    },
    {
        "name": "evidence_support_drop",
        "window": "7d",
        "metric": "evidence_support",
        "baseline": "frozen_30d_baseline",
        "warn_delta": -0.03,
        "critical_delta": -0.07,
        "slice": "required",
    },
    {
        "name": "review_reason_definitions",
        "window": "7d",
        "metric": "share_review_reason_DEFINITION_UNCLEAR",
        "warn": 0.15,
        "min_tasks": 30,
    }
]
```

Unseen template hashes can be counted using normalized layout signatures without storing text. Store slice-level counts and reason-code distributions, not raw document content. When an alert fires, create a drift incident with owner, hypothesis, impact, and required action; if hypothesis is parser/layout, fix parser before training. For periodic learning, require a written learning-cycle record: drift report ID, new reviewed data counts, dataset version, training config/eval report, and decision (monitor, retrain, contract change, security fix). Schedule next review date and retention expiry for temporary artifacts.

## Feedback, re-runs, and production learning signals

Drift in document systems appears in several different places: new templates, parser/OCR changes, vocabulary changes, user correction patterns and model updates. DocuSign describes user-feedback and error-pattern signals in its sampling pipeline [RES-DOCUSIGN-SLM], and its custom-extraction work uses acceptance/revision telemetry and active-learning-style improvement for custom fields [RES-DOCUSIGN-CUSTOM-EXTRACTIONS]. Octus describes per-document processing jobs with observable state and idempotent re-runs as extraction improves [RES-OCTUS-DOC-PIPELINE]. TDS recommends keeping query logs, raw outputs and versioned evaluation records so failures can be grouped by failure mode and replayed [RES-TDS-DOC-INTEL]. A periodic learning cycle should therefore be triggered by diagnosed evidence—new template/parser failure, review reason distribution, acceptance/revision drift—and the re-processing plan should distinguish re-parsing, re-indexing, prompt/schema changes, and model retraining. The vendor reports are not evidence that every drift signal requires retraining; they illustrate the value of measurable feedback loops.

## Engineering methodology: closing the production learning loop

The learning loop is complete only when a production observation can be traced forward into a new dataset, training run, evaluation report, release decision and rollback if needed. Drift monitoring that ends in a dashboard, or retraining that starts from an unversioned sample import, breaks the chain of evidence established in earlier chapters.

### End-to-end feedback-loop artifacts

Map every step in the loop to its owning chapter, artifact and gate:

| Loop stage | Owning chapter | Produced artifact | Next consumer / gate |
|---|---|---|---|
| Production request, prediction and route telemetry | Ch16 | Route audit event with model/parser/policy versions, evidence status, latency/cost | Ch17 drift windows; Ch18 audit trail; Ch20 operations |
| Drift detection and error diagnosis | Ch17 | Drift report with slice metrics, hypotheses, owners and recommended actions | Ch9 review sampling; Ch10 data collection; Ch4 parser fixes; Ch3 contract clarification |
| Human review and adjudication | Ch9 | Append-only review event with authority, evidence and reason codes | Ch10 dataset candidate; Ch3 definition updates |
| Dataset update and lineage | Ch10 | Frozen dataset version and manifest with split/leakage checks | Ch12/13 training runs; Ch14 evaluation |
| Training or distillation | Ch12, Ch13 | Model/adapter candidate with training manifest and lineage | Ch14 evaluation; Ch15 registry |
| Evaluation and release gates | Ch14 | Frozen evaluation report with slice/blocking gates and error analysis | Ch15 promotion decision |
| Registry promotion and canary | Ch15 | Bundle manifest, approvals, canary policy, rollback target | Ch16 router; Ch17 monitoring |
| Production monitoring and rollback | Ch15–Ch17 | Canary/live metrics, rollback event if guardrail breached | Ch17 next monitoring window; Ch20 verification record |

If any arrow is missing—for example, a training dataset that cannot reference the review events that created its gold rows, or a new model without a verified rollback target—the loop is not closed and the change is not production-ready.

### Trigger policy: when to learn, when to fix something else

Drift alerts should not map directly to “start training”. Write a trigger policy with diagnosis-specific actions and evidence thresholds:

```yaml
# learning-trigger-policy.yaml (illustrative)
version: "1.1.0"
evaluateWindows: ["7d", "28d"]
minimumSamples: {fieldSlice: 30, documentSlice: 100}
triggers:
  new_template_share:
    threshold: 0.05
    action: PROPOSE_REVIEW_SAMPLING
    require: [layoutSignatureNovel, humanGoldTarget]
  evidence_support_drop:
    thresholdDelta: -0.03
    action: INSPECT_PARSER_AND_RETRIEVAL_FIRST
  review_definition_unclear:
    thresholdShare: 0.15
    action: CLARIFY_CONTRACT_OR_ONTOLOGY
  high_risk_false_positive_rate:
    threshold: 0.02
    action: FREEZE_AUTO_ACCEPT_AND_INVESTIGATE
  quality_drop_after_reviewed_data:
    action: PROPOSE_LEARNING_CYCLE
    require:
      - driftReportId
      - reviewedGoldMinimum
      - frozenBaseline
      - newHoldoutForChangedSlice
      - rollbackTarget
```

A new template or scan-quality shift often needs parser/retrieval work before training; a definition ambiguity needs contract/ontology clarification; a genuine model capability gap on reviewed data justifies training. The policy should fail closed on high-risk regressions: disable auto-accept or route to review immediately while the root cause is investigated, rather than waiting for the next scheduled retraining cycle.

### Worked cycle from production to rollback

Use the canonical artifacts to walk one complete cycle:

1. **Production signal.** During a monitoring window, `policy-slm@4.2.0` shows on `doc-00421`-style packets a drop in evidence support on a new endorsement template slice and a rise in scope errors on `floodExclusion`. Telemetry contains counts, slice IDs and route reasons—not raw sensitive text.
2. **Drift report.** `drift-2026-12-31-01` classifies the issue as template shift plus definition ambiguity. It does **not** authorize training by itself. Owner actions: collect reviewed examples for the new template, inspect parser/OCR, clarify the `floodExclusion` scope rule in the task contract.
3. **Review and dataset.** Reviewers adjudicate a sampled set of new-template documents in the review UI; correction events are appended with evidence. A new dataset version `ds-2027-01-15` includes the reviewed gold, keeps old `ds-2026-12-22` intact, updates group/time splits and records leakage checks. The new template is held out from training for a slice-specific evaluation.
4. **Adaptation.** Training runs record config/dataset/base hashes. A candidate `policy-slm@4.3.0-rc1` is trained with LoRA/distillation; a prompt/contract adjustment may also be part of the candidate bundle and must be recorded in the registry manifest.
5. **Evaluation.** `eval-report-2027-01-20-01` compares baseline `policy-slm@4.2.0` and candidate on the old frozen test plus the new template holdout. Gates require no regression on high-risk/existing slices, improved new-template performance, acceptable evidence support, calibration and cost. A failed gate stops promotion regardless of aggregate improvement.
6. **Canary and promotion.** After approvals, canary routes eligible non-high-risk traffic at 1–5%, then expands only if guardrails hold. The rollback target `policy-slm@4.2.0` and previous prompt/task versions are verified, not assumed.
7. **Regression and rollback.** Suppose production monitoring detects a new high-risk false-positive rate or evidence-support drop after canary reaches a broader route. The alert triggers automatic traffic switch back to `policy-slm@4.2.0` (or a pre-approved fallback) and freezes promotion. The incident record links the failing evaluation slice, affected route, model/prompt/parser versions, rollback event and affected assertions.
8. **Next learning cycle.** Root cause analysis updates tests, fixtures, data collection and trigger thresholds. Re-entry goes through review/data/eval again; the failed release is preserved as evidence, not deleted.

The cycle succeeds only if every arrow has an artifact ID and every decision has an owner. In particular, a reviewer correction does not automatically become a gold training label unless it passes review rules; a dataset update does not automatically trigger training; training does not automatically deploy; canary does not bypass rollback.

### Feedback-loop failure modes and safeguards

- **Runaway self-training:** model outputs selected for review or training without independent gold; errors become labels. Keep frozen holdout, random audit samples and human-gold anchors; never train solely on self-labelled recent production data.
- **Selection bias:** active learning samples only uncertain cases, so monitoring based on those cases overstates error rates and training misses easy routine traffic. Combine uncertainty sampling with random/stratified samples and reweight metrics to production mix.
- **Silent schema/version drift:** a parser or contract change confounds model drift; compare parser/profile/code versions across windows and block retraining until upstream changes are isolated or included deliberately.
- **Delayed feedback:** reviews and downstream disputes arrive days later; align timestamps and distinguish “unreviewed” from “correct”. Do not treat absence of complaints as accuracy.
- **Alert fatigue:** too many low-sample spikes trigger churn; require minimum sample sizes, persist alerts across windows and use severity/owner routing.
- **Rollback not tested:** a bad canary cannot be reverted if old bundle/config/data compatibility is broken; run rollback drills and keep versioned routing/prompt config.
- **Metric gaming:** optimizing auto-accept rate or reducing review volume without measuring high-risk errors creates silent risk; gate on grounded F1, evidence support, selective risk and review quality.
- **Data minimization lapse:** drift analysis copying raw documents into dashboards/logs violates privacy; use counts, hashes, redacted examples and role-controlled evidence access.

A closed loop is continuous but deliberately slow at the points that matter: it can monitor continuously, alert quickly and roll back immediately, while training, dataset promotion and model promotion remain gated, evidence-backed decisions.

### Relating drift thresholds to sample size and business impact

A 7-day window on a small slice can swing wildly; do not let low-sample noise cause repeated retraining or constant paging. Define minimum sample counts and persist evidence across windows before triggering action. For a slice with 40 documents and a baseline error rate near 5%, observing two extra errors is weak evidence; for a high-risk slice, even one additional false-positive on a critical field may justify immediate review while statistical confirmation is pending. Separate **operational safety guardrails** (freeze auto-accept when a high-risk error is detected) from **learning triggers** (require enough reviewed examples and stable evidence before starting a training cycle). This prevents both overreaction to noise and underreaction to severe single events.

Estimate expected review and retraining workload before committing: reviewed gold needed per new template, reviewer minutes per example, training/GPU hours per candidate, evaluation time, and canary duration. A drift signal with insufficient gold cannot immediately produce a reliable new dataset; the output of that cycle is a data-collection plan, not a model release. Conversely, recurring drift caused by parser/template changes may be cheaper to solve with parser fixes, normalization rules or clearer task contracts than recurring fine-tunes. Compare the cost of each intervention on the same slice before choosing the next cycle.

### Learning-cycle acceptance checklist

Before starting a learning cycle, verify: the drift report has a diagnostic hypothesis and owner; high-risk auto-accept is frozen or reviewed if needed; minimum reviewed gold exists for the changed slice; old frozen test sets remain untouched; a new template/time holdout is defined; dataset splits respect groups/entities/time; baseline and candidate are evaluated on identical sets and gates; canary guardrails include high-risk false-positive rate and evidence support; rollback target is verified; and monitoring/alert configuration is updated before rollout. After the cycle, record whether the intervention improved the diagnosed cause and not merely aggregate score. Preserve the failed or superseded hypothesis as part of the audit trail so future drift investigations do not repeat the same mistake.

### Rollback and post-incident learning

A learning cycle is not complete when a canary passes and traffic reaches 100%; it is complete when rollback and post-incident learning are tested. Before promotion, verify that switching back to the previous bundle restores the previous model, tokenizer, prompt/task/schema versions, parser profile and routing policy together. A rollback that restores only weights while leaving a new prompt or schema active can produce a worse mix than either release. Test the rollback path in staging, record the exact bundle/policy digests, and document in-flight behavior: queued requests may be processed by the old or new worker, cached partial outputs must be invalidated when versions differ, and review tasks created under the new schema must remain valid or be migrated.

If a production regression occurs, freeze the affected auto-accept route or model stage first, then diagnose. Preserve the failing requests, route audit events, model/parser versions and slice metrics as incident evidence; do not delete failed evaluation or canary artifacts. Classify the cause as upstream parser/contract change, data distribution shift, model/training error, threshold/policy error or operational fault. Roll back to the tested previous bundle when risk is active, then replay the affected sample against both versions and compare grounded field metrics, evidence support, status/routing and cost. Add the failing pattern as a regression fixture before the next candidate attempt, and update the drift trigger thresholds if detection was late or noisy.

Post-incident review should answer: which gate should have caught this, why did it not, and which artifact/owner updates the gate? For example, a scope-error pattern missed because the evaluation set lacked the new endorsement template should add a new slice holdout, not merely lower a threshold. A parsing change that caused evidence mismatch should update parser fixtures and version evidence pins. Record follow-up actions with owners and dates, and feed residual risk into the next security/risk review. This turns incidents into durable engineering improvements rather than recurring retraining churn.

## Common mistakes and trade-offs

- Retraining on every drift alert; learning recent errors and template artifacts.
- Using only aggregate F1 to detect drift; rare high-impact slices disappear.
- Replacing the old test set with the new one and losing comparability.
- Ignoring parser version changes when attributing model drift.
- Storing raw documents in logs to "debug" drift; creates privacy risk.
- Letting new teacher outputs update training data without review in a shifted slice.

## Exercises with expected outcomes

1. Create drift records for one template shift and one OCR quality shift. **Expected:** distinct hypotheses, owners, and required data/parser actions.
2. Design a learning-cycle decision table with actions for monitor-only, parser fix, task clarification, and retrain. **Expected:** each drift type maps to an evidence requirement and owner.
3. Add privacy checks to monitoring fields. **Expected:** no raw document text or personal identifiers appear in telemetry.

## Summary

Drift detection is diagnostic, not an automatic training trigger. Monitor input, evidence, label/definition, and operational signals by slice; separate parser/definition/template causes; collect reviewed data for changed slices; re-evaluate against frozen baseline and new holdout; and promote only through registry, canary, and rollback controls.

## References

- **[DOC-MLFLOW-REGISTRY]** MLflow, "MLflow Model Registry," https://mlflow.org/docs/latest/ml/model-registry (project documentation; verify current APIs).
- **[STD-NIST-GENAI]** NIST, "Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile (AI 600-1)," https://doi.org/10.6028/NIST.AI.600-1 (government framework).
- **[RES-DOCUSIGN-SLM]** DocuSign AI Team, "How a Small Model Learned to Do a Large Model's Job at Docusign's Scale," vendor engineering blog, 2026, https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale (vendor-reported).
- **[RES-DOCUSIGN-CUSTOM-EXTRACTIONS]** DocuSign AI Team, "Turning a Loose Field Definition Into a Reliable Contract Extraction," vendor engineering blog, 2026, https://www.docusign.com/blog/how-docusign-enables-custom-extractions (vendor-reported).
- **[RES-OCTUS-DOC-PIPELINE]** Yihnew Eshetu and Jhonatan Acelas, "Inside the document extraction pipeline behind CreditAI," Octus engineering blog, Aug 2026, https://octus.com/resources/blog/inside-the-document-extraction-pipeline-behind-credit-ai/ (vendor-reported).
- **[RES-TDS-DOC-INTEL]** Angela Shi and Kezhan Shi, "Enterprise Document Intelligence: A Series on Building RAG Brick by Brick, from Minimal to Corpus scale," Towards Data Science, May 2026, https://towardsdatascience.com/document-intelligence-a-series-on-building-rag-brick-by-brick-from-minimal-to-corpus-scale/ (practitioner series; local snapshot reviewed).
