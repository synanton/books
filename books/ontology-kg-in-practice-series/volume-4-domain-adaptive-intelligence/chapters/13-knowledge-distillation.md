# Knowledge Distillation and Student Training

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish hard-label pseudo-labeling, soft-logit distillation, and structured teacher/student transfer;
- build a filtered distillation dataset from teacher candidates with evidence and version lineage;
- evaluate a student against baseline and teacher on quality, evidence, latency, and cost;
- recognize where distillation helps and where it silently copies teacher errors.

Prerequisites are Chapters 6–12 and basic model-training experience.


## Background and source context

**Why it matters.** A large teacher model may be effective but too expensive or too slow to serve every document. Distillation tries to transfer some of that capability to a smaller student model. In document extraction, the transfer usually happens through filtered teacher outputs, structured labels, or reasoning traces; the student is then evaluated against the same frozen evidence and risk slices as any other candidate. The model-internals mechanics of teacher/student training are developed in the companion [**LLMs as a Rail Yard — Explained Visually**](../../../companions/llm-explained-visually/book.md); this chapter focuses on data filtering, provenance, and evidence-aware evaluation.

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
    {"inputId": "doc-00423", "field": "policyNumber", "teacherCandidate": "PL-2049", "teacherStatus": "FOUND", "evidence": [{"page": 1, "quote": "Policy Number: PL-2049"}], "validation": "pass", "reviewStatus": "gold-reviewed"}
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
    {"inputId": "doc-00423", "field": "policyNumber", "label": "PL-2049", "labelKind": "teacher-silver-reviewed", "evidenceRequired": true, "eligibility": "train", "weight": 1.0, "validation": "pass"}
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
doc-00423,policyNumber,large-model-x,extract-with-ontology@3.2,pass,gold-reviewed,yes,
```

The student's training target must match its runtime output contract. If the student emits `field`, `status`, `value`, and `evidence` JSONL, train/evaluate on that structure—not on a long free-form teacher rationale. If you use soft-logit distillation, record teacher logits/probability availability and the loss temperature; if using hard-label pseudo-labeling, say so in the report and do not claim logit-level transfer. Evaluate evidence support separately because a student can imitate a teacher's value while failing to copy its evidence span. Add a teacher-cost vs student-cost comparison and a slice error-inheritance table to the report; these are the facts a deployment owner needs to decide whether distillation is worth the risk.

## A vendor-reported production comparison

DocuSign reports two different comparisons that are worth keeping separate. Against its teacher, the fine-tuned student was described as trailing by about 1 F1 percentage point while costing roughly one hundredth and running at about a quarter of the latency. Against the non-fine-tuned frontier model it replaced in production, the vendor reports roughly one twentieth of the cost, about eight times throughput, a 7-percentage-point accuracy gain and roughly half the inference time, while retiring a custom post-processing patch [RES-DOCUSIGN-SLM]. These are vendor-reported production results on DocuSign's corpus and should be labelled as such; the right lesson is the comparison methodology, not the numbers. A credible distillation report compares both against the teacher and against the previous production baseline, identifies what changed (teacher prompts, student unified prompt, training data, SFT/RFT stage) and verifies that safety/evidence gates did not regress. It should also record teacher and student licensing and data-use constraints.

## Engineering methodology: objectives, data selection and training

Distillation is an optimization problem plus a data-selection policy. The objective determines what the student is encouraged to imitate; the dataset determines which behaviours are demonstrated; the evaluation determines whether the imitation is useful rather than merely faithful to teacher mistakes.

### Distillation objectives and their assumptions

For classification or token-level tasks with a fixed label space and teacher probability distribution, classical knowledge distillation combines a hard-label loss with a softened teacher distribution:

```text
softmax_T(z_i) = exp(z_i / T) / sum_j exp(z_j / T)

L_KD = alpha * CE(y_hard, p_student) + (1 - alpha) * T^2 * KL(p_teacher^T || p_student^T)
```

Here `T` controls distribution softness, `alpha` balances hard labels and teacher guidance, and the `T^2` factor compensates gradient scale when temperature changes. This objective assumes the teacher and student share a compatible output space—same classes or tokenizer/vocabulary. For generative document extraction, that assumption often fails: the student generates structured JSON over a different tokenizer, and teacher token probabilities are unavailable through an API. The practical alternatives are:

| Method | Signal transferred | Requirements | Limits |
|---|---|---|---|
| Hard-label pseudo-labeling | Teacher value/status/evidence output | Teacher outputs and filtering | Copies systematic errors; ignores teacher uncertainty |
| Soft-logit / probability distillation | Full or top-k class/token distribution | Access to logits and compatible output space | Expensive storage; mismatched tokenizers; one-to-many mappings |
| Sequence/response distillation | Teacher token sequences or structured JSON | Teacher completions; schema-aware filtering | Exposure bias; teacher errors become targets |
| Rationale/intermediate distillation | Teacher explanations, field-level reasoning, evidence selection | Filtered rationales and target format | Student may memorize rationales instead of grounding; evidence must be checked |
| Multi-teacher / routed distillation | Different teachers for different slices | Agreement and per-slice validation | More lineage/complexity; conflicting teachers |

If teacher logits are unavailable, do not pretend a temperature-scaled KL term is being optimized. Use filtered hard targets and measure whether token weighting, field-level sampling or rationale supervision improves held-out performance. If logits are available, verify vocabulary alignment exactly; a shifted tokenizer makes soft targets meaningless.

### Weighting and filtering supervision

Not every token or field deserves equal loss. A field-level extraction example can weight value tokens more than boilerplate JSON keys, and high-impact/rare slices may receive sampling weight—but weighting changes the training distribution and must be evaluated. A practical scheme:

1. **Exclude invalid targets.** Schema-invalid or evidence-unsupported teacher outputs never enter the loss; their failure reasons are logged for prompt/parser improvement.
2. **Quarantine conflict.** Teacher outputs that conflict with rules, gold or another teacher go to review rather than being averaged into a label.
3. **Balance by slice and field.** Cap dominant fields/templates so rare `CONFLICT`/`NOT_FOUND` and scanned slices are represented; report the effective sampling weights.
4. **Mix gold anchors.** Include reviewed gold examples (or repeat them/weight them) so the student's output space and evidence style are anchored to verified labels.
5. **Score confidence separately.** If the teacher produces confidence or agreement across samples, use it to prioritise review or sample weighting, but never as a substitute for validation.

A compact filtered distillation corpus can be represented per example:

```json
{
  "exampleId": "dist-ex-00421-waterDamageCoverage-01",
  "documentId": "doc-00421",
  "groupIds": ["pkt-00421", "ent-88ac"],
  "field": "waterDamageCoverage",
  "inputPromptId": "prompt-teacher-v3.2",
  "target": {"status": "FOUND", "value": "EXCLUDED_UNLESS_SUDDEN_BURST", "evidence": [{"page": 3, "quote": "Water damage caused by seepage is excluded unless caused by a sudden pipe burst."}]},
  "labelOrigin": "teacher_silver",
  "teacherModel": "large-model-x@2026-01-01",
  "validation": {"schema": "pass", "evidence": "pass", "semantic": "pass", "fieldAlignment": "pass"},
  "review": {"status": "not_reviewed"},
  "samplingWeight": 0.7,
  "eligibility": "train",
  "contractVersion": "policy-field-extraction@2.1.0"
}
```

### Worked teacher-to-student example

Suppose the distillation pool contains 2,000 teacher proposals across 120 packets, of which 1,500 pass all validators, 300 are gold-reviewed and 200 are filtered out. After deduplication and group-safe splitting, the training set has 1,100 silver + 280 gold, the dev set 80 packets' worth, and the test set is the frozen gold set untouched by generation. The experiment compares:

- **A. Prompt-only student baseline:** `fieldF1=0.84`, `evidenceSupport=0.82`.
- **B. Gold-only LoRA:** `fieldF1=0.88`, `evidenceSupport=0.87`.
- **C. Gold + filtered teacher LoRA:** `fieldF1=0.90`, `evidenceSupport=0.89`, but `floodExclusion` scope errors rise from 2/10 to 3/10.
- **D. Teacher on all traffic:** `fieldF1=0.92`, but cost per document is much higher and latency budgets fail.

The reasonable conclusion is not “C replaces the teacher everywhere.” C is a candidate for slices where it matches or beats B and where error inheritance is controlled; the teacher remains a fallback for `floodExclusion`, conflicts and novel templates; and the canary monitors the known inherited slice. Run a per-slice comparison table and write the decision with explicit limitations.

### Decision rule: when distillation beats alternatives

Use distillation when all of the following are true:

- teacher quality on frozen gold is materially above the prompt-only student baseline for the target slices;
- teacher outputs can be validated and filtered at scale, with acceptable accepted-label yield;
- the student runtime/cost target matters enough that teacher-per-request routing is undesirable or infeasible;
- student training data covers the target slices and enough gold exists to anchor/verify quality;
- the student can learn the evidence/output contract without copying teacher errors that are unacceptable for high-impact fields.

Prefer prompt/retrieval/contract fixes when the gap is caused by missing evidence or ambiguous definitions. Prefer a simple teacher/escalation route when only a small fraction of traffic needs high-end reasoning. Prefer direct gold fine-tuning when gold data already covers the slice and teacher labels add little beyond noise or cost. Use distillation mainly to **extend coverage** from scarce gold to a broader distribution of phrasing/layouts, with filters and holdout evaluation that prove error inheritance is controlled.

### Training configuration and evaluation hooks

A distillation run should reuse the reproducible training configuration from Chapter 12 and add explicit teacher provenance. Minimum experiment record:

```yaml
runId: distill-2026-12-23-01
studentBase: small-instruct-2@abc123
teacher: large-model-x@2026-01-01
teacherPrompt: extract-with-ontology@3.2
dataset:
  version: ds-distill-2026-12-23
  manifestHash: sha256:...
  goldFraction: 0.20
  filteringPolicy: validators-v2@1.0
objective: hard_label_response
training:
  method: lora
  rank: 16
  alpha: 32
  epochs: 2
  learningRate: 0.0002
  seed: 17
evaluation:
  frozenTestSet: ds-2026-12-22/test/gold
  compare: [prompt-only, gold-only, teacher]
```

Log teacher-filter reasons and student error inheritance by slice. If the student improves average F1 but degrades a high-impact slice or evidence support, the run fails the gate regardless of aggregate score. Keep the teacher version pinned; if a provider updates the teacher, the distillation dataset must be rebuilt/versioned and re-evaluated rather than silently mixing teacher generations.

### Failure modes and limitations

- **Teacher style, not language ability:** the student may learn the teacher's phrasing patterns or hallucinated formatting while missing true extraction skill; evaluate on evidence alignment and unseen templates.
- **Exposure bias:** student generation conditions on its own previous tokens at inference; teacher-forced training on long JSON can drift. Use structured/field-level targets and validate complete outputs.
- **Scope-loss amplification:** a teacher that drops qualifiers can teach the student to systematically drop them; filter and add contrastive negative fixtures or gold corrections.
- **Teacher–student mismatch:** strong reasoners may use knowledge the small model lacks; ensure prompts/evidence are available to the student at inference.
- **Data contamination:** teacher prompts may include evaluation documents or few-shot examples; exclude holdouts and version prompts/retrieval.
- **Distillation is not compression without loss:** a smaller student may be cheaper but less calibrated or weaker on rare slices. Evaluate calibration, abstention and review rate, not only F1.

The result of distillation is a tested student candidate plus evidence of what it learned and what it did not. That candidate then enters the evaluation and release machinery of Chapters 14 and 15.

### Handling teacher disagreement and confidence

When multiple teacher calls or prompts disagree, do not average structured extraction values:

- **Normalize first:** compare values after deterministic date/currency/string normalization so formatting differences are not mistaken for substantive disagreements.
- **Separate status from value:** one teacher may say `FOUND(2500000)`, another `AMBIGUOUS`; that is a status conflict requiring review or a targeted evidence retrieval, not a vote.
- **Use agreement as a triage signal:** agreement across independent prompts/samples raises priority for silver eligibility; disagreement lowers trust or routes to a human. Agreement alone is not validation because correlated teacher errors can agree.
- **Keep evidence:** if teachers agree on a value but cite different pages/spans, preserve both citations and validate which span actually supports the field. A wrong table row can be copied consistently by two calls.
- **Cost-aware sampling:** reserve multiple samples for high-impact, ambiguous or novel-template cases; do not triple every easy field when budget is finite.

A small quality dashboard for the distillation dry run should report: proposals received, validator pass rate by field/slice, accepted silver count, disagreement rate, human override rate on sampled silver, teacher–student disagreement after training, and per-slice performance on the real frozen test set. These numbers tell you whether the teacher corpus is increasing coverage or just increasing volume.

### Evaluating distillation without fooling yourself

Compare at least four systems on identical frozen gold data: prompt-only student, gold-only fine-tune, student trained with filtered teacher data, and teacher itself. For each, report field/evidence metrics, high-risk false positives, abstention/conflict routing, calibration if available, latency, and cost per accepted field/document. Stratify by template, scan quality, field and slice; include a sample of teacher outputs that were filtered out to inspect systematic failure causes.

Check these traps explicitly:

- **Teacher test leakage:** if teacher prompts included evaluation examples or retrieved from an index containing them, the test is contaminated.
- **Filter optimism:** validation filters may reject the teacher's hard cases, leaving silver data biased toward easy documents; evaluate the student on the unfiltered real distribution.
- **Metric shift:** a student trained on teacher outputs may learn the teacher's JSON style and improve exact-match while still failing grounded evidence; gate on grounded F1 and evidence support.
- **Inherited omission:** if the teacher rarely emits `NOT_FOUND` or `CONFLICT`, the student may become overconfident; include reviewed negatives/conflicts and report status confusion.
- **Teacher unavailable in inference:** if the student prompt/context differs from training distributions, test the exact serving template and parser outputs, not idealized teacher context.

If student gains disappear on real data or only transfer to teacher-generated fixtures, do not ship; record the negative result and route the budget to gold review, parser improvements or a narrower teacher escalation policy.

### Implementation checklist

Before scaling teacher supervision, confirm: teacher prompts are versioned and match the task contract; teacher outputs are filtered by schema, evidence, semantic and risk validators; every accepted silver example retains document, parser, teacher, prompt and validation lineage; source-group splits prevent train/test leakage; gold anchors are mixed with teacher labels; the teacher's error slices are compared with the student's after training; and evaluation includes real frozen data with grounded evidence and abstention metrics. Also record the negative cases: proposals rejected by each validator, teacher disagreement and review overrides. A distillation run that improves a synthetic benchmark but cannot show accepted-label yield, error inheritance analysis and real holdout gains should be archived as an experiment rather than promoted. Use the teacher as a scalable supervisor, not as an unreviewed oracle. Document the accepted-label yield and cost per useful label; a corpus that fails validation too often is a signal to repair the teacher prompt, retrieval or task contract before spending compute on student training. Report yielded labels per 1,000 input tokens and per review hour so supervision quality and economic viability are visible together.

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

