# From Documents to Trusted Knowledge

## Building, Testing, and Improving Domain-Specific AI Knowledge Systems

**Volume II of Ontology and Knowledge Graph Engineering in Practice**  
**Status:** Technical draft

### Audience

Software developers, solution architects, data engineers, and technical reviewers who want to build reliable knowledge applications. Readers do not need prior expertise in insurance, ontologies, or knowledge graphs; technical terms are introduced through practical examples.

### Promise

Explain how to turn business documents and datasets into reliable, searchable, evidence-backed knowledge—and how to test, govern, and maintain that knowledge as sources change.

The book uses an insurance knowledge application as its continuous practical example, then compares Geography, Genealogy, and technical-documentation domains to show what can be reused and what must remain domain-specific.

The central engineering idea is that a complete experiment is defined and evaluated as a whole, while individual processing stages remain replaceable behind explicit contracts. The book connects that method to the full knowledge lifecycle: source identity, evidence, semantic interpretation, ontology governance, graph construction, retrieval, and change management.

### Reading approach

Start with the business problem, introduce concepts in plain language, then explain the Synanton component and implementation. Each chapter should distinguish:

- What problem the developer is solving.
- The general engineering concept.
- How Synanton addresses it.
- What is implemented and test-backed.
- What is a recorded experiment, a contract, or a proposed capability.

Volume I remains the standards-first introduction to RDF, RDFS, SKOS, OWL 2, SPARQL, SHACL, and PROV-O. Volume II should not repeat those foundations unnecessarily.

### Contents

### Part I — Why AI needs trustworthy knowledge

1. [Why AI Gets Company Information Wrong](chapters/01-vision-evidence-ledger.md)
2. [From Document Search to Governed Knowledge](chapters/02-authority-component-responsibilities.md)
3. [Documents, Sources, and Evidence](chapters/03-scep-document-evidence-contracts.md)

### Part II — Turning documents into meaning

4. [Understanding Domain Meaning](chapters/04-ontony-semantic-tracks.md)
5. [Reading Documents and Preserving Their Structure](chapters/05-chunking-table-evidence.md)
6. [Finding Facts, Entities, and Relationships](chapters/06-semantic-extraction-interpretation.md)
7. [Human Review, Source Rights, and Uncertainty](chapters/07-teacher-hitl-source-rights.md)

### Part III — Connecting and governing knowledge

8. [From Evidence to Knowledge Graphs](chapters/08-graphlab-g0-document-graphs.md)
9. [Different Views of the Same Knowledge](chapters/09-g1-projections-registries.md)
10. [Queries, Retrieval, and Evidence Paths](chapters/10-v1-q0-h0-research.md)
11. [Replacing Components Without Losing Control](chapters/11-ontony-graphlab-adapter-lab.md)
12. [From Individual Components to a Complete System](chapters/12-canonical-construction-integration-gaps.md)

### Part IV — Keeping knowledge correct over time

13. [Prepared Knowledge for Applications](chapters/13-materialized-projections-signatures.md)
14. [What Changes When a Source Changes?](chapters/14-incremental-invalidation-rebuild.md)
15. [Time, Versions, and Historical Truth](chapters/15-versions-bitemporal-knowledge.md)
16. [Security and Access to Derived Knowledge](chapters/16-security-derived-knowledge.md)
17. [Searching and Asking Questions with Evidence](chapters/17-ontology-retrieval-enterprise-rag.md)
18. [Storage, Deployment, and Operational Readiness](chapters/18-storage-deployment-readiness.md)

### Part V — Build it: the insurance knowledge application

19. [What the Experiments Actually Demonstrate](chapters/19-experimental-evidence.md)
20. [Capstone: From Insurance Policy to Evidence-Backed Answer](chapters/20-regulatory-change-capstone.md)
21. [Parallel Models, Independent Evidence, and Semantic Fusion](chapters/21-parallel-ontology-specialized-slms.md)
22. [Developer Guide: Build an Insurance Knowledge System](chapters/22-insurance-developer-guide.md)

### Part VI — Applying the method to other domains

Use the insurance example as the detailed walkthrough. Use Geography, Genealogy, and technical documentation as shorter portability cases, with explicit differences in vocabulary, relationships, source structure, validation, and evaluation.

## Companion reference: model internals

Volume II owns the Synanton knowledge lifecycle, evidence, authority boundaries, and application workflows. For specialized-model and parallel-model fundamentals—tokenization, Transformer architecture, attention/KV cache, optimization, fine-tuning, distillation, and evaluation mechanics—use the standalone companion [**LLMs as a Rail Yard — Explained Visually**](../../companions/llm-explained-visually/book.md) ([editorial contract](../../companions/llm-explained-visually/editorial-contract.md)). The companion and this volume keep distinct ownership: model internals versus governed knowledge application.

## Evidence convention

Volume II uses “Verified”, “Adapted”, and “Proposed” as **developer-walkthrough workflow labels** for the tutorial path: Verified was executed against a pinned revision with recorded environment and test evidence; Adapted uses existing components but requires tutorial-specific integration; Proposed identifies target behavior not yet implemented. These workflow labels supplement—and do not replace—the shared claim evidence labels in [`../shared/evidence-status.md`](../shared/evidence-status.md): in particular **Implemented/test-backed**, **Recorded result**, **Reproduced result**, **Contract-only**, and **Design-only**. Do not equate a closed issue, design contract, or successful component test with an end-to-end production capability.

The existing chapter files retain their original technical scope while this index reframes their teaching order and reader journey. Chapter titles and content should be reconciled in subsequent editorial passes; do not silently claim that all legacy chapter text has already been rewritten to match these new titles.

## Shared series contracts

- Identity and alias rules for synthetic insurance scenarios, policies, documents, and claims: [`../shared/identity-registry.md`](../shared/identity-registry.md).
- Frozen terminology, evidence-span/coordinate rules, candidate/accepted assertion semantics, and provenance/validation statuses: [`../shared/terminology-and-evidence-contract.md`](../shared/terminology-and-evidence-contract.md).
- Evidence and verification labels: [`../shared/evidence-status.md`](../shared/evidence-status.md).

Within this volume, use the qualified form (`<scenario_id>:<entity_type>:<local_id>`) when a reference crosses scenarios or volumes; local document/policy IDs remain valid in native records.
