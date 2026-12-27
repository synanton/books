# Ontology and Knowledge Graph Engineering in Practice

A standalone four-book series produced from the research collection in `synanton/`, the pinned Synanton project checkouts, and a product-oriented field guide to the enterprise context ecosystem.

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

A practical guide to multimodal parsing, ontology and task contracts, schema-guided extraction, specialized SLM selection, large-model teacher supervision, programmatic labeling, human review, active learning, dataset lineage, synthetic augmentation, LoRA/QLoRA, distillation, evaluation, model registries, inference routing, drift monitoring, and privacy/governance. The continuous case study is synthetic commercial-insurance policy and endorsement processing. Research, vendor cases, engineering recommendations, and design-only examples are clearly distinguished.

## Companion: LLM Explained Visually

**From Tokens to Specialized Small Language Models**

A standalone companion explaining the model-level mechanisms used across the series: tokenization, embeddings/positional information, Transformer blocks, attention/QKV, KV cache, MHA/MQA/GQA, memory-aware optimization, quantization/pruning, distillation, LoRA/QLoRA, attention-head specialization, and compact-model design. It is independently readable and owns model-internals teaching; the four volumes link to it rather than duplicating those tutorials. See [`../companions/llm-explained-visually/book.md`](../companions/llm-explained-visually/book.md) and its [`editorial contract`](../companions/llm-explained-visually/editorial-contract.md).

## Shared identity, terminology, and evidence contracts

The series uses three shared, versioned contracts as the source of truth for cross-volume consistency:

- [`shared/identity-registry.md`](shared/identity-registry.md) and [`shared/identity-registry.json`](shared/identity-registry.json) — canonical scenario/policy/document/claim identities, aliases, and historical references. Legacy identifiers are registered, not silently replaced.
- [`shared/terminology-and-evidence-contract.md`](shared/terminology-and-evidence-contract.md) — frozen meanings for evidence spans, source coordinates, candidate assertions, accepted assertions, provenance, validation status, and recorded versus reproduced results.
- [`shared/evidence-status.md`](shared/evidence-status.md) and [`shared/chapter-contract.md`](shared/chapter-contract.md) — claim-evidence/execution labels, editorial structure, citations, and tone.

## Reading order

Volume I introduces semantic standards and the basic knowledge-graph concepts. Volume II assumes familiarity with software development but explains domain and knowledge-engineering concepts as they arise. Volume III assumes basic API, data, and LLM familiarity and links back to Volume I standards rather than repeating them. Volume IV assumes basic ML and document-processing familiarity, links to the ontology and context foundations in Volumes I–III, and develops the supervised learning and operational lifecycle in depth. The **LLM Explained Visually** companion supplies optional model-internals background (tokenization, attention, KV cache, tuning/optimization mechanics) for readers who want the underlying model theory without duplicating it in the volumes. Readers new to enterprise context products can start with Volume III Part I and the Northstar labs; readers already comfortable with semantic standards may read Volume II independently.

## Publication status

All four volumes and the companion are **technical drafts** until their source, example, consistency, and publication gates pass. Example execution claims are centralized in `examples/generic-insurance/verification.json`, `examples/enterprise-context-ecosystem/VERIFICATION.md`, the product status registry `knowledge-base/products/product-status.json`, and the relevant project-sidebar verification records. The Volume II insurance developer walkthrough requires its own pinned, executable end-to-end evidence before any step is labelled Verified. Cloud product quick starts in Volume III are documented walkthroughs unless explicitly marked tested.
