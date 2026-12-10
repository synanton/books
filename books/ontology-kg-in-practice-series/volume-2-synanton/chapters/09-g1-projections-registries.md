# G1 Ontology Projections and Registries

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

![Figure 9.1 — G1 projection boundary, eight outcomes, and registry lifecycle](../../shared/diagrams/build/v2-g1-projection-boundary.svg)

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
