# Choosing and Specializing Small Language Models

## Learning objectives and prerequisites

After this chapter, you should be able to:

- decompose a document task into components that may need different model types;
- build a fair benchmark across encoders, instruction SLMs, document transformers, and OCR-free models;
- evaluate accuracy, evidence fidelity, latency, memory, licensing, and operational fit together;
- avoid choosing a model from popularity or a single aggregate score.

Prerequisites are Chapters 1–5 and introductory ML concepts (training/validation/test, metrics, quantization basics).


## Background and source context

**Why it matters.** Not every document task needs the largest model. A small model can be cheaper, faster, and easier to run in a private environment when the task is narrow and the output contract is explicit. The engineering question is not "which model is most impressive?" but "which model meets the accuracy, evidence, latency, memory, and licensing constraints for this specific slice of documents?"

**Where the ideas come from.** DocuSign's vendor case describes using a smaller model for a large-scale document task [RES-DOCUSIGN-SLM], while SlimDoc reports a lightweight distillation approach for document transformers [RES-SLIMDOC]. LayoutLMv3 and Donut represent complementary document-model families: one combines text and layout signals, the other learns from page images directly [RES-LAYOUTLMV3] [RES-DONUT]. Those works motivate comparing model families on the same frozen task set, but they do not remove the need to measure your own slices, costs, and deployment constraints.

## Why model selection is a task-design problem

"Which small model is best for insurance documents?" has no useful answer without a task profile. Policy-number extraction, table binding, exclusions reasoning, and full-page classification have different inputs, outputs, error costs, and evidence needs. A token classifier may be ideal for a fixed label set; an instruction SLM may handle variable field descriptions; a layout-aware document transformer may beat both when geometry is essential [RES-LAYOUTLMV3] [RES-DONUT].

Specialization can mean several things: prompting a small model, choosing an encoder architecture, fine-tuning with LoRA/QLoRA, distilling a larger teacher, or routing only hard cases to a teacher. Choose the smallest intervention that meets the frozen benchmark and operational constraints. Vendor-reported small-model cases are useful hypotheses, not benchmark results for your corpus [RES-DOCUSIGN-SLM] [RES-SLIMDOC].

## Data trace: a benchmark decision on synthetic Northstar packets

### Input

A task profile and a frozen evaluation set with 64 synthetic packets and 5 fields per packet (320 field decisions). The benchmark includes scanned pages, tables spanning pages, endorsement conflicts, and an intentional slice of low-quality OCR:

```json
{
  "taskProfile": {
    "task": "policy-field-extraction@2.1.0",
    "fields": ["policyNumber", "insuredName", "effectivePeriod", "coverageLimit", "endorsementSummary"],
    "inputModalities": ["text", "layout", "table"],
    "evidenceRequired": true,
    "languages": ["en"],
    "goldSet": {"version": "gold-2026-12-20", "packets": 64, "fieldDecisions": 320},
    "operational": {"p95LatencyMs": 1500, "maxMemoryGb": 8, "deployment": "single-tenant-cpu-or-small-gpu"}
  },
  "candidateFamilies": [
    {"id": "token-classifier", "modalities": ["text", "layout"], "note": "fast, fixed labels"},
    {"id": "instruction-slm-small", "modalities": ["text"], "note": "flexible fields, promptable"},
    {"id": "document-transformer", "modalities": ["text", "layout", "image"], "note": "geometry-aware"},
    {"id": "ocr-free-doc-model", "modalities": ["image"], "note": "page-to-structure"}
  ]
}
```

### Intermediate

The benchmark measures per-slice metrics, not only an aggregate score. The synthetic numbers below are illustrative teaching data, not vendor benchmarks:

```json
[
  {"model": "token-classifier", "fieldF1": 0.84, "evidenceSupport": 0.90, "p95LatencyMs": 220, "memoryGb": 1.2, "license": "verify", "strongSlices": ["printed-policy-number"], "weakSlices": ["endorsement-conflict", "scanned-seepage"]},
  {"model": "instruction-slm-small", "fieldF1": 0.89, "evidenceSupport": 0.86, "p95LatencyMs": 780, "memoryGb": 4.5, "license": "verify", "strongSlices": ["flexible-fields"], "weakSlices": ["table-binding", "low-ocr-confidence"]},
  {"model": "document-transformer", "fieldF1": 0.92, "evidenceSupport": 0.95, "p95LatencyMs": 1250, "memoryGb": 6.8, "license": "verify", "strongSlices": ["table-binding", "layout"], "weakSlices": ["context-heavy-exclusions"]},
  {"model": "ocr-free-doc-model", "fieldF1": 0.81, "evidenceSupport": 0.72, "p95LatencyMs": 980, "memoryGb": 5.1, "license": "verify", "strongSlices": ["clean-scans"], "weakSlices": ["evidence-bbox", "long-documents"]}
]
```

The evidence-support column is calculated separately: a field is marked `FOUND` only when its cited span resolves to the exact value and page. A model with high field F1 but low evidence support can be unacceptable for high-impact fields. A slice table is also required:

| Model | Printed fields | Table binding | Scanned low-confidence page | Conflict routing |
|---|---:|---:|---:|---:|
| Token classifier | 0.96 | 0.72 | 0.74 | 0.68 |
| Instruction SLM | 0.94 | 0.83 | 0.79 | 0.85 |
| Document transformer | 0.95 | 0.95 | 0.82 | 0.88 |
| OCR-free model | 0.88 | 0.88 | 0.80 | 0.75 |

(Values are synthetic examples.) The chosen model is not simply the one with highest overall score. If the task requires evidence spans and table binding, the document transformer leads on table and evidence slices, but memory/latency may require quantization or batching; if deployment is strictly CPU and latency-sensitive, a routed architecture may be better.

### Output

A model-selection decision record captures rejected candidates, slice thresholds, and fallback behavior:

```json
{
  "decisionId": "msel-2026-12-21-01",
  "task": "policy-field-extraction@2.1.0",
  "selected": {
    "model": "document-transformer-candidate-3",
    "taskScore": {"fieldF1": 0.92, "evidenceSupport": 0.95, "tableSlice": 0.95},
    "constraints": {"p95LatencyMs": 1250, "memoryGb": 6.8, "quantized": "int8"},
    "fallback": {"escalateWhen": ["low-ocr-confidence", "conflict", "evidenceSpanFail"], "routeTo": "teacher-or-human"},
    "license": {"status": "verify-commercial-use"}
  },
  "rejected": [
    {"model": "instruction-slm-small", "reason": "table-binding slice below 0.90 and evidence support 0.86"},
    {"model": "token-classifier", "reason": "cannot represent variable field contract and conflict routing"}
  ],
  "evaluationSetVersion": "gold-2026-12-20",
  "frozenAt": "2026-12-21"
}
```

![Figure 6.1 — Model selection from task profile to benchmark gates and pilot](../../shared/diagrams/build/v4-slm-selection.svg)

*Figure 6.1. Select by frozen task slices and operational constraints, not aggregate leaderboard rank. Source: `shared/diagrams/v4-slm-selection.dot`.*

## Evaluation rules that keep selection honest

- Freeze the evaluation set and record its version; do not tune on the test split.
- Report precision, recall, F1, exact/normalized match, evidence support, and abstention separately.
- Evaluate by document family, page quality, field criticality, language, and table complexity.
- Report p50/p95 latency, memory, batch size, hardware, and cost per document and per accepted field.
- Compare prompt-only, specialized model, teacher, and routed combinations under matched conditions.
- Verify licensing, redistribution, training-data rights, and model/API terms before a pilot.

## Local, hosted, and specialized model roles

Model choice is also a deployment-boundary decision. Compare roles under the same frozen benchmark rather than assuming one model should do everything:

| Role | Typical role in insurance document work | Principal constraints |
|---|---|---|
| Deterministic parser / rules | Field extraction, validation, routing, baseline for repeatable structure | Not generative; fails on unseen phrasing/layout; must preserve evidence coordinates |
| Small local instruction SLM | Evidence-bearing extraction, classification, candidate generation, abstention | Needs task contract/evaluation; label/weights license; quantization and memory fit |
| Document transformer / OCR-free model | Layout, table binding, page-image structure | Training/serving cost; evidence localization limits; model-family evaluation |
| Hosted teacher / reference model | Escalation, teacher supervision, quality/cost reference | Data residency/approval; no restricted-document default; provider retention terms |
| Fine-tuned adapter / distilled specialist | Stable domain behavior, schema compliance, evidence localization | Requires dataset/benchmark lineage, evaluation gates, registry and rollback |

A local open-weight model served through a local OpenAI-compatible endpoint is appropriate when data residency, latency, privacy, or cost requires it; a hosted model may be used only when the data-sharing decision explicitly permits the relevant content. Never default restricted documents to a hosted provider. Record the model family, revision, license, quantization, context limit, and serving profile, and keep teacher/reference outputs in a candidate/silver lane rather than treating them as gold.

For model internals—tokenization, Transformer blocks, attention, KV cache, quantization, pruning, distillation, LoRA/QLoRA/DoRA, and evaluation mechanics—use the standalone companion [**LLMs as a Rail Yard — Explained Visually**](../../../companions/llm-explained-visually/book.md). This volume focuses on selecting and operating those mechanisms inside a domain-adaptation lifecycle. Chapters 10, 14 and 18 cover dataset lineage, case-study evidence, and security boundaries for these roles.

## Verification and review

Run a selection review with:

1. a frozen 60+ document synthetic set and per-slice expectations;
2. all candidate models run on the same source versions and parser output;
3. an evidence audit for sample accepted fields;
4. cost/latency measurement on the target deployment type;
5. a written fallback rule for uncertainty and high-risk fields.

Expected outcome: a reproducible model card showing why each candidate passed or failed, with no dependency on an informal demo.

## Implementation notes: model-card and benchmark fixture

A model card should travel with the candidate and expose constraints that a demo hides:

```json
{
  "modelId": "document-transformer-candidate-3",
  "taskFamily": "policy-field-extraction",
  "inputs": ["text", "layout", "page-image"],
  "maxPages": 8,
  "languages": ["en"],
  "evidenceSpansSupported": true,
  "evaluationSet": "gold-2026-12-20",
  "slices": {"printed": 0.95, "table": 0.95, "scanned": 0.82, "conflict": 0.88},
  "runtime": {"precision": "int8", "p95LatencyMs": 1250, "peakMemoryGb": 6.8},
  "license": {"status": "verify-commercial-use", "redistribution": "verify"},
  "limitations": ["no handwriting evaluation", "context window 2048 tokens"]
}
```

Before running a benchmark, fix the parser version, input modifications, prompt/template, and max output tokens. Run each candidate twice with the same seed where supported; report variance across runs. A single run with a stochastic decoder can mis-rank models by a percentage point. Keep a small per-slice fixture table with expected values so a candidate that improves average score by hurting the scanned slice is visibly rejected. Add an explicit rule for ties: prefer lower memory/latency, simpler license, or existing approved family. Record all candidate cards, not only the winner, so a future data shift can justify revisiting a rejected model.

## Model families, routing tiers, and vendor context

The 2026 document-parsing survey provides a useful map for model choice: modular parsing pipelines combine specialized layout, OCR, table, formula and visual-element components, while unified vision-language models increasingly perform end-to-end or multi-stage parsing from page input [RES-DOCPARSING-SURVEY-2026]. No single family dominates every workload; the survey emphasizes robustness on complex layouts, reliability/hallucination concerns for VLMs and inference efficiency as open challenges. DocuSign's vendor architecture illustrates task-tier routing at production scale: smaller distilled models handle high-volume structured extraction while frontier models are reserved for judgment-intensive clause analysis and multi-document reasoning [RES-DOCUSIGN-SCALE-ARCH]. Octus adds a concrete evaluation lens: compare OCR/parser options on quality, speed and cost, and grade errors by severity rather than relying on character accuracy alone [RES-OCTUS-DOC-PIPELINE]. TDS's practical rule complements these examples: prefer the simplest architecture that works, use structure-first retrieval before embedding models, and invest in domain vocabulary before assuming a better embedding model will solve the problem [RES-TDS-DOC-INTEL].

## Deep dive: architecture comparison and benchmark methodology

Model selection should begin with a task decomposition, not a model shortlist. Decompose the workflow into capabilities—reading text, relating text to layout, normalizing values, deciding a field, routing uncertainty, generating explanations—and decide which capability each candidate must provide. Then test candidates on a frozen benchmark that mirrors the production distribution.

### Comparing model families

| Family | Typical inputs/outputs | Strengths | Limitations | Best-fit tasks |
|---|---|---|---|---|
| Token/sequence classifier | Tokens or text span -> labels/entities | Small, fast, cheap to serve; easy to quantify per token | Fixed label set; weak at variable field definitions; needs layout features separately | Document classification, fixed entity tagging on consistent templates |
| Small encoder-decoder / sequence-to-sequence | Text or structured prompt -> short structured string | Predictable output length, can be fine-tuned on narrow transforms | Less flexible instruction following; sensitive to schema formatting | Normalization, fixed-field extraction, form reconstruction |
| Decoder-only instruction SLM | Prompt + evidence -> JSON/text | Flexible field definitions, tool use, easy prompt iteration, can abstain | Higher latency/memory than tiny classifiers; schema errors; context limits | Variable field extraction, teacher-student distillation, routed hard cases |
| Layout-aware document model | Text + coordinates (+ image) -> labels or structured output | Uses geometry; strong for tables, forms, key-value pairs | Page/image preprocessing; coordinate contract; model size and license constraints | Table binding, form fields, multi-column policies |
| OCR-free vision-language document model | Page image -> structured text/JSON | Avoids brittle OCR pipeline for some layouts; handles visual elements | Less direct text/span traceability; higher latency; hallucination/scale trade-offs | Hard pages, low-quality scans, figure-heavy documents, candidate generation |
| Cascade / routed system | Fast model first, teacher or specialized parser on failures | Cost/latency control; can combine strengths | More moving parts; routing thresholds need calibration; audit complexity | Production architectures where most traffic is easy and a minority is hard |

Do not choose solely on the best overall benchmark score. A two-model cascade can beat a single larger model when 70–80% of traffic is simple and the remainder needs expensive reasoning. Conversely, a cascade adds two contracts to maintain and requires consistent routing metrics; it is not free.

### Benchmark protocol

A defensible benchmark has six parts:

1. **Frozen task definition.** Pin task version, ontology release, output schema, field list, selection rules and evidence requirements. Freeze the parser output used by all candidates; otherwise you are comparing parsers as much as models.
2. **Frozen evaluation set.** Use a held-out gold set with document-level and entity-level separation from training. Report its version and hash. Include negative cases, abstentions and conflicts, not only positive fields.
3. **Slice definition.** Predefine slices before running: document family, page type (native/scan/rotated), table complexity, field type, language, length and risk tier. Record slice counts so a small slice is not over-interpreted.
4. **Matched runtime.** Run all candidates with the same evidence, prompts where applicable, output schema, max output length and decoding settings. Measure latency on representative hardware with warm and cold caches noted.
5. **Complete metrics.** Report per-field and per-document precision/recall/F1, exact match, evidence support, abstention rate, invalid-output rate, calibration (if confidence is available), p50/p95 latency, memory, and cost per accepted field. Break down by slice.
6. **Decision rule written in advance.** For example: candidate passes only if it meets evidence-support ≥0.95 on high-impact fields, no slice falls below its baseline by more than two points, p95 latency ≤1.5s on target hardware, and license review is complete. Decide tie-breakers before seeing results.

Use confidence intervals or bootstrap resampling for small evaluation sets. A two-point difference on 50 documents is not a selection signal, and repeatedly evaluating many candidates on the same test set turns it into a validation set through selection bias. Keep a small final holdout that is evaluated only for the final candidate decision.

### Worked selection decision

Suppose the benchmark yields these illustrative results on 64 packets (320 field decisions):

| Candidate | Field F1 | Evidence support | Table slice | Scanned slice | p95 latency | Peak memory | License |
|---|---:|---:|---:|---:|---:|---:|---|
| Token classifier | 0.84 | 0.90 | 0.72 | 0.74 | 220 ms | 1.2 GB | internal only |
| Instruction SLM (4-bit) | 0.89 | 0.86 | 0.83 | 0.79 | 780 ms | 2.8 GB | commercial review |
| Layout document model | 0.92 | 0.95 | 0.95 | 0.82 | 1250 ms | 6.8 GB | commercial review |
| OCR-free model | 0.81 | 0.72 | 0.88 | 0.80 | 980 ms | 5.1 GB | commercial review |

The layout model has the highest field F1 and evidence support, but memory/latency exclude it from a CPU-only eight-GB deployment if batched concurrency is required. The decision is therefore not “pick the highest F1”; it is a constrained choice. Options include:

- **Quantize/distill the layout model** to fit memory and latency, then re-evaluate evidence support and table slices; quantization can shift errors on dense tables.
- **Use the instruction SLM as primary** and route table-heavy or low-evidence fields to the layout model or teacher; this meets the constraint while preserving a quality path for hard cases.
- **Keep the token classifier for clean templates** and route scanned/complex pages to a stronger model; only worthwhile if document classification is reliable and simple templates dominate volume.

A written decision record should make the trade-off explicit:

```yaml
decisionId: msel-2026-12-21-02
task: policy-field-extraction@2.1.0
selectedArchitecture: routed
primary: instruction-slm-small@4bit
hardSliceRoute:
  when: [table_complexity == high, low_ocr_confidence, evidence_support_fail]
  to: layout-document-model
fallbackPriority: [teacher, human_review]
rejected:
  - candidate: layout-document-model-as-primary
    reason: p95_latency_exceeds_budget_and_memory_limit_for_concurrency
  - candidate: token-classifier
    reason: cannot_accept_variable_field_definition
acceptance:
  highImpactEvidenceSupport: ">= 0.95"
  noSliceRegression: "> -0.02 vs baseline"
  license: "pending-legal-review"
evaluationSet: gold-2026-12-20
```

The license remains a gate, not a footnote. Model weights, training data, evaluation data, prompt text and generated outputs can each have separate terms. A candidate that cannot be used under the organisation's deployment and redistribution rules is not a candidate, regardless of benchmark score.

### Benchmark implementation pitfalls

- **Prompt mismatch:** giving one model few-shot examples and another zero-shot examples measures prompt engineering, not architecture. Freeze prompt templates and test prompt ablations as a separate experiment.
- **Parser confound:** reusing cached parser outputs across candidates is essential; re-parsing per candidate introduces hidden variation.
- **Output-token confound:** a model truncated at 256 tokens fails long JSON outputs while another gets 2,048; record max output length and truncation rate.
- **Slice leakage:** putting the same packet's endorsement pages in both train and test splits inflates scores. Splitting by packet/entity is part of benchmark construction.
- **Evidence shortcut:** a model may produce the right value but cite a page that only mentions the value elsewhere; validate passage-to-field alignment, not only quote existence.
- **Cost laundering:** averaging latency over fast pages hides slow high-risk pages. Report p95/p99 and by-slice latency; a system that is fast on easy traffic but slow on every hard case may violate service-level objectives.
- **Demo optimism:** comparing a fine-tuned candidate against an untuned baseline is not a model-family comparison. Always include the current production incumbent and a simple deterministic baseline where possible.

### Production fit checklist

Before pilot deployment, verify:

- deployment target: CPU/GPU, memory, batching, concurrency, cold-start time;
- license and data-processing terms reviewed for weights, training data and outputs;
- tokenizer/context limits tested on the longest real packets, including table serialization overhead;
- quantization/optimization evaluated on the same slices, not only average score;
- fallback path defined and measured (teacher latency/cost, review capacity);
- model version, parser version, prompt/template version and schema version pinned in every response;
- observability for route mix, abstention, evidence failures and latency by slice;
- a rollback candidate approved and deployable.

A selection decision is genuinely complete only when the team can reproduce the benchmark from pinned artifacts and explain why every rejected candidate failed a stated criterion. The next chapter shows how the strongest teacher model can generate supervision for a smaller student without turning teacher outputs into unquestioned truth.

## Common mistakes and trade-offs

- Comparing models on different prompts, parsers, or test sets.
- Letting a high aggregate F1 hide a collapsed evidence or table slice.
- Ignoring tokenizer/language mismatch or OCR-free evidence limitations.
- Choosing a model before defining routing and fallback, then discovering it cannot abstain.
- Assuming small means cheap: quantization, retries, teacher escalation, and review can change total cost.
- Ignoring license data or deployment constraints until after training.

## Exercises with expected outcomes

1. Build a synthetic benchmark table with per-slice metrics and decide whether any candidate meets all gates. **Expected:** a written accept/reject/route decision rather than a single score comparison.
2. Add evidence-support and latency constraints and re-evaluate the table. **Expected:** at least one high-accuracy candidate is rejected or routed to fallback.
3. Design a two-model router where the fast model handles printed fields and a second model handles scanned pages. **Expected:** routing rule, threshold, and evaluation slices are explicit.

## Summary

Model selection is an empirical, task-specific decision: decompose the task, freeze an evidence-bearing benchmark, evaluate per slice and constraint, and record fallback behavior. Specialized SLMs and document transformers can outperform large-gen model calls on cost/latency, but only when their accuracy, evidence fidelity, deployment, and licensing meet the task contract.

## References

- **[RES-DOCUSIGN-SLM]** DocuSign, "How a Small Model Learned to Do a Large Model's Job at DocuSign's Scale," vendor engineering case study, https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale (retrieved 2026-12-24; vendor-reported).
- **[RES-DONUT]** Kim et al., "OCR-free Document Understanding Transformer," https://arxiv.org/abs/2111.15664 (primary research/preprint; verify publication status).
- **[RES-LAYOUTLMV3]** Huang et al., "LayoutLMv3: Pre-training for Document AI with Unified Text and Image Masking," https://arxiv.org/abs/2204.08387 (primary research/preprint; verify publication status).
- **[RES-SLIMDOC]** SlimDoc, "SlimDoc: lightweight distillation of document transformer models," International Journal on Document Analysis and Recognition, https://link.springer.com/article/10.1007/s10032-025-00542-w (retrieved 2026-12-24; primary research).
- **[RES-DOCPARSING-SURVEY-2026]** Qintong Zhang et al., "Document Parsing Unveiled: Techniques, Challenges, and Prospects for Structured Data Extraction," arXiv:2410.21169v5, 2026, https://arxiv.org/html/2410.21169v5 (research survey/preprint).
- **[RES-DOCUSIGN-SCALE-ARCH]** DocuSign AI Team, "Architecting for Millions: How Docusign Processes Contracts at Scale," vendor engineering blog, 2026, https://www.docusign.com/blog/architecting-for-millions-how-docusign-processes-agreements-at-scale (vendor-reported).
- **[RES-OCTUS-DOC-PIPELINE]** Yihnew Eshetu and Jhonatan Acelas, "Inside the document extraction pipeline behind CreditAI," Octus engineering blog, Aug 2026, https://octus.com/resources/blog/inside-the-document-extraction-pipeline-behind-credit-ai/ (vendor-reported).
- **[RES-TDS-DOC-INTEL]** Angela Shi and Kezhan Shi, "Enterprise Document Intelligence: A Series on Building RAG Brick by Brick, from Minimal to Corpus scale," Towards Data Science, May 2026, https://towardsdatascience.com/document-intelligence-a-series-on-building-rag-brick-by-brick-from-minimal-to-corpus-scale/ (practitioner series; local snapshot reviewed).
