# Synanton Knowledge Engineering

## Ontony, GraphLab, SCEP, and Governed Projections

**Volume II of Ontology and Knowledge Graph Engineering in Practice**  
**Status:** Technical draft

### Audience

Synanton contributors, ontology and knowledge engineers, solution architects, and technical reviewers.

### Promise

Explain the Synanton knowledge lifecycle without confusing vision with implementation. The book connects actual contracts and offline research workflows to the broader projection, temporal, security, and retrieval architecture, and identifies the evidence required before production claims are justified.

### Repository baselines

- GraphLab `8f309bde0b99b5e2851b3c6225adba4651a18ed2` (`main`, captured 2026-12-16).
- Ontony `2817384dc53044c72380c0be0094b3f5ff5fa4d3` (`main`, captured 2026-12-16).
- Content Service `084ad4c5a10db4f2c9ab2a8ef0754174c5681c82` (`main`, captured 2026-12-16).

These are documentation baselines, not claims that the book's examples were rerun against these commits. See the repository-status snapshot and evidence-status policy.

## Contents

### Part I — System boundaries and evidence

1. [Synanton’s Vision and Evidence Ledger](chapters/01-vision-evidence-ledger.md)
2. [Authority and Component Responsibilities](chapters/02-authority-component-responsibilities.md)
3. [SCEP Document and Evidence Contracts](chapters/03-scep-document-evidence-contracts.md)
4. [Ontony’s Two Semantic Tracks](chapters/04-ontony-semantic-tracks.md)
5. [Chunking and Table Evidence in Ontony](chapters/05-chunking-table-evidence.md)
6. [Semantic Extraction and Ontology Interpretation](chapters/06-semantic-extraction-interpretation.md)
7. [Teacher Pipelines, Human Review, and Source Rights](chapters/07-teacher-hitl-source-rights.md)

### Part II — GraphLab and interoperability

8. [GraphLab G0 Document Graphs](chapters/08-graphlab-g0-document-graphs.md)
9. [G1 Ontology Projections and Registries](chapters/09-g1-projections-registries.md)
10. [V1 Queries and the Q0/H0 Research Frontier](chapters/10-v1-q0-h0-research.md)
11. [Ontony–GraphLab Adapter Laboratory](chapters/11-ontony-graphlab-adapter-lab.md)
12. [Canonical Construction and End-to-End Integration Gaps](chapters/12-canonical-construction-integration-gaps.md)

### Part III — Synanton platform architecture

13. [Materialized Projections and Derivation Signatures](chapters/13-materialized-projections-signatures.md)
14. [Incremental Invalidation and Rebuild](chapters/14-incremental-invalidation-rebuild.md)
15. [VersionSeries and Bi-Temporal Knowledge](chapters/15-versions-bitemporal-knowledge.md)
16. [Security of Derived Knowledge](chapters/16-security-derived-knowledge.md)
17. [Ontology-Driven Retrieval and Enterprise RAG](chapters/17-ontology-retrieval-enterprise-rag.md)
18. [Storage, Deployment, and Production Readiness](chapters/18-storage-deployment-readiness.md)

### Part IV — Evidence and capstone

19. [What the Experiments Actually Demonstrate](chapters/19-experimental-evidence.md)
20. [Capstone: Regulatory Change Impact Analysis](chapters/20-regulatory-change-capstone.md)

### Part V — Research directions

21. [Parallel Ontology-Specialized SLMs and Evidence-Gated Semantic Fusion](chapters/21-parallel-ontology-specialized-slms.md)

## Evidence convention

“Implemented/test-backed” means source and tests exist at the pinned revision; it does not imply independent reproduction for this book. “Recorded result” refers to a preserved run. “Design-only” identifies proposed behavior. See [Evidence and Verification Status](../shared/evidence-status.md).
