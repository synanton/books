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
