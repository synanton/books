# Ontony Manuscript Section-Level Migration Inventory

**Status:** planning baseline retained; migration execution is tracked in the per-volume logs: [`volume-4-field-guide-migration-log.md`](volume-4-field-guide-migration-log.md) and [`volume-2-iki-migration-log.md`](volume-2-iki-migration-log.md)  
**Publication repository:** `synanton/books`  
**Publication baseline:** `fca891f68f599ade0cdebd03f10e81d201320647` (`main`)  
**Research/implementation source:** `synanton/ontony`  
**Source baseline:** `fefd14f39fb23385ab80c0dddba63e01ab15c3c9` (`origin/main`)

## Source artifacts

| Manuscript | Source path in `synanton/ontony` | Blob SHA-256 | Size |
|---|---|---|---|
| Ontology-Driven Insurance SLMs (field guide) | `docs/books/ontology-driven-insurance-slm/book.md` | `75c38794a75f8c92703dc57814a74697c0c01073` | 1,817 lines / ~12,700 words |
| Insurance Knowledge Intelligence (IKI) | `docs/books/insurance-knowledge-intelligence/book.md` | `12a281e6abfd48d5a615a1fb839c8739219d6c20` | 1,000 lines / ~6,650 words |

The source manuscripts remain in Ontony until the migrated editions pass validation. Experimental reports, datasets, scripts, model artifacts, and hashes remain authoritative in Ontony; publication text must reference pinned revisions and stable paths rather than duplicate mutable artifacts.

## Disposition vocabulary

| Code | Meaning |
|---|---|
| **MIGRATE** | Move unique material into the target volume, then retain the source only as historical research material. |
| **MERGE** | Integrate into an existing target section, removing duplication and reconciling terminology. |
| **REWRITE** | Keep the idea or method, but rewrite it to the target volume's narrative, terminology, and evidence labels. |
| **REFERENCE** | Do not copy the text; add a cross-reference to the authoritative book, companion, or Ontony research record. |
| **RETAIN** | Keep in Ontony as a research record, internal product blueprint, dataset recipe, or tool note; do not publish verbatim. |
| **ARCHIVE** | Supersede/omit from the public book; preserve in Git history and migration log. |

## Target reference key

### Volume IV — Domain Adaptive Intelligence (20 chapters)

| Ch | Title | Ch | Title |
|---:|---|---:|---|
| 1 | Domain Adaptive Intelligence: A Systems View | 11 | Synthetic Data and Controlled Augmentation |
| 2 | Documents as Multimodal Evidence | 12 | Fine-Tuning Methods: Full, Adapter, LoRA, and QLoRA |
| 3 | Ontology and Task Contracts | 13 | Knowledge Distillation and Student Training |
| 4 | Document Parsing and Normalization Pipeline | 14 | Evaluation: From Field Accuracy to Decision Quality |
| 5 | Schema-Guided Extraction | 15 | Model Registry, Provenance, and Release Management |
| 6 | Choosing and Specializing Small Language Models | 16 | Inference Routing, Fallback, and Operational Economics |
| 7 | Large Models as Teachers | 17 | Drift Detection and Periodic Fine-Tuning |
| 8 | Programmatic Labeling and Weak Supervision | 18 | Security, Privacy, and Responsible Domain Adaptation |
| 9 | Human Review and Active Learning | 19 | Deterministic Dispatch, Corpus Indexing, and Production Document Intelligence |
| 10 | Dataset Engineering, Splits, and Lineage | 20 | End-to-End Capstone: An Adaptive Insurance Document Service |

### Volume II — From Documents to Trusted Knowledge (22 chapters)

| Ch | Title | Ch | Title |
|---:|---|---:|---|
| 1 | Synanton's Vision and Evidence Ledger | 12 | Canonical Construction and End-to-End Integration Gaps |
| 2 | Authority and Component Responsibilities | 13 | Materialized Projections and Derivation Signatures |
| 3 | SCEP Document and Evidence Contracts | 14 | Incremental Invalidation and Rebuild |
| 4 | Ontony's Two Semantic Tracks | 15 | VersionSeries and Bi-Temporal Knowledge |
| 5 | Chunking and Table Evidence in Ontony | 16 | Security of Derived Knowledge |
| 6 | Semantic Extraction and Ontology Interpretation | 17 | Ontology-Driven Retrieval and Enterprise RAG |
| 7 | Teacher Pipelines, Human Review, and Source Rights | 18 | Storage, Deployment, and Production Readiness |
| 8 | GraphLab G0 Document Graphs | 19 | What the Experiments Actually Demonstrate |
| 9 | G1 Ontology Projections and Registries | 20 | Capstone: Regulatory Change Impact Analysis |
| 10 | V1 Queries and the Q0/H0 Research Frontier | 21 | Parallel Ontology-Specialized SLMs and Evidence-Gated Semantic Fusion |
| 11 | Ontony–GraphLab Adapter Laboratory | 22 | Developer Guide: Build an Insurance Knowledge System with Synanton |

---

# A. Ontology-Driven Insurance SLMs → Volume IV

Primary destination: **Volume IV** (Chapters 1, 3, 5–6, 8–11, 14, 20), with companion references to **LLMs as a Rail Yard — Explained Visually** and ontology references to **Volume I**. Generic Transformer/SLM teaching is removed in favor of the companion; the unique insurance slice, graph-first corpus method, and Qwen PoC are preserved as a versioned case study.

## A.1 Preface and Part I — Research frame

| Source section | Disposition | Target | Action / overlap notes |
|---|---|---|---|
| Preface; Who this is for; one-sentence thesis; How to use this book | **RETAIN / REFERENCE** | Ontony source document; Volume IV reading path | Do not copy a second preface into Volume IV. Add one short provenance/reading-path reference if needed; keep the field guide source until migration acceptance. |
| §1 What Problem Are We Solving? | **MERGE** | V4 Ch1 | V4 Ch1 already establishes the governed lifecycle and evidence/authority boundaries. Add only the insurance-specific problem framing and explicit model-versus-authority boundary. |
| §1.1 What the model does | **MERGE** | V4 Ch1; cross-ref V4 Ch5 | Overlaps V4 Ch1's candidate/evidence/assertion separation. Rewrite in the target's terminology; keep the concise "propose, not admit" statement. |
| §1.2 What is deferred | **MERGE** | V4 Ch1 scope/limitations; V4 Ch2/Ch4 | Keep layout/vision/universal-ontology deferral; align with V4 Ch2 and Ch4 boundaries rather than repeating them. |
| §2 The Insurance Vertical Slice | **MERGE** | V4 Ch3; cross-ref V2 Ch22 | Consolidate the policy/coverage/endorsement slice with V4 Ch3's ontology/task-contract model; reconcile entity/relation names with Volume I/II/IV shared glossary. |
| §2.1 A small ontology slice | **MERGE** | V4 Ch3 | Merge concepts (`InsurancePolicy`, `Coverage`, `Endorsement`, `Exclusion`, etc.) into the task-contract/ontology example; link formal standards to Volume I rather than duplicating them. |
| §2.2 Example assertion envelope | **REWRITE** | V4 Ch3 / V4 Ch5 | Rewrite to the current target contract terminology; avoid publishing a second incompatible assertion schema. Keep only the insurance example fields that add value. |
| §2.3 Abstention is a first-class outcome | **MERGE** | V4 Ch5 / V4 Ch14 | V4 Ch5 and Ch14 already cover selective prediction and abstention. Add the insurance insufficient-evidence/ambiguity example and metric distinction if not duplicated. |
| §3 The Controlled Experiment | **MERGE** | V4 Ch14; V4 Ch6 | Use the insurance experiment as an evaluation/model-selection case study; do not repeat generic experiment design already in Ch14. |
| §3.1 Metrics that matter | **MERGE** | V4 Ch14 | Map to V4 Ch14's metric definitions and denominators; add ontology/evidence metrics only where the target lacks them. |
| §3.2 Leakage controls | **MERGE** | V4 Ch10; V4 Ch14 | V4 Ch10 covers grouping/deduplication/leakage. Add scenario-family/template lineage controls from the field guide if not already explicit. |

## A.2 Part II — Foundations and toolchain

| Source section | Disposition | Target | Action / overlap notes |
|---|---|---|---|
| §4 Foundations: SLMs and Ontology-Driven Processing | **REWRITE / REFERENCE** | LLMs as a Rail Yard — Explained Visually; V4 Ch6 | Remove generic SLM/Transformer tutorial. Keep a short bridge explaining why ontology-conditioned extraction needs bounded models and evidence. |
| §4.1 What an SLM is | **REFERENCE** | LLMs as a Rail Yard — Explained Visually; V4 Ch6 | Duplicate of companion material; do not copy. |
| §4.2 Inference, training and fine-tuning | **REFERENCE** | LLMs as a Rail Yard — Explained Visually; V4 Ch12 | Duplicate of companion/V4 Ch12; do not copy. |
| §4.3 Prompting, structured output and ontology conditioning | **MERGE** | V4 Ch5; LLM companion | Keep only ontology-conditioning boundary and insurance prompt example; link detailed prompting/fine-tuning concepts to the companion. |
| §4.4 From text to semantic assertions | **MERGE** | V4 Ch5; V2 Ch6 | Align terminology with Volume II's source-level proposal → ontology interpretation → accepted assertion chain. |
| §4.5 Why evidence, qualifiers and abstention matter | **MERGE** | V4 Ch3 / Ch5 / Ch14 | Target already covers evidence requirements; add insurance qualifier examples (polarity, modality, temporal scope) if unique. |
| §5 Tools and Architecture: The Enterprise SLM Toolchain | **REWRITE** | V4 Ch1 / Ch20; V2 Ch22 | Preserve the practical component/ownership map, but reconcile with Volume II's authority map and V4's service boundary. |
| §5.1 Component responsibilities | **MERGE** | V4 Ch1 / Ch20; V2 Ch2 / Ch22 | Reconcile component names and responsibilities; do not imply an implemented end-to-end pipeline. |
| §5.2 Java-oriented architecture (diagram) | **REWRITE** | V2 Ch22; V4 Ch20 (if implementation example retained) | Update the architecture diagram and terminology; keep only if it adds a concrete implementation view not already in V2 Ch22. |
| §5.3 What the Java developer owns | **MERGE** | V2 Ch22 | V2 Ch22 is the developer guide; merge contract/timeout/idempotency/DTO boundaries, aligning with V2 Ch2/Ch3. |
| §5.4 Choosing local versus hosted | **MERGE** | V4 Ch6 / Ch16; V2 Ch22 | Align with V4 Ch16 routing/economics and V4 Ch18 source/security boundaries; distinguish local weights from hosted teacher use. |

## A.3 Part III — Data, contracts, and provenance

| Source section | Disposition | Target | Action / overlap notes |
|---|---|---|---|
| §6 The Dataset Landscape | **MERGE** | V4 Ch10; cross-ref V4 Ch11/Ch2 | V4 Ch10 covers dataset engineering/lineage. Add dataset-profile/admission specifics only if absent; preserve rights/lineage warnings. |
| §6.1 Strata Insurance Corpus | **MERGE** | V4 Ch10 (dataset examples/recipes) | Keep as a documented synthetic dataset example; pin license/version and avoid claiming ontology gold from QA data. |
| §6.2 GNOTHEIA Insurance v2 | **MERGE** | V4 Ch10 / Ch11 | Preserve polycontext/rules/claims examples as a dataset/synthetic-design reference; verify license/version. |
| §6.3 ContractNLI | **MERGE** | V4 Ch10 / Ch5 | Keep as an NLI/contract task reference, not as an ontology-extraction gold set; state task boundary. |
| §6.4 Policy-Structure-Pages | **REFERENCE** | V4 Ch2 / Ch4 (deferred structural track); Ontony dataset notes | Do not put in main text beyond a gated/restricted pointer; preserve access/licensing caveats in Ontony. |
| §6.5 Dataset admission checklist | **MERGE** | V4 Ch10; cross-ref V2 Ch7 | Target already has source-rights and dataset checks; merge only the field-guide-specific admission items. |
| §7 Contracts, Evidence, and Provenance | **MERGE** | V4 Ch3 / Ch5; V2 Ch3 / Ch5 | Align with series evidence vocabulary and Volume II contracts; avoid a second contract glossary. |
| §7.1 Evidence is exact | **MERGE** | V4 Ch2 / Ch5; V2 Ch3 / Ch5 | Target already has exact span/coordinate conventions; merge insurance wording/examples only. |
| §7.2 Qualified assertions | **MERGE** | V4 Ch3 / Ch5; V2 Ch6 | Preserve qualifiers (polarity, modality, temporal scope) as target contract fields; reconcile with shared terminology. |
| §7.3 Label origin is not correctness | **MERGE** | V4 Ch8 / Ch9 / Ch14; cross-ref V2 Ch7 | Map to the target's silver/gold/teacher/human-review distinctions and shared evidence labels; avoid duplicate label taxonomy. |

## A.4 Part IV — Graph-first corpus method (distinctive practical contribution)

| Source section | Disposition | Target | Action / overlap notes |
|---|---|---|---|
| §8 The Graph-First Principle | **MERGE / REWRITE** | V4 Ch11; V4 Ch20 | Preserve as a distinctive, reproducible method: generate scenario graphs before documents. Merge with V4 Ch11 synthetic augmentation and use as a V4 Ch20 capstone variant. |
| §8.1 Keep the first graph small | **MERGE** | V4 Ch11 / Ch20 | Keep the small policy/coverage slice rule; reconcile with the target synthetic case ontology. |
| §8.2 One graph, two document styles | **MERGE** | V4 Ch11 | Preserve the multi-style rendering method; update examples to target JSON/contract naming. |
| §8.3 Preserve fact-to-text provenance during rendering | **MERGE** | V4 Ch11 / Ch15 | Preserve fact-to-span provenance; align with V4 Ch15 registry/provenance and V2 Ch3 evidence lineage. |
| §8.4 From graph facts to Ontony assertions | **MERGE** | V4 Ch11 / Ch5 | Rewrite mapper description to current candidate/assertion contract; avoid implying graph-to-accepted-knowledge without validation. |
| §8.5 Example JSONL training record | **MERGE** | V4 Ch11 / Ch12; examples | Update to target schema and model-input/target separation; place fuller fixture in `examples/` if not suitable for prose. |
| §8.6 Model request and response | **REWRITE** | V4 Ch5 / Ch11 / Ch12 | Replace illustrative endpoint/model names with target contract examples; label as illustrative, not a supported API. |
| §8.7 Reuse existing datasets selectively | **MERGE** | V4 Ch10 / Ch11 | Keep "scenario inspiration, not gold" rule; align dataset rights/admission with V4 Ch10 and V2 Ch7. |
| §8.8 Minimize human effort without pretending there is no validation | **MERGE** | V4 Ch9 / Ch11 / Ch14 | Preserve lightweight validation-budget guidance; merge with V4 Ch9/Ch14 review/evaluation methods. |
| §8.9 Splits that test semantic recovery, not template memorization | **MERGE** | V4 Ch10 / Ch11 | Add scenario-family/template-held-out split requirement if not explicit in V4 Ch10. |
| §8.10 What confirms the PoC? | **REWRITE** | V4 Ch14 / Ch20 | Convert into explicit evaluation questions/metrics aligned with V4 Ch14; retain "narrow claim" framing. |
| §8.11 What this approach does—and does not—prove | **MERGE** | V4 Ch14 / Ch18 / Ch20 | Preserve limitations (synthetic genericity ≠ real-document understanding); align with shared evidence-status labels. |
| §8.12 Generate scenarios first; render documents second | **MERGE** | V4 Ch11 / Ch20 | Keep as core graph-first method; replace source-inventory references with rights-safe generic families. |
| §8.13 Derive positive, negative, and unknown matches from scenario truth | **MERGE** | V4 Ch11 / Ch14 | Preserve three-way label derivation and abstention/unknown rules; align with V4 Ch14 metrics. |
| §8.14 Use the inventory to design original template families | **REWRITE** | V4 Ch11 | Keep generic template-family idea; remove private/inventory-specific details and ensure reproducible examples. |
| §8.15 Build variation into scenarios, not only wording | **MERGE** | V4 Ch11 | Preserve structural/variation checklist; merge with V4 Ch11 augmentation controls. |
| §8.16 Split by scenario lineage and hold out template families | **MERGE** | V4 Ch10 / Ch11 | Merge into V4 Ch10 split/lineage rules; avoid duplicate definitions. |
| §8.17 Validate the corpus factory before scaling | **MERGE** | V4 Ch11 / Ch14 | Preserve pre-scaling deterministic checks as quality gates; align with target validation hooks. |

## A.5 Part V — Tools, worked example, evaluation, governance

| Source section | Disposition | Target | Action / overlap notes |
|---|---|---|---|
| §9 NVIDIA NeMo Data Designer | **REWRITE** | V4 Ch11 (optional tool example); V4 Ch8 (workflow) | Treat as a version-pinned tool example, not a required architecture. Keep vendor workflow/schema concept; verify current API before publication. |
| §9.1 Install and configure | **RETAIN / REWRITE** | Ontony tool notes; V4 Ch11 appendix/implementation note | Installation commands are version-sensitive; keep pinned in Ontony or an optional appendix marked documented walkthrough. |
| §9.2 A scenario schema | **MERGE** | V4 Ch11 / Ch10 | Keep scenario-first schema concept; map to target task-contract and dataset record fields. |
| §9.3 Preview before scale | **MERGE** | V4 Ch11 / Ch14 | Preserve preview-before-scale gate; integrate with synthetic-data quality gates. |
| §9.4 Validation rules | **MERGE** | V4 Ch8 / Ch11 | Preserve deterministic validators as labeling/synthetic rules; avoid duplicate labeling-function explanations from V4 Ch8. |
| §9.5 Optional LLM enrichment | **MERGE** | V4 Ch7 / Ch11 | Reconcile with teacher boundaries and evidence-gated labels; preserve "LLM may not own hidden scenario/gold". |
| §9.6 Data Designer anti-patterns | **MERGE** | V4 Ch11 common mistakes | Keep unique anti-patterns; remove duplication with V4 Ch11. |
| §10 Bespoke Curator | **REWRITE** | V4 Ch8 / Ch9; V4 Ch5 | Treat as a tool example for structured extraction/curation, not core architecture. Merge extraction-program concept with Ch5/Ch8. |
| §10.1 Install and choose a backend | **RETAIN / REWRITE** | Ontony tool notes; optional V4 appendix | Version-sensitive install/backend instructions; mark as documented walkthrough if retained. |
| §10.2 A structured extraction program | **MERGE** | V4 Ch5 / Ch8 | Preserve candidate DTO → contract adapter boundary; align with target schema names and validation. |
| §10.3 Curation, not collection | **MERGE** | V4 Ch8 / Ch9 | Merge comparison/review workflow; avoid duplicating V4 Ch9 active-learning chapter. |
| §10.4 Curator anti-patterns | **MERGE** | V4 Ch8 / Ch9 common mistakes | Keep unique anti-patterns (cache, prompt test leakage, missing contract version). |
| §11 End-to-End Worked Example | **MERGE / REWRITE** | V4 Ch20 | Use the existing Volume IV capstone (`doc-00421` Northstar packet) as the canonical case; adapt graph-first/insurance content into it rather than introducing a competing case identity. |
| §11.1 Scenario design | **REWRITE** | V4 Ch20 | Reconcile scenario IDs/entities with V4 Ch20; label any variant clearly. |
| §11.2 Document excerpt | **MERGE** | V4 Ch20 fixtures / background | Replace with or add to the canonical `doc-00421` fixture; do not duplicate a second policy packet without a clear purpose. |
| §11.3 Curator extraction and adapter | **MERGE** | V4 Ch20 / Ch5 | Keep adapter/validator concept; update to target contract and validation sequence. |
| §11.4 Contract-shaped candidate output | **REWRITE** | V4 Ch20 / Ch5 | Align with target assertion/candidate schema; avoid a stale duplicate JSON contract. |
| §11.5 Manifest | **MERGE** | V4 Ch15 / Ch10 / Ch20 | Merge into V4 Ch15 artifact manifest/registry format; keep run manifest fields only if not already present. |
| §12 Evaluation and Error Analysis | **MERGE** | V4 Ch14 | V4 Ch14 is comprehensive; merge only unique insurance error categories/examples. |
| §12.1 Compare like with like | **MERGE** | V4 Ch14 | Already covered by target evaluation methodology; do not duplicate. |
| §12.2 Error taxonomy | **MERGE** | V4 Ch14 | Reconcile with V4 Ch14 error taxonomy; retain insurance-specific categories if additive. |
| §12.3 Ablation by label origin | **MERGE** | V4 Ch14 / Ch8 / Ch10 | Merge with label-origin and evidence-status distinctions; add insurance ablation example if unique. |
| §12.4 Economics | **MERGE** | V4 Ch16; V4 Ch14 | V4 Ch16 covers routing/economics; preserve cost-per-accepted-assertion and GPU-hour points where unique. |
| §13 Model Comparison Plan | **MERGE** | V4 Ch6 | V4 Ch6 covers model selection; preserve insurance role-based candidate comparison only if it adds a new example. |
| §14 Governance and Checklists | **MERGE** | V4 Ch18 / Ch15 / Ch1; V2 Ch7 | Most governance material overlaps V4 Ch18 and V2 Ch7; map unique preflight/red-flag checklists to V4 Ch18/Ch20 appendices. |
| §14.1 Non-negotiable boundaries | **MERGE** | V4 Ch18 / Ch1; V2 Ch2 / Ch7 | Align with authority boundaries; remove duplicate generic statements. |
| §14.2 Preflight checklist | **MERGE** | V4 Ch18 / Ch15; V4 Ch20 checklist | Consolidate into one project preflight checklist; do not publish several near-identical checklists. |
| §14.3 Red flags | **MERGE** | V4 Ch18 / Ch14 common mistakes | Preserve unique red flags (target-in-input, source rights, teacher-as-gold); merge into existing common-mistakes sections. |

## A.6 Part VI — Qwen PoC case study and next cycle

| Source section | Disposition | Target | Action / overlap notes |
|---|---|---|---|
| §15 The First Frozen Qwen Specialist | **MIGRATE AS NAMED CASE STUDY** | V4 Ch14; cross-ref V4 Ch15/Ch20 | Preserve as a self-contained, versioned insurance case study in V4 Ch14 (not generic fine-tuning). Link exact Ontony artifacts/report/revision; label all results **Recorded result**; do not claim universal performance. |
| §15.1 Experiment scope | **MIGRATE** | V4 Ch14 case-study subsection | Keep three-way candidate match task definition, input unit, and scope boundaries. |
| §15.2 Training configuration and frozen identity | **MIGRATE / MERGE** | V4 Ch14; V4 Ch15 | Preserve base model/revision, corpus ID, adapter/hash, frozen inference identity; cross-link Ontony manifest and avoid duplicating large tables if Ch15 has registry format. |
| §15.3 Validation diagnostics | **MIGRATE** | V4 Ch14 | Keep 21-record validation metrics with explicit validation-vs-test distinction; label recorded result. |
| §15.4 One-time sealed independent evaluation | **MIGRATE** | V4 Ch14 | Preserve 180-record sealed evaluation protocol and immutability; link Ontony report/artifact, not copied raw data. |
| §15.5 Evidence: exact equality is not containment | **MERGE / MIGRATE** | V4 Ch14 | Important metric distinction; keep concise explanation and exact numbers; align with V4 Ch14 metric definitions. |
| §15.6 What the result supports—and what it does not | **MIGRATE** | V4 Ch14 / Ch18 | Preserve limitations and claims boundary; label as recorded synthetic PoC result. |
| §16 The Next Research Cycle | **REWRITE / REFERENCE** | V4 Ch14 limitations; Ontony research roadmap | Keep a short future-work summary in V4 Ch14/Ch17 if useful; full research plan stays in Ontony. |
| §16.1 Build a fresh paired benchmark | **REFERENCE** | V4 Ch14 future work; Ontony roadmap | Summarize; do not duplicate full protocol. |
| §16.2 Challenge semantic robustness | **REFERENCE** | V4 Ch14 / Ch17 | Summarize open robustness questions; link research record. |
| §16.3 Version evidence localization independently | **REFERENCE** | V4 Ch14 future work | Keep only the metric/evidence-localization implication; full plan stays in Ontony. |
| §16.4 Measure operational economics | **MERGE** | V4 Ch16 future work | Cross-reference CPU/GPU/cost measurement plan; avoid duplicate economics chapter content. |
| §16.5 Test ontology portability | **REFERENCE** | V4 Ch14 future work; V4 Ch3 | Mention as research direction; retain details in Ontony. |
| §16.6 Research decision gates | **REFERENCE** | Ontony research roadmap; V4 Ch14/Ch15 | Keep gate table in Ontony; summarize only if needed in future-work section. |

## A.7 Appendices and publication assets

| Source section | Disposition | Target | Action / overlap notes |
|---|---|---|---|
| Appendix A Dataset Quick Reference | **REFERENCE / MERGE** | V4 Ch10; Ontony dataset records | Do not publish a duplicate dataset catalog; keep a short admission table or link to authoritative records with pinned revisions/rights. |
| Appendix B Tool Quick Reference (Data Designer, Curator) | **REWRITE / RETAIN** | Optional V4 Ch8/Ch11 appendix; Ontony tool notes | Version-sensitive; mark as documented example; do not present as core architecture or tested compatibility. |
| Appendix C Glossary | **MERGE** | Series shared glossary (and V4 back matter if needed) | Reconcile with shared terminology (`candidate assertion`, `accepted assertion`, evidence/provenance, label origins); avoid a Volume-IV-only duplicate. |
| Appendix D Source Map | **RETAIN** | Ontony research records | Internal source map; keep in Ontony; if any public references remain, update to stable public links. |
| Appendix E Build and Review Notes | **ARCHIVE / RETAIN** | Ontony build history | Target repo's `PUBLICATION.md`/publisher pipeline supersedes this; preserve in Git history. |
| Appendix F Dataset Recipes (F.1–F.4) | **REWRITE / RETAIN** | V4 Ch10/Ch11 examples; Ontony dataset notes | Keep rights-safe recipes only; pin current versions and remove private paths; F.4 remains restricted/deferred. |
| Appendix F.1 Strata recipe | **REWRITE** | V4 Ch10/Ch11 example | Update to current dataset interface; label documented example. |
| Appendix F.2 GNOTHEIA recipe | **REWRITE** | V4 Ch10/Ch11 example | Keep polycontext/rules boundary; verify current schema/license. |
| Appendix F.3 ContractNLI recipe | **REWRITE / REFERENCE** | V4 Ch10 example; task-boundary note | Keep official task framing; do not repurpose as extraction gold. |
| Appendix F.4 Policy-Structure-Pages recipe | **RETAIN / REFERENCE** | Ontony restricted dataset notes; V4 Ch2/Ch4 deferred track | Do not publish forbidden images/text; retain gated note only. |
| Appendix G Troubleshooting (G.1–G.8) | **MERGE** | V4 Ch14 / Ch18 / Ch20 common mistakes; V4 Ch5 | Consolidate into existing common-mistakes/implementation notes; drop tool-specific or duplicated items. |
| Appendix G.1 valid JSON but wrong assertions | **MERGE** | V4 Ch5 / Ch14 | Align with schema-vs-semantic validation distinction. |
| Appendix G.2 model never abstains | **MERGE** | V4 Ch5 / Ch14 | Align with selective prediction/abstention calibration material. |
| Appendix G.3 validation vs test failure | **MERGE** | V4 Ch10 / Ch14 | Already covered by leakage/splits; keep only insurance-specific clue. |
| Appendix G.4 Data Designer expensive/unstable | **RETAIN / REWRITE** | Optional V4 Ch11 tool notes | Version/provider-specific; do not add to core book text unless framed as general synthetic-data operational caution. |
| Appendix G.5 Curator output variance | **MERGE** | V4 Ch8 / Ch9 | Keep cache/reproducibility caution general. |
| Appendix G.6 output looks like graph but is not | **MERGE** | V4 Ch5 / V2 Ch6 | Align with ontology/schema/evidence validation. |
| Appendix G.7 unclear dataset license | **MERGE** | V4 Ch10 / Ch18; V2 Ch7 | Align with shared source-rights gate. |
| Appendix G.8 extraction loses evidence | **MERGE** | V4 Ch2 / Ch4 / Ch14 | Align with parsing/evidence failure taxonomy. |
| Appendix H Version and Compatibility Targets | **REFERENCE / UPDATE** | V4 Ch15; Ontony environment/reproducibility records | Do not freeze a stale compatibility table in the book; reference pinned reproducibility manifests and update to current pinned versions. |

---

# B. Insurance Knowledge Intelligence (IKI) → Volume II

Primary destination: **Volume II** (Chapters 1–8, 15–18, 20–22), with model/research material routed to **Volume IV** and governance/agent boundaries cross-referenced in **Volume III**. IKI remains an internal product blueprint in Ontony until explicitly approved for public release.

## B.1 Front matter and Part I — Application narrative

| Source section | Disposition | Target | Action / overlap notes |
|---|---|---|---|
| Title/subtitle/internal status/preface | **RETAIN / REWRITE** | Ontony internal product blueprint; short Volume II insurance overview | Do not automatically publish IKI as a separate public book. Keep internal status and product positioning in Ontony; extract a neutral business-context introduction only if Volume II needs it. |
| Part I intro; §1 The insurance problem | **MERGE** | V2 Ch22 §1 (business context); V2 Ch1/Ch22 | V2 Ch22 already opens with an insurance business question. Merge insurance-specific problem statement/failure modes; avoid a second insurance primer. |
| §1.1 Why insurance is a knowledge-intensive domain | **MERGE** | V2 Ch22 §1 | Keep concise business-domain framing; remove overlap with Volume II's general argument. |
| §1.2 The central failure modes | **MERGE** | V2 Ch22 §13 (common mistakes); V2 Ch1 | Preserve failure-mode table (version ambiguity, evidence loss, unsupported inference); align with Volume II evidence-ledger vocabulary. |
| §1.3 The product proposition | **REWRITE / RETAIN** | Short Volume II product overview; Ontony internal blueprint | Do not publish product strategy/marketing as architecture; extract only the scoped product proposition if needed. |
| §2 Initial beachhead: policy and claims intelligence | **MERGE / REWRITE** | V2 Ch22 §1, §12 | Align with V2 Ch22 developer guide scope and project layout; label as proposed workflow/scope boundary, not existing production behavior. |
| §2.1 Why start here | **MERGE** | V2 Ch22 §1 | Merge business rationale concisely; retain product blueprint details in Ontony. |
| §2.2 Primary users | **MERGE / RETAIN** | V2 Ch22 §1; Ontony product overview | Keep a short user-role list in the developer guide if useful; full persona detail stays internal. |
| §2.3 Initial workflow boundary | **MERGE** | V2 Ch22 scope/limitations; V2 Ch20 | State explicit scope/non-goals; distinguish design-only workflow from implemented pipeline. |
| §3 A representative case: commercial property water damage | **REWRITE** | V2 Ch22 (insurance worked case) | Reconcile with existing synthetic cases: V2 Ch22 uses `POL-001` home-flood; V4 Ch20 uses `doc-00421` Northstar; IKI uses ACME warehouse/Policy P-100. Choose one canonical cross-volume case or label this explicitly as a business-scenario variant; do not publish three contradictory core case identities. |
| §3.1 Scenario | **REWRITE** | V2 Ch22 §1/§7 | Adapt scenario into canonical insurance case or clearly marked variant; preserve evidence-rich multi-document setup. |
| §3.2 Questions to resolve | **MERGE** | V2 Ch22 §1/§7/§8 | Align with V2 Ch22's questions and answer composition; remove duplicate question list if overlapping. |
| §3.3 Expected result | **REWRITE** | V2 Ch22 §7/§8 | Express as structured evidence-backed analysis package with epistemic states, not a coverage verdict; align with target answer/evidence contract. |

## B.2 Part II — Insurance ontology and evidence

| Source section | Disposition | Target | Action / overlap notes |
|---|---|---|---|
| §4 Insurance ontology: the concepts that matter | **MERGE** | V2 Ch22 (domain model); cross-ref Volume I standards and V4 Ch3 | Preserve insurance business concepts; link formal ontology patterns to Volume I rather than repeating standards tutorial. Reconcile names with V4 Ch3/Volume I shared glossary. |
| §4.1 Model the business, not the document layout | **MERGE** | V2 Ch22 §2/§4 | Keep business-vs-layout distinction; merge with developer guide's domain model. |
| §4.1 Contract and product | **MERGE** | V2 Ch22 §4/§6; cross-ref V1 | Preserve terms; align canonical entity/relation names. |
| §4.1 Risk and exposure | **MERGE** | V2 Ch22 §4; V4 Ch3 if task-contract field examples needed | Keep only concepts used by the worked case; avoid unused ontology sprawl. |
| §4.1 Claim and loss | **MERGE** | V2 Ch22 §4/§7; V2 Ch20 temporal capstone | Align claims/loss entities with Volume II claim workflow; cross-ref Volume II temporal chapter if needed. |
| §4.1 Evidence and governance | **MERGE** | V2 Ch2/Ch5/Ch16; V2 Ch22 | Deduplicate against Volume II's evidence ledger/contracts/security chapters; retain insurance-specific governance context. |
| §4.2 Relationships are first-class | **MERGE** | V2 Ch22 §4/§6; V2 Ch8/Ch9 | Preserve insurance relationships; align graph/assertion terminology with GraphLab/Volume II. |
| §4.3 Contractual validity and temporal context | **MERGE** | V2 Ch15; V2 Ch22 | V2 Ch15 covers bitemporal authority; merge insurance validity/effective-period rules rather than duplicating temporal model. |
| §4.4 Epistemic status: what kind of statement is this? | **MERGE** | V2 Ch6; V2 Ch22; shared glossary | Map statuses to shared evidence/claim vocabulary (`alleged`, `contractual`, `derived`, etc.); reconcile with Volume II's acceptance states. |
| §5 Evidence as a first-class object | **MERGE** | V2 Ch3 / Ch5 / Ch6 / Ch22; cross-ref Volume I | Deduplicate with Volume II evidence contracts and Volume I evidence standards; keep insurance examples. |
| §5.1 The evidence chain | **MERGE** | V2 Ch3 / Ch5 / Ch1; V2 Ch22 | Align with SCEP/evidence ledger; keep only insurance-specific chain example if additive. |
| §5.2 Assertion envelope | **REWRITE** | V2 Ch3 / Ch6 / Ch22 | Rewrite to current Synanton/SCEP/Ontony contract names; do not publish a second conceptual assertion schema without clear labeling. |
| §5.3 Evidence quality dimensions | **MERGE** | V2 Ch5 / Ch19; Volume I evaluation references | Preserve insurance dimensions if target lacks them; otherwise cross-ref target evidence metrics. |
| §5.4 Tables and structured schedules | **MERGE** | V2 Ch5 | V2 Ch5 already covers table evidence; merge schedule/limits/deductible examples and coordinate distinctions. |

## B.3 Part III — Processing lifecycle, retrieval, claims workbench

| Source section | Disposition | Target | Action / overlap notes |
|---|---|---|---|
| §6 The Synanton processing lifecycle | **MERGE / REWRITE** | V2 Ch2 / Ch6 / Ch22 | Reconcile component responsibilities with V2 Ch2 authority map; keep insurance workflow without claiming completed integration. |
| §6.1 Architectural responsibilities | **MERGE** | V2 Ch2; V2 Ch22 | V2 Ch2 is authoritative; merge only insurance-specific responsibility assignments if accurate. |
| §6.2 Processing flow | **REWRITE** | V2 Ch22 §§2–6; V2 Ch6 | Use the developer guide's canonical flow; update or replace the Mermaid diagram so it matches target figures and component names. |
| §6.3 Two-stage semantic processing | **MERGE** | V2 Ch6; V2 Ch22 | V2 Ch6 covers proposal vs interpretation stages; align terminology and keep example only if it illustrates insurance workflow. |
| §6.3 Example | **REWRITE** | V2 Ch22 / V2 Ch6 example | Use canonical synthetic case; avoid duplicate example IDs/entities. |
| §7 Retrieval, reasoning and the claims workbench | **MERGE** | V2 Ch17; V2 Ch22 §§7–8 | Preserve claims workbench product view; archive overlapping retrieval mechanics against V2 Ch17. |
| §7.1 Retrieval must be hybrid | **MERGE** | V2 Ch17 | V2 Ch17 already covers hybrid retrieval with eligibility before ranking; add only insurance workbench-specific query examples. |
| §7.2 Answer structure | **MERGE** | V2 Ch17 / Ch22 §8 | Align with evidence-backed answer composition in V2 Ch22; avoid competing answer schemas. |
| §7.3 Example answer fragment | **REWRITE** | V2 Ch22 §8 worked example | Adapt to canonical synthetic case and target evidence/status terminology. |

## B.4 Part IV — Governance, authority, and agent boundaries

| Source section | Disposition | Target | Action / overlap notes |
|---|---|---|---|
| §8 Human review, authority and safety | **MERGE** | V2 Ch7 / Ch16 / Ch22; V3 Ch20 / Ch21 / Ch22; cross-ref V4 Ch9 | Split product governance from model review/active learning. Preserve risk-tiered workflow and authorization boundaries; link model-review mechanics to V4 Ch9. |
| §8.1 Risk-tiered workflow | **MERGE** | V2 Ch7 / Ch22; cross-ref V4 Ch9 | Align with Volume II teacher/HITL and V4 human-review tiering; avoid duplicate tier definitions. |
| §8.2 Corrections are governed knowledge | **MERGE** | V2 Ch7 / Ch16 / Ch22 | Preserve correction provenance; align with Volume II correction/reapproval and security lifecycle rules. |
| §8.3 Authorization and tenant boundaries | **MERGE** | V2 Ch16 / Ch18; V3 Ch20 | Preserve insurance/tenant-specific constraints; align with V2 derived-knowledge security and V3 governance chapters. |
| §8.4 Agent boundaries | **MERGE / REWRITE** | V3 Ch21 / Ch22; V2 Ch2 | Keep agent action boundaries and human authorization; cross-ref V2 authority map; avoid duplicating V3 MCP/action-model material. |

## B.5 Part V — Ontony research program

| Source section | Disposition | Target | Action / overlap notes |
|---|---|---|---|
| §9 What Ontony contributes | **REWRITE / REFERENCE** | V4 Ch1 / Ch14 / Ch20; Ontony research records | Keep a concise research-program overview in Volume IV; authoritative roadmap/details remain in Ontony. |
| §9.1 The research role | **REWRITE** | V4 Ch1 / Ch14 | Summarize research scope and evidence-first stance; avoid duplicating V4 Ch1 lifecycle. |
| §9.2 Existing demonstrated baseline | **MERGE / REFERENCE** | V4 Ch14; V2 Ch19 | Reconcile with V2 Ch19 evidence ledger and V4 Ch14 recorded Qwen case study; link pinned Ontony reports; label recorded result. |
| §9.3 Task decomposition for IKI | **REWRITE** | V4 Ch14 / Ch1 | Map to evaluation/task decomposition in V4 Ch14; preserve insurance-specific task portfolio if not duplicate. |
| §9.4 Evaluation design | **MERGE** | V4 Ch14; V2 Ch19 | Merge unique insurance evaluation dimensions; use shared metric/evidence vocabulary and recorded vs reproduced labels. |
| §9.4 Extraction / Evidence / Ontology and graph / Workflow / Operations (subheadings) | **MERGE** | V4 Ch14; cross-ref V2 Ch19 | Consolidate into one evaluation taxonomy; avoid parallel metric definitions. |
| §9.5 Research sequence | **REFERENCE** | Ontony research roadmap; V4 Ch14 / Ch17 | Keep the authoritative sequence in Ontony; summarize open questions in Volume IV only. |

## B.6 Part VI — Staged implementation and KPIs

| Source section | Disposition | Target | Action / overlap notes |
|---|---|---|---|
| §10 A staged implementation plan | **MERGE / REWRITE** | V2 Ch22 (implementation stages); V4 Ch20 for model-specific adaptation | Product/delivery staging belongs in Volume II developer guide; model-training/recovery steps belong in Volume IV capstone. |
| Stage 0 — Define the demonstrator | **MERGE** | V2 Ch22 §§1–2; V4 Ch20 service scope | Preserve narrow scope deliverables; align with existing V2 Ch22 synthetic corpus. |
| Stage 1 — Evidence and document foundation | **MERGE** | V2 Ch22 §§2–3; V2 Ch3/Ch5 | Align with V2 source registration/parsing/evidence; avoid duplicate parse pipeline tutorial. |
| Stage 2 — Policy and claim ontology slice | **MERGE** | V2 Ch22 §4/§6; V4 Ch3 | Link ontology/task contract; keep insurance slice names consistent. |
| Stage 3 — Semantic extraction and graph assembly | **MERGE** | V2 Ch22 §§4–6; V4 Ch20 | Preserve extraction/validation/graph assembly flow; update to target contracts. |
| Stage 4 — Claims specialist experience | **MERGE / RETAIN** | V2 Ch22 §7/§8; IKI internal blueprint | Keep reviewable claim package/workbench view; detailed product UX remains internal unless approved. |
| Stage 5 — Controlled production integration | **MERGE** | V2 Ch18 / Ch22 §§10–11; V4 Ch16 / Ch18 | Align deployment/security/routing; keep implementation-status labels and do not claim production readiness. |
| §10.1 Product KPIs | **MERGE** | V2 Ch22 §10; V4 Ch14 / Ch16 | Map product KPIs to target evaluation/economics metrics; avoid duplicate KPI tables. |

## B.7 Part VII — Worked artifacts, design rules, positioning

| Source section | Disposition | Target | Action / overlap notes |
|---|---|---|---|
| §11 Example: from documents to a reviewable claim graph | **MERGE / REWRITE** | V2 Ch22 capstone (and aligned with V2 Ch20 if temporal/regulatory) | Use the canonical insurance case; avoid adding a third case identity. |
| §11.1 Source set | **REWRITE** | V2 Ch22 §2 fixtures; canonical case registry | Reconcile policy/schedule/endorsement IDs and effective dates with Volume II/IV cases. |
| §11.2 Local assertions | **MERGE** | V2 Ch22 §§4–5 | Align with candidate assertion/evidence contract; remove duplicate schema definitions. |
| §11.3 Cross-document assembly | **MERGE** | V2 Ch22 §6; cross-ref V2 Ch8/Ch9 | Preserve resolution/conflict handling; reference GraphLab/ontology projection chapters. |
| §11.4 Illustrative graph | **MERGE / UPDATE** | V2 Ch22 §6/§7 diagram | Update figure to match target contracts and shared diagram style; keep only if it adds value beyond Volume II figures. |
| §12 Design rules and anti-patterns | **MERGE** | V2 Ch22 §13; V4 Ch18/Ch14 common mistakes | Consolidate; do not duplicate Volume II/IV common-mistake sections. |
| §12.1 Rules | **MERGE** | V2 Ch22 §13; shared editorial contract | Merge unique insurance design rules; align with shared candidate/accepted assertion terminology. |
| §12.2 Anti-patterns | **MERGE** | V2 Ch22 §13; V4 Ch18 | Keep insurance-specific anti-patterns; drop generic duplicates. |
| §13 Positioning and expansion | **REWRITE / RETAIN** | Short Volume II insurance product overview; Ontony internal blueprint | Keep full positioning/expansion internal; extract only neutral scope/positioning needed to introduce the Volume II insurance case. |
| §13.1 Internal product statement | **RETAIN / REWRITE** | Ontony internal blueprint; short V2 overview | Do not publish unapproved product strategy; rewrite to neutral system scope if used. |
| §13.2 What makes the approach distinctive | **REWRITE** | V2 Ch22 / V2 Ch1; Volume III cross-ref | Keep evidence/governance differentiation; remove marketing tone. |
| §13.3 Expansion path | **REFERENCE / RETAIN** | Volume III cross-ref; Ontony roadmap | Mention expansion only as design context; keep detailed roadmap internal. |
| Conclusion — The right first promise | **ARCHIVE / RETAIN** | Ontony internal blueprint; optional V2 closing note | Do not duplicate an IKI conclusion in Volume II; retain internal product narrative. |
| Appendix A — Glossary | **MERGE** | Series shared glossary; V2/V4 appendices if needed | Reconcile terms with shared vocabulary (`evidence`, `candidate assertion`, `accepted assertion`, epistemic status). |
| Appendix B — Research and implementation references | **RETAIN / REFERENCE** | Ontony pinned references; Volume II/IV references | Keep internal repository links in Ontony; publish only stable public references with pinned IDs. |

---

# C. Cross-cutting consolidation issues

1. **Canonical insurance case identity.** Volume II Ch22 uses `synthetic-home-flood-v1` (`POL-001`), Volume IV Ch20/V4 uses `doc-00421` (Northstar Manufacturing), the Ontony field guide uses `scenario-0042`/`PHI` and other graph-first IDs, and IKI uses `P-100`/ACME Warehousing. Before copying examples, define one canonical synthetic case per volume or a shared case registry with explicit cross-volume mapping; do not publish contradictory policy/location/entity IDs as if they were the same case.
2. **Terminology contract.** Standardize `source evidence`, `semantic proposal`, `candidate assertion`, `accepted assertion`, `epistemic status`, `silver/gold`, `recorded result`, `reproduced result`, `design-only`, `contract-only`, and `implemented/test-backed` across Volumes I–IV and the companion. Reuse the shared chapter contract's evidence labels.
3. **Recorded research vs reproduced result.** The Qwen3-4B graph-first experiment is a recorded, frozen synthetic result. Preserve its exact revision/report/manifest links in Volume IV Ch14/Ch20 and Ontony; never turn it into a generic model-performance claim. Use the same rule for Volume II Ch19 experimental claims.
4. **Companion boundary.** Remove generic Transformer/tokenization/SLM/fine-tuning explanations from Volumes I–IV and point to `LLMs as a Rail Yard — Explained Visually`. Volume I points to the companion for model internals and prompting/fine-tuning; Volume II points for specialized SLMs/parallel-model interpretation; Volume IV points for tokenization, architecture, optimization, fine-tuning, distillation, MoE, and model evaluation.
5. **Tool and vendor volatility.** Data Designer, Curator, package versions, hosted endpoints, and dataset recipes are version-sensitive. Keep them as optional pinned tool notes/appendices/examples with documented-walkthrough status, not as core architecture; do not copy internal paths or private inventory details.
6. **Rights and private data.** Keep private dataset recipes, restricted page images, internal links, and product blueprint positioning in Ontony or approved appendices. Preserve the source-rights gate from Volume II Ch7 and Volume IV Ch10/Ch18.
7. **Shared architecture figure/glossary.** Add one shared architecture diagram and shared glossary/terminology table in the series shared area before migrating prose; use them as the source of truth for component names, authority boundaries, and cross-volume links.

# D. Recommended migration sequence from this inventory

1. Freeze the shared terminology/case-ID decisions and update the series shared contract.
2. Migrate `LLMs as a Rail Yard — Explained Visually` companion and publish cross-reference anchors (Phase 1).
3. Merge the field-guide insurance vertical slice, graph-first method, and Qwen case study into Volume IV (Phase 2); remove duplicate generic SLM/Transformer material.
4. Merge IKI's insurance application narrative, ontology/evidence summaries, workbench, governance, and staged implementation into Volume II (Phase 3); retain IKI as internal product blueprint in Ontony.
5. Resolve the Volume II/IV insurance case identity and add cross-volume links to Volume I and Volume III.
6. Run the publication validation gates and compare migrated text against these source blobs before deprecating source entry points.
