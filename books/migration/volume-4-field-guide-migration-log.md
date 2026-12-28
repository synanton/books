# Volume IV Migration Log: Ontology-Driven Insurance SLMs

**Source:** `synanton/ontony`, `docs/books/ontology-driven-insurance-slm/book.md`  
**Source revision:** `fefd14f39fb23385ab80c0dddba63e01ab15c3c9` (`origin/main`)  
**Source blob SHA-256:** `75c38794a75f8c92703dc57814a74697c0c01073`  
**Target:** `synanton/books`, `books/ontology-kg-in-practice-series/volume-4-domain-adaptive-intelligence/`  
**Inventory basis:** [`source-inventory.md`](source-inventory.md)  
**Scope:** controlled Volume IV migration only; Volume II/companion consolidation is separate.

The source manuscript remains intact in Ontony. This log records the disposition of every source section so omissions and rewritten claims can be reviewed before deprecating the field-guide entry point.

## Disposition legend

| Code | Meaning |
|---|---|
| **MIGRATED** | Unique material was moved into Volume IV, usually rewritten to the target's voice and contracts. |
| **CONSOLIDATED** | Source material was merged into an existing Volume IV section without copying duplicate prose. |
| **REWRITTEN** | The idea was retained but adapted to the target's contracts/evidence rules/canonical case. |
| **REFERENCED** | Only a reference/link remains; source text is not copied into Volume IV. |
| **EXCLUDED** | Duplicate, tool-specific, stale, or unapproved material is not migrated; retained in source history. |

## Source-section dispositions

### Front matter and Part I — research frame

| Source section | Disposition | Destination / note |
|---|---|---|
| Preface; Who this is for; one-sentence thesis; How to use this book | **REFERENCED** | Volume IV preface/index; no duplicate preface copied; source retained in Ontony. |
| Part I intro; §1 What Problem Are We Solving? | **CONSOLIDATED** | Ch1 systems view/authority boundary; insurance framing merged concisely. |
| §1.1 What the model does | **CONSOLIDATED** | Ch1 evidence/authority and Ch3 candidate-vs-accepted contract. |
| §1.2 What is deferred | **CONSOLIDATED** | Ch1/Ch2/Ch4 scope boundaries; claims/FNOL and universal ontology explicitly deferred. |
| §2 The Insurance Vertical Slice | **MIGRATED / REWRITTEN** | Ch3 “Insurance vertical slice and assertion qualifiers”. |
| §2.1 A small ontology slice | **MIGRATED / REWRITTEN** | Ch3 bounded slice table + shared identity/terminology contracts; formal standards linked to Volume I. |
| §2.2 Example assertion envelope | **CONSOLIDATED** | Ch3/Ch5 existing candidate/evidence examples; no incompatible duplicate schema introduced. |
| §2.3 Abstention is a first-class outcome | **CONSOLIDATED** | Ch3 explicit outcome rules, Ch5 statuses, Ch14 selective prediction. |
| §3 The Controlled Experiment | **CONSOLIDATED** | Ch14 evaluation design; used as source for recorded-case-study framing. |
| §3.1 Metrics that matter | **CONSOLIDATED** | Ch14 metric definitions/denominators (ontology/evidence/value/status separated). |
| §3.2 Leakage controls | **CONSOLIDATED** | Ch10 grouping/splits/lineage + Ch18 preflight checklist. |

### Part II — foundations and toolchain

| Source section | Disposition | Destination / note |
|---|---|---|
| §4 Foundations: SLMs and Ontology-Driven Processing | **REFERENCED / EXCLUDED** | Generic model internals are delegated to the companion **LLMs as a Rail Yard — Explained Visually**; not duplicated in Volume IV. |
| §4.1 What an SLM is | **REFERENCED** | Companion book + Ch6 model-role selection; no generic tutorial copied. |
| §4.2 Inference, training and fine-tuning | **REFERENCED** | Companion book + Ch12/Ch13; no duplicate Transformer/fine-tuning tutorial. |
| §4.3 Prompting, structured output and ontology conditioning | **CONSOLIDATED** | Ch3 task contracts + Ch5 schema-guided extraction + Ch6 model roles; capability limits only. |
| §4.4 From text to semantic assertions | **CONSOLIDATED** | Ch3/Ch5 candidate/evidence/status semantics and Volume II proposal→assertion boundary reference. |
| §4.5 Why evidence, qualifiers and abstention matter | **MIGRATED / CONSOLIDATED** | Ch3 qualifier/polarity/modality/temporal/jurisdiction rules. |
| §5 Tools and Architecture: The Enterprise SLM Toolchain | **REWRITTEN** | Ch1/Ch20 service boundaries + Ch6 roles; no Java application tutorial duplicated. |
| §5.1 Component responsibilities | **CONSOLIDATED** | Ch1/Ch20/Ch18 plus Volume II authority boundary; not claimed as implemented pipeline. |
| §5.2 Java-oriented architecture (diagram) | **EXCLUDED / REFERENCED** | Application-specific diagram retained in Ontony; Volume IV uses service lifecycle boundary rather than duplicating Java stack. |
| §5.3 What the Java developer owns | **REFERENCED** | Implementation guidance retained in Ontony/source; Volume II developer guide is the future destination per inventory. |
| §5.4 Choosing local versus hosted | **MIGRATED / REWRITTEN** | Ch6 “Local, hosted, and specialized model roles” + Ch16/Ch18 data-residency/approval boundaries. |

### Part III — data, contracts, provenance

| Source section | Disposition | Destination / note |
|---|---|---|
| §6 The Dataset Landscape | **MIGRATED / CONSOLIDATED** | Ch10 “Dataset portfolio, admission, and recipes”. |
| §6.1 Strata Insurance Corpus | **MIGRATED / CONSOLIDATED** | Ch10 portfolio table (synthetic breadth; not ontology gold). |
| §6.2 GNOTHEIA Insurance v2 | **MIGRATED / CONSOLIDATED** | Ch10 portfolio table (blank outcomes are not negatives; claimant/policy grouping). |
| §6.3 ContractNLI | **MIGRATED / CONSOLIDATED** | Ch10 portfolio table (preserve official task; not insurance SFT gold). |
| §6.4 Policy-Structure-Pages | **CONSOLIDATED / REFERENCED** | Ch10 portfolio table marks gated/deferred structural track. |
| §6.5 Dataset admission checklist | **MIGRATED / CONSOLIDATED** | Ch10 admission checklist + Ch18 preflight. |
| §7 Contracts, Evidence, and Provenance | **CONSOLIDATED** | Ch3/Ch5 plus shared terminology/evidence contract; Volume II remains contract authority. |
| §7.1 Evidence is exact | **CONSOLIDATED** | Ch2/Ch5 evidence spans + shared coordinate contract; exact vs containment separated. |
| §7.2 Qualified assertions | **CONSOLIDATED** | Ch3 qualifier rules and candidate semantics. |
| §7.3 Label origin is not correctness | **CONSOLIDATED** | Ch8/Ch9/Ch10/Ch14 label-status and origin separation; shared evidence labels. |

### Part IV — graph-first corpus method

| Source section | Disposition | Destination / note |
|---|---|---|
| §8 The Graph-First Principle | **MIGRATED / REWRITTEN** | Ch11 “Graph-first corpus construction: scenario truth before documents”. |
| §8.1 Keep the first graph small | **CONSOLIDATED** | Ch11 graph-first method + Ch3 bounded slice. |
| §8.2 One graph, two document styles | **REWRITTEN** | Ch11 multi-template rendering guidance. |
| §8.3 Preserve fact-to-text provenance during rendering | **MIGRATED** | Ch11 sidecar fact/span provenance rule + Ch15 registry lineage. |
| §8.4 From graph facts to Ontony assertions | **REWRITTEN** | Ch11 candidate/assertion mapping aligned with Ch5 contract; no unvalidated admission. |
| §8.5 Example JSONL training record | **REWRITTEN** | Ch11 input/target/provenance example; no legacy schema copied. |
| §8.6 Model request and response | **REWRITTEN** | Ch11 input separation guidance; hidden graph/gold excluded from prompt. |
| §8.7 Reuse existing datasets selectively | **CONSOLIDATED** | Ch10/Ch11 portfolio + “scenario inspiration, not gold” rule. |
| §8.8 Minimize human effort without pretending there is no validation | **CONSOLIDATED** | Ch9/Ch11/Ch14 validation-budget/evaluation gates. |
| §8.9 Splits that test semantic recovery, not template memorization | **CONSOLIDATED** | Ch10/Ch11 scenario and template-lineage held-out splits. |
| §8.10 What confirms the PoC? | **REWRITTEN** | Ch14 evaluation questions + Ch11 “controlled PoC generator” boundary. |
| §8.11 What this approach does—and does not—prove | **CONSOLIDATED** | Ch11/Ch14/Ch20 explicit synthetic-genericity limitation. |
| §8.12 Generate scenarios first; render documents second | **MIGRATED** | Ch11 core scenario-first workflow. |
| §8.13 Derive positive, negative, and unknown matches from scenario truth | **MIGRATED** | Ch11 three-way label derivation and unknown≠negative rule. |
| §8.14 Use the inventory to design original template families | **REWRITTEN** | Ch11 original template-family guidance; private inventory details excluded. |
| §8.15 Build variation into scenarios, not only wording | **CONSOLIDATED** | Ch11 structural variation + Ch11 controlled augmentation. |
| §8.16 Split by scenario lineage and hold out template families | **MIGRATED / CONSOLIDATED** | Ch11 split-before-rendering rule + Ch10 grouping. |
| §8.17 Validate the corpus factory before scaling | **MIGRATED** | Ch11 corpus-factory validation checks. |

### Part V — tools, worked example, evaluation, governance

| Source section | Disposition | Destination / note |
|---|---|---|
| §9 NVIDIA NeMo Data Designer | **REWRITTEN / REFERENCED** | Ch11 “Tool-assisted scenario design and extraction (optional examples)”; vendor/API details remain pinned source/tool notes. |
| §9.1 Install and configure | **EXCLUDED / REFERENCED** | Version-sensitive install commands not copied into core text; retained in source/tool note. |
| §9.2 A scenario schema | **CONSOLIDATED** | Ch11 scenario schema before document text. |
| §9.3 Preview before scale | **CONSOLIDATED** | Ch11/Ch14 preview-before-scale gate. |
| §9.4 Validation rules | **CONSOLIDATED** | Ch8/Ch11 deterministic validators. |
| §9.5 Optional LLM enrichment | **CONSOLIDATED** | Ch11 hidden-truth/LLM boundary; Ch7 teacher boundary. |
| §9.6 Data Designer anti-patterns | **CONSOLIDATED** | Ch11/Ch8 anti-pattern guidance. |
| §10 Bespoke Curator | **REWRITTEN / REFERENCED** | Ch8 “Tool-assisted extraction and curation (Bespoke Curator example)”; no core architecture lock-in. |
| §10.1 Install and choose a backend | **EXCLUDED / REFERENCED** | Version-sensitive commands retained in source/tool notes. |
| §10.2 A structured extraction program | **CONSOLIDATED** | Ch8 intermediate-DTO → deterministic-adapter boundary + Ch5 contract validation. |
| §10.3 Curation, not collection | **CONSOLIDATED** | Ch8 workflow and comparison discipline. |
| §10.4 Curator anti-patterns | **CONSOLIDATED** | Ch8 anti-pattern list (candidate≠gold, test tuning, contract version, cache). |
| §11 End-to-End Worked Example | **CONSOLIDATED / REWRITTEN** | Ch20 canonical capstone retained; legacy scenario not duplicated as a competing case. |
| §11.1 Scenario design | **REWRITTEN** | Ch20 canonical `doc-00421` fixture; legacy fixture recorded in identity registry/migration log. |
| §11.2 Document excerpt | **EXCLUDED / REFERENCED** | Source excerpt retained as historical research source; Ch20 uses canonical packet. |
| §11.3 Curator extraction and adapter | **CONSOLIDATED** | Ch20/Ch5 adapter and validation flow; canonical case used. |
| §11.4 Contract-shaped candidate output | **CONSOLIDATED** | Ch5/Ch20 existing contract examples; no duplicate legacy schema. |
| §11.5 Manifest | **CONSOLIDATED** | Ch15/Ch10/Ch20 manifests and lineage. |
| §12 Evaluation and Error Analysis | **CONSOLIDATED** | Ch14 existing evaluation/error taxonomy; source material merged only where additive. |
| §12.1 Compare like with like | **CONSOLIDATED** | Ch14 evaluation rules. |
| §12.2 Error taxonomy | **CONSOLIDATED** | Ch14 error taxonomy (reconciled). |
| §12.3 Ablation by label origin | **CONSOLIDATED** | Ch8/Ch10/Ch14 label-origin/ablation distinction. |
| §12.4 Economics | **CONSOLIDATED** | Ch16 cost/latency/economics + Ch14 cost per accepted correct result. |
| §13 Model Comparison Plan | **CONSOLIDATED / REWRITTEN** | Ch6 model-selection benchmark + new local/hosted role table. |
| §14 Governance and Checklists | **CONSOLIDATED / REWRITTEN** | Ch18 preflight/red flags + Ch15 registry gates. |
| §14.1 Non-negotiable boundaries | **CONSOLIDATED** | Ch1/Ch18 authority/approval boundaries. |
| §14.2 Preflight checklist | **MIGRATED** | Ch18 “Preflight and red flags for domain-adaptation runs”. |
| §14.3 Red flags | **MIGRATED** | Ch18 red-flag list. |

### Part VI — Qwen PoC and next research cycle

| Source section | Disposition | Destination / note |
|---|---|---|
| §15 The First Frozen Qwen Specialist | **MIGRATED AS RECORDED CASE STUDY** | Ch14 “Recorded case study: Qwen3-4B graph-first candidate matching”, with Ch15 registry note; source artifacts remain authoritative in Ontony. |
| §15.1 Experiment scope | **MIGRATED** | Ch14 case-study task scope and unknown rule. |
| §15.2 Training configuration and frozen identity | **MIGRATED** | Ch14 frozen identity table + Ch15 research-artifact registration. |
| §15.3 Validation diagnostics | **MIGRATED** | Ch14 validation table (in-distribution caveat). |
| §15.4 One-time sealed independent evaluation | **MIGRATED** | Ch14 sealed evaluation table, 60×3 scenario clustering warning. |
| §15.5 Evidence: exact equality is not containment | **MIGRATED** | Ch14 separate exact/containment/adapter-valid table + shared evidence contract. |
| §15.6 What the result supports—and what it does not | **MIGRATED** | Ch14 limitations and claim boundary. |
| §16 The Next Research Cycle | **REWRITTEN** | Ch14 “Research cycle after the recorded PoC” (**Design-only / planned**); full roadmap retained in Ontony. |
| §16.1 Build a fresh paired benchmark | **REWRITTEN** | Ch14 research cycle item 1. |
| §16.2 Challenge semantic robustness | **REWRITTEN** | Ch14 research cycle item 2. |
| §16.3 Version evidence localization independently | **REWRITTEN** | Ch14 research cycle item 3. |
| §16.4 Measure operational economics | **REWRITTEN** | Ch14 research cycle item 4 + Ch16. |
| §16.5 Test ontology portability | **REWRITTEN** | Ch14 research cycle item 5. |
| §16.6 Research decision gates | **REWRITTEN** | Ch14 research cycle item 6 (decision gates). |

### Appendices

| Source section | Disposition | Destination / note |
|---|---|---|
| Appendix A Dataset Quick Reference | **CONSOLIDATED / REFERENCED** | Ch10 dataset portfolio table; full dataset recipes remain source references. |
| Appendix B Tool Quick Reference (Data Designer/Curator) | **EXCLUDED / REFERENCED** | Version-sensitive commands not copied; Ch11/Ch8 conceptual workflows retained. |
| Appendix C Glossary | **CONSOLIDATED** | Shared terminology/evidence contract + Volume IV terms; no duplicate glossary added. |
| Appendix D Source Map | **REFERENCED** | Ontony research records; internal paths not published; pinned references only. |
| Appendix E Build and Review Notes | **EXCLUDED** | Superseded by `publishers/` build pipeline; retained in Git history. |
| Appendix F Dataset Recipes | **REWRITTEN / REFERENCED** | Ch10 admission/portfolio notes; full recipes remain source/Ontony references. |
| Appendix F.1 Strata recipe | **REWRITTEN / REFERENCED** | Ch10 Strata role/limitations; executable recipe source referenced. |
| Appendix F.2 GNOTHEIA recipe | **REWRITTEN / REFERENCED** | Ch10 GNOTHEIA role/grouping/blank-outcome warning. |
| Appendix F.3 ContractNLI recipe | **REWRITTEN / REFERENCED** | Ch10 ContractNLI preserve-official-task rule. |
| Appendix F.4 Policy-Structure-Pages recipe | **CONSOLIDATED / REFERENCED** | Ch10 gated/deferred entry. |
| Appendix G Troubleshooting (G.1–G.8) | **CONSOLIDATED** | Ch18 preflight/red flags, Ch8 tool cautions, Ch10 rights warnings, Ch14 evaluation cautions; duplicated troubleshooting not copied. |
| Appendix G.1 valid JSON but wrong assertions | **CONSOLIDATED** | Ch3/Ch14 schema-vs-semantic distinction. |
| Appendix G.2 model never abstains | **CONSOLIDATED** | Ch3/Ch5/Ch14 abstention/selective prediction. |
| Appendix G.3 validation vs test failure | **CONSOLIDATED** | Ch10/Ch14 leakage/split evaluation. |
| Appendix G.4 Data Designer expensive/unstable | **REFERENCED** | Ch11 tool caution; provider-specific detail remains source. |
| Appendix G.5 Curator output variance | **CONSOLIDATED** | Ch8 cache/lineage caution. |
| Appendix G.6 output looks like graph but is not | **CONSOLIDATED** | Ch3/Ch5 validation boundary; Volume II graph admission reference. |
| Appendix G.7 unclear dataset license | **CONSOLIDATED** | Ch10/Ch18 rights gate. |
| Appendix G.8 extraction loses evidence | **CONSOLIDATED** | Ch2/Ch4/Ch14 parsing/evidence failure taxonomy. |
| Appendix H Version and Compatibility Targets | **EXCLUDED / REFERENCED** | Source compatibility table is stale/version-pinned; compute budget and runtime pins live in project/reproducibility records. |

## Regression and traceability checks

- `publishers/audit_volume4_consistency.py` derives allowed Volume IV document IDs from `shared/identity-registry.json` and rejects retired/unregistered IDs.
- `publishers/tests/test_shared_contracts.py` checks registry invariants, historical conflicts, curated chapter identity usage, and shared terminology/evidence contract coverage.
- The source revision/blob hash above, the source-section table, and `source-inventory.md` preserve traceability after the source manuscript entry point is deprecated.
- Recorded Qwen results in Chapter 14 are linked to `[RES-ONTONY-QWEN-POC]` and explicitly labelled as recorded—not independently reproduced—with frozen identity, metrics, and limitations.
