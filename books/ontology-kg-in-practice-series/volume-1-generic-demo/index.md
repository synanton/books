# From Documents to Trustworthy Knowledge Graphs

## A Standards-Based Engineering Demo

**Volume I of Ontology and Knowledge Graph Engineering in Practice**  
**Status:** Technical draft

### Audience

Developers, solution architects, ontology engineers, and technical leads.

### Promise

Build a small, reproducible insurance knowledge product from exact source evidence. Use open standards for representation and validation, keep semantic proposals separate from governed acceptance, and evaluate answers together with their citations.

### Companion example

The capstone artifacts live in `examples/generic-insurance/`. The core runtime is offline and requires neither a model provider nor a Synanton repository; initial dependency installation can require package-index access or a populated local package cache. Consult `verification.json` before treating any example as executed.

## Organization

The 18 chapters are grouped into five consecutive parts. Chapter numbering and reading order remain continuous from beginning to end; the parts provide thematic waypoints rather than a rigid runtime pipeline.

## Contents

### Part I — Foundations and knowledge modeling

Establish the conceptual vocabulary, standards, reference architecture, and requirements for the insurance knowledge product.

1. [Taxonomies, Ontologies, Graphs, and Assertions](chapters/01-taxonomies-ontologies-graphs.md)
2. [The Semantic Standards Toolkit](chapters/02-semantic-standards.md)
3. [A Reference Architecture for Trustworthy Construction](chapters/03-reference-architecture.md)
4. [Demo Brief and Competency Questions](chapters/04-demo-brief.md)

### Part II — Domain modeling and source evidence

Define the insurance domain model, then establish canonical source text, revisions, evidence coordinates, and lossless document/table evidence.

5. [Canonical Text, Revisions, and Evidence Coordinates](chapters/05-canonical-evidence.md)
6. [Engineering the Insurance Taxonomy and Ontology](chapters/06-taxonomy-ontology-design.md)
7. [Lossless Chunking and Table Evidence](chapters/07-chunking-table-evidence.md)
8. [Source-Level Semantic Proposals](chapters/08-semantic-proposals.md)
9. [Ontology Slicing and Interpretation](chapters/09-ontology-interpretation.md)

### Part III — Identity, normalization, and validation

Resolve references and validate semantic proposals against structural and domain constraints.

10. [Reference Resolution and Identity](chapters/10-reference-resolution-identity.md)
11. [Validation, Disposition, and Bounded Correction](chapters/11-validation-disposition.md)

### Part IV — Provenance, retrieval, and evaluation

Make graph assertions traceable, queryable, and measurable against evidence-backed expectations.

12. [Provenance-Bearing Graph Projection](chapters/12-provenance-graph-projection.md)
13. [SPARQL and Evidence-Backed Retrieval](chapters/13-sparql-evidence-retrieval.md)
14. [Evaluating the Whole Pipeline](chapters/14-pipeline-evaluation.md)

### Part V — Adaptation, normalization, and compositional graphs

Examine model adaptation, canonical semantic normalization, reproducible knowledge evolution, and the extension from local graphlets to larger knowledge graphs.

15. [Prompting, Fine-Tuning, and Generalization](chapters/15-prompting-fine-tuning.md)
16. [Capstone: Reproducible Knowledge Evolution](chapters/16-capstone-evolution.md)
17. [Canonical Semantic Normalization for Efficient Information Extraction](chapters/17-canonical-semantic-normalization.md)
18. [From Local Graphlets to Compositional Knowledge Graphs](chapters/18-local-graphlets-compositional-knowledge-graphs.md)

## Companion reference: model internals

This volume explains knowledge representation, semantic standards, evidence, validation, and graph construction—not Transformer internals. For tokenization, embeddings, attention/QKV, KV cache, quantization/pruning, distillation, LoRA/QLoRA, and head-specialization fundamentals, use the standalone companion [**LLMs as a Rail Yard — Explained Visually**](../../companions/llm-explained-visually/book.md) ([editorial contract](../../companions/llm-explained-visually/editorial-contract.md)). Model-internals teaching belongs to that companion so this volume stays focused on trustworthy knowledge engineering.

## Evidence convention

Source IDs resolve in each chapter’s references and in `knowledge-base/sources/source-catalog.jsonl`. See `../shared/evidence-status.md` for claim and execution labels.
