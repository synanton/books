# Synanton’s Vision and Evidence Ledger

> **Evidence basis.** Repository statements below were reviewed read-only against the pinned revisions. No full project test suite was independently executed for this book; Chapter 11 separately records two targeted adapter test files. “Approved” describes an architecture document, not a deployed or conformant system.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- separate architectural intent, implementation evidence, and preserved results;
- read Designs 1.25 and 1.26–1.34 as a dated series rather than a maturity ranking;
- construct an evidence ledger whose claims have scope, provenance, and a promotion gate;
- challenge end-to-end or production claims without dismissing useful research slices.

Prerequisites are basic knowledge of document extraction, knowledge graphs, and materialized views. Later chapters supply the contract details; no Synanton execution environment is required here.

## Why an evidence ledger matters

Synanton’s vision is deliberately broad: heterogeneous sources become structured evidence, semantic interpretations, canonical knowledge, and workload-specific projections. Security, provenance, temporal state, and recalculation apply throughout that lifecycle. The project’s own maturity review concludes that its differentiators are more visible in architecture and roadmap than in demonstrated production capability [SYN-MATURITY]. Treating that review as either marketing or a reason to discard the architecture would miss its useful warning: **the width of a design is not evidence of its depth**.

An evidence ledger makes review surgical. A claim such as “GraphLab supports G0 document graphs” can be checked against source and tests. “The platform recalculates all affected historical knowledge securely” requires a much wider chain of evidence. Both can appear in one book without receiving the same status.

## Evidence classes, not a maturity ladder

Use the series labels exactly:

| Label | What it licenses a reader to conclude | What it does not establish |
|---|---|---|
| **Design-only** | Behavior and responsibilities are proposed in an identified architecture artifact. | Working code, integration, performance, or production readiness. |
| **Contract-only** | Models, schemas, fixtures, or contract tests define a boundary. | The corresponding processing engine or live handoff exists. |
| **Implemented/test-backed** | Source and tests exist at the pinned commit. | Independent reproduction, semantic correctness, scale, or deployment. |
| **Recorded result** | A dated report preserves a historical run or review. | That the current checkout reproduces it or that human adjudication is complete. |
| **Engineering recommendation** | A justified review or design rule is being proposed. | A Synanton requirement or normative standard. |

These are evidence classes, not ascending stages. “Partial implementation” is a scope summary, not another label: identify exactly which slices are Implemented/test-backed and which remain Contract-only or Design-only. **Normative standard**, **Primary research**, and **Research synthesis** remain available for external sources, but none substitutes for repository evidence.

## The architectural thesis

The historical account draws an explicit lesson from large Lucene installations: an index is an optimized projection, not the source of truth [SYN-EVOLUTION]. The projection paper generalizes this into versioned, provenance-aware, security-constrained projections over heterogeneous sources. It also emphasizes non-invertibility: an embedding, graph aggregation, or search index generally cannot reconstruct its inputs, so lineage and derivation signatures must compensate [SYN-PROJECTIONS].

![Figure 1.1 — From source versions to governed projections and retrieval](../../shared/diagrams/build/v2-architecture-thesis.svg)

*Figure 1.1. External source versions pass through a governed derivation lifecycle into heterogeneous materialized projections and retrieval; consistency, security, and time constrain every stage. The integrated loop is design-only. Source: `shared/diagrams/v2-architecture-thesis.dot`.*

**Design-only:** the complete cross-plane loop, including secure derived-state recalculation and point-in-time behavior, is an architectural objective. The vision is coherent because it assigns distinct jobs to source evidence, canonical knowledge, and projections; coherence alone is not an execution result.

## Reconciling Design 1.25 with local Designs 1.26–1.34

Two citation surfaces matter. The public documentation snapshot contains Design 1.25, dated 2026-09-01 and marked “Approved (architecture) … not yet started” at that time [SYN-PUBLIC-125]. The later local platform revision contains the fuller 1.26–1.34 series and a status-bearing architecture index [SYN-PLATFORM-LOCAL]. Neither surface should be declared the unconditional winner: they are different snapshots, and implementation status changes independently of architecture approval.

| Design | Architectural responsibility in the reconciled reading |
|---|---|
| 1.25 | Annotations, derived knowledge, Resolutor/Equalix recalculation, analytics, and reporting; consolidates 1.24. |
| 1.26 | Content Cache contract for extracted artifacts, their retrieval, security, provenance, and lifecycle. |
| 1.27 | Common events, commands, retry, idempotency, recovery, and workflow semantics. It is foundational to 1.28–1.31, not merely the next sequential plane. |
| 1.28 | Source acquisition, `VersionSeries`/`SourceVersion`, source history, synchronization, and deletion—not semantic interpretation. |
| 1.29 | Principal, tenant membership, federation, and delegation semantics; distinct from the public API exposing them. |
| 1.30 | Platform-owned model execution contract; physical scheduling and hardware belong to a runtime implementation. |
| 1.31 | Search and ranking over derived projections, with authorization and temporal eligibility before ranking. |
| 1.32 | Stable external Platform API and public `Operation` contract; the local revision records a frozen contract and ongoing generation-A work. |
| 1.33 | Kubernetes readiness and separate operator domains, without making Kubernetes a domain-model dependency. |
| 1.34 | Cross-plane publication, observation, and validity semantics, assigned to Ingestion, Knowledge, and Search rather than a new temporal state owner. |

The local temporal addendum similarly calls Design 1.34 an approved reference specification and says its implementation must follow frozen eventing/workflow and stable API contracts [SYN-TEMPORAL]. Therefore, use four reconciliation rules: version numbers express authoring chronology, not dependency order; explicit extension language beats “larger number replaces smaller number”; plane-specific documents govern their domains; and every status statement retains its document date and commit. If two pinned artifacts actually conflict, record the conflict and request an ADR or explicit supersession—do not silently choose one.

## A minimum viable evidence ledger

The pinned repository review supports a deliberately uneven picture [GL-REPO] [ON-REPO] [CE-REPO]:

| Claim | Exact evidence status | Boundary or missing promotion gate |
|---|---|---|
| SCEP has versioned document payload and service contracts. | **Implemented/test-backed** at Content Extractor `c58a097c3a6bb0744b3ea929a5a8a5512375d72e`. | Schema breadth is not universal adapter support or a live Ontony/GraphLab handoff. |
| Markdown exposes canonical text and source-coordinate evidence. | **Implemented/test-backed** at that Content Extractor commit. | PDF canonical ranges and other adapters require separate evidence. |
| Ontony has strict semantic contracts, deterministic data utilities, evaluation, and offline adapters. | **Implemented/test-backed** at Ontony `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`. | No production extraction service or validated fine-tuning improvement is established. |
| Ontony’s v0.4 audit found 24/24 contract-valid chunks but only 2/8 assertions semantically correct. | **Recorded result** in `docs/experiments/TASK21_V04_SEMANTIC_AUDIT.md`; human confirmation was pending. | It is neither a current reproduction nor evidence that schema validity implies truth. |
| GraphLab has G0, G1, V1, and an offline fail-closed Ontony consumer. | **Implemented/test-backed** at GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`. | Q0 retrieval and canonical construction are not thereby implemented. |
| GraphLab canonical construction has typed input/output envelopes. | **Contract-only** in `docs/architecture/canonical-construction-contracts.md`. | Identity resolution, aggregation, conflict linking, eligibility execution, and persistence remain absent. |
| Designs 1.25–1.34 describe a platform-wide lifecycle. | **Design-only** except for narrowly evidenced slices. | No inspected evidence establishes an end-to-end SCEP → Ontony → GraphLab → Platform production pipeline. |

A ledger entry should also name the exact source path, reviewer, review date, execution status, counterevidence, and next gate. “Tests exist” and “tests passed in this review” are different cells. “No evidence found” must remain scoped to the listed revisions, not become proof of universal absence.

## Worked claim review

Consider: **“Synanton provides secure, bi-temporal knowledge-graph recalculation at enterprise scale.”** A reviewer should split it into five claims: graph identity construction, dependency-scoped recalculation, authorization propagation, temporal correctness, and scale. Design documents support the intended allocation of responsibilities; GraphLab and Ontony support selected offline mechanisms; the temporal addendum supplies invariants. None of those alone supplies an integrated scale benchmark or a security/temporal conformance run. The defensible ledger disposition is **Design-only for the integrated claim**, with separate implemented and recorded entries linked as partial evidence—not “false,” and certainly not “implemented.”

## Practical review procedure

1. Pin the documentation and repository commits before reading status prose.
2. Read the document header, then the latest dated status revision and linked ADR; retain older statements as history.
3. Follow each implementation claim to executable source and named tests. Follow each numerical claim to a preserved run manifest or report.
4. Record negative boundaries from the same artifact: non-goals, pending adjudication, unavailable adapters, and unexecuted integration.
5. Attempt promotion only through a new artifact: a test report, compatibility run, benchmark, security review, or accepted decision. Expected outcome: every promoted claim has evidence at the same scope as its wording.

## Common mistakes and trade-offs

- **Version voting:** choosing 1.34 over 1.25 because it is larger. The documents mostly allocate different responsibilities.
- **Status laundering:** turning “approved,” “frozen,” or “contract-valid” into “production-ready.”
- **Cherry-picking success:** quoting 24/24 validity while omitting 2/8 semantic correctness and pending review.
- **Excessive skepticism:** refusing to use valuable offline slices because the whole platform is incomplete.
- **False precision:** assigning one global maturity percentage. A capability matrix preserves more information, although it requires more review maintenance.

## Exercises with expected outcomes

1. Classify “Design 1.34 requires temporal filtering before ranking.” **Expected:** Design-only architectural requirement, with an exact 1.34 citation; not a conformance result.
2. Classify “the pinned Content Extractor schema can represent PDF geometry.” **Expected:** Implemented/test-backed schema capability only; verified PDF adapter correspondence remains a separate claim.
3. Rewrite the worked enterprise-scale claim for publication. **Expected:** a bounded statement naming demonstrated offline slices and explicitly withholding integrated temporal, security, scale, and production claims.

## Summary

Synanton’s defensible identity is a search- and lifecycle-centered architecture for derived enterprise knowledge, not a bundle of already proven platform capabilities. Read the design series as dated, cross-referencing architecture; read repositories as scoped implementation evidence; and read reports as historical results. The evidence ledger keeps all three useful without allowing any one to impersonate the others.

## References

- **[SYN-PUBLIC-125]** *Synanton Design 1.24/1.25*, public documentation repository `synanton/synanton.github.io`, commit `827dd9fd553bc60fe97b3e956158ec6109d370b6`, `docs/design/synanton-design-1.25.md`, especially header and §§1–4, 48–50, 90, 95.
- **[SYN-PLATFORM-LOCAL]** Synanton Platform, local review commit `62c1ccdda9e5c22af7c7191260ca1aa2285f2c0e`, `docs/architecture/INDEX.md`, `docs/architecture/synanton-platform-architecture-1.0.md` §§3 and 15, and `docs/architecture/synanton-design-1.26.md` through `synanton-design-1.34.md`.
- **[SYN-TEMPORAL]** *Technical Addendum: The 29 Temporal Invariants of Design 1.34*, local document `/home/aminin/workspace/synanton/papers/Technical Addendum The 29 Temporal Invariants of Design 1.md`, document ID `synanton-design-1.34-invariants`.
- **[SYN-EVOLUTION]** *From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform*, local document `/home/aminin/workspace/synanton/papers/From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform The Evolution of Synanton.md`.
- **[SYN-PROJECTIONS]** *Materialized Projections in AI-Native Knowledge Architecture*, local document `/home/aminin/workspace/synanton/papers/Materialized Projections in AI-Native Knowledge Architecture.md`, §§4–6.
- **[SYN-MATURITY]** *Synanton — Uniqueness, Strengths, and Comparison*, local document `/home/aminin/workspace/synanton/papers/Synanton — Uniqueness, Strengths, and Comparison.md`, review date 2026-09-18, Executive summary and §§16, 22–23.
- **[GL-REPO]** GraphLab, commit `eb298dc14454e67392193dc59b0a81c5170beeb4`: `docs/architecture/g0-contracts.md`, `g1-projection-contracts.md`, `ontony-adapter-integration.md`, and `canonical-construction-contracts.md`.
- **[ON-REPO]** Ontony, commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: `docs/experiments/TASK21_V04_SEMANTIC_AUDIT.md` and `docs/architecture/EXTRACTION_ASSERTION_CONTRACT.md`.
- **[CE-REPO]** Content Extractor, commit `c58a097c3a6bb0744b3ea929a5a8a5512375d72e`: `java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_payload.proto`, `java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_service.proto`, and `doc/canonical-text-evidence.md`.
