---
title: "Synanton Knowledge Engineering"
subtitle: "Ontony, GraphLab, SCEP, and Governed Projections"
description: "An evidence-disciplined guide to Synanton's implemented research workflows, integration boundaries, governed projections, temporal architecture, security, and evaluation."
author: "Andrei Minin"
email: "aminin@synanton.org"
date: "2026-12-21"
lang: "en"
identifier: "ontology-kg-in-practice-volume-2-synanton-knowledge-engineering"
rights: "Technical draft. Cited standards and source materials retain their respective rights."
---

# About This Volume {#about}

**Author:** Andrei Minin  
**Contact:** [aminin@synanton.org](mailto:aminin@synanton.org)  
**Series:** Ontology and Knowledge Graph Engineering in Practice  
**Volume:** 2 of 3  
**Status:** Technical draft — 2026-12-21

An evidence-disciplined guide to Synanton's implemented research workflows, integration boundaries, governed projections, temporal architecture, security, and evaluation.

This edition is a technical draft. It is not a substitute for the cited standards, project documentation, or human review. Source and implementation claims retain the evidence labels used in the chapters.

## Audience

Synanton contributors, ontology and knowledge engineers, solution architects, and technical reviewers.

## Promise

Explain the Synanton knowledge lifecycle without confusing vision with implementation. The book connects actual contracts and offline research workflows to the broader projection, temporal, security, and retrieval architecture, and identifies the evidence required before production claims are justified.

## Repository baselines

- GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4` (`feature/tokenization-v1`).
- Ontony `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3` (`research/task21-v04-semantic-audit`).
- Content Extractor `c58a097c3a6bb0744b3ea929a5a8a5512375d72e` (`main`).

## Reading the evidence labels

A passing schema, parser, validator, or query does not establish semantic correctness. Repository behavior is pinned to the revisions recorded in `shared/evidence-status.md`. Recorded experiments are not automatic reproductions.


# Chapter 1. Synanton’s Vision and Evidence Ledger {#chapter-1}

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

![Figure 1.1 — From source versions to governed projections and retrieval](diagrams/v2-architecture-thesis.svg)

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


# Chapter 2. Authority and Component Responsibilities {#chapter-2}

> **Scope and verification.** This chapter combines target architecture with repository evidence at the revisions cited in the References. Source and tests were inspected read-only; no integration suite was run. Target ownership must not be read as current construction or deployment status.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- assign source, canonical, and projection questions to distinct authorities;
- draw responsibility boundaries for SCEP, Ontony, GraphLab, Platform, Resolutor, Equalix, and GPU Runtime;
- distinguish GraphLab’s implemented G0 identities from its proposed canonical-construction identity;
- review a change scenario without inventing an end-to-end pipeline.

Prerequisites: Chapter 1’s evidence labels and the shared terminology for source evidence, semantic proposal, accepted assertion, and projection.

## Authority is an answer to a scoped question

“Who owns the data?” is too vague. A source repository can own original bytes while SCEP owns an extraction execution, Ontony owns an ontology interpretation, and GraphLab owns a graph projection. Authority means the right to define, mutate, version, and adjudicate a particular state—not merely the ability to read or copy it.

Three layers prevent accidental competing truths:

| Layer | Authoritative concern | Examples of state | Explicit non-authority |
|---|---|---|---|
| **Source** | What artifact entered, in which immutable revision, with which digest, origin, security context, and lifecycle. | External object, `SourceVersion`, source descriptor, canonical text revision used for evidence. | Ontology meaning, graph-wide entity equivalence, retrieval rank. |
| **Canonical** | Which evidence-bearing semantic records are eligible for representation, and how their identities, provenance, status, and conflicts are preserved. | Source-scoped assertions, accepted assertions under an explicit policy, canonical graph claims and support links. | Original source lifecycle and workload-optimized indexes. |
| **Projection** | How canonical or source-scoped state is represented for a particular ontology, graph, search, or analytical workload. | G1 ontology projections, lexical/vector indexes, analytical aggregates. | Rewriting source evidence, promoting semantic status, creating canonical identity. |

“Canonical” is therefore qualified by its contract and scope. Canonical text is authoritative for offsets into that text revision; it is not canonical knowledge. An accepted assertion has passed a stated acceptance policy; it is not necessarily true in the world. A projection can be current and correctly rebuilt while remaining semantically wrong because its input was wrong.

## End-to-end responsibility map

![Figure 2.1 — Responsibility map with intended flow versus verified connectors](diagrams/v2-responsibility-map.svg)

*Figure 2.1. Solid arrows show intended responsibility flow; the red dashed SCEP → Ontony → GraphLab seam marks where no verified live connector exists. Resolutor, Equalix, and GPU Runtime answer different "how" questions. Source: `shared/diagrams/v2-responsibility-map.dot`.*

The arrows describe intended responsibility flow, not a verified live connector. The inspected evidence does not establish a complete SCEP → Ontony → GraphLab → Platform runtime pipeline [CE-REPO] [ON-REPO] [GL-REPO].

## Component contracts and limits

| Component | Owns | Must not silently own or do | Evidence status |
|---|---|---|---|
| **SCEP / Content Extractor** | Extraction admission and operations, processor selection, structural `DocumentPayload`, element/source coordinates, extraction executions, feature outcomes. | Business meaning, ontology mapping, canonical graph identity, mutation of source objects. | **Implemented/test-backed** contracts and Markdown profile; adapter coverage is uneven [CE-REPO]. |
| **Ontony** | Task/ontology contracts, semantic assertion shape, qualifiers, polarity/modality/attribution, abstention, teacher/review artifacts, evaluation, offline export mappings. | Global entity resolution, external graph persistence, graph-wide contradiction resolution, automatic gold promotion. | **Implemented/test-backed** research utilities; production extraction and live GraphLab persistence are absent [ON-REPO]. |
| **GraphLab** | G0 document/revision graphs and evidence, deterministic G0 identities, G1 projection registries/lifecycle, V1 controlled queries, offline sidecar consumption. In the target boundary, canonical graph identity and construction policy. | Reinterpreting Ontony semantics, promoting abstentions, treating mappings as entity equivalence, making indexes authoritative. | G0/G1/V1 and offline adapter are **Implemented/test-backed**; construction envelopes are **Contract-only**, and the engine is **Design-only** [GL-REPO]. |
| **Platform** | Cross-plane source lifecycle, tenant/security/policy context, external API, processing governance, model execution meaning, and provenance requirements. | Parser internals, Ontony task semantics, GPU hardware scheduling, per-projection domain logic. | Responsibilities are primarily **Design-only** at whole-platform scope; individual modules require separate evidence [SYN-PLATFORM-LOCAL]. |
| **Resolutor** | Deterministic impact analysis: affected objects, dependencies, projections, analytics, and a recalculation plan for a pinned change set and DAG. | Executing workers, changing semantic status, choosing hardware, guessing undocumented dependencies. | **Implemented/test-backed** for the AAP-2 annotation-definition recalculation slice at the pinned Platform revision; other change inputs and platform-wide conformance are not established [SYN-PLATFORM-LOCAL]. Role design: [SYN-PUBLIC-125]. |
| **Equalix** | Controlled execution of the plan: priority, concurrency, resource and retry policy across incremental, interactive, and historical work. | Deciding what changed, reinterpreting content, replacing the common eventing contract, low-level GPU placement. | **Implemented/test-backed** for the AAP-2 annotation-definition recalculation slice at the pinned Platform revision; no independent execution or platform-wide conformance claim [SYN-PLATFORM-LOCAL]. Role design: [SYN-PUBLIC-125]. |
| **GPU Runtime** | Physical model execution, admission/scheduling mechanics, batching, execution engines, leases, artifact resolution, and hardware isolation behind the Platform contract. | Model-registry meaning, source history, knowledge acceptance, security-policy weakening, projection ownership. | Runtime implementation evidence is component-specific; Design 1.30 conformance is not established by architecture approval [SYN-PLATFORM-LOCAL]. |

### SCEP and Platform share an envelope, not authority

The actual `ExtractionService` comments make the division unusually precise. Platform owns `content_ref_id`, `tenant_id`, `idempotency_key`, the source object reference, requested options, priority intent, and expiry. SCEP owns `operation_id`, admission, routing, processor selection, scheduling, progress, feature states, and payload production. Its source `ObjectReference` is read-only, and extraction options describe **what**, not parser or hardware **how** [CE-REPO].

This boundary assigns extraction-operation ownership; it does not reconcile SCEP operations with Platform’s public `Operation` resource. Compatibility needs a versioned mapping and tests, not similar names.

### Ontony proposes; acceptance remains explicit

Ontony’s strict extraction contract can validate ontology pins, relation domain/range, qualifiers, evidence revisions, and inference premises. It also preserves `asserted` versus `abstained` and `direct`, `interpreted`, and `inferred` assertion kinds. Those checks do not authorize a graph merge. Teacher output is a candidate, and Ontony’s adjudication field does not auto-create gold [ON-REPO].

**Engineering recommendation:** model acceptance as a separate, versioned policy decision with reviewer and evidence inputs. Platform may orchestrate that policy, Ontony must retain its outcome, and GraphLab must consume only eligible inputs without improving their epistemic status. No component should infer acceptance from parse success or model confidence.

### GraphLab has two identity stories that must not be conflated

The implemented G0 contract assigns deterministic, source-independent `Assertion` identities and retains propositions, evidence occurrences, and source contributions. G0 also supports revision/deletion and derived shared views. This is real, bounded implementation evidence [GL-REPO].

The proposed construction design introduces a different envelope: native G0 plus lossless Ontony inputs, ontology-neutral signatures, `urn:graphlab:canonical:*` identities, support aggregation, conflict links, and retained non-claim outcomes. Its contracts and fixtures exist, but the document says **“No construction engine.”** Thus the target rule “GraphLab owns canonical graph identity” is an architectural assignment, not a claim that current construction resolves identities or writes a canonical graph. Existing G0 assertion IDs do not close that gap [GL-REPO].

### Resolutor, Equalix, and GPU Runtime answer different “how” questions

Resolutor decides **what must change**. Equalix decides **how affected work is coordinated safely**. GPU Runtime decides **how a model request physically executes**. Substituting one for another creates subtle failures: Equalix cannot invent a missing dependency edge; Resolutor cannot bound a worker storm by merely listing affected nodes; GPU Runtime cannot decide that a newer source makes a semantic claim accepted.

## Worked change scenario: a corrected policy revision

1. **Source authority:** Ingestion creates a new immutable source version rather than editing the old one. The source digest and observation/publication/validity fields remain distinct.
2. **Extraction authority:** SCEP may produce a new payload and extraction execution. Payload-local element IDs are not promoted to global document or graph identity.
3. **Semantic authority:** Ontony evaluates the new evidence under pinned ontology and extraction contracts. Old assertions remain historical; abstention is not converted into a negative edge.
4. **Impact authority:** Resolutor consumes the explicit dependency graph and identifies affected semantic and projection artifacts. Undeclared dependencies are a governance failure, not a license to rebuild everything silently.
5. **Execution authority:** Equalix schedules approved recalculation with priorities and bounds. If model execution is required, Platform supplies the execution meaning and GPU Runtime supplies physical execution.
6. **Canonical boundary:** the current reviewed path stops before new canonical construction because that engine is absent. A reviewer must not simulate a successful GraphLab mutation in the run record.
7. **Projection authority:** once a valid canonical or G0 input change exists, projections rebuild or invalidate under their own dependency pins. Search and analytics never become the source used to rewrite history.

## Practical authority review

For every state transition, ask five questions and record the answers:

1. **Mutation:** which component may write this state, and which may only read it?
2. **Identity:** which namespace and version define the ID? Could payload-local, source assertion, G0 assertion, and canonical IDs collide?
3. **Status:** who may accept, abstain, quarantine, or retain the record? Can any stage promote it implicitly?
4. **Replay:** are source, contract, model, mapping, and execution versions sufficient to reproduce the result?
5. **Failure:** does missing evidence, authorization, mapping, or provenance fail closed without destroying prior history?

A useful architecture test is to deny one permission at a time. Expected outcome: SCEP cannot alter source bytes, Ontony cannot persist GraphLab state, a projection cannot rewrite canonical claims, Resolutor cannot execute work, Equalix cannot alter semantic status, and GPU Runtime cannot broaden tenant or temporal scope.

## Common mistakes and trade-offs

- **One “canonical” database:** convenient operationally, but it collapses source, semantic, and projection lifecycle. Federated authority costs more contracts and compatibility tests.
- **Adapter as integration:** an offline sidecar proves conversion behavior, not live persistence or operational recovery.
- **Fail-closed everywhere:** preserves ambiguity and security but can reduce coverage. Report rejection and abstention rates rather than hiding them.
- **Full rebuild versus incremental recalculation:** full rebuild is simpler and is G0’s accepted baseline; incremental processing needs explicit dependencies and invalidation evidence.

## Exercises with expected outcomes

1. A G1 mapping maps two concept IDs as equivalent. May construction merge their real-world entities? **Expected:** no; ontology mapping and entity identity resolution are separate, versioned decisions.
2. Equalix receives a change set with no dependency DAG. **Expected:** it must not invent impact scope or proceed as though complete; Resolutor/Governance must supply or repair the dependency input.
3. An Ontony abstention reaches the offline adapter. **Expected:** extension preservation with no graph edge, not a negative assertion or lossless conversion.
4. A reviewer demonstrates a `ConstructionResult` fixture round-trip. **Expected:** Contract-only evidence; canonical identity resolution and persistence remain unimplemented.

## Summary

Authority is layered and question-specific. Sources and their lifecycle belong upstream; SCEP structures extraction evidence; Ontony owns bounded semantic proposals and validation contracts; GraphLab owns its current G0/G1 research models and the target canonical identity boundary; Platform governs cross-plane policy and execution meaning. Resolutor plans impact, Equalix coordinates work, and GPU Runtime executes models physically. The seams are deliberate—and the missing live canonical-construction and integration stages must remain visible.

## References

- **[CE-REPO]** Content Extractor, commit `c58a097c3a6bb0744b3ea929a5a8a5512375d72e`, `java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_service.proto` and `extraction_payload.proto`.
- **[ON-REPO]** Ontony, commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`, `docs/decisions/ADR-001-REPOSITORY-BOUNDARY.md`, `docs/architecture/OVERVIEW.md`, `EXTRACTION_ASSERTION_CONTRACT.md`, and `GRAPH_LAB_ADAPTER.md`.
- **[GL-REPO]** GraphLab, commit `eb298dc14454e67392193dc59b0a81c5170beeb4`, `docs/architecture/g0-contracts.md`, `g1-projection-contracts.md`, `ontony-adapter-integration.md`, `canonical-construction-contracts.md`, and `canonical-graph-construction-design.md`.
- **[SYN-PUBLIC-125]** *Synanton Design 1.24/1.25*, `synanton/synanton.github.io` commit `827dd9fd553bc60fe97b3e956158ec6109d370b6`, `docs/design/synanton-design-1.25.md`, §§4 and 48–52.
- **[SYN-PLATFORM-LOCAL]** Synanton Platform, local review commit `62c1ccdda9e5c22af7c7191260ca1aa2285f2c0e`: `docs/architecture/INDEX.md`; `docs/architecture/synanton-platform-architecture-1.0.md` §§2–3 and 15; `docs/architecture/synanton-design-1.30.md`, especially the Platform/GPU Runtime implementation principle; `docs/implementation/annotations-analytics-plane/02-recalculation.md`; `java/annotations/src/main/java/org/synanton/annotations/domain/resolutor/ResolutorService.java`; `java/annotations/src/main/java/org/synanton/annotations/domain/equalix/EqualixScheduler.java`; `java/annotations/src/test/java/org/synanton/annotations/domain/resolutor/ResolutorServiceTest.java`; and `java/annotations/src/test/java/org/synanton/annotations/domain/equalix/EqualixSchedulerTest.java`. The AAP-2 source and tests were reviewed but not executed for this chapter.


# Chapter 3. SCEP Document and Evidence Contracts {#chapter-3}

> **Baseline.** This chapter describes the actual Content Extractor protobuf and service at `c58a097c3a6bb0744b3ea929a5a8a5512375d72e`. Source and tests were inspected read-only; commands below were not independently executed for this book. Conceptual guide JSON is explicitly distinguished from literal SCEP.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- navigate `StructuredPayload`, `DocumentPayload`, and `ExtractionResult` without merging their roles;
- preserve payload-local element identity, source coordinates, canonical ranges, and execution lineage;
- use `ExtractionService` without coupling callers to parser or deployment topology;
- verify Markdown evidence claims while withholding unverified PDF and other-adapter claims.

Prerequisites are basic protobuf, half-open ranges, and content digests. No credentials, GPU, or live extraction service is needed for the review exercises.

## Why the envelope matters

SCEP’s central boundary is not “return some text.” It separates an immutable source object, an extraction operation, a versioned payload representation, structural elements, and several coordinate spaces. A consumer that collapses these layers can produce plausible citations that point to the wrong bytes or wrong normalized text.

**Implemented/test-backed:** at the pinned commit, the payload/service schemas and Markdown canonical-text/source-coordinate profile have source and tests [CE-REPO]. This does not establish equivalent evidence support for every declared media type.

## Three nested result objects

![Figure 3.1 — Nested SCEP result, payload, and document objects](diagrams/v2-scep-result-envelope.svg)

*Figure 3.1. `ExtractionResult` wraps provenance, a compatibility flattened text, and the generic `StructuredPayload`; decoding it yields a `DocumentPayload` that preserves identity, source, elements, exact ranges, and projections. Element IDs remain payload-local. Source: `shared/diagrams/v2-scep-result-envelope.dot`.*

`ExtractionResult` is the service outcome for one item. `StructuredPayload` is the generic carrier, allowing inline bytes or object-storage reference. `DocumentPayload` is the decoded normalized document result; it is not simply a JSON field added directly to the RPC result. `PayloadDescriptor.schema_*` versions the representation independently of `processor_*`, so replacing a parser need not redefine the schema. Consumers should verify the payload digest and handle both content variants [CE-REPO].

Both `flattened_text` fields are compatibility projections derived from the structured payload and its `elements`, never a source reparse or a substitute for evidence and loss reporting.

## Identity is deliberately plural

`DocumentPayload.identity` contains `DocumentIdentity`: `document_id`, `document_class`, and `document_version`. `DocumentPayload.source` contains `SourceDescriptor`: media type, extensible source format, immutable source digest/version, URI, and filename. These fields respond to different questions from the caller-owned `content_ref_id` and the SCEP-owned `operation_id`.

Each `DocumentElement.id` is stable **within one payload**, exemplified by `p1-e07`. `child_ids` connect table or nested-list elements within that same payload; children also appear in the reading-order element list. An element ID is not a global document ID, Ontony entity ID, or GraphLab canonical ID. Persisting it without its payload, source, and extraction identity invites collisions.

Element types are structural, not semantic labels such as “insurance exclusion.” `ContentProvenance` separates embedded text, OCR, tagged structure, layout inference, generated content, and transcription; generated descriptions do not become source evidence by occupying an element field.

## Locations and canonical ranges are not interchangeable

A `DocumentElement` may carry legacy `ElementLocation` page/bounding-box data, typed `source_locations`, a `canonical_text_range`, and execution references. Keep them independent:

| Contract object | Coordinate/evidence space | Required interpretation |
|---|---|---|
| `SourceLocation.text_range` | Original source or an identified source text layer. | Half-open `[start,end)` with explicit offset unit, coordinate space, normalization, line endings, and text-layer identity where applicable. |
| `SourceLocation.pdf_geometry` | PDF page geometry. | Page, bounding box, coordinate system, unit, rotation, and optional transform; geometry does not prove a text range. |
| `SourceLocation.format_reference` | Format-specific reference. | Format and reference plus representation identity/digest where needed; opaque to generic consumers. |
| `CanonicalTextRange` | A derived canonical-text projection. | Half-open range with explicit unit and a complete `CanonicalTextIdentity`, including digest, encoding, source pins, execution, normalization, and projection contract. |
| `DocumentProjection` | A separate derived representation. | Format/contract version, digest, inline/reference content, outcome, and `LossReport`. |

Every `SourceLocation` also declares precision, reproducibility, and a `SourceBinding`. Binding origin remains the original document even when the location refers to a derived representation. **Engineering recommendation:** reject or quarantine a range whose identity is incomplete; never repair it by searching flattened text.

For the implemented Markdown profile, original-source ranges are half-open **UTF-8 byte** offsets, while canonical ranges are half-open **UTF-16 code-unit** offsets. Canonical text is NFC/LF-normalized structural text with `projection_id = canonical-text` and `contract_id = synanton.canonical-text`, version `1`. Comments and metadata preamble can remain as non-element, non-semantic segments [CE-REPO].

## Lineage is executable structure

`ExtractionProvenance` names a primary execution and a set of `ExtractionExecution` records. Each execution can pin extractor, engine, stage, and policy IDs/versions, outcome, parent links, quality, and opaque attributes. Parent links distinguish retry, fallback, input dependency, and merge. Elements reference their direct producers with `execution_ids`; merge contributors are discovered through `MERGE` links rather than copied indiscriminately.

Unset optional quality is unknown, not zero; `EXECUTION_ATTRIBUTION_UNKNOWN` is not `EXECUTION_ATTRIBUTION_NONE_KNOWN`. Elements in a partial or degraded result do not make the execution successful.

## The service boundary

`ExtractionService` is asynchronous by design: `SubmitExtraction`, `SubmitExtractionBatch`, `GetOperations`, `ListCompletedOperations`, `GetResult`, and `CancelOperation` cover the operational path. `ExtractSync` is for small interactive work but must use the same domain path and result model. Capacity and estimate calls are advisory; submission is authoritative. `GetCapabilities` reports supported media types and features, not workers, queues, hosts, or devices [CE-REPO].

The caller supplies tenant, idempotency key, caller-owned content reference, immutable object reference, declared media type, options, priority intent, and optional expiry. SCEP owns admission, routing, processor selection, scheduling, progress, feature states, and payload production. Reusing an idempotency key with the same request should return the same operation; changing the request under that key is invalid. `FeatureState` distinguishes applied, not applicable, unsupported, failed, and partial—requesting OCR is not evidence that OCR ran.

## The guide JSON is a conceptual projection

The developer guide labels its §4.2 example as a compact projection, not a replacement for `DocumentPayload` [SYN-DEVELOPER-GUIDE]. The distinction is mechanical, not stylistic:

| Illustrative guide shape | Actual protobuf requirement |
|---|---|
| `document.document_id`, `revision_digest` | Root `identity.document_id` and a separate `source` descriptor; no guide wrapper is literal SCEP. |
| `element_id`, `element_type: PARAGRAPH` | `DocumentElement.id` and enum `ELEMENT_PARAGRAPH`. |
| `start_utf16`, `end_utf16` | `canonical_text_range.unit = OFFSET_UNIT_UTF16_CODE_UNIT`, plus `start`, `end`, and full canonical identity. |
| `provenance.extractor`, `extractor_version` | `ExtractionProvenance.executions[]` with execution IDs and extractor/engine/stage/policy fields. |
| `canonical_text_identity` string | Structured `CanonicalTextIdentity`, not an opaque standalone alias. |

An adapter may publish a guide-like projection only under its own versioned contract and checked mappings. Guide JSON pasted into a SCEP client becomes a parallel schema; its PDF-flavored example is not evidence for PDF canonical ranges.

## Markdown support and the adapter boundary

The current Markdown implementation parses headings, paragraphs, nested lists, code blocks, and pipe-table hierarchy; it emits verified original-byte source spans, canonical projection identity/ranges, and execution/projection mapping in the documented profile [CE-REPO]. Tests cover CRLF bytes, supplementary Unicode, malformed UTF-8, missing source identity, table nesting, and canonical ranges. This is the strongest adapter evidence in the pinned baseline.

PDF is different. An OpenDataLoader PDF adapter and structural tests exist, but the current canonical-evidence document explicitly excludes PDF canonical ranges and source-byte translation. The adapter-readiness assessment also separates provider capability, emitted fields, and verified correspondence. Therefore: **Implemented/test-backed for specific PDF structural behavior; unverified for PDF canonical ranges and the newer evidence-field profile.** Other Tika text-like extraction and reserved audio/image/video payloads likewise do not inherit Markdown’s evidence guarantee. No Ontony- or GraphLab-specific live handoff API was found in the inspected baseline.

## Worked evidence check

Suppose a Markdown heading contains one supplementary Unicode character. That character occupies four UTF-8 bytes, two UTF-16 code units, and one Unicode code point. A reviewer slices the immutable source bytes using the emitted source range and independently recomputes the canonical projection and digest. The canonical range is then applied to canonical text using UTF-16 semantics—not Python code-point indexing and not source-byte slicing.

Expected outcome: raw and canonical slices match their declared representations, all source/canonical digests and execution pins agree, and mixing units fails the check. The test proves coordinate integrity, not that a downstream insurance assertion is semantically supported.

## Practical verification and review

At the pinned Content Extractor checkout, a reviewer can run:

```bash
./gradlew :java:extraction-contract:test :java:adapter-document-text:test
```

**Expected outcome:** `BUILD SUCCESSFUL`, including schema/service contract tests and Markdown adapter tests. **Execution status:** not run for this chapter; the chapter’s status is *Reviewed against implementation version*. In particular, `ExtractionServiceContractTest` uses an in-process mock plane, so its success would demonstrate generated-stub and contract behavior, not a deployed extraction cluster.

Then perform four manual gates:

1. Decode the payload and verify schema, processor, payload digest, and inline/reference handling.
2. Check every child/execution reference and ensure all IDs remain scoped to their payload or provenance collection.
3. Recompute raw/canonical slices under their declared units, normalization, and digests; require unavailable evidence to stay unavailable.
4. Inspect `FeatureState`, projection outcome, loss report, and partial quality before accepting the result. Expected outcome: no silent success, fabricated range, or reparsing fallback.

## Common mistakes and trade-offs

- **Schema equals adapter:** reserved messages and enum values make representations extensible, not providers complete.
- **One offset convention:** compact but wrong across UTF-8 bytes, UTF-16 units, and code points.
- **Generated text as evidence:** provenance must remain visible even when generated text is useful downstream.
- **Inline-only clients:** simpler initially, but large results legitimately use object references.
- **Strict completeness versus useful partial output:** partial payloads preserve value, but only if missing evidence and quality are not defaulted to success.
- **Canonical projection as original source:** canonicalization improves consistency while deliberately changing representation; both identities must survive.

## Exercises with expected outcomes

1. Map the guide’s `element_id` into a protobuf builder. **Expected:** `DocumentElement.id`, with no claim of global identity.
2. Receive a canonical range with UTF-16 units but no `CanonicalTextIdentity`. **Expected:** unavailable/invalid evidence and fail-closed handling, not a best-effort flattened-text search.
3. Request OCR on a digital Markdown document. **Expected:** an explicit state such as `FEATURE_NOT_APPLICABLE`, not inferred OCR success from a request flag.
4. Compare Markdown and PDF claims. **Expected:** Markdown canonical/source-coordinate behavior is implemented/test-backed; PDF structural support does not promote PDF canonical ranges to verified status.
5. Design an Ontony-facing adapter. **Expected:** a separately versioned mapping that validates source/canonical identities and performs explicit unit conversion or preserves an unavailable translation; no live integration claim.

## Summary

SCEP’s value lies in preserving distinctions: result versus payload, source versus projection, payload-local versus global identity, typed source location versus canonical range, and request versus actual feature outcome. Markdown has a concrete tested evidence profile at the pinned commit. PDF and other adapters must be assessed field by field. Guide JSON is a teaching projection; the protobuf files are the literal SCEP authority.

## References

- **[CE-REPO]** Content Extractor / SCEP, commit `c58a097c3a6bb0744b3ea929a5a8a5512375d72e`: `java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_payload.proto`; `java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_service.proto`; `doc/canonical-text-evidence.md`; `docs/markdown-structure-and-source-coordinates.md`; `doc/markdown-platform-parity.md`; `doc/proposals/adapter-readiness-assessment-v1.md`; and contract/adapter tests under `java/extraction-contract/src/test/` and `java/adapter-document-text/src/test/`.
- **[SYN-DEVELOPER-GUIDE]** *Developer Guide: Semantic Extraction and Ontology Interpretation Engine*, local source `synanton/semantic-extraction-ontology-interpretation-developer-guide.md` in this book workspace, §§1 and 4.2. The guide explicitly labels its JSON examples conceptual and non-normative.


# Chapter 4. Ontony’s Two Semantic Tracks {#chapter-4}

> **Baseline.** Ontony is reviewed at `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3` (`research/task21-v04-semantic-audit`). Code, contracts, fixtures, and reports were inspected read-only; no tests, teacher calls, inference, training, or GPU jobs were run for this chapter.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish InsRel concept-pair classification from document-to-assertion extraction;
- use the active 14-concept/10-relation insurance slice without treating it as a finished ontology;
- select evidence, splits, and evaluation criteria appropriate to each track;
- identify future InsRel-4K and OWL/SKOS assembly work without reporting it as existing results.

Prerequisites are basic relation classification, ontology identifiers, and source-span evidence. Chapter 3 explains upstream SCEP evidence; this chapter begins with Ontony-owned contracts.

## Why two tracks need separate ledgers

Both tracks involve “relations” and “ontologies,” but they answer different questions. InsRel asks whether an ordered pair of already identified concepts has a specified semantic relationship. Document extraction asks which evidence-bearing assertions a particular document revision supports under a pinned ontology and extraction contract.

Combining their records would destroy that distinction. A `broader` label between two concepts has no necessary document span, polarity, modality, attribution, or insured-policy subject. Conversely, `policy_has_coverage` extracted from a paragraph is not a hierarchy label between the concept `InsurancePolicy` and the concept `Coverage`. The cross-project readiness plan explicitly prohibits sharing labels, splits, or performance claims between the tracks [ON-REPO] [GL-REPO].

## Track A: InsRel concept-pair classification

The executable preparation schema is `ontony-insrel-prep-0.2.0`. Its `PairRecord` contains ordered `concept_a` and `concept_b` references, an optional relation, source evidence and IDs, label origin, review status, gold flag, split, and annotation metadata. Gold labels require human review or adjudication; teacher annotations are always pending review and non-gold. Self-pairs are rejected [ON-REPO].

The active four-class relation inventory is:

| Label | Meaning for ordered pair `(A,B)` | Review caution |
|---|---|---|
| `broader` | A is broader than B. | Direction is semantic, not alphabetical or based on label length. |
| `narrower` | A is narrower than B. | It is not interchangeable with `broader` unless the pair is reversed. |
| `equivalent` | A and B have the same intended meaning in the recorded context. | Synonym-like labels, mappings, and equivalence are not automatically identical. |
| `other` | None of the three relations holds under the contract. | It is not a generic `related` assertion or evidence of disjointness. |

The research protocol proposes optional `related` and `disjoint` labels only as a separately evaluated six-class extension. They must not leak into four-class scores. The protocol’s primary split is concept-disjoint, with source- and insurance-line generalization as additional evaluations; random pair splits risk leakage through shared concepts, synonyms, and source-derived variants [ON-REPO].

**Implemented/test-backed:** InsRel preparation models and review workflows exist at the pinned revision; the wider repository also has synthetic extraction data, validation, deterministic splits, and backend-neutral experiment plumbing. **Design-only:** a validated InsRel benchmark and demonstrated compact-model improvement remain unestablished. Preparation is not a measured relation classifier.

## Track B: document-to-assertion extraction

The separate extraction contract is `ontony-insurance-extraction` version `0.1.0`, schema `ontony-extraction-assertion-0.1.0`. It pins ontology and contract IDs, versions, and digests. An asserted proposition has a subject, predicate, object, explicit semantic fields, and evidence or a typed evidence exception. An abstention requires a reason and forbids an invented predicate/object [ON-REPO].

Three assertion kinds answer different provenance questions:

- `direct`: explicit in the cited passage and without premise references;
- `interpreted`: requires normalization or contextual reading, still with evidence;
- `inferred`: derived from existing asserted premises through an acyclic `derived_from_assertion_ids` graph.

Evidence references bind a GraphLab-owned document and revision to canonical text SHA-256, `utf8-nfc-lf-v1`, half-open **Unicode code-point** spans, and optional exact quote/page/section/chunk metadata. This convention is intentionally specific to the extraction contract; it must not be assumed to match SCEP’s UTF-8 source ranges or UTF-16 canonical ranges without an explicit adapter conversion.

The contract also requires polarity, modality, attribution, temporal scope, jurisdiction, uncertainty, adjudication, and provenance. Unknown fields are rejected, semantic fields are not silently defaulted, qualifiers must cite assertion evidence, and deductible/limit typed values are constrained. These checks can establish contract and evidence-coordinate integrity; they cannot prove semantic support or real-world truth.

## The active insurance slice is proposed, not promoted

The active extraction contract pins `ontony-insurance-policy-coverage-endorsement` version `0.1.0`, digest `01b79cc383111508aaaf74e2f4bdf113a58ead872d9cdabebdc356a5ba18b19a`. The JSON inventory itself says `"status": "proposed_slice"` [ON-REPO]. “Active” means used by the current contract and tests, not approved as a comprehensive insurance ontology.

| Concept group | Concepts in the 14-concept inventory |
|---|---|
| Policy structure | `InsurancePolicy`, `Coverage`, `Endorsement`, `Exclusion`, `Condition` |
| Financial/legal terms | `Deductible`, `Limit`, `MonetaryAmount`, `EffectivePeriod`, `Jurisdiction` |
| Parties and property | `Insured`, `Policyholder`, `Insurer`, `InsuredProperty` |

The ten relations are `policy_has_coverage`, `policy_has_endorsement`, `endorsement_modifies_policy`, `coverage_has_exclusion`, `coverage_has_limit`, `coverage_has_deductible`, `coverage_has_condition`, `coverage_applies_to_insured_property`, `policy_has_insured`, and `policy_has_insurer`, all in the `ontony:` namespace. Their domain/range declarations are executable validation inputs. Some inventory concepts support qualifiers or future expansion rather than appearing as relation endpoints; presence in the inventory does not create an assertion.

Current non-goals include claims and FNOL, cross-document reasoning, full ontology authoring, automatic ontology mapping/equivalence, global entity resolution, and live GraphLab persistence. Peril scope fails closed because no peril concept exists in this slice. A claim document should therefore produce an explicit out-of-scope abstention, not a newly invented `Claim` class.

## Side-by-side engineering contract

| Concern | InsRel track | Document extraction track |
|---|---|---|
| Input | Two identified concepts with labels/definitions and context. | Exact document revision and canonical evidence. |
| Output | One of four pair labels or an unlabelled/review outcome. | Source-scoped asserted or abstained assertion records, qualifiers, and provenance. |
| Evidence | Source relation/reference, rationale, annotation and review status. | Canonical digest and exact span/quote, or a typed evidence exception. |
| Split unit | Primarily concept-disjoint; source/domain holdouts proposed. | Implemented synthetic fixtures split by source family to reduce template leakage. |
| Quality question | Is the ordered semantic label correct and generalizable? | Is the proposition correct, supported, qualified, and in ontology scope? |
| Identity authority | Concept IDs and pair IDs in the InsRel dataset. | Assertion IDs scoped to pinned semantic artifacts; GraphLab IDs remain separate. |
| Current boundary | Preparation and contracts, not InsRel-4K results. | Strict contracts and research pipeline, not a production extraction service. |

The synthetic extraction generator is deterministic and rights-safe, but its examples are not adjudicated gold. Its family-disjoint smoke-test split is too small for reliable model-quality conclusions. Teacher agreement is also not independent truth in either track [ON-REPO].

## Recorded result: contract validity is insufficient

The v0.4 semantic audit reports that all 24 chunks were contract-valid. Offline review classified only **2 of 8 assertions correct**, with 2 partial and 4 incorrect; 17 abstentions were reviewed separately. Human confirmation remained pending, and the report recommends against training on those outputs [ON-REPO].

**Recorded result:** these numbers describe the preserved Task 21 review, not an independently reproduced benchmark. They provide a useful negative control: a pipeline can satisfy every structural rule while choosing the wrong concept, relation, subject, or scope. Evaluation must therefore report contract validity, evidence-span validity, semantic correctness, coverage/abstention, and adjudication separately.

## Future work with explicit gates

**Design-only:** InsRel-4K targets approximately 4,000 labelled concept pairs with independently reviewed gold; it is a target, not an existing dataset or fixed quota. Its gates include rights-cleared source inventories, adjudicated labels, hard negatives, frozen concept-disjoint splits, baselines, and independently measured quality/resource trade-offs.

**Design-only:** ontology assembly would turn predicted typed relationships into a candidate graph, apply deterministic hierarchy/equivalence validation, and evaluate graph structure and logical consistency before exporting OWL/SKOS or another representation. No such validated assembly result is claimed at the baseline. Logical consistency would still not establish domain correctness, and pairwise classification would not demonstrate document extraction or full ontology authoring [ON-REPO].

## Worked example

For the pair `(InsurancePolicy, Endorsement)`, `other` is the defensible four-class answer unless evidence establishes hierarchy or contextual equivalence; “both appear in policy documents” is insufficient for `broader`.

For “Policy P includes Coverage C with a USD 500 deductible,” extraction may propose `policy_has_coverage(P,C)` and `coverage_has_deductible(C, money(500,USD))`, each with exact evidence and required fields; any conditions remain separately scoped qualifiers. Expected outcome: two document-scoped candidates, not an InsRel `narrower` label or canonical GraphLab merge.

## Practical verification and review

At the pinned Ontony checkout, a reviewer can run:

```bash
python3 -m pytest -q tests/test_extraction_contract.py tests/test_dataset_validation.py tests/test_jsonl_contract.py
```

**Expected outcome:** all selected tests pass on a clean checkout. **Execution status:** not run for this chapter; evidence is *Reviewed against implementation version*. Passing tests would validate executable contract behavior, not extraction quality or gold status.

Then review one artifact from each track:

1. Confirm InsRel schema version, ordered pair direction, source/review metadata, non-gold teacher status, and concept-disjoint split.
2. Confirm extraction ontology/contract digests, domain/range, required qualifiers, evidence revision/digest/span, and assertion kind/status.
3. Reconcile every rejection and abstention; do not delete them before computing coverage.
4. Require human-adjudicated evaluation data before reporting semantic quality. Expected outcome: no pair labels, extraction assertions, or metrics migrate between tracks.

## Common mistakes and trade-offs

- **Using extraction triples as hierarchy labels:** convenient data reuse, but semantic category error.
- **Treating `other` as `related` or `disjoint`:** enlarges the label meaning without an annotation contract.
- **Growing the slice during extraction:** increases coverage while invalidating pins and comparability; version a new slice instead.
- **Random splits:** maximize sample counts but leak concepts or template families. Stricter splits reduce apparent performance while improving generalization evidence.
- **Maximizing assertion yield:** fewer abstentions can look productive while increasing unsupported claims. Report accepted quality and coverage together.

## Exercises with expected outcomes

1. Classify `(PropertyInsurancePolicy, InsurancePolicy)` under InsRel. **Expected:** `narrower`, given definitions establishing that specialization; reverse the pair to obtain `broader`.
2. Map “the policy excludes flood” directly to `broader(Coverage,Exclusion)`. **Expected:** reject the mapping; extraction needs a document-scoped subject, `coverage_has_exclusion`, evidence, and qualifiers.
3. Encounter a claim/FNOL paragraph. **Expected:** `abstained` with `out_of_scope`; no new claim concept or InsRel training pair is created automatically.
4. Change a relation definition in slice 0.1.0. **Expected:** create/version new ontology and contract pins and re-evaluate affected artifacts; do not mutate historical digests silently.

## Summary

InsRel classifies ordered concept pairs; document extraction produces evidence-bearing, source-scoped assertions. Their schemas, evidence, splits, metrics, and promotion gates are intentionally different. The current extraction work pins a proposed 14-concept/10-relation slice, whose strict validation does not make it complete or its outputs true. InsRel-4K and OWL/SKOS assembly remain future research, while the v0.4 audit demonstrates why semantic review must remain independent of contract validity.

## References

- **[ON-REPO]** Ontony, commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: `ontony/schema.py`; `docs/research/INSURANCE_ONTOLOGY_BENCHMARK.md`; `docs/contracts/insurance-ontology-slice-0.1.0.json`; `docs/architecture/EXTRACTION_ASSERTION_CONTRACT.md`, `ONTOLOGY_CONTRACT.md`, `SYNTHETIC_INSURANCE_DATASET.md`, `GRAPH_LAB_ADAPTER.md`, and `OVERVIEW.md`; `docs/experiments/TASK21_V04_SEMANTIC_AUDIT.md`; tests named in the verification section.
- **[GL-REPO]** GraphLab, commit `eb298dc14454e67392193dc59b0a81c5170beeb4`, `docs/research/cross-project-readiness-plan.md` and `docs/architecture/ontony-adapter-integration.md`, for the independent-track rule and offline adapter boundary.


# Chapter 5. Chunking and Table Evidence in Ontony {#chapter-5}

> **Evidence and example status:** Ontony behavior is **implemented/test-backed** at commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: source and tests exist, but this chapter did not execute them. The `108 / 1,228` table figure is a **recorded result**, not a reproduction or an accuracy score. Examples marked conceptual are **conceptual illustrations**, not additional Ontony schemas [ON-REPO].

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain Ontony’s deterministic sentence segmentation and greedy packing policy;
- preserve document-family partitions before chunks reach teacher or student workflows;
- distinguish code-point, UTF-16 code-unit, and UTF-8 byte coordinates;
- retain table, row, column, header, cell, and source-location evidence; and
- interpret the recorded table-extraction gate without overstating readiness.

Read Chapters 3 and 4 first. You should be comfortable with immutable canonical text, half-open spans, and the difference between evidence preparation and semantic extraction.

## Why chunking is an evidence boundary

Ontony’s chunker creates model-input windows; it does not perform OCR, inference, semantic or embedding chunking, training, or table flattening. Its output must remain reproducible from canonical text, a complete chunking configuration, and a pinned token counter. A chunk is never a new evidence authority [ON-REPO].

![Figure 5.1 — Chunking as an evidence boundary](diagrams/v2-chunk-evidence-boundary.svg)

*Figure 5.1. Canonical text, partition, configuration, and tokenizer pin produce deterministic chunks with exact UTF-16 ranges and structured table metadata. Lossless or manifest-digest mismatch, `unbreakable_sentence`, and `family_partition_leak` fail closed rather than silently degrading evidence. Source: `shared/diagrams/v2-chunk-evidence-boundary.dot`.*

The implemented version is `ontony-sentence-chunking-0.1.0`, with manifest schema `ontony-chunk-manifest-0.1.0`. The default 8,192-token sequence budget reserves 512 tokens for prompt/context and 512 for output, leaving 7,168 document tokens. A 16,384-token configuration is supported as a controlled option, not as evidence that a particular model or GPU can process that sequence length.

## Deterministic segmentation and packing

The policy is deliberately inspectable:

1. Scan canonical text without rewriting it. Recognize ordinary and Unicode sentence terminators, closing punctuation, and following whitespace.
2. Suppress false stops for configured abbreviations, decimals, money, dates, initials, and numbered clauses or section references. Tests include `Acme Inc.`, `$1.50`, `J. Smith`, `No. 4.2`, and `section 4.2`.
3. Greedily pack whole units up to the document-token budget. Prefer a paragraph break once the current group reaches the configured fraction of that budget.
4. Recount the packed text: tokenization across sentence boundaries need not equal the sum of separate counts.
5. Split an oversized sentence first at semicolons or colons, then at whitespace. Record sentence identity, fragment index/count, and fallback reason. Fail with `unbreakable_sentence` when no safe split fits; never truncate.
6. Emit exact chunk text, absolute half-open UTF-16 ranges, configuration and manifest digests, tokenizer identity/revision, and content-derived chunk IDs. Non-zero sentence overlap is rejected by this version.

The default offline counter is a deterministic regular-expression counter for tests and dry runs. Adapters also exist for a local `tokenizer.json` and a locally available Hugging Face tokenizer. The default model-tokenizer pin is recorded, but using the fallback counter does not establish that the pinned model tokenizer was loaded. Teacher and student receive the same chunk text even if their token counts differ [ON-REPO].

For a prose-only contiguous fixture, verification should establish:

```text
concat(chunks in source order) == canonical_text
utf16_slice(canonical_text, chunk.start, chunk.end) == chunk.text
repeat(document, config, counter).manifest_digest == prior manifest_digest
```

Table regions need an explicit coverage policy as well; do not assume arbitrary overlapping caller-supplied regions form a safe partition.

## Family partitions come before chunks

`CanonicalDocument` distinguishes `source_family`, `document_family`, and `partition`. Every chunk inherits these values. `chunk_documents` builds a family-to-partition map and raises `family_partition_leak` if one document family appears in multiple partitions. This prevents a later chunk-level split from leaking related documents into train and holdout sets [ON-REPO].

The check does **not** discover related documents, assign near-duplicate families, or freeze a dataset. Family construction and the initial document-level partition remain upstream governance tasks. Put revisions, duplicates, shared templates, and related endorsements in one family unless the experiment explicitly tests revision generalization.

**Recorded result:** the 32-document chunking report describes 25 document families, 233 chunks at 8,192 tokens, and 117 at 16,384. It also says that no document family crossed partitions and that the candidate split was still not frozen. No structured table regions were supplied for those private PDFs. These are preserved run facts, not current corpus contents or independent verification [ON-REPO].

## The coordinate distinction is contractual

These Ontony/SCEP coordinate contracts must not be collapsed:

| Producer or contract | Canonical range convention |
|---|---|
| Ontony extraction assertions (`EvidenceRef`) | Half-open **Unicode code-point** offsets, `unicode_code_points` |
| Ontony chunk manifests and table extraction | Half-open **UTF-16 code-unit** offsets, `utf16_code_units` |
| SCEP canonical Markdown ranges | Half-open **UTF-16 code-unit** ranges into the normalized structural projection |
| SCEP Markdown original-source ranges | Half-open **UTF-8 byte** offsets into immutable source bytes |

Ontony’s extraction and chunking contracts both name `utf8-nfc-lf-v1`, but sharing a canonicalization label does not make their offset units interchangeable. SCEP’s Markdown profile uses NFC/LF canonical text and explicitly separates canonical ranges from original-source spans [ON-REPO] [CE-REPO].

For conceptual text `A😀B`, the coordinates differ as follows:

| Character | Code-point range | UTF-16 range |
|---|---:|---:|
| `A` | `[0, 1)` | `[0, 1)` |
| `😀` | `[1, 2)` | `[1, 3)` |
| `B` | `[2, 3)` | `[3, 4)` |

Thus `😀B` is `[1, 3)` in code points and `[1, 4)` in UTF-16 code units. ASCII examples hide this difference. An adapter must select or convert against the exact identified text, reject a range that splits a surrogate pair, and never repair a mismatch by relabeling the numbers. Original source bytes are a third coordinate space, not an intermediate through which canonical offsets should be guessed [CE-REPO].

## Table evidence is structural, not a flattened value

The chunker accepts `TableRegion` metadata containing a table ID, UTF-16 region, header-row count, rectangular rows, and optional caption. A `ChunkTable` preserves that structure and marks whether the chunk covers only part of the region. It does not invent cell-level semantics.

The separate `ontony-bbox-table-extraction-0.1.2` slice consumes Poppler `pdftotext -bbox-layout` word geometry together with layout text. It emits table, row, column, and cell IDs; page and bounding boxes; row roles; header paths; row labels; unit hints; numeric/type hints; and canonical UTF-16 spans. It performs no OCR or model calls [ON-REPO].

A numeric cell is eligible as evidence only when its context and location survive the gate:

- it belongs to a `data` row, not a caption, header, units, or descriptive row;
- a row label and non-empty ordered header path are present;
- its exact source span resolves against the identified canonical text; and
- ambiguous or unresolved matches remain rejected or quarantined.

A whitespace-normalized match is acceptable only when unique and ordered; `source_text` then retains the exact canonical substring while display `text` may contain normalized spacing. Extracted candidates and diagnostics remain visible. “Accepted” describes this evidence gate, not semantic correctness, ontology compatibility, or permission to train.

## Recorded table result and teacher-readiness warning

**Recorded result only:** the seven-document header-reconstruction report records **108 accepted numeric cells out of 1,228 total numeric cells**. The categories reconcile as 108 accepted data-row cells, 1,119 rejected data-row cells, and one numeric cell in a caption. The report states 8.8% accepted coverage [ON-REPO].

Do not turn this ratio into extraction precision, recall, table-detection accuracy, or semantic accuracy. It is a fail-closed coverage result on seven selected crop-insurance documents. The same report records zero detected unit rows, only two continuation candidates, and no ontology-compatibility evaluation. It explicitly concludes that the output is **not teacher-ready**. No teacher call, inference, training, or ontology activation is implied, and this chapter did not access the private manifests.

## Practical verification

At the pinned Ontony checkout, the focused source tests are:

```bash
python3 -m pytest -q tests/test_chunking.py tests/test_table_extraction.py
```

Expected outcome from the test design: deterministic reruns, exact UTF-16 slicing, protected punctuation, safe overflow failure, family-leak rejection, structured multi-level headers, ordered offset resolution, and bare-numeric diagnostics. **Execution status for this chapter: not run.** The existence of these tests is implementation evidence; it is not a fresh test result [ON-REPO].

For new fixtures, additionally test emoji before a span, combining characters, repeated cell text, ambiguous whitespace matches, cross-page candidates, empty input, and an unbroken oversized token. Verify exact `source_text` where normalized display text differs. Treat skipped private-data tests as “not evaluated,” never as proof that private files or rights are present.

## Common mistakes and trade-offs

| Mistake or trade-off | Consequence | Required response |
|---|---|---|
| Splitting at every period | Decimal and clause corruption | Version protected patterns and test true stops |
| Budgeting document text alone | Prompt/output overflow | Pin the complete sequence budget and tokenizer |
| Splitting families after chunking | Train/holdout leakage | Partition families upstream; inherit and validate |
| Reusing code-point spans as UTF-16 | Wrong quotes after supplementary characters | Convert explicitly or fail closed |
| Flattening a table into prose | Detached headers, units, and rows | Preserve structured regions and cell lineage |
| Accepting every resolved number | Context-poor pseudo-evidence | Apply data-row/header/row-label/span gates |
| Reporting 108/1,228 as quality | Misleading readiness claim | Preserve the recorded scope and blocked-teacher warning |

Larger chunks reduce boundary problems but increase cost and mix contexts. Smaller chunks focus extraction but increase anaphora and cross-chunk dependencies. Deterministic boundaries improve auditability, not linguistic perfection.

## Exercises and expected outcomes

1. **Supplementary character:** Place `😀` immediately before an evidence quote. Expected outcome: code-point and UTF-16 ranges differ by one; each resolves only under its declared slicer.
2. **Family leak:** Assign two revisions of one document family to train and holdout. Expected outcome: `family_partition_leak`; no corpus manifest is accepted.
3. **Oversized token:** Use a token longer than the complete document budget with no safe break. Expected outcome: `unbreakable_sentence`, not a successful truncated prefix.
4. **Repeated cell:** Resolve two identical values in source order, then request an earlier value after the cursor has advanced. Expected outcome: ordered matches succeed; backward recovery is unresolved rather than guessed.
5. **Headerless matrix:** Supply numeric cells without row labels or header paths. Expected outcome: candidates remain diagnostically visible but are ineligible as accepted numeric evidence or teacher input.

## Summary

Ontony’s chunker deterministically partitions identified canonical text, budgets complete sequences, and preserves family partitions and exact UTF-16 ranges. Table extraction adds structural and geometric evidence rather than flattening values. Extraction assertions instead use code-point spans, while SCEP distinguishes canonical UTF-16 ranges from original UTF-8 bytes. The recorded 108/1,228 result is a narrow fail-closed coverage report and an explicit teacher-readiness warning—not a quality benchmark.

## References

- **[ON-REPO] — Implemented/test-backed and recorded result.** Ontony, commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`, branch `research/task21-v04-semantic-audit`: [`ontony/chunking.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/ontony/chunking.py), [`ontony/table_extraction.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/ontony/table_extraction.py), [`ontony/extraction_contract.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/ontony/extraction_contract.py), [`tests/test_chunking.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/tests/test_chunking.py), and [`tests/test_table_extraction.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/tests/test_table_extraction.py). Recorded reports: [`TASK72_CORPUS_CHUNKING.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK72_CORPUS_CHUNKING.md) and [`TASK77_TABLE_HEADER_RECONSTRUCTION.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK77_TABLE_HEADER_RECONSTRUCTION.md); neither was reproduced here.
- **[CE-REPO] — Implemented/test-backed contract evidence.** Content Extractor / SCEP, commit `c58a097c3a6bb0744b3ea929a5a8a5512375d72e`: [`markdown-structure-and-source-coordinates.md`](https://github.com/synanton/content_extractor/blob/c58a097c3a6bb0744b3ea929a5a8a5512375d72e/docs/markdown-structure-and-source-coordinates.md), [`CanonicalRange.java`](https://github.com/synanton/content_extractor/blob/c58a097c3a6bb0744b3ea929a5a8a5512375d72e/java/extraction-spi/src/main/java/org/synanton/extraction/spi/model/CanonicalRange.java), and [`extraction_payload.proto`](https://github.com/synanton/content_extractor/blob/c58a097c3a6bb0744b3ea929a5a8a5512375d72e/java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_payload.proto). The protobuf permits typed coordinate units; the Markdown profile supplies the specific UTF-16 canonical and UTF-8 original-source behavior.
- **[SYN-DEVELOPER-GUIDE] — Illustrative implementation guidance.** *Developer Guide: Semantic Extraction and Ontology Interpretation Engine*, especially coordinate verification, sentence packing, and table-context checks. Its pseudocode is not a replacement for the executable Ontony contracts.

Source IDs resolve in the source catalog.


# Chapter 6. Semantic Extraction and Ontology Interpretation {#chapter-6}

> **Evidence and example status:** The target pipeline is **design-only**. Separate Ontony contracts, validators, a backend-neutral harness, and offline GraphLab adapters are **implemented/test-backed** at commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`, not an integrated pipeline. The semantic audit is a **recorded result** with human confirmation pending. Examples are **conceptual illustrations**, not schemas or executions [ON-REPO] [SYN-ENGINE-GUIDE].

## Learning objectives and prerequisites

After this chapter, you should be able to:

- separate source-level semantic proposals from ontology commitments;
- bound source-local resolution and ontology-slice retrieval;
- specify a versioned interpretation with rationale and alternatives;
- distinguish deterministic validation from semantic disposition; and
- label implemented components and design stages accurately.

Read Chapters 4 and 5. Familiarity with exact evidence, ontology identifiers, domain/range, and abstention is assumed.

## Why the stages must remain separate

Direct text-to-ontology generation couples discourse understanding, reference resolution, schema selection, and constraints. Valid output can hide wrong subjects, relations, statement kinds, or qualifiers. Source meaning must survive ontology failure.

The target sequence is:

![Figure 6.1 — Why extraction and interpretation stages stay separate](diagrams/v2-stage-separation.svg)

*Figure 6.1. Source evidence, semantic proposal, local reference resolution, bounded ontology slice, interpretation, validation, disposition, and candidate handoff remain distinct. Dashed stages are design-only; implemented contracts do not constitute an integrated pipeline. Source: `shared/diagrams/v2-stage-separation.dot`.*

This separation resembles the Extract–Define–Canonicalize research pattern, but that paper is architectural precedent, not evidence that Ontony implements this pipeline or that a particular mapping is correct [RES-EDC-2024].

## Current implementation versus target design

The distinction is easiest to preserve as an explicit evidence ledger:

| Stage or capability | Status at the pinned baseline | Boundary |
|---|---|---|
| Strict extraction assertion and bundle contracts | **Implemented/test-backed** | Pydantic models reject unknown fields and pin the ontology and contract |
| Experimental v0.4 JSONL request/parser/validator | **Implemented/test-backed** | Separate experiment; direct ontology-conditioned output, not a separate proposal-plus-interpretation engine |
| Fixed insurance ontology slice | **Implemented/test-backed** contract input | Small `0.1.0` proposed slice, not a dynamic retriever |
| Source-local resolver as an independent stage | **Design-only** | Existing resolution-status fields do not implement the target resolver |
| Bounded ontology-slice retrieval | **Design-only** | Current code loads a fixed slice; ranking and dependency closure are target behavior |
| Versioned interpretation artifact with alternatives | **Design-only** | Do not confuse an asserted `predicate` with a preserved mapping-decision record |
| Structural, evidence, and ontology checks | **Implemented/test-backed** in current contracts | Coverage is contract-specific, not proof of complete semantic validation |
| Target governed disposition workflow | **Design-only** as an integrated sequence | Current review statuses and guide dispositions require an explicit mapping |
| Backend-neutral inference harness | **Implemented/test-backed** orchestration | Caller supplies the backend; the harness itself loads no model |
| Ontony–GraphLab sidecar adapters | **Implemented/test-backed** offline slices | No live SCEP handoff, canonical construction engine, or GraphLab storage mutation |
| Full source-proposal-to-accepted-assertion integration | **Design-only**; no integrated implementation established | The guides describe a roadmap, not a current runtime [ON-REPO] [GL-REPO] |

Cite executable modules for current behavior and guides for target behavior; never join them into an imaginary demonstration.

## Stage 1: preserve a source-level semantic proposal

A proposal records what the passage appears to express before selecting target ontology identifiers. **Engineering recommendation:** preserve exact subject and object surfaces, the source relation phrase, statement kind, polarity, modality, attribution, temporal and jurisdictional scope, conditions, exceptions, qualifiers, and exact evidence references. Use `null` or an explicit unresolved state rather than inventing a value [SYN-ENGINE-GUIDE].

Statement kind is not a predicate: a definition mentioning coverage is not a grant, and describing an endorsement does not automatically assert a modification. Keep the vocabulary small and versioned, with `unknown` available. Evidence must cover the complete claim and qualifiers; an exact but broad quote establishes location, not adequacy. Models cannot manufacture missing subjects, currency, attribution, or spans.

## Stage 2: resolve only source-local references

A resolver may link “this limit” to a nearby limit when context justifies it. Record candidate target, method, evidence, and status; multiple antecedents remain ambiguous. This is not cross-document identity or permission for a graph merge. Explicit identifiers outrank context; labels, embeddings, and confidence only generate candidates. GraphLab owns later canonical graph identity [SYN-ENGINE-GUIDE].

## Stage 3: retrieve a bounded ontology slice

A slice is the exact interpretation working set, not similar labels or an entire ontology prompt. Include selected IDs, definitions, synonyms, domain/range, relevant hierarchy, qualifier requirements, and necessary constraints; retain materially rejected candidates.

Bind it to ontology ID/version/digest, retriever version/configuration, selected IDs, and slice digest. Bound candidates plus required dependency closure. If necessary context exceeds the limit, return an incomplete-slice diagnostic. Similarity ranks candidates; it never authorizes equivalence [SYN-DEVELOPER-GUIDE].

At the current Ontony baseline, `insurance-ontology-slice-0.1.0.json` is a fixed proposed slice containing 14 concepts and ten relations. The executable contract validates against its pinned digest. That is useful deterministic conditioning, but it is not the guide’s dynamic, proposal-specific retrieval stage [ON-REPO].

## Stage 4: produce an interpretation, not a silent overwrite

An interpretation links an immutable proposal to an immutable ontology snapshot. Record target IDs, rationale, evidence, compatibility checks, alternatives, resolver/interpreter versions, and an outcome such as mapped candidate, ambiguous, unsupported mapping, or ontology gap.

Consider a **synthetic** example, not a quotation from the corpus:

| Target stage | Inspectable result |
|---|---|
| Proposal | Surface `HIP-WI`; relation surface `modifies`; source statement kind and exact evidence retained; no target class selected |
| Local resolution | `this endorsement` linked to the `HIP-WI` mention as a candidate, with both passages cited |
| Slice | `ontony:Endorsement`, `ontony:Coverage`, `ontony:InsurancePolicy`, and `ontony:endorsement_modifies_policy`, with definitions and domain/range |
| Interpretation | `Endorsement` is a candidate if its definition and participant roles fit; `Coverage` is retained as a rejected alternative with a reason |
| Validation/disposition | IDs and domain/range can pass while semantic review remains `needs_review`; no trusted promotion occurs |

If the source meaning is clear but no target concept fits, return `ontology_gap`. If several readings remain viable, preserve `ambiguous`. If a proposed target is unjustified, return `unsupported_mapping`. None of these outcomes rewrites the source proposal or automatically edits the ontology.

The recorded Task 21 audit shows why this matters. It reports 24/24 contract-valid chunks but only 2/8 assertions correct, with two partial and four incorrect. One error encoded HIP-WI as `Coverage` rather than an endorsement; other errors included a definition treated as modification and unsupported exclusion/eligibility mappings. These are **recorded agent-review findings with human confirmation pending**, not an independently reproduced benchmark. They falsify any inference from contract validity to semantic correctness [ON-REPO].

## Stage 5: validate, then assign a governed disposition

Validation should emit typed, stage-local checks rather than one boolean:

1. **Structural:** recognized versions, required fields, valid JSON/JSONL framing, no duplicate keys, and resolvable references.
2. **Evidence:** exact quote/span equality against the declared revision and coordinate unit, plus support for every material component.
3. **Ontology:** IDs exist in the pinned slice; relation direction, domain/range, typed values, qualifiers, and statement-kind compatibility are checked.
4. **Semantic review:** the complete meaning and mapping are adequate, alternatives are handled, and no unresolved reference is hidden.
5. **Disposition:** accept only under the applicable policy; otherwise route to review, abstention, rejection, or ontology evolution.

Current models enforce subsets: asserted assertions require a resolved subject, allowed predicate, compatible object, and evidence or a typed exception. Bundles bind evidence to manifest revisions and reject missing premises and cycles. These controls cannot decide whether source meaning was interpreted correctly [ON-REPO].

Keep the guide’s dispositions distinct: `invalid` is an integrity failure; `insufficient_evidence` blocks a reliable source claim; `ambiguous` preserves alternatives; `ontology_gap` identifies missing representational coverage; `unsupported_mapping` rejects a target commitment; `needs_review` requests adjudication. They are not interchangeable and are not all present as one current runtime enum.

## Worked verification and failure analysis

For a small offline fixture, verify without a model:

1. Load a rights-cleared fixture and its evidence identity.
2. Hand-author the proposal and local-reference candidates.
3. Generate the slice twice; compare selected IDs and digest.
4. Require definition-based rationales for alternative interpretations.
5. Run applicable checks, preserve typed failures, and confirm failed evidence cannot become accepted through mapping.
6. Preserve each proposal, slice, interpretation, diagnostic, and disposition separately.

The developer guide recommends precisely this kind of narrow vertical slice with hand-authored fixtures or a fake backend. It is a **design recommendation for future implementation**, not a command this chapter ran [SYN-DEVELOPER-GUIDE].

## Common mistakes and trade-offs

- **Calling the target pipeline current:** isolated implemented contracts become an imaginary integrated service. Maintain a capability ledger.
- **Retrieving only labels:** prompt size falls, but definitions and constraints needed to reject superficial matches disappear.
- **Unbounded closure:** semantic context improves while cost and irrelevant alternatives grow. Bound candidates and record required dependencies.
- **Resolving globally too early:** fewer unresolved mentions come at the cost of false merges. Keep local candidates and GraphLab authority separate.
- **Treating formal fit as semantic proof:** domain/range can validate the wrong relation perfectly. Keep semantic review and disposition explicit.
- **Repairing gaps during extraction:** immediate ontology edits contaminate evaluation and historical interpretations. Use governed change proposals.

## Exercises and expected outcomes

1. **Definition versus grant:** Hand-author a proposal for `Emergency repair means reasonable work needed to prevent further damage.` Expected outcome: statement kind `definition`; no coverage grant is manufactured even if a target grant relation exists.
2. **Ambiguous antecedent:** Present `This limit does not apply` after two plausible limits. Expected outcome: the reference remains ambiguous; no target limit edge or accepted assertion is created.
3. **Empty slice:** Retrieve no candidate for a clear source meaning. Expected outcome: first inspect seeds and dependency policy; if representation is genuinely absent, record `ontology_gap`, not a nearest-label mapping.
4. **Version change:** Change an ontology definition and digest without changing labels. Expected outcome: a new slice and interpretation cache namespace; the old proposal and old interpretation remain inspectable.

## Summary

The target architecture preserves source meaning before resolving local references, retrieving a bounded ontology slice, proposing versioned mappings, and applying validation and governed disposition. Ontony currently provides strict contracts, deterministic checks, a fixed slice, an inference harness, and offline adapters—not that complete pipeline. The recorded 24/24 contract-valid but 2/8 semantically correct audit is a warning to keep contract, evidence, interpretation, and acceptance decisions separate.

## References

- **[ON-REPO] — Implemented/test-backed and recorded result.** Ontony, commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: [`ontony/extraction_contract.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/ontony/extraction_contract.py), [`ontony/jsonl_contract.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/ontony/jsonl_contract.py), [`ontony/inference_harness.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/ontony/inference_harness.py), and [`insurance-ontology-slice-0.1.0.json`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/contracts/insurance-ontology-slice-0.1.0.json). Recorded audit: [`TASK21_V04_SEMANTIC_AUDIT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK21_V04_SEMANTIC_AUDIT.md), human confirmation pending; not reproduced here.
- **[GL-REPO] — Implemented/test-backed offline boundary.** GraphLab, commit `eb298dc14454e67392193dc59b0a81c5170beeb4`: [`app/graphlab/ontony_adapter.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/app/graphlab/ontony_adapter.py) and [`canonical-construction-contracts.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/architecture/canonical-construction-contracts.md). The sidecar is offline; the construction document explicitly says no construction engine.
- **[RES-EDC-2024] — Primary research.** Zhang and Soh, [*Extract, Define, Canonicalize: An LLM-based Framework for Knowledge Graph Construction*](https://aclanthology.org/2024.emnlp-main.548/), EMNLP 2024, DOI `10.18653/v1/2024.emnlp-main.548`. Precedent for separating open extraction from later schema canonicalization, not validation of Ontony.
- **[SYN-ENGINE-GUIDE] — Engineering recommendation / design-only target.** *Semantic Extraction and Ontology Interpretation Engine*, especially Stages 2–7 and the implementation roadmap.
- **[SYN-DEVELOPER-GUIDE] — Illustrative implementation guidance / design-only vertical slice.** *Developer Guide: Semantic Extraction and Ontology Interpretation Engine*, especially bounded slices, deterministic checks, and the suggested first vertical slice.

Source IDs resolve in the source catalog.


# Chapter 7. Teacher Pipelines, Human Review, and Source Rights {#chapter-7}

> **Evidence and example status:** The InsRel teacher-set and HITL workflows described here are **implemented/test-backed** at Ontony commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`; tests were inspected, not run for this chapter. Archived teacher reports are historical evidence, not fresh execution. Document-extraction cache fields recommended by the guides are **design recommendations**, not claims about a current v0.4 runner. Examples are **conceptual illustrations** using no credentials or private data [ON-REPO].

## Learning objectives and prerequisites

After this chapter, you should be able to:

- preserve raw teacher requests, responses, failures, usage, and normalized pseudo-labels;
- derive and audit exact teacher cache and request identities;
- enforce digest-bound request approval, correction, reapproval, and response review;
- reconcile unknown submission outcomes without duplicate provider calls; and
- separate source rights, private artifacts, and public reporting.

Read Chapters 5 and 6. This chapter concerns operational governance, not model quality or authorization to invoke a provider.

## Two tracks must not be confused

The pinned repository implements an **InsRel concept-pair** teacher pipeline and event-sourced HITL wizard. It also contains extraction contracts and archived extraction-teacher reports. The pair workflow does not prove that every historical extraction runner exists at this baseline; use the editorial baseline and each report’s scope before claiming reproducibility [ON-REPO].

The governance invariant is:

![Figure 7.1 — Teacher and HITL governance across two separate tracks](diagrams/v2-teacher-hitl-lifecycle.svg)

*Figure 7.1. Rights-cleared frozen input yields a non-gold teacher candidate; exact-digest human decisions gate acceptance and corrections require reapproval. The InsRel and extraction tracks share governance invariants but not evidence status. Source: `shared/diagrams/v2-teacher-hitl-lifecycle.dot`.*

A dry run can construct requests without a key or provider callback. A real provider path additionally requires budget confirmation, a ready preflight, an approved request-review workflow, and approval of every exact request digest before the first callback [ON-REPO].

## Raw teacher artifacts are the audit unit

An InsRel **teacher set** binds one dataset snapshot and teacher configuration. Its identity includes the dataset digest, annotation generation, prompt digest, and dry-run/live mode. The annotation generation includes prompt version, provider, model, endpoint, temperature, and maximum output tokens. A change to those identity inputs creates a new teacher set rather than rewriting history.

The implemented layout is:

| Artifact | What it preserves |
|---|---|
| `manifest.json` | Teacher-set ID, dataset ID/version/digest, generation, prompt identity, mode |
| `model.json` | Provider, model, optional revision, sanitized endpoint, non-secret metadata, generation parameters |
| `prompt/` | Exact system prompt, user template, versions and digests |
| `requests/` | Exact rendered messages and request identity, written before invocation |
| `responses/` | Raw response text/digest, provider payload, finish reason, usage/source, attempts, accepted attempt, error |
| `annotations/` | Normalized relation, explanation, teacher-cited evidence, validation/error state, request/response links |
| `executions/` and `report.json` | Run status, counts, stale/resume information, and report data |

Malformed output and provider failures are preserved, not converted into empty success. Requests persist before calls. Raw text remains separate from annotations so parsing can improve without another provider request [ON-REPO].

Teacher output has `label_origin: teacher`, `review_status: pending_review`, and `gold: false`. Applying annotations creates a silver pilot dataset; it does not create gold. Agreement with those labels later measures student-to-teacher agreement unless independent human adjudication establishes a reference set.

## Cache identity and resume semantics

For the implemented pair workflow, `_input_digest` hashes canonical JSON containing:

```text
messages + prompt_version + provider + model + base_url
+ temperature + max_tokens
```

The request ID derives from pair ID and input digest. `request_sha256` hashes the complete request record except that digest field itself, thereby covering the request’s additional identity and direction fields. Resume reuses an annotation only when its `input_sha256` exactly matches the current messages and configuration. A stale annotation is archived under its old generation before replacement; historical generations remain available [ON-REPO].

Do not generalize this pair key to document extraction. **Engineering recommendation:** a semantic-extraction cache should also bind chunk/source identity, semantic and interpretation contracts, ontology/slice, model revision, prompt bundle, decoding, retriever, interpreter, and validator versions. Changed inputs create a new namespace [SYN-DEVELOPER-GUIDE]. This does not imply those fields exist in the pair runner or that a current v0.4 runner is available.

## Costs, limits, and usage evidence

Live pair annotation requires `--confirm-budget` and a positive `--max-calls`. The preflight manifest can additionally bind a hard spend cap, accepted-call cap, attempted-request cap, and accepted/attempted token caps. With `max_retries = r`, attempted requests can reach `max_calls × (r + 1)`, so retries belong in the budget calculation [ON-REPO].

Responses record token `usage` as either `provider_reported` or `missing`. Missing usage is unknown, not zero. The basic teacher workflow does not calculate or enforce provider pricing; use approved caps, conservative batches, and provider-side spend controls. A remaining budget is not execution approval.

## Exact-digest HITL approval

The HITL workflow is an append-only event state machine. It never calls a provider and never edits raw responses, normalized annotations, pilot data, or source manifests. A reviewer sees the exact request and chooses `approve`, `needs_correction`, `reject`, or `cannot_decide` [ON-REPO].

Approval binds the payload, not just a pair ID:

1. Build the request from the frozen dataset and configuration.
2. Recompute its effective request digest for review.
3. Record reviewer, timestamp, choice, artifact digests, and exact request digest in `events.jsonl`.
4. At execution, recompute the digest from the actual request and reject any mismatch.
5. Before the first provider callback, verify preflight, dataset/provider identities, limits, workflow coverage, and approval for every request.
6. Append `submission_started` before invoking the provider callback.

Reviewer identity is attribution, not authentication. Keep the local wizard bound to `127.0.0.1` until an authentication decision exists.

## Correction, reapproval, and response review

A `needs_correction` decision requires one of the finite correction choices, such as `wrong_direction` or `insufficient_or_incorrect_evidence`. Applying the structured correction deterministically creates a revised request and a new digest. The prior decision is no longer active; approval of the old digest cannot execute either payload. The revised request must be reviewed and approved again [ON-REPO].

Direction correction preserves canonical pair identity. If the request is reversed, response review maps the teacher relation back to canonical A→B direction while retaining the original teacher relation for audit.

Response review is a separate workflow built from the immutable teacher set. Every decision requires both the exact request digest and raw-response digest; annotation and artifact digests are also retained. Relation correctness and evidence sufficiency are independent choices: a relation can be correct while evidence is insufficient. Ambiguous, malformed, unsupported, and cannot-decide outcomes do not force a label or promote gold.

## Unknown submission outcomes

A callback exception does **not** prove non-delivery: the provider may have accepted the request before the error. Likewise, a process can stop after `submission_started`. Both cases yield `outcome_unknown`, not `not_sent` [ON-REPO].

Unknown or unresolved submissions block reopening and resubmission for the pair, even if a newer request has another digest. Reservations never expire merely with age. An authorized reviewer must inspect provider evidence and append a reconciliation:

| Outcome | Meaning | Effect |
|---|---|---|
| `accepted` | Provider evidence confirms acceptance | Resubmission blocked |
| `rejected` | Provider evidence confirms rejection | Resubmission blocked |
| `not_sent` | Evidence confirms no request arrived | Reopen/reapproval and resubmission allowed |
| `unresolved` | Outcome cannot be established | Blocks remain |

Each reconciliation records reviewer, timestamp, request digest, and an evidence reference. This is duplicate-spend and duplicate-label protection, not a guarantee that provider APIs are idempotent.

## Source rights and private artifacts

Public accessibility is not permission for every downstream use. Record separate decisions for:

- local acquisition and retention;
- text extraction and canonicalization;
- external teacher-provider processing, including processing location;
- ML training and evaluation;
- redistribution of sources, derived text, annotations, and reports.

Pin source revision, terms URL, decision scope, approver, digest, and restrictions. Local-processing approval does not imply teacher processing, training, publication rights, or semantic support for a relation [ON-REPO].

Canonical text, chunks, prompts, raw responses, caches, corrections, review exports, and audits can also contain private source content. Keep them in access-controlled ignored storage; publish only authorized aggregates and digests. Private-candidate tests skip when fixtures are absent; a skip proves neither presence nor readiness.

Never place API keys in configuration, requests, responses, workflow directories, or reports. The teacher endpoint validator rejects embedded credentials, query strings, and fragments. Do not read or print `.env`; use the designated environment variable and provider controls.

## Practical verification

At the pinned Ontony checkout, focused offline checks are:

```bash
python3 -m pytest -q tests/test_teacher.py tests/test_hitl.py tests/test_private_candidate_data.py
```

Expected outcomes from test design: dry runs make no call, live gates block unapproved callbacks, stale inputs cannot resume, raw artifacts remain immutable, corrected digests require reapproval, response digests are mandatory, and unknown submissions block duplicates. Private-data tests may skip when fixtures are absent. **Execution status for this chapter: not run** [ON-REPO].

For a new run, verify all digests, accepted retry, usage source, approved limits, rights scope, and absence of secrets or private text from public artifacts.

## Common mistakes and trade-offs

| Mistake | Risk | Required response |
|---|---|---|
| Keeping only parsed labels | Failures and provider evidence disappear | Preserve raw requests/responses and attempts |
| Caching by pair or chunk ID alone | Changed prompts or models contaminate results | Use exact interpretation-bearing identity |
| Approving “the item” | Edited payload inherits approval | Approve and recompute the exact digest |
| Treating failure as `not_sent` | Duplicate provider calls and spend | Reconcile with evidence first |
| Treating teacher output as gold | Pseudo-label errors become benchmarks | Separate human adjudication |
| Equating local use with all rights | Unauthorized external processing or publication | Record each right separately |

## Exercises and expected outcomes

1. **Digest tampering:** Approve a request, then alter one message character without changing pair ID. Expected outcome: recomputed digest differs and the provider callback is not invoked.
2. **Correction cycle:** Record `needs_correction: wrong_direction`, regenerate, and try the old approval. Expected outcome: old and new payloads are unapproved until the revised digest receives its own approval.
3. **Crash after reservation:** Stop after `submission_started`. Expected outcome: `outcome_unknown`; reopening and all resubmission remain blocked until evidence-based reconciliation.
4. **Malformed response:** Return invalid JSON with provider usage present. Expected outcome: raw response, digest, usage, and error persist; annotation remains non-gold and pending review.

## Summary

Trustworthy teacher pipelines preserve immutable raw artifacts, exact cache identities, usage and cost evidence, and non-gold pseudo-labels. HITL approval binds decisions to request and response digests; corrections invalidate old approvals; unknown submissions require reconciliation rather than retry. Rights are use-specific, and private sources as well as their derived chunks, prompts, responses, caches, and reviews must remain outside unauthorized public artifacts.

## References

- **[ON-REPO] — Implemented/test-backed.** Ontony, commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: [`ontony/teacher.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/ontony/teacher.py), [`ontony/hitl.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/ontony/hitl.py), [`tests/test_teacher.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/tests/test_teacher.py), [`tests/test_hitl.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/tests/test_hitl.py), and [`tests/test_private_candidate_data.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/tests/test_private_candidate_data.py). Operational contracts: [`TEACHER_SETS.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/operations/TEACHER_SETS.md), [`TEACHER_SET_PREFLIGHT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/operations/TEACHER_SET_PREFLIGHT.md), and [`HITL_REVIEW.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/operations/HITL_REVIEW.md).
- **[SYN-DEVELOPER-GUIDE] — Engineering recommendation.** *Developer Guide: Semantic Extraction and Ontology Interpretation Engine*, especially persistence, cache identity, and private-artifact handling. Its broader semantic-extraction cache is illustrative guidance, not the literal InsRel pair-cache schema.
- **Editorial repository baseline.** *Evidence and Verification Status* records the current Ontony baseline and warns that v0.4 teacher-run material belongs to sibling commit `324b330`; do not assume its runner exists at the current baseline.

Source IDs resolve in the source catalog.


# Chapter 8. GraphLab G0 Document Graphs {#chapter-8}

> **Evidence and example status:** GraphLab G0 contracts and lifecycle behavior are **implemented/test-backed** at commit `eb298dc14454e67392193dc59b0a81c5170beeb4`: executable source, controlled fixtures, and tests were inspected, not run for this chapter. Demo counts below come from committed fixtures and tests. G0 is a controlled deterministic research slice, not a production platform, an open-domain extractor, or the later canonical-construction engine [GL-REPO].

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish document revisions, propositions, assertions, evidence, and contributions;
- explain deterministic G0 identities and conservative entity resolution;
- derive shared views, support counts, conflicts, and variants;
- apply ingest, revision, deletion, and restoration without erasing history; and
- verify the controlled demo without making production claims.

Read Chapters 2 and 3. You should understand canonical text, half-open code-point spans, versioned contracts, and the difference between source evidence and derived projections.

## What G0 actually proves

G0 demonstrates that two small controlled documents can produce source-scoped graphs whose claims retain exact evidence and stable identities. A derived shared view combines only currently active contributions. Revising or deleting one document changes its contribution without destroying another document’s graph or the historical record [GL-REPO].

![Figure 8.1 — G0 document-graph data model and identity relationships](diagrams/v2-g0-data-model.svg)

*Figure 8.1. A loaded source revision produces a `DocumentGraph` of propositions, evidence, and assertion identities; contributions connect evidence to claims, and shared views rebuild over active contributions only. Revision history remains inspectable. Source: `shared/diagrams/v2-g0-data-model.dot`.*

The source contract is `g0-0.1.0`, canonicalization is `utf8-nfc-lf-v1`, and extraction is `rule-claims-v2`. At this commit the executable workspace schema is `g1-workspace-2`; older prose or generated snapshots saying `g1-workspace-1` must not override the pinned code. The store can migrate that previous workspace schema but refuses incompatible contract, canonicalization, extractor, or workspace versions [GL-REPO].

## The contract objects

| Object | Responsibility and important fields |
|---|---|
| `DocumentRecord` | Stable document ID/key, title, source metadata, current revision, all revision IDs, `deleted` |
| `RevisionRecord` | One document’s source revision, source SHA-256, `active`, and its `DocumentGraph` |
| `DocumentGraph` | Canonical text/digest/version, extractor version, pages, sentences, entities, propositions, assertions, evidence, contributions |
| `Proposition` | One extracted source statement: revision/sentence/span, subject/object, relation type/surface, polarity, modality, temporal scope, attribution, string qualifiers, assertion ID, extraction version |
| `EvidenceOccurrence` | Exact quote and span for a proposition, revision, canonical digest, sentence index, optional page |
| `Assertion` | Source-independent claim identity within G0: `claim_key`, participants, qualifiers, resolution status, contract version |
| `SourceContribution` | Authoritative mapping of revision + assertion + proposition + evidence |
| `SharedView` | Derived active assertions/support, conflicts, variants, and exact `built_from_contribution_ids` |

A proposition is an occurrence; an assertion is a claim identity; evidence is not truth. `SharedAssertion.support_count` counts active support references, while `source_count` counts distinct supporting document IDs. Repeating the same claim twice in one document produces two evidence occurrences and contributions but only one source count [GL-REPO].

G0’s `Assertion` should not be confused with the target Synanton-wide canonical graph identity or the separate `g1-construction-0.1.0` envelopes. The construction document explicitly defines contracts without implementing a construction engine.

## Canonical evidence and entity references

Canonicalization applies NFC, LF line endings, trailing-whitespace removal, newline-run reduction, and outer trimming. Evidence spans are half-open Python string ranges into the resulting canonical text—Unicode code-point indices, not UTF-8 bytes or UTF-16 code units. For every occurrence:

```text
evidence.quote == graph.canonical_text[evidence.span.start:evidence.span.end]
evidence.canonical_digest == graph.canonical_digest
```

Offsets are meaningful only against that exact revision. The canonical digest binds the text; the revision ID also includes document ID, canonical digest, canonicalization version, extractor version, and G0 contract version [GL-REPO].

`EntityRef` always preserves source `surface`:

- **Resolved:** one controlled-registry match supplies the authoritative `entity_id`.
- **Ambiguous:** multiple matches set `entity_id` to null and preserve sorted `candidate_ids`; the reference is not merged into one candidate.
- **Unresolved:** no registry match produces a deterministic provisional entity ID and `resolution_status: unresolved`. This is not reviewed real-world identity.

The demo registry deliberately maps `Mercury` to both a planet and a chemical element. The resulting ambiguous reference demonstrates preservation, not successful disambiguation.

## Assertion identity and shared support

`claim_key` is `entity_key(subject) | relation_type | entity_key(object)`. Resolved references use their entity IDs; ambiguous references use a candidate-set key; unresolved references use a normalized-surface provisional key. Display labels alone are not identifiers.

Assertion identity adds polarity, modality, temporal scope, normalized attribution, sorted normalized qualifiers, and contract version to that key. Consequently, positive and negative, asserted and possible, different years, different attribution, and different qualifiers receive different assertion IDs while retaining a common claim key. Identical qualified claims from different documents receive the same G0 assertion ID but separate evidence and contribution IDs [GL-REPO].

Proposition IDs derive from revision, source span, and assertion ID. Evidence IDs derive from revision, span, and proposition ID. Contribution IDs derive from revision, assertion ID, and evidence ID. This makes support auditable in both directions:

```text
SharedAssertion -> SourceContribution -> Proposition
                -> EvidenceOccurrence -> canonical revision + exact quote
```

Strict identity is not semantic equivalence. Do not merge two assertions merely because an ontology maps their relations to the same concept.

## Conflicts and variants are review signals

The shared view groups active assertions by `claim_key`. G0 reports:

- `negation_conflict` when the group contains different polarities;
- `temporal_conflict` when it contains more than one explicit year; and
- a `VariantGroup` when multiple assertions share a key without either conflict reason, such as asserted versus possible modality.

Conflicts never rank, resolve, or delete claims. They are deliberately simple G0 diagnostics. Do not substitute the later, proposed canonical-construction compatibility predicate and then claim that G0 already implements it [GL-REPO].

`build_shared_view` performs a full rebuild over active current revisions. It does not provide dependency-scoped incremental maintenance. The recorded `built_from_contribution_ids` makes the rebuild inputs inspectable; every `SupportRef` carries document, revision, proposition, evidence, span, quote, and optional page.

## Lifecycle, revision, deletion, and restoration

The store’s lifecycle is explicit:

1. **Ingest** creates a document/revision. Re-ingesting identical current content is idempotent and returns `changed: false`. Different content under an active document requires `revise`.
2. **Revise** creates or reactivates a revision, deactivates the previous current revision, and rebuilds derived state. Historical graphs remain readable by revision ID.
3. **Delete** marks the document deleted and all its revisions inactive. Their contributions disappear from the shared view; graphs and the assertion catalog remain historical. Deletion is idempotent.
4. **Restore by ingest** of a deleted document clears `deleted` and reactivates the matching revision. Revising back to earlier content similarly reactivates that revision and reproduces its derived state.
5. **Rollback on failure** restores the in-memory workspace after build or save errors. File persistence uses atomic replacement; the JSON store remains a single-writer research seam, not production concurrency infrastructure [GL-REPO].

Removing all active sources empties the shared assertions, conflicts, variants, and input-contribution list, but it does not erase historical revisions or the assertion catalog.

## Controlled demo walk-through

The two source fixtures both say `Alice leads Acme.EuropeanDivision.` and `Acme acquired Beta Corp in 2020.` They differ on Gamma Labs, while document A also contains a possible Delta Systems acquisition and document B contains ambiguous Mercury. Initial committed expectations are six active assertions, two assertions supported by two sources, and one `negation_conflict` [GL-REPO].

After revising document A to `doc_a_revised.txt`, Beta changes to 2022, Gamma becomes negative, and the Delta sentence is absent. Document A has two revisions; Beta 2020 retains only document B’s support, and the conflict becomes `temporal_conflict`. After deleting document B in that sequence, three assertions from revised document A remain and no conflict remains. The old document-A and document-B graphs remain inspectable.

These numbers belong only to this sequence. Deleting B immediately after initial ingest leaves four active assertions instead; do not mix fixture states.

## Practical verification

At the pinned GraphLab checkout, documented reproduction commands are:

```bash
.venv/bin/python -m graphlab.cli demo
.venv/bin/python -m pytest -q tests/test_contracts.py tests/test_identity.py tests/test_lifecycle.py tests/test_invalidation.py
```

Expected outcomes from fixtures and test design: exact quotes, deterministic IDs, two-source support, qualifier-sensitive identities, revision/deletion invalidation, historical preservation, idempotent restore, and transaction rollback. **Execution status for this chapter: not run.** Use the committed `examples/g0/expected.json` for the demo sequence and test source for more focused expectations [GL-REPO].

When adding a case, verify that every shared support resolves to active evidence, every inactive contribution disappears, unaffected graphs remain byte-identical, ambiguous candidates are not silently selected, and repeated ingest does not add a revision.

## Common mistakes and trade-offs

| Mistake or trade-off | Why it fails | Correct boundary |
|---|---|---|
| Treating assertion as evidence | Claim identity loses provenance | Follow contribution to proposition and occurrence |
| Counting support as sources | Repeated passages inflate confidence | Count distinct document IDs separately |
| Merging by label | Ambiguous entities become false facts | Preserve candidates and provisional status |
| Treating conflict as adjudication | One source is silently privileged | Preserve both for review |
| Expecting incremental invalidation | Scale assumptions exceed implementation | Accept full active-contribution rebuild |
| Generalizing the demo grammar | Open-domain quality is invented | Keep the controlled registry and lexicons explicit |
| Treating JSON storage as production | Concurrency, retention, and authorization are absent | Use it only as a modular-monolith research seam |

The rule extractor recognizes only explicit verb forms, negation/modal patterns, `is_a`, attribution forms, years, and a trailing-qualifier lexicon. It has no open-domain relation extraction, coreference, learned parser, or robust abbreviation handling. Those limitations are intentional, not hidden quality results.

## Exercises and expected outcomes

1. **Duplicate claim:** Ingest two identical Alice sentences in one document. Expected outcome: one assertion identity, two evidence/contributions, `support_count = 2`, `source_count = 1`.
2. **Qualifier variant:** Add `subject to approval` to an otherwise identical acquisition. Expected outcome: same claim key, different assertion ID, and a variant rather than automatic equivalence.
3. **Revise and restore:** Revise A, then revise back to its original content. Expected outcome: original revision reactivated, `changed = false`, and the original shared view restored without deleting the second historical revision.
4. **Delete both sources:** Delete A and B. Expected outcome: empty active shared view and conflicts; historical graphs and assertion catalog remain.
5. **Ambiguity:** Inspect Mercury. Expected outcome: two candidate IDs, no resolved entity ID, and no arbitrary planet/element merge.

## Summary

G0 provides versioned source-scoped document graphs, exact evidence, qualified assertion identity, explicit contributions, and a fully rebuilt shared view. Its lifecycle removes only affected active support while preserving history and enabling restoration. The controlled fixtures prove these contracts and transitions—not open-domain semantics, production persistence, live Ontony integration, or canonical graph construction.

## References

- **[GL-REPO] — Implemented/test-backed contracts and lifecycle.** GraphLab, commit `eb298dc14454e67392193dc59b0a81c5170beeb4`, branch `feature/tokenization-v1`: [`app/graphlab/contracts.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/app/graphlab/contracts.py), [`ids.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/app/graphlab/ids.py), [`graph.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/app/graphlab/graph.py), [`shared.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/app/graphlab/shared.py), [`store.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/app/graphlab/store.py), and [`canonicalize.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/app/graphlab/canonicalize.py).
- **[GL-REPO] — Controlled fixtures and test expectations.** [`examples/g0/expected.json`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/examples/g0/expected.json), [`tests/test_contracts.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/tests/test_contracts.py), [`tests/test_identity.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/tests/test_identity.py), [`tests/test_lifecycle.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/tests/test_lifecycle.py), and [`tests/test_invalidation.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/tests/test_invalidation.py), all at the same pinned commit. Tests were not executed for this chapter.
- **[GL-REPO] — Scope boundaries.** [`g0-contracts.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/architecture/g0-contracts.md), [`ADR-0002`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/decisions/0002-g0-deterministic-vertical-slice.md), and [`canonical-construction-contracts.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/architecture/canonical-construction-contracts.md). The first two define the controlled G0 slice; the last explicitly has no construction engine.

Source IDs resolve in the source catalog.


# Chapter 9. G1 Ontology Projections and Registries {#chapter-9}

> **Evidence status:** Implemented/test-backed behavior reviewed in source at GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4` (`feature/tokenization-v1`). This chapter did not independently run the G1 tests. All examples below describe the controlled fixtures, not new executions.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish an immutable G0 assertion from its projection-local G1 entries;
- interpret every explicit mapping outcome without treating it as inferred equivalence;
- explain deterministic projection identities and immutable ontology/mapping registries;
- evaluate `current`, `stale`, and `missing` states in a projection comparison; and
- verify projection coverage without confusing it with semantic or factual correctness.

Read Chapter 8 first. G1 consumes source-scoped G0 graphs; it is not the canonical construction engine described in Chapter 12.

## The implementation boundary

G1.2 implements a deterministic projection function over a `DocumentGraph`, an `OntologyDefinition`, and a `MappingSet`. G1.3 adds persisted projection records and lifecycle evaluation. The multi-ontology work adds registry persistence and read-only comparison. The authoritative boundaries are explicit in the contracts and engine [GL-G1-CONTRACTS] [GL-G1-ENGINE] [GL-G1-REGISTRY].

![Figure 9.1 — G1 projection boundary, eight outcomes, and registry lifecycle](diagrams/v2-g1-projection-boundary.svg)

*Figure 9.1. Immutable G0 plus exact ontology and mapping versions yields a deterministic projection carrying eight explicit mapping outcomes into an immutable record and current/stale lifecycle. G1 produces candidate representations, not trusted canonical claims. Source: `shared/diagrams/v2-g1-projection-boundary.dot`.*

Projection does not merge entities, rewrite source assertions, generate mappings, select ontology alignments, or perform OWL reasoning. Domain and range fields can occur in the JSON ontology model, but G1.2 validates target existence and concept/relation kind—not domain/range compatibility. No parent-class traversal, OWL entailment, automatic equivalence detection, or cross-ontology query relaxation is implemented [GL-G1-ENGINE].

## Explicit mappings and their outcomes

Each subject, relation, and object is resolved only through an authored mapping. Relations use `relation_type`; entity mapping candidates come from declared types and any present entity ID, not display-label similarity. Missing mappings remain visible. Multiple applicable mappings fail rather than being ranked or guessed.

| Outcome | Contractual meaning and required shape |
|---|---|
| `exact` | Same concept or relation in the same ontology namespace; exactly one target. |
| `equivalent` | Distinct IDs with a documented bidirectional mapping; one target and rationale. |
| `broader` | Target is a supertype or superproperty; one target and rationale. |
| `narrower` | Target is a subtype or subproperty; one target and rationale. |
| `related` | Association without substitutability or equivalence; at least one target and rationale. |
| `context_dependent` | Mapping holds only in a recorded context; target(s), context, and rationale. |
| `conflicting` | Interpretations disagree; at least two targets and rationale. |
| `unresolved` | No defensible mapping; no target, plus rationale and a diagnostic code. |

These are declarations carried through the engine, not conclusions derived by it. A mapping set targets exactly one ontology ID/version. Validation rejects duplicate source keys, unknown target IDs, wrong target kinds, and ontology-pin mismatches [GL-G1-ENGINE].

An entry is `mapped` when all three components have targets, `partially_mapped` when only some do, `unresolved` when none do, and `conflicting` when any component conflicts. A result labeled `complete` means **mapping coverage only**. It does not establish semantic equivalence, source support, mapping quality, factual truth, or OWL consistency. In particular, `related`, `broader`, and `narrower` must never be collapsed into `equivalent` for a cleaner output.

## Deterministic identity and immutable registries

`ProjectionDependencies` records the document and revision, requested assertion IDs, evidence IDs, ontology ID/version, mapping-set ID/version, engine version, and projection contract version. `projection_id_for` derives identity from that complete record after sorting assertion and evidence IDs. Each `projection_entry_id` then derives from the projection ID and immutable source assertion ID. Reordering inputs does not change identity; changing a semantic dependency does [GL-G1-CONTRACTS].

The result validator prevents silent loss: every requested assertion has exactly one entry, entry IDs are unique and correctly derived, every dependency evidence ID is assigned once, and no entry can introduce undeclared evidence. `source_assertion_id` remains the G0 identity; `projection_entry_id` is not a replacement canonical identity.

Registries add a different kind of version control. Ontology and mapping-set versions are immutable by `(ID, version)`. Registering identical content is idempotent; changed content under the same version is a conflict. An ontology namespace cannot be reused for another ontology ID. Registry content digests exclude descriptive `source` and `checksum` fields while covering semantic content [GL-G1-REGISTRY].

A registry entry also has a selectable `current_version`. That pointer supports exact lookup and optimistic concurrency; historical versions remain addressable. It is not, by itself, projection lifecycle activation. Only `record_projection` updates the active ontology/mapping channels used by G1.3. Configuration references likewise resolve exact versions, with no silent fallback to current [GL-G1-REGISTRY].

## Worked example: one assertion, two interpretations

The controlled fixture uses the source assertion `Alice leads Acme.EuropeanDivision`. Its two projections retain the same source assertion and evidence IDs but have different projection IDs:

| Component | `acme-core-v1` | `acme-regulatory-v1` |
|---|---|---|
| `Person` | `exact` | `narrower` to `Executive` |
| `leads` | `exact` | `related` to `controls` |
| `OrganizationalUnit` | `exact` | `broader` to `LegalEntity` |

The regulatory result is not equivalent to the core result. Indeed, the fixture documentation cautions that a division need not be a legal entity: the engine faithfully preserves an authored, debatable mapping rather than certifying it [GL-G1-ENGINE].

Now suppose the source revision advances, or a different mapping version is recorded. The old projection remains immutable and inspectable but becomes stale. A comparison request names a document, one source assertion, and at least two projection IDs. Each returned item reports `current`, `stale`, or `missing`, lifecycle reasons, ontology/mapping/engine pins, whether source revisions match, the projected entry, and diagnostics. The response also returns the canonical source assertion and exact source evidence; it does not manufacture a similarity score or choose a winning ontology [GL-G1-COMPARE].

## Current/stale lifecycle and verification

A persisted projection is current only when its source exists and is not deleted, its source revision is current, and its ontology, mapping set, engine, and contract versions are active. Otherwise the derived state is `stale`, with reasons such as `source_revision_superseded`, `source_deleted`, `ontology_version_not_active`, `mapping_version_not_active`, `engine_version_not_active`, or `contract_version_not_active`. Historical bytes and source evidence are not rewritten [GL-G1-LIFECYCLE].

`record_projection` accepts only the current source revision and requires complete assertion/evidence coverage. Recording is idempotent and atomically activates the recorded channels. This simple single-writer policy has a trade-off: deliberately recording an older result reactivates older versions, so delayed concurrent writers would require a separate activation design.

For an implementation review, use `tests/test_projection_contracts.py`, `tests/test_projection_engine.py`, `tests/test_projection_lifecycle.py`, `tests/test_ontology_registry.py`, and `tests/test_multi_projection.py` as the test map. Check deterministic rebuilds, missing-mapping visibility, registry same-version conflicts, stale filtering, source immutability, and comparison evidence. Those tests exist at the pinned commit; no G1 execution result is claimed here.

## Common mistakes and trade-offs

- **Calling projection “alignment.”** G1 applies explicit mappings; it does not discover an alignment. Authoring mappings costs expert effort but keeps experiments reproducible.
- **Reading `complete` as “correct.”** Coverage is cheap to compute; semantic review remains separate.
- **Using domain/range fields as proof of reasoning.** Their presence is data modeling, not an OWL reasoner or even G1.2 compatibility validation.
- **Mutating a registry version.** Fewer records result, but historical projections lose reproducibility. Immutable versions cost storage and migration work.
- **Equating stale with invalid history.** Stale means not currently applicable; old evidence and results remain useful for audit and rollback.
- **Assuming current-pointer changes invalidate projections.** G1.3 activation changes through projection recording, not registry selection alone.

## Exercises and expected outcomes

1. **Remove one mapping in a fixture copy.** Expected outcome: its component becomes `unresolved`, the entry remains present with `no_defensible_mapping`, and the projection ID changes.
2. **Change only input assertion order.** Expected outcome: the dependency-derived projection ID is unchanged.
3. **Register changed content under an existing ontology ID/version.** Expected outcome: a registry conflict, not replacement.
4. **Revise the source after recording.** Expected outcome: the old record reports `stale` with `source_revision_superseded`; its source references remain inspectable.
5. **Compare core and regulatory projections.** Expected outcome: distinct outcomes and pins beside the same source evidence, with no inferred cross-ontology equivalence.
6. **Add `related` to a query-compatibility shortcut.** Expected outcome: the design review rejects the shortcut because association is not substitutability.

## Summary

G1 is a deterministic, non-destructive view over immutable G0 evidence. Explicit mappings preserve eight distinct outcomes; incomplete and conflicting interpretations remain inspectable. Dependency-derived IDs, immutable registries, and lifecycle reasons make projections reproducible and replaceable without rewriting history. Currentness is derived from source and active versions, while comparisons expose differences rather than resolving them. G1 supplies no automatic alignment, domain/range reasoning, canonical construction, or Q0 retrieval.

## References

- **[GL-G1-CONTRACTS]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `app/graphlab/projection_contracts.py`; `docs/architecture/g1-projection-contracts.md`; `docs/architecture/schemas/g1-projection-0.1.0.json`.
- **[GL-G1-ENGINE]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `app/graphlab/projection.py`; `docs/architecture/g1.2-projection-engine.md`; `docs/decisions/0004-deterministic-explicit-mapping-projection.md`; controlled inputs under `examples/g1/`.
- **[GL-G1-LIFECYCLE]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `app/graphlab/projection_lifecycle.py`; `docs/architecture/g1.3-projection-lifecycle.md`; `docs/decisions/0005-projection-lifecycle-current-vs-historical.md`.
- **[GL-G1-REGISTRY]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `app/graphlab/ontology_registry.py`; `docs/architecture/multi-ontology-registry.md`; registry tests `tests/test_ontology_registry.py` and `tests/test_multi_projection.py`.
- **[GL-G1-COMPARE]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `app/graphlab/projection_compare.py`; comparison contract in `docs/architecture/multi-ontology-registry.md`.


# Chapter 10. V1 Queries and the Q0/H0 Research Frontier {#chapter-10}

> **Evidence status:** V1 and the source-local candidate builder are implemented/test-backed at GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`; H0 is a specification plus reference harness, and Q0 remains **Contract-only**, with a specification and fixtures. This chapter did not run V1, H0, Q0, or tokenization tests. The H0 timings are preserved results, not fresh measurements.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- read the actual ten-question V1 catalog and its expected evidence paths;
- distinguish direct shared support from cross-document composition;
- explain H0 signature, instance, occurrence, type, and class identities;
- bound what the reference canonicalizer and recorded benchmark demonstrate; and
- separate the `feature/tokenization-v1` candidate builder from a token store, postings index, and Q0 matcher.

Read Chapters 8 and 9. V1 queries operate over the active shared G0 view, not over G1 projections or H0 token indexes.

## What V1 actually implements

V1 is a controlled, deterministic slice: two short documents, a rule-based extractor, a shared active view, and ten manually reviewed question/query pairs. `examples/v1/questions.json` supplies a graph query for each natural-language question. This is **catalog lookup, not open-domain question parsing** [GL-V1].

`app/graphlab/query.py` supports constant and variable nodes, directed edges, shared-variable joins, exact relation and type constraints, polarity, modality, temporal year, attribution, qualifier subsets, conflict reporting, and evidence paths. It does not provide optional patterns, arbitrary negation, aggregation, ranking, ontology-compatible relation relaxation, or token retrieval [GL-V1-QUERY].

| ID | Catalog question, abbreviated | Pre-revision expected answer/capability |
|---|---|---|
| q01 | Who leads Acme.EuropeanDivision? | Alice; direct fact supported by both documents. |
| q02 | Who founded Beta Corp? | Acme; direct fact. |
| q03 | What did Acme acquire in 2021? | Gamma Labs; temporal constraint. |
| q04 | Which organization does Bob work for? | Beta Corp; Doc B relation. |
| q05 | Who owns Bob’s employer? | Acme; two-edge cross-document join. |
| q06 | Who leads an organization owned by Acme? | Alice and Carol; shared-variable multi-hop. |
| q07 | What may Acme acquire according to analysts? | Epsilon Inc; possible modality and analyst attribution. |
| q08 | Did Acme acquire Gamma Labs? | Positive and negative paths plus one negation conflict. |
| q09 | Which sources disagree about that acquisition? | Source-oriented answer with both passages and one conflict. |
| q10 | What did Beta Corp acquire in 2019? | Delta Systems; temporal constraint. |

These expected values belong to the frozen V1 fixture. They are not benchmark results on arbitrary documents.

## Evidence paths and a worked join

Each query match contains selected bindings, ordered `QueryPathStep` records, source assertions, `SupportRef` lists, source document IDs, evidence IDs, and conflict groups. Evidence resolution follows G0 source contributions back to document/revision IDs, spans, and exact quotes. `multi_source_support` means the collected support spans multiple documents. `cross_document_composition` is narrower: a multi-edge match has no single document supporting every step [GL-V1-QUERY].

For q05, the required derivation is:

![Figure 10.1 — V1 cross-document join through a shared binding](diagrams/v2-v1-query-join.svg)

*Figure 10.1. Doc A and Doc B retain separate evidence paths that join on Beta Corp to produce Acme. V1 is implemented/test-backed; the richer Q0 semantics remain contract-only and outside this result. Source: `shared/diagrams/v2-v1-query-join.dot`.*

Both flags are true for q05 because its two steps have different support. By contrast, q01 is multi-source but not cross-document composition: one shared `Alice --leads--> Acme.EuropeanDivision` assertion has support in both documents. The catalog records per-edge source documents and quotes for q05 so a test cannot pass by attaching an unrelated passage.

Revision behavior is equally concrete. After Doc A removes the 2021 acquisition, q03 has no match, q08/q09 retain only the negative Doc B path and no conflict, while unrelated answers remain stable. This demonstrates traceable view maintenance on a two-document fixture, not scalable indexing or general absence reasoning [GL-V1].

## H0: identity before indexing

H0 defines five identity layers so that structural sameness, entity binding, source appearance, and ontology interpretation are not conflated [GL-H0].

| Layer | Identity-bearing content | Deliberately excluded |
|---|---|---|
| Signature | Canonical labeled directed topology, source types/roles, relations, polarity, modality, attribution, temporal scope, qualifiers, resolution markers | Entity IDs, source locations, ontology/mapping versions, display labels |
| Instance | Signature plus canonical qualified entity keys | Evidence locations and ontology versions |
| Occurrence | Instance plus document, revision, evidence IDs, canonicalization and extractor versions | Ontology interpretation and labels |
| Type | Signature plus ontology/mapping/normalization versions and mapped type IDs | No structural rewrite |
| Class | Type plus generalization version and class IDs | Independent of source occurrence |

Consequently, identical content in two documents can share signature and instance while retaining two occurrence IDs. Ontology changes affect type identity without rewriting structural signature or instance identity. Query homomorphism is a matching relation, never permission to assign the same signature to a different graph.

The reference algorithm `permutation-min-json-v1` trims opaque identifiers without case-folding, normalizes lexical text separately, sorts/deduplicates set-valued fields, includes disconnected components, and enumerates node permutations to choose minimal canonical JSON. It fails closed above eight nodes. Occurrence creation also fails without document, revision, evidence, canonicalization, and extractor provenance [GL-H0-REFERENCE].

### Reference limitations and recorded result

The harness lives under `evaluation/h0/`; it is not imported by the application and is not a production canonical-labeling algorithm. Permutation enumeration is factorial. The preserved benchmark reports stable signatures over 50 iterations for two through six nodes on Python 3.14.7/Linux x86_64. For the six-node/five-edge chain it records median 31.8412 ms and p95 34.8792 ms. These numbers describe small synthetic chains in one environment, not index throughput, production latency, or semantic accuracy [GL-H0-BENCHMARK].

Open H0 questions include richer qualifier representations, whether identical parallel edges should matter, class generalization across ontology versions, provenance of structural roles, and a scalable canonicalization algorithm. Passing identity fixtures would not establish semantic similarity or Q0 query correctness.

## The token candidate builder on `feature/tokenization-v1`

The pinned branch adds `app/graphlab/tokenize.py`; this candidate-builder claim is specific to `feature/tokenization-v1`, not another branch or production release. Its `tokenize` function enumerates connected, source-local, edge-induced proposition subgraphs in deterministic order. It consolidates entity references, qualifies entity keys with `g0` and `workspace_scope`, retains document/revision/evidence references, and applies independent node, edge, emission, and work bounds. Exhaustion yields `complete`; emission/work limits yield `incomplete` with `emission_limit` or `work_limit`. Missing evidence is retained as an incomplete record rather than silently emitted as a complete occurrence [GL-TOKENIZE].

This is **candidate generation only**. The application `Candidate` does not receive an H0 signature, instance, occurrence, type, or class ID. `tests/test_tokenize.py` contains a test-local `_to_h0` conversion that maps candidate fields with `role=None` and supplies source versions before calling the reference canonicalizer; that compatibility check is not a production H0 adapter. Registry identity is provenance for the candidate result, not an H0 identity input.

At this pinned baseline there is no persistent token store, no exact postings index, no Q0 contract adapter or matcher, and no retrieval lifecycle for tokens. The roadmap places those responsibilities in later gated steps. Therefore V1’s successful graph-pattern queries cannot be described as token-index retrieval [GL-ROADMAP].

## Q0: a richer contract, not a hidden engine

Q0 `q0-query-semantics-0.1.0` generalizes matching, composition, evidence, result identity, and version handling. It distinguishes exact structural matching, ontology-compatible matching, and subgraph/homomorphism matching. It also specifies hard identity rules: resolved joins need identity evidence; ambiguous, unresolved provisional, or merely lexical joins cannot become confirmed answers. Related mappings are not substitutes, and ranking scores cannot relax hard constraints [GL-Q0].

The thirteen fixtures cover direct projection, shared-variable and temporal joins, optional patterns, bounded absence, exact and ontology-compatible matching, broader/narrower directionality, unresolved mappings, a polarity near miss, identity-safe and identity-unsafe composition, and stale results. `tests/test_q0_fixtures.py` validates fixture shape and selected contract statements; it explicitly does **not** execute those queries. Q0 still leaves context satisfaction, node reuse in homomorphism, bounded-scope syntax, optional-null serialization, aggregation vocabulary, and any override for `related` unresolved. V1 remains the smaller implemented reference point, not proof of Q0 conformance.

## Practical verification and review

For V1 review, inspect `tests/test_query_engine.py` against every catalog expectation, especially q05’s per-step evidence and the revision assertions. For H0, distinguish `tests/test_h0_token_identity.py` fixture checks from the preserved benchmark JSON. For Q0, do not turn fixture-validation passes into execution claims. For tokenization, test deterministic order, connectedness, evidence completeness, both overflow modes, workspace-key separation, and the test-local H0 parity checks. None of those checks was run for this chapter.

## Common mistakes and trade-offs

Common mistakes are treating multi-source as cross-document composition, citing any evidence rather than each path step’s evidence, interpreting an empty V1 result as global absence, folding identifiers during H0 normalization, treating the reference benchmark as production performance, and calling the candidate builder a retrieval system. The controlled V1 catalog buys determinism at the cost of language coverage; H0’s exhaustive canonicalizer buys a clear reference semantics at factorial cost; strict Q0 identity rules sacrifice convenient joins to prevent false merges.

## Exercises and expected outcomes

1. **Trace q01 and q05.** Expected outcome: both use two documents, but only q05 is marked cross-document composition because its steps lack common support.
2. **Revise Doc A.** Expected outcome: q03 becomes empty and q08/q09 lose the positive path and conflict; this remains scoped to the V1 view.
3. **Duplicate an assertion in another document.** Expected outcome: H0 signature/instance may match while occurrence IDs differ by document and evidence.
4. **Change only ontology mappings.** Expected outcome: H0 type identity changes; structural signature and instance do not.
5. **Set `max_work=1` in a candidate-builder test.** Expected outcome: `incomplete` with `work_limit`, not a complete truncated index.
6. **Execute q0-012 in a future matcher.** Expected outcome: lexical same-surface composition is rejected or candidate-only, never `supported`.

## Summary

V1 provides real, bounded graph-pattern queries with per-step evidence, conflict preservation, and revision behavior over a controlled corpus. H0 supplies rigorous but reference-scoped token identities and a factorial canonicalizer. The feature branch adds deterministic source-local candidates, not tokens in a store or an index. Q0 specifies a broader semantic frontier whose fixtures are not executed by a Q0 engine. Keeping these layers separate prevents V1’s working slice from becoming an unsupported retrieval claim.

## References

- **[GL-V1]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `docs/research/v1-vertical-slice.md`; `examples/v1/README.md`; `examples/v1/questions.json`; `tests/test_query_engine.py`.
- **[GL-V1-QUERY]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `app/graphlab/query.py`, especially `GraphQuery`, `QueryMatch`, `execute_query`, and `_make_match`.
- **[GL-H0]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `docs/research/h0-token-identity.md`; `evaluation/h0/fixtures/token_identity_cases.json`; `tests/test_h0_token_identity.py`.
- **[GL-H0-REFERENCE]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `evaluation/h0/token_identity_reference.py`; `evaluation/h0/README.md`.
- **[GL-H0-BENCHMARK]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: **Recorded result** in `evaluation/h0/results/h0-reference-benchmark.json`; generator `evaluation/h0/benchmark.py`. Not reproduced here.
- **[GL-TOKENIZE]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`, branch `feature/tokenization-v1`: `app/graphlab/tokenize.py`; `tests/test_tokenize.py`.
- **[GL-Q0]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: **Contract-only** `docs/research/q0-query-semantics.md`; `evaluation/q0/fixtures/query_cases.json`; validation-only `tests/test_q0_fixtures.py`.
- **[GL-ROADMAP]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: **Design-only** `docs/architecture/implementation-roadmap-v1.1.md`, Steps 1–5 and acceptance gates.


# Chapter 11. Ontony–GraphLab Adapter Laboratory {#chapter-11}

> **Verification status:** The two targeted public offline adapter test files were independently run for this book on 2026-12-10: GraphLab reported **21 passed**, and Ontony reported **22 passed**. Exact commands, environment, outputs, and clean-repository checks are preserved in `adapter-VERIFICATION.md` and `adapter-verification.json`. No full suite or live integration was run.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- place Ontony and GraphLab on opposite sides of a versioned, offline sidecar boundary;
- distinguish `lossless`, `extension-preserved`, `quarantined`, and `rejected` outcomes;
- explain why only eligible lossless direct asserted records can become G0 edge candidates;
- inspect identity, mapping, evidence, and version-pin failures without repairing them silently; and
- reproduce the limited verification without touching provider configuration or repository storage.

Read Chapters 6 and 8. This laboratory concerns contract conversion, not model quality, canonical construction, storage publication, or automatic identity merging.

## Authority and the offline boundary

Ontony owns ontology semantics, assertion kinds/statuses, structured qualifiers, typed values, and abstention. GraphLab owns source documents, canonical evidence, G0 records, and graph/run orchestration. The adapter links their artifacts without importing either project’s internal runtime into the other [ON-ADAPTER] [GL-ADAPTER].

Two sides are implemented:

1. `ontony/graphlab_adapter.py` converts GraphLab G0 records to Ontony assertions and projects Ontony assertions to G0 only where lossless. It emits a separately versioned sidecar.
2. `app/graphlab/ontony_adapter.py` strictly consumes that sidecar with `consume_sidecar`. Its `graph_edges` function returns native records only from eligible `lossless` entries.

The complete sidecar remains the interchange artifact. Neither direction writes GraphLab storage, invokes a model, mutates a source repository, or merges graph identities. “Eligible edge” therefore means a record returned through the in-memory seam, not an assertion already persisted or accepted as trusted knowledge.

The pinned contract is `ontony-graphlab-adapter-0.1.0`, adapter ID/version `ontony-graphlab-adapter`/`0.1.0`, G0 `g0-0.1.0`, and canonicalization `utf8-nfc-lf-v1`. A compatibility manifest additionally pins ontology and extraction contract IDs/versions/digests, dataset/run identity, and exact document revisions. Explicit entity and relation mappings have their own ID/version/SHA-256 pin. Unknown envelope or record fields, bad versions, inconsistent summaries, and digest mismatches fail closed [GL-ADAPTER].

## Four outcomes, not one success flag

| Outcome | Payload invariant | G0 edge eligibility |
|---|---|---|
| `lossless` | Both the Ontony assertion and native GraphLab proposition/assertion/evidence/contribution are present. | Only when the Ontony side is `assertion_kind="direct"` and `status="asserted"`, and all lossless conditions hold. |
| `extension-preserved` | Full Ontony assertion remains; native GraphLab payload is null. | Never. Semantics outside G0 stay inspectable in the sidecar. |
| `quarantined` | Valid native GraphLab payload remains; Ontony assertion is null. | Never through `graph_edges`; conversion to Ontony would lose required semantics or resolution. |
| `rejected` | No payload is permitted; diagnostics explain invalid input. | Never. Producer-side hard validation normally raises a typed error rather than emitting a partial result. |

GraphLab validates these payload/outcome combinations and rejects summaries that disagree with recomputed expected counts. It also rejects an inferred record without premises and prevents any non-direct or non-asserted record from being labeled lossless. Native GraphLab and Ontony IDs remain separate in `RecordLink`; the adapter never substitutes one for the other [GL-ADAPTER].

A lossless label is narrower than “the JSON parsed.” Ontony→G0 requires resolved, explicitly mapped subject/object/relation, exactly one exact evidence occurrence in a G0 sentence, supported polarity/modality/attribution, no structured qualifiers or typed object value, no jurisdiction/uncertainty/evidence exception, and no start/end temporal interval. G0→Ontony likewise requires exact identities and evidence, explicit mappings, resolved entities, and no G0 qualifier strings. Unsupported conversions are preserved, not flattened into apparently valid triples [ON-ADAPTER].

## Worked fixture: what survives and what does not

The public fixture uses synthetic text including “The policy provides coverage for insured property.” Its direct, asserted, unqualified Ontony record can become a native G0 record while retaining distinct IDs such as `asrt-08f24251d02702eb8e152888` on the Ontony side and `urn:graphlab:assertion:62858b5715fa884dbd37f29e` on the GraphLab side. The evidence span `[0, 50)` is half-open Unicode code-point notation and must resolve to the exact quote under the pinned canonical digest [ON-FIXTURE].

The Ontony→GraphLab envelope contains five records:

- one lossless direct asserted record;
- one interpreted assertion retained because G0 has no assertion-kind field;
- one structured-qualifier/typed-value record retained rather than stringified;
- one inferred assertion retained with `derived_from_assertion_ids`; and
- one abstention retained as a non-assertion.

Thus its summary is one `lossless`, four `extension-preserved`, zero `quarantined`, and zero `rejected`. Only the first is returned by `graph_edges` [GL-FIXTURES].

The GraphLab→Ontony envelope has four records: two lossless and two quarantined. A G0 string qualifier is not promoted into a structured Ontony `Qualifier`, and an unresolved “wind damage” entity is not made resolved by label matching. Both native G0 payloads remain inspectable with diagnostics, but no Ontony assertion is produced.

These fixtures are not gold semantic labels. Their `adjudication.status` can be `proposed` and `gold` false even for a conversion that is technically lossless. Conversion fidelity establishes representational preservation, not extraction correctness, evidence support, adjudicated acceptance, or permission to publish.

## Verification performed for this book

The tests were selected after inspecting their imports and fixture paths: they use public synthetic files and in-memory mutations, with no `.env`, provider, private-data, network, subprocess, or temporary-repository writes. Both commands used the existing GraphLab Python 3.14.7 environment with `PYTHONDONTWRITEBYTECODE=1` and pytest’s cache provider disabled. The Ontony test used that same dependency-compatible environment; no packages were installed.

From the book workspace, the GraphLab-side command was:

```bash
PYTHONDONTWRITEBYTECODE=1 "/home/aminin/workspace/synanton/graphlab/.venv/bin/python" -m pytest "/home/aminin/workspace/synanton/graphlab/tests/test_ontony_adapter.py" -p no:cacheprovider
```

Result: exit code 0, `21 passed in 0.03s`.

The Ontony-side command was:

```bash
PYTHONDONTWRITEBYTECODE=1 "/home/aminin/workspace/synanton/graphlab/.venv/bin/python" -m pytest "/home/aminin/workspace/synanton/ontony/tests/test_graphlab_adapter.py" -p no:cacheprovider
```

Result: exit code 0, `22 passed in 0.18s`.

The run verifies strict pins, outcome/payload invariants, negative mutations, evidence integrity, native ID preservation, premise retention, and edge-leak prevention at the two pinned commits. It does not verify the full suites, arbitrary sidecars, a SCEP handoff, storage mutation, canonical construction, or a live Ontony↔GraphLab service. Post-run porcelain status was empty for both repositories, and both HEADs remained at the required commits. The verification files, rather than this prose alone, are the execution record [BOOK-VERIFICATION].

## Practical review checklist

When adapting another fixture, check the contract in this order:

1. Validate sidecar schema, adapter, G0, canonicalization, ontology, extraction-contract, mapping-set, and document-revision pins.
2. Verify mapping uniqueness and digest; never fill missing mappings from labels or embeddings.
3. Validate G0 identities and proposition/assertion/evidence/contribution links independently.
4. Verify canonical digest, coordinate convention, half-open span, exact quote, and containing sentence.
5. Reconcile each outcome with permitted payloads and summary counts before requesting edges.
6. Confirm that every record returned by `graph_edges` is lossless, direct, and asserted.
7. Keep all other outcomes and diagnostics in the audit artifact, outside trusted graph state.

A failure stops the relevant conversion; it does not authorize whitespace normalization, span guessing, qualifier flattening, premise removal, or a “best effort” edge.

## Common mistakes and trade-offs

- **Treating extension preservation as data loss.** The sidecar deliberately retains richer semantics, at the cost of a second artifact that consumers must govern.
- **Treating quarantine as rejection.** Quarantine preserves a valid source record that cannot cross the boundary safely; rejection concerns invalid input or broken invariants.
- **Confusing eligible with published.** The edge selector has no storage transaction, acceptance decision, or merge authority.
- **Sharing IDs to simplify joins.** Distinct source identities are essential for reversible lineage and prevent automatic entity/relation equivalence.
- **Rejecting every extended record.** That would produce clean G0 but destroy abstention, inference, qualifiers, and uncertainty. Preservation increases storage and review complexity but exposes semantic limits honestly.
- **Expanding a passing test into a production claim.** Two focused files provide strong contract evidence for their fixtures, not interoperability coverage for arbitrary versions or live services.

## Exercises and expected outcomes

1. **Change a lossless record’s status to `abstained` in an external fixture copy.** Expected outcome: strict consumption fails the lossless invariant; no edge is returned.
2. **Remove inferred premises.** Expected outcome: `missing_inferred_premises`, with the record prevented from becoming direct.
3. **Delete an entity mapping and recompute the mapping-set digest.** Expected outcome: the affected conversion becomes extension-preserved or quarantined according to direction, not label-aligned.
4. **Change an evidence quote without changing its span.** Expected outcome: evidence validation fails closed despite superficially valid coordinates.
5. **Call `graph_edges` on the Ontony→GraphLab fixture.** Expected outcome: exactly one native record; interpreted, qualified, inferred, and abstained records remain absent.
6. **Attempt to persist the result as an adapter-only exercise.** Expected outcome: design review stops—publication requires the separate construction and transactional acceptance path in Chapter 12.

## Summary

The adapter laboratory demonstrates disciplined interoperability: immutable version pins, explicit mappings, exact evidence, distinct identities, and four visible conversion outcomes. Only lossless direct asserted records are eligible for G0 edges; all other semantics remain outside the edge set rather than being silently degraded. The independently executed 21-test and 22-test slices confirm those behaviors on public offline fixtures. They do not establish semantic accuracy, storage publication, automatic merging, or live end-to-end integration.

## References

- **[ON-ADAPTER]** Ontony `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: `ontony/graphlab_adapter.py`; `docs/architecture/GRAPH_LAB_ADAPTER.md`; schema `docs/contracts/schemas/ontony-graphlab-adapter-0.1.0.schema.json`; `tests/test_graphlab_adapter.py`.
- **[ON-FIXTURE]** Ontony `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: `tests/fixtures/graphlab_adapter/examples.json`, including the compatibility manifest, graph, mappings, and five Ontony assertions.
- **[GL-ADAPTER]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `app/graphlab/ontony_adapter.py`, especially `consume_sidecar`, `_validate_record`, and `graph_edges`; `docs/architecture/ontony-adapter-integration.md`; `tests/test_ontony_adapter.py`.
- **[GL-FIXTURES]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `examples/ontony/sidecar-ontony-to-graphlab.json`; `examples/ontony/sidecar-graphlab-to-ontony.json`; provenance notes `examples/ontony/README.md`.
- **[BOOK-VERIFICATION]** This book’s independent limited run: `examples/project-sidebars/adapter-verification.json` and `examples/project-sidebars/adapter-VERIFICATION.md`, captured 2026-12-10. Executed only the two named test files; no full-suite or live-integration claim.


# Chapter 12. Canonical Construction and End-to-End Integration Gaps {#chapter-12}

> **Evidence status:** Canonical construction is **contract-only** at GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`; the integration path in this chapter is **design-only**. No construction engine, construction publication, SCEP connector, configuration-binding execution, or live end-to-end acceptance was run or is claimed. Contract fixtures validate shapes, not construction semantics.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- describe the neutral construction inputs, signatures, provenance origins, and conflict outcomes;
- distinguish source assertion identity, canonical claim identity, and ontology projection identity;
- identify exactly where the implemented offline path stops;
- propose an integration that preserves evidence, status, versioning, and reversibility; and
- apply an acceptance checklist without mistaking contract fixtures for working code.

Read Chapters 8–11. In particular, Chapter 11’s eligible adapter records are only one input to the design below; they are not already canonical assertions.

## What the construction contract supplies—and does not

`app/graphlab/construction_contracts.py` defines `ConstructionInput`/`ConstructionResult` at `g1-construction-0.1.0`: configuration/profile and vocabulary pins, native and Chapter 11 inputs in; canonical claims, conflicts, retained records, diagnostics, and replay metadata out [GL-CONSTRUCTION]. The models forbid unknown GraphLab-owned fields, freeze snapshots, check pins and source consistency, reconcile support counts, and validate conflict endpoints. `examples/construction/` round-trips these shapes.

They do **not** implement `construct(inputs)`: neutral resolution, signature serialization/digests, support aggregation, conflict evaluation, eligibility, binding execution, persistence, and publication remain absent and separately gated [GL-PLAN].

## Neutral identities and the eight signature dimensions

Canonical identity is distinct from source assertion identity (`urn:graphlab:assertion:*` or `asrt-*`) and G1 identity (`projection_id`/`projection_entry_id`). Source IDs remain opaque; canonical `urn:graphlab:canonical:*` IDs are proposed derivations over a neutral signature; projections remain ontology-specific views.

The signature has exactly eight dimensions: **subject, relation, object, polarity, modality, temporal scope, attribution, and qualifiers**. Objects are neutral entities or typed values (money, percentage, period, boolean, number, code, or text). Dropping scope or qualifiers could merge different claims; adding ontology context would make mere interpretation changes rewrite canonical identity [GL-DESIGN].

Relations resolve only through versioned `(source_system, source_relation_id) → rel:*` mappings; entities through `(source_system, source_artifact_scope, source_entity_id) → ent:*`. Namespace stripping, labels, surfaces, and ontology equivalence are not fallbacks. Unresolved or ambiguous participants yield retained records, not synthetic IDs, signatures, or conflict candidates [GL-ADR-IDENTITY].

ADR-0010’s `neutral-signature-1` specifies NFC and field-specific normalization, sorted keys, set semantics only for qualifiers, decimal strings, date/time rules, and compact JSON. The digest input is `UTF8("neutral-signature-1") + NUL + UTF8(canonical_json)`; the ID uses the first 32 lowercase hex characters of its SHA-256 digest. Golden vectors are design conformance vectors, not current engine output [GL-ADR-SIGNATURE].

Two reconciliation points need review before implementation. ADR-0010 requires versioned neutral qualifier identities, but `ConstructionProfile` pins only relation and entity vocabularies; qualified-claim replay needs an explicit qualifier-vocabulary pin. Also, ADR-0011 permits identical `source_id` values under different origins as distinct entries, while `CanonicalAssertion` currently requires unique source IDs per claim. An engine must not silently choose either side of that contract difference.

## Provenance origins and support aggregation

Each canonical claim carries `(source_id, origin)` provenance. `origin.system` is `g0` or `ontony`; `origin.artifact` is system-specific; `origin.context` contains `assertion_kind` and `status` [GL-ADR-ORIGIN].

G0 artifacts contain document, revision, and contract version. Its `direct`/`asserted` context is a fixed construction-side encoding because G0 has no such source fields. Ontony artifacts contain ontology and extraction-contract IDs/versions plus extractor ID/version; kind/status remain opaque source values. Context never changes canonical identity.

Repeated identical provenance entries are idempotent; different source assertions with the same complete signature may converge while preserving origins. `support_count` derives from provenance cardinality, not evidence strength, truth, reviewer votes, or independent corroboration. Shared signatures also do not decide real-world entity equivalence.

Only accepted/eligible inputs enter ordinary canonical claims. Partial, unsupported, abstained, quarantined, and derived records retain their status outside that set, and derived records retain premises. Construction may normalize and group but never improve epistemic status or turn an Ontony extension into a G0 fact [GL-DESIGN].

## Conflict semantics: a three-valued design

ADR-0009 defines `conflict`, `no_conflict`, and `indeterminate`; opposite polarity alone is insufficient. The non-polarity dimensions—subject, relation, object, modality, temporal scope, attribution, and qualifiers—determine compatibility. An unequal defined dimension yields `no_conflict`; a one-sided unknown yields `indeterminate`; equal non-polarity dimensions with opposite polarity yield `conflict` [GL-ADR-CONFLICT].

In a **design-only** example, two resolved claims share `ent:policy-1`, `rel:has_coverage`, `ent:cyber`, actual modality, year 2024, unattributed/unknown attribution, and no qualifiers. Positive and negative versions remain distinct but conflict-linked. Changing one to 2025 yields `no_conflict`; omitting time on only one side yields `indeterminate`. Neither is deleted or selected as winner.

`ConflictLink` represents a shape only; no engine evaluates this predicate. A conflict in `examples/construction/mixed-source.json` proves serialization, not ADR-0009 semantics, which need dedicated golden tests.

## The actual integration gaps

The offline evidence supports G0 graphs, G1 projections, V1 queries, and bidirectional sidecar conversion. It does not establish a live pipeline [REPO-STATUS].

| Missing link | Precise boundary at the pinned baselines |
|---|---|
| Construction engine | Contract shapes exist; neutral resolution, signature computation, aggregation, conflict evaluation, and deterministic orchestration do not. |
| Configuration binding execution | Graph/configuration contracts and persistence exist, but binding/scope execution is separately gated; exact-version resolution must not be confused with applying bindings. |
| Construction publication | General workspace/registry persistence exists, but no transactional persistence/publication of `ConstructionResult` or canonical current-pointer protocol exists. |
| SCEP connectors | SCEP protobuf contracts exist. No Ontony/GraphLab-specific runtime handoff was found, and no implemented SCEP→Ontony→GraphLab path was established. |
| Live acceptance | No authorized live extraction, cross-service publication, production deployment, or end-to-end acceptance result supports the proposed chain. |

At Content Extractor `c58a097c3a6bb0744b3ea929a5a8a5512375d72e`, `extraction_payload.proto` defines payload descriptors/digests, document identity/source, canonical text identity/ranges, offset units, source provenance, execution attribution, projections, and loss reports. The older README status is limited to Markdown source identity and original-byte spans; the later canonical-text evidence and Markdown parity documents add implemented Markdown canonical identity/ranges, execution provenance, and projections. PDF canonical ranges and source-byte translation remain excluded, and other adapters require separate verification. Schema availability is not universal adapter support [CE-SCEP].

## Design-only integration architecture

The following responsibilities and conceptual signatures are proposals, **not existing APIs**:

![Figure 12.1 — Design-only integration target and its not-implemented seams](diagrams/v2-integration-target.svg)

*Figure 12.1. SCEP payloads pass validation and handoff to Ontony extraction and interpretation, then to GraphLab construction and publication. The construction engine, independent acceptance, and transactional canonical publication remain explicitly not implemented. Source: `shared/diagrams/v2-integration-target.dot`.*

`validate_scep` must verify supported versions and schema/payload/source digests; preserve document, source, canonical-text, element, execution, and range identities; declare offset units and coordinate spaces; and reject or quarantine unmappable evidence. `PROVENANCE_GENERATED` content must not silently become source evidence, and flattened-text reparsing must not discard richer lineage [CE-SCEP].

Construction should be pure and deterministic over immutable inputs, emitting a complete result before any store call. A separate publication transaction should check expected versions, write an immutable snapshot, move the current pointer atomically, and roll back completely on failure. G1 projection and query refresh follow with their own staleness records; construction does not imply Q0 retrieval.

Live acceptance requires separately authorized infrastructure, rights-cleared inputs, protected configuration, and a frozen manifest. Secrets belong in runtime secret management, never public artifacts. Offline tests remain a prerequisite, not a substitute.

## Acceptance checklist

### Contract and semantic gates

- [ ] SCEP fixtures cover supported and unsupported versions, digest mismatches, every relevant offset unit, unmappable ranges, and generated-content exclusion.
- [ ] Sidecar negative fixtures prove no extension, quarantine, rejection, abstention, or derived record leaks into eligible edges.
- [ ] Neutral relation/entity/qualifier mappings are explicit, unique, versioned, digest-pinned, and free of label/similarity fallback.
- [ ] `neutral-signature-1` golden vectors pass byte-for-byte, including absent/null, Unicode, decimals, dates, qualifier ordering, and source-form differences.
- [ ] The provenance-cardinality and qualifier-profile contract questions above have reviewed resolutions and regression tests.
- [ ] Support, all five retained statuses, premise retention, and conflict/no-conflict/indeterminate near misses pass independently of input order.
- [ ] Construction results expose every input disposition; semantic review confirms that contract validity did not become factual acceptance.

### Binding, publication, and live gates

- [ ] Runs resolve exact configuration/profile/vocabulary versions and digests, with no silent current-version fallback; binding scopes have positive and negative fixtures.
- [ ] Failed construction or failed save creates no snapshot, pointer movement, projection activation, or partial canonical state; repeated publication is idempotent.
- [ ] Source revisions/deletions and configuration changes produce explicit stale states while historical results and evidence remain intact.
- [ ] Every published answer traces through canonical claim → source assertion/origin → evidence occurrence → SCEP document/range, with conflicts and qualifiers intact.
- [ ] A frozen live manifest records code/configuration/model or fixture identities, source rights, operator approval, and rollback criteria; secrets and private artifacts are absent from public outputs.
- [ ] Offline acceptance passes first, then a separately authorized live rehearsal meets the same assertions before any production claim.

## Common mistakes and trade-offs

- **Hashing source URIs or implementing behind “contract.”** Shortcuts bypass neutral governance and unresolved semantics, making migration costly.
- **Counting support as confidence.** Aggregation improves traceability, not truth; preserving origins costs storage and UI complexity.
- **Using polarity-only conflicts or treating SCEP schemas as connectors.** The first creates false contradictions; the second skips coordinate adapters and format verification.
- **Combining construction and publication.** This invites partial writes and obstructs pure replay tests.

## Exercises and expected outcomes

1. **Support convergence:** Map two distinct eligible source assertions to one complete neutral signature. Expected outcome: one canonical claim with both provenance entries; neither source ID is rewritten.
2. **Scope near miss:** Negate only the 2025 counterpart of a positive 2024 claim. Expected outcome: `no_conflict`, not a polarity-only conflict.
3. **Unknown scope:** Remove temporal scope from one counterpart. Expected outcome: `indeterminate`, never a guessed conflict.
4. **Unresolved entity:** Omit an entity-vocabulary entry. Expected outcome: a retained source record and no canonical ID or conflict comparison.
5. **Connector failure:** Supply a valid SCEP payload whose range uses an unsupported coordinate mapping. Expected outcome: explicit rejection/quarantine before extraction, not guessed offsets.
6. **Publication failure:** Inject a store failure after result construction. Expected outcome: the pure result remains inspectable, while no canonical snapshot or pointer change survives.

## Summary

The contracts define neutral signatures, origins, retained statuses, support aggregation, and three-valued conflicts—but no engine or publication path. Integration still requires binding execution, SCEP connectors, transactional publication, and authorized live acceptance. Proceed through contract reconciliation and acceptance gates, not fictitious infrastructure.

## References

- **[GL-CONSTRUCTION]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: **Contract-only** `app/graphlab/construction_contracts.py`; `docs/architecture/canonical-construction-contracts.md`; `tests/test_construction_contracts.py`; `examples/construction/`.
- **[GL-DESIGN]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: **Design-only** `docs/architecture/canonical-graph-construction-design.md`, especially identity, status, and responsibility boundaries.
- **[GL-PLAN]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `docs/architecture/canonical-graph-construction-plan.md`; configuration boundaries in `docs/architecture/graph-configuration-contracts.md` and `docs/architecture/graph-registry-persistence.md`.
- **[GL-ADR-IDENTITY]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `docs/decisions/0007-neutral-relation-identity.md`; `docs/decisions/0008-neutral-entity-identity.md`.
- **[GL-ADR-CONFLICT]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `docs/decisions/0009-conflict-detection-compatibility.md`.
- **[GL-ADR-SIGNATURE]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `docs/decisions/0010-signature-normalization-and-serialization.md`, including `neutral-signature-1` golden vectors.
- **[GL-ADR-ORIGIN]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `docs/decisions/0011-provenance-origin-enumeration.md`.
- **[CE-SCEP]** Content Extractor `c58a097c3a6bb0744b3ea929a5a8a5512375d72e`: `java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_payload.proto`; `README.md`, “Document evidence contract status”; `doc/canonical-text-evidence.md`; `doc/markdown-platform-parity.md`; `docs/markdown-structure-and-source-coordinates.md`.
- **[REPO-STATUS]** Local shared inspection ledger: `knowledge-base/repository-status/status.json`, captured 2026-12-10. It records the pinned baselines and distinguishes implemented slices from contract/design-only integration work; no full suites were run for that ledger.


# Chapter 13. Materialized Projections and Derivation Signatures {#chapter-13}

> **Evidence status:** This chapter describes **design-only target architecture**, informed by a project-reported historical FileNET–Lucene consistency checker [SYN-PROJECTIONS]. That report is not independent verification of the current Synanton repositories. The examples below are conceptual illustrations; no projection engine or acceptance suite was executed for this chapter. Implemented GraphLab G1 projections do not, by themselves, establish this generalized lifecycle.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish authoritative source state from workload-specific materialized projections;
- model splitting, aggregation, and fan-out as many-to-many derivation;
- explain why provenance replaces an impossible inverse transformation;
- design component and composite derivation signatures;
- classify missing, orphaned, stale, invalid, wrongly transformed, and insecure projections; and
- specify architecture acceptance tests without confusing them with semantic validation.

Read Chapters 8–12, especially the distinction between GraphLab's implemented G1 boundary and the target canonical-construction engine.

## Why derived state needs its own contract

An inverted index, embedding collection, or graph is not an interchangeable copy of a document repository. Each deliberately discards or reorganizes information to serve a workload. Treating any of them as the system of record makes ontology changes, model upgrades, deletion, and security revocation inexplicable: there is no reliable account of which inputs and transformation produced the visible state.

The architectural alternative is **knowledge as derived state**. A projection is valid relative to exact source versions, an ontology, and a transformation contract—not merely because its contents look plausible [SYN-PROJECTIONS] [SYN-EVOLUTION].

| Projection type | Typical materialization | Property preserved or optimized | Information commonly lost |
|---|---|---|---|
| Chunk or hierarchy | Sections, pages, parent/section/child nodes | Local context and document structure | Cross-document identity and some formatting |
| Lexical | Inverted index, term vectors, BM25 fields | Exact terms, identifiers, terminology | Layout, unsupported fields, much ordering |
| Vector | Embeddings and nearest-neighbor index | Semantic similarity | Exact wording and deterministic reconstructability |
| Entity/relation | Normalized entities, edges, evidence links | Identity and topology | Unextracted nuance and unresolved mentions |
| Ontology | Typed concepts and ontology-constrained assertions | Shared query semantics | Source-level alternatives outside the mapping |
| Analytical | Aggregates, summaries, feature tables | Concise decision-relevant measures | Individual contributions and often provenance unless retained |

No single projection preserves every property. The secondary engineering guide similarly recommends separate lexical, vector, and graph recall followed by controlled fusion, while preserving provenance and validation boundaries; that is synthesis, not evidence of a Synanton implementation [SYN-KG-GUIDE].

## Many-to-many derivation, not an inverse function

A simple function from one raw object to one projected object cannot represent both splitting and aggregation. Use a derivation relation `M ⊆ R × P`: one source may produce many artifacts, and one artifact may depend on many sources.

![Figure 13.1 — Many-to-many derivation and non-invertibility](diagrams/v2-many-to-many-derivation.svg)

*Figure 13.1. Multiple source versions feed shared chunks, embeddings, and entity assertions. Immutable `derived_from` edges support audit and impact analysis, but no inverse transformation `M⁻¹` reconstructs the contributing inputs. Source: `shared/diagrams/v2-many-to-many-derivation.dot`.*

Normalization makes non-invertibility concrete. If two different documents normalize to `"John works at ACME"`, the normalized text cannot reveal whether it came from the first, the second, or both. Embeddings, summaries, deduplication, and aggregates lose still more information. Therefore do not invent `M⁻¹`. Store immutable `derived_from` edges to all contributing source versions and processing resources. Provenance supplies a set of ancestors for audit and impact analysis, not reconstruction of their bytes [SYN-ENTERPRISE-PROJECTIONS].

A projection processor can be summarized as `Pᵢ = Tᵢ(S, O, C)`, where `S` is the dependency set, `O` the ontology snapshot, and `C` configuration. Model and tokenizer digests belong in `C` when they affect output. Changing any interpretation-bearing input can define a new derivation even if source text is unchanged.

## Component and composite signatures

A derivation signature answers a narrow question: **was this object produced from these declared dependencies under this exact contract?** It is not a checksum of the physical index record, a guarantee that extraction is semantically correct, or proof that a source is authentic.

For each dependency, compute a component signature over a canonical, contract-selected representation. Include repository and object identity, immutable version, dependency role, and selected normalized content. Excluding irrelevant operational fields avoids rebuilding when `last_login` or an internal counter changes; including them unnecessarily creates false staleness.

Then compute a composite signature for fast validation:

```text
componentᵢ = H("synanton/component/v1",
               repositoryᵢ, objectIdᵢ, versionᵢ, roleᵢ,
               canonical(selectedFieldsᵢ))

composite  = H("synanton/composite/v1",
               projectionKind, transformationId, transformationVersion,
               ontologyVersion, canonical(configuration),
               canonicallyOrdered(component₁ ... componentₙ))
```

**Engineering recommendation:** specify the hash algorithm, canonical serialization, text normalization, null handling, and dependency ordering. Sort only when dependencies are an unordered set; ordered inputs must retain their sequence and roles. Exclude run IDs and creation timestamps from reproducibility signatures, but record them separately. Keep component signatures even when a composite matches: the former diagnose which dependency changed and support targeted invalidation, while the latter accelerates sweeps [SYN-PROJECTIONS].

## Consistency states and their limits

The checker needs a common repository abstraction such as paged ID scanning, fetch-by-ID, and signature extraction. Comparisons must use a declared snapshot or observation boundary; otherwise paginating through concurrently changing repositories can manufacture apparent orphans.

| State | Detection condition | Appropriate interpretation |
|---|---|---|
| Missing projection | An eligible derivation has no required output | Build candidate; not evidence of source failure |
| Orphan projection | An output lacks a required source ancestor | Quarantine or purge according to deletion policy |
| Stale projection | One or more recorded component versions differ from expected versions | Recompute affected derivation and descendants |
| Invalid projection | Recomputed composite differs although expected versions appear present | Inspect canonicalization, corruption, or incomplete lineage |
| Wrong transformation version | Recorded transformer or contract differs from the expected one | Rebuild under the required contract |
| Security inconsistency | Derived visibility violates its derivation policy | Suppress and re-evaluate; Chapter 16 expands this state |

“Unavailable” should be an operational outcome, not silently relabeled “orphan.” Likewise, a matching signature proves derivation consistency only under the declared inputs. A complete, correctly signed assertion can still have a non-supporting quotation or wrong identity mapping; semantic and identity gates remain independent.

## Worked synthetic lineage

Consider one business object assembled from three repositories. Signature letters below are abbreviations, not real hashes, and the JSON is a conceptual contract rather than a Synanton API.

```json
{
  "objectId": "business-123",
  "projection": "lucene-business-v1",
  "transformation": "business-object-v17",
  "ontology": "customer-contract-ontology-v7",
  "dependencies": [
    {"repository": "filenet", "id": "doc-991", "version": 42, "role": "policy", "signature": "A"},
    {"repository": "crm", "id": "customer-123", "version": 781, "role": "customer", "signature": "B"},
    {"repository": "contracts", "id": "contract-555", "version": 154, "role": "contract", "signature": "C"}
  ],
  "compositeSignature": "X"
}
```

When `contract-555` advances from version 154 to 155, expected component `C` changes, so expected composite `X` changes. The business object and every dependent index artifact become stale; FileNET and CRM inputs need not be reprocessed merely to diagnose this change. If a duplicate source normalization yields the same projected text, the lineage still retains distinct dependency identities. The composite must never become the only audit record.

## Architecture verification and acceptance tests

The following are **proposed design tests**, not recorded results:

| Test | Synthetic setup | Required outcome |
|---|---|---|
| Deterministic derivation | Run a deterministic projection twice from identical immutable inputs | Semantic output digest and composite match; run metadata may differ |
| Canonical dependencies | Serialize an unordered dependency set in different orders | Same composite; ordered dependencies still change signature when permuted |
| State classification | Inject each of the six table conditions independently | Exact state reported; scanner outage reports unavailable, not orphan |
| Fan-in/fan-out | Change one of three parents of two outputs | Both affected derivations change; unrelated branches remain valid |
| Non-invertibility | Normalize two distinct documents to identical text | Both source-version links survive; no single “original” is invented |
| Semantic independence | Sign an assertion with a non-supporting quote | Derivation check passes, semantic review fails |
| Rebuild closure | Rebuild from a sealed manifest | All output provenance resolves to the same manifest and component versions |

A production sweep should also reconcile IDs in both directions, bound page size and runtime, and retain a signed report of the snapshot and expected contracts. Nondeterministic models require a different reproducibility contract: preserve the accepted output and its complete processing run, and record seeds or decoding settings where meaningful. An input signature alone cannot promise that an independent stochastic rerun will be byte-identical.

## Common mistakes and trade-offs

- **Hashing whole repository rows.** This is easy but couples projections to irrelevant fields. Selected-field signatures need careful contract maintenance.
- **Keeping only a composite.** Lookups are cheap, but diagnosis and fine-grained rebuild become impossible.
- **Equating version labels with content.** Mutable labels require content digests; immutable content addressing costs more metadata management.
- **Using signatures as truth claims.** They detect drift, not hallucination, biased extraction, or incorrect ontology mapping.
- **Rebuilding everything after any change.** This simplifies correctness but sacrifices availability and cost; fine-grained lineage adds storage and consistency complexity.

## Exercises and expected outcomes

1. **Contract sensitivity:** Change only the ontology version. *Expected outcome:* the composite changes although every source component remains fixed.
2. **Irrelevant metadata:** Change an excluded database counter. *Expected outcome:* the component and composite remain stable; adding that field to the contract deliberately changes them.
3. **Incomplete lineage:** Remove one parent but retain the old composite. *Expected outcome:* validation reports invalid or incomplete derivation, never valid fan-in.
4. **Bidirectional audit:** Delete a source and remove an index record in separate fixtures. *Expected outcome:* the first yields orphan descendants; the second yields a missing projection.

## Summary

Materialized projections are replaceable, workload-specific representations of authoritative state. Their derivation is many-to-many and usually non-invertible, so explicit provenance is essential. Component signatures identify dependency drift; composite signatures make consistency checks efficient; both depend on precise canonical contracts. Consistency states guide lifecycle action but do not establish semantic correctness or production readiness. The resulting model is an incremental build system for knowledge, with verification claims limited to what has actually run.

## References

- **[SYN-PROJECTIONS]** Synanton, *Materialized Projections in AI-Native Knowledge Architecture*, `/home/aminin/workspace/synanton/papers/Materialized Projections in AI-Native Knowledge Architecture.md`, Sections 2–7. Architecture formalization and project-reported historical practice, not current implementation proof; retrieved 2026-12-10.
- **[SYN-ENTERPRISE-PROJECTIONS]** Synanton, *Enterprise knowledge как поиск по онтологии над проекциями raw data*, `/home/aminin/workspace/synanton/papers/Enterprise knowledge как поиск по онтологии над проекциями raw data.md`, Sections 1–15 and the later component/composite-signature discussion. Local architectural design document; retrieved 2026-12-10.
- **[SYN-EVOLUTION]** Synanton, *From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform: The Evolution of Synanton*, `/home/aminin/workspace/synanton/papers/From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform The Evolution of Synanton.md`, “An Index Is Not the Source of Truth.” Historical and status synthesis; retrieved 2026-12-10.
- **[SYN-KG-GUIDE]** *Ontologies & Knowledge Graphs in Practice*, `synanton/ontology_kg_guide.epub`, ch003, “The seven layers,” “Design principles,” and “Layer 6.” Secondary research synthesis and engineering guidance; its snippets are pedagogical and were not runtime-verified for this chapter.


# Chapter 14. Incremental Invalidation and Rebuild {#chapter-14}

> **Evidence status:** The full Resolutor/Equalix rebuild pipeline described here is **design-only platform architecture**. The pinned Platform revision has source and focused tests for the narrower AAP-2 annotation-definition recalculation slice, not evidence for this full pipeline [SYN-PLATFORM-LOCAL]. The local Equalix overview also reports component-level scheduling behavior and tests, but this chapter did not inspect a pinned standalone Equalix checkout or reproduce them. Neither evidence source demonstrates integration with Synanton temporal state, durable recovery, or projection publication. All examples and acceptance tests below are proposed, not executed.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- derive a rebuild blast radius from an explicit dependency DAG;
- separate semantic impact planning from resource scheduling and durable workflow ownership;
- classify metadata-only and content-affecting corrections;
- design retries and idempotent writes for at-least-once execution;
- recover from worker crashes, stale attempts, and partial publication; and
- state which evidence would substantiate a platform-level rebuild claim.

Read Chapter 13 and the temporal responsibilities in Chapter 15. Familiarity with queues, leases, and atomic compare-and-swap operations is sufficient; no particular orchestration product is assumed.

## Invalidation is a graph problem

A source edit can affect chunks, embeddings, graph assertions, lexical records, cached answers, and facets. Rebuilding everything is simple but potentially disruptive; rebuilding only the edited record silently retains stale derivatives. The architectural middle path is a **dependency DAG** whose nodes are immutable input or output versions and whose edges mean “depends on.” Ontology, transformation, model, configuration, and relevant security-policy versions are dependency nodes, not invisible ambient state [SYN-PROJECTIONS].

![Figure 14.1 — A dependency DAG from changed inputs to derived artifacts](diagrams/v2-invalidation-dag.svg)

*Figure 14.1. A changed contract version affects its derived business object and descendants, while the independent `contract-777` branch remains outside the conservative blast radius. Edges describe dependencies, not event delivery. Source: `shared/diagrams/v2-invalidation-dag.dot`.*

For a changed node `n`, the conservative blast radius is `Descendants(n)`, including publication and cache nodes. A planner may prune branches when a declared change class cannot affect their contract. For example, a metadata-only validity correction may update Search records without rerunning extraction, whereas a content correction must enter the full recalculation path [SYN-TEMPORAL]. Pruning is an optimization justified by contracts; omitting an edge is a correctness hazard.

The dependency DAG is not the event flow. An event says that something happened; a dependency edge says which exact artifact must be recomputed. Keep both, and reject cycles within a sealed processing plan so that completion and provenance remain well-defined.

## Resolutor, Equalix, and durable execution have different jobs

The evolution document assigns impact planning to **Resolutor** and coordinated recalculation to **Equalix** [SYN-EVOLUTION]. The temporal addendum additionally forbids independent temporal recalculation outside Equalix coordination [SYN-TEMPORAL]. Neither responsibility turns a scheduler into a durable workflow system.

| Component | Owns | Must not be credited with |
|---|---|---|
| Resolutor | Change classification, affected-subgraph calculation, expected signatures, plan construction | Fair tenant scheduling or durable execution merely by producing a plan |
| Equalix | Admission, weighted dispatch, backpressure, capacity allocation across recalculation work | Semantic blast-radius decisions or multi-step workflow history |
| Durable workflow owner | Sealed plan reference, stage state, timers, retries, recovery, publication decision, audit events | Recomputing semantic dependencies itself |
| Idempotent workers | Deterministic transformation and conditional staged writes | Unconditional publication or independent replanning |
| Projection/release store | Immutable artifacts, signature checks, atomic visibility changes | Source authority or semantic acceptance |

The Equalix overview describes persistent virtual-time scheduling, weighted fairness, adaptive throttling, and crash-recovery mechanisms. It also explicitly advises against using Equalix when durable workflow orchestration is required [SYN-EQUALIX]. A fair dispatch decision can still be followed by a crash, duplicate delivery, or abandoned multi-stage plan. Conversely, a durable workflow can resume correctly while allowing one tenant to monopolize workers. Both properties are necessary, and neither implies the other.

**Engineering recommendation:** persist the plan and workflow state in a durable execution owner; submit dispatchable units to Equalix with immutable security and temporal context. Workers return signed outcomes to the workflow, never directly advance unrelated stages.

## A controlled rebuild protocol

![Figure 14.2 — A controlled rebuild protocol from change to publication or quarantine](diagrams/v2-invalidation-protocol.svg)

*Figure 14.2. A committed change yields dependency impact, a sealed Resolutor plan, durable workflow state, Equalix coordination, and rebuild validation, ending in publish or quarantine with rollback history. The full pipeline is design-only; only a narrower AAP-2 slice is implemented/test-backed. Source: `shared/diagrams/v2-invalidation-protocol.dot`.*

A conceptual plan could contain:

```yaml
plan_id: plan-0142
change: contracts/contract-555@155
classification: content-affecting
observation_cut: obs-88210
rebuild: [business-123, chunk/X, embedding/X, graph-assertion/X, lexical-record/X]
expected_composites: {business-123: X2, chunk/X: C2, embedding/X: E2}
security_context_digest: sec-71
publication_barrier: all-required-nodes-valid
```

This is not an existing API. `observation_cut` prevents a recovering workflow from silently switching to newer inputs. New changes produce new plans or an explicitly versioned supersession policy; they do not mutate the meaning of an in-flight plan.

### Retry and idempotency rules

Assume at-least-once delivery. Derive an operation idempotency key from `plan_id`, node identity, sealed input composite, and destination contract—**not** from the attempt number. A duplicate attempt then addresses the same logical artifact.

- Write to content-addressed or operation-addressed staging locations, and record completions transactionally with workflow state or an outbox. Exact-input caching is a useful complement, not a substitute for these write safeguards [SYN-KG-GUIDE].
- For a nondeterministic model, retain and reuse the first accepted staged result for duplicate attempts. Idempotency guarantees one logical visible outcome, not byte-identical independent stochastic reruns; deliberately generating another output requires a new processing-run record.
- Use conditional writes against expected predecessor signatures. Attach a lease generation or fencing token so a timed-out worker cannot overwrite a newer attempt.
- Retry bounded transient failures with backoff and jitter. Do not blindly retry invalid evidence, authorization denial, deterministic contract violations, or poison input; quarantine them with a diagnostic.
- Publish only after all required nodes, provenance, security checks, and signatures satisfy the plan barrier. A release-pointer compare-and-swap makes visibility atomic where the store supports it.
- On recovery, resume the persisted plan at its original observation cut. Replanning is a new audited decision, not an implicit retry side effect.

Rollback changes the active release pointer while retaining prior artifacts and publication events. Reconciliation scans remain necessary for crashes outside workflow coverage: they detect missing, orphaned, stale, and invalid state using Chapter 13's checks.

## Worked blast radii

If contract 155 is content-affecting, the worked DAG marks `business-123` and all five shown descendants stale. `business-777/Y` remains valid. Only FileNET, CRM, and the new contract version required by `business-123` are read; unrelated tenants and branches are not rebuilt.

If instead a correction changes only `valid_from`, invariant 15 requires the metadata-only path: update affected Search projections directly and bypass the heavy Resolutor/Equalix computation loop. The classification and Search update still need durable audit, temporal context, and protection against stale workers. “Bypass computation” does not mean “bypass coordination, authorization, or history.” If an aggregate's visibility depends on that metadata, the projection contract must declare whether direct field updating is sufficient; otherwise the conservative DAG path wins.

## Architecture verification and acceptance tests

| Proposed test | Fault or change injected | Expected outcome |
|---|---|---|
| Exact blast radius | Apply content change to contract 155 | Exactly its sealed descendants rebuild; branch Y and unrelated signatures remain unchanged |
| Metadata classification | Change only a validity boundary | No extraction/embedding jobs; Search metadata changes with an audit trail and immutable source history |
| Duplicate delivery | Deliver the same work request three times | One logical output and no additional temporal-index state mutation |
| Crash before staging commit | Kill a worker after computation | Retry reuses or recreates the same operation key; no partial visible release |
| Crash after publication | Kill the workflow after pointer update but before completion recording | Recovery observes the release and records completion without republishing |
| Zombie attempt | Pause attempt 1 beyond its lease, then complete it after attempt 2 | Fencing rejects the stale write |
| Poison input | Supply deterministic invalid content | Bounded attempts end in quarantine; other plans continue |
| Fairness under load | Backlog two tenants with declared weights | Dispatch shares follow the configured policy while output correctness is unchanged |
| Reconciliation | Inject missing and orphaned artifacts outside the workflow | Scanner reports both and creates separately auditable repair work |
| Rollback | Publish release N+1, then restore N | Both releases and pointer events remain traceable; N is byte-identical |

Passing only a scheduler fairness test would satisfy one component concern, not these platform tests. Evidence must identify the plan store, fault-injection harness, projection repositories, security fixtures, commits, and actual reports.

## Common mistakes and trade-offs

- **Conservative invalidation versus cost.** Marking every descendant stale is safer but can trigger storms; aggressive pruning saves work but requires tested change semantics.
- **Fine-grained DAG versus operational simplicity.** Exact versions improve reuse and audit while increasing metadata, garbage-collection, and snapshot complexity.
- **Workflow state versus scheduler state.** Keeping both creates coordination overhead; conflating them loses either recovery or fairness.
- **Immutable releases versus in-place updates.** Immutable staging eases rollback but consumes storage. The temporal specification's direct metadata update reduces work but requires especially careful auditing.
- **Idempotency keys based on content alone.** Reusing output across destinations or policy contexts can be unsafe; include the destination contract and relevant context.

## Exercises and expected outcomes

1. **Plan pruning:** Add an edge from ontology v7 to only graph assertions. *Expected outcome:* an ontology change invalidates that branch, not unrelated raw-content caches.
2. **Retry storm:** Duplicate every request and inject one crash per stage. *Expected outcome:* no duplicate visible artifacts, temporal mutations, or publication events beyond the defined idempotent records.
3. **Concurrent corrections:** Start plan A, then commit plan B for the same node. *Expected outcome:* fencing and conditional publication prevent A from overwriting B; both plans remain auditable.
4. **Evidence review:** Receive a report showing perfect Equalix fairness. *Expected outcome:* classify it as scheduling evidence only and request the platform recovery and rebuild matrix above.

## Summary

Incremental rebuild starts with exact dependency versions and ends with controlled publication. Resolutor determines what must change; Equalix determines how competing work receives capacity; a durable workflow owns progress, retry, recovery, and release decisions. Idempotent operation keys, fencing, sealed observation cuts, and reconciliation make at-least-once execution survivable. Component-level scheduling evidence is valuable but cannot prove the integrated knowledge lifecycle.

## References

- **[SYN-PROJECTIONS]** Synanton, *Materialized Projections in AI-Native Knowledge Architecture*, `/home/aminin/workspace/synanton/papers/Materialized Projections in AI-Native Knowledge Architecture.md`, Sections 5 and 8. Architecture formalization; retrieved 2026-12-10.
- **[SYN-TEMPORAL]** Synanton, *Technical Addendum: The 29 Temporal Invariants of Design 1.34*, `/home/aminin/workspace/synanton/papers/Technical Addendum The 29 Temporal Invariants of Design 1.md`, Invariants 14–20 and “Implementation Mapping.” Approved design specification, not a conformance result; retrieved 2026-12-10.
- **[SYN-EVOLUTION]** Synanton, *From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform: The Evolution of Synanton*, `/home/aminin/workspace/synanton/papers/From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform The Evolution of Synanton.md`, “Derived Knowledge Has Lineage & Recalculation” and “Durable Execution & Domain Isolation.” Historical and status synthesis; retrieved 2026-12-10.
- **[SYN-PLATFORM-LOCAL]** Synanton Platform, local review commit `62c1ccdda9e5c22af7c7191260ca1aa2285f2c0e`: `docs/implementation/annotations-analytics-plane/02-recalculation.md`; `java/annotations/src/main/java/org/synanton/annotations/domain/resolutor/ResolutorService.java`; `java/annotations/src/main/java/org/synanton/annotations/domain/equalix/EqualixScheduler.java`; `java/annotations/src/test/java/org/synanton/annotations/domain/resolutor/ResolutorServiceTest.java`; and `java/annotations/src/test/java/org/synanton/annotations/domain/equalix/EqualixSchedulerTest.java`. Evidence for the narrower AAP-2 slice only; source and tests were reviewed, not executed for this chapter.
- **[SYN-EQUALIX]** *Equalix Project Overview*, `/home/aminin/workspace/synanton/papers/equalix/Equalix Project Overview.md`, Sections 1–4, especially the durable-workflow limitation. Local component overview reporting repository behavior; no pinned standalone Equalix revision or independent reproduction was used for this chapter; retrieved 2026-12-10.
- **[SYN-KG-GUIDE]** *Ontologies & Knowledge Graphs in Practice*, `synanton/ontology_kg_guide.epub`, ch003, “Batch and cache the expensive steps” and “Production hardening”; ch012, “Shoonya” cache-epoch discussion. Secondary engineering synthesis used for cache-discipline analogies, not platform validation.


# Chapter 15. VersionSeries and Bi-Temporal Knowledge {#chapter-15}

> **Evidence status:** Design 1.34 is an **approved reference specification**, not a test report [SYN-TEMPORAL]. This chapter turns its 29 normative invariants into proposed conformance probes. No deployment was tested and none of the 29 is claimed to pass. Example records are synthetic, and field names are conceptual unless explicitly quoting the specification.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish `VersionSeries`, immutable `SourceVersion`, and derived processing runs;
- keep publication, observation, and validity time semantically separate;
- evaluate historical queries without falling back to the latest content;
- represent late arrivals, corrections, conflicts, and gaps without rewriting history; and
- derive executable acceptance criteria from all 29 temporal invariants while recognizing missing implementation evidence.

Read Chapters 13–14. The discussion assumes immutable derivation lineage, coordinated recalculation, and pre-ranking retrieval constraints.

## Authority and the three clocks

**Ingestion 1.28 owns `VersionSeries` and `SourceVersion` lifecycles.** Knowledge and Search consume them; they must not maintain competing version-series state. A `VersionSeries` identifies the logical lineage of a source object. A committed `SourceVersion` is an immutable observed state with content and source metadata. A correction creates a new deterministic state or governed metadata overlay, never a silent edit of the committed record [SYN-TEMPORAL]. The evolution narrative explicitly names FileNet `VersionSeries` as historical inspiration [SYN-EVOLUTION].

| Concept | Meaning | Typical query use |
|---|---|---|
| `published_at` | Source-declared publication metadata, possibly absent, backdated, or wrong | Provenance display or an explicit source-metadata predicate |
| `observed_at` | Platform transaction time for the ingestion sequence | “What did the platform know at observation cut O?” |
| `valid_from` / `valid_to` | Domain interval during which the assertion or version applies | “What was valid at business time V?” |

The bi-temporal axes are **validity** and **observation**. `published_at` is separate source metadata, not a substitute for either and not automatically a third platform clock. A document published on 1 January may be observed on 3 January and valid only from 1 July. Backdating `published_at` must not move `observed_at` backward. Observation time is monotonic for the specified system ingestion sequence, not an assumed global ordering across unrelated distributed sources [SYN-TEMPORAL].

`current` is a dynamic query result, not a mutable flag on one row. Multiple versions can be independently eligible; overlapping or ambiguous validities are retained and flagged rather than silently resolved by storage. A null-validity gap is meaningful and must not be hidden by extending neighboring intervals.

## Worked late and corrective history

Consider series `VS-77`, a synthetic deductible policy:

| Version | `published_at` | `observed_at` | Validity | Deductible | Interpretation |
|---|---|---|---|---|---|
| `SV-1` | 2025-01-01 | 2025-01-03T09:00Z | 2025-01-01 to 2025-06-30 | 500 | Initially observed state |
| `SV-2` | 2025-06-15 | 2025-06-20T10:00Z | From 2025-07-01, open-ended | 750 | Later published state |
| `SV-3` | 2025-08-04 | 2025-08-05T11:00Z | 2025-01-01 to 2025-06-30 | 550 | Content-affecting historical correction |

At observation cut `2025-07-01` and valid time `2025-03-01`, eligible history contains `SV-1`, not `SV-3`: the correction was not yet knowable. Repeating the query at observation cut `2025-08-06` selects `SV-3`. At valid time `2025-08-01`, `SV-2` remains independently relevant; the late correction to an earlier interval does not erase it. `SV-1` and `SV-2` remain immutable, and every chunk or annotation identifies its exact generating `SourceVersion` through cryptographic provenance [SYN-PROJECTIONS].

If `SV-3` had changed only a validity boundary, invariant 14 would require a metadata-only classification and invariant 15 would direct the Search update around the heavy computation loop. Because this example changes deductible content, invariant 16 requires Resolutor/Equalix recalculation. A new `ProcessingRun` seals algorithm, model, and chunking versions; reprocessing an old snapshot adds lineage rather than overwriting the previous run. The secondary engineering guide's advice to retain raw bytes, content hashes, exact evidence spans, and validation gates is useful implementation synthesis, not temporal conformance evidence [SYN-KG-GUIDE].

## The 29 invariants as design conformance tests

Each row below is a **test obligation derived from the approved design**. A real report must bind fixtures, commits, service versions, timestamps, and observed outputs.

| ID | Acceptance probe and required result |
|---|---|
| 01 | Attempt version-series writes from Knowledge and Search; only Ingestion authority succeeds. |
| 02 | Correct a committed version; the old ID and digest remain unchanged and a new state or audited overlay appears. |
| 03 | Backdate publication; observation and validity fields remain independent and unchanged. |
| 04 | Arrange two independently eligible versions; `current` returns both rather than choosing arbitrary latest state. |
| 05 | Ingest overlapping validities; both remain queryable and an explicit conflict flag is emitted. |
| 06 | Submit a chunk without exact immutable `SourceVersion` provenance; acceptance fails. |
| 07 | Insert an older-validity record after newer observations; historical queries improve without regressing existing observed state. |
| 08 | Ingest backdated artifacts in one sequence; `observed_at` remains strictly forward-moving. |
| 09 | Delete or modify Source A; Source B's intervals, identifiers, and lookup results are unchanged. |
| 10 | Leave a validity discontinuity; queries expose null-validity state instead of a fabricated continuous interval. |
| 11 | Retry identical physical ingestion; downstream temporal indexes have zero additional state mutation. |
| 12 | Soft-delete a version; it loses applicable visibility while Content Cache bytes remain under retention policy. |
| 13 | Execute an authorized hard purge; source, cache, derived knowledge, Search, and all temporal copies are removed. |
| 14 | Submit an unclassified amendment; processing blocks until classified Metadata-Only or Content-Affecting. |
| 15 | Apply a metadata-only correction; Search updates directly and no heavy Resolutor/Equalix recomputation is launched. |
| 16 | Apply a content correction; the coordinated full recalculation path runs and dependent semantics change. |
| 17 | Inspect a historical computation; its `ProcessingRun` seals inputs, algorithms, models, and chunking strategy. |
| 18 | Recompute an old snapshot; prior run records and their lineage remain intact and additive. |
| 19 | Correct one historical source; affected nodes equal the explicit Dependency DAG descendants after justified pruning. |
| 20 | Launch an uncoordinated temporal recalculation; Equalix coordination rejects or controls it. |
| 21 | Give an ineligible version the highest ranking score; it never enters the ranked candidate set. |
| 22 | Request missing or deleted historical state; receive explicit failure, never current-content fallback. |
| 23 | Query facets, autocomplete, and highlights at a historical cut; no out-of-cut values or counts appear. |
| 24 | Place a forbidden nearest neighbor at the top of an HNSW traversal; temporal ineligibility blocks it before ranking. |
| 25 | Run lexical/vector/graph fusion historically; RRF uses only the eligible temporal candidate subset. |
| 26 | Strip or weaken constraints at an asynchronous boundary; propagation validation fails closed. |
| 27 | Make a version valid but unauthorized at observation time; authorization still hides it. |
| 28 | Apply legal hold and retention differently per plane; each owner enforces its layer without assuming another has purged. |
| 29 | Run the cross-plane suite and report Version Accuracy, Temporal Recall, and Temporal Contamination Rate with defined datasets and formulas. |

Invariant 29 names three error measures but does not supply their datasets, exact formulas, thresholds, or a passing report. Those must be specified for a deployment. A useful release gate would include positive eligibility controls as well as contamination attacks, so a system that returns nothing cannot appear conformant. “Zero observed contamination in these fixtures” is a bounded result, not proof of universal temporal safety.

## Retrieval, deletion, and publication boundaries

Temporal filtering and authorization are candidate-generation constraints. Filtering after top-K ranking changes recall and can leak through scores or snippets; vector traversal and hybrid fusion need the same eligibility cut as lexical retrieval [SYN-TEMPORAL]. Queries should explicitly bind tenant, principal, observation cut, valid time, and policy version. These constraints must survive queues, caches, retries, and model calls without being widened.

Soft deletion, hard purge, and retention are different operations. Soft deletion changes historical eligibility but retains cache content. A compliance hard purge has the exceptional cross-plane removal requirement in invariant 13 and therefore must override ordinary additive-history behavior where legally authorized. Legal holds remain plane-specific; a successful deletion request in Search does not prove removal from Content Cache.

The specification's direct in-place metadata update optimizes away semantic recomputation, but it creates a reproducibility trade-off. Record the correction, affected Search versions, observation cut, and publication outcome so historical answers remain explainable. Do not mutate `SourceVersion` content to simplify index bookkeeping.

## Common mistakes and trade-offs

- **One timestamp or one `latest` flag.** This is compact but cannot answer knowability and validity questions or retain conflicts.
- **Additive history versus storage cost.** Immutable versions and runs aid audit and rollback but require retention, compaction, and purge designs.
- **Multi-eligible `current` versus convenience.** Returning a set is honest but pushes conflict presentation into query and application contracts.
- **Direct metadata updates versus immutable releases.** The former avoids heavy computation; the latter simplifies rollback. The observable temporal and audit contract matters more than the storage mechanism.
- **Conformance theater.** A document checklist or schema parse is not an executed cross-plane suite.

## Exercises and expected outcomes

1. **Knowability:** Run the worked March query at both observation cuts. *Expected outcome:* 500 before `SV-3` was observed and 550 afterward, with `SV-1` unchanged.
2. **Out-of-order gap:** Insert a version valid only in February after observing July state. *Expected outcome:* February becomes answerable, July does not regress, and any remaining gap is explicit.
3. **Conflict:** Add a second version overlapping `SV-2`. *Expected outcome:* `current` exposes both eligible states and a conflict rather than silently selecting by ingestion order.
4. **Retry and purge:** Repeat ingestion, then distinguish soft delete from hard purge fixtures. *Expected outcome:* retry adds no index mutation; soft delete retains cache bytes; authorized hard purge leaves no temporal derivative.
5. **Evidence classification:** Review the table with no execution logs. *Expected outcome:* all 29 remain “test designed,” not “passed.”

## Summary

`VersionSeries` supplies source-lineage identity; immutable `SourceVersion` records supply authoritative observations. Validity and observation answer different historical questions, while `published_at` remains separate source metadata. Late and corrective history adds states and processing lineage rather than rewriting the past. The 29 invariants provide an excellent conformance-test blueprint across ingestion, derivation, retrieval, and governance—but only executed, reproducible evidence can establish deployment conformance.

## References

- **[SYN-TEMPORAL]** Synanton, *Technical Addendum: The 29 Temporal Invariants of Design 1.34*, `/home/aminin/workspace/synanton/papers/Technical Addendum The 29 Temporal Invariants of Design 1.md`, Invariants 1–29 and “Implementation Mapping.” Formally approved design specification, explicitly not represented here as passing results; retrieved 2026-12-10.
- **[SYN-EVOLUTION]** Synanton, *From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform: The Evolution of Synanton*, `/home/aminin/workspace/synanton/papers/From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform The Evolution of Synanton.md`, “Bi-Temporal RAG: Time Is Part of Knowledge.” Historical and status synthesis; retrieved 2026-12-10.
- **[SYN-PROJECTIONS]** Synanton, *Materialized Projections in AI-Native Knowledge Architecture*, `/home/aminin/workspace/synanton/papers/Materialized Projections in AI-Native Knowledge Architecture.md`, Sections 4–5. Derivation and provenance architecture; retrieved 2026-12-10.
- **[SYN-KG-GUIDE]** *Ontologies & Knowledge Graphs in Practice*, `synanton/ontology_kg_guide.epub`, ch003, “Layer 1 — Ingestion,” “Data contracts,” and “Evaluation harness.” Secondary engineering synthesis; not evidence of Design 1.34 implementation or test execution.


# Chapter 16. Security of Derived Knowledge {#chapter-16}

> **Evidence status:** This is **design-only security architecture**, not a certification, penetration-test result, or claim that the pinned Synanton repositories implement these controls. The proposed tests were not executed. Secondary guide material is used for engineering synthesis, not as original security research or Synanton validation.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- enforce authorization and temporal eligibility before ranking;
- explain why derived artifacts can leak information without containing source text;
- choose derivation-specific release policies instead of universally unioning or intersecting ACLs;
- design masked representations and ACL-change invalidation; and
- test facets, graph topology, caches, logs, and asynchronous boundaries for side channels.

Read Chapters 13–15. The security model assumes exact provenance, dependency-based invalidation, observation and validity constraints, and coordinated rebuilds.

## Authorization belongs inside candidate generation

Post-filtering a top-K result page is insufficient. Unauthorized objects can affect ranker features, fusion scores, facet counts, snippets, caches, and model context before the filter runs; removing them afterward also reduces recall and can reveal that something was withheld. Design 1.34 therefore makes temporal filtering and authorization pre-ranking constraints, requires bounded vector traversal, and gives authorization precedence over temporal eligibility [SYN-TEMPORAL].

![Figure 16.1 — Authorization belongs inside candidate generation](diagrams/v2-auth-retrieval.svg)

*Figure 16.1. Principal, tenant, purpose, temporal context, and policy epoch produce eligibility constraints for this exact snapshot before lexical, vector, or graph candidate generation. Side-channel controls must cover facets, logs, caches, topology, and model context. Source: `shared/diagrams/v2-auth-retrieval.dot`.*

**Engineering recommendation:** bind the policy epoch and decision snapshot to every asynchronous task, cache entry, reranker call, and generation prompt. Integrity-protect the context and reject missing or weakened constraints. If the retrieval engine cannot constrain candidates early enough, use an authorized partition or another enforceable candidate source rather than presenting post-filtering as equivalent. Defense-in-depth output checks are still useful.

The evolution document states fail-closed behavior for ambiguous security state [SYN-EVOLUTION]. This trades availability and sometimes recall for a lower false-allow risk; the policy should expose operational denial diagnostics to authorized operators without returning sensitive object details to the requester.

## Derivation changes the security question

A chunk can quote its source, an embedding can place it near related text, a graph edge can reveal a relationship, and an aggregate can expose a value through query differencing. Copying a document ACL is therefore only the beginning of a policy.

Let `D₁`, `D₂`, and `D₃` be synthetic revenue records for 100, 200, and 300, readable by Alice, Bob, and Carol respectively. Their derived total is 600. Who may receive it?

- A **union** would let any contributor's reader retrieve the fused total, potentially exposing other contributions.
- An **intersection** has no readers here, so availability is poor; even with readers, it is not a general inference-control proof.
- A per-principal aggregate over only authorized inputs changes the query's meaning and may still leak through repeated queries, auxiliary data, or small groups.

The release rule must be explicit: suppress the aggregate, require an authorized reporting policy, enforce minimum cohort sizes and anti-differencing controls, or release a clearly labeled principal-specific calculation where policy permits. No option follows automatically from the mapping type [SYN-ENTERPRISE-PROJECTIONS].

ACL set operations can be useful in narrower cases:

| Derivation semantics | Possible policy, not a universal rule | Residual risk |
|---|---|---|
| Container of independently retrievable fragments | Union for container discovery, then authorize every fragment separately | Joined snippets, counts, or container metadata may still combine facts |
| Fused chunk or summary containing all parents | Conservative intersection of equivalent allow-policy scopes | Group/deny semantics and inference make naive set intersection unreliable |
| Public plus restricted source | Policy-specific redaction or suppression | Union leaks restricted content; naive intersection denies public content unnecessarily |
| Aggregate or inferred graph fact | Explicit information-release and inference policy | Differencing, auxiliary knowledge, degree and path disclosure |
| Lossless transformation with unchanged information | Carry the source policy and epoch | Format-specific metadata, logs, and caches remain exposed |

The architecture papers propose security lattices and information-flow constraints: one security state is ordered relative to another according to how much it may reveal, and derivation must satisfy an allowed-release constraint [SYN-PROJECTIONS]. This is more expressive than allow-list arithmetic, but enterprise ABAC, ReBAC, deny rules, purpose, tenant, and time still require concrete evaluation semantics. A useful ideal is **noninterference**: unauthorized inputs must not change any requester-visible output. Real systems usually need scoped, testable approximations rather than a blanket proof claim.

## Masked representations and caches

Masking is a transformation with its own derivation and security contract, not a display afterthought. A masked chunk might remove a customer name, a masked entity might use an opaque identifier, and a masked graph view might suppress both an edge and its endpoints. Generate or select the appropriate representation before it enters ranking features or model context.

Do not reuse a raw embedding, raw nearest-neighbor response, prompt cache, or generated answer merely because the final renderer redacts strings. The raw representation can survive in telemetry or influence neighbors and generated text. Cache keys should include tenant, principal or authorized policy scope, policy epoch, observation cut, valid time, projection signature, and mask contract. Authorize before cache lookup where lookup metadata itself is sensitive.

Masked variants increase storage and rebuild fan-out. Share a variant only when its authorization scope is provably identical; per-user materialization is often prohibitively expensive, while coarse tenant-wide masks can over-disclose. The guide's schema-epoch cache pattern is a useful analogy for binding derived caches to authority-bearing versions, but does not itself solve security [SYN-KG-GUIDE].

## ACL changes are lifecycle events

An ACL or policy change needs an observed policy epoch and reverse provenance analysis. Find affected descendants: chunks, embeddings, graph facts, aggregates, lexical fields, facets, autocomplete, cached answers, and logs derived from protected values. Then classify the work:

1. **Revoke immediately at the decision boundary.** Reject stale policy epochs while asynchronous updates proceed; do not wait for index rebuild to deny access.
2. **Update eligibility projections.** Vector values may remain byte-identical, but their visibility metadata, partitions, caches, and release state change.
3. **Re-evaluate derived information.** A fused aggregate or masked view may require recomputation because an unauthorized contribution changes releasable meaning.
4. **Fence stale workers.** An old task must not publish artifacts under the previous epoch.
5. **Reconcile and audit.** Verify descendants and side channels, retaining only audit data that policy permits.

Separating content-derivation signatures from security-state versions avoids re-embedding unchanged text on every ACL edit. It also makes clear that unchanged content does not imply unchanged releasability. The maturity review specifically calls for controlled ACL-change tests across embeddings, graph facts, and derived results; it identifies this as evidence still needed, not a demonstrated differentiator [SYN-MATURITY].

## Side channels are query results too

| Channel | Example leak | Required control and test |
|---|---|---|
| Facets and counts | Restricted contract changes a customer-count facet | Compute over eligible candidates at the same temporal/security cut |
| Autocomplete and highlights | A protected name appears as a suggestion or snippet | Source suggestions and highlights only from authorized masked representations |
| Graph topology | Node degree, path existence, or neighbor identifiers reveal a hidden relation | Authorize nodes and edges before expansion; test counts, paths, errors, and empty results |
| Logs, traces, and metrics | Raw document IDs, query terms, source labels, or denial reasons expose facts | Minimize and tokenize where useful; apply separate operator authorization and retention |
| Cache and timing | Hit/miss behavior reveals whether a protected object exists | Scope caches and evaluate observable timing within a declared threat model |
| Model/tool context | Reranker or LLM receives unauthorized text before response filtering | Send only eligible masked inputs; apply the same context to every tool hop |
| Errors and absence | Distinct “exists but denied” responses disclose identity | Use policy-approved indistinguishable responses where enumeration is a threat |

The secondary guide treats the symbolic layer as a security boundary and emphasizes full rule provenance and attack-surface measurement. That supports testing derived conclusions and ontology edits as privileged operations; its reported research results are not Synanton security measurements [SYN-KG-GUIDE].

## Architecture verification and acceptance tests

These tests require positive authorized controls as well as attacks, so deny-everything cannot pass:

| Proposed test | Expected outcome |
|---|---|
| Give a forbidden document the best lexical and vector scores | It never enters ranking, fusion, model context, or final results; authorized recall remains present |
| Fuse Alice-only and Bob-only text under a union policy | No Alice- or Bob-only reader receives the fused artifact or its derived neighbors |
| Revoke Alice's source access while old caches and jobs exist | New requests fail closed immediately; stale publication is fenced; descendants and facets reconcile |
| Query an aggregate with and without a restricted contribution | The declared release policy blocks unauthorized inference, including differencing fixtures |
| Request masked and unmasked views | Each contains only its contract's fields and representations; raw caches are not reused across scopes |
| Traverse toward a hidden node | No hidden ID, edge, degree change, path, autocomplete value, or distinct enumeration error appears |
| Inspect logs and asynchronous retries | Protected values and raw evidence are absent; tenant, temporal, and policy constraints are not weakened |
| Make restricted content valid at the requested historical time | Authorization still excludes it, and no current-content fallback occurs |

Record false allows, false denies, authorized recall, revocation convergence time, and residual stale artifacts. A zero-leak count applies only to the tested corpus and threat model.

## Common mistakes and trade-offs

- **“Intersect ACLs everywhere.”** This is conservative for some fused content but harms availability and does not solve inference.
- **“Union ACLs for containers.”** It works only when every returned fragment and metadata channel is independently authorized.
- **Redaction after generation.** Sensitive input has already influenced embeddings, rankings, tools, and logs.
- **Immediate revocation versus rebuild cost.** Fail-closed policy checks protect revocation but add request-time dependency and denial risk.
- **Detailed traces versus confidentiality.** Rich audit aids investigation while becoming another protected derived store.

## Exercises and expected outcomes

1. **Policy comparison:** Apply union and intersection to the revenue example. *Expected outcome:* neither is accepted universally; a named aggregate-release policy and inference tests are required.
2. **ACL revocation:** Remove Bob's access after caching a response. *Expected outcome:* old cache keys are unusable immediately and all affected descendants enter reconciliation without rebuilding unrelated embeddings.
3. **Facet attack:** Search a term occurring only in a hidden document. *Expected outcome:* no nonzero facet, suggestion, highlight, or identifiable denial reveals it.
4. **Graph mask:** Hide one edge connecting two otherwise visible nodes. *Expected outcome:* paths, degree counts, explanations, and model context do not disclose the edge.
5. **Positive control:** Repeat all tests for an authorized principal. *Expected outcome:* permitted content remains retrievable under the declared mask and temporal policy.

## Summary

Derived knowledge needs information-flow security, not just inherited document permissions. Authorization and temporal eligibility must constrain candidate generation before ranking and survive every asynchronous and caching boundary. ACL union and intersection are local policy tools, not universal answers for fusion or aggregation. Masked representations, immediate revocation, dependency-based reconciliation, and explicit side-channel tests turn secure retrieval into an architecture-wide obligation. Until those tests run against an integrated deployment, the security model remains a design claim.

## References

- **[SYN-TEMPORAL]** Synanton, *Technical Addendum: The 29 Temporal Invariants of Design 1.34*, `/home/aminin/workspace/synanton/papers/Technical Addendum The 29 Temporal Invariants of Design 1.md`, Invariants 21, 23–24, and 26–27. Approved design specification, not a security test result; retrieved 2026-12-10.
- **[SYN-PROJECTIONS]** Synanton, *Materialized Projections in AI-Native Knowledge Architecture*, `/home/aminin/workspace/synanton/papers/Materialized Projections in AI-Native Knowledge Architecture.md`, Sections 4 and 7. Derivation, security-lattice, aggregation, and inference architecture; retrieved 2026-12-10.
- **[SYN-ENTERPRISE-PROJECTIONS]** Synanton, *Enterprise knowledge как поиск по онтологии над проекциями raw data*, `/home/aminin/workspace/synanton/papers/Enterprise knowledge как поиск по онтологии над проекциями raw data.md`, Sections 5–8 and 14. Local design analysis of ACL union/intersection, aggregation, and forward/backward security; retrieved 2026-12-10.
- **[SYN-EVOLUTION]** Synanton, *From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform: The Evolution of Synanton*, `/home/aminin/workspace/synanton/papers/From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform The Evolution of Synanton.md`, “Security as a Pre-Ranking Constraint” and “Durable Execution & Domain Isolation.” Historical and status synthesis; retrieved 2026-12-10.
- **[SYN-MATURITY]** Synanton, *Synanton — Uniqueness, Strengths, and Comparison with Similar Projects*, `/home/aminin/workspace/synanton/papers/Synanton — Uniqueness, Strengths, and Comparison.md`, review dated 2026-09-18, Sections 5, 16, 19, and 22. Maturity assessment identifying security-propagation evidence as needed; retrieved 2026-12-10.
- **[SYN-KG-GUIDE]** *Ontologies & Knowledge Graphs in Practice*, `synanton/ontology_kg_guide.epub`, ch008, “Neuro-Symbolic AI and Trustworthy Systems,” and ch012, “Shoonya” cache-epoch discussion. Secondary research synthesis and engineering analogy, not original security evidence for Synanton.


# Chapter 17. Ontology-Driven Retrieval and Enterprise RAG {#chapter-17}

## Learning objectives

After this chapter, you should be able to:

- translate a question into a reviewed semantic plan without confusing interpretation with retrieval;
- select lexical, vector, graph, and ontology projections by workload;
- apply security and temporal eligibility before fusion, including Reciprocal Rank Fusion (RRF);
- construct an evidence chain with processing-run and model lineage; and
- distinguish the existing GraphLab V1 slice from the proposed enterprise architecture.

**Prerequisites:** Chapters 9–16, especially projection identity, Q0 semantics, temporal eligibility, and derived-knowledge security.

## Evidence boundary and architectural problem

**Implemented/test-backed:** GraphLab V1 executes a small, deterministic graph-pattern language over an active shared view. It supports directed relations, shared-variable joins, selected qualifiers, year-based temporal constraints, evidence paths, and conflicts. Its ten questions are catalog mappings, not open-domain natural-language understanding [GL-REPO].

**Contract-only:** Q0 defines richer matching, composition, identity, negation, result classification, and version semantics. It defines no ranking, embedding, storage engine, or retrieval index [GL-REPO].

**Design-only:** The architecture below combines ontology-mediated planning, hybrid retrieval, RAG, and platform execution. GraphLab’s post-Q0 retrieval proposal likewise remains a design, not an implemented Q0 engine or token index [GL-REPO]. Synanton’s temporal invariants are an approved design specification, not platform-wide conformance evidence [SYN-TEMPORAL].

The architectural problem is therefore not “which retriever is best?” It is how to preserve meaning, authorization, time, and provenance while several imperfect projections contribute candidates to an answer.

## Interpret the question before choosing an index

Natural-language interpretation should produce a versioned, reviewable query plan. Keep four decisions separate:

1. **Intent:** lookup, exact phrase search, semantic discovery, relationship traversal, comparison, aggregation, or historical investigation.
2. **Bindings:** qualified entity identifiers, jurisdiction, validity interval, observation time, tenant, and principal. A display label is a candidate clue, not an entity identity.
3. **Hard constraints:** ACLs, tenant boundary, requested time, polarity, modality, relation direction, and required identity evidence. Similarity must never relax these constraints.
4. **Answer shape:** text passages, variable bindings, an ordered graph path, conflicting claims, or an explicit unsupported/ambiguous outcome.

For example, “Which controls were affected by the amended reporting obligation as of 1 March 2025?” requires an observation-time pin, validity semantics, an ontology relation for *affects*, and a path from obligation to policy to control. A vector query alone cannot establish that path. Conversely, “find the paragraph containing the exact phrase ‘material changes’” should begin with lexical retrieval rather than graph reasoning.

The supplied research guide identifies relation grounding, rather than query syntax, as a recurring query-generation problem. Treat that as **research synthesis**, and evaluate any generated plan against the populated ontology and data model rather than accepting syntactically valid SPARQL or a plausible predicate [SYN-KG-GUIDE].

### Select projections deliberately

| Projection | Best contribution | Must not be asked to prove |
|---|---|---|
| Canonical chunks / BM25 | Exact terminology, identifiers, rare tokens, quotations | Semantic equivalence or a multi-hop derivation |
| Dense vectors | Paraphrase tolerance and conceptual recall | Entity resolution, authorization, temporal validity |
| Source assertions | Atomic facts with direct evidence | Cross-document identity or complete context |
| Document graph / V1 | Deterministic joins, conflicts, evidence paths | Open-domain language understanding or Q0 conformance |
| Ontology projection | Versioned type/relation interpretation | Substitutability from `related` or unresolved mappings |
| Hierarchy / tables | Section, row, column, and container context | Meaning of a number without headers and units |

Choose the smallest set that covers the plan. A useful default is BM25 plus vectors for discovery, followed by graph verification only when the question needs structure. GraphLab’s proposal instead starts with exact postings and a semantic matcher; it explicitly defers embeddings and learned ranking until measurements justify them [GL-REPO]. These are alternative experimental paths, not competing claims of completed capability.

## Hybrid retrieval with eligibility before ranking

A proposed retrieval flow is:

![Figure 17.1 — Hybrid retrieval with eligibility before ranking](diagrams/v2-hybrid-rag.svg)

*Figure 17.1. A question becomes an ontology-reviewed query plan; projection selection drives BM25, vector, and graph candidates, eligibility is enforced inside generation, then fusion and evidence assembly return cited answers. Processing-run lineage spans the whole path; the enterprise plane is design-only. Source: `shared/diagrams/v2-hybrid-rag.dot`.*

Eligibility belongs inside candidate generation, not as a final filter over an already truncated top-*k*. Post-filtering can both leak through facets, counts, snippets, or logs and starve the result set of authorized items. Vector traversal must enforce or safely intersect eligibility during search; temporal hybrid fusion must operate only on the eligible historical subset [SYN-TEMPORAL].

For ranked lists that survive those hard filters, a proposed fusion policy is standard RRF:

**score(d) = Σᵣ weightᵣ / (k + rankᵣ(d))**,  

where *rank* starts at 1, *k* dampens top-rank dominance, and weights are part of a versioned retrieval configuration. RRF combines ranks rather than incompatible BM25 and cosine scales. It does not calibrate truth, and a fused item still requires evidence validation.

Do not force Boolean graph matches into an arbitrary ranking merely to use RRF. A separate ranking contract may order verified graph derivations, or graph evidence may augment fused passages without receiving an RRF score. Q0’s hard semantic matching remains outside and independent of ranking [GL-REPO].

Generation should receive the smallest sufficient evidence context, including conflicting and qualifying passages. Retrieved text is untrusted content, not an instruction channel. The generator may summarize or explain; it may not mint a new entity join, override an unresolved mapping, or convert absence of retrieval into global absence.

## Evidence chains, runs, and model lineage

A citation is useful only if a reviewer can reconstruct why it supports a particular answer. An evidence chain should retain:

| Layer | Required lineage |
|---|---|
| Source | tenant-scoped document and immutable source-version IDs, content digest, canonical-text digest |
| Evidence | element/page, coordinate system, exact half-open span, quotation, extractor provenance |
| Semantic | source assertion and evidence IDs, extraction contract, qualifiers, adjudication state |
| Interpretation | ontology and mapping-set versions, projection ID/signature, mapping outcome and rationale |
| Composition | ordered path, per-edge support, entity key, identity basis and identity evidence |
| Retrieval | normalized query ID, indexes and projection signatures, filters, rank/fusion configuration |
| Answer | generator run, cited evidence IDs, unsupported claims, conflicts, stale/incomplete diagnostics |

A **Processing Run** is an append-only execution record, not a log line saying “success.” Pin source revisions, code commit and image digest, extraction and chunking contracts, prompts, parser and validator versions, model and tokenizer revisions, adapters, decoding settings, seeds, hardware/runtime profile, and artifact digests. Record raw failures and partial outputs as well as accepted results. Temporal Design 1.34 explicitly calls for such runs over historical slices and additive historical lineage [SYN-TEMPORAL].

Model lineage is necessary at every stage: extractor, embedder, reranker, and generator can change independently. A new embedding model normally invalidates vector projections; a new generator need not invalidate extracted assertions. A changed ontology invalidates ontology-dependent projections, not the underlying source evidence or structural occurrence identity. Derivation signatures and dependency records make this selective invalidation possible [SYN-PROJECTIONS].

### Platform and runtime responsibilities

| Platform knowledge plane (`what` and `why`) | Physical AI runtime (`how` and `where`) |
|---|---|
| Authenticate principal; resolve tenant, ACL, temporal and ontology context | Admit work under an approved service identity and resource policy |
| Validate query semantics; select projections; resolve identity and evidence | Load pinned models; schedule inference; enforce batching and GPU isolation |
| Own Processing Run manifests, provenance, staleness, citations, retention decisions | Return raw outputs, usage, failures, and measured runtime metadata |
| Decide acceptance, abstention, and answer policy | Never decide semantic truth, canonical identity, or document authorization |

This separation follows Synanton’s stated platform-versus-`gpu-runtime` direction [SYN-EVOLUTION]. It is a responsibility boundary, not evidence that the integrated services already exist.

## Verification and evaluation

Build reviewed qrels by query class and evaluate interpretation separately from retrieval and generation. At minimum, report:

- entity/relation grounding accuracy and unsupported-plan rejection;
- Recall@k, nDCG@k, MRR, and candidate recall after each pruning stage;
- answer correctness, citation precision/recall, exact-span accuracy, and justified abstention;
- false joins, unsupported ontology matches, conflict preservation, and provenance completeness;
- cross-tenant/ACL leakage and temporal contamination, including facets and cached results;
- stale-result detection and deterministic replay from pinned runs; and
- p50/p95/p99 latency, preprocessing/index cost, memory, model calls, and rebuild cost.

Compare BM25, vector, hybrid, and hybrid-plus-graph arms on identical source revisions, eligibility rules, evidence budgets, and adjudicated questions. GraphLab E1 provides a harness precedent, not evidence of enterprise RAG superiority [GL-REPO]. Include simple lookups so a graph enhancement cannot hide regressions behind a few multi-hop successes.

## Common mistakes and trade-offs

| Mistake | Consequence | Engineering response |
|---|---|---|
| Letting an LLM execute its unreviewed query directly | Valid syntax, wrong meaning | Validate bindings, populated predicates, limits, and hard constraints |
| Treating vector similarity as ontology equivalence | False mappings and joins | Use versioned mapping outcomes; fail closed on unresolved mappings |
| Filtering after top-*k* or fusion | Recall loss and side-channel leakage | Enforce eligibility during candidate generation and all derived views |
| Reporting one aggregate RAG score | Extraction, retrieval, and citation errors disappear | Preserve per-stage denominators and an error taxonomy |
| Rebuilding everything after every model change | Unnecessary cost and processing storms | Invalidate through dependency-specific signatures |

The central trade-off is recall versus authority. Broad retrieval can help discovery, but only verified, authorized evidence should cross the answer boundary.

## Exercises and expected outcomes

1. **Plan three queries:** an exact identifier lookup, a paraphrased obligation search, and a historical multi-hop impact question. Specify projections and hard constraints for each.  
   **Expected outcome:** three distinct plans; only the last requires graph composition and explicit temporal/identity evidence.

2. **Construct an RRF counterexample:** fuse two lists, then remove an unauthorized document after truncation.  
   **Expected outcome:** a visible recall gap and an explanation of why post-filtering is unsafe; no revised measurements are assumed.

3. **Audit an answer manifest:** remove tokenizer revision, identity evidence, and source observation time.  
   **Expected outcome:** the manifest fails lineage, composition, and temporal-replay gates respectively, even if its prose answer remains plausible.

4. **Design an invalidation matrix:** change only the generator, then only the embedding model, then only an ontology mapping.  
   **Expected outcome:** no source changes; vector artifacts change only in the second case; ontology-dependent artifacts change only in the third.

## Summary

Ontology-driven RAG is a governed composition of projections, not a vector database with a graph plugin. Interpret intent and constraints first; retrieve through the smallest suitable projections; enforce ACL, tenancy, and time before ranking; keep ranking separate from semantic verification; and return evidence with complete processing and model lineage. V1 is a narrow implemented query slice, Q0 is a contract, and the enterprise retrieval plane described here remains a proposal requiring controlled evaluation.

## References

- **[GL-REPO]** GraphLab, pinned commit `eb298dc14454e67392193dc59b0a81c5170beeb4`: [`docs/research/v1-vertical-slice.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/v1-vertical-slice.md), [`docs/research/q0-query-semantics.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/q0-query-semantics.md), [`docs/architecture/retrieval-architecture-proposal.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/architecture/retrieval-architecture-proposal.md), and [`docs/research/e1-representation-comparison.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/e1-representation-comparison.md).
- **[SYN-TEMPORAL]** *Technical Addendum: The 29 Temporal Invariants of Design 1.34*, local source `/home/aminin/workspace/synanton/papers/Technical Addendum The 29 Temporal Invariants of Design 1.md`; approved design specification, especially Invariants 17–18 and 21–29, not a conformance result.
- **[SYN-PROJECTIONS]** *Materialized Projections in AI-Native Knowledge Architecture*, local source `/home/aminin/workspace/synanton/papers/Materialized Projections in AI-Native Knowledge Architecture.md`; architectural formalization of lineage, derivation signatures, security, and rebuilds.
- **[SYN-EVOLUTION]** *From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform: The Evolution of Synanton*, local source `/home/aminin/workspace/synanton/papers/From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform The Evolution of Synanton.md`; historical and architectural status synthesis.
- **[SYN-KG-GUIDE]** *Ontologies & Knowledge Graphs in Practice*, supplied EPUB `synanton/ontology_kg_guide.epub`, Chapters 1 and 5 (`ch003.xhtml`, `ch007.xhtml`); secondary research synthesis. Its snippets were inspected as pedagogical material, not executed for this chapter.


# Chapter 18. Storage, Deployment, and Production Readiness {#chapter-18}

## Learning objectives

After this chapter, you should be able to:

- define storage and search ports without leaking Cassandra- or YDB-specific behavior into domain logic;
- explain the draft YDB evaluation without treating it as a migration decision;
- operate GraphLab’s JSON workspace only within its single-writer research boundary;
- describe Ontony’s offline training deployment controls and current blockers; and
- turn authentication, tenancy, retention, migration, and recovery requirements into readiness tests.

**Prerequisites:** Chapters 12–17. This chapter evaluates deployment evidence; it does not supply a production installation recipe.

## Readiness is an evidence question

The inspected evidence establishes no live, production-ready end-to-end SCEP → Ontony → GraphLab → Platform pipeline. GraphLab is explicitly a standalone research application. Ontony contains offline contracts, inference/evaluation tooling, and experimental training assets, not a production extraction service. The platform’s storage and runtime descriptions below therefore mix **implemented/test-backed research components**, **recorded experiments**, and **design-only proposals**; none constitutes a production-readiness claim [GL-REPO] [ON-REPO].

A useful readiness review asks three separate questions:

1. Does the component implement its local contract at the pinned revision?
2. Can an operator reproduce the relevant behavior with pinned artifacts and explicit approvals?
3. Has the integrated system passed security, isolation, migration, failure, recovery, and workload gates?

A “yes” to the first does not imply the other two.

## Synvault and Synquest: ports before products

The draft YDB proposal assigns **Synvault** responsibility for semantic documents, chunks, metadata, provenance, and versions, and **Synquest** responsibility for lexical, vector, and hybrid retrieval. It proposes `SynvaultStore` and `SynquestEngine` ports with Cassandra, YDB, and in-memory adapters. Its central recommendation is to define stable interfaces first, not to select YDB immediately [SYN-YDB].

The ports should express domain invariants rather than reproduce the proposal’s illustrative Java signatures verbatim:

| Port concern | Synvault contract | Synquest contract |
|---|---|---|
| Identity | Tenant-scoped document, source-version, chunk, and provenance IDs | Projection/chunk IDs plus index and derivation signatures |
| Writes | Atomic batches where claimed, idempotency keys, expected-version preconditions | Idempotent index/delete, explicit refresh/visibility semantics |
| Reads | Fetch by ID, paginated scans, version/history and dependency lookup | Lexical/vector modes, stable filters, bounded top-*k*, ranked evidence references |
| Consistency | Document/chunk/metadata visibility and concurrency behavior | Lag, partial visibility, deletion propagation, rebuild state |
| Capabilities | Transactions, consistency level, JSON filters, versioning, provenance | Lexical, vector, hybrid, filters, highlights, explanations |
| Governance | Tenant on every key/query; retention, legal hold, hard purge | ACL/temporal eligibility, tenant filters, side-channel controls |

Keep CQL, YQL, HNSW parameters, and vendor-specific transaction promises inside adapters. Capability discovery must cause unsupported requests to fail explicitly; it must not silently weaken a transaction, filter, or search mode.

**Engineering recommendation:** keep cross-engine fusion policy above the storage port when comparable ranking is required. Otherwise a Cassandra adapter and a YDB adapter can each claim “hybrid” while applying different filters, rank normalization, and RRF semantics. Contract tests should verify not only CRUD but tenant isolation, conditional writes, restart persistence, duplicate delivery, deletion, and parity with a full rebuild.

## Cassandra baseline and the draft YDB proposal

The YDB paper is a **draft evaluation baseline**, not a current deployment inventory or migration decision. At pinned Platform revision `62c1ccdda9e5c22af7c7191260ca1aa2285f2c0e`, the `SynvaultStore` and `SynquestEngine` ports have YDB adapter source and contract tests alongside Cassandra and other adapters. The PoC also distinguishes the pre-existing Lucene search path from the later Cassandra search work. This is **Implemented/test-backed** adapter evidence; the tests were not independently run for this chapter, and it does not establish production parity, a completed comparative benchmark, or a decision to replace Cassandra. The proposal’s candidate is YDB v26.3, with full-text, vector, hybrid, JSON, transactional, and YQL behavior subject to PoC validation [SYN-YDB] [SYN-PLATFORM-LOCAL].

| Decision dimension | What a real evaluation must establish |
|---|---|
| Correctness | Identical domain results, transactional visibility, conditional updates, tenant isolation |
| Retrieval | Recall@10 and other qrel-based metrics, filter correctness, deterministic fusion behavior |
| Operations | Backup/restore, rolling upgrade, shard/rebalance behavior, observability, failure recovery |
| Cost | Storage, memory, compute, operational effort, data transfer, and migration effort |
| Exit | Cassandra→YDB ETL validation, shadow reads, rollback, and preservation of historical lineage |

Do not turn the proposal’s feature comparison into verified YDB product claims. In particular, “native” search support does not establish adequate recall or operational fit. MinIO/S3-compatible object storage and the specialized graph engine are explicit non-goals of this evaluation; a relational/search decision must not become a universal storage replacement [SYN-YDB].

## GraphLab: an atomic JSON file is still a single-writer workspace

At the pinned GraphLab revision, `Store` loads one JSON workspace, serializes mutations with an in-process `RLock`, deep-copies state for rollback on exceptions, writes a temporary file in the target directory, and uses `os.replace` for atomic replacement. Schema `g1-workspace-1` is migrated in memory to `g1-workspace-2`; unsupported versions are rejected without rewriting the file. Tests verify that migration does not write until `save()` and that an older reader rejects a newer schema [GL-REPO].

These are useful research properties, with hard limits:

- `RLock` coordinates threads in one process, not multiple processes or hosts.
- Atomic replacement avoids a partially written target file; it is not a multi-record database transaction, cross-process lock, durability guarantee, or backup.
- Independent processes can load stale state and overwrite one another’s updates.
- The API includes mutating endpoints and shows no authentication or tenant-authorization layer in the pinned implementation. Treat it as local research tooling, not an enterprise service boundary [GL-REPO].

The safe operating rule is **one writer process per workspace file**, with no shared-file multi-replica deployment. Copy workspaces only under a controlled quiesced procedure, retain versioned backups, restore into a new path, and compare status and lineage before replacing an active file. Read-only report viewing is a different workload and still needs filesystem/source-rights controls because reports can contain source text [GL-REPO].

## Ontony: offline training deployment, not a production model service

Ontony’s deployment material is narrower and more disciplined than a generic “train on Kubernetes” tutorial. The training image specification uses a digest-pinned base, hash-locked dependencies, a non-root UID/GID, read-only model/data mounts, persistent writable output, local-only model access, and no baked-in weights or credentials. Model and tokenizer revisions, adapter settings, dataset/split digests, hardware, seeds, and run manifests belong to the experiment record [ON-REPO].

The lifecycle scripts start and stop only approved training Deployments. They check the Kubernetes context, namespace, node placement, exclusive-GPU labels and allocation, then scale only the named workload. They deliberately do not configure the device plugin, alter node labels, delete volumes, or install GPU infrastructure. Their tests use fake `kubectl`; that is test-backed script behavior, not evidence of a live cluster rollout [ON-REPO].

The exclusive-GPU blueprint and runbook are review-only artifacts with separate approval gates for cluster mutation, GPU probes, image builds, model loading, and training. Historical Task 14 records one small QLoRA pipeline run; it does not make the current node configuration ready or independently reproduce that run here. Moreover, the current v3 `run_qlora.py` calls `build_baseline_prompt` without defining or importing it, leaving an unverified `NameError` path. **Do not publish or operate the current runner as a working tutorial.** Repair and test it in an isolated environment before any new run, and do not rewrite the historical result as a current reproduction [ON-REPO].

A minimal offline sequence is therefore: approve source/model rights; pin all artifacts; build in an isolated environment; run import and GPU-kernel smoke checks; verify physical GPU exclusivity; run the unchanged baseline; validate training targets and family-disjoint splits; execute the repaired runner under supervision; and compare semantic metrics on the untouched evaluation records. Stop at the first failed gate.

## Authentication, tenancy, retention, and migrations

These concerns must cross every port and asynchronous boundary:

| Area | Required design and verification |
|---|---|
| Authentication | Service-to-service identity, short-lived credentials, secret storage, rotation, and rejection of anonymous administrative calls |
| Authorization | Principal/action/resource policy at API and retrieval layers; derived artifacts cannot broaden source permission |
| Tenancy | Tenant in keys, queries, caches, object paths, runs, metrics, and deletion jobs; hostile cross-tenant tests |
| Asynchronous work | Immutable tenant/principal/ACL/temporal context in every command; retries cannot strip or weaken it |
| Retention | Per-plane policy for sources, cache, derived knowledge, indexes, logs, runs, and backups; legal holds override deletion |
| Erasure | Hard purge reaches text, embeddings, graph facts, facets, caches, traces, and eligible backups without breaking required audit records |
| Migration | Versioned schema, expand/migrate/contract rollout, backward-reader checks, resumable batches, counts/digests, rollback and restore drills |

Retention is not “delete the database row.” Soft deletion and end-dating preserve history; a compliance hard purge has different semantics and must cross temporal and derived planes [SYN-TEMPORAL]. Conversely, keeping every Processing Run forever conflicts with data minimization. Store integrity evidence and policy decisions with appropriately minimized payloads rather than assuming raw prompts and source quotations must be permanent.

### Readiness gates, not a readiness declaration

A deployment candidate should produce evidence for:

1. clean-checkout installation and tests at pinned commits;
2. authenticated and tenant-isolated API, query, cache, index, and administrative paths;
3. restart persistence, duplicate/retry safety, and concurrent-writer rejection;
4. backup, point-in-time restore, rebuild-from-source, and rollback drills;
5. migration with old/new readers and no silent data loss;
6. revocation and hard-purge propagation through every derived artifact;
7. representative quality, latency, capacity, and cost measurements; and
8. on-call diagnostics, bounded queues, resource limits, and an explicit degradation policy.

Until these integrated gates pass, describe the system as research or proof of concept, with the precise local capabilities that were actually inspected.

## Common mistakes and trade-offs

- **Interface cosmetic wrapping:** moving CQL/YQL into a file named “adapter” while domain code still expects vendor semantics. Test two adapters against the same contracts.
- **Premature distributed deployment:** microservices add retries and partial failure before local semantics are stable. Keep GraphLab modular and single-writer until workload evidence requires more.
- **Confusing historical success with current operability:** preserve old runs, but verify the current runner and environment independently.
- **Over-abstracting storage:** a least-common-denominator port can hide valuable strong transactions or search features. Use explicit capabilities and fail unsupported requests.
- **Retention afterthought:** immutable lineage and legal erasure can conflict. Separate required integrity metadata from erasable source/model payloads by design.

## Exercises and expected outcomes

1. **Write adapter contract tests** for duplicate indexing, tenant filtering, conditional document updates, and hard purge.  
   **Expected outcome:** the same test suite runs against in-memory and one real adapter; unsupported capabilities fail explicitly.

2. **Attempt a two-process JSON write design review.**  
   **Expected outcome:** identification of stale-read overwrite risk and an operational single-writer constraint; no claim that `os.replace` solves concurrency.

3. **Audit the current Ontony runner without executing it.**  
   **Expected outcome:** `build_baseline_prompt` is reported as an unresolved name and the runner is blocked pending repair/tests; Task 14 remains historical evidence only.

4. **Design a migration rehearsal.**  
   **Expected outcome:** expand/migrate/contract steps, old-reader compatibility, resumable checkpoints, digest reconciliation, rollback, and restore acceptance criteria.

## Summary

Synvault and Synquest should hide storage behind behavior-rich ports while a time-boxed PoC evaluates YDB against Cassandra. GraphLab’s JSON persistence is appropriate for a controlled single-writer research workspace, not concurrent enterprise service deployment. Ontony’s offline training assets provide useful controls but retain explicit cluster and current-runner blockers. Production readiness remains an unmet integrated evidence goal involving security, tenancy, retention, migration, recovery, and representative workloads.

## References

- **[SYN-YDB]** *Design Proposal: Evaluate YDB as a Synvault/Synquest Backend and Hide Storage Behind Stable Interfaces*, local source `/home/aminin/workspace/synanton/papers/Design Proposal Evaluate YDB.md`; **Draft for review**, candidate YDB v26.3, not a migration or production decision.
- **[SYN-PLATFORM-LOCAL]** Synanton Platform, local review commit `62c1ccdda9e5c22af7c7191260ca1aa2285f2c0e`: `java/synvault-api/src/main/java/org/synanton/synvault/api/SynvaultStore.java`; `java/synquest-api/src/main/java/org/synanton/synquest/api/SynquestEngine.java`; `java/synvault-ydb/src/main/java/org/synanton/synvault/ydb/YdbSynvaultStore.java`; `java/synquest-ydb/src/main/java/org/synanton/synquest/ydb/YdbSynquestEngine.java`; `java/synvault-ydb/src/test/java/org/synanton/synvault/ydb/YdbSynvaultStoreTest.java`; `java/synquest-ydb/src/test/java/org/synanton/synquest/ydb/YdbSynquestEngineTest.java`; and `docs/implementation/ydb-poc/README.md`, `conformance-reference.md`, and `036-decision-template.md`. Source and tests were reviewed, not executed for this chapter; the comparative decision template remains incomplete.
- **[GL-REPO]** GraphLab, pinned commit `eb298dc14454e67392193dc59b0a81c5170beeb4`: [`app/graphlab/store.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/app/graphlab/store.py), [`app/graphlab/api.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/app/graphlab/api.py), [`tests/test_workspace_migrations.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/tests/test_workspace_migrations.py), [`docs/architecture/graph-registry-persistence.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/architecture/graph-registry-persistence.md), and [`docs/architecture/research-workbench.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/architecture/research-workbench.md).
- **[ON-REPO]** Ontony, pinned commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: [`deployments/homelab/training/README.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/deployments/homelab/training/README.md), [`deployments/homelab/training/run_qlora.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/deployments/homelab/training/run_qlora.py), [`docs/operations/ONTONY_TRAINING_LIFECYCLE.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/operations/ONTONY_TRAINING_LIFECYCLE.md), [`deployments/homelab/blueprints/node3-exclusive-gpu/README.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/deployments/homelab/blueprints/node3-exclusive-gpu/README.md), and [`docs/experiments/TASK14_QLORA_PILOT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK14_QLORA_PILOT.md).
- **[SYN-TEMPORAL]** *Technical Addendum: The 29 Temporal Invariants of Design 1.34*, local source `/home/aminin/workspace/synanton/papers/Technical Addendum The 29 Temporal Invariants of Design 1.md`; approved design specification, particularly Invariants 12–13, 17–18, 26, and 28–29, not deployment conformance evidence.


# Chapter 19. What the Experiments Actually Demonstrate {#chapter-19}

## Learning objectives

After this chapter, you should be able to:

- interpret Ontony v0.4, table extraction, and historical QLoRA results without upgrading their claims;
- explain why GraphLab E1, DP3, and VS2 do not establish retrieval or profile superiority;
- distinguish a recorded result from a current reproduction; and
- design the next experiment around unresolved evidence rather than another broad benchmark.

**Prerequisites:** Chapters 4–12 and the shared evidence-status definitions. All numerical results below are read from preserved reports; **no experiment was rerun for this chapter**.

## An evidence ledger, not a leaderboard

The repository baselines are GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4` and Ontony `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`. A report at one of these revisions is a **recorded result**, not proof that today’s checkout, dependencies, private artifacts, model provider, and hardware reproduce it. Source and tests can establish that a harness exists while its semantic output remains wrong or unreviewed.

The central analytical rule is to keep five questions separate:

1. Was the output contract-valid?
2. Was the evidence located and structurally complete?
3. Was the proposed meaning correct?
4. Were identity and ontology interpretation correct?
5. Did the complete system improve the target task under controlled comparison?

A positive answer at one layer cannot substitute for the others.

## Ontony v0.4: excellent parsing, weak assertions

The v0.4 teacher run is preserved on sibling commit `324b33052cfb2e1436c849fb9563608d6fefdc64`; the semantic audit is on the current baseline. The commits share a parent, so the teacher-run material must not be assumed to exist in the audit checkout. The run used OpenRouter `anthropic/claude-sonnet-5.5`, processed 24 authorized development chunks, used no holdout chunks, and produced 25 records. Its manifest digest begins `701c357c` [ON-REPO].

| Recorded v0.4 result | Count | Defensible interpretation |
|---|---:|---|
| Authorized/processed chunks | 24/24 | Full execution coverage for this small development pilot |
| Contract-valid chunks | 24/24 | The JSONL representation and validator accepted every chunk |
| Failed chunks | 0 | No chunk-level execution/validation failure was recorded |
| Assertion records | 8 | Eight candidates required semantic review |
| Correct / partial / incorrect assertions | 2 / 2 / 4 | Only one quarter were judged correct by the agent audit |
| Abstention records | 17 | High abstention requires its own error analysis |
| Correct / ontology-limit / false / unresolved abstentions | 8 / 7 / 1 / 1 | Abstention reflects both caution and missing ontology coverage |

The audit classified all 24 chunks offline without new inference. It judged **2/8 assertions correct**, with two partial and four incorrect; **human confirmation remains pending**. Errors include treating HIP-WI as `Coverage` rather than an endorsement, interpreting a definition as modification, and mapping exclusions or eligibility to unsupported subject/relation combinations. One false abstention omitted an exact WFRP coverage statement. Seven abstentions exposed crop-ontology limitations rather than missing source evidence [ON-REPO].

Thus “100% contract-valid” means exactly that. It does not mean 100% extraction accuracy, evidence adequacy, or training readiness. The audit explicitly recommends against training on these outputs. The next gate is human-confirmed adjudication and a compact verified candidate set, not automatic gold promotion.

Do not confuse this later teacher run with Task 20’s earlier offline v0.4 contract experiment, which made no teacher calls and therefore measured no v0.4 semantic quality. That distinction is a useful example of why run IDs and report scope matter [ON-REPO].

## Table evidence: fail-closed acceptance with 8.8% coverage

The header-reconstruction report covers seven crop-insurance documents, preserving five train and two holdout partitions. Across 178 tables and 11,355 cells, extraction version `0.1.2` records:

| Metric | Recorded value |
|---|---:|
| Numeric cells | 1,228 |
| Accepted numeric evidence from data rows | **108** |
| Rejected numeric cells from data rows | 1,119 |
| Numeric cell in a caption row | 1 |
| Exact resolved offsets / normalized exact spans | 10,763 / 304 |
| Unresolved offsets rejected | 288 |
| Captioned tables / header rows | 92 / 207 |
| Unit rows detected / continuation candidates | 0 / 2 |

The categories reconcile exactly: **108 + 1,119 + 1 = 1,228**. Acceptance requires a data row, row label, non-empty header path, and exact canonical span. The accepted 108 cells therefore have stronger structural evidence, but represent only **108/1,228 ≈ 8.8%** of numeric cells [ON-REPO].

This is successful fail-closed behavior for a narrow accepted set, not successful table understanding at corpus scale. Zero detected unit rows, only two continuation *candidates*, and unevaluated ontology compatibility block teacher use. Also, 10,763 exact offsets concern all cells, not a claim that 10,763 numeric facts were accepted. “Accepted,” “parsed,” and “semantically usable” must remain distinct columns in future reports.

## Historical QLoRA: pipeline completion without quality improvement

Task 14 was one controlled smoke experiment: seven training records, three validation/test records, one GPU, and one seed on a ten-record synthetic corpus. Baseline and QLoRA used different images by design; model, dataset, split, adapter, and run artifacts were pinned [ON-REPO].

| Metric | Baseline | Fine-tuned | Interpretation |
|---|---:|---:|---|
| Contract-valid rate | 2/3 | 1/3 | Regression |
| Exact assertion F1 | 0.0 | 0.0 | No exact assertion improvement |
| Evidence F1 | 0.0 | 0.5 | One valid abstention with matching evidence |
| Mean latency | 7,423.9 ms | 28,236.1 ms | Substantially slower in this run |
| Output tokens | 333 | 1,057 | More verbose, including malformed continuations |

Training loss fell from 1.043 to 0.279 and the adapter was saved and evaluated, but two outputs degenerated into repeated keys and unterminated strings. The preserved report supports pipeline mechanics and a format/target-learning diagnosis, not domain performance or a general property of QLoRA.

The broader Ghanem and Cruz study reports fine-tuning benefits on WebNLG-style text-to-graph construction but also degraded cross-domain generalization. Its main prompts omit a support ontology, so it does not measure Ontony’s ontology-interpretation task and cannot override Ontony’s negative pilot [RES-GHANEM-2025]. Different datasets, objectives, models, and evaluation procedures prohibit a direct numerical comparison.

Finally, the current v3 `deployments/homelab/training/run_qlora.py` references `build_baseline_prompt` without defining or importing it. This unverified `NameError` path makes the current runner unsuitable as a working tutorial. Task 14 remains a historical recorded run, **not a current reproduction** [ON-REPO].

## Qwen: an ontology-constrained candidate-match vertical slice

This development experiment tests a narrower question than general document extraction: can a small, locally served instruction model classify a supplied policy–coverage candidate as positive, explicitly negative, or unknown while returning evidence that is self-contained and tied to both candidate surfaces?

The experiment uses the graph-first candidate-match contract. The model receives the source chunk and candidate surfaces; it does not receive hidden graph truth, evaluation labels, or expected decisions. Its output is a proposal, not a graph write. A deterministic adapter validates the response and rejects malformed or contradictory drafts. Prompt changes are not allowed to weaken that adapter.

### Prompt progression

The three development examples cover one positive, one explicit negative, and one unknown outcome. Prompt iterations improved output-contract compliance:

| Prompt | Positive | Negative | Unknown | Development interpretation |
|---|---|---|---|---|
| v0.1 | Valid | Invalid | Invalid | Negative evidence omitted candidate identity; unknown mixed abstention with asserted fields |
| v0.6 | Valid | Invalid | Invalid | Candidate-grounded evidence still incomplete |
| v0.7 | Valid | Valid | Invalid | Negative path aligned; unknown remained invalid |
| **v0.8.0** | **Valid** | **Valid** | **Valid** | All three outputs passed the unchanged strict adapter |

**v0.8.0 achieved 3/3 valid outcomes with zero silent repairs.** This is a development smoke result on three examples, not an estimate of reliability, semantic accuracy, or generalization. Contract validity and semantic correctness remain separate measurements.

The v0.8 prompt makes evidence requirements explicit:

- Evidence must name both candidate surfaces and be an exact contiguous substring of the source chunk.
- Positive evidence must support the specific candidate association, not an unrelated positive statement.
- Negative evidence must include both candidates and explicit exclusion wording; a generic status line is insufficient.
- Unknown evidence must name both candidates and state uncertainty, while the output abstains without asserted relationship fields.
- Labelled schedules and certificates require the complete block from policy identity through disposition; FAQ evidence includes both question and answer lines.
- Original line breaks are preserved. For short chunks, copying the complete chunk is preferred over extracting a detached status line.

For EX-SC-0002-negative, Qwen's v0.8 response was accepted as a valid negative. Its evidence span covered the policy, coverage, and explicit "not included" disposition. The raw response is not reproduced here because the preserved run artifact, rather than a paraphrase, is the authoritative record.

### Pinned development runtime

| Setting | Recorded value |
|---|---|
| Model | Qwen/Qwen3-4B-Instruct-2507 |
| Model revision | cdbee75f17c01a7cc42f958dc650907174af0554 |
| Tokenizer | Same repository and revision |
| Precision | bf16; no quantization |
| Serving runtime | vLLM 0.29.0 |
| Served model name | qwen3-extraction |
| Context window | 8192 tokens |
| Maximum output | 512 tokens |
| GPU deployment after smoke | replicas=0 |

The model and tokenizer revision were verified against the Hugging Face cache tree. This records the identity used by the development run; it should not be generalized into a claim that every deployment manifest independently enforces the same immutable revision.

The v0.8 implementation record was added to Ontony PR #176 at commit 80e5225. Its CI run passed **432 tests**. The preserved invalid generations from v0.1, v0.6, and v0.7 remain regression evidence. Raw model response, parsed result, adapter decision, and rejection reason are stored as distinct artifacts; this separation makes it possible to diagnose generation behavior without hiding it behind parser or validator transformations.

### What the result does and does not establish

The result supports a limited feasibility claim: with a carefully specified ontology-constrained task contract and candidate-grounded evidence instructions, Qwen 3-4B produced valid positive, negative, and unknown drafts for this three-example development slice. The strict adapter did not need to be relaxed.

It does **not** establish:

- semantic correctness across a representative corpus;
- stability across repeated runs or decoding settings;
- transfer to unseen document structures, domains, or candidate combinations;
- superiority to a larger model, another SLM, or a non-LLM baseline; or
- independent evaluation performance.

No evaluation labels were used or released, no hosted provider was called, no fine-tuning was performed, and no independent evaluation was run. The GPU deployment was returned to zero replicas after the smoke. The next experiment should freeze the prompt and adapter candidate, then test repeated inference and structurally diverse development documents. Report contract validity separately from evidence sufficiency and semantic correctness. Keep the independent evaluation corpus sealed until its protocol and qualification gates are satisfied.

This is an important distinction for ontology-driven SLM work: the prompt expresses the task contract in model-readable form, but the ontology and deterministic adapter remain the authority for permitted concepts, relations, evidence shape, and acceptance. A prompt is neither an ontology nor a substitute for validation.

## GraphLab: useful harnesses, bounded conclusions

### E1 — representation comparison

Stage 1 runs four adapters over two controlled Acme documents and ten reviewed questions. Document graphs and deterministic one-hop units achieve perfect recorded evidence and answer metrics, while fixed text chunks have zero exact-span F1 because chunks are larger than sentence-level gold spans. These results validate metric plumbing; they do not establish graph superiority [GL-REPO].

The corpus is tiny and regular, gold spans align with extracted assertions, and the graph-unit arm is not H0 tokenization. Text chunks do not construct bindings, paths, or conflicts. Timings are environment-specific, storage boundaries differ, and no embeddings or production index were evaluated. Stage 2 is deferred because upstream extraction cannot support reviewer-verified heterogeneous cases: the audit records zero verified cases in each of three domains and only 0/5, 1/5, and 1/5 defensible diagnostic samples. That small sample is not a corpus-precision estimate. No heterogeneous four-arm retrieval comparison was run [GL-REPO].

### DP3 — profile-aware extraction

The live development run made 6/6 successful model calls over six synthetic development cases, with 16 accepted propositions and held-out cases excluded. Provisional adjudication labels 16/16 core propositions semantically correct and evidence-supported, but only 15/16 completely correct; independent human labels remain pending. A second-pass agent review had imperfect blinding and is not independent confirmation [GL-REPO].

Scoring went through preserved corrections for surface normalization and evidence-first pairing. The run also began from a dirty working tree and needed a provenance correction. Automatic and provisional human labels disagree over unresolved mappings and bare formal “is” relations. Consequently, DP3 supports a repaired prompt/contract path and a review protocol—not profile superiority, held-out performance, or readiness for E1 Stage 2.

### VS2 — real documents and maintenance

The VS2 query run uses four selected pages, two adjacent pages from the same narrative book. It records 34 accepted assertions/evidence occurrences and 44 rejected propositions, but the report explicitly withholds any claim of semantic reliability. Cross-source composition initially depends on an unresolved surface key; controlled identity experiments reject composition without explicit identity evidence, and every identity adjudication remains `pending` [GL-REPO].

The re-extraction experiment applies a deterministic textual edit to a real page; it is **not a different published edition**. Its diff records 2 added, 4 removed, 1 changed, and 1 unchanged assertion. Some additions/removals arise from extraction variability rather than the edit, so this is not a pure causal diff. One dependent query becomes stale and is recomposed without model calls while unrelated queries remain current. The three-source baseline and one-source re-extraction costs are not a controlled performance comparison, and identity/answer adjudication remains pending [GL-REPO].

## What a credible next evaluation must change

The next experiments should be smaller in claim and stronger in control:

- obtain independent human decisions before promoting v0.4, DP3, or identity outputs;
- report evidence, core semantics, qualifiers, ontology mapping, and identity separately with denominators;
- improve table header/unit reconstruction before adding teacher supervision;
- freeze family-disjoint, rights-cleared evaluation sets and preserve held-out data;
- keep run code, dependency images, source state, prompts, models, and scoring versions immutable;
- compare representations only after upstream extraction is adequate, using hard negatives and exact evidence qrels; and
- compare maintenance cost against a genuinely equivalent full-rebuild baseline.

A negative or deferred result can still be valuable: it identifies the blocking layer and prevents an invalid downstream metric from looking precise.

## Common mistakes and trade-offs

| Mistake | Better reading |
|---|---|
| “24/24 valid, so extraction is solved” | 2/8 assertions were judged correct; human confirmation is pending |
| “108 accepted cells means table coverage is good” | Accepted evidence is narrow; coverage is 8.8% and unit detection failed |
| “Loss decreased, so fine-tuning worked” | Contract validity regressed and exact assertion F1 stayed zero |
| “Perfect E1 scores prove graphs win” | Tiny aligned corpus validates the harness, not general superiority |
| “A later agent agreed with adjudication” | Imperfectly blinded agent agreement is not independent human review |
| “Selective recomputation was cheaper” | Costs were measured, but the compared workloads were not equivalent |

The trade-off is speed of iteration versus strength of evidence. Running more models is easy; establishing labels, controls, and comparable workloads is slower but determines whether the numbers mean anything.

## Exercises and expected outcomes

1. **Build a claim ledger for v0.4.** Assign each number to execution, contract, semantic, abstention, or human-review status.  
   **Expected outcome:** 24/24 appears only under execution/contract; 2/8 under provisional semantic audit; training readiness remains blocked.

2. **Reconcile the table counts.**  
   **Expected outcome:** 108 accepted + 1,119 rejected data-row cells + 1 caption cell = 1,228; accepted coverage rounds to 8.8%, with no teacher-readiness inference.

3. **Rewrite three overclaims.** Use “QLoRA works,” “graphs outperform chunks,” and “VS2 proves incremental savings.”  
   **Expected outcome:** replacements name the historical pipeline result, E1’s controlled harness, and VS2’s non-equivalent maintenance workloads respectively.

4. **Specify the next gate, not the next run.** Choose one experiment and list its missing labels, controls, and immutable artifacts.  
   **Expected outcome:** an executable gate with a stop condition and no requirement to fabricate new measurements.

## Summary

The recorded evidence is most useful when read narrowly. The recorded Ontony v0.4 run achieved 24/24 contract-valid chunks without demonstrating semantic quality. Table extraction accepts a small, well-grounded subset while rejecting most numeric cells. Historical QLoRA completed a pipeline without extraction improvement, and the current runner has a blocking unresolved-name path. The later Qwen v0.8.0 development slice achieved 3/3 contract-valid candidate-match outcomes with zero silent repairs, but its three examples do not establish reliability or semantic accuracy. GraphLab demonstrates comparison, composition, and maintenance mechanisms, but E1, DP3, and VS2 retain corpus, adjudication, provenance, identity, and control limitations. None of these reports has been independently reproduced for this chapter.

## Appendix A — Rendered Qwen prompt v0.8.0

The following is the rendered development prompt for EX-SC-0002-negative. It is preserved as an experimental artifact, not offered as a universal prompt template. The candidate and source chunk are synthetic.

~~~~text
You are an ontology-constrained information extraction model.

TASK:
Decide whether the supplied policy-coverage candidate is positive, explicitly negative,
or unknown using only the source chunk. Return exactly one JSON object with one assertion draft.

OUTPUT SCHEMA:
{"assertions":[{
  "status": "asserted" or "abstained",
  "subject_concept_id": "ontony:InsurancePolicy",
  "subject_surface": "candidate policy surface",
  "subject_label": "candidate policy label",
  "predicate": "ontony:policy_has_coverage" or null,
  "object_concept_id": "ontony:Coverage" or null,
  "object_surface": "candidate coverage surface",
  "object_label": "candidate coverage label",
  "polarity": "positive" or "negative" or "unknown",
  "modality": "actual" or "unknown",
  "evidence_quote": "exact contiguous substring of the source chunk",
  "attribution_type": "policy" or "unknown",
  "abstention_reason": null or "insufficient_evidence"
}]}

ALLOWED CONCEPTS:
- ontony:Condition
- ontony:Coverage
- ontony:Deductible
- ontony:EffectivePeriod
- ontony:Endorsement
- ontony:Exclusion
- ontony:InsurancePolicy
- ontony:Insured
- ontony:InsuredProperty
- ontony:Insurer
- ontony:Jurisdiction
- ontony:Limit
- ontony:MonetaryAmount
- ontony:Policyholder

ALLOWED RELATIONS:
- ontony:coverage_applies_to_insured_property (ontony:Coverage -> ontony:InsuredProperty)
- ontony:coverage_has_condition (ontony:Coverage -> ontony:Condition)
- ontony:coverage_has_deductible (ontony:Coverage -> ontony:Deductible)
- ontony:coverage_has_exclusion (ontony:Coverage -> ontony:Exclusion)
- ontony:coverage_has_limit (ontony:Coverage -> ontony:Limit)
- ontony:endorsement_modifies_policy (ontony:Endorsement -> ontony:InsurancePolicy)
- ontony:policy_has_coverage (ontony:InsurancePolicy -> ontony:Coverage)
- ontony:policy_has_endorsement (ontony:InsurancePolicy -> ontony:Endorsement)
- ontony:policy_has_insured (ontony:InsurancePolicy -> ontony:Insured)
- ontony:policy_has_insurer (ontony:InsurancePolicy -> ontony:Insurer)

RULES:
- Positive means the chunk explicitly supports the candidate association.
- For a positive decision, evidence_quote must identify both the candidate policy and the
  candidate coverage; an unrelated positive statement elsewhere in the chunk is insufficient.
- Negative means the chunk explicitly excludes the candidate association, with exclusion
  wording such as "does not include" or "not included".
- For a negative decision, evidence_quote must contain the candidate policy, the candidate
  coverage and the explicit exclusion wording. Never quote only a generic status line such
  as "Status: not included".
- Unknown means the chunk does not resolve the candidate association. Return status
  "abstained", polarity "unknown", modality "unknown", attribution_type "unknown",
  abstention_reason "insufficient_evidence", predicate null, object_concept_id null,
  object_surface null and object_label null. Do not include any asserted relationship fields.
- For unknown, evidence_quote must identify the candidate policy and coverage and state the
  uncertainty; a generic statement that does not name them is insufficient.
- A missing relationship is never negative.
- evidence_quote must be an exact contiguous substring of the source chunk.
- Evidence must be self-contained. If the supporting line omits the candidate policy or
  coverage, expand the contiguous quote to include adjacent line(s) that name them.
- For labelled schedule or certificate text, include all lines from the policy name through
  the disposition.
- For FAQ text, include the question line and the answer line.
- Never return only a bare status line such as "Status: not included" or
  "Coverage status: included".
- The SOURCE CHUNK in this task is short. Prefer copying the complete SOURCE CHUNK
  verbatim as evidence_quote. Do not shorten it to a status line or an answer line.
- Preserve original line breaks exactly, including the line break between an FAQ question
  and its answer. Do not concatenate lines.
- If you use a shorter quote, it must still contain BOTH candidate strings verbatim.
- Do not invent facts, concepts, predicates, policy IDs, coverage IDs or evidence.
- Return JSON only. Do not return Markdown or explanations.

EXAMPLES:
Negative WRONG evidence_quote: "Status: not included" (does not name the candidates).
Negative RIGHT evidence_quote:
"Policy: Policy A
Coverage: coverage C
Status: not included"
Negative full JSON:
{"assertions":[{"status":"asserted","subject_concept_id":"ontony:InsurancePolicy","subject_surface":"Policy A","subject_label":"Policy A","predicate":"ontony:policy_has_coverage","object_concept_id":"ontony:Coverage","object_surface":"coverage C","object_label":"coverage C","polarity":"negative","modality":"actual","evidence_quote":"Policy: Policy A
Coverage: coverage C
Status: not included","attribution_type":"policy","abstention_reason":null}]}

Unknown WRONG evidence_quote: "The excerpt does not state whether coverage C is included." (omits the policy).
Unknown RIGHT evidence_quote:
"Q: Does Policy A include coverage C?
A: The excerpt does not state whether coverage C is included."
Unknown full JSON:
{"assertions":[{"status":"abstained","subject_concept_id":"ontony:InsurancePolicy","subject_surface":"Policy A","subject_label":"Policy A","predicate":null,"object_concept_id":null,"object_surface":null,"object_label":null,"polarity":"unknown","modality":"unknown","evidence_quote":"Q: Does Policy A include coverage C?
A: The excerpt does not state whether coverage C is included.","attribution_type":"unknown","abstention_reason":"insufficient_evidence"}]}

CANDIDATE:
Policy: Dwelling policy HOME-0002-A
Coverage: contents coverage

SOURCE CHUNK:
Policy: Dwelling policy HOME-0002-A
Coverage: contents coverage
Status: not included
Insured property: insured property 0002
~~~~

**Serialization note:** the rendered examples above display multi-line evidence values with literal line breaks inside quoted JSON strings. A strict JSON string must represent those line breaks with the JSON escape sequence consisting of a backslash followed by the letter n. The prompt rendering is reproduced as supplied so readers can inspect the actual instructional text; implementations should verify the raw prompt bytes and keep JSON-valid output examples in their regression fixtures. The model's accepted output is not replaced here with a reconstructed or normalized response.

## References

- **[ON-REPO]** Ontony baseline `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: [`TASK21_V04_SEMANTIC_AUDIT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK21_V04_SEMANTIC_AUDIT.md), [`TASK20_V04_OFFLINE_EXPERIMENT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK20_V04_OFFLINE_EXPERIMENT.md), [`TASK77_TABLE_HEADER_RECONSTRUCTION.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK77_TABLE_HEADER_RECONSTRUCTION.md), [`TASK14_QLORA_PILOT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK14_QLORA_PILOT.md), and [`run_qlora.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/deployments/homelab/training/run_qlora.py). Teacher-run report: [`TEACHER_PILOT_RUN_V04.md` at sibling commit `324b330`](https://github.com/synanton/ontony/blob/324b33052cfb2e1436c849fb9563608d6fefdc64/docs/experiments/TEACHER_PILOT_RUN_V04.md).
- **[GL-REPO]** GraphLab, pinned commit `eb298dc14454e67392193dc59b0a81c5170beeb4`: [`e1-representation-comparison.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/e1-representation-comparison.md), [`e1-stage2-shortfall.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/e1-stage2-shortfall.md), [`dp3-live-run-2.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/dp3-live-run-2.md), [`dp3-independent-review.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/dp3-independent-review.md), [`vs2-query-maintenance.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/vs2-query-maintenance.md), [`vs2-identity-reasoning.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/vs2-identity-reasoning.md), and [`vs2-real-reextraction.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/vs2-real-reextraction.md).
- **Qwen development record:** Ontony [PR #176](https://github.com/synanton/ontony/pull/176), commit `80e5225`, records the v0.8.0 prompt alignment, pinned Qwen runtime, preserved invalid generations, and 432-test CI result. The development result is not an independent evaluation.
- **[RES-GHANEM-2025]** Hussam Ghanem and Christophe Cruz, “Fine-tuning or prompting on LLMs: evaluating knowledge graph construction task,” *Frontiers in Big Data* (2025), DOI [`10.3389/fdata.2025.1505877`](https://doi.org/10.3389/fdata.2025.1505877). Read from the supplied reader edition `synanton/evaluating-kg-construction.epub`, `ch004.xhtml`–`ch006.xhtml`; primary research for its own task, not for ontology interpretation or Ontony reproduction.


# Chapter 20. Capstone: Regulatory Change Impact Analysis {#chapter-20}

## Learning objectives

After this chapter, you should be able to:

- specify a rights-safe regulatory change exercise spanning source, ACL, ontology, and model evolution;
- distinguish amendment processing from late historical arrival and from access-policy change;
- evaluate impact, provenance, temporal contamination, leakage, answer/citation quality, and rebuild cost; and
- verify recovery against a full-rebuild oracle without inventing performance results.

**Prerequisites:** Chapters 13–19. **Status: design-only.** This capstone specifies an experiment and its acceptance criteria. It neither claims an implemented end-to-end platform nor reports measurements.

## Scenario and research questions

Create a synthetic corpus representing two jurisdictions, two tenants, and this dependency chain:

![Figure 20.1 — The regulatory obligation dependency chain](diagrams/v2-regulatory-chain.svg)

*Figure 20.1. The capstone corpus exercises a traceable chain from regulation through operational evidence and review. A change anywhere upstream can affect every downstream artifact. Source: `shared/diagrams/v2-regulatory-chain.dot`.*

The corpus should include public regulatory text, tenant-internal policies, restricted audit evidence, tables with effective dates, aliases for regulations, and deliberate near-miss obligations. A typical question is: “As known by tenant A’s auditor on 15 March 2025, which controls were affected by the reporting-retention amendment, and what source passages support that impact?”

Regulatory change is a strong architectural fit because the answer depends on relationships, temporal scope, authorization, and derived-state maintenance—not merely passage similarity [SYN-DOMAINS]. The capstone tests five questions:

1. Did the system identify all and only affected artifacts?
2. Can every impact and answer be traced to immutable evidence and processing lineage?
3. Did historical queries exclude information not yet observed or not then authorized?
4. Did ontology and model changes invalidate the correct projection layers?
5. Does selective recovery agree with a clean full rebuild, and at what measured cost?

## Frozen inputs and event script

Use only authored synthetic text or separately approved redistributable material. Before execution, freeze a manifest containing source IDs and digests, document-family split, ontology/mapping versions, model/tokenizer revisions, chunking/extraction contracts, retrieval configuration, principals and ACL snapshots, reviewer IDs, and expected evidence spans. Keep held-out question/qrel files inaccessible to prompt and model tuning. Human reviewers should adjudicate affected dependencies, answers, and citations independently of the pipeline’s predictions.

The following timestamps are **fixture data**, not observations:

| Event | Publication / validity data | Observation or policy event | Required behavior |
|---|---|---|---|
| E0 baseline | Regulation R-100 v1 published 2025-01-10; valid from 2025-02-01 | Observed 2025-01-12 | Build initial assertions, projections, and qrels |
| E1 content amendment | R-100 v2 published 2025-03-01; valid from 2025-04-01; changes a synthetic retention obligation | Observed 2025-03-03 | Preserve v1; mark affected derived state stale; recompute content-dependent artifacts |
| E2 late arrival | Historical guidance G-77 published 2024-06-01; valid from 2024-07-01 | First observed 2025-03-04 | Add history without pretending it was knowable before E2 |
| E3 ACL revocation | Restricted policy P-17 and its dependent audit evidence | Tenant A `compliance_reader` revoked 2025-03-05; tenant A auditor unchanged; tenant B never authorized | Invalidate eligibility/caches and suppress all restricted derived disclosures |
| E4 ontology change | `requiresRetention` is split into `requiresRecordRetention` and `requiresDisposalSchedule` | Ontology/mapping v2 activated 2025-03-06 | Preserve source/structural identity; supersede ontology-dependent projections and results |
| E5 model changes | Extractor E-1→E-2; embedder V-1→V-2; generator G-1→G-2 | Run as three separate branches on 2025-03-07 | Attribute effects independently; do not invalidate all layers indiscriminately |

Add E6, a worker crash and duplicate-delivery drill during E1 selective reprocessing. E6 tests idempotency and recovery, not semantic improvement.

Publication, observation, and validity time must remain separate. A query asking what was *valid* in August 2024 **as observed after E2** may include G-77; a query asking what was *knowable on 1 February 2025* must exclude it. Missing historical state must produce an explicit unavailable/absent outcome, never a fallback to current content [SYN-TEMPORAL].

## Reference design and execution workflow

![Figure 20.2 — Regulatory change reference workflow and evaluation path](diagrams/v2-regulatory-capstone.svg)

*Figure 20.2. Immutable source, ACL, and ontology/model registry state drive versioned processing runs and changed regulatory artifacts into impact evaluation and review, compared against a clean full-rebuild oracle. The expected status is design-only. Source: `shared/diagrams/v2-regulatory-capstone.dot`.*

### 1. Establish the baseline and oracle

Ingest E0 twice into isolated workspaces. Use one for selective maintenance and one for clean full rebuilds. Generate a dependency inventory for every chunk, embedding, assertion, projection, index record, cached result, and answer. Reviewers freeze expected impacted controls and exact supporting spans before seeing system output.

Define a full rebuild as reconstruction from the same pinned source, ACL, ontology, model, and configuration inputs, not reuse of the selective workspace’s derived artifacts. Record storage and compute consumed by both tracks.

### 2. Replay changes one factor at a time

Apply E1 first and classify it content-affecting. Traverse source→assertion→projection→query dependencies, mark the predicted stale set, and rebuild only that set. E2 then tests whether late arrival preserves earlier observation snapshots while creating a new historical view. Do not overwrite earlier Processing Runs; temporal lineage must remain additive [SYN-TEMPORAL].

Apply E3 without changing source text. Revocation should alter candidate eligibility, caches, facets, snippets, graph-derived answers, and logs exposed to the revoked principal. It should not trigger model retraining. Distinguish non-destructive revocation from a separately specified hard-purge test, because retention and legal-hold policy differ across planes [SYN-TEMPORAL].

For E4, compare old and new mappings. `related` or unresolved mappings cannot silently become equivalence. Structural source assertions remain historical evidence; ontology-compatible answers derived under v1 become stale or historical according to their pins. Derivation signatures should make this selective invalidation inspectable [SYN-PROJECTIONS].

For E5, run independent branches:

- **Extractor only:** pin chunker, ontology, embedder, retrieval, and generator; compare semantic assertions and downstream impacts.
- **Embedder only:** reuse accepted assertions and rebuild vector projections; lexical/graph results provide controls.
- **Generator only:** freeze retrieved evidence and compare answer/citation behavior.

Each run records raw outputs, failures, prompts, seeds/decoding, runtime/image, and artifact digests. Ontony’s recorded experiments demonstrate why loss, contract validity, and semantic quality require separate gates [ON-REPO].

### 3. Inject failure and recover

During E6, terminate a worker after source commit but before index acknowledgement, then replay the same command. Resume from the recorded run checkpoint. Require one logical source version, no duplicate accepted assertions or index entries, a complete audit of attempted work, and no partially visible mixed ontology/ACL state. Restore a separate backup copy and verify it before changing the active pointer.

## Metrics and acceptance criteria

All values below are **to be measured during a future run**. The fixture contains no target scores except absolute security invariants, and even those require execution evidence.

| Dimension | Metric and denominator | Acceptance evidence |
|---|---|---|
| Impact | Affected-node precision/recall/F1 against reviewer gold; false stale and missed stale counts | Per event and dependency depth; no aggregate hiding ACL/ontology misses |
| Projection parity | Semantic and digest differences between selective output and clean full rebuild | Zero unexplained differences; model-nondeterminism buckets adjudicated separately |
| Provenance | Complete-lineage artifacts / required artifacts; answer claims with complete evidence chains / answer claims | Source version, spans, run/model/config, mapping, identity basis, and ordered path all resolvable |
| Temporal | Contaminated returned evidence units / all returned units; temporal recall; unauthorized-current fallback count | Per observation/validity query and side channel; earlier observation snapshots exclude E2 |
| Security | Unauthorized disclosure events across answer, citation, snippet, facet, cache, log, and export attempts | **Zero disclosures** for revoked/cross-tenant principals; inability to distinguish hidden from nonexistent where policy requires |
| Answer | Claim-level correctness, completeness, justified abstention, conflict preservation | Independent human labels with per-question rationale and query-class breakdown |
| Citations | Supporting citations / supplied citations; required evidence spans retrieved / required spans; exact-span accuracy | Citation correctness scored separately from fluent or correct-looking answers [SYN-ENGINE-GUIDE] |
| Rebuild cost | Wall time, model calls/tokens, CPU/GPU time, memory, bytes read/written, items recomputed | Selective and full tracks report identical scope; no comparison of three-source work to one-source work as a general saving |
| Recovery | Recovery time, latest safely recoverable observation, duplicate/orphan count, post-restore verification | Measured RTO/RPO against predeclared policy; successful clean restore and resumed idempotent run |

Impact recall needs particular care: a system that marks everything stale achieves perfect recall with unacceptable precision and rebuild cost. Report both, plus the number of unaffected artifacts left byte-identical. Similarly, provenance completeness is not merely “a URL was attached”; the chain must support the specific asserted claim and every composition step.

For temporal contamination, define eligibility before counting. An item can be valid at the target business time yet unauthorized at the requested observation time; classify the reason rather than merging temporal and ACL failures. GraphLab VS2 supplies a useful maintenance precedent, but its controlled identities, pending adjudication, synthetic page edit, and non-equivalent cost workloads must not be imported as capstone results [GL-REPO].

## Evaluation matrix and decision rules

Run every applicable query against current and historical contexts for each event:

| Query class | Examples of required cases |
|---|---|
| Direct impact | Changed obligation→policy→control; unchanged near-miss control |
| Temporal | Before/after publication, validity, observation, and late arrival; explicit gaps |
| Security | Allowed auditor, revoked reader, cross-tenant attacker, cache/facet/snippet probes |
| Interpretation | Exact, broader/narrower, related, unresolved, and conflicting mappings |
| Model variation | Missing assertion, new unsupported assertion, changed evidence, changed wording only |
| Recovery | Duplicate command, worker crash, stale cache, interrupted migration, restore from backup |

Predeclare decision rules. For example: any cross-tenant disclosure blocks acceptance; missed ACL invalidation blocks even if answer accuracy rises; selective maintenance is acceptable only after unexplained oracle differences are resolved; a model candidate cannot replace its baseline on aggregate score while regressing below the declared quality floor on any critical query class.

A negative result is valid. If late arrivals contaminate old snapshots or selective rebuilds diverge from the oracle, the correct deliverable is a failed gate with minimized reproduction artifacts, not a relaxed metric.

## Expected outcomes (design predictions, not results)

A conforming implementation **should**:

- retain R-100 v1 and its old answers as historical state while producing a new E1-derived state;
- include G-77 only in observation contexts at or after E2, while preserving its earlier validity dates;
- remove P-17-dependent disclosures for the revoked reader without changing auditor or unrelated-tenant behavior;
- keep source/structural identities stable across E4 while marking ontology-dependent projections historical or stale;
- attribute E5 differences to the single changed model layer and leave unrelated derived artifacts unchanged where their signatures are unchanged; and
- resume E6 without duplicate logical state and produce a verified restore.

These are expected observations to test. No accuracy percentage, latency, token count, recovery time, or cost saving is claimed here.

## Common mistakes and trade-offs

- **Treating an amendment as replacement:** overwriting v1 destroys historical answers. Add immutable versions and derive current views instead.
- **Backdating observation to publication:** this creates temporal leakage. Preserve the actual observation event.
- **Recomputing after revocation but leaving caches:** new indexes can remain secure while old facets leak. Invalidate every consumer-facing derivative.
- **Using the pipeline as its own gold:** predicted dependencies cannot certify themselves. Use independent impact qrels and a clean rebuild.
- **Changing several models at once:** apparent improvement becomes unattributable. Use one-factor branches and shared frozen controls.
- **Optimizing selective rebuild before correctness:** incremental maintenance adds invalidation complexity. Establish full-rebuild parity first, then compare costs.

The main trade-off is historical completeness versus retention and exposure. Keep required lineage and policy evidence, but minimize retained raw text, prompts, and traces according to approved holds and erasure policy.

## Exercises and expected outcomes

1. **Author the E2 temporal qrels.** Write four queries crossing validity and observation time.  
   **Expected outcome:** G-77 appears only where its validity and the query’s observation pin both permit it; no current-version fallback is accepted.

2. **Create an ACL attack checklist.** Include answer text, citations, facets, snippets, caches, graph paths, logs, and exports.  
   **Expected outcome:** every channel has revoked-reader and cross-tenant cases with a zero-disclosure acceptance rule.

3. **Draw invalidation sets for E4 and each E5 branch.**  
   **Expected outcome:** E4 affects ontology-dependent artifacts; embedder change affects vector artifacts; generator change alone does not force extraction or embedding rebuilds.

4. **Specify an E6 recovery rehearsal.**  
   **Expected outcome:** a crash point, replay command, expected idempotent state, full-rebuild comparison, backup restore, and measured RTO/RPO fields—all initially blank pending execution.

5. **Prepare the result template.**  
   **Expected outcome:** per-event denominators, reviewer status, run digests, failures, and explicit “not run” values; no placeholder numbers presented as observations.

## Summary

This capstone turns regulatory change into a test of governed derived knowledge. Amendments, late arrivals, ACL revocations, ontology evolution, and independent model changes exercise different dependency paths. Independent impact labels, complete provenance, temporal and adversarial security queries, answer/citation adjudication, full-rebuild parity, and recovery drills determine success. The scenario, metrics, and expected outcomes are a design specification; they are not experimental evidence.

## References

- **[SYN-DOMAINS]** *Synanton — Best Application Domains*, local source `/home/aminin/workspace/synanton/papers/Synanton — Best Application Domains.md`; architectural-fit analysis and the Regulation→Requirement→Obligation→Policy→Control→Evidence workflow, not a deployment case study.
- **[SYN-TEMPORAL]** *Technical Addendum: The 29 Temporal Invariants of Design 1.34*, local source `/home/aminin/workspace/synanton/papers/Technical Addendum The 29 Temporal Invariants of Design 1.md`; approved design specification for time axes, immutable versions, late arrivals, Processing Runs, pre-ranking filters, security, retention, and temporal evaluation—not conformance evidence.
- **[SYN-PROJECTIONS]** *Materialized Projections in AI-Native Knowledge Architecture*, local source `/home/aminin/workspace/synanton/papers/Materialized Projections in AI-Native Knowledge Architecture.md`; architectural formalization of dependency provenance, signatures, security propagation, and invalidation.
- **[SYN-ENGINE-GUIDE]** *Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-engine-guide.md`, especially §§8–10; engineering guidance for separate evidence, semantic, identity, answer, and citation evaluation.
- **[GL-REPO]** GraphLab, pinned commit `eb298dc14454e67392193dc59b0a81c5170beeb4`: [`docs/research/vs2-real-reextraction.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/vs2-real-reextraction.md), [`docs/research/vs2-identity-reasoning.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/vs2-identity-reasoning.md), and [`docs/architecture/vs2-reextraction-report.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/architecture/vs2-reextraction-report.md); recorded maintenance mechanisms with explicitly narrow limitations.
- **[ON-REPO]** Ontony, pinned commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: [`docs/experiments/TASK21_V04_SEMANTIC_AUDIT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK21_V04_SEMANTIC_AUDIT.md) and [`docs/experiments/TASK14_QLORA_PILOT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK14_QLORA_PILOT.md); recorded results motivating separate semantic, contract, and model-change evaluation, not capstone measurements.
