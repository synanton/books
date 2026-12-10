# GraphLab G0 Document Graphs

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

![Figure 8.1 — G0 document-graph data model and identity relationships](../../shared/diagrams/build/v2-g0-data-model.svg)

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

Source IDs resolve in the [source catalog](../../../../knowledge-base/sources/source-catalog.jsonl).
