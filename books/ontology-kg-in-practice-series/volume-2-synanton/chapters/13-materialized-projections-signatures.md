# Materialized Projections and Derivation Signatures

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

![Figure 13.1 — Many-to-many derivation and non-invertibility](../../shared/diagrams/build/v2-many-to-many-derivation.svg)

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
