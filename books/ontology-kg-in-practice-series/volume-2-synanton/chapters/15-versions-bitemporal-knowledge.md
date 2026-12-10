# VersionSeries and Bi-Temporal Knowledge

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
