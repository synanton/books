# Fine-Tuning Methods: Full, Adapter, LoRA, and QLoRA

## Learning objectives and prerequisites

After this chapter, you should be able to:

- choose between prompt-only, full fine-tuning, adapter methods, LoRA, and QLoRA based on measured constraints;
- configure a reproducible training run with pinned base model, dataset, seed, and hyperparameters;
- evaluate a fine-tuned model against a frozen baseline on field, evidence, latency, and cost slices;
- explain memory, quality, and operational trade-offs without treating training success as deployment success.

Prerequisites are Chapters 6–11 and basic ML training concepts (loss, optimizer, epoch, validation).


## Background and source context

**Why it matters.** When a prompt-only model sits consistently below the quality bar on a specific document slice, adapting model weights or adding a small trainable adapter may help. The decision is not automatic: fine-tuning brings training cost, versioning, evaluation, and deployment complexity. This chapter helps readers compare prompt-only, full fine-tuning, LoRA, and QLoRA using the same data and metrics before choosing an adaptation method. For the underlying model mechanisms (attention, memory, quantization, and adapter mechanics), use the companion [**LLMs as a Rail Yard — Explained Visually**](../../../companions/llm-explained-visually/book.md); this chapter focuses on domain-adaptation decisions and evaluation gates.

**Where the ideas come from.** LoRA is a parameter-efficient fine-tuning method that adds trainable low-rank updates while keeping most base weights fixed [RES-LORA]. QLoRA combines quantized base-model storage with trainable adapters to reduce memory requirements during fine-tuning [RES-QLORA]. Libraries such as Hugging Face PEFT provide implementations of these adapter methods [DOC-HF-PEFT]. The chapter presents the conceptual mechanics and a reproducible experiment record; it does not claim that any method improves your task without local slice-based evaluation.

## Why method choice is an engineering decision

Full fine-tuning updates most base-model weights. Parameter-efficient fine-tuning (PEFT) trains a small number of additional or selected parameters. LoRA (Low-Rank Adaptation) adds trainable low-rank matrices to selected layers while keeping base weights frozen [RES-LORA]. QLoRA combines quantized base weights with LoRA adapters to reduce memory during fine-tuning [RES-QLORA]. The Hugging Face PEFT library provides common LoRA implementations, but API and configuration details must be checked against the pinned version [DOC-HF-PEFT].

For document extraction, compare against a prompt-only baseline first. If prompt-only fails on a specific slice, a narrow fine-tune may help; if the task is schema/evidence behavior, validators and prompt/contract changes may solve it more cheaply. Measure quality per field, evidence support, latency, memory, license, and update cost.

## Data trace: comparing prompt-only, LoRA, and QLoRA on synthetic packets

### Input

A frozen dataset and baseline results define the comparison. All runs use the same data version, split, and evaluation script:

```json
{
  "experimentId": "ft-2026-12-22-01",
  "task": "policy-field-extraction@2.1.0",
  "datasetVersion": "ds-2026-12-22",
  "split": {"train": "train", "validation": "dev", "test": "test", "leakageChecks": "pass"},
  "baseModel": {"family": "small-instruct", "revision": "abc123", "license": "verify-commercial-use"},
  "baseline": {"method": "prompt-only", "test": {"fieldF1": 0.84, "evidenceSupport": 0.82, "p95LatencyMs": 780, "costPerDoc": "0.012 USD"}},
  "runs": [
    {
      "runId": "run-lora-r16",
      "method": "LoRA",
      "config": {"rank": 16, "alpha": 32, "dropout": 0.05, "targetModules": ["query_proj", "value_proj"], "learningRate": 0.0002, "epochs": 3, "seed": 17},
      "precision": "bf16",
      "hardware": "1x small-gpu",
      "outputDir": "runs/run-lora-r16/"
    },
    {
      "runId": "run-qlora-r16",
      "method": "QLoRA",
      "config": {"rank": 16, "alpha": 32, "dropout": 0.05, "quantization": {"bits": 4, "type": "NF4", "doubleQuant": true}, "learningRate": 0.0002, "epochs": 3, "seed": 17},
      "precision": "bf16-compute/4bit-storage",
      "hardware": "1x small-gpu",
      "outputDir": "runs/run-qlora-r16/"
    }
  ]
}
```

### Intermediate

Training logs record loss, gradient norms, validation metrics per epoch, and memory; synthetic example logs:

```json
[
  {"runId": "run-lora-r16", "epoch": 1, "trainLoss": 0.84, "devFieldF1": 0.87, "devEvidenceSupport": 0.86, "peakMemoryGb": 4.6},
  {"runId": "run-lora-r16", "epoch": 2, "trainLoss": 0.62, "devFieldF1": 0.89, "devEvidenceSupport": 0.88, "peakMemoryGb": 4.6},
  {"runId": "run-lora-r16", "epoch": 3, "trainLoss": 0.51, "devFieldF1": 0.90, "devEvidenceSupport": 0.89, "peakMemoryGb": 4.6},
  {"runId": "run-qlora-r16", "epoch": 3, "trainLoss": 0.55, "devFieldF1": 0.885, "devEvidenceSupport": 0.875, "peakMemoryGb": 2.9}
]
```

The test report compares slices, not only overall F1. Synthetic example values:

```json
{
  "experimentId": "ft-2026-12-22-01",
  "testSet": "ds-2026-12-22/test/gold",
  "runs": [
    {"runId": "baseline-prompt-only", "fieldF1": 0.84, "evidenceSupport": 0.82, "tableSliceF1": 0.73, "scannedSliceF1": 0.74, "p95LatencyMs": 780, "memoryGb": 4.5, "costPerDoc": "0.012 USD"},
    {"runId": "run-lora-r16", "fieldF1": 0.90, "evidenceSupport": 0.89, "tableSliceF1": 0.86, "scannedSliceF1": 0.80, "p95LatencyMs": 790, "memoryGb": 4.8, "costPerDoc": "0.004 USD"},
    {"runId": "run-qlora-r16", "fieldF1": 0.885, "evidenceSupport": 0.875, "tableSliceF1": 0.84, "scannedSliceF1": 0.78, "p95LatencyMs": 810, "memoryGb": 3.1, "costPerDoc": "0.004 USD"}
  ],
  "regressions": [
    {"runId": "run-lora-r16", "slice": "handwritten-signature", "metric": "fieldF1", "baseline": 0.50, "candidate": 0.41, "note": "small slice; needs evaluation on real data"}
  ]
}
```

### Output

The output is a training experiment record and a recommendation, not an automatic production deployment:

```json
{
  "experimentId": "ft-2026-12-22-01",
  "recommendedCandidate": "run-lora-r16",
  "reason": "improves fieldF1 and table slice over baseline with acceptable memory; no material evidence-support regression",
  "conditions": [
    "verify license and redistribution terms",
    "evaluate on real gold outside synthetic set",
    "add handwritten-signature slice before production promotion",
    "run canary with routing fallback to baseline/teacher"
  ],
  "artifacts": {
    "adapter": "runs/run-lora-r16/adapter/",
    "tokenizer": "base-tokenizer-revision",
    "configDigest": "sha256:4c91...",
    "trainingLog": "runs/run-lora-r16/metrics.jsonl",
    "datasetLineage": "ds-2026-12-22",
    "baseModelRevision": "abc123",
    "seed": 17
  },
  "status": "CANDIDATE_NOT_RELEASED"
}
```

![Figure 12.1 — Training and evaluation gate for fine-tuned candidates](../../shared/diagrams/build/v4-training-distillation.svg)

*Figure 12.1. Training, evaluation, and promotion are separate stages; a lower loss is not a release decision. Source: `shared/diagrams/v4-training-distillation.dot`.*

## Choosing a method in practice

| Situation | Candidate method | Caution |
|---|---|---|
| Strong prompt baseline, limited budget | Prompt/contract change before training | Prevent data leakage into prompt tuning |
| Need format/field behavior changes with modest data | LoRA/PEFT | Evaluate evidence and slice regressions |
| GPU memory is the bottleneck | QLoRA with quantized base weights | Quantization can change latency/accuracy; pin runtime |
| Broad capability change, abundant high-quality data | Full fine-tuning | Cost, catastrophic forgetting, license/ops burden |
| Need teacher compression | Distillation (Chapter 13) | Teacher quality and licensing constraints |

Always compare against the same baseline and test set. Record the base model revision, tokenizer, adapter target modules, rank/alpha/dropout, quantization, seed, batch size, learning rate, epochs, hardware, and exact dataset version. A training run without these is not reproducible.

## Verification and review

- Check data leakage and split integrity before training.
- Publish per-slice test metrics and evidence-support audit.
- Compare memory/latency/cost on target hardware and inference stack.
- Review license/terms for base model, tokenizer, dataset, and adapters.
- Require a rollback path to the previous model or prompt-only baseline.
- Check that validation performance used for checkpoint selection is not reused as test evidence.

## Implementation notes: training dataformat and reproducibility

Store supervised training examples in an explicit, schema-validated format. For extraction, one example can contain the evidence segments, target fields, and version pins; masks identify which tokens/fields carry loss:

```json
{
  "exampleId": "train-00421",
  "documentId": "doc-00421",
  "inputSegments": ["seg-p1", "seg-p2", "seg-p3"],
  "expected": [
    {"field": "policyNumber", "value": "PL-2048", "status": "FOUND"},
    {"field": "effectivePeriod", "value": {"start": "2026-01-01", "end": "2026-12-31"}, "status": "FOUND"},
    {"field": "floodExclusion", "value": null, "status": "AMBIGUOUS"}
  ],
  "supervision": {"policyNumber": "GOLD", "effectivePeriod": "GOLD", "floodExclusion": "GOLD"},
  "versions": {"task": "2.1.0", "ontology": "insurance-core:2026-04", "dataset": "ds-2026-12-22"}
}
```

Training script must verify schema and version pins before launching. Log exact package versions, CUDA/driver or CPU details, batch size, gradient accumulation, learning rate schedule, warmup, sequence length, and random seeds. For LoRA/QLoRA, log target modules and whether adapters were merged for evaluation; unmerged vs merged evaluation can differ. Compare validation checkpoints before selecting; do not select using test set. A minimal reproducibility test trains for a few steps on a tiny fixed batch and verifies identical loss under the same seed/environment; larger differences indicate nondeterminism or a config drift.

## Production training loops and platform context

DocuSign reports that its production extraction models had reached a seventh generation and that it used platform-partner tooling (Microsoft Azure Foundry for OpenAI-model fine-tuning and work with Google Gemini) for parts of the training process [RES-DOCUSIGN-SLM]. It also describes moving from teacher per-type specialized prompts to a student trained with a unified multi-entity extraction prompt, trading depth of per-call instruction for fewer calls and tokens [RES-DOCUSIGN-SLM]. These vendor details illustrate two practical points. First, model versions and training infrastructure evolve continuously; the registry must record generation, base revision, adapter/training configuration and evaluation. Second, fewer calls at inference can matter as much as training loss: evaluation should include inference throughput, latency and token budget. The vendor also notes reinforcement fine-tuning with newer reasoning models as a current focus; this is a reported direction to watch, not an assumed capability or a replacement for the frozen-gold evaluation gate.

## Engineering methodology: configuring, estimating and debugging fine-tuning

Fine-tuning succeeds when data preparation, tokenization, memory planning and evaluation are designed together. Most failed runs are not mysterious optimizer failures; they are mismatched chat templates, truncated targets, leaked evaluation examples, unmasked prompt tokens, or a model that fits the training set while losing evidence fidelity.

### Preparing supervised examples

Each training example is a self-contained sequence with an input and a supervised target. For extraction, the cleanest format is usually a rendered task prompt followed by the strict JSON candidate output, with loss computed only on the target tokens:

```text
[system/instruction tokens]          mask = 0 (not trained)
[evidence + task contract tokens]    mask = 0 (not trained)
[assistant output JSON tokens]       mask = 1 (trained)
[EOS token]                          mask = 1
```

Three preparation rules prevent subtle training bugs:

1. **Use the exact inference chat template.** If inference wraps system/user messages in special tokens, training must use the same tokenizer template and special-token IDs. A mismatch can make the adapter learn a format that inference never sends.
2. **Mask prompt tokens.** Computing loss on the prompt teaches the model to generate the source document and contract, diluting target learning and inflating loss. Masking leaves gradient signal on value/status/evidence JSON. If the target is long structured JSON, consider training per-field or per-segment examples rather than one huge document completion.
3. **Measure truncation, not just sequence length.** Record token length percentiles before training. If the 95th percentile exceeds `max_seq_length`, either increase the limit (with a memory check) or construct examples whose evidence and target both fit. Silently truncating the assistant JSON produces truncated labels and teaches malformed output.

Store tokenized examples with their source `exampleId`, prompt/template version, tokenizer revision, truncation flag and label-origin metadata. A deterministic tokenization hash lets training runs prove they consumed the exact dataset snapshot and template.

### Memory planning and method choice

Approximate GPU memory before running jobs so configuration choices are informed:

```text
base weights (storage)       ≈ parameters × bytes per stored parameter
adapter/trainable weights    ≈ tiny fraction of base weights for rank r
optimizer/gradients          ≈ trainable parameters × optimizer bytes
activations                  ≈ batch × sequence × hidden × layers × factor
runtime/cache/fragmentation  ≈ reserve 10–25%
```

Typical storage numbers for illustration:

| Setup | Approx base-weight storage per 1B params | Trainable state | When appropriate |
|---|---:|---|---|
| Full fine-tune (bf16/fp16 + Adam) | ~2 bytes weights + several bytes optimizer/gradients (often ~16+ bytes/param total) | Most parameters | Large memory budget; broad behaviour change; plenty of data |
| LoRA (bf16 base) | ~2 bytes + small adapter state | Adapter weights + optimizer | Memory allows base model in bf16; need strong quality/fast iteration |
| QLoRA (4-bit base + LoRA) | ~0.5 bytes + small adapter state | Adapter weights + optimizer | Tight GPU memory; frozen base acceptable; validate quantization impact on slices |
| Prompt/task change | No weight training | None | Schema/instruction fixes solve the failure cheaper |

The table is an order-of-magnitude aid, not a substitute for profiling. Activation memory depends heavily on sequence length, batch size, gradient checkpointing and kernel implementation. A 4-bit QLoRA run may fit memory yet run slower per step than a smaller bf16 LoRA job; compare wall-clock and cost per finished experiment, not only peak memory.

### A reproducible LoRA configuration

Configuration should be a versioned artifact with explicit values, not hidden defaults:

```yaml
# training-config.yaml (illustrative)
runId: run-lora-r16-2026-12-22
method: lora
baseModel:
  name: small-instruct-2
  revision: abc123
  tokenizerRevision: tok-456
dataset:
  version: ds-2026-12-22
  manifestHash: sha256:...
  trainSplit: train
  validationSplit: dev
  maxSeqLength: 2048
adapter:
  rank: 16
  alpha: 32
  dropout: 0.05
  targetModules: [query_proj, value_proj]
  bias: none
training:
  epochs: 3
  learningRate: 0.0002
  warmupRatio: 0.03
  scheduler: cosine
  batchSizePerDevice: 2
  gradientAccumulationSteps: 8
  effectiveBatchSize: 16
  optimizer: adamw
  weightDecay: 0.01
  maxGradNorm: 1.0
  seed: 17
  precision: bf16
evaluation:
  evalSlices: [printed-text, scanned, table-page-break, high-risk]
  baselineRun: baseline-prompt-only
  gatePolicy: volume4-release-gates@1.0.0
```

Effective batch size is `batchSizePerDevice × devices × gradientAccumulationSteps`; record all three components so a later reproduction does not guess. LoRA rank and alpha are not independent magic constants—`alpha/rank` scales the adapter update, so changing either changes effective learning dynamics. Start with a small rank and validate whether additional capacity improves the dev slice; if train loss drops while dev stops improving, prefer more/better data or regularization before increasing rank blindly.

A generic training-step contract (framework-specific APIs vary) shows what must be logged:

```python
def training_step(model, batch, optimizer, loss_fn):
    # batch contains input_ids, attention_mask, labels with prompt tokens masked to -100
    outputs = model(
        input_ids=batch["input_ids"],
        attention_mask=batch["attention_mask"],
        labels=batch["labels"],
    )
    loss = outputs.loss
    loss.backward()
    grad_norm = clip_grad_norm_(model.parameters(), 1.0)
    optimizer.step()
    optimizer.zero_grad(set_to_none=True)
    return {"loss": float(loss.detach()), "grad_norm": float(grad_norm)}
```

Every run should log: dataset/manifest hash, tokenizer hash, rendered prompt/template hash, trainable parameter count, peak memory, tokens/sec, step time, loss/grad norm, validation predictions (or hashes), seed, hardware, package versions and checkpoint hashes. Without these, a promising run cannot be reproduced or compared.

### Hyperparameter and troubleshooting guide

| Symptom | Likely causes | Checks and recovery |
|---|---|---|
| Loss stays high / outputs malformed | Prompt tokens not masked; wrong chat template; learning rate too low/high; truncated targets | Inspect decoded training examples; test forward pass on a known example; verify labels align; try lr sweep |
| Train loss falls, dev plateaus or rises | Overfitting small data; rank/LR too high; duplicate/leaked examples | Increase regularization/dropout, lower LR/epochs, audit dedup/splits, add diverse gold/targeted silver |
| Good clean text, worse scanned slice | Training distribution skew; OCR artifacts underrepresented | Add slice-balanced data or synthetic perturbations; keep baseline fallback for weak slices |
| Output loses evidence fields | Target schema inconsistent; evidence fields masked/omitted; model too small | Audit target examples; train field/evidence jointly; add schema-valid negatives; compare larger model/routing |
| OOM at training start | Sequence/batch too large; full precision/optimizer state; long examples | Report length percentiles; reduce batch and increase grad accumulation; try QLoRA/checkpointing; cap sequence |
| Adapter has no effect at inference | Adapter not loaded or merged incorrectly; target modules mismatch; base revision changed | Load adapter with base revision; inspect active adapters; run a known-output smoke test |
| Eval improves but production drops | Template/parser mismatch; evaluation leakage; distribution shift | Compare inference prompt/parser version to training; rerun leakage audit; evaluate on fresh time-based slice |
| Nondeterministic comparisons | Missing seeds, variable truncation, unbalanced batches, library differences | Pin seeds/data order/hardware/software; run repeated seeds and report variance |

Debug in this order: decode a handful of training inputs/targets and verify masks; run loss-only evaluation on one batch before optimization; overfit a tiny 8–16 example set to confirm the pipeline can learn; then scale to the full training set. This catches data/template bugs much faster than tuning learning rates.

### Model choice and production handoff

Compare full fine-tuning, LoRA and QLoRA against the same prompt-only baseline and the same frozen gold set. Choose the simplest method that passes gates:

- If prompt/contract/retrieval fixes close most of the gap, do not train.
- If the gap is on a stable representable task and memory permits, LoRA is a practical default; evaluate whether rank/target modules cover the needed layers.
- Use QLoRA when memory is the binding constraint; verify quantization does not degrade high-impact fields, tables or evidence citations.
- Use full fine-tuning only when adapters are insufficient and data/compute justify the added operational cost and risk of forgetting.

Treat training success as a **candidate**: save adapter/tokenizer/config/lineage, evaluate on frozen slices, and pass the candidate through the registry, approval, canary and rollback process in Chapter 15 before production traffic. Keep the prompt-only baseline and previous production model available as rollback and routing fallbacks.

### Worked memory and cost planning

Consider a 1.5-billion-parameter instruction model and a single GPU with 16 GB memory. The rough planning table is:

| Method | Base weights | Optimizer/trainable state | Likely constraint | Practical implication |
|---|---:|---|---|---|
| Full fine-tune | ~3 GB bf16 | Large: gradients + Adam states for most params | Often exceeds 16 GB with activations | Needs a larger GPU or sharding; rarely justified for a narrow extraction task |
| LoRA bf16 | ~3 GB + small adapter | Adapter gradients/optimizer are tiny relative to base | Activation memory for batch × sequence | Usually comfortable; tune sequence/batch and rank |
| QLoRA 4-bit | ~0.75 GB + adapter | Small adapter state; higher dequant overhead | Speed, kernel support, quantization effects | Fits tight memory; measure latency and slice quality |
| Prompt-only | No training weights | None | Prompt/token limits | Cheapest baseline; always evaluate first |

These numbers are approximate order-of-magnitude estimates; activation memory can be several gigabytes for long sequences and must be profiled. The decision matrix is therefore:

1. If prompt/contract changes pass frozen gates, do not train.
2. If a narrow task needs weight updates and bf16 base plus adapter fits, start with LoRA.
3. If memory blocks bf16 and the target hardware supports it, try QLoRA and compare against LoRA on the same slices.
4. Use full fine-tuning only when adapters demonstrably cannot represent the behaviour and the team can support the memory, compute and catastrophic-forgetting checks.

A worked estimate for LoRA adapters is equally useful. For a linear layer with input dimension `d_in` and output dimension `d_out`, a rank-`r` adapter adds roughly `r*(d_in + d_out)` parameters per targeted matrix (ignoring bias). Targeting query/value projections in a 24-layer Transformer with `d=2048` and rank 16 therefore adds a few million trainable parameters—large enough to learn a task, tiny compared with the 1.5B base. This explains why adapter runs are cheaper to store and iterate on, but it does not guarantee they learn complex table semantics; evaluate on the frozen table slice. Include actual parameter counts in the run record, because `targetModules`, rank and architecture determine the true total.

### Minimal training-run manifest

Keep a compact immutable manifest beside every checkpoint so a later reviewer can reproduce the comparison:

```json
{
  "runId": "run-lora-r16",
  "status": "candidate",
  "baseModel": {"name": "small-instruct-2", "revision": "abc123"},
  "tokenizerRevision": "tok-456",
  "dataset": {"version": "ds-2026-12-22", "manifestHash": "sha256:..."},
  "promptTemplate": {"id": "extract-policy-fields", "version": "3.1.0", "hash": "sha256:..."},
  "method": {"name": "LoRA", "rank": 16, "alpha": 32, "targetModules": ["query_proj", "value_proj"]},
  "training": {"epochs": 3, "learningRate": 0.0002, "effectiveBatchSize": 16, "seed": 17, "precision": "bf16"},
  "trainableParameters": 4194304,
  "hardware": {"device": "gpu-type", "peakMemoryGb": 4.8},
  "artifacts": {"checkpoint": "sha256:...", "config": "sha256:...", "metrics": "sha256:..."},
  "evaluation": {"reportId": "eval-report-2026-12-24-01", "gatePolicy": "volume4-release-gates@1.0.0"},
  "baselineRun": "baseline-prompt-only"
}
```

This manifest is consumed by the registry in Chapter 15; without it, a candidate cannot be promoted or rolled back reliably.

### Implementation checklist

Before starting a training run, confirm: the prompt-only baseline is frozen and reproducible; the dataset manifest, group splits and label-origin counts are pinned; chat templates and special tokens match inference; prompt tokens are masked and truncation rate is measured; sequence length and batch/accumulation settings fit the measured memory budget; LoRA/QLoRA target modules, rank, alpha and dropout are recorded; evaluation includes grounded F1, evidence support, latency and high-risk slices; checkpoints, configs and logs are hashed; and a rollback candidate exists. After training, inspect a sample of predictions in the exact serving format and have a second reviewer verify that validation gains are not caused by formatting, leakage or slice imbalance. A candidate that cannot explain its failure modes through logs and fixtures is not ready for registry promotion. Keep the training manifest and evaluation report together in the registry so this evidence travels with the artifact. Track throughput and GPU utilization alongside loss so slow kernels, data-loading stalls or inefficient packing are diagnosed as engineering issues rather than hidden in longer experiment runtimes.

## Common mistakes and trade-offs

- Fine-tuning when a schema/validator or prompt change would solve the issue.
- Reporting only training loss or overall F1; hiding evidence and slice regressions.
- Forgetting to freeze/pin base model and tokenizer versions.
- Using a quantized runtime during evaluation that differs from production.
- Mixing synthetic train data into test evaluation.
- Ignoring license restrictions for base weights or training data.
- Treating "training completed" as "model improved".

## Exercises with expected outcomes

1. Write a reproducible training config for a LoRA run including dataset version, base revision, rank/alpha, seed, epochs, and hardware. **Expected:** another engineer can rerun the same experiment and obtain comparable logs.
2. Create a comparison table with baseline, LoRA, and QLoRA results across overall and two slices. **Expected:** recommendation names a candidate and states at least one condition/regression.
3. Add a QLoRA memory constraint and recompute candidate selection. **Expected:** note explicitly trades accuracy for memory with evidence.

## Summary

Fine-tuning is one intervention among several. Compare prompt-only, LoRA/PEFT, QLoRA, full fine-tuning, and distillation under matched data and evaluation conditions. Record every artifact and hyperparameter, evaluate evidence and slices, and treat a candidate model as an unapproved artifact until registry, canary, and governance gates pass.

## References

- **[DOC-HF-PEFT]** Hugging Face, "PEFT LoRA documentation," https://huggingface.co/docs/peft/package_reference/lora (project documentation; verify current APIs).
- **[RES-LORA]** Hu et al., "LoRA: Low-Rank Adaptation of Large Language Models," https://arxiv.org/abs/2106.09685 (primary research).
- **[RES-QLORA]** Dettmers et al., "QLoRA: Efficient Finetuning of Quantized LLMs," https://arxiv.org/abs/2305.14314 (primary research).
- **[RES-DOCUSIGN-SLM]** DocuSign AI Team, "How a Small Model Learned to Do a Large Model's Job at Docusign's Scale," vendor engineering blog, 2026, https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale (vendor-reported).
