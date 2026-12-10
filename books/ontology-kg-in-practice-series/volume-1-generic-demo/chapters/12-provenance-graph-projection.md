# Provenance-Bearing Graph Projection

> **Example status:** Conceptual projection anchored to companion [`proposals.jsonl`](../../../../examples/generic-insurance/proposals.jsonl), [`interpretations.jsonl`](../../../../examples/generic-insurance/interpretations.jsonl), [`candidate_graph.ttl`](../../../../examples/generic-insurance/candidate_graph.ttl), and [`trusted_seed.ttl`](../../../../examples/generic-insurance/trusted_seed.ttl). The companion uses separate RDF artifacts; the named-graph TriG below is an illustrative deployment view, not an extra artifact or execution claim. Actual commands and results belong only to [`verification.json`](../../../../examples/generic-insurance/verification.json).

## Learning objectives and prerequisites

After this chapter, you should be able to:

- keep source occurrences, semantic proposals, ontology interpretations, accepted assertions, and projections separate;
- use named graphs as explicit dataset boundaries without inventing trust semantics;
- represent derivation and decision lineage with PROV-O;
- keep candidate and trusted states distinct; and
- reinterpret old evidence under a new ontology without rewriting history.

Read Chapters 8–11. You should understand accepted assertions, identity decisions, and the difference between validation and acceptance.

## Projection is a representation, not the system of record

A document-to-graph pipeline contains artifacts with different owners and lifecycles. Flattening them into bare triples makes simple queries easy but destroys the distinction between what a source said, what a model proposed, and what governance accepted.

| Layer | What it records | Typical lifecycle |
|---|---|---|
| **Source occurrence** | Exact text or table-cell evidence in a declared document revision and coordinate system | Immutable for that revision |
| **Semantic proposal** | Source-level participants, relation phrase, statement kind, polarity, modality, and qualifiers | Versioned candidate; may be corrected or rejected |
| **Ontology interpretation** | Mapping against a bounded slice of a pinned ontology, with rationale and alternatives | New version when ontology, retriever, or interpreter changes |
| **Accepted assertion** | A versioned claim that passed the applicable evidence, semantic, identity, and validation policy | Governed; can be superseded without deleting history |
| **Projection** | A graph, search index, or analytical representation of eligible assertions and selected lineage | Rebuildable and replaceable under a projection policy |

An accepted assertion is not necessarily one RDF triple. A monetary limit may require a subject, value, currency, per-occurrence scope, source attribution, and exceptions. Model an assertion as a resource when those components must retain identity and provenance. The graph projection can expose simpler derived views, but it must not pretend that omitted qualifiers never existed.

Canonical graph identity is another boundary: source-local mention identifiers and interpretation identifiers do not become global entity identifiers merely by being copied into RDF [SYN-ENGINE-GUIDE].

## Design the lineage before choosing serialization

Start with a small traceability contract:

![Figure 12.1 — Provenance lineage from source occurrence to query result](../../shared/diagrams/build/v1-provenance-lineage.svg)

*Figure 12.1. The lineage chain separates each artifact and its lifecycle; double-bordered nodes mark immutable or history-anchored states, and every forward edge supports a backward audit without rewriting earlier interpretations or projections. Source: `shared/diagrams/v1-provenance-lineage.dot`.*

Every forward edge must also support a backward audit. Given a trusted assertion, a reviewer should be able to retrieve its interpretation and ontology digest, proposal and exact source evidence, validation report, acceptance policy, and projection version. Given a source occurrence, an auditor should be able to find all proposals derived from it, including rejected ones in the audit store.

## Named graphs provide boundaries, not automatic trust

**Normative standard:** RDF 1.1 defines an RDF dataset as a default graph and zero or more named graphs, each pairing a graph name with an RDF graph [STD-RDF]. RDF does not, merely through this structure, standardize that a graph named `trusted` is true, verified, access-controlled, or immutable. Those are application and deployment policies.

A useful capstone layout is:

| Graph name | Purpose |
|---|---|
| `urn:example:insurance:source:v1` | Source-occurrence references released to graph consumers |
| `urn:example:insurance:candidates:run-42` | Candidate assertions for inspection, never default trusted answers |
| `urn:example:insurance:trusted:v1` | Assertions eligible under a declared acceptance policy |
| `urn:example:insurance:provenance:v1` | Derivation and decision lineage associated with that projection |

These are illustrative local names, not standardized namespaces. The dataset manifest should bind each graph to input digests, ontology and contract versions, acceptance policy, projection code/configuration, and creation activity.

Query trusted state explicitly by name or through a curated default view; a candidate/trusted union defeats acceptance. One graph per assertion increases management cost, while one graph for all history complicates authorization and retention. Per-state, per-release boundaries are a practical option, not a rule.

## Use PROV-O for derivation and activity lineage

**Normative standard:** PROV-O provides classes and properties for provenance, centered on entities, activities, and agents [STD-PROV-O]. In this architecture, a source revision or immutable proposal can be modeled as a `prov:Entity`; extraction, interpretation, validation, acceptance, and projection can be `prov:Activity` instances; and software, reviewers, or organizations can be `prov:Agent` instances with appropriately scoped responsibility.

Useful relationships include `prov:wasDerivedFrom` for derivation between entities, `prov:wasGeneratedBy` for generation by an activity, and `prov:wasAssociatedWith` for an activity’s association with an agent. Choose more specialized or qualified provenance only when the application needs it; an elaborate provenance graph that no query or audit uses adds cost without improving trust.

PROV-O records claims about lineage. They do not prove that the underlying evidence is genuine or that the interpretation is correct. Validation reports, source digests, and acceptance decisions remain necessary.

## A worked projection

The following TriG view wraps companion vocabulary in illustrative named graphs. Full proposal and interpretation records remain in JSONL; their stable IDs travel with the RDF assertion. The trusted assertion IRI follows the runner; the acceptance activity and reviewer agent are illustrative additions, not records emitted by the current companion.

```trig
@prefix data: <https://example.org/insurance/data#> .
@prefix ins: <https://example.org/insurance/ontology#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

GRAPH <urn:example:insurance:trusted:v1> {
  data:trusted-P-001 a ins:TrustedAssertion ;
    ins:proposalId "P-001" ;
    ins:interpretationId "I-001" ;
    ins:assertedResource data:coverage-emergency-repairs ;
    ins:mappedByContract <https://example.org/insurance/contract/document-to-rdf-1.0.0> ;
    prov:wasDerivedFrom data:evidence-P001, data:evidence-P001-currency .

  data:coverage-emergency-repairs a ins:EmergencyCoverageProvision ;
    ins:forPolicy data:policy-SYN-HOME-001 ;
    ins:hasLimit data:limit-emergency-repairs .

  data:policy-SYN-HOME-001 a ins:Policy ;
    ins:policyNumber "SYN-HOME-001" .

  data:limit-emergency-repairs a ins:MonetaryLimit ;
    ins:maximumAmount "2500.00"^^xsd:decimal ;
    ins:currency "USD" ;
    ins:limitScope "any one occurrence" ;
    prov:wasDerivedFrom data:evidence-P001, data:evidence-P001-currency .

  <https://example.org/insurance/contract/document-to-rdf-1.0.0>
    ins:contractDigest "ffd357a823da248d0e9d82a0b9f8d606c4f5988fd9050a3c8a66e42aab5968b3" ;
    ins:ontologyVersion "1.0.0" ;
    ins:ontologyDigest "2cfac70134401e98aa3879135f33b471fcb3c761a4fca708016e9ff188562544" .

  data:evidence-P001
    ins:sourceSha256 "cfbf33e960164b8a76b387a66150900c5fcb871ed099ea46a0b58a8ea088cc38" ;
    ins:startOffset "190"^^xsd:nonNegativeInteger ;
    ins:endOffset "315"^^xsd:nonNegativeInteger ;
    ins:evidenceText "The insurer will pay the reasonable cost of emergency repairs to prevent further damage, up to $2,500 for any one occurrence." .

  data:evidence-P001-currency
    ins:sourceSha256 "cfbf33e960164b8a76b387a66150900c5fcb871ed099ea46a0b58a8ea088cc38" ;
    ins:startOffset "158"^^xsd:nonNegativeInteger ;
    ins:endOffset "171"^^xsd:nonNegativeInteger ;
    ins:evidenceText "Currency: USD" .
}

GRAPH <urn:example:insurance:provenance:v1> {
  data:trusted-P-001 a prov:Entity ;
    prov:wasGeneratedBy data:acceptance-I001 .
  data:acceptance-I001 a prov:Activity ;
    prov:wasAssociatedWith data:reviewer-synthetic-01 .
  data:reviewer-synthetic-01 a prov:Agent .
}
```

The amount and scope come from the exact clause; the separate currency span supports `USD`. Offsets are Unicode code points under companion `contract.json`, not UTF-16. Proposal `P-005` and other rejected or unresolved records remain outside the trusted assertion graph.

## Candidate and trusted state transitions

Candidate ingestion should be side-effect-limited: validate the handoff contract, preserve evidence references, and write only to the candidate or staging boundary. Promotion requires the acceptance policy and produces a new trusted projection version or an auditable update to one. It must not be implemented as an unnoticed rename from `candidate` to `accepted`.

A promotion record should identify the exact accepted assertions, validation reports, identity decisions, source and ontology versions, and destination projection. Validate the complete candidate set before an atomic publication step where practical. If one item fails, the policy must specify whether it is excluded, blocks the batch, or requires a new candidate run; do not leave a partially promoted graph with no manifest.

Rejected and ambiguous candidates remain available for audit but are excluded from trusted answers. Consumers need an explicit query contract for intentionally inspecting candidate state, including user interface labels that prevent candidates being mistaken for accepted facts.

## Reinterpret without rewriting history

Ontology evolution is a normal reason to create new interpretations:

1. Retain the original source occurrence and semantic proposal.
2. Retrieve a new bounded slice from the new ontology snapshot and record its digest.
3. Mint a new interpretation with its own rationale, alternatives, and retriever configuration.
4. Repeat evidence, ontology, identity, graph, and semantic gates that the change can affect.
5. Create a new acceptance or rejection decision under the current policy.
6. Build a new projection version, recording derivation from the selected accepted assertions.
7. Publish or roll back by switching the declared current projection, while preserving old snapshots according to retention policy.

Do not overwrite the `I-001` interpretation with a new ontology’s content. Its rationale explains the older graph. If a new version reveals an old assertion to be wrong, record supersession or withdrawal and exclude it from the **new current** trusted projection without erasing historical projections.

Some source proposals will become ontology gaps under one version and mapped assertions under another. Others will move in the opposite direction. Both outcomes demonstrate why source-level meaning must survive unavailable or obsolete mappings [SYN-ENGINE-GUIDE].

## Practical verification

Verify projection correctness independently from semantic correctness:

- Every trusted assertion resolves to exactly the intended interpretation, proposal, evidence occurrences, validation report, and acceptance decision.
- All referenced ontology, contract, identity, and projection versions agree with the dataset manifest.
- No candidate, rejected, ambiguous, or insufficient-evidence record appears in the trusted graph unless explicitly represented as non-asserted audit metadata.
- Named-graph queries cannot accidentally include staging state in the trusted answer path.
- PROV-O activities and agents resolve, and derivation links point to immutable inputs rather than mutable labels.
- Rebuilding from identical accepted inputs and projection configuration produces the declared semantic content; any timestamps or run identifiers are handled according to the reproducibility policy.
- Reinterpretation leaves old source, proposal, interpretation, and decision digests unchanged.

Also add a negative fixture with a complete chain but non-supporting quote; it must fail semantic review. Record actual rebuilds, validation, or queries in `verification.json` before calling them executed.

## Common mistakes and trade-offs

- **Projecting bare triples.** Storage is simple, but qualifiers and evidence vanish; richer assertion nodes require more queries and governance.
- **Mixing states or trusting names.** A shared default graph erases candidate boundaries, while names such as `private` enforce no security.
- **Over-modeling provenance.** Record consequential decisions and verify that audit queries use them rather than logging every trivial operation.
- **Mutating history or confusing rebuild with revision.** Snapshots cost storage but explain old answers; rebuilds reuse inputs, while reinterpretation creates new semantic artifacts.

## Exercises and expected outcomes

1. **Backward trace:** From `data:trusted-P-001`, retrieve the contract, proposal ID, quote, and acceptance activity. Expected outcome: graph hops resolve and IDs locate the JSONL records.
2. **Candidate isolation:** Add a rejected candidate to `urn:example:insurance:candidates:run-42`. Expected outcome: trusted queries exclude it; an audit query retrieves its rejection.
3. **New ontology:** Map the proposal under ontology 1.1.0. Expected outcome: new interpretation and projection versions appear without changing 1.0.0 history.
4. **Rollback:** Publish version 2, then restore version 1 after a failed release check. Expected outcome: both events are manifested, version 2 remains auditable, and historical graphs are unchanged.

## Summary

A trustworthy graph is a projection of governed artifacts, not a substitute for them. Preserve the separation from source occurrence through proposal, interpretation, and accepted assertion. Named graphs can isolate candidate, trusted, and provenance views, but their names do not confer trust. PROV-O makes derivation and decisions auditable. Most importantly, new ontology versions produce new interpretations and projections; they never require falsifying the history that explains earlier knowledge.

## References

- [STD-RDF] — W3C, *RDF 1.1 Concepts and Abstract Syntax*, https://www.w3.org/TR/rdf11-concepts/. Normative standard; verify current status before release.
- [STD-PROV-O] — W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/. Normative standard; verify current status before release.
- [SYN-ENGINE-GUIDE] — Synanton, *Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-engine-guide.md`, especially Sections 4 and 5, Stage 8. Engineering recommendations; retrieved 2026-12-10.
