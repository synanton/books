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
  "candidate": "policy-slm@4.2.0+distill-adapter@run-2026-12-23",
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
  "candidate": "policy-slm@4.2.0+distill-adapter@run-2026-12-23",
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

## Engineering methodology: metrics, thresholds, calibration and error analysis

Evaluation is a decision system. Its outputs should tell an engineer which candidate is safe to release, which slices are blocked, what kind of errors dominate, and what intervention is likely to help. That requires defining metrics and thresholds before seeing candidate results, separating value correctness from evidence and routing, and analyzing errors at the level of the extraction pipeline rather than only the model.

### Metric definitions and denominators

Define every metric with its unit, matching rule and denominator. Ambiguous metric names produce misleading comparisons across model versions.

| Metric | Definition | Unit/denominator | Why it matters |
|---|---|---|---|
| Field precision | Correct predicted `FOUND` values / all predicted `FOUND` values | Field decisions | Measures false-positive risk when the system auto-accepts |
| Field recall | Correct predicted `FOUND` values / gold `FOUND` values | Field decisions | Measures missed values that should have been found |
| Field F1 | Harmonic mean of precision and recall | Field decisions | Balanced summary, but not a release gate by itself |
| Status accuracy | Correct status/route among `FOUND`, `NOT_FOUND`, `AMBIGUOUS`, `CONFLICT`, `ABSTAIN` | Requested fields | Prevents false confidence on absent/conflicting fields |
| Evidence support | Accepted `FOUND` values whose cited span resolves and supports the field/qualifier | Accepted fields | Ensures claims are reviewable and grounded |
| Evidence precision / recall | Correct evidence spans relative to gold evidence spans | Evidence spans | Detects right-value/wrong-page and missing-evidence behaviour |
| Exact / normalized match | Value equals gold after documented normalization (dates, currency, whitespace) | Field values | Separates formatting noise from substantive errors |
| Document-level quality | Packet passes all required field/evidence/review conditions | Documents | Captures failures spread across fields |
| Calibration error (ECE) | Weighted gap between predicted confidence and empirical correctness | Calibration bins | Indicates whether confidence supports thresholding/abstention |
| Selective risk / coverage | Error rate among accepted predictions at a given coverage | Accepted decisions | Measures the value of abstention/routing |
| Abstention recall on gold-ambiguous/conflict | Correctly abstained/conflicted cases / gold-ambiguous/conflict cases | Ambiguous/conflict fields | Prevents forcing values in genuinely uncertain cases |
| Cost per accepted extraction | Total cost / accepted correct extractions | Accepted correct field or doc | Reflects retries, escalation and review, not just inference |

For a field to count as correct, define whether the evidence must also match. A conservative evaluation reports two numbers: **value F1** (value only) and **grounded F1** (value plus valid evidence and correct status). Grounded F1 is usually the appropriate gate for high-impact auto-accept fields.

### Confusion matrix for extraction outcomes

Accuracy alone hides the asymmetry between false positives and missed findings. Use an explicit gold-vs-predicted status matrix:

| Gold \ Predicted | FOUND | NOT_FOUND | AMBIGUOUS | CONFLICT | ABSTAIN |
|---|---:|---:|---:|---:|---:|
| FOUND | Correct accept | Missed value | Deferred | Deferred | Deferred |
| NOT_FOUND | Hallucinated value | Correct absence | Over-cautious | Confused | Over-cautious |
| AMBIGUOUS | False certainty | False absence | Correct deferral | Wrong route | Acceptable deferral |
| CONFLICT | False resolution | False absence | Wrong route | Correct conflict | Acceptable deferral |

Count errors by cell and slice. A high `FOUND`/`NOT_FOUND` false-positive cell on high-impact fields is more severe than a deferral on a low-impact field. Report the matrix for each field and for the high-risk subset.

### Threshold selection and selective prediction

Confidence thresholds decide what is auto-accepted, sent to review, escalated to a teacher, or abstained. Never select thresholds on the test set. Use this sequence:

1. **Choose confidence definition and calibration.** If the model emits a confidence, calibrate it on a validation set (for example fit temperature scaling or isotonic/bin calibration, then store the calibration artifact and version). If the model has no reliable confidence, use routing signals such as validator failures, OCR quality, conflict flags and evidence alignment instead of inventing a probability.
2. **Set operating constraints.** Define acceptable false-positive rate for high-impact fields, minimum coverage/auto-accept rate, maximum review capacity and latency budget.
3. **Sweep thresholds on validation data.** For each threshold, compute coverage (fraction auto-accepted), precision/grounded precision among accepted, recall, review volume and cost. Plot or tabulate the trade-off.
4. **Pick operating points by slice.** One global threshold can be too risky for `coverageLimit` and too conservative for `policyNumber`. Define field/slice-specific policies and test their combined effect.
5. **Freeze and evaluate on test.** Report performance at the chosen policy and compare with baseline and fallback routes. If the policy requires tuning after test results, create a new validation split/dataset version rather than reusing test.

A small table illustrates the trade-off:

| Threshold (confidence ≥) | Coverage | Accepted precision | Review volume | High-risk false positives | Decision |
|---:|---:|---:|---:|---:|---|
| 0.70 | 86% | 0.93 | 9% | 8 | Too risky for high-impact |
| 0.80 | 72% | 0.96 | 18% | 3 | Viable with review capacity |
| 0.90 | 55% | 0.985 | 29% | 1 | Conservative; review queue too large |

The numbers are illustrative. The correct point depends on risk tolerance and review economics; the table makes that trade-off explicit and auditable.

### Calibration in document extraction

Calibration asks whether confidence predicts correctness: among predictions with confidence around 0.8, roughly 80% should be correct on held-out data. For LLM-generated structured outputs, self-reported confidence is often poorly calibrated and can be affected by prompt wording, model family and document slice. Prefer calibrating derived scores on frozen validation data and evaluate calibration separately for each slice and field.

Compute expected calibration error by binning predictions:

```python
def expected_calibration_error(pairs, bins=10):
    """pairs: list of (confidence, correct) on held-out data."""
    bucket_totals = [0] * bins
    bucket_conf = [0.0] * bins
    bucket_correct = [0.0] * bins
    for confidence, correct in pairs:
        index = min(int(confidence * bins), bins - 1)
        bucket_totals[index] += 1
        bucket_conf[index] += confidence
        bucket_correct[index] += 1.0 if correct else 0.0
    n = sum(bucket_totals)
    ece = 0.0
    for total, conf_sum, correct_sum in zip(bucket_totals, bucket_conf, bucket_correct):
        if total == 0:
            continue
        ece += (total / n) * abs(correct_sum / total - conf_sum / total)
    return ece
```

Report ECE with bin counts; sparse bins make ECE unstable. Compare calibration before/after any scaling on a held-out split, and do not assume the calibrated confidence is transferable across fields or document families without checking.

### Error taxonomy and root-cause analysis

Group errors by cause so teams know where to invest. A useful taxonomy for document intelligence:

1. **Source/parsing loss:** missing page/table, OCR/glyph error, reading-order error, truncated text.
2. **Evidence mismatch:** right value but wrong span/page, quote absent, quote supports a different qualifier/row.
3. **Semantic/definition error:** value violates task definition, wrong field selection, wrong unit/currency/date order.
4. **Status/routing error:** false `FOUND` on absent/ambiguous/conflict evidence; false `NOT_FOUND`; failed abstention.
5. **Output-contract error:** malformed JSON, missing required candidate, invalid enum.
6. **Model/adaptation error:** systematic drift, overfitting, quantization/regression on a slice, teacher error inheritance.
7. **Operational error:** timeout/retry exhaustion, model/parser version mismatch, stale cache serving old parse.

Analyze a stratified sample of errors per slice and assign one primary cause plus optional contributing causes. Report counts and severity, not only examples. For each cause, state the owner and likely intervention: parser fix, contract clarification, retrieval improvement, data collection/review, training adjustment or routing/fallback. This converts an evaluation failure into an actionable backlog.

### Slice-based evaluation and sample-size sanity

Performance averages can hide catastrophic failures on rare slices. Always report:

- by field and risk tier;
- by document family/template;
- by page type/quality (native, scan, table-heavy, rotated);
- by status (missing/ambiguous/conflict) and evidence-validity;
- by temporal cohort/new template cohort;
- by model route (primary, teacher, fallback).

Check sample sizes per slice. A slice with 12 field decisions cannot support a precise point estimate; report the count and confidence interval or mark it exploratory. Do not promote a model because a 3-example slice looks perfect. If a slice matters but is too small, expand the frozen gold set deliberately before making release claims.

### Automated evaluation harness and release gates

Codify evaluation so candidates cannot silently change metric definitions:

```python
def grounded_f1(predictions, gold):
    tp = fp = fn = 0
    for pred in predictions:
        expected = gold[pred["exampleId"]]
        predicted_accept = pred["status"] == "FOUND" and pred.get("evidenceValid") is True
        true_accept = expected["status"] == "FOUND"
        if predicted_accept and true_accept and pred["normalizedValue"] == expected["normalizedValue"]:
            tp += 1
        elif predicted_accept:
            fp += 1
        elif true_accept:
            fn += 1
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "precision": precision, "recall": recall, "f1": f1}
```

Real harnesses should read immutable prediction/evaluation artifacts, record dataset and model hashes, fail on missing predictions, and emit machine-readable reports with every gate result. Gates should include hard blockers on high-impact slices, evidence support and schema validity, plus warning gates for cost/latency. A module that fails any hard gate must be rejected even if aggregate F1 improves; the release policy should make this automatic rather than a meeting decision.

### Failure modes in evaluation itself

- **Test-set tuning:** repeatedly choosing prompts/thresholds on the frozen test set turns it into validation data; keep an untouched final set or rotate with a new dataset version.
- **Metric gaming:** optimizing exact match on easy fields while ignoring evidence alignment or conflict routing; gate on grounded F1 and high-risk slices.
- **Annotation drift:** gold labels created under an old task version evaluated under a new definition; pin version and audit label eligibility.
- **Small-slice overreaction:** treating a few errors as a trend without confidence intervals; report counts and sample size.
- **Silent denominator changes:** reclassifying `NOT_FOUND` as excluded can inflate precision; publish denominators and status rules.
- **Missing cost:** reporting quality without review/escalation cost hides the true operational trade-off.

Evaluation should conclude with both a go/no-go decision and a clear learning agenda: which slices failed, what caused the errors, and which intervention should be tested next on a new frozen evaluation cycle.

### Implementation checklist

Before accepting an evaluation report, confirm: metric definitions, status normalization and denominators are pinned; test data was not used for threshold or prompt selection; each slice reports counts and confidence intervals where appropriate; high-impact fields have separate gates; grounded F1 and evidence support are reported beside value metrics; calibration and threshold trade-offs are documented; error analysis assigns root causes and owners; cost includes escalation and review; and the frozen evaluation artifact matches the candidate bundle hash. If any hard gate fails, the decision is blocked regardless of aggregate improvement. Re-run after remediation on a new frozen evaluation cycle rather than editing the existing results.

## Recorded case study: Qwen3-4B graph-first candidate matching

**Recorded result — not independently reproduced in this book.** Ontony's first frozen Qwen3-4B QLoRA experiment is preserved here as a bounded, versioned research case study, not as a generic performance claim. The source report, frozen identity, dataset/manifests, evaluation protocol, and artifacts remain authoritative in Ontony at the pinned source revision recorded in `knowledge-base/sources/source-catalog.jsonl` as `[RES-ONTONY-QWEN-POC]`; the migration trace is in `books/migration/volume-4-field-guide-migration-log.md`. Volume II's evidence ledger ([Chapter 19](../../volume-2-synanton/chapters/19-experimental-evidence.md)) separately summarizes the earlier Qwen v0.8 development candidate-match run; the two are distinct versioned experiments and their results must not be merged.

**Task scope.** Given a document chunk and a candidate policy/coverage pair, classify the relation as **positive** (text supports the relation), **negative** (text explicitly rejects it), or **unknown** (evidence is insufficient). Unknown is not inferred from the absence of a graph edge. The corpus was generated from scenario-level graph truth (Chapter 11) and rendered into documents checked against a strict adapter contract; a future claim/FNOL track requires its own versioned ontology slice.

**Frozen identity and training record.**

| Field | Frozen value |
|---|---|
| Base model | `Qwen/Qwen3-4B-Instruct-2507` |
| Base revision | `cdbee75f17c01a7cc42f958dc650907174af0554` |
| Training corpus | `graph-first-training-v1.1` (93 train / 21 validation, balanced classes) |
| QLoRA | 4-bit NF4, bf16 compute |
| LoRA rank / alpha / dropout | 16 / 32 / 0.05 |
| Epochs / learning rate | 3 / 2e-4 |
| Seed | 20261214 |
| Training duration | 978.8 seconds |
| Peak VRAM | 8045 MiB |
| Frozen adapter SHA-256 | `b19c0786fd55275ce18dc04b4c15be40eb5b3e773f860f8701c0d776341baa0b` |

The adapter/tokenizer were preserved outside Git; the digest and freeze record identify the artifact. The validation split was used for checkpoint selection and shares synthetic task conventions with training; it is an in-distribution diagnostic, not independent generalization evidence.

| Validation diagnostic (21 records) | Result |
|---|---:|
| Adapter-valid | 21/21 |
| Semantically correct | 21/21 |
| Evidence exact under validation metric | 21/21 |
| Positive / negative / unknown | 7 / 7 / 7 |
| Mean latency | 10.837 s |

**One-time sealed evaluation (180 records).** The frozen checkpoint was evaluated exactly once on 180 synthetic records after the protocol and checkpoint were frozen:

| Measure | Result |
|---|---:|
| Adapter-valid | 180/180 |
| Invalid output rate | 0% |
| Classification accuracy | 100% |
| Positive / negative / unknown | 60 / 60 / 60 |
| Four evaluation-only templates | 45/45 each |
| Six evaluation-only variants | 30/30 each |
| Mean latency | 12.947 s |
| p95 latency | 13.955 s |
| Output tokens | 30,194 |

The 180 records are 60 scenarios × 3 outcome records; they must not be treated as 180 independent scenarios. The sealed set is immutable and must not be reused for tuning.

**Evidence metrics must stay separate.**

| Evidence measure | Result | Interpretation |
|---|---:|---|
| Exact evidence-span equality | 0/180 | The returned quote was not the minimal gold span |
| Gold evidence containment | 180/180 | Each returned quote included the gold evidence |
| Adapter-valid evidence | 180/180 | Each quote passed strict adapter validation |

A zero exact-match score does not mean no supporting evidence was present; full-chunk containment does not prove precise evidence localization. Report exact-span precision/recall and containment separately, as the shared evidence contract requires.

**What the result supports — and does not support.**

It supports a narrow engineering claim: a 4B model can be fine-tuned locally with QLoRA, frozen, loaded by a separate inference harness, and produce adapter-valid three-way candidate-match decisions on this controlled synthetic task. It does **not** establish production validation, general ontology reasoning, or the causal value of fine-tuning, because:

1. No paired base-model or prompt-only baseline was run on sealed v1; the incremental causal contribution of fine-tuning is unknown.
2. The corpus is synthetic and shares ontology/task construction with training; template holdout is not real-world or cross-domain transfer.
3. Records are clustered by scenario; record-level accuracy is not 180 independent semantic scenarios.
4. Full-chunk quotes establish containment, not minimal evidence localization.
5. Per-record latency does not establish concurrent throughput or service capacity.
6. Candidate matching is narrower than extracting arbitrary ontology classes, relations, events, and qualifiers from natural documents.

The migration preserves this as a **recorded result** with pinned identity and limitations, not as a benchmark claim that transfers to other models, domains, or document distributions.

## Research cycle after the recorded PoC

**Design-only / planned.** The next cycle should not repeat the 100% score or tune against the sealed v1 set. Preserve v1 as baseline research evidence and create a fresh, versioned cycle:

1. **Fresh paired benchmark:** independently authored v2 scenarios and templates; freeze protocol before inference; compare unmodified base Qwen, frozen v0.1 adapter, and optionally a deterministic/rule baseline on identical inputs.
2. **Semantic robustness:** unseen policy/coverage names, paraphrases, reordered facts, distractors, near-miss candidates, distributed evidence, conflicting clauses, superseding endorsements, temporal/jurisdictional qualifiers, and genuinely ambiguous/insufficient evidence.
3. **Versioned evidence localization:** new prompt/contract version requests minimal sufficient spans (or explicit multiple spans); test on fresh data and report exact-span precision/recall, containment, offset parity, and semantic support separately. Never rewrite v1 outputs.
4. **Operational economics:** cold/warm starts, concurrency, throughput, queue delay, token distribution, GPU utilization, memory, failure/retry behavior, and cost per accepted correct assertion; compare local SLM with an approved escalation path only under explicit data-residency/provider policy.
5. **Ontology portability:** select a second ontology/domain with independently authored documents and adjudicated labels; test the frozen adapter without retraining, then compare zero-shot transfer, shared-base/new-adapter, and separately fine-tuned specialist.
6. **Decision gates:** fine-tuning value requires fresh paired base-vs-adapter evidence; semantic robustness requires unseen concepts/hard negatives/conflict/evidence stress tests; evidence localization requires fresh minimal-span evaluation; operational value requires measured concurrency/memory/cost; ontology portability requires second-domain controlled comparison.

New experiments require new dataset/protocol versions and authorization; the frozen v0.1 checkpoint and one-time evaluation remain baseline research assets.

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
- **[RES-ONTONY-QWEN-POC]** Ontony, "Qwen3-4B graph-first insurance candidate-matching PoC reports and frozen artifacts," `synanton/ontony` at pinned revision recorded in `knowledge-base/sources/source-catalog.jsonl`; source field-guide section and migration trace recorded in `books/migration/volume-4-field-guide-migration-log.md` (recorded result; not independently reproduced in this book).
