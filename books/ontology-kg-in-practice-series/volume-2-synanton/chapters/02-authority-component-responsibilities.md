# Authority and Component Responsibilities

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

![Figure 2.1 — Responsibility map with intended flow versus verified connectors](../../shared/diagrams/build/v2-responsibility-map.svg)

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
