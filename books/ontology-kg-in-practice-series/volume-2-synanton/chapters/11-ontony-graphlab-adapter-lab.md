# Ontony–GraphLab Adapter Laboratory

> **Verification status:** The two targeted public offline adapter test files were independently run for this book on 2026-12-10: GraphLab reported **21 passed**, and Ontony reported **22 passed**. Exact commands, environment, outputs, and clean-repository checks are preserved in [`adapter-VERIFICATION.md`](../../../../examples/project-sidebars/adapter-VERIFICATION.md) and [`adapter-verification.json`](../../../../examples/project-sidebars/adapter-verification.json). No full suite or live integration was run.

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
