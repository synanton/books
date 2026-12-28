# Ontology and Knowledge Graph Engineering in Practice

A standalone four-volume series plus the **LLMs as a Rail Yard — Explained Visually** companion, produced from the research collection in `synanton/`, the pinned Synanton project checkouts, and a product-oriented field guide to the enterprise context ecosystem.

This series is separate from the three-volume publication proposed in `ebook_plan.md`; that earlier plan is unchanged.

## Volume I

**From Documents to Trustworthy Knowledge Graphs: A Standards-Based Engineering Demo**

A progressive, offline, standards-first book. Its synthetic insurance capstone uses RDF/RDFS, SKOS, OWL 2, SPARQL, SHACL, and PROV-O. Optional sidebars compare the generic patterns with public GraphLab and Ontony research fixtures.

## Volume II

**From Documents to Trusted Knowledge: Building, Testing, and Improving Domain-Specific AI Knowledge Systems**

An accessible but technically deep engineering book. It starts with familiar business problems, explains concepts in plain language, and then shows how Synanton addresses them. Its continuous worked example is a synthetic insurance knowledge application, from source-document ingestion through semantic interpretation, validation, graph construction, search, evidence-backed answers, and policy revision.

A companion [Insurance Developer Guide](volume-2-synanton/chapters/22-insurance-developer-guide.md) provides the practical implementation path. It must distinguish verified examples, adapted integrations, and proposed capabilities. The guide is not evidence that the full insurance pipeline already exists.

Insurance is the deep case study. Geography, Genealogy, and technical documentation are portability examples showing how shared source/evidence, execution, provenance, and evaluation capabilities can support different domain-specific vocabularies and validation rules.

The Experiment Factory is taught as a practical method: define a complete experiment, pin its inputs and stage implementations, preserve artifacts, compare replaceable components, and evaluate against independent expected results. The book does not claim an already deployed end-to-end SCEP → Ontony → Syntology → GraphLab → Platform insurance pipeline.

## Volume III

**Enterprise Context Ecosystem: Products, Architecture, and Practical Engineering for AI-Ready Knowledge**

A product-oriented field guide for newcomers, architects, and engineers. It distinguishes semantic layers, catalogs, ontologies, knowledge graphs, context engines, RAG, and operational action models; reviews Databricks, Snowflake, Palantir, AWS, Google Cloud, Microsoft Fabric, Neo4j, NVIDIA, dbt, Atlassian, and open-source/composable alternatives with a common template (overview, architecture, quick start, pros/cons, limitations, interoperability, fit, exercises); and provides the offline synthetic Northstar labs in `examples/enterprise-context-ecosystem/`. Product status is date-scoped and must be revalidated before release.

## Volume IV

**Domain Adaptive Intelligence: Engineering Domain-Specific Document Intelligence with Specialized Models, Expert Feedback, and Controlled Learning**

A practical guide to multimodal parsing, ontology and task contracts, schema-guided extraction, specialized SLM selection, large-model teacher supervision, programmatic labeling, human review, active learning, dataset lineage, synthetic augmentation, LoRA/QLoRA, distillation, feedback-driven adaptation, evaluation, model registries, inference routing, drift monitoring, and privacy/governance. New Chapter 21 synthesizes human correction, teacher–student pseudo-labeling, verifier-guided critique, multi-agent review, preference optimization, and verifier-driven adaptation into an evidence-linked feedback-to-release lifecycle. The continuous case study is synthetic commercial-insurance policy and endorsement processing. Research, vendor cases, engineering recommendations, and design-only examples are clearly distinguished.

## Companion: LLMs as a Rail Yard — Explained Visually

**From Tokens to Specialized Small Language Models**

A standalone companion explaining the model-level mechanisms used across the series: tokenization, embeddings/positional information, Transformer blocks, attention/QKV, KV cache, MHA/MQA/GQA, memory-aware optimization, quantization/pruning, distillation, LoRA/QLoRA, attention-head specialization, and compact-model design. It is independently readable and owns model-internals teaching; the four volumes link to it rather than duplicating those tutorials. See [`../companions/llm-explained-visually/book.md`](../companions/llm-explained-visually/book.md) and its [`editorial contract`](../companions/llm-explained-visually/editorial-contract.md).

## Series map (reader-facing)

| Publication | Primary role | Start here | Prerequisites / companion use |
|---|---|---|---|
| **Volume I — From Documents to Trustworthy Knowledge Graphs** | Standards-first knowledge representation, evidence coordinates, ontology interpretation, validation, provenance, and graph construction | [Index](volume-1-generic-demo/index.md) · Chapters 1–5 | Basic data modeling; use the **LLMs as a Rail Yard — Explained Visually** companion only if you want model-internals background |
| **Volume II — From Documents to Trusted Knowledge** | Synanton authority boundaries, SCEP/Ontony/GraphLab contracts, teacher/HITL/source rights, projections, retrieval, security, experimental evidence ledger, and the insurance developer guide | [Index](volume-2-synanton/index.md) · Chapters 1–3 and 22 for the application path | Volume I concepts; **LLMs as a Rail Yard — Explained Visually** for specialized-model/parallel-model mechanics; Volume IV for model adaptation |
| **Volume III — Enterprise Context Ecosystem** | Product landscape, enterprise context architecture, semantic/operational layers, governance, agent integration, and governed actions | [Index](volume-3-enterprise-context-ecosystem/index.md) · Part I then product chapters and Part III | Basic API/data/LLM familiarity; Volume I for semantic foundations; companion for model background |
| **Volume IV — Domain Adaptive Intelligence** | Domain-adaptation task/data/model lifecycle, SLM selection, teachers, review, datasets, fine-tuning/distillation, feedback-driven adaptation, evaluation, registry, routing, drift, security, and capstone | [Index](volume-4-domain-adaptive-intelligence/index.md) · Chapters 1–6, then Chapters 8–14 and 21 for the feedback-to-release lifecycle | Volume II acceptance/evidence boundaries; **LLMs as a Rail Yard — Explained Visually** for tokenization/attention/optimization/fine-tuning/distillation fundamentals |
| **LLMs as a Rail Yard — Explained Visually** | Standalone model-internals companion: tokenization/multimodal representations, embeddings/positions, Transformer blocks, attention/QKV/KV cache, optimization, quantization/pruning, distillation, LoRA/QLoRA, head specialization, SLM design/evaluation | [Book](../companions/llm-explained-visually/book.md) · [Editorial contract](../companions/llm-explained-visually/editorial-contract.md) | Independently readable; links to the volumes for semantic, application, enterprise, and adaptation ownership |

### Representative reader journeys

1. **Evidence-grounded extraction:** Volume I Chapters 5, 7–11 (source/evidence coordinates, proposals, ontology interpretation, validation) → Volume II Chapters 3, 5–6, 22 (SCEP/Ontony contracts and insurance application) → Volume IV Chapters 3, 5, 14 (task contracts, extraction, evaluation); optional **LLMs as a Rail Yard — Explained Visually** Chapters 2, 12, 14, 16 for model internals.
2. **Model adaptation and experiment audit:** **LLMs as a Rail Yard — Explained Visually** Chapters 2, 8, 12–16 (mechanisms and specialization) → Volume IV Chapters 6, 10, 12–16 (selection, data, adaptation, evaluation, registry, routing) → Volume II Chapter 19 (evidence-ledger boundaries and recorded results). The Phase 2 Qwen v0.8 development run and Volume IV Chapter 14 frozen QLoRA v0.1 case study are distinct recorded experiments.
3. **Insurance knowledge application:** Volume II Chapters 1, 22 (business scenario, canonical `POL-001` fixture, `scn-v2-iki-warehouse-v1` variant, lifecycle, workbench) → Volume II Chapters 7, 16–17 (authority, security, workbench queries) → Volume IV Chapter 20 (adaptive-service capstone); Volume I provides standards/evidence foundations.
4. **Enterprise context and governed agents:** Volume III Chapters 1–4, 17–22 (context architecture, security, agent integration, governed actions) → Volume II Chapters 2, 7, 16 (component authority, human review, authorization boundary); **LLMs as a Rail Yard — Explained Visually** supplies model background without defining authorization or action semantics.
5. **Feedback-driven model improvement:** Volume IV Chapters 8–10 (labeling, review, dataset lineage) → Chapters 12–14 (SFT, distillation, evaluation) → Chapter 21 (human/automatic feedback, verifier and preference methods) → Chapter 15/17 (registry, release, periodic learning). Volume II Chapter 7 supplies the application-level authority boundary; the companion supplies model-internals mechanics.

## Shared identity, terminology, and evidence contracts

The series uses three shared, versioned contracts as the source of truth for cross-volume consistency:

- [`shared/identity-registry.md`](shared/identity-registry.md) and [`shared/identity-registry.json`](shared/identity-registry.json) — canonical scenario/policy/document/claim identities, aliases, and historical references. Legacy identifiers are registered, not silently replaced.
- [`shared/terminology-and-evidence-contract.md`](shared/terminology-and-evidence-contract.md) — frozen meanings for evidence spans, source coordinates, candidate assertions, accepted assertions, provenance, validation status, and recorded versus reproduced results.
- [`shared/evidence-status.md`](shared/evidence-status.md) and [`shared/chapter-contract.md`](shared/chapter-contract.md) — claim-evidence/execution labels, editorial structure, citations, and tone.

## Reading order

Volume I introduces semantic standards and the basic knowledge-graph concepts. Volume II assumes familiarity with software development but explains domain and knowledge-engineering concepts as they arise. Volume III assumes basic API, data, and LLM familiarity and links back to Volume I standards rather than repeating them. Volume IV assumes basic ML and document-processing familiarity, links to the ontology and context foundations in Volumes I–III, and develops the supervised learning and operational lifecycle in depth. The **LLMs as a Rail Yard — Explained Visually** companion supplies optional model-internals background (tokenization, attention, KV cache, tuning/optimization mechanics) for readers who want the underlying model theory without duplicating it in the volumes. Readers new to enterprise context products can start with Volume III Part I and the Northstar labs; readers already comfortable with semantic standards may read Volume II independently.

## Publication status

All four volumes and the companion are **technical drafts** until their source, example, consistency, and publication gates pass. Example execution claims are centralized in `examples/generic-insurance/verification.json`, `examples/enterprise-context-ecosystem/VERIFICATION.md`, the product status registry `knowledge-base/products/product-status.json`, and the relevant project-sidebar verification records. The Volume II insurance developer walkthrough requires its own pinned, executable end-to-end evidence before any step is labelled Verified. Cloud product quick starts in Volume III are documented walkthroughs unless explicitly marked tested.
