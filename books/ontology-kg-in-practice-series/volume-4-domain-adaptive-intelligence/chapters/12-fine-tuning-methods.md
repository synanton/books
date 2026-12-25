# Fine-Tuning Methods: Full, Adapter, LoRA, and QLoRA

## Learning objectives and prerequisites

After this chapter, you should be able to:

- choose between prompt-only, full fine-tuning, adapter methods, LoRA, and QLoRA based on measured constraints;
- configure a reproducible training run with pinned base model, dataset, seed, and hyperparameters;
- evaluate a fine-tuned model against a frozen baseline on field, evidence, latency, and cost slices;
- explain memory, quality, and operational trade-offs without treating training success as deployment success.

Prerequisites are Chapters 6–11 and basic ML training concepts (loss, optimizer, epoch, validation).


## Background and source context

**Why it matters.** When a prompt-only model sits consistently below the quality bar on a specific document slice, adapting model weights or adding a small trainable adapter may help. The decision is not automatic: fine-tuning brings training cost, versioning, evaluation, and deployment complexity. This chapter helps readers compare prompt-only, full fine-tuning, LoRA, and QLoRA using the same data and metrics before choosing an adaptation method.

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
