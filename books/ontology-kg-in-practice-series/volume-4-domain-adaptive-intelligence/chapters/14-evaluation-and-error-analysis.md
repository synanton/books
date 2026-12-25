# Evaluation: From Field Accuracy to Decision Quality

## Learning objectives and prerequisites

After this chapter, you should be able to:

- design an evaluation set and metric suite for evidence-bearing document extraction;
- measure field accuracy, evidence support, calibration, abstention, and error severity separately;
- analyze errors by document family, page quality, language, and risk tier;
- define a release gate that prevents regressions on high-impact slices.

Prerequisites are Chapters 1–13 and basic statistics/testing concepts.


## Background and source context

**Why it matters.** A single "accuracy" number is a poor guide for document systems that affect real decisions. A model can be right about a common field and wrong about a rare exclusion, or can return a value without the source evidence a reviewer needs. Evaluation must therefore separate value correctness, evidence support, uncertainty handling, slice behavior, and operational cost.

**Where the ideas come from.** Evaluation tooling such as MLflow Evaluation documents structured ways to record metrics and compare runs [DOC-MLFLOW-EVAL]. RAGAS focuses on automated evaluation for retrieval-augmented generation [RES-RAGAS], which illustrates the broader idea of measuring components and grounding—not just final text. NIST AI 600-1 provides a risk-based vocabulary for documenting evaluation and limitations [STD-NIST-GENAI]. This chapter adapts those ideas into a field-extraction evaluation suite with a frozen gold set, an error taxonomy, and explicit gates.

## Why single accuracy hides risk

A model can look accurate on average while failing on the rare exclusions or low-quality scans that matter most. Or it can be wrong on the value and wrong on the evidence, making review impossible. Evaluation must measure at least four different properties:

- **Value quality:** exact/normalized match, precision/recall/F1 per field.
- **Evidence quality:** does the cited page/span support the value and match the task definition?
- **Decision quality:** does the system accept, abstain, conflict, or escalate correctly?
- **Operational quality:** latency, cost, memory, throughput, and failure behavior.

MLflow Evaluation and RAGAS offer documented evaluation patterns for model and retrieval/answer pipelines respectively [DOC-MLFLOW-EVAL] [RES-RAGAS]. Their metric implementations are not a substitute for a domain-specific gold set and error taxonomy; adapt concepts to evidence-bearing extraction. NIST AI 600-1 emphasizes risk-based evaluation and documentation for generative AI; map those obligations to high-impact fields and document families [STD-NIST-GENAI].

## Data trace: evaluating a candidate on frozen gold data

### Input

A frozen test set contains 24 packets from the held-out policy cluster/year, with gold labels and evidence. A candidate outputs predictions with evidence and routes. A reduced input record:

```json
{
  "evaluationId": "eval-2026-12-24-01",
  "candidate": "policy-slm-4.2.0+distill-adapter@run-2026-12-23",
  "testSet": {"version": "ds-2026-12-22/test/gold", "packets": 24, "fieldLabels": 120, "splitUnit": "policyCluster"},
  "thresholds": {
    "fieldF1Overall": 0.88,
    "evidenceSupport": 0.90,
    "highRiskFalsePositiveRate": 0.02,
    "abstentionRecallOnAmbiguous": 0.80,
    "schemaValidRate": 0.995
  },
  "predictions": [
    {"documentId": "doc-00431", "field": "coverageLimit", "gold": {"amount": 2500000, "currency": "USD"}, "predicted": {"amount": 2500000, "currency": "USD"}, "status": "FOUND", "evidence": [{"page": 1, "quote": "Commercial General Liability | USD 2,500,000"}], "evidenceGold": [{"page": 1, "quote": "Commercial General Liability | USD 2,500,000"}]},
    {"documentId": "doc-00432", "field": "floodExclusion", "gold": {"status": "CONFLICT"}, "predicted": {"status": "FOUND", "value": "EXCLUDED"}, "evidence": [{"page": 2, "quote": "Flood damage is excluded for locations outside Zone X."}], "riskTier": "high"}
  ]
}
```

### Intermediate

Metrics are calculated separately and reported with denominators. Synthetic example:

```json
{
  "overall": {
    "fieldPrecision": 0.91,
    "fieldRecall": 0.89,
    "fieldF1": 0.90,
    "evidenceSupport": 0.92,
    "schemaValidRate": 1.0,
    "abstentionRecallOnGoldAmbiguous": 0.75,
    "calibrationEce": 0.08,
    "p95LatencyMs": 810,
    "costPerDocument": "0.004 USD"
  },
  "byField": [
    {"field": "policyNumber", "precision": 0.99, "recall": 0.99, "evidenceSupport": 0.99},
    {"field": "coverageLimit", "precision": 0.95, "recall": 0.93, "evidenceSupport": 0.96},
    {"field": "floodExclusion", "precision": 0.78, "recall": 0.72, "evidenceSupport": 0.80, "note": "scope qualifier errors"}
  ],
  "bySlice": [
    {"slice": "printed-text", "fieldF1": 0.94},
    {"slice": "scanned", "fieldF1": 0.82},
    {"slice": "table-page-break", "fieldF1": 0.87},
    {"slice": "high-risk", "falsePositiveRate": 0.03}
  ],
  "errors": [
    {"type": "false_positive", "documentId": "doc-00432", "field": "floodExclusion", "severity": "high", "detail": "predicted FOUND where gold is CONFLICT; scope qualifier dropped"},
    {"type": "evidence_mismatch", "documentId": "doc-00433", "field": "coverageLimit", "severity": "medium", "detail": "value from Property Damage row"},
    {"type": "missed_abstention", "documentId": "doc-00434", "field": "effectivePeriod", "severity": "medium", "detail": "ambiguous date range returned FOUND"}
  ]
}
```

### Output

The evaluation report includes a gate decision with explicit slice failures. It does not average high-risk errors into an overall pass:

```json
{
  "evaluationReportId": "eval-report-2026-12-24-01",
  "candidate": "policy-slm-4.2.0+distill-adapter@run-2026-12-23",
  "result": "BLOCKED",
  "gateChecks": [
    {"gate": "fieldF1Overall>=0.88", "actual": 0.90, "result": "pass"},
    {"gate": "evidenceSupport>=0.90", "actual": 0.92, "result": "pass"},
    {"gate": "highRiskFalsePositiveRate<=0.02", "actual": 0.03, "result": "fail"},
    {"gate": "abstentionRecallOnAmbiguous>=0.80", "actual": 0.75, "result": "fail"}
  ],
  "blockingSlices": ["floodExclusion", "high-risk"],
  "recommendations": [
    "treat floodExclusion scope as high-impact; require conflict/abstain route",
    "add teacher-scope examples to training data after expert review",
    "retest on same frozen test set; do not tune on test examples"
  ],
  "frozenSet": "ds-2026-12-22/test/gold",
  "frozenAt": "2026-12-22T08:00:00Z"
}
```

![Figure 14.1 — Evaluation, error analysis, registry, and canary gates](../../shared/diagrams/build/v4-eval-release.svg)

*Figure 14.1. Evaluation flows from frozen slices to error analysis and release gates; no candidate skips blocked slice checks. Source: `shared/diagrams/v4-eval-release.dot`.*

## Error taxonomy for document intelligence

Use stable error categories so errors are comparable across model versions:

| Category | Example | Desired route |
|---|---|---|
| Value mismatch | Correct evidence but wrong amount/text | Review or model retry |
| Evidence mismatch | Correct-looking value from wrong page/row | Reject candidate |
| Missed evidence | Value appears but no span linked | Reject/abstain |
| Scope error | Drops qualifier "outside Zone X" | High-risk review |
| Conflict collapse | Treats two conflicting clauses as one | `CONFLICT`/review |
| Missed abstention | Returns value for ambiguous input | Metric + gate failure |
| Schema failure | Invalid type/unit | Retry/escalate |
| Route error | Sends high-risk error to auto-accept | Blocking safety defect |

## Verification and review

1. Freeze the test set with hash and split checks before candidate evaluation.
2. Compute all metrics from saved predictions, not hand-entered numbers.
3. Report per-field and per-slice denominators; flag slices below minimum sample size.
4. Audit at least 20 evidence spans manually or with an independent validator.
5. Check calibration and abstention behavior on ambiguous/conflict fixtures.
6. Record model, data, code, prompt, and configuration versions with the report.

## Implementation notes: metric definitions and sample sizes

Write metric formulas before computing them. For a field with `N` gold occurrences, define:

```text
precision = TP / (TP + FP)       # predicted FOUND/ACCEPTED with wrong or extra value
recall    = TP / (TP + FN)       # gold FOUND accepted correctly
evidence_support = correct_value_with_supporting_span / evaluated_found
abstention_recall = gold_ambiguous_routed_to_abstain_or_review / gold_ambiguous
```

Keep `NOT_FOUND`, `AMBIGUOUS`, `CONFLICT`, `ABSTAIN`, and `REJECTED` as separate confusion categories; collapsing them into "not correct" hides routing quality. Report confidence intervals for small slices, or show explicit sample counts and a warning when `N < 20`. A slice with 8 examples and one error can swing precision dramatically; do not use it to claim a regression without checking.

Error-analysis procedure:

1. Sample errors stratified by field/slice/severity.
2. Label root cause with a fixed taxonomy (value, evidence, scope, parser, schema, routing, prompt, ontology).
3. Check whether the same error appears in gold/teacher/data/prompt versions.
4. Write a regression fixture for the smallest representative case.
5. Track time-to-fix and whether the fix creates a new slice regression.

Never tune on test; use dev/validation for iteration and reserve the frozen test set for final evaluation and release gates.

## Evaluation infrastructure and severity-based validation

DocuSign's vendor account identifies evaluation infrastructure as a major bottleneck: early experiment tracking used MLflow plus spreadsheets, then moved to a unified platform for logging, error analysis, dataset management and SME annotation; the team could compare F1/precision/recall side by side and use regression cases as quality gates [RES-DOCUSIGN-SLM]. Its custom-extraction work adds offline evaluation without pre-built ground truth: repurposed internal annotated datasets, synthetic candidate fields from an internal taxonomy, LLM-as-a-judge with variance awareness, and online acceptance/revision telemetry [RES-DOCUSIGN-CUSTOM-EXTRACTIONS]. Octus evaluates OCR engines by comparing discrepancies in numeric values, identifiers, financial/legal terms, dates, entities, table structure/completeness, URLs and formatting, then grades each by severity—because a misread digit can pass as valid data while a dropped table header breaks the answer [RES-OCTUS-DOC-PIPELINE]. TDS makes the same point from a retrieval viewpoint: evaluate per failure mode and question type rather than reporting a single aggregate metric [RES-TDS-DOC-INTEL]. The document-parsing survey adds that benchmark choice and application-level evaluation remain open challenges across layout/OCR/table/VLM methods [RES-DOCPARSING-SURVEY-2026]. These practices extend the evaluation matrix in this chapter: track regression cases, severity-weighted errors, acceptance/revision rates and parser-method slices alongside field F1.

## Common mistakes and trade-offs

- Reporting one aggregate F1 that hides high-risk slice failures.
- Measuring schema validity but not evidence support.
- Using the test set as a tuning loop and calling results unseen.
- Treating every error as equal cost; high-impact scope exclusions matter more than a synthetic typo.
- Omitting performance/cost metrics; a better model can be operationally infeasible.
- Ignoring error sample size when slices have only a few cases.

## Exercises with expected outcomes

1. Add a `scope error` fixture to the evaluation and write a gate rule for high-risk false positive rate. **Expected:** the candidate is blocked despite high overall F1.
2. Compute evidence support for five predictions against their gold spans. **Expected:** at least one wrong-row evidence case is detected and categorized.
3. Write an error taxonomy row for every failure type in your task. **Expected:** each row has a detection signal, severity, and route.

## Summary

Evaluation for evidence-bearing extraction must separate value quality, evidence quality, decision quality, and operational quality. Use frozen gold data, field/slice metrics, an error taxonomy, and release gates that prevent high-risk regressions from hiding behind averages. Error analysis is the input to prompt, schema, dataset, and model changes.

## References

- **[DOC-MLFLOW-EVAL]** MLflow, "MLflow Model Evaluation," https://mlflow.org/docs/latest/ml/evaluation (project documentation; verify current APIs).
- **[RES-RAGAS]** Es et al., "RAGAS: Automated Evaluation of Retrieval Augmented Generation," https://arxiv.org/abs/2309.15217 (primary research/preprint).
- **[STD-NIST-GENAI]** NIST, "Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile (AI 600-1)," https://doi.org/10.6028/NIST.AI.600-1 (government framework).
- **[RES-DOCUSIGN-SLM]** DocuSign AI Team, "How a Small Model Learned to Do a Large Model's Job at Docusign's Scale," vendor engineering blog, 2026, https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale (vendor-reported).
- **[RES-DOCUSIGN-CUSTOM-EXTRACTIONS]** DocuSign AI Team, "Turning a Loose Field Definition Into a Reliable Contract Extraction," vendor engineering blog, 2026, https://www.docusign.com/blog/how-docusign-enables-custom-extractions (vendor-reported).
- **[RES-OCTUS-DOC-PIPELINE]** Yihnew Eshetu and Jhonatan Acelas, "Inside the document extraction pipeline behind CreditAI," Octus engineering blog, Aug 2026, https://octus.com/resources/blog/inside-the-document-extraction-pipeline-behind-credit-ai/ (vendor-reported).
- **[RES-TDS-DOC-INTEL]** Angela Shi and Kezhan Shi, "Enterprise Document Intelligence: A Series on Building RAG Brick by Brick, from Minimal to Corpus scale," Towards Data Science, May 2026, https://towardsdatascience.com/document-intelligence-a-series-on-building-rag-brick-by-brick-from-minimal-to-corpus-scale/ (practitioner series; local snapshot reviewed).
- **[RES-DOCPARSING-SURVEY-2026]** Qintong Zhang et al., "Document Parsing Unveiled: Techniques, Challenges, and Prospects for Structured Data Extraction," arXiv:2410.21169v5, 2026, https://arxiv.org/html/2410.21169v5 (research survey/preprint).
