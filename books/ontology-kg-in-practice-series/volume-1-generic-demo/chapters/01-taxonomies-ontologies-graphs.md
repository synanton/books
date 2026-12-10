# Taxonomies, Ontologies, Graphs, and Assertions

**Evidence note.** Standards statements below are **normative standard** claims where cited. The insurance records are **conceptual illustrations**, not executed examples or coverage advice.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish a taxonomy, an ontology, an RDF graph, and a knowledge graph by the work each performs;
- explain why SKOS hierarchy is not OWL class subsumption;
- separate source assertions, semantic proposals, ontology interpretations, accepted assertions, and projections;
- choose identifiers and acceptance records that make a claim auditable and rebuildable;
- detect modeling shortcuts that turn navigation aids or unreviewed extraction into trusted knowledge.

You need only basic familiarity with entities, relationships, and relational tables. Turtle syntax is introduced by example.

## Why these distinctions matter

A document pipeline can produce a perfectly parseable triple that is nevertheless unwarranted. A link from emergency repairs to property damage mitigation might aid browsing, mislead if copied as a class axiom, or be reversed by an extractor. Likewise, a search index can contain a value that the governed graph rejected. These are different failures with different repairs. Treating every artifact as “the graph” hides the boundary at which evidence becomes an accepted claim.

## Six artifacts, six responsibilities

| Artifact | Primary responsibility | What it does **not** establish |
|---|---|---|
| **Taxonomy** | Organize concepts for classification, discovery, and navigation, commonly with labels and hierarchical links. | That every member of a narrower category logically satisfies a superclass definition. |
| **Ontology** | Define classes, properties, individuals, and axioms with precise computational meaning. | That input data are complete, true, or supported by a document. |
| **Knowledge graph (KG)** | Represent domain entities and relationships with usable identity and semantics for a purpose. | Trustworthiness merely because data use a graph store. |
| **Source assertion** | Attribute a proposition to exact evidence in a particular source revision. | That the proposition has been interpreted correctly or accepted. |
| **Accepted assertion** | Record a versioned claim admitted by an explicit acceptance policy. | Universal truth, immunity from later correction, or suitability for every workload. |
| **Projection** | Serve a graph, search, analytical, or other workload in a derived representation. | An independent source of authority or a replacement for lineage. |

RDF supplies a precise graph data model: an RDF graph is a set of subject–predicate–object triples, and datasets can separate graphs by name [STD-RDF]. A KG is an engineering product built with identities, vocabulary, assertions, and often provenance—not a synonym for that data model. “Knowledge graph” has no single W3C conformance test, so this book states its required properties rather than relying on the label.

A taxonomy and ontology can share a namespace and queries while remaining semantically different. SKOS represents concepts as individuals, with preferred labels, alternative labels, notes, schemes, and semantic links [STD-SKOS]. An OWL 2 ontology uses formally defined axioms about classes, properties, individuals, and values [STD-OWL2]. Navigation is a legitimate goal; not every hierarchy needs to become logic.

## SKOS broader–narrower is not OWL subsumption

Consider two deliberately separate vocabularies:

```turtle
@prefix tax:  <https://example.org/insurance/taxonomy#> .
@prefix ins:  <https://example.org/insurance/ontology#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

tax:emergency-repairs a skos:Concept ;
  skos:prefLabel "Emergency repairs"@en ;
  skos:broader tax:property-damage-mitigation .
tax:property-damage-mitigation a skos:Concept ;
  skos:prefLabel "Property damage mitigation"@en .

ins:EmergencyCoverageProvision a rdfs:Class ;
  rdfs:subClassOf ins:CoverageProvision .
ins:CoverageProvision a rdfs:Class .
ins:provision-17 a ins:EmergencyCoverageProvision .
```

The SKOS statement relates **two concept individuals** and supports organization. `skos:narrower` is the inverse of `skos:broader`. The base `skos:broader` property is not declared transitive; use `skos:broaderTransitive` when a transitive hierarchical closure is intended [STD-SKOS].

The RDFS statement relates **classes**. `rdfs:subClassOf` means that every instance of the subclass is an instance of the superclass, and it is transitive [STD-RDFS]. With the appropriate entailment regime, `ins:provision-17` is therefore also an `ins:CoverageProvision`. No analogous class membership follows from the SKOS link. OWL subsumption uses this same “every A is a B” reading, with additional axioms available in OWL 2 [STD-OWL2].

**Engineering recommendation:** test a proposed subclass with the sentence “every X is necessarily a Y.” If that is too strong, retain a SKOS link, an associative relation, or a domain-specific property. Do not make one IRI both a concept and a class merely to avoid deciding; any deliberate hybrid design needs its own documented consequences.

## From evidence to a served value

The following boundary prevents a parser or model from silently becoming an acceptance authority:

![Figure 1.1 — From source evidence to a cited value](../../shared/diagrams/build/v1-evidence-to-value.svg)

*Figure 1.1. Source evidence, proposed meaning, ontology interpretation, and acceptance are separate boundaries; only accepted assertions feed projections, while rejected or review-needed items stay auditable. Source: `shared/diagrams/v1-evidence-to-value.dot`.*

A **semantic proposal** preserves source-level meaning before target ontology commitment. An **ontology interpretation** maps that proposal into a specific ontology version and records rationale and alternatives. These steps matter when “emergency repairs” could denote a SKOS browsing concept, an OWL coverage provision, or simply a phrase in an exclusion.

Suppose the schedule row `Temporary accommodation | $1,200 | any one occurrence` yields source assertion `SA-017`. It names the source revision, exact row, and `Limit` header. The semantic proposal says that the row assigns a per-occurrence maximum to a benefit. Interpretation `OI-04` maps that to a qualified monetary-limit node, with separate evidence for USD. Only after evidence, mapping, identity, and constraint checks pass does assertion `AA-104` become accepted. A search projection may then contain `{"benefit":"Temporary accommodation","limit":1200,"currency":"USD","scope":"any one occurrence"}`. That JSON is a derived illustration, not a second accepted fact.

Source assertions can conflict and should coexist with their citations. Acceptance is a policy decision within a scope and revision, not a claim that a source is infallible. Rejection or “needs review” is also a disposition, not silent deletion. A projection must identify the accepted revision from which it was built so stale or filtered content can be detected.

## Engineering guidance and verification

1. **Make evidence coordinates replayable.** Store source identifier, immutable revision or content hash, section, and exact span. For a table, retain row identity and column headers; a bare cell value is insufficient.
2. **Version meaning and acceptance independently.** Record the ontology version, interpretation version, acceptance-policy version, decision actor, and accepted revision. A schema change need not rewrite the source assertion.
3. **Model qualified claims explicitly.** Valid time, transaction time, amount units, and the basis of an assertion often require an assertion or event node rather than an unqualified binary triple.
4. **Keep identity decisions separate.** Similar labels are candidates for review, not automatic `owl:sameAs` statements. Preserve merge and split rationale.
5. **Verify at the correct boundary.** Parsing tests contracts; evidence comparison tests attribution; ontology review tests interpretation; identity tests test reference resolution; projection diffs and query expectations test derivation. None substitutes for the others.
6. **Make projections disposable.** Rebuild them from accepted assertions and compare identifiers, values, provenance links, and revision markers. Search convenience never promotes a rejected candidate.

## Common mistakes and trade-offs

| Mistake | Consequence | Better decision |
|---|---|---|
| Convert every broader link to `rdfs:subClassOf` | Accidental type inference and inconsistent classes | Keep navigation and logical vocabularies distinct unless the universal reading holds. |
| Put extractor output directly into the accepted store | Fluent but unsupported claims become authoritative | Persist proposals, then apply versioned acceptance and dispositions. |
| Treat provenance as proof | A precise citation can still support the wrong interpretation | Check both evidence support and semantic mapping. |
| Edit projections to repair answers | Stores diverge and the fix cannot be replayed | Correct source interpretation or acceptance, then rebuild. |
| Maximize OWL expressiveness early | Harder review and potentially costly reasoning | Start with questions requiring inference; use simpler vocabularies where sufficient. |

The central trade-off is not “taxonomy **or** ontology.” It is the cost of formal commitment versus the benefit of required inference. Likewise, richly contextual assertion records cost more to model than flat triples but avoid losing scope, time, and evidence.

## Exercises

1. Classify “motorcycle is broader than vehicle” as SKOS navigation or OWL subsumption under two interpretations. **Expected outcome:** the SKOS statement relates concepts and entails no instance typing; only a separately justified class axiom supports “every motorcycle is a vehicle.”
2. A valid JSON extractor emits `Temporary accommodation limit $500`, while the cited row says `$1,200`. **Expected outcome:** contract correctness passes, evidence correctness fails, and no accepted assertion is created.
3. A search document omits `SA-017` but has the correct benefit and limit. **Expected outcome:** semantic content may be right, but projection correctness fails the required lineage contract; repair by rebuilding, not editing only the index.
4. Write the narrower counterpart of the example SKOS link and the inferred type statement for the RDFS example. **Expected outcome:** `tax:property-damage-mitigation skos:narrower tax:emergency-repairs`; `ins:provision-17 a ins:CoverageProvision` under RDFS entailment.

## Summary

- Taxonomies organize concepts; ontologies formalize meaning; RDF represents triples; a KG applies identities, vocabulary, and assertions to a purpose.
- SKOS broader–narrower organizes concept individuals. RDFS/OWL subsumption relates classes and supports instance-level inference.
- A source assertion reports evidence; an accepted assertion passes a versioned policy; a projection serves a workload.
- Semantic proposals and ontology interpretations make pre-acceptance meaning and mapping reviewable.
- Contract, evidence, semantic, identity, and projection checks answer different questions and must remain separate.

## References

- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, especially §§1–4. https://www.w3.org/TR/rdf11-concepts/
- **[STD-RDFS]** W3C, *RDF Schema 1.1*, §§2–4, including `rdfs:subClassOf`, domain, and range. https://www.w3.org/TR/rdf-schema/
- **[STD-SKOS]** W3C, *SKOS Simple Knowledge Organization System Reference*, §§1.3–1.5, 3, and 8. https://www.w3.org/TR/skos-reference/
- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview (Second Edition)*, §2 and the linked Primer’s class-hierarchy discussion. https://www.w3.org/TR/owl2-overview/
