# Canonical Construction and End-to-End Integration Gaps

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

![Figure 12.1 — Design-only integration target and its not-implemented seams](../../shared/diagrams/build/v2-integration-target.svg)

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
