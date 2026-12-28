# Editorial Contract: LLMs as a Rail Yard — Explained Visually

**Status:** technical learning manuscript, companion edition 0.5 · 27 December 2026 (pending independent technical/reader review and copy-editing)  
**Canonical location:** `books/companions/llm-explained-visually/`  
**Manuscript:** [`book.md`](book.md) · **Metadata:** [`metadata.yaml`](metadata.yaml) · **Provenance:** [`PROVENANCE.json`](PROVENANCE.json) · **Migration log:** [`../../migration/llm-explained-visually-migration-log.md`](../../migration/llm-explained-visually-migration-log.md)

This companion explains the model-level mechanisms that the four series volumes use but do not repeat: tokenization, embeddings and positional information, Transformer blocks, attention/QKV, KV cache, MHA/MQA/GQA, memory-aware optimization, quantization/pruning, distillation, LoRA/QLoRA, attention-head specialization, and compact-model design. It is independently readable while inheriting the series-wide rules for evidence, source attribution, and implementation-status language.

## Relationship to the series

| Publication | Relationship to this companion |
|---|---|
| **Volume I — From Documents to Trustworthy Knowledge Graphs** | Companion explaining the underlying LLM/attention mechanisms and model limits; Volume I owns semantic standards, evidence coordinates, ontology interpretation, validation, provenance, and graph construction. |
| **Volume II — From Documents to Trusted Knowledge** | Reference for specialized models, model/memory behavior, and parallel model strategies; Volume II owns Synanton authority boundaries, application lifecycle, retrieval, security, and operator workflows. |
| **Volume III — Enterprise Context Ecosystem** | Technical background for enterprise AI, context products, and agent architectures; Volume III owns product landscape, context architecture, authorization, and governed actions. |
| **Volume IV — Domain Adaptive Intelligence** | Foundation for tokenization, architecture, adaptation, quantization, pruning, MoE/routing context, LoRA/DoRA, distillation, and evaluation mechanics; Volume IV owns domain-adaptation decisions, experiments, data/model lifecycle, registry, routing, and operational controls. |

Ownership rule: model internals are explained here once; standards and knowledge engineering remain in Volume I; Synanton/application engineering remains in Volume II; enterprise context and governed actions remain in Volume III; domain-adaptation decisions, experiments, and operational lifecycle remain in Volume IV. Cross-references point to this companion instead of duplicating its tutorials.

## Inherited series rules

This companion inherits the series-wide contracts:

- **Evidence and claim labels:** [`../../ontology-kg-in-practice-series/shared/evidence-status.md`](../../ontology-kg-in-practice-series/shared/evidence-status.md) — distinguish **primary research** (literature-reported), **research synthesis**, **documented**, **recorded result**, **reproduced result**, **design-only**, **contract-only**, and **implemented/test-backed** claims.
- **Evidence and terminology:** [`../../ontology-kg-in-practice-series/shared/terminology-and-evidence-contract.md`](../../ontology-kg-in-practice-series/shared/terminology-and-evidence-contract.md) — use shared meanings for evidence, spans, provenance, candidate/accepted assertions, validation status, and recorded-vs-reproduced results; this book does not redefine semantic acceptance or graph identity.
- **Chapter/editorial posture:** [`../../ontology-kg-in-practice-series/shared/chapter-contract.md`](../../ontology-kg-in-practice-series/shared/chapter-contract.md) — technical claims are bounded, limitations and failure modes are explicit, examples are labelled as pedagogical/illustrative where appropriate, and source references resolve.

## Companion editorial rules

1. **Keep the continuous analogy honest.** Every railway-sorting-yard image maps to a real tensor/model mechanism; add or preserve an explicit “Where the metaphor breaks” note wherever the analogy could mislead.
2. **Preserve chapter/part structure and appendices.** Keep the five parts, 21 numbered chapters, glossary/appendices, and figure IDs unless a versioned revision explicitly changes them. Do not silently renumber chapters or figures.
3. **Figures are source-controlled.** Every figure has an alt/caption, a unique `fig-*` ID, a Graphviz `.dot` source, and a matching committed `.svg`; Markdown/HTML/EPUB/PDF builds must validate the asset references and diagram rendering. Changes to a figure update both `.dot` and `.svg` and preserve its caption/meaning.
4. **References and technical claims are preserved.** Literature-reported mechanisms retain their original citations; do not present a textbook/vendor explanation as a new experiment or a model-specific implementation detail as universal. Keep the recommended primary-source list traceable to the cited claims.
5. **Experiments are recorded results, not automatic reproductions.** Chapters 2.9 and 16.3 reference the scripts, corpus, manifests, and recorded JSON under `experiments/`. Preserve their pinned model/tokenizer revisions, package versions, seeds, corpus checksums, commands, and outputs. A future rerun is a new recorded/reproduced result with environment and observed output; do not silently overwrite old results or update model/library versions during a migration. The multimodal representation-budget exercise is a deterministic parameterized calculation, separate from the text-tokenizer experiment.
6. **Independent evolution without destabilizing the series.** LLM technology changes quickly; this companion may release new editions/versions independently. It must not change the shared series terminology/evidence/identity contracts without a separate series-wide change, and it must keep cross-volume links and ownership boundaries intact.
7. **Publication boundary and rights.** The manuscript is a technical learning draft pending independent review/copy-editing. Preserve `metadata.yaml` rights and record approved attribution updates in `PROVENANCE.json`; third-party material retains its own license. Do not publish internal Ontony product/roadmap material here. Do not claim production readiness, universal model behavior, or compliance from illustrative examples.
8. **Change control.** Material manuscript, figure, citation, or experiment changes update `PROVENANCE.json` (blob hashes/inventories), the migration log when provenance changes, and must pass `python3 -m unittest discover -s publishers/tests -v` and `python3 publishers/build_books.py`. The build report must include the companion in release manifests/manifests and validation results.

## Version and compatibility posture

The manuscript’s edition and date are preserved from the source (`metadata.yaml`). The companion’s build pipeline is part of the books repository; model/library versions in the text and experiment records are **historical recorded versions**, not a compatibility promise for current releases. Verify current library APIs and model revisions before rerunning an experiment or adopting an implementation recommendation.

## Editorial review status

- Source manuscript was copied from `synanton/ontony` branch/revision recorded in `PROVENANCE.json`; only repository path literals were updated to the canonical location.
- Technical review, reader validation, and copy-editing of edition 0.5 remain **pending**, as recorded in the source README.
- The book build validates structure, chapter/figure references, diagram assets, HTML/EPUB/PDF rendering, and series links; it does not prove factual correctness or replace expert review.
