# Knowledge Distillation and Student Training

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish hard-label pseudo-labeling, soft-logit distillation, and structured teacher/student transfer;
- build a filtered distillation dataset from teacher candidates with evidence and version lineage;
- evaluate a student against baseline and teacher on quality, evidence, latency, and cost;
- recognize where distillation helps and where it silently copies teacher errors.

Prerequisites are Chapters 6–12 and basic model-training experience.


## Background and source context

**Why it matters.** A large teacher model may be effective but too expensive or too slow to serve every document. Distillation tries to transfer some of that capability to a smaller student model. In document extraction, the transfer usually happens through filtered teacher outputs, structured labels, or reasoning traces; the student is then evaluated against the same frozen evidence and risk slices as any other candidate.

**Where the ideas come from.** Snorkel's discussion of distill approaches covers different ways large-model capability can be transferred for enterprise use [RES-SNORKEL-DISTILL]; DocuSign's vendor case reports a smaller model taking over document work at scale [RES-DOCUSIGN-SLM]; SlimDoc shows a lightweight distillation approach for document transformer models [RES-SLIMDOC]. These sources motivate the technique but are not evidence that a particular student will inherit a teacher's strengths without its errors. The chapter therefore makes filtering, lineage, and error-inheritance evaluation part of the method.

## Three meanings of "distillation" that are often mixed

The word "distillation" covers several different techniques:

1. **Hard-label pseudo-labeling:** a teacher produces labels/structured outputs for unlabeled inputs; a student trains on them. For document extraction, the teacher may produce field candidates and evidence spans.
2. **Soft-logit distillation:** a student matches a teacher's probability distribution over classes/tokens. This requires access to teacher logits or a compatible training interface.
3. **Task/structured distillation:** a teacher produces rationales, schema-guided outputs, or intermediate representations, and the student learns to reproduce the useful behavior, often with evidence constraints.

Snorkel's vendor research explicitly discusses different approaches to distilling LLMs for enterprise value [RES-SNORKEL-DISTILL]. DocuSign's vendor case describes training a smaller model for document understanding tasks at scale [RES-DOCUSIGN-SLM]. SlimDoc reports a lightweight distillation approach for document transformer models [RES-SLIMDOC]. None of these reports guarantees that your teacher's errors will not be copied. Treat them as method patterns to test on your frozen evaluation set.

## Data trace: a filtered teacher-to-student distillation run

### Input

The teacher corpus contains outputs from the validated teacher escalation pipeline in Chapter 7. Each item retains prompt/model/version and validation status; only validated silver candidates enter the distillation pool:

```json
{
  "distillationRun": "distill-2026-12-23-01",
  "teacher": {"model": "large-model-x", "revision": "2026-01-01", "prompt": "extract-with-ontology@3.2"},
  "studentCandidate": {"baseModel": "small-instruct-2", "revision": "abc123", "method": "LoRA-r16"},
  "corpus": [
    {"inputId": "doc-00421", "field": "waterDamageCoverage", "teacherCandidate": "EXCLUDED_UNLESS_SUDDEN_BURST", "teacherStatus": "FOUND", "evidence": [{"page": 3, "quote": "Water damage caused by seepage is excluded unless caused by a sudden pipe burst."}], "validation": "pass", "reviewStatus": "not-reviewed"},
    {"inputId": "doc-00421", "field": "floodExclusion", "teacherCandidate": "EXCLUDED", "teacherStatus": "FOUND", "evidence": [{"page": 2, "quote": "Flood damage is excluded for locations outside Zone X."}], "validation": "fail", "reason": "scope loss", "reviewStatus": "not-reviewed"},
    {"inputId": "doc-00422", "field": "policyNumber", "teacherCandidate": "PL-2049", "teacherStatus": "FOUND", "evidence": [{"page": 1, "quote": "Policy Number: PL-2049"}], "validation": "pass", "reviewStatus": "gold-reviewed"}
  ]
}
```

### Intermediate

The distillation builder filters and weights examples. It must record exclusions and never train on unvalidated or scope-lost teacher outputs:

```json
{
  "distillationDataset": "ds-distill-2026-12-23",
  "sourceCorpus": "teacher-2026-01-08-004",
  "items": [
    {"inputId": "doc-00421", "field": "waterDamageCoverage", "label": "EXCLUDED_UNLESS_SUDDEN_BURST", "labelKind": "teacher-silver", "evidenceRequired": true, "eligibility": "train", "weight": 0.7, "validation": "pass"},
    {"inputId": "doc-00422", "field": "policyNumber", "label": "PL-2049", "labelKind": "teacher-silver-reviewed", "evidenceRequired": true, "eligibility": "train", "weight": 1.0, "validation": "pass"}
  ],
  "filteredOut": [
    {"inputId": "doc-00421", "field": "floodExclusion", "reason": "teacher validation failed: scope loss"},
    {"inputId": "doc-00421", "field": "floodExclusion", "reason": "duplicate conflicting teacher candidate; routed to review"}
  ],
  "mix": {"teacherSilver": 410, "goldReviewed": 320, "ratio": {"teacherSilver": 0.56, "goldReviewed": 0.44}}
}
```

Training compares three students under matched settings: prompt-only baseline, gold-only fine-tune, and gold+filtered-teacher distillation. Synthetic example results:

```json
{
  "experimentId": "distill-2026-12-23-01",
  "testSet": "ds-2026-12-22/test/gold",
  "results": [
    {"student": "prompt-only-baseline", "fieldF1": 0.84, "evidenceSupport": 0.82, "conflictRouting": 0.70, "p95LatencyMs": 780},
    {"student": "gold-only-lora", "fieldF1": 0.88, "evidenceSupport": 0.87, "conflictRouting": 0.76, "p95LatencyMs": 790},
    {"student": "gold+teacher-distill-lora", "fieldF1": 0.90, "evidenceSupport": 0.89, "conflictRouting": 0.79, "p95LatencyMs": 795}
  ],
  "teacherComparison": {"teacherFieldF1": 0.92, "teacherCostPerDoc": "0.19 USD", "studentCostPerDoc": "0.004 USD"},
  "errorInheritance": [
    {"slice": "floodExclusion", "teacherError": "scope loss on 2/10", "studentError": "scope loss on 3/10", "note": "distillation amplified an over-simplified teacher label"}
  ]
}
```

### Output

The output is a student candidate plus a distillation report that makes error inheritance visible:

```json
{
  "distillationReportId": "dr-2026-12-23-01",
  "studentArtifact": {"baseModel": "small-instruct-2@abc123", "adapter": "runs/distill-lora-r16/adapter", "method": "LoRA", "dataset": "ds-distill-2026-12-23"},
  "decision": "CANDIDATE_FOR_CANARY",
  "accepted": ["fieldF1 +0.06 over baseline", "evidenceSupport +0.07", "cost reduced vs teacher"],
  "conditions": [
    "add teacher-scope review examples to gold training set",
    "monitor floodExclusion slice in canary",
    "exclude teacher outputs with failed validation by policy"
  ],
  "teacherLicense": "verify-enterprise-terms",
  "limitations": ["hard-label pseudo-labeling can copy teacher scope errors", "teacher distribution differs from student runtime"]
}
```

![Figure 13.1 — Distillation data flows from validated teacher candidates to student evaluation](../../shared/diagrams/build/v4-training-distillation.svg)

*Figure 13.1. Distillation is filtered by evidence/validation and judged on frozen slices; teacher errors can propagate to the student. Source: `shared/diagrams/v4-training-distillation.dot`.*

## Designing distillation that improves the right thing

- **Filter before training:** drop teacher outputs failing schema/evidence/semantic validation; quarantine conflicts for review.
- **Preserve lineage:** each training item links to source document, teacher prompt/model, validation result, and review event if any.
- **Mix with gold:** pure teacher labels can inherit systematic errors; mixing gold anchors the student.
- **Match the target task:** a teacher explanation may be useful for review but not a valid training target if the student cannot cite evidence; train the student on the output contract.
- **Weight cautiously:** high weight on silver labels can amplify teacher bias; document weighting policy.
- **Compare against gold-only baseline:** distillation must add value beyond fine-tuning on existing gold.
- **Evaluate error inheritance:** compare student error slices with teacher error slices to find copied or amplified failures.

## Verification and review

- Recompute the filtered dataset counts and ensure all excluded items have reason codes.
- Verify every student training example has a source/teacher/version/evidence lineage record.
- Evaluate student and teacher on the same frozen test set and report both quality and cost.
- Run a student-vs-teacher error comparison on high-risk slices (`floodExclusion`, ambiguous dates, tables).
- Confirm teacher terms/licensing permit training use and output redistribution; some vendor APIs restrict using outputs to train models.

## Implementation notes: filtering ledger and student data contract

Maintain a filtering ledger for every teacher candidate. A compact CSV-like view is easy to audit:

```text
input_id,field,teacher_model,teacher_prompt,validation,review_status,eligible,reason
doc-00421,waterDamageCoverage,large-model-x,extract-with-ontology@3.2,pass,not-reviewed,yes,
doc-00421,floodExclusion,large-model-x,extract-with-ontology@3.2,fail,not-reviewed,no,scope_loss
doc-00422,policyNumber,large-model-x,extract-with-ontology@3.2,pass,gold-reviewed,yes,
```

The student's training target must match its runtime output contract. If the student emits `field`, `status`, `value`, and `evidence` JSONL, train/evaluate on that structure—not on a long free-form teacher rationale. If you use soft-logit distillation, record teacher logits/probability availability and the loss temperature; if using hard-label pseudo-labeling, say so in the report and do not claim logit-level transfer. Evaluate evidence support separately because a student can imitate a teacher's value while failing to copy its evidence span. Add a teacher-cost vs student-cost comparison and a slice error-inheritance table to the report; these are the facts a deployment owner needs to decide whether distillation is worth the risk.

## A vendor-reported production comparison

DocuSign reports two different comparisons that are worth keeping separate. Against its teacher, the fine-tuned student was described as trailing by about 1 F1 percentage point while costing roughly one hundredth and running at about a quarter of the latency. Against the non-fine-tuned frontier model it replaced in production, the vendor reports roughly one twentieth of the cost, about eight times throughput, a 7-percentage-point accuracy gain and roughly half the inference time, while retiring a custom post-processing patch [RES-DOCUSIGN-SLM]. These are vendor-reported production results on DocuSign's corpus and should be labelled as such; the right lesson is the comparison methodology, not the numbers. A credible distillation report compares both against the teacher and against the previous production baseline, identifies what changed (teacher prompts, student unified prompt, training data, SFT/RFT stage) and verifies that safety/evidence gates did not regress. It should also record teacher and student licensing and data-use constraints.

## Common mistakes and trade-offs

- Calling pseudo-labeling "distillation" and expecting logit-level benefits without logits.
- Using teacher outputs that failed validators.
- Training a student on rationales rather than the required typed output and evidence contract.
- Evaluating distillation only against prompt-only baseline and not gold-only fine-tuning.
- Ignoring teacher API terms that restrict downstream model training.
- Hiding a slice regression in an aggregate gain.

## Exercises with expected outcomes

1. Build a tiny filtered distillation dataset from five teacher outputs, including one rejected for missing evidence. **Expected:** rejected item excluded with reason; accepted items carry teacher/prompt/version lineage.
2. Compare gold-only vs gold+teacher distillation on a synthetic slice table. **Expected:** report states a candidate decision and at least one limitation/error-inheritance check.
3. Add a teacher-license field to the distillation run. **Expected:** pipeline blocks deployment if license status is `unknown` or `not-permitted`.

## Summary

Distillation can transfer useful behavior from a large teacher to a smaller student, but document extraction requires evidence-aware filtering, versioned provenance, and slice-based evaluation. Hard-label pseudo-labeling, soft-logit distillation, and structured task distillation are different techniques; do not let a single word blur their requirements. Always compare against a gold-only baseline and monitor teacher error inheritance.

## References

- **[RES-DOCUSIGN-SLM]** DocuSign, "How a Small Model Learned to Do a Large Model's Job at DocuSign's Scale," vendor engineering case study, https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale (retrieved 2026-12-24; vendor-reported).
- **[RES-SLIMDOC]** SlimDoc, "SlimDoc: lightweight distillation of document transformer models," International Journal on Document Analysis and Recognition, https://link.springer.com/article/10.1007/s10032-025-00542-w (retrieved 2026-12-24; primary research).
- **[RES-SNORKEL-DISTILL]** Snorkel AI, "Two approaches to distill LLMs for better enterprise value," vendor research case study, https://snorkel.ai/blog/two-approaches-to-distilling-llms-for-better-enterprise-value/ (retrieved 2026-12-24; vendor-reported).

