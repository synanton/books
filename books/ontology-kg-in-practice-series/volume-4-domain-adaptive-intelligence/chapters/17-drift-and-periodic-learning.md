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
