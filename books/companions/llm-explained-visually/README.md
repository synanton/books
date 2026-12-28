# LLMs as a Rail Yard — Explained Visually: manuscript and build notes

**LLMs as a Rail Yard — Explained Visually** — subtitled *From Tokens to Specialized Small Language Models* — is a technical learning book that explains Transformer architecture and SLM engineering through a continuous railway sorting-yard analogy. It is a standalone companion to the four-volume *Ontology and Knowledge Graph Engineering in Practice* series.

## Contents

- `book.md` — complete English-language manuscript (preserved from the source edition; only repository path literals updated during migration).
- `metadata.yaml` — publication metadata aligned with the series author/preface (source migration metadata/provenance remains recorded in `PROVENANCE.json`).
- `editorial-contract.md` — companion ownership, inherited series evidence/source rules, versioning, and change control.
- `PROVENANCE.json` — source revision/blob hashes, chapter/figure/reference inventories, path-rewrite record, and experiment inventory.
- `assets/diagrams/` — Graphviz sources (`.dot`) and generated SVG diagrams (`.svg`) used by the manuscript.
- `experiments/` — recorded tokenizer-comparison and GPT-2 attention-head experiments, corpus, scripts, and results; see [`experiments/README.md`](experiments/README.md).

## Scope

The book covers tokenizer construction and evaluation, multimodal tokenization (image patches, audio representations, video sampling, and unified multimodal sequences), omni-model examples, embeddings, positional information, Transformer blocks, QKV, Self-Attention, MHA, causal masking, KV Cache, MQA/GQA, FlashAttention, PagedAttention, FFN, residual connections, normalization, quantization, pruning, knowledge distillation, LoRA/QLoRA, how attention-head specialization develops during training, experimental detection and measurement, domain adaptation, and SLM evaluation/deployment.

The railway analogy is explicitly distinguished from the underlying tensor operations. Examples and equations are educational; architecture-specific details must be checked against the selected model implementation.

## Relationship to the series

- **Volume I** owns semantic standards, knowledge representation, validation, and graph construction; this companion explains the underlying LLM/attention mechanisms.
- **Volume II** owns Synanton authority boundaries and application lifecycle; this companion is the model/memory reference for specialized models and parallel strategies.
- **Volume III** owns enterprise context, products, authorization, and governed actions; this companion provides AI/model background.
- **Volume IV** owns domain-adaptation decisions, experiments, and model lifecycle controls; this companion supplies tokenization, architecture, adaptation, quantization/pruning, distillation, and evaluation fundamentals.

See [`editorial-contract.md`](editorial-contract.md) for the full ownership matrix and inherited evidence/source rules.

## Build

From the repository root in `synanton/books`:

```bash
python3 publishers/build_books.py
```

The shared publisher build validates this companion’s chapter/figure structure, Graphviz diagrams, Markdown/HTML/EPUB/PDF rendering, local references, and series links; it writes the companion to `dist/llm-explained-visually.*` and includes it in `dist/build-report.json`, `dist/BUILD.md`, and release publication manifests. Generated files are not committed as source.

The companion inherits the series rendering toolchain (Pandoc, XeLaTeX, Graphviz, Poppler). To regenerate SVG diagrams directly from their Graphviz sources:

```bash
for f in books/companions/llm-explained-visually/assets/diagrams/*.dot; do
  dot -Tsvg "$f" -o "${f%.dot}.svg"
done
```

## Experiments

The reproduction instructions, dependencies, corpus, and recorded results for the experiments referenced in Chapters 2 and 16 are in [`experiments/README.md`](experiments/README.md). Each results file records exact model/tokenizer revisions, package versions, seeds, corpus checksums, metric definitions, and confidence intervals. The tokenizer experiment runs in seconds; the GPT-2 attention-head experiment runs on CPU in minutes and downloads the public GPT-2 checkpoint on first run; the separate multimodal representation-budget exercise is a deterministic parameterized calculation.

These are **recorded results** preserved as technical provenance, not claims that the book build reproduces the experiments. Reruns must record a new environment/result without silently replacing the source records; see the editorial contract and provenance JSON.

## Status

- Manuscript: revised technical edition 0.5, English; 21 chapters across five parts, with two reproducible experiments and a separate multimodal representation-budget exercise.
- Language: English.
- Diagrams: sixteen SVG figures with Graphviz sources (tokenizer, multimodal, architecture, memory, specialization, and document-pipeline diagrams).
- Technical review, reader validation, and copy-editing of the revised edition: pending.
- Source history: migrated from `synanton/ontony` branch `book/llm-explained-visually` at the revision recorded in `PROVENANCE.json`; migration dispositions are recorded in [`../../migration/llm-explained-visually-migration-log.md`](../../migration/llm-explained-visually-migration-log.md).
