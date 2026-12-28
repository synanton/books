# Companion Migration Log: LLMs as a Rail Yard — Explained Visually

**Source repository:** `synanton/ontony`  
**Source branch:** `book/llm-explained-visually` (`origin/book/llm-explained-visually`)  
**Source revision:** `e0e83197c6e4b021e7d43584d152d813fb4c1b4d` — *Clarify multimodal architecture and attention pathways*  
**Source path:** `docs/books/llm-explained-visually/`  
**Canonical target:** `books/companions/llm-explained-visually/`  
**Source book blob SHA-256:** `55d692b6513c4dce2296fa967361e35773c75adcb287fbf0996ad450ef6eb755`  
**Machine-readable provenance:** [`../companions/llm-explained-visually/PROVENANCE.json`](../companions/llm-explained-visually/PROVENANCE.json)  
**Editorial contract:** [`../companions/llm-explained-visually/editorial-contract.md`](../companions/llm-explained-visually/editorial-contract.md)

This is an integration and publication-ownership migration, not a rewrite of the manuscript. The source is preserved as an independent companion under the books repository; technical claims, equations, figures, captions, citations, appendices, and chapter history are preserved except for repository path literals needed at the canonical location.

## Disposition summary

| Source artifact | Disposition | Canonical target / notes |
|---|---|---|
| `book.md` (21 chapters, 5 parts, glossary/further reading, conclusion) | **MIGRATED** | `books/companions/llm-explained-visually/book.md`; only `docs/books/llm-explained-visually/` path literals rewritten to `books/companions/llm-explained-visually/`. |
| `metadata.yaml` | **MIGRATED UNCHANGED** | Preserved title, subtitle, author, date, lang, rights, publisher, description, keywords. |
| `README.md` | **REWRITTEN** | Updated canonical location/build/experiment/editorial-contract links while preserving scope/status/experiment boundary content. |
| `assets/diagrams/*.dot` and `*.svg` (16 pairs) | **MIGRATED UNCHANGED** | Preserved Graphviz sources and committed SVG figures; build validates source/SVG sync and Markdown/HTML/EPUB/PDF rendering. |
| `experiments/` scripts, corpus, requirements, README, recorded result JSON | **MIGRATED** | Preserved complete experiment provenance; scripts/README path literals updated to canonical location; recorded result JSON files kept unchanged (including historical command/manifest path literals). |
| New `editorial-contract.md` | **NEW** | Defines independent companion ownership plus inherited series evidence/source/implementation-status rules and change control. |
| New `PROVENANCE.json` | **NEW** | Machine-readable source revision, file hashes, chapter/figure/reference inventories, path rewrites, and experiment inventory. |
| Internal product material / non-companion books | **EXCLUDED** | No Ontony IKI product blueprint, ontology field-guide manuscript, internal positioning, or roadmap copied into the companion. |

## Chapter inventory (21 chapters, 5 parts)

| # | Title | Source line |
|---:|---|---:|
| 1 | The Rail Yard as a Model of an LLM Transformer | 38 |
| 2 | How Tokens Are Created: From Text to Vocabulary | 73 |
| 3 | Embeddings and Positional Information | 351 |
| 4 | One Transformer Block: The Route Through the Yard | 394 |
| 5 | Attention: How Railcars Find Each Other | 424 |
| 6 | QKV and Multi-Head Attention | 481 |
| 7 | Causal Masking and One-Token-at-a-Time Generation | 515 |
| 8 | KV Cache, MQA and GQA | 558 |
| 9 | FlashAttention, PagedAttention and Memory Management | 638 |
| 10 | FFN, Residual Connections and LayerNorm | 669 |
| 11 | Measuring Computational Cost | 725 |
| 12 | Quantization and Pruning | 765 |
| 13 | Knowledge Distillation | 824 |
| 14 | Fine-Tuning, LoRA and QLoRA | 882 |
| 15 | How Attention Heads Develop Specialization | 924 |
| 16 | Detecting and Measuring Head Specialization | 1059 |
| 17 | Domain Adaptation and SLM Design | 1142 |
| 18 | Full Document Processing Cycle: The Whole Yard | 1185 |
| 19 | Quality Evaluation, Risks and Reproducibility | 1224 |
| 20 | Architecture Practicum: Choose and Train an SLM | 1283 |
| 21 | Glossary and Further Reading | 1363 |

The five-part structure, conclusions, glossary, primary-source list, and figure placements are preserved from the source.

## Figure inventory (16 figures)

| Figure ID | Caption (preserved) | Dot source / SVG |
|---|---|---|
| `fig-bpe-vocab` | BPE vocabulary construction: frequent adjacent units are merged iteratively | `assets/diagrams/bpe-vocab.{dot,svg}` |
| `fig-token-to-embedding` | Text-to-embedding pipeline: text becomes tokens, token IDs, and embedding vectors | `assets/diagrams/token-to-embedding.{dot,svg}` |
| `fig-tokenization-across-domains` | Tokenization across domains: English words, compounds, identifiers, numbers, and OCR noise fragment differently | `assets/diagrams/tokenization-across-domains.{dot,svg}` |
| `fig-tokenizer-efficiency` | Tokenizer efficiency comparison: the same excerpt can produce different sequence lengths under different tokenizers | `assets/diagrams/tokenizer-efficiency.{dot,svg}` |
| `fig-modalities-representations` | From modalities to model representations: text, image, audio, and video are encoded and projected into a shared representation space | `assets/diagrams/modalities-to-representations.{dot,svg}` |
| `fig-image-patches` | Image patches and visual embeddings: patches are flattened, projected, and added to the visual token sequence | `assets/diagrams/image-patches.{dot,svg}` |
| `fig-interleaved-multimodal` | Interleaved multimodal sequence: text tokens mixed with image/audio markers and non-text representation blocks | `assets/diagrams/interleaved-multimodal.{dot,svg}` |
| `fig-transformer-block` | Decoder-only Transformer block: attention, normalization, feed-forward network, and residual paths | `assets/diagrams/transformer-block.{dot,svg}` |
| `fig-attention-qkv` | Paths from token representations through the Q, K, and V projections to scaled dot-product attention | `assets/diagrams/attention-qkv.{dot,svg}` |
| `fig-kv-cache` | KV Cache growth during prefill and autoregressive decode steps | `assets/diagrams/kv-cache.{dot,svg}` |
| `fig-mha-mqa-gqa` | Attention-head sharing in MHA, GQA, and MQA | `assets/diagrams/mha-mqa-gqa.{dot,svg}` |
| `fig-initially-uncommitted-heads` | Initially uncommitted heads: projection matrices start with random weights and no predefined semantic roles | `assets/diagrams/initially-uncommitted-heads.{dot,svg}` |
| `fig-specialization-learning` | Specialization through learning: training examples, forward pass, prediction error, gradients, and updated attention patterns | `assets/diagrams/specialization-learning.{dot,svg}` |
| `fig-emergent-attention-patterns` | Emergent attention patterns: a sentence with illustrative local, syntactic, negation, and semantic attention links | `assets/diagrams/emergent-attention-patterns.{dot,svg}` |
| `fig-heads-cooperation` | Cooperation between heads: head outputs are concatenated, projected through W_O, and added to the residual stream | `assets/diagrams/heads-cooperation.{dot,svg}` |
| `fig-document-pipeline` | Document processing pipeline from ingestion through parsing, chunking, retrieval, SLM inference, validation, and the human/policy gate | `assets/diagrams/document-pipeline.{dot,svg}` |

## Reference inventory

The source reference section is preserved unchanged:

- **28 recommended primary sources** (Vaswani 2017 through Gemini 1.5 2024), covering Transformer attention, MQA/GQA, FlashAttention/PagedAttention, distillation, LoRA/QLoRA, quantization/pruning, tokenizer methods, induction heads/circuit analysis, and image/multimodal models.
- **6 useful documentation references** (The Illustrated Transformer; Hugging Face Tokenizers, Transformers, PEFT, bitsandbytes; vLLM).

Full citation/URL arrays are recorded in `PROVENANCE.json` under `reference_inventory`. No citation was silently added, removed, or updated during migration; technical claims remain literature-reported unless explicitly tied to the recorded experiments or deterministic exercise.

## Experiment provenance and claim boundary

| Experiment | Files | Status in migration |
|---|---|---|
| Tokenizer comparison (Ch2.9) | `experiments/run_tokenizer_experiment.py`, `experiments/corpus/`, `experiments/tokenizer_experiment_results.json` | **Recorded result**; not rerun by publisher build; pinned revisions/packages/seeds/checksums preserved. |
| GPT-2 attention-head probes (Ch16.3) | `experiments/run_attention_head_experiment.py`, `experiments/attention_head_experiment_results.json` | **Recorded result**; not rerun by publisher build; ablation/patching limitations preserved. |
| Multimodal representation-budget exercise | `experiments/run_multimodal_token_budget.py`, `experiments/multimodal_token_budget_results.json` | **Deterministic parameterized calculation**, explicitly separate from the text-tokenizer benchmark. |

The book build does not execute the experiments or claim reproduction. The editorial contract requires future reruns to record new environment/result artifacts without silently replacing these source records or updating model/library versions.

## Path rewrite record

Only repository path literals were updated in `book.md`, `experiments/README.md`, and the tokenizer/attention experiment scripts:

```text
docs/books/llm-explained-visually/  →  books/companions/llm-explained-visually/
```

Recorded result JSON files (`tokenizer_experiment_results.json`, `attention_head_experiment_results.json`, `multimodal_token_budget_results.json`) retain original historical command/manifest path literals (where present) as provenance; this is recorded in `PROVENANCE.json`. No equations, technical claims, model/library versions, figure captions, citations, or appendices were changed.

## Post-migration editorial update

After migration, the companion preface/author attribution was aligned with Volumes I–IV: `book.md` now opens with an `About This Companion` preface block (author **Andrei Minin**, contact, series, companion-to-Volumes-I–IV, technical-draft status, edition, build date), and `metadata.yaml` records the series author/contact/rights and publisher. The technical body from `# Part I` onward, figures, equations, references, appendices, and recorded experiment artifacts remain unchanged (source technical-body SHA-256 `77442d81fedf6330b7c919d0db1be40d4c269207d23b33d4534f4bd7047b4098` recorded in `PROVENANCE.json`). Source hashes remain preserved for provenance.

## Series ownership and duplication boundary

| Topic | Authoritative home |
|---|---|
| Tokenization, embeddings, Transformer blocks, attention/QKV, KV cache, MHA/MQA/GQA, Flash/PagedAttention, FFN/normalization, quantization/pruning, distillation, LoRA/QLoRA, head specialization, multimodal representation mechanics | **This companion** |
| RDF/OWL/SKOS/SHACL/SPARQL, evidence coordinates, semantic proposals, ontology interpretation, validation, graph projection | **Volume I** |
| Synanton authority boundaries, SCEP/Ontony/GraphLab contracts, retrieval/security, application lifecycle | **Volume II** |
| Enterprise context products, context architecture, authorization, governed actions | **Volume III** |
| Domain-adaptation decisions, datasets, evaluation, model registry/routing, recorded Qwen case study, operational lifecycle | **Volume IV** |

All four volume indexes now link to this companion's canonical location/editorial contract; no generic Transformer/tokenization/SLM teaching is duplicated in the volumes.

## Publication validation and release integration

- `publishers/build_books.py` builds the companion as a fifth publication (`llm-explained-visually`) alongside the four volumes and emits `dist/llm-explained-visually.{md,html,epub,pdf}`.
- The build validates companion metadata, chapter numbering/inventory, figure references/captions, Graphviz source/SVG sync and rendering, Markdown/HTML/EPUB/PDF content, and local links; all four volumes' internal links are validated by the same build.
- `dist/build-report.json` and `dist/BUILD.md` include the companion's chapter/figure counts, file hashes, diagram validation, and recorded-experiment status; release manifests expect **20 publication assets** (5 publications × PDF/EPUB/HTML/Markdown).
- `publishers/tests/test_companion_integration.py` checks provenance/inventories, path-rewrite boundary, volume cross-references, editorial contract, and release/build integration metadata.
## Reader-feedback revision (2026-12-28)

A reader-feedback pass updated the companion publication title to **LLMs as a Rail Yard — Explained Visually**, retitled Chapter 1 to **The Rail Yard as a Model of an LLM Transformer** with an explicit scope clarification, enabled MathML rendering for HTML/EPUB, and corrected the label layout of Figure 15.1 (`initially-uncommitted-heads.dot`/`.svg`). The upstream source hash and historical migration record remain preserved; current canonical hashes and the documented revision are recorded in `PROVENANCE.json`.
