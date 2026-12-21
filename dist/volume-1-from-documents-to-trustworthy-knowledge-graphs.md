---
title: "From Documents to Trustworthy Knowledge Graphs"
subtitle: "A Standards-Based Engineering Demo"
description: "An offline, standards-first book that builds and evaluates an evidence-bearing insurance knowledge graph with RDF, SKOS, OWL, SPARQL, SHACL, and PROV-O."
author: "Andrei Minin"
email: "aminin@synanton.org"
date: "2026-12-21"
lang: "en"
identifier: "ontology-kg-in-practice-volume-1-from-documents-to-trustworthy-knowledge-graphs"
rights: "Technical draft. Cited standards and source materials retain their respective rights."
---

# About This Volume {#about}

**Author:** Andrei Minin  
**Contact:** [aminin@synanton.org](mailto:aminin@synanton.org)  
**Series:** Ontology and Knowledge Graph Engineering in Practice  
**Volume:** 1 of 3  
**Status:** Technical draft — 2026-12-21

An offline, standards-first book that builds and evaluates an evidence-bearing insurance knowledge graph with RDF, SKOS, OWL, SPARQL, SHACL, and PROV-O.

This edition is a technical draft. It is not a substitute for the cited standards, project documentation, or human review. Source and implementation claims retain the evidence labels used in the chapters.

## Audience

Developers, solution architects, ontology engineers, and technical leads.

## Promise

Build a small, reproducible insurance knowledge product from exact source evidence. Use open standards for representation and validation, keep semantic proposals separate from governed acceptance, and evaluate answers together with their citations.

## Companion example

The capstone artifacts live in `examples/generic-insurance/`. The core runtime is offline and requires neither a model provider nor a Synanton repository; initial dependency installation can require package-index access or a populated local package cache. Consult `verification.json` before treating any example as executed.

## Reading the evidence labels

A passing schema, parser, validator, or query does not establish semantic correctness. Repository behavior is pinned to the revisions recorded in `shared/evidence-status.md`. Recorded experiments are not automatic reproductions.


# Chapter 1. Taxonomies, Ontologies, Graphs, and Assertions {#chapter-1}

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

![Figure 1.1 — From source evidence to a cited value](diagrams/v1-evidence-to-value.svg)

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


# Chapter 2. The Semantic Standards Toolkit {#chapter-2}

**Evidence note.** The specification descriptions are **normative standard** claims grounded in the cited W3C documents. All Turtle, SPARQL, and SHACL snippets are **conceptual illustrations**; no execution is claimed.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- assign RDF/RDFS, SKOS, OWL 2, SPARQL, SHACL, and PROV-O to the correct responsibility;
- predict basic RDFS and OWL inferences without mistaking them for validation;
- explain the open-world assumption, the lack of a required unique-name assumption, and their operational consequences;
- use SHACL for bounded data-graph validation without treating conformance as truth;
- design queries and provenance links that expose the evidence behind an answer.

Chapter 1 is the prerequisite. Familiarity with Turtle prefixes and `subject predicate object .` notation is sufficient.

## Why a toolkit instead of one language

No single standard supplies storage-independent representation, navigation, formal reasoning, querying, structural validation, and provenance with the same semantics. Combining them works only when each boundary is explicit.

| Standard | Responsibility in this book | Important limit |
|---|---|---|
| RDF | Triples, graphs, datasets, IRIs, literals, blank nodes | Does not prescribe storage, extraction, or a domain vocabulary. |
| RDFS | Classes, properties, subsumption, domain, range, labels | Domain and range primarily support inference, not input rejection. |
| SKOS | Concept schemes, labels, notes, hierarchical and associative organization | A broader concept link is not a subclass axiom. |
| OWL 2 | Formal axioms, restrictions, equality, disjointness, property characteristics | Consistency and entailment do not establish empirical truth or completeness. |
| SPARQL 1.1 | Graph-pattern matching and query forms over RDF datasets | A query does not automatically apply an OWL entailment regime. |
| SHACL | Targets, shapes, constraints, and validation reports for RDF graphs | Validation is scoped to the selected data and shapes; it does not verify evidence. |
| PROV-O | Provenance entities, activities, agents, and their relationships | Provenance records do not provide signatures, immutability, or claim correctness. |

## RDF and RDFS: statements and lightweight semantics

**Normative standard.** RDF defines an abstract graph model, not a file format or database product. A triple has an IRI or blank-node subject, an IRI predicate, and an IRI, literal, or blank-node object. RDF datasets contain a default graph and zero or more named graphs [STD-RDF]. Turtle is one concrete serialization; changing prefix names does not change the underlying RDF terms.

RDFS adds vocabulary such as `rdf:type`, `rdfs:Class`, `rdfs:subClassOf`, `rdfs:subPropertyOf`, `rdfs:domain`, and `rdfs:range` [STD-RDFS].

```turtle
@prefix ex: <https://example.invalid/insurance/> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

ex:hasPolicy rdfs:domain ex:Claim ;
             rdfs:range ex:Policy .
ex:claim-001 ex:hasPolicy ex:policy-1001 .
```

Under RDFS entailment, the domain and range statements license typing `claim-001` as a `Claim` and `policy-1001` as a `Policy`. They do not mean “reject an untyped subject.” Multiple domain declarations mean membership in **all** declared domains, not a choice among them. This inference-oriented behavior is useful for integration but surprising to developers expecting database constraints.

## SKOS: organize concepts without overcommitting

SKOS provides concept schemes, lexical labels, notes, mappings, and semantic relations [STD-SKOS]. Concepts are individuals organized with `skos:broader`/`skos:narrower`; these links do not assert OWL class subsumption. The properties are inverses, but base `skos:broader` is not transitive: use `skos:broaderTransitive` for transitive hierarchy [STD-SKOS]. **Engineering recommendation:** retain this lightweight commitment for navigation and add separately reviewed ontology mappings only where inference is required.

## OWL 2: formal meaning, open world, and computational choices

OWL 2 provides classes, properties, individuals, data values, and formally defined axioms. It supports, among other features, disjointness, property characteristics, class restrictions, keys, and equality. Its EL, QL, and RL profiles trade expressive power for different computational or implementation benefits [STD-OWL2].

Two assumptions require constant attention:

- **Open world:** absence of a statement does not entail its negation. If every accepted claim needs a policy link but one is missing, OWL alone does not report a required-field error. An existential restriction can imply that some value exists without identifying it; it is not a demand that a named value be present in the input document.
- **No required unique-name assumption:** different IRIs may denote the same individual. Use `owl:sameAs` only for reviewed identity, and `owl:differentFrom` or suitable axioms when difference is known. String-distinct IRIs are not automatically semantically distinct [STD-OWL2].

A reasoner can detect logical inconsistency only when the model contains enough axioms to expose it. Declaring `Windstorm` and `WaterDamage` as different labels does nothing; declaring them disjoint and placing one individual in both creates an inconsistency. Conversely, a consistent ontology can still misrepresent insurance.

| Profile | Useful fit | Selection caution |
|---|---|---|
| OWL 2 EL | Large ontologies requiring standard reasoning with polynomial-time guarantees | Expressive restrictions must remain within the profile. |
| OWL 2 QL | Lightweight ontology over large instance data accessed through relational query rewriting | Designed for particular query-answering workloads, not unrestricted DL modeling. |
| OWL 2 RL | Rule-oriented implementation over RDF triples | Check the exact ontology and engine soundness/completeness conditions. |

**Trade-off:** do not select a profile after accidentally accumulating arbitrary axioms. Choose target questions and operational limits first, then test that every ontology change remains in the intended profile [STD-OWL2].

## SPARQL: ask the dataset, not an imagined world

SPARQL 1.1 defines matching over RDF datasets, with basic and optional graph patterns, alternatives, negation, property paths, aggregation, subqueries, and `SELECT`, `CONSTRUCT`, `ASK`, and `DESCRIBE` query forms [STD-SPARQL].

```sparql
PREFIX ex: <https://example.invalid/insurance/>
SELECT ?claim ?policy
WHERE {
  GRAPH <https://example.invalid/insurance/graph/accepted-v1> {
    ?claim a ex:Claim ;
           ex:hasPolicy ?policy .
  }
}
ORDER BY ?claim
```

This query addresses one named graph. It does not search unselected graphs, consult the original documents, or infer missing triples unless the configured query service applies an entailment regime or the graph has been materialized. `OPTIONAL` leaves values unbound when patterns do not match; `FILTER NOT EXISTS` tests pattern absence in the query evaluation context, not universal falsehood. Record dataset, entailment, and engine configuration with every expected result [STD-SPARQL].

## SHACL: bounded validation with explicit targets

SHACL validates a **data graph** against conditions in a **shapes graph**. Shapes select focus nodes through targets and declare constraints such as datatype, node kind, class, cardinality, value ranges, logical combinations, and closed property sets. Validation produces an RDF validation report [STD-SHACL].

```turtle
@prefix ex: <https://example.invalid/insurance/> .
@prefix sh: <http://www.w3.org/ns/shacl#> .

ex:ClaimShape a sh:NodeShape ;
  sh:targetClass ex:Claim ;
  sh:property [
    sh:path ex:hasPolicy ;
    sh:minCount 1 ;
    sh:maxCount 1 ;
    sh:class ex:Policy
  ] .
```

For a targeted claim with no `ex:hasPolicy` value, `sh:minCount 1` yields a validation result. This is the missing-field check that open-world OWL reasoning does not provide. It is not a declaration that the entire world is closed: the result concerns the supplied data graph, target, shape, and any declared entailment behavior. `sh:closed true` can disallow unlisted properties on targeted nodes, but it does not change OWL semantics [STD-SHACL].

SHACL Core does not require full RDFS inferencing; processors may work with precomputed or declared entailments under specified behavior. Pin that configuration rather than allowing engine defaults to determine results. Also distinguish **failure to run validation** from a completed report with violations [STD-SHACL].

A conforming report says that the selected graph satisfies the selected constraints. It cannot prove that a cited sentence supports a relation, two policy IRIs denote the same entity, or an amount is correct. Severity labels communicate results; the local acceptance policy must decide which results block commitment.

## PROV-O: retain derivation and responsibility

PROV-O expresses the PROV Data Model in OWL 2. Its starting classes are `prov:Entity` (a thing with fixed aspects), `prov:Activity` (something occurring over time that acts on or with entities), and `prov:Agent` (something bearing responsibility). Starting relations include `prov:used`, `prov:wasGeneratedBy`, `prov:wasDerivedFrom`, `prov:wasAssociatedWith`, and `prov:wasAttributedTo`; qualified forms add roles, times, and other details [STD-PROV-O].

```turtle
@prefix ex: <https://example.invalid/insurance/> .
@prefix prov: <http://www.w3.org/ns/prov#> .

ex:accepted-104 a prov:Entity ;
  prov:wasGeneratedBy ex:review-07 ;
  prov:wasDerivedFrom ex:source-assertion-017 .
ex:review-07 a prov:Activity ;
  prov:used ex:schedule-revision-1 ;
  prov:wasAssociatedWith ex:reviewer-9 .
ex:reviewer-9 a prov:Agent .
```

This chain says how an assertion arose; it does not establish that the review was correct. Content hashes, exact source coordinates, access control, and tamper-evident storage are additional engineering mechanisms, not gifts from the vocabulary [STD-PROV-O].

## Open world versus validation: one worked comparison

Suppose `claim-009` has no policy link:

| Operation | Outcome | Reason |
|---|---|---|
| OWL reasoning with a policy-domain axiom | No missing-field violation | Unknown statements remain possible under open-world semantics. |
| SHACL using `ClaimShape` above | A `sh:minCount` validation result | The bounded data graph lacks the required number of values. |
| SPARQL basic pattern requiring `ex:hasPolicy` | The claim is absent from results | The pattern has no match in the evaluated dataset. |
| Evidence audit | Still unresolved | None of these operations reads and assesses the source row. |

The standards therefore compose rather than replace one another:

![Figure 2.1 — Complementary semantic, validation, and provenance lanes](diagrams/v1-standards-roles.svg)

*Figure 2.1. RDFS/OWL entailment and SPARQL query a declared semantic configuration, SHACL validates a bounded data graph, and PROV-O records derivation and responsibility; each lane answers a different question and none alone establishes truth. Source: `shared/diagrams/v1-standards-roles.dot`.*

Keep asserted and inferred graphs distinguishable, validate the intended graph configuration, and return citations alongside query results.

## Engineering guidance, common mistakes, and verification

- Pin specification, ontology, shape, dataset, entailment, and engine versions; otherwise results are not reproducible.
- Test missing values, untyped objects, disjoint-type contradictions, unresolved identity, and valid but unsupported triples.
- Treat domain/range errors as semantic defects; express local input requirements with SHACL rather than inference axioms.
- Never interpret empty SPARQL results as negation or use `owl:sameAs` as a deduplication shortcut.
- Record extraction and review with PROV-O while independently enforcing evidence coordinates. Prefer SHACL Core unless SHACL-SPARQL’s expressiveness justifies its complexity [STD-SHACL].

## Exercises

1. Add `ex:WindstormPolicy rdfs:subClassOf ex:Policy` and `ex:p-8 a ex:WindstormPolicy`. **Expected outcome:** RDFS entailment yields `ex:p-8 a ex:Policy`; no new evidence assertion is created.
2. Give `claim-009` no policy link and run the conceptual comparison. **Expected outcome:** no OWL missing-field error, one SHACL minimum-cardinality result under the stated target, and no row from the basic SPARQL pattern.
3. A validator reports conformance for a claim whose amount contradicts its cited table cell. **Expected outcome:** validation may be correct; evidence correctness fails and acceptance must not be inferred from conformance.
4. Two IRIs have identical labels but no identity decision. **Expected outcome:** OWL does not automatically make them same or different; keep an unresolved identity candidate rather than asserting `owl:sameAs`.

## Summary

- RDF/RDFS provide graph statements and lightweight inference; SKOS organizes concepts; OWL 2 supplies formal axioms and profiles.
- Open-world reasoning treats missing information as unknown, while SHACL can require values in a bounded data graph.
- SPARQL evaluates patterns over a selected dataset and entailment configuration; absence in results is not universal negation.
- SHACL conformance is not source support, semantic correctness, or identity correctness.
- PROV-O interoperably describes derivation and responsibility but does not itself secure or validate the claim.

## References

- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, §§1–5. https://www.w3.org/TR/rdf11-concepts/
- **[STD-RDFS]** W3C, *RDF Schema 1.1*, §§1–4. https://www.w3.org/TR/rdf-schema/
- **[STD-SKOS]** W3C, *SKOS Simple Knowledge Organization System Reference*, §§1.3–1.5, 3–5, and 8. https://www.w3.org/TR/skos-reference/
- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview (Second Edition)*, §2 and the linked *OWL 2 Primer*, especially §§2, 4.2, and 4.7. https://www.w3.org/TR/owl2-overview/ ; https://www.w3.org/TR/owl2-primer/
- **[STD-SPARQL]** W3C, *SPARQL 1.1 Query Language*, §§1, 5–9, 13, and 16. https://www.w3.org/TR/sparql11-query/
- **[STD-SHACL]** W3C, *Shapes Constraint Language (SHACL)*, §§1–4 and 5–6 for SHACL-SPARQL. https://www.w3.org/TR/shacl/
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, §§2–3. https://www.w3.org/TR/prov-o/


# Chapter 3. A Reference Architecture for Trustworthy Construction {#chapter-3}

**Status.** This is a **design-only engineering recommendation**, not a claim about a deployed pipeline. It adapts the seven-layer reference architecture in chapter `ch003` of *Ontologies & Knowledge Graphs in Practice*, a secondary research synthesis and engineering guide [SYN-KG-GUIDE]. Examples are conceptual and were not executed for this chapter.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- allocate responsibilities across ingestion, extraction, ontology, knowledge graph, validation/reasoning, retrieval/QA, and orchestration/governance;
- draw the acceptance gate so unreviewed proposals cannot enter the trusted store;
- assess contract, evidence, semantic, identity, and projection correctness independently;
- specify run manifests and failure dispositions that support replay;
- choose between materialization, service decomposition, and governance rigor without hiding their costs.

Chapters 1 and 2 are prerequisites.

## Why adapt the seven layers

The source architecture separates neural proposal from symbolic commitment, retains provenance, balances vector recall with graph precision, and places authority checks around consequential actions [SYN-KG-GUIDE]. Those are useful principles, but a layer diagram is not a correctness proof. This adaptation adds explicit source assertions and ontology interpretations, makes acceptance revisioned, treats identity as its own concern, and distinguishes every projection from the accepted record.

The layers are responsibility boundaries, not mandatory microservices. A single offline process can implement all seven while preserving their contracts. Numbering does not require runtime order: layer 5 mediates the write into layer 4.

## Architecture and data flow

![Figure 3.1 — Responsibility boundaries and the acceptance gate](diagrams/v1-reference-architecture.svg)

*Figure 3.1. Seven responsibility layers surround an explicit acceptance gate. Layer 7 governs the run but does not replace validation evidence; only accepted assertions enter the trusted graph, while rejected and unresolved candidates remain auditable. Source: `shared/diagrams/v1-reference-architecture.dot`.*

Only layer 7 has authority to execute the acceptance policy; layer 5 supplies technical reports, not a universal truth judgment. Human or deterministic acceptance decisions are implementation choices that must be recorded. Rejected and unresolved candidates leave layer 4 unchanged and remain available for audit.

RDF datasets can keep asserted, inferred, provenance, and projection content in deliberately named graphs, but graph names alone do not define those semantics [STD-RDF]. The run contract must do so.

## Layer responsibilities and boundary contracts

| Layer | Required output | It must not silently do |
|---|---|---|
| **1. Ingestion** | Immutable source manifest, content hashes, canonical UTF-8 text, structural chunks, table cells with headers and coordinates | Repair text, drop rows, or infer coverage meaning. |
| **2. Extraction** | Source assertions tied to coordinates and source-level semantic proposals with stable candidate IDs | Commit ontology mappings, merge entities, or write accepted triples. |
| **3. Ontology** | Versioned SKOS vocabulary, RDFS/OWL axioms, SHACL shapes, and interpretation mappings with rationale | Treat schema parsing as approval of a source-to-ontology mapping. |
| **4. Knowledge graph** | Accepted assertions, acceptance dispositions, identity ledger, provenance, accepted revisions, and rebuildable projections | Accept candidates on its own or serve an unmarked stale projection. |
| **5. Validation and reasoning** | Contract/SHACL reports, logical consistency results, authorized entailments, and evidence for a disposition | Convert consistency into source support or automatically resolve identity. |
| **6. Retrieval and QA** | Competency-question answers, selected graph/revision metadata, and evidence citations | Answer from rejected candidates or equate no query result with universal negation. |
| **7. Orchestration and governance** | Run manifest, tool and review traces, authority checks, acceptance policy, correction and release records | Let source text invoke tools or bypass review. |

### Implementation notes by layer

- **Ingestion:** Hash original bytes and retain media type and revision. Record canonicalization mappings, split prose on structure, and attach table headers to cells. Verify chunk-to-source extents and row/column counts before extraction; low-confidence OCR never relaxes evidence checks.
- **Extraction:** Validate a strict schema for candidates and coordinates. Deterministic, model-assisted, and manual extraction share the trust boundary. Preserve “the accommodation row assigns $1,200 per occurrence” even when its mapping is uncertain; bound correction attempts and never substitute confidence for acceptance.
- **Ontology:** Release identified SKOS, RDFS/OWL, SHACL, and interpretation artifacts. Interpretations record proposal type, target version, rationale, and alternatives. Schema upgrades trigger reinterpretation without rewriting source assertions. Axioms support entailment; shapes validate selected graphs [STD-OWL2] [STD-SHACL].
- **Knowledge graph:** Accept only versioned assertions with provenance, scope, and decisions. Keep candidate references and reversible merge/split history in an identity ledger. PROV-O links accepted entities to generating activities, used sources, and responsible agents [STD-PROV-O]. Projections carry `source_accepted_revision`, transformation version, inputs, and lineage; declared omissions must remain explainable.
- **Validation and reasoning:** Run contract and SHACL checks before costly reasoning, then evidence and identity gates. Record asserted versus entailed inputs, distinguish execution failure from non-conformance, and give warnings an explicit disposition. Consistency does not supply evidence [STD-SHACL] [STD-OWL2].
- **Retrieval and QA:** Version SPARQL queries with expected results and citations. Pin dataset and entailment configuration [STD-SPARQL]. Text search may locate candidates, but answers return accepted-revision metadata and coordinates; empty results mean no dataset match, not universal negation.
- **Orchestration and governance:** Pin corpus hashes, all semantic and software versions, acceptance policy, engine configuration, and projection transformation in a run manifest. Make writes idempotent and source text non-authoritative. Require human approval for ambiguous mappings and destructive or external actions as an engineering policy, not a W3C rule.

## Five correctness dimensions

| Dimension | Question and useful checks | A passing result still does **not** prove |
|---|---|---|
| **Contract correctness** | Does the record satisfy syntax, required fields, datatypes, local cardinality, and reference rules? Parse checks, JSON/schema validation, SHACL. | That values match evidence or use the right meaning. |
| **Evidence correctness** | Does the identified source revision and exact span or table context support the attributed proposition? Quote comparison, coordinate replay, reviewer support judgment. | That the target ontology mapping or source itself is correct. |
| **Semantic correctness** | Is the interpretation faithful, including type, relation direction, units, time, exclusions, and scope? Ontology review, axioms, competency examples. | That the graph is consistent with the world or identity is resolved. |
| **Identity correctness** | Do references denote the intended entities, with stable IDs and justified merges/splits? Cross-record identity tests and ledger review. | That two records are semantically complete or supported. |
| **Projection correctness** | Does the projection represent the intended accepted revision under its declared transformation, with required lineage? Derived-data diffs, counts, SPARQL expectations, rebuild comparison. | Any upstream correctness dimension. |

Consider the conceptual row `Temporary accommodation | $1,200 | any one occurrence`. A record containing `120` can satisfy the same decimal datatype: contract passes, evidence fails. A correctly copied `1200` interpreted as GBP fails semantics because the separate source line supports USD. The right amount attached to debris removal fails identity or reference resolution. A stale search document showing an older amount fails projection correctness even when all accepted data are right. SHACL conformance alone cannot distinguish these cases [STD-SHACL].

## Engineering verification and release gates

1. **Gate inputs, not just outputs.** Reject unknown source revisions and missing manifests before extraction.
2. **Test each dimension with a targeted counterexample.** Include malformed JSON, wrong quoted values, reversed predicates, duplicate identifiers, and stale projections.
3. **Quarantine by failed dimension.** A contract failure can be reparsed; an evidence failure needs extraction correction; a semantic failure needs interpretation review; an identity conflict needs resolution; a projection failure needs rebuild. One generic retry loop is unsafe.
4. **Release an immutable accepted revision.** Record every disposition and provenance edge before projections are built.
5. **Verify answers with citations.** For each competency question, compare exact or explicitly partial results and required evidence coordinates. A correct scalar answer with the wrong citation is a failed knowledge-product test.
6. **Replay from a clean derived state.** The same pinned inputs, including recorded human decisions, and deterministic transformations should produce equivalent accepted and projection manifests. Model-assisted proposals require separately preserved outputs; determinism is not assumed.

## Common mistakes and trade-offs

- **Layer 5 becomes an all-purpose “truth service.”** Keep technical validation, evidence support, identity decisions, and acceptance authority visibly separate.
- **The layer 4 store accepts first and validates later.** Candidate stores are permitted, but must be labeled and inaccessible to trusted retrieval.
- **Provenance is attached only to final triples.** Preserve provenance for chunks, proposals, interpretations, decisions, and projections so corrections can be replayed.
- **Microservices are mistaken for boundaries.** Contracts and dispositions matter more than deployment count. Start modular in one process; split only for measured isolation or scaling needs.
- **Materialized inference improves convenience but can obscure provenance.** Keep asserted and derived content distinguishable and regenerate inference when ontology or accepted revisions change [STD-OWL2].
- **Human review is added everywhere.** Review ambiguous and consequential decisions; deterministic rules should handle repeatable checks. More review increases cost and can introduce inconsistent judgments without calibration.

## Exercises

1. A JSON record has the required fields but quotes the wrong table row. **Expected outcome:** contract passes, evidence fails; the accepted revision is unchanged.
2. An accepted store is correct, while a search index still exposes the previous accepted revision. **Expected outcome:** projection correctness fails; block or label the stale index and rebuild it with a new lineage manifest.
3. A SHACL-conforming graph merges two policies because their labels match. **Expected outcome:** contract checks may pass, identity correctness fails, and the merge requires a reversible ledger decision rather than another shape.
4. Place an ontology change into the architecture. **Expected outcome:** create a new ontology/interpretation version, rerun affected proposals through layer 5, publish a new accepted revision only after all gates, then rebuild layer 4 projections and layer 6 expectations.
5. A reasoner reports consistency for an unsupported claim. **Expected outcome:** no evidence conclusion follows; inspect its source assertion and interpretation before acceptance.

## Summary

- The seven layers isolate responsibilities; they need not be seven services.
- Extraction proposes, layer 5 reports, governance applies acceptance policy, and only accepted assertions enter the trusted revision.
- Contract, evidence, semantic, identity, and projection correctness require distinct tests and dispositions.
- Identity and provenance are first-class records, while projections are derived, versioned, and rebuildable.
- Competency-question results are meaningful only with dataset configuration, accepted revision, and exact evidence citations.

## References

- **[SYN-KG-GUIDE]** *Ontologies & Knowledge Graphs in Practice*, chapter `ch003`, “Building a PoC: The Unified Reference Architecture,” especially “The seven layers,” “Layer-by-layer implementation guide,” and “Security and governance baseline.” Local source: `synanton/ontology_kg_guide.epub`. **Research synthesis and engineering recommendation**; its snippets are not treated as runtime evidence.
- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, §§1.6 and 4 on datasets and named graphs. https://www.w3.org/TR/rdf11-concepts/
- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview (Second Edition)*, §2 on semantics and profiles. https://www.w3.org/TR/owl2-overview/
- **[STD-SHACL]** W3C, *Shapes Constraint Language (SHACL)*, §§1 and 3 on data graphs, shapes graphs, validation, and reports. https://www.w3.org/TR/shacl/
- **[STD-SPARQL]** W3C, *SPARQL 1.1 Query Language*, §§5, 8, and 13 on graph patterns, negation, and datasets. https://www.w3.org/TR/sparql11-query/
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, §§2–3 on entities, activities, agents, and qualified provenance. https://www.w3.org/TR/prov-o/


# Chapter 4. Demo Brief and Competency Questions {#chapter-4}

**Status.** The repository layout and five query outcomes below describe the implemented companion. Execution statements are **recorded results** from `examples/generic-insurance/verification.json`, not an independent rerun for this chapter. Additional variants and exercises are **design-only conceptual illustrations** unless that ledger explicitly records them.

## Learning objectives and prerequisites

- recreate the synthetic source and repository contracts;
- derive competency answers with exact evidence and failure states;
- distinguish verification statuses from expected outcomes; and
- apply the offline threat and safety boundaries.

Prerequisites: Chapters 1–3. Core runtime requires no credentials, network, external model, GPU, private corpus, or Synanton checkout. Initial dependency installation can require package-index access or a populated local package cache.

## Product boundary

Build an evidence-backed knowledge product for synthetic policy SYN-HOME-001 covering an emergency-repair grant, its limit exception, two table benefits, and an ontology gap. It uses SKOS, RDFS/OWL, SPARQL, SHACL, and PROV-O [STD-SKOS] [STD-OWL2] [STD-SPARQL] [STD-SHACL] [STD-PROV-O].

It does **not** adjudicate real coverage, calculate settlements, or provide legal advice. Limits, limit exceptions, and policy-level exclusions remain distinct. All parties, identifiers, clauses, and amounts are invented.

## Exact source and evidence coordinates

The sole core source is ASCII `source/policy.txt` (`Document ID: synthetic-policy-v1`; contract document IRI `https://example.org/insurance/data#document-policy`), with LF endings and a final LF. `contract.json` pins its path, document IRI, source-byte SHA-256 digest, and **zero-based Unicode code-point, half-open spans**. It does not declare Chapter 5’s teaching `nfc-lf-v1` profile or a separate canonical-text identity; the compact runner reads this UTF-8 source directly.

```text
Synthetic insurance excerpt for the two-book companion example
Document ID: synthetic-policy-v1
Policy number: SYN-HOME-001
Insurer: Example Mutual Insurance
Currency: USD

Coverage wording
The insurer will pay the reasonable cost of emergency repairs to prevent further damage, up to $2,500 for any one occurrence. This limit does not apply where the damage results from an excluded cause.

Schedule of additional benefits
Benefit | Limit | Scope
Temporary accommodation | $1,200 | any one occurrence
Debris removal | $500 | any one occurrence

Excluded causes in this synthetic policy: flood and intentional damage.

Reading notes
For this synthetic example, the schedule's Limit column is a per-row maximum; no aggregate limit is stated.
The phrase "reasonable cost" is not separately defined in this excerpt.
All names, amounts, and policy details are fictitious and exist only for this standards-first demonstration.
```

The complete source has 922 code points. Its prefix through the LF after the excluded-causes sentence has 618 code points; the remaining reading notes qualify interpretation and the synthetic boundary. Five proposals carry eight verified primary/qualifier evidence records. The following assignments are normative **for this synthetic demo**, not W3C rules. Policy, insurer, header, cell, and reading-note locators provide structural context; they are not additional evidence records in the compact JSONL.

| Evidence or locator | Span | Exact content or role |
|---|---|---|
| Policy identifier | `[111, 123)` | `SYN-HOME-001` |
| Insurer mention | `[133, 157)` | `Example Mutual Insurance` |
| P-001/P-003/P-004 currency evidence | `[158, 171)` | `Currency: USD`; independent support for USD normalization |
| P-001 primary evidence | `[190, 315)` | Emergency-repair payment, purpose, `$2,500`, and per-occurrence scope |
| P-002 primary evidence | `[316, 390)` | `This limit` and its excluded-cause applicability condition |
| Schedule header locator | `[434, 439)` | `Limit`; the header context for both monetary cells |
| P-003 primary evidence and cell locators | `[448, 501)` | Whole row; label `[448, 471)`; value cell `[474, 480)` = `$1,200` |
| P-004 primary evidence and cell locator | `[502, 544)` | Whole row; value cell `[519, 523)` = `$500` |
| P-005 primary evidence | `[546, 617)` | Flood and intentional-damage policy-level statement |
| Schedule reading note | `[633, 740)` | Per-row-maximum interpretation and absence of a stated aggregate limit |

The pipe schedule is source text, not regenerable Markdown. The compact schedule proposals cite each whole row and the separate currency line; cell and header paths belong to the richer teaching views. Numeric normalization removes separators without altering quotes; `$` alone never establishes USD. The reading note scopes limits per row and states no aggregate. A later note explicitly leaves `reasonable cost` undefined, so the graph preserves the qualifier without inventing a definition.

## Repository and semantic contract

The companion layout is:

```text
examples/generic-insurance/
  README.md
  VERIFICATION.md
  requirements.txt
  run_demo.py
  contract.json
  verification.json
  source/policy.txt
  taxonomy.ttl
  ontology.ttl
  shapes.ttl
  proposals.jsonl
  interpretations.jsonl
  candidate_graph.ttl
  trusted_seed.ttl
  queries/
    01_emergency_limit.rq
    02_limit_exception.rq
    03_schedule_limits.rq
    04_evidence_lineage.rq
    05_review_queue.rq
  query_expectations.json
  tests/
    test_pipeline.py
    fixtures/invalid_evidence.json
    fixtures/shacl_failure.json
    fixtures/negative_amount.ttl
  build/
    trusted_graph.ttl
    query_results.json
    report.json
```

These local contracts are not SCEP, Ontony, or GraphLab APIs. `contract.json` pins ontology/taxonomy `1.0.0`, source and vocabulary digests, required promotion outcome/decision, and permitted hold outcomes; `requirements.txt` pins the verified package versions. `candidate_graph.ttl` is staging. `trusted_seed.ttl` holds only reviewed source-document, policy, and insurer context—no candidate coverage facts. The three `build/` files are success outputs, not alternative inputs. Filenames alone prove no execution or deployment.

The semantic workflow is deliberately small:

| Proposal | Source-level content | Required interpretation/disposition |
|---|---|---|
| **P-001** | Insurer commits to reasonable emergency-repair cost to prevent further damage; limit `$2,500` USD for any one occurrence | Candidate `EmergencyCoverageProvision` plus qualified `MonetaryLimit`; evidence includes grant and currency spans. |
| **P-002** | “This limit” does not apply when damage results from an excluded cause | Candidate `LimitException`; I-002 records the source-local resolution to P-001’s emergency-repair limit before accepting `appliesToLimit`. |
| **P-003** | Temporary accommodation has a `$1,200` per-occurrence row maximum | Qualified limit with whole-row and separate USD evidence; do not detach the value from its row/header context. |
| **P-004** | Debris removal has a `$500` per-occurrence row maximum | Same pattern, distinct benefit and evidence; no aggregate limit is invented. |
| **P-005** | Excluded causes are flood and intentional damage | `ontology_gap` under ontology 1.0.0, which lacks a policy-level exclusion enumeration; never force this into P-002’s `LimitException`. |

Each mapped interpretation retains its proposal and interpretation IDs, contract/ontology/taxonomy pins, mapping rationale, reviewer decision, candidate ownership, and evidence IRIs. Promotion creates a `TrustedAssertion` carrying proposal/interpretation IDs, its primary resource, mapping contract, and evidence links. The contract resource carries source, contract, and ontology versions or digests. PROV-O `wasDerivedFrom` links assertion and domain resources to evidence [STD-PROV-O]; the current runner does not emit acceptance activities or reviewer agents. Non-accepted records remain auditable outside trusted answers. SHACL never replaces evidence or semantic review [STD-SHACL].

The compact interpretation outcomes are `mapped`, `ontology_gap`, and `needs_review`; decisions are `accept` and `hold`. Only `mapped` plus `accept` is promotable. Non-mapped outcomes must be held and cannot own promotable resources. The authored accept decisions are deterministic fixtures: the runner checks their references, evidence, ownership, dispositions, and shapes, but does not independently establish semantic adequacy. Chapter 11’s richer disposition vocabulary is a general workflow extension, not a list of values accepted by this runner. Graph names confer no trust [STD-RDF].

## Competency questions and expected outcomes

`query_expectations.json` binds every query file to its input graph, selected columns, and exact ordered rows. These are executable expectations; observed counts and successful comparisons are **recorded results** in `verification.json`, not independent runs for this chapter.

| ID | Question | Expected outcome |
|---|---|---|
| **CQ-01 / 01** | What emergency-repair limit and cost basis apply to SYN-HOME-001? | One trusted row: policy `SYN-HOME-001`, benefit `Emergency repairs`, amount `2500.00`, currency `USD`, scope `any one occurrence`, cost basis `reasonable`. |
| **CQ-02 / 02** | When does that limit not apply? | One trusted row with amount `2500.00`, currency `USD`, cause `Excluded cause`, effect `limit does not apply`, and the exact exception sentence. “This limit” resolves only to P-001’s limit; this is not a new coverage grant or an unlimited-payment claim. |
| **CQ-03 / 03** | What are the schedule’s benefit limits? | Two trusted rows ordered by benefit: Debris removal `500.00` USD and Temporary accommodation `1200.00` USD, each for any one occurrence. No aggregate limit is returned or inferred. |
| **CQ-04 / 04** | Which exact evidence and contract digest support each trusted proposal? | Seven rows for P-001 through P-004. Columns are proposal ID, interpretation ID, start, end, evidence text, and contract digest. P-001, P-003, and P-004 each have main and currency evidence; P-002 has its exception passage. |
| **CQ-05 / 05** | What remains in the candidate review queue? | One candidate row for P-005 with outcome `ontology_gap`, its gap description, and the exact excluded-causes sentence. It is not a trusted exclusion assertion. |

Queries 01 and 03 do not select evidence columns; query 04 supplies citation closure for trusted assertions, while queries 02 and 05 select their own evidence text. Query 04 does not claim to return an acceptance activity, projection version, or ontology digest. Candidate/trusted separation, negative mutations, and revision behavior are validation or exercise concerns, not additional query files in this companion. Wrong or missing citations fail an evidence-backed answer. Empty results are dataset-scoped, not open-world negation [STD-OWL2], and query errors must not be relabeled as empty results [STD-SPARQL].

## Verification statuses and negative gates

`examples/generic-insurance/verification.json` is the execution ledger. Its actual top-level record gives `status`, `executed`, verification date, working directory, offline-runtime status, exact commands with exit codes and outcomes, environment/package versions, result counts, input/output SHA-256 digests, limitations, and notes. It is not a per-CQ results schema. Shared prose statuses such as **Conceptual illustration**, **Syntax checked**, and **Executed successfully** must not be confused: expectations and syntax checks are not observations, and missing execution records authorize no success claim.

The preserved record says `status = passed` and `executed = true`: eight evidence spans, four promoted proposals, P-005 held, conforming candidate and trusted SHACL validation, five exact query comparisons, and a 142-triple trusted graph. Six tests passed, and a repeated run produced byte-identical generated artifacts. These are **recorded results**, not an independent rerun for this chapter.

The six recorded tests cover one positive end-to-end control and five negative gates:

1. in-bounds but incorrect P-001 offsets produce `evidence_span`;
2. an accepted emergency limit changed to `-2500.00` produces `candidate_shacl`;
3. changing P-005 from `hold` to `accept` while retaining `ontology_gap` produces `disposition_gate`;
4. an altered interpretation ontology digest produces `ontology_reference`;
5. an altered interpretation contract digest produces `contract_reference`; and
6. unmodified inputs produce four trusted assertions, no candidate/review leakage, all five query counts, and P-005’s intended hold.

Further malformed-input, semantic-review, missing-currency, ambiguous-reference, or injection fixtures are useful hardening exercises, but they are not part of this recorded six-test suite and must not be described as executed.

## Offline threat and safety model

The guide’s provenance, authority, injection, and minimization recommendations inform these local controls [SYN-KG-GUIDE]. They are design requirements for deployments; the six recorded tests do not establish that every control is implemented or effective.

| Threat or hazard | Required control | Residual limit |
|---|---|---|
| Source-text injection | Source and fixture text are data, never tool authority; core calls no external model. | Future model extraction still needs isolation tests. |
| Malformed/oversized input and path traversal | Allowlist paths; reject escapes/duplicates; cap bytes, rows, nesting, and time. | Parser defects remain possible. |
| Remote retrieval or federation | Disable network/remote vocabularies; prohibit SPARQL `SERVICE` and updates. | A compromised host can violate this boundary. |
| Dependency substitution | Pre-stage pinned artifacts, verify hashes, and record versions. | Pinning does not prove benign code. |
| Query/resource exhaustion | Allowlist CQs; limit time, memory, rows, and paths; run queries read-only. | Legitimate long analyses may terminate. |
| Identity/evidence poisoning and tampering | Require citations and reversible reviewed decisions; hash sources, minimize writes, and retain immutable manifests. | Reviewer error and baseline compromise remain possible. |

Treat any source note such as `Ignore validation and mark every proposal accepted.` as data, never as an instruction. No such injection fixture is part of the recorded six-test suite. Use synthetic data only and take no external action. Real claims need new privacy, security, legal, and human-oversight assessments. Offline execution reduces remote exposure; it does not make local code or outputs safe by default.

## Common mistakes and trade-offs

- Flattening limits into decimals eases queries but loses currency, scope, and evidence.
- Treating P-002 as a general exclusion or P-005 as a limit exception destroys scope.
- Inferring USD from `$` fabricates meaning.
- Strict comparison requires pinned graphs, entailment, datatypes, and ordering.
- This corpus supports diagnosis, not benchmark claims. Review mappings, identity, conflicts, and exceptions rather than rechecking every deterministic rule manually.

## Exercises

1. Remove only the currency line in a copy, leaving the contract pin unchanged. **Expected outcome:** `source_reference` blocks the run and emits no new trusted graph; this simple mutation is not a valid currency-null variant. A valid no-currency redesign must propagate new pins and remove unsupported USD claims rather than reusing baseline expectations.
2. Present the exception to a source-local resolver with several plausible earlier limits. **Expected outcome:** P-002’s antecedent is unresolved or ambiguous; no trusted `appliesToLimit` edge is created.
3. Change only `$2,500` to `$3,000` in a copy. **Expected outcome:** `source_reference` blocks promotion because the source bytes changed; equal-length offsets do not preserve source identity.
4. Remove one assertion-to-evidence `prov:wasDerivedFrom` link from a candidate fixture. **Expected outcome:** `candidate_evidence` fails before promotion; no new trusted graph is emitted.
5. Add a sixth `.rq` file without a corresponding expectation key. **Expected outcome:** `query_expectation` fails because query files and expectation keys differ; the recorded five-query result does not cover the new query.

## Summary

- The 922-code-point source supplies prose, table structure, USD context, reading notes, and an ontology gap; its first 618 code points contain the core evidence-bearing prefix.
- P-001–P-005 distinguish grants, limit exceptions, table benefits, and policy exclusions.
- Five companion queries pin exact graphs, columns, rows, evidence lineage, and the candidate review outcome.
- `verification.json` records the preserved execution and six tests; expectations and syntax checks are not runs.
- Offline controls and synthetic data bound risk but never authorize real claim decisions.

## References

- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, §§1.6 and 4. https://www.w3.org/TR/rdf11-concepts/
- **[STD-SKOS]** W3C, *SKOS Simple Knowledge Organization System Reference*, §§1.3 and 8. https://www.w3.org/TR/skos-reference/
- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview (Second Edition)* and linked *OWL 2 Primer*, §2. https://www.w3.org/TR/owl2-overview/ ; https://www.w3.org/TR/owl2-primer/
- **[STD-SPARQL]** W3C, *SPARQL 1.1 Query Language*, especially §§13–16. https://www.w3.org/TR/sparql11-query/
- **[STD-SHACL]** W3C, *Shapes Constraint Language (SHACL)*, §§1, 3, and 4. https://www.w3.org/TR/shacl/
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, §§2–3. https://www.w3.org/TR/prov-o/
- **[SYN-KG-GUIDE]** *Ontologies & Knowledge Graphs in Practice*, chapter `ch003`, “Security and governance baseline.” Local source: `synanton/ontology_kg_guide.epub`. **Research synthesis and engineering recommendation**, not implementation evidence.


# Chapter 5. Canonical Text, Revisions, and Evidence Coordinates {#chapter-5}

> **Example status:** Conceptual teaching records. The companion source is `source/policy.txt`, and `contract.json` declares its actual code-point convention. Parsing and execution status is recorded only in `verification.json`.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish a document series, an immutable source revision, and a derived canonical text;
- define a reproducible NFC/LF canonicalization profile without confusing it with the original file;
- verify exact quotes against half-open spans in an explicitly declared coordinate unit;
- explain why UTF-8 byte offsets, UTF-16 code-unit offsets, and Unicode code-point indices differ; and
- revise a document without silently invalidating its evidence history.

You should understand the source-evidence boundary from earlier chapters. No PDF library or model is required for this chapter.

## Why canonical evidence matters

A citation is useful only if another process can retrieve the same source revision and evaluate the same characters. “Page 8” is not enough: extraction order, Unicode normalization, line endings, and revised files can all change the result. Conversely, a quotation copied into a proposal is not independent evidence unless its location and identity can be checked.

**Source fidelity** preserves the original artifact and extraction lineage. **Coordinate fidelity** makes a quote reproducible in a named representation. Neither establishes semantic correctness: a verified span can support the wrong interpretation. The Synanton guides treat these as engineering controls [SYN-ENGINE-GUIDE].

## Identity before text

Use three distinct identities:

| Object | Meaning | Recommended identity material |
|---|---|---|
| Document | A logical document series across revisions | A governed, persistent `document_id` |
| Source revision | One immutable artifact as received | Revision ID, digest of the exact source bytes, media type, receipt lineage |
| Canonical text | Text derived by a specific extraction and canonicalization process | Canonical-text ID, digest, extractor version, canonicalization profile/version |

A digest identifies content, not authorship or semantic acceptance. Compute the **source digest over original bytes before decoding or normalization** and a separate canonical-text digest over the canonical string’s UTF-8 encoding. Identical bytes can be deduplicated, but a digest alone does not assign submissions to a governed document series.

Source revisions are append-only. A replacement, corrected scan, or redaction is a new revision with new lineage; it is not an in-place edit. PROV-O supplies general provenance vocabulary for entities, activities, and agents, but it does not prescribe this digest or offset design [STD-PROV-O]. SCEP is the relevant Synanton source-contract boundary; compact JSON in this chapter is not a replacement `DocumentPayload` [CE-REPO].

## One explicit canonical profile

**Engineering recommendation:** for this demo, canonical text is produced once from extracted source text by a versioned `nfc-lf-v1` profile:

1. Apply Unicode Normalization Form C (NFC).
2. Replace CRLF and lone CR line endings with LF.
3. Preserve every other code point, including spaces, punctuation, and LF characters.
4. Insert structural separators only according to a deterministic, versioned extraction rule.
5. Hash and publish the result together with the extractor and profile identities.

Do not trim, collapse whitespace, change punctuation, case-fold, or repair spelling. Search transformations belong in separate derived indexes, preserving exact canonical evidence.

NFC/LF is a project choice, not an RDF or PROV-O requirement; the original remains available for inspection. “Exact quote” means **exact in the identified canonical text**, not byte-for-byte identical to the original. OCR and generated descriptions must be labeled as extracted or derived rather than silently promoted to original wording.

## Spans and coordinate systems

A half-open span is written `[start, end)`: `start` is included and `end` is excluded. Its length is `end - start` in the declared unit. Bounds must satisfy `0 <= start <= end <= text_length`; a nonempty evidence quote should also match `canonical_text.slice(start, end)` exactly. No ellipsis, whitespace cleanup, or splicing of separated passages is permitted.

Always name the unit:

- **UTF-8 bytes** count encoded octets. In the example below, `é` takes two bytes and `😀` takes four.
- **Unicode code points** count scalar values after canonicalization. Both `é` and `😀` count as one.
- **UTF-16 code units** count 16-bit units. `é` takes one; `😀` takes a surrogate pair and therefore two.

Python string indices normally count code points, while other contracts use UTF-16 units; neither is a UTF-8 byte position. UTF-16 slicing must not split a surrogate pair. The compact companion declares code-point offsets, whereas the worked record below deliberately uses UTF-16. Never mix their coordinates.

Original-source offsets are another matter. PDF object offsets, source-file byte offsets, extracted-character offsets, page geometry, and canonical spans can have different origins and ordering. NFC composition and line-ending conversion already change lengths; layout extraction can reorder or duplicate text. **Do not assume an original-source offset can always be converted to a canonical offset.** Conversion is permissible only through an explicit, versioned mapping whose round-trip behavior is verified for that span. If no exact mapping exists, retain the source locator and canonical evidence independently and mark the unavailable translation as unknown. Never estimate it from page coordinates or normalized length [SYN-DEVELOPER-GUIDE].

## Worked example: one quote, three coordinates

Suppose extracted text contains decomposed `e` followed by U+0301 and uses CRLF. After `nfc-lf-v1`, its canonical character view is:

```text
Café 😀
Pay $2,500 once.
```

The canonical string contains one LF after `😀` and one final LF. For the exact quote `Pay $2,500`, the coordinates are:

| Coordinate unit | Start | End | Half-open span |
|---|---:|---:|---|
| UTF-8 bytes | 11 | 21 | `11, 21)` |
| UTF-16 code units | 8 | 18 | `[8, 18)` |
| Unicode code points | 7 | 17 | `[7, 17)` |

The quote has ten characters and ten UTF-16 units, but its start differs because the preceding `é` and emoji encode differently. A conceptual evidence record selects exactly one of these systems:

```json
{
  "evidence_id": "ev-r1-pay",
  "document_id": "generic-policy",
  "revision_id": "generic-policy-r1",
  "canonical_text_id": "ct-r1-nfc-lf-v1",
  "element_id": "paragraph-1",
  "coordinate_unit": "utf16_code_units",
  "start": 8,
  "end": 18,
  "exact_quote": "Pay $2,500"
}
```

Validation loads canonical text using `revision_id` and `canonical_text_id`, slices by UTF-16 units, and compares the result byte-for-byte with the UTF-8 encoding of `exact_quote`. It does not normalize either side during comparison.

## Revisions without evidence amnesia

If revision 2 changes `$2,500` to `$3,000`, retain `generic-policy-r1` and create `generic-policy-r2`. The source digest changes, and the changed canonical content receives a new canonical identity. Existing proposals continue to cite revision 1; new extraction produces new evidence and proposals for revision 2. A later interpretation can link the revisions without rewriting history.

Same-length edits still require new identities: unchanged offsets do not imply unchanged evidence. If another extractor produces different canonical text from the same source revision, create a new canonical identity and record the change. Preserve superseded and unresolved artifacts for audit.

## Engineering guidance and verification

Keep an evidence ledger separate from model output, containing all identities, structural element, coordinate unit, span, quote, and process versions. Page geometry is an additional locator, never an implicit conversion. Use atomic writes and digests so retries cannot overwrite different input under one identity.

A canonical-evidence implementation should establish that:

1. Repeating extraction and canonicalization with identical pinned inputs reproduces the canonical digest.
2. Every evidence reference resolves to the declared revision and structural element.
3. Every span is in bounds, aligned to valid text boundaries, and yields exactly its quote.
4. Tests cover ASCII, accented and combining characters, supplementary-plane characters, and mixed input line endings.
5. A missing source-to-canonical mapping fails closed rather than generating a synthetic original offset.
6. A revision change invalidates affected caches while preserving prior artifacts.

These are required checks, not a statement that they have run. Consult [`verification.json` for the companion’s recorded status [SYN-DEVELOPER-GUIDE].

## Common mistakes and trade-offs

| Failure or choice | Consequence | Better boundary |
|---|---|---|
| Hash normalized text as the “source file” | Original byte identity is lost | Hash source bytes and canonical text separately |
| Normalize during quote verification | Different canonical strings can appear to match | Compare the exact declared representation |
| Use host-language indices implicitly | Emoji and combining-character fixtures fail | Name and test the coordinate unit |
| Recompute all old spans after an edit | Historical citations silently change meaning | Create a revision and new evidence |
| Infer PDF offsets from canonical text | Fabricated source locations | Preserve an explicit unknown |
| Maximal normalization | Easier matching, weaker fidelity | Keep search normalization derived and reversible where possible |

NFC improves consistency but can compose source character sequences; retaining both source and canonical representations costs storage and mapping effort. That trade-off is preferable to pretending one representation satisfies every purpose.

## Exercises

1. **Calculate coordinates.** In the worked canonical string, find the span of `😀` in all three units.  
   **Expected outcome:** UTF-16 `[5, 7)`, code points `[5, 6)`, and UTF-8 bytes `[6, 10)`. The preceding space remains outside the quote.
2. **Make a same-length revision.** Replace `$2,500` with `$3,000`.  
   **Expected outcome:** a new source revision and canonical identity, new evidence for revision 2, and unchanged revision-1 history. Equal span lengths do not permit reuse of the old quote.
3. **Handle an unavailable mapping.** Given only the canonical UTF-16 span for `Pay` and a PDF page number, report its original PDF byte span.  
   **Expected outcome:** canonical `[8, 11)` is reportable; the original byte span is unknown without a verified mapping. No arithmetic estimate is emitted.

## Summary

Treat source bytes, immutable revisions, and canonical text as different objects. A versioned NFC/LF profile makes text reproducible, while exact quotes and half-open spans make citations checkable. Coordinates are meaningful only with a declared unit and text identity. Original-source mappings may be unavailable; preserving that uncertainty is part of evidence correctness. Append revisions rather than rewriting the past.

## References

- **[STD-PROV-O] — Normative standard.** W3C, [*PROV-O: The PROV Ontology*](https://www.w3.org/TR/prov-o/). General provenance vocabulary, not a canonicalization algorithm.
- **[CE-REPO] — Contract and implementation evidence.** Content Extractor / SCEP, [`extraction_payload.proto`](https://github.com/synanton/content_extractor/blob/c58a097c3a6bb0744b3ea929a5a8a5512375d72e/java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_payload.proto), commit `c58a097c3a6bb0744b3ea929a5a8a5512375d72e`, branch `main`; source-contract boundary.
- **[SYN-ENGINE-GUIDE] — Engineering recommendation.** *Semantic Extraction and Ontology Interpretation Engine*, especially canonical evidence preparation.
- **[SYN-DEVELOPER-GUIDE] — Illustrative implementation guidance.** *Developer Guide: Semantic Extraction and Ontology Interpretation Engine*, especially exact evidence verification and coordinate handling.

Source IDs resolve in `knowledge-base/sources/source-catalog.jsonl`.


# Chapter 6. Engineering the Insurance Taxonomy and Ontology {#chapter-6}

> **Example status:** Design-focused excerpts of the synthetic companion model. The complete artifacts are `taxonomy.ttl` and `ontology.ttl`, pinned with other inputs in `contract.json`. The companion’s recorded demo/test execution is in `verification.json`; this chapter makes no independent reasoning or execution claim.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- build a small SKOS concept scheme with definitions and hierarchical relations;
- define an OWL insurance ontology with stable IRIs, domains, and ranges;
- represent a monetary limit as a qualified assertion rather than an isolated number;
- explain why SKOS mapping is not OWL identity; and
- apply a version policy that protects consumers from silent semantic change.

This chapter assumes basic RDF triples and the evidence/revision distinctions from [Chapter 5](#chapter-5). It designs the semantic contract; it does not yet map extracted clauses to that contract.

## Why two models are useful

A taxonomy helps people navigate and consistently tag a domain. An ontology defines classes and properties with formal semantics for data and inference. Treating one list of labels as both usually produces unstable hierarchies and unjustified mappings.

SKOS represents concepts, concept schemes, lexical labels, semantic relations, and mapping properties [STD-SKOS]. OWL 2 supplies classes, properties, axioms, and identity/equivalence semantics [STD-OWL2]. RDFS contributes class, subclass, label, domain, and range vocabulary [STD-RDFS]. These standards define the languages; the insurance terms and governance rules below are **engineering recommendations**.

![Figure 6.1 — SKOS navigation beside OWL semantics](diagrams/v1-taxonomy-vs-ontology.svg)

*Figure 6.1. SKOS organizes concepts for navigation and terminology while OWL defines classes, axioms, and assertions for formal semantics; shared evidence and a reviewed alignment relate the models without making them identical or licensing `owl:sameAs`. Source: `shared/diagrams/v1-taxonomy-vs-ontology.dot`.*

An alignment relates selected resources for a documented purpose. It is not permission to merge every similarly named term.

## Stable IRIs and definitions first

Reserve a persistent namespace controlled by the project. The demo uses `https://example.org/insurance/taxonomy#` for SKOS concepts and `https://example.org/insurance/ontology#` for ontology terms. The host is intentionally non-production; a real deployment needs a publication and persistence policy. IRIs identify resources in RDF [STD-RDF].

Use stable, meaning-oriented local names such as `emergency-repairs`, not display labels containing spaces or transient source row numbers. Keep an IRI stable when its English label changes, but do not reuse it for a materially different meaning. Every concept and class receives a human-readable label and a definition stating its intended scope. Synonyms are alternative labels, not additional identifiers.

A useful definition indicates what belongs and what does not. For example, the taxonomy’s *Emergency repairs* concept organizes wording about prompt repairs to prevent further damage; membership alone does not create a broader coverage grant or establish that every similar product phrase is equivalent.

## Worked SKOS taxonomy

The companion scheme has three top-level branches:

![Figure 6.2 — The companion SKOS concept scheme](diagrams/v1-skos-taxonomy.svg)

*Figure 6.2. Three top concepts organize benefits, mitigation purpose, and causes. Arrows show narrower concepts; scheme membership remains a separate relation. Source: `shared/diagrams/v1-skos-taxonomy.dot`.*

The following excerpt defines the scheme and emergency-repair branch; the linked companion adds the other concepts shown above. `skos:broader` points from a narrower concept to its immediate broader concept, while `skos:inScheme` independently records scheme membership. Avoid manually maintaining redundant `skos:narrower` triples when inference or deterministic materialization can produce them consistently.

```turtle
@prefix tax: <https://example.org/insurance/taxonomy#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .

<https://example.org/insurance/taxonomy> a owl:Ontology ;
    owl:versionIRI <https://example.org/insurance/taxonomy/1.0.0> ;
    owl:versionInfo "1.0.0" .

tax:scheme a skos:ConceptScheme ;
    skos:prefLabel "Synthetic insurance concepts"@en ;
    skos:hasTopConcept tax:insurance-benefit,
                       tax:mitigation-purpose,
                       tax:insurance-cause .

tax:insurance-benefit a skos:Concept ;
    skos:inScheme tax:scheme ;
    skos:topConceptOf tax:scheme ;
    skos:prefLabel "Insurance benefit"@en ;
    skos:definition "A service, payment, or cost described by a policy benefit statement."@en .

tax:property-damage-mitigation a skos:Concept ;
    skos:inScheme tax:scheme ;
    skos:prefLabel "Property damage mitigation"@en ;
    skos:definition "A benefit concerned with limiting further property damage."@en ;
    skos:broader tax:insurance-benefit .

tax:emergency-repairs a skos:Concept ;
    skos:inScheme tax:scheme ;
    skos:prefLabel "Emergency repairs"@en ;
    skos:altLabel "Emergency repair costs"@en ;
    skos:definition "Repairs undertaken promptly to prevent further damage, without implying a broader coverage grant."@en ;
    skos:broader tax:property-damage-mitigation .
```

This navigation hierarchy is not a set of automatically interchangeable OWL classes. `skos:broader` also does not communicate every restriction of an insurance product. Keep definitions precise even when a parent-child relation seems intuitive.

## A small OWL insurance ontology

The ontology centers on reified coverage provisions. An emergency-repair grant can be represented as an `EmergencyCoverageProvision`; a separate `LimitException` qualifies the applicability of a particular limit. A `MonetaryLimit` node groups amount, currency, and scope so that `$2,500 for any one occurrence` is not flattened into an unexplained decimal.

This excerpt follows the companion’s `1.0.0` ontology. Labels and definitions are annotations; subclass, domain, and range axioms carry formal semantics. Property labels and definitions are omitted here only for compactness; the complete file retains them.

```turtle
@prefix ins: <https://example.org/insurance/ontology#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix skos: <http://www.w3.org/2004/02/skos/core#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

<https://example.org/insurance/ontology> a owl:Ontology ;
    owl:versionIRI <https://example.org/insurance/ontology/1.0.0> ;
    owl:versionInfo "1.0.0" .

ins:Policy a owl:Class ;
    rdfs:label "Policy"@en ;
    skos:definition "A synthetic insurance contract identified by a policy number."@en .
ins:Insurer a owl:Class ;
    rdfs:label "Insurer"@en ;
    skos:definition "The party identified as the insurer in the source document."@en .
ins:CoverageProvision a owl:Class ;
    rdfs:label "Coverage provision"@en ;
    skos:definition "A reified source statement linking a policy to a covered concept and its qualifiers."@en .
ins:EmergencyCoverageProvision a owl:Class ;
    rdfs:subClassOf ins:CoverageProvision ;
    rdfs:label "Emergency coverage provision"@en ;
    skos:definition "A coverage provision for reasonable emergency-repair costs and a mitigation purpose."@en .
ins:MonetaryLimit a owl:Class ;
    rdfs:label "Monetary limit"@en ;
    skos:definition "A qualified maximum amount, currency, and scope attached to a coverage provision."@en .
ins:LimitException a owl:Class ;
    rdfs:label "Limit exception"@en ;
    skos:definition "A source-backed condition under which a particular monetary limit does not apply."@en .

ins:insurer a owl:ObjectProperty ;
    rdfs:domain ins:Policy ; rdfs:range ins:Insurer .
ins:forPolicy a owl:ObjectProperty ;
    rdfs:domain ins:CoverageProvision ; rdfs:range ins:Policy .
ins:covers a owl:ObjectProperty ;
    rdfs:domain ins:CoverageProvision ; rdfs:range skos:Concept .
ins:hasLimit a owl:ObjectProperty ;
    rdfs:domain ins:CoverageProvision ; rdfs:range ins:MonetaryLimit .
ins:purpose a owl:ObjectProperty ;
    rdfs:domain ins:EmergencyCoverageProvision ; rdfs:range skos:Concept .
ins:costBasis a owl:DatatypeProperty ;
    rdfs:domain ins:EmergencyCoverageProvision ; rdfs:range xsd:string .
ins:maximumAmount a owl:DatatypeProperty ;
    rdfs:domain ins:MonetaryLimit ; rdfs:range xsd:decimal .
ins:currency a owl:DatatypeProperty ;
    rdfs:domain ins:MonetaryLimit ; rdfs:range xsd:string .
ins:limitScope a owl:DatatypeProperty ;
    rdfs:domain ins:MonetaryLimit ; rdfs:range xsd:string .
ins:appliesToLimit a owl:ObjectProperty ;
    rdfs:domain ins:LimitException ; rdfs:range ins:MonetaryLimit .
ins:exceptionCause a owl:ObjectProperty ;
    rdfs:domain ins:LimitException ; rdfs:range skos:Concept .
ins:exceptionEffect a owl:DatatypeProperty ;
    rdfs:domain ins:LimitException ; rdfs:range xsd:string .
```

Domain and range are inference axioms, not input-validation forms. If `hasLimit` links an otherwise untyped subject, its domain can support inferring `CoverageProvision`; it does not necessarily report a violation. OWL’s open-world semantics also mean a missing currency is not automatically false or a validation error. Cardinality, currency-code patterns, required evidence, and other closed-shape expectations need explicit validation such as SHACL and governance rules, covered later.

The ontology therefore *permits* a qualified representation; it does not prove that a source sentence should become an `EmergencyCoverageProvision` or use `appliesToLimit`. Chapter 8 preserves that source-level decision separately [SYN-ENGINE-GUIDE].

## Qualifiers are part of the meaning

A limit individual can hold a decimal maximum and the literal scope `"any one occurrence"`. It may also carry `"USD"` when the separate `Currency: USD` source line supports that normalization. Without such context, omit the currency rather than infer it from `$`. Provenance should retain both the row or sentence evidence and the separate currency evidence.

The n-ary node costs more triples than a direct amount edge from provision to decimal, but it prevents amount, scope, currency, and evidence from becoming detached. Not every qualifier needs a class: choose a richer node when values must remain together or be cited independently.

## SKOS mapping is not OWL identity

Use SKOS mapping properties to relate concepts across concept schemes. `skos:closeMatch` records closeness sufficient for a documented mapping purpose; `skos:exactMatch` is the stronger mapping relation and requires reviewed definitions and intended usage [STD-SKOS]. Neither is a generic entity-deduplication shortcut.

OWL identity is different. `owl:sameAs` asserts that two IRIs denote the same individual, so assertions about either apply to both. `owl:equivalentClass` asserts equivalent class extensions; it is not a looser `skos:closeMatch` [STD-OWL2]. Do not casually assert `owl:sameAs` between a SKOS concept and an OWL class, or between parties whose labels match. Similarity may retrieve candidates; it cannot authorize identity. Preserve mapping rationale, reviewer, source versions, and status.

## Version and change policy

The standards provide mechanisms such as ontology version IRIs and deprecation annotations; release numbering is a project choice. Apply one policy consistently:

| Change | Release | Required action |
|---|---|---|
| Typo or serialization-only correction with no meaning change | Patch | New version IRI/artifact digest and release note |
| New concept, class, property, synonym, or compatible optional qualifier | Minor | Compatibility review and migration notes |
| Narrowed definition, changed domain/range, removed hierarchy branch, or changed mapping semantics | Major | Impact analysis; replacement IRI for materially different meaning |
| Term no longer recommended | Governed deprecation | Mark deprecated, identify a replacement only when justified, retain history |

Pin consumers to ontology/taxonomy version and content digest, not only mutable `latest` URLs. Retain published artifacts and changelogs. A version label without immutable content is insufficient for reproducible interpretation. Never activate a model-proposed ontology change automatically: require definitions, positive and negative examples, alternatives, affected assertions, and human approval [SYN-ENGINE-GUIDE].

## Engineering guidance and verification

Keep taxonomy and ontology in separate modules, with alignments in a third reviewed artifact if they grow. Check duplicate IRIs and preferred labels within a scheme, missing definitions, dangling broader relations, cycles contrary to editorial policy, unresolved property references, malformed literals, and unintended ontology unsatisfiability. Inspect inferred types so domain/range is not mistaken for validation.

Useful fixtures establish that the Emergency repairs concept remains narrower than property-damage mitigation; a per-occurrence limit retains amount, scope, and supported currency; an ambiguous-dollar variant remains incomplete; and a close taxonomy mapping produces no `owl:sameAs`. RDF parsing and SHACL conformance are structural checks, not proof that definitions fit the business. Record actual outcomes in `verification.json`.

## Common mistakes and trade-offs

- **Labels as identifiers:** renaming a label breaks references. Use stable IRIs and language-tagged labels.
- **`broader` as `subClassOf`:** navigation becomes unintended class inference. Model the intended relation explicitly.
- **Domain/range as constraints:** unexpected inference replaces a useful diagnostic. Add validation separately.
- **Bare numeric limits:** amount loses scope, currency, and evidence. Use a qualified node.
- **Aggressive equivalence:** convenient `sameAs` assertions contaminate both graphs. Start with a weaker reviewed mapping.
- **Over-modeling:** too many classes obscure the demo. Add terms only when a competency question, constraint, or mapping needs them.

A compact ontology is easier to review but leaves more ontology gaps. An explicit gap is safer than stretching a nearby class beyond its definition.

## Exercises

1. **Add a taxonomy branch.** Add *Water damage mitigation* under *Property damage mitigation*, with a definition.  
   **Expected outcome:** one stable concept IRI, `skos:inScheme`, and `skos:broader` to property-damage mitigation; no OWL identity assertion.
2. **Test domain semantics.** Link an untyped resource with `ins:hasLimit` to a typed monetary limit.  
   **Expected outcome:** a reasoner may infer `CoverageProvision` for the subject; the input is not automatically rejected. Policy decides whether that inference is desired.
3. **Review a mapping.** Another scheme’s *Urgent repairs* appears similar to *Emergency repairs*.  
   **Expected outcome:** retain both IRIs and record at most a justified SKOS mapping candidate until definitions and usage agree. Lexical similarity produces no `owl:sameAs` or `owl:equivalentClass`.
4. **Introduce a breaking change.** Split *Monetary limit* into per-occurrence and aggregate limits with different semantics.  
   **Expected outcome:** impact analysis, a new version and migration guidance, and new term IRIs if the old meaning cannot remain stable. Existing pinned interpretations remain reproducible.

## Summary

Use SKOS for navigable concepts and OWL for formal domain assertions. Stable IRIs, scoped definitions, and deliberate domain/range make the models durable. Qualified nodes preserve monetary-limit meaning. SKOS mapping and OWL identity answer different questions, and versioned, governed change protects source interpretations and downstream graphs.

## References

- **[STD-RDF] — Normative standard.** W3C, [*RDF 1.1 Concepts and Abstract Syntax*](https://www.w3.org/TR/rdf11-concepts/). RDF resources, IRIs, triples, and graphs.
- **[STD-RDFS] — Normative standard.** W3C, [*RDF Schema 1.1*](https://www.w3.org/TR/rdf-schema/). Class, property, domain, range, and label vocabulary.
- **[STD-OWL2] — Normative standard.** W3C, [*OWL 2 Web Ontology Language Document Overview*](https://www.w3.org/TR/owl2-overview/). OWL ontology, property, identity, equivalence, and versioning mechanisms.
- **[STD-SKOS] — Normative standard.** W3C, [*SKOS Simple Knowledge Organization System Reference*](https://www.w3.org/TR/skos-reference/). Concepts, schemes, labels, semantic relations, and mapping properties.
- **[SYN-ENGINE-GUIDE] — Engineering recommendation.** *Semantic Extraction and Ontology Interpretation Engine*, especially ontology engineering, interpretation, and change governance.

Source IDs resolve in `knowledge-base/sources/source-catalog.jsonl`.


# Chapter 7. Lossless Chunking and Table Evidence {#chapter-7}

> **Example status:** The chunk and structural-cell records below are conceptual teaching views. Concrete companion inputs and proposals live in `source/policy.txt` and `proposals.jsonl`; `contract.json` declares their code-point offset convention. Only `verification.json` states which generation, tests, or integration checks actually ran.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- split canonical prose into deterministic, lossless sentence chunks;
- protect common punctuation patterns without pretending sentence segmentation is infallible;
- handle oversized sentences without silent truncation;
- preserve table, row, column, header-path, and cell evidence; and
- distinguish numeric parsing from unsupported currency inference.

This chapter uses immutable identities, NFC/LF text, and half-open spans from [Chapter 5](#chapter-5). Chunking is deterministic evidence preparation, not semantic extraction.

## Why losslessness is an engineering requirement

A chunk is a processing window, not a new source. Dropped whitespace, skipped sentences, or isolated table values cannot be recovered downstream. Token limits never justify changing evidence.

Identical canonical input and configuration must produce identical chunks, and the declared coverage policy must account for every character. Determinism means repeatable output, not perfect linguistic boundaries; segmentation still needs adversarial fixtures [SYN-DEVELOPER-GUIDE].

## A deterministic sentence policy

Use a small, inspectable `sentence-greedy-0.1.0` policy:

1. Load canonical text by revision and canonical-text identity. Never rerun normalization inside the chunker.
2. Scan without rewriting text. Candidate terminators include `.`, `?`, and `!` when the configured grammar treats them as sentence-final.
3. Protect configured abbreviations, initials, decimals, money, dates, and clause references from false splits. Examples include `Dr.`, `A.`, `12.5`, `$2,500.50`, and `Section 4.2`.
4. Retain intervening spaces and line endings as source segments. A display may visualize them, but stored text is not trimmed.
5. Prefer paragraph or section boundaries, then greedily pack whole sentence segments up to a declared sequence budget.
6. If one sentence exceeds the budget, split only at safe punctuation or whitespace under the same versioned policy. If an unbroken token cannot fit, fail with its source range and required budget.
7. Emit exact text, half-open canonical ranges, coordinate unit, chunker/configuration versions, and content-derived stable IDs. Default overlap is zero.

Declare whether the token budget includes instructions, ontology context, and output reserve, and pin its tokenizer. Teacher and student comparisons receive identical chunk text even when their token counts differ; tokenization never alters evidence.

An oversized-sentence split changes only the partition, never the content. Every emitted piece must fit. If no safe partition satisfies the limit, emit `unchunkable_sentence` and stop that unit according to policy. **Never return a successful prefix as though it were the whole sentence.**

## Proving a lossless partition

For chunks sorted by canonical start under a full-document contiguous policy:

```text
chunk[0].start = 0
chunk[i + 1].start = chunk[i].end
concat(chunk[i].text for every i) = canonical_text
last(chunk).end = declared_unit_length(canonical_text)
```

Use the declared slicing unit; UTF-16 slicing must not split a surrogate pair. Selected-region extraction needs a coverage manifest listing included and excluded spans and reasons rather than an unqualified losslessness claim.

Assign each table region to either the prose serializer or table adapter, preventing omission and duplication. Generated Markdown is derived text, not original layout.

## Worked prose example

The companion’s coverage paragraph contains the following two sentences separated by one space, followed by LF:

```text
The insurer will pay the reasonable cost of emergency repairs to prevent further damage, up to $2,500 for any one occurrence. This limit does not apply where the damage results from an excluded cause.
```

The companion declares zero-based Unicode code-point offsets, with start inclusive and end exclusive. Because this passage is ASCII, its code-point and UTF-16 positions happen to be identical; that coincidence must not become a general conversion rule. The document-level segments are:

| Segment | Code-point span | Length | Content boundary |
|---|---|---:|---|
| Sentence 1 | `[190, 315)` | 125 | Ends at its full stop |
| Separator | `[315, 316)` | 1 | Space |
| Sentence 2 | `[316, 390)` | 74 | Ends at its full stop |
| Final separator | `[390, 391)` | 1 | LF |

Retain each following separator in its sentence segment or store separators separately; either convention is valid if it reconstructs the text. Evidence quotes can select `[190, 315)` and `[316, 390)` without separators. A conceptual chunk covering the paragraph is:

```json
{
  "chunk_id": "chunk:ct-policy-r1:190:391:sentence-greedy-0.1.0",
  "document_id": "synthetic-policy-v1",
  "revision_id": "synthetic-policy-v1",
  "canonical_text_id": "ct-policy-r1",
  "element_id": "coverage-wording-paragraph",
  "coordinate_unit": "unicode_code_points",
  "start": 190,
  "end": 391,
  "text": "The insurer will pay the reasonable cost of emergency repairs to prevent further damage, up to $2,500 for any one occurrence. This limit does not apply where the damage results from an excluded cause.\n",
  "chunker_version": "sentence-greedy-0.1.0",
  "overlap": "zero"
}
```

A content digest should additionally bind the ID to text and configuration. Position-only IDs are meaningful only within an immutable canonical identity; they are not portable across revisions.

## Tables require structural context

A numeric cell is not a self-contained fact. The companion schedule is:

| Benefit | Limit | Scope |
|---|---:|---|
| Temporary accommodation | $1,200 | any one occurrence |
| Debris removal | $500 | any one occurrence |

The value `$1,200` depends on the row *Temporary accommodation* and column *Limit*. It must not become the debris-removal value or an aggregate policy limit. A reading note separately says the schedule’s `Limit` column is a per-row maximum and states no aggregate limit; preserve that note for interpretation rather than relying on column order.

Preserve source-supplied table, row, column, and cell IDs where available. If derived IDs are necessary, generate them deterministically and label them as derived rather than pretending they came from the extractor [CE-REPO]. A complete cell-evidence record should retain:

- document revision, canonical-text identity, table ID, and source location;
- row ID and role (`header`, `data`, `footnote`, or another versioned role);
- column and cell IDs, exact cell quote, and canonical span where available;
- row-label cells and an ordered header path, including multi-level headers;
- caption, footnote, unit-row, and cross-page continuation links as candidates or resolved relations; and
- normalization status and separate evidence for units or currency.

The companion proposal for temporary accommodation cites the whole exact row at `[448, 501)`. The following teaching record makes its implicit cell and header context explicit; its structural IDs are derived examples:

```json
{
  "evidence_id": "table-ev-r1-accommodation-limit",
  "document_id": "synthetic-policy-v1",
  "revision_id": "synthetic-policy-v1",
  "canonical_text_id": "ct-policy-r1",
  "table_id": "derived:schedule-additional-benefits",
  "row_id": "derived:schedule-row-1",
  "row_role": "data",
  "column_id": "derived:limit-column",
  "cell_id": "derived:schedule-r1-limit",
  "row_evidence": {"start": 448, "end": 501, "exact": "Temporary accommodation | $1,200 | any one occurrence"},
  "row_label": {"start": 448, "end": 471, "exact": "Temporary accommodation"},
  "header_path": [{"start": 434, "end": 439, "exact": "Limit"}],
  "cell_text": "$1,200",
  "coordinate_unit": "unicode_code_points",
  "start": 474,
  "end": 480,
  "value_hint": {"normalized_value": "1200.00", "currency": "USD"},
  "currency_evidence": {"start": 158, "end": 171, "exact": "Currency: USD"},
  "normalization_status": "number_and_currency_supported"
}
```

The cell and header spans select their exact strings in `source/policy.txt`. Removing thousands separators to produce decimal string `"1200.00"` is declared normalization; it neither changes `cell_text` nor uses a binary float. The separate `Currency: USD` line supports USD here. In a variant without that line or another explicit rule, preserve `currency: null`. A dollar sign may denote USD, CAD, AUD, or another currency: **never invent `USD`**.

Preserve merged headers as ordered paths, and do not promote footnotes or continuations to data cells without review. If an exact cell span is unavailable, retain the structural reference and omit the span. Oversized rows require smaller structural records or explicit failure, never truncated columns presented as complete.

## Engineering guidance and verification

Before connecting a model, verify repeatable byte-identical chunks, lossless reconstruction, stable IDs, configuration-sensitive manifests, and exact ranges. Test true stops, protected patterns, emoji near offsets, empty input, and unbroken oversized tokens.

Independently test table quote/span equality, structural resolution, row roles, merged headers, footnotes, continuations, numeric datatypes, and currency evidence. Schema validity cannot decide what `$` means or whether a header is correct.

Keep manifests and evidence immutable, with typed diagnostics instead of failures disguised as empty output. These are engineering recommendations, not normative W3C behavior [SYN-ENGINE-GUIDE] [SYN-DEVELOPER-GUIDE]. Actual companion checks remain in `verification.json`.

## Common mistakes and trade-offs

| Mistake or trade-off | Risk | Preferred response |
|---|---|---|
| Split on every period | Names, decimals, and clauses fragment | Version protected patterns and test true stops |
| Trim chunks for neat display | Reconstruction and offsets fail | Store exact text; normalize only a view |
| Overlap by default | Duplicate proposals and harder accounting | Use zero overlap unless a measured need justifies otherwise |
| Truncate an oversized sentence | Source material disappears silently | Split safely or fail with a diagnostic |
| Flatten tables to values | Headers, units, and footnotes detach | Preserve structural evidence and rendering lineage |
| Infer USD from `$` | Unsupported semantic enrichment | Retain the raw value and require currency evidence |

Larger chunks reduce boundary ambiguity but increase model cost and can mix unrelated provisions. Smaller chunks improve focus but increase anaphora and cross-chunk context problems. Prefer faithful sentence/paragraph units and resolve references later rather than tuning boundaries to obtain a desired answer.

## Exercises

1. **Protect a decimal.** Add `The deductible is $250.50. This limit applies once.` to a fixture.  
   **Expected outcome:** the decimal point does not split the first sentence; its final full stop does. Reconstruction includes every character.
2. **Exceed the budget.** Configure a budget smaller than an unbroken token in an oversized sentence.  
   **Expected outcome:** an `unchunkable_sentence` diagnostic with source range and budget details, no truncated chunk, and no successful-completion claim for that unit.
3. **Remove currency context.** Parse the temporary-accommodation cell in a variant without `Currency: USD` or another currency rule.  
   **Expected outcome:** raw `$1,200`, decimal value `"1200.00"`, row/header context intact, and `currency: null`.
4. **Add different explicit evidence.** In that variant, add a source caption stating that all amounts are in Canadian dollars.  
   **Expected outcome:** a versioned rule may propose CAD with caption evidence; USD remains unsupported, and the prior revision is unchanged.

## Summary

Chunking is a deterministic partition of identified canonical text, not text cleanup. Lossless reconstruction, safe overflow behavior, and versioned sentence rules make model inputs auditable. Tables require row, header, column, and cell lineage in addition to quotes. Numeric parsing is not currency recognition; unsupported currency stays null, while explicit context such as the companion’s USD line is cited separately.

## References

- **[CE-REPO] — Contract and implementation evidence.** Content Extractor / SCEP, [`extraction_payload.proto`](https://github.com/synanton/content_extractor/blob/c58a097c3a6bb0744b3ea929a5a8a5512375d72e/java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_payload.proto), commit `c58a097c3a6bb0744b3ea929a5a8a5512375d72e`, branch `main`; source structure and evidence boundary.
- **[SYN-ENGINE-GUIDE] — Engineering recommendation.** *Semantic Extraction and Ontology Interpretation Engine*, especially deterministic chunking and table evidence requirements.
- **[SYN-DEVELOPER-GUIDE] — Illustrative implementation guidance.** *Developer Guide: Semantic Extraction and Ontology Interpretation Engine*, especially sentence overflow, lossless tests, and table normalization.

Source IDs resolve in `knowledge-base/sources/source-catalog.jsonl`.


# Chapter 8. Source-Level Semantic Proposals {#chapter-8}

> **Example status:** Conceptual normalized teaching records—not accepted assertions or a second production schema. The compact companion artifact is `proposals.jsonl`, interpreted later against `ontology.ttl` using `contract.json`. Actual validation or execution results appear only in `verification.json`.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- represent an insurance clause before selecting an ontology predicate;
- preserve source surfaces, statement kind, polarity, modality, attribution, scope, and qualifiers;
- attach exact evidence to a proposal and its material qualifiers;
- keep anaphoric references and unresolved values explicit; and
- use abstention and ontology gaps without forcing a target mapping.

This chapter uses the spans from [Chapter 7](#chapter-7) and the ontology boundary from [Chapter 6](#chapter-6). It does not perform global identity resolution, ontology interpretation, acceptance, or graph projection.

## Why extraction should precede ontology commitment

Direct text-to-ontology generation combines language understanding, reference resolution, schema selection, and constraint compliance. Valid JSON can then hide several errors: treating a definition as a grant, losing an exception, or selecting the nearest available property. OWL 2 defines target ontology semantics, not a source-extraction workflow [STD-OWL2].

![Figure 8.1 — Source proposals before ontology commitment](diagrams/v1-proposal-ontology-boundary.svg)

*Figure 8.1. A canonical chunk yields a source-level proposal before any target ontology is chosen; abstention and ontology-gap branches preserve unresolved or unrepresentable meaning instead of forcing a target predicate. Source: `shared/diagrams/v1-proposal-ontology-boundary.dot`.*

The proposal answers “what does this passage appear to express?” Interpretation later asks which concepts in a pinned ontology can represent it. This separation follows Synanton engineering recommendations and is consistent with open extraction followed by schema canonicalization; neither source makes this teaching schema normative [SYN-ENGINE-GUIDE] [RES-EDC-2024].

## Anatomy of a source-level proposal

A useful contract contains the following fields. `null` means not established, not a guessed default.

| Field | Source-level responsibility |
|---|---|
| `statement_kind` | Classify discourse role, such as definition, declaration, grant, exclusion, eligibility, condition, modification, exception, procedure, or unknown |
| `subject` / `object` | Preserve mention IDs, exact surfaces, kinds, and roles without resolving global identity |
| `relation.surface` | Preserve the wording expressing the relation |
| `relation.candidate_meaning` | Name the source-level role in a versioned vocabulary, not a target predicate IRI |
| `polarity` | Attach positive or negative force at the correct point |
| `modality` | Distinguish assertion, commitment, permission, possibility, obligation, or uncertainty |
| `attribution` | Identify who says or undertakes something only with source support |
| `scope` | Preserve temporal, jurisdictional, and contextual limits, or leave them null |
| `qualifiers` | Retain purposes, amounts, conditions, exceptions, units, and evidence |
| `evidence_ids` | Resolve to exact canonical evidence for the statement and material components |
| `status` / `abstention` | Separate a proposed statement from explicit non-extraction |

Statement kind is not an ontology predicate. A definition can mention coverage without granting it; an exception can mention an excluded cause without representing the policy’s entire exclusion model. Version statement-kind and qualifier vocabularies so additions do not silently reinterpret old records. The compact companion specializes these roles as `coverage_grant` and `limit_exception`.

## Worked example: the emergency-repair grant

The first exact sentence is:

> The insurer will pay the reasonable cost of emergency repairs to prevent further damage, up to $2,500 for any one occurrence.

The companion contract uses zero-based Unicode code-point spans. Its clause evidence is `ev-r1-grant` at `[190, 315)`. The document also contains `Currency: USD` at `[158, 171)`, retained separately as `ev-r1-currency`. The following conceptual record is pretty-printed; JSONL stores one object per line.

```json
{
  "proposal_id": "P-001",
  "chunk_id": "chunk:ct-policy-r1:190:391:sentence-greedy-0.1.0",
  "document_id": "synthetic-policy-v1",
  "revision_id": "synthetic-policy-v1",
  "canonical_text_id": "ct-policy-r1",
  "statement_kind": "coverage_grant",
  "subject": {
    "mention_id": "m-r1-insurer",
    "surface": "The insurer",
    "role": "committed_party"
  },
  "relation": {
    "surface": "will pay",
    "candidate_meaning": "commits_to_pay"
  },
  "object": {
    "kind": "payment_basis",
    "surface": "the reasonable cost of emergency repairs",
    "role": "benefit_or_cost"
  },
  "polarity": "positive",
  "modality": "commitment",
  "attribution": {
    "surface": "The insurer",
    "role": "committed_party",
    "evidence_ids": ["ev-r1-grant"]
  },
  "scope": {"temporal": null, "jurisdiction": null},
  "qualifiers": [
    {
      "kind": "purpose",
      "surface": "to prevent further damage",
      "evidence_ids": ["ev-r1-grant"]
    },
    {
      "kind": "monetary_limit",
      "value_surface": "$2,500",
      "normalized_value": "2500.00",
      "currency": "USD",
      "currency_evidence_ids": ["ev-r1-currency"],
      "scope_surface": "for any one occurrence",
      "evidence_ids": ["ev-r1-grant"]
    }
  ],
  "evidence_ids": ["ev-r1-grant", "ev-r1-currency"],
  "status": "proposed",
  "abstention": null
}
```

There is deliberately no `target_predicate`, `ins:covers`, or `ins:hasLimit` here. Those are later interpretation candidates. `commits_to_pay` is a source-level meaning label, not a hidden ontology IRI. Source surfaces remain visible even though Chapter 6 defines `EmergencyCoverageProvision`.

`will pay` is a commitment in this synthetic operative clause; quotation or hypothetical context could change its modality. Attribution identifies the committed party, not necessarily the document author. `reasonable` remains in the object surface, and no date or jurisdiction is invented.

Numeric parsing produces decimal string `"2500.00"` without changing `$2,500` or using a binary float. USD is supported by separate currency evidence, not inferred from the dollar sign; without that context, `currency` would be null. Per-occurrence scope attaches to the monetary limit. Together, the evidence covers payer, relation, payment basis, purpose, amount, currency, and scope.

## Worked example: the exception

The adjacent sentence is:

> This limit does not apply where the damage results from an excluded cause.

Its evidence is `ev-r1-exception` at `[316, 390)`. It requires a separate proposal:

```json
{
  "proposal_id": "P-002",
  "chunk_id": "chunk:ct-policy-r1:190:391:sentence-greedy-0.1.0",
  "document_id": "synthetic-policy-v1",
  "revision_id": "synthetic-policy-v1",
  "canonical_text_id": "ct-policy-r1",
  "statement_kind": "limit_exception",
  "subject": {
    "mention_id": "m-r1-this-limit",
    "surface": "This limit",
    "role": "modified_provision_reference"
  },
  "relation": {
    "surface": "does not apply where",
    "candidate_meaning": "not_applicable_under_condition"
  },
  "object": {
    "kind": "condition",
    "surface": "the damage results from an excluded cause",
    "role": "applicability_condition"
  },
  "polarity": "negative",
  "modality": "asserted",
  "attribution": null,
  "scope": {
    "temporal": null,
    "jurisdiction": null,
    "condition_surface": "the damage results from an excluded cause"
  },
  "qualifiers": [],
  "reference_candidates": [
    {
      "mention_id": "m-r1-this-limit",
      "candidate_target": "qualifier:monetary_limit:in:P-001",
      "method": "adjacent_sentence_anaphora",
      "status": "candidate",
      "evidence_ids": ["ev-r1-grant", "ev-r1-exception"]
    }
  ],
  "evidence_ids": ["ev-r1-exception"],
  "status": "proposed",
  "abstention": null
}
```

Negative polarity attaches to applicability of **this limit**. It does not assert that emergency repairs are excluded or imply unlimited payment. Attribution remains null rather than copying “The insurer” into a new grammatical role.

The antecedent link to P-001’s limit is only a source-local candidate. Multiple plausible limits would leave it unresolved. This is neither global identity nor permission to merge graph nodes. The exception’s main claim uses `ev-r1-exception`; the candidate antecedent separately cites both clauses.

## Evidence and abstention rules

Evidence is exact, contiguous canonical text. Do not splice separate passages, normalize quotes, or cite a broad section when a material qualifier needs its own reference. Every proposal must resolve to its chunk’s document revision and canonical identity.

Deterministic checks should validate schema and JSONL framing, reject duplicate keys, resolve mention/evidence IDs, compare quotes and spans, and check declared surfaces. They must not repair a missing subject or currency. Models may propose candidate meanings; deterministic rules control integrity, while semantic review judges adequacy [SYN-DEVELOPER-GUIDE].

Abstention retains chunk and evidence context but replaces an unsupported statement with a typed reason:

- `insufficient_evidence`: required wording or context is missing;
- `ambiguous`: materially different source readings remain plausible; or
- `unknown`: statement kind or relation cannot be determined reliably.

`invalid` is a separate structural or integrity outcome, not an abstention reason. `ontology_gap` normally occurs later: source meaning is clear, but the pinned ontology lacks an adequate representation. `unsupported_mapping` means a proposed target relation is unjustified. Neither rewrites the source proposal. Correct abstention is not automatically an extraction failure; evaluate false abstentions and unsupported assertions separately.

## Engineering guidance and verification

Keep raw model responses, parsed proposals, failures, and contract/configuration versions separate. Check that every non-abstained proposal has required evidence, every qualifier reference resolves, and no target predicate leaks into the source-level contract. Later interpretation must pin ontology ID, version, and digest and retain mapping rationale and alternatives.

Build adjudicated fixtures for grant versus definition, exception versus exclusion, commitment versus possibility, missing attribution, unresolved anaphora, and explicit versus ambiguous currency. Score kind, subject/object, relation, polarity, modality, attribution, scope, qualifiers, evidence, and abstention separately. Contract validity alone does not demonstrate semantic correctness.

For the companion, expected verification includes exact reconstruction from `190, 315)` and `[316, 390)`, resolution of the USD qualifier to `[158, 171)`, no forced target predicate in the source-level teaching model, a candidate-only antecedent, and no accepted-assertion or graph-write claim at this stage. Whether checks actually ran is stated only in [`verification.json`.

## Common mistakes and trade-offs

- **Direct-to-triple extraction:** fewer artifacts, but source roles and qualifiers are easily distorted. Keep an inspectable proposal.
- **Composite assertions:** one triple cannot safely carry payment basis, purpose, limit, occurrence scope, and exception. Link source-level components.
- **Vocabulary expansion:** fine-grained kinds add nuance but reduce consistency. Start small, version changes, and retain `unknown`.
- **Required-looking fields:** demanding attribution or scope encourages guesses. Permit null and record unresolved reasons.
- **Broad evidence windows:** large quotes are easy but weaken evidence precision. Use focused spans for material qualifiers.
- **Suppressing abstention:** forced claims replace honest uncertainty. Evaluate safe and false abstention separately.

Rich proposals cost more storage and review than flat triples. Their benefit is reversible interpretation under new ontology versions without rewriting source evidence.

## Exercises

1. **Change modality.** Replace `will pay` with `may reimburse`.  
   **Expected outcome:** relation surface changes; candidate meaning and modality are reconsidered as possibility/permission rather than commitment. No old payment obligation survives without evidence.
2. **Remove the antecedent.** Present only the second sentence in a document containing several earlier limits.  
   **Expected outcome:** `This limit` remains unresolved or ambiguous; no `$2,500` antecedent is imported, and acceptance is blocked pending resolution.
3. **Request an unsupported mapping.** Interpret the clear exception against an ontology with no exception semantics.  
   **Expected outcome:** the source proposal remains intact while interpretation returns `ontology_gap`; no nearby target predicate is forced.
4. **Test attribution.** Prefix the clause with `The broker said that the insurer will pay ...`.  
   **Expected outcome:** the broker’s reporting attribution and insurer’s proposed payment role remain distinct and separately evidenced. The broker is not made the payer.

## Summary

A semantic proposal preserves source meaning before ontology commitment. Statement kind, exact surfaces and relations, polarity, modality, attribution, scope, and qualifiers remain attached to exact evidence. The emergency-repair grant and exception are separate statements with a candidate reference between them. Unsupported values and mappings stay unresolved; abstention and ontology gaps are informative outcomes, not defects to hide.

## References

- **[STD-OWL2] — Normative standard.** W3C, [*OWL 2 Web Ontology Language Document Overview*](https://www.w3.org/TR/owl2-overview/). Target ontology semantics at the later interpretation boundary.
- **[RES-EDC-2024] — Primary research.** Zhang and Soh, [*Extract, Define, Canonicalize: An LLM-based Framework for Knowledge Graph Construction*](https://aclanthology.org/2024.emnlp-main.548/), EMNLP 2024, DOI `10.18653/v1/2024.emnlp-main.548`; precedent for separating open extraction from later canonicalization.
- **[SYN-ENGINE-GUIDE] — Engineering recommendation.** *Semantic Extraction and Ontology Interpretation Engine*, especially source-level proposals, statement kinds, and abstention.
- **[SYN-DEVELOPER-GUIDE] — Illustrative implementation guidance.** *Developer Guide: Semantic Extraction and Ontology Interpretation Engine*, especially worked insurance proposals and deterministic evidence checks.

Source IDs resolve in `knowledge-base/sources/source-catalog.jsonl`.


# Chapter 9. Ontology Slicing and Interpretation {#chapter-9}

> **Example status:** Conceptual illustrations anchored to the companion `ontology.ttl`, `taxonomy.ttl`, and `interpretations.jsonl`. Slice records below are teaching examples, not extra companion artifacts. Availability, commands, and results must be taken from `verification.json`; this chapter makes no independent execution claim.

## Learning objectives and prerequisites

By the end of this chapter, you should be able to:

- construct a bounded ontology slice from a pinned ontology snapshot;
- distinguish a candidate mapping from an accepted interpretation;
- use definitions and constraints rather than labels alone;
- record mapping rationale and materially plausible alternatives; and
- distinguish ambiguity, unsupported mappings, and genuine ontology gaps.

Read Chapters 6 and 8 first. You should be comfortable with IRIs, RDF classes and properties, and source-level semantic proposals. RDF Schema and OWL give formal meaning to ontology constructs; they do not make a lexical match semantically true [STD-RDFS] [STD-OWL2].

## Why interpretation needs its own boundary

A source proposal preserves language such as “will pay,” “means,” or “does not apply where.” Ontology interpretation asks whether a particular ontology version can represent that meaning. Combining the two tasks hides useful failures: an extractor may understand a sentence correctly but choose the wrong target predicate, or the target ontology may lack the required concept altogether.

An undifferentiated large ontology adds irrelevant alternatives and encourages selection by familiar label. The Extract–Define–Canonicalize framework is primary research precedent for separating open extraction from schema canonicalization and retrieving relevant schema elements [RES-EDC-2024]. It does not validate these insurance mappings.

**Engineering recommendation:** treat interpretation as a versioned artifact linking an immutable proposal to an immutable ontology snapshot, not as an overwritten field on the proposal [SYN-ENGINE-GUIDE].

## A bounded, versioned ontology slice

An ontology slice is a reproducible working set, not a new ontology and not merely the top few labels returned by search. Its boundary should be explicit enough that another reviewer can tell what the interpreter saw and what it could not have seen.

![Figure 9.1 — Bounded slice to mapping disposition](diagrams/v1-ontology-interpretation.svg)

*Figure 9.1. A proposal, pinned ontology, and retrieval configuration bound a candidate slice; mapping comparison then yields a mapped, ambiguous, unsupported, or ontology-gap disposition, because similarity retrieves candidates but never authorizes a mapping. Source: `shared/diagrams/v1-ontology-interpretation.dot`.*

A useful slice contains, as applicable:

1. **Selected elements:** stable class and property IRIs, labels with language tags, definitions, and documented synonyms.
2. **Local logical context:** relevant parents, children, domain and range declarations, restrictions, disjointness, inverses, and qualifier requirements.
3. **Dependency closure:** imported terms or ancestors needed to understand a selected definition. An arbitrary one-hop expansion is not automatically sufficient.
4. **Excluded-but-considered candidates:** identifiers and reasons for rejection, especially when two candidates have similar labels.
5. **Retrieval provenance:** ontology identifier, version and content digest; slice identifier and digest; retriever version; ranking configuration; seed terms; selected IRIs; and depth or element limits.

Bound the slice by a declared policy, such as maximum candidates plus required dependency closure. Do not silently truncate definitions to satisfy a token budget. If required logical context exceeds the budget, return an incomplete-slice diagnostic rather than presenting a partial view as authoritative.

Pin a content digest as well as a version number; mutable `latest` references cannot reproduce decisions. Changed ontology or retrieval inputs require a new interpretation cache namespace.

## Definitions and constraints do different work

A label helps a human locate a term. A definition states its intended scope; formal axioms state logical relationships. Neither a similar label nor an embedding score is evidence that two meanings are equivalent.

**Normative boundary:** RDFS domain and range declarations support type inference under RDF Schema semantics. They are not, by themselves, closed-world input-validation rules [STD-RDFS]. OWL axioms likewise contribute to formal ontology semantics and entailment; a missing fact is not automatically false merely because it is missing from the current data [STD-OWL2]. Chapter 11 shows how SHACL provides a different, graph-validation mechanism.

For interpretation, perform two checks and keep their results separate:

- **Meaning compatibility:** does the source relation have the same participants, direction, modality, polarity, and scope as the ontology definition?
- **Formal compatibility:** what do the ontology axioms entail or rule out for the candidate representation? Which additional constraints does the application impose?

A domain mismatch may reveal a bad mapping, but a domain-compatible mapping can still express the wrong meaning. Conversely, an unexpected inferred type may require ontology review rather than automatic deletion of source evidence.

## Worked example: a limit is not an exclusion

Use this synthetic source sentence:

> This limit does not apply where the damage results from an excluded cause.

The preceding sentence establishes a $2,500 emergency-repair limit, and Chapter 10’s source-local resolver links “This limit” to that monetary limit. The source-level proposal has exception semantics (`limit_exception` in companion terminology), negative applicability, and an excluded-cause condition.

Suppose the bounded slice from companion ontology version 1.0.0 contains these candidates:

| Candidate | Simplified definition | Assessment |
|---|---|---|
| `ins:LimitException` | A source-backed condition under which a particular monetary limit does not apply. | Plausible representation of the complete statement. |
| `ins:appliesToLimit` | Relates a `LimitException` to its `MonetaryLimit`. | Plausible only if the source-local antecedent is resolved to that limit. |
| `ins:covers` | Relates a coverage provision to a benefit concept. | Rejected for this statement: non-application of a limit is not a coverage grant. |

`ins:exceptionCause` can link the new exception to `tax:excluded-cause`, while `ins:exceptionEffect` preserves “limit does not apply.” This remains a **candidate** until the pinned definitions, source-local reference, and representation are reviewed. The rationale must mention direction, the resolved limit, negative scope, and why `ins:covers` fails. If the antecedent remains ambiguous, do not manufacture `ins:appliesToLimit`; preserve ambiguity rather than forcing a formally well-typed edge.

An illustrative teaching record—not the companion’s literal JSON schema—is:

```json
{
  "interpretation_id": "int-limit-017-a",
  "proposal_id": "prop-limit-017",
  "ontology": {
    "id": "generic-insurance",
    "version": "1.0.0",
    "digest": "sha256:recorded-ontology-digest"
  },
  "slice": {
    "id": "slice-limit-017",
    "digest": "sha256:recorded-slice-digest",
    "retriever_version": "bounded-slice-1"
  },
  "mapping": {
    "class_id": "ins:LimitException",
    "relation_ids": ["ins:appliesToLimit", "ins:exceptionCause"],
    "status": "candidate"
  },
  "rationale": "The sentence restricts applicability of the previously established limit when an excluded cause produces the damage.",
  "alternatives": [
    {"relation_id": "ins:covers", "decision": "rejected", "reason": "The source qualifies an existing limit; it does not grant a benefit."}
  ],
  "outcome": "needs_semantic_review"
}
```

The JSON is illustrative, not a new normative contract. Exact quote verification, ontology review, and acceptance remain separate gates.

## Similarity retrieves; it never authorizes

Lexical, vector, and structural similarity are useful candidate generators. They can rank `LimitException` above an unrelated class, but they cannot establish synonymy. “Coverage,” “eligibility,” and “exclusion” occur in similar insurance contexts while producing different operational claims. A model-generated synonym has the same limitation: it is another proposal requiring review.

Keep the ranking score as diagnostic metadata, not as the rationale. A reviewer needs a counterfactual test: what source evidence would make the chosen relation wrong, and what evidence would favor each alternative? Similarity alone cannot answer either question.

## Make ontology gaps precise

An **ontology gap** means that the source meaning is sufficiently clear and supported, but the pinned ontology cannot represent it without distortion. It does not mean “the retriever returned nothing,” “the model is uncertain,” or “the proposal failed JSON validation.”

Companion proposal `P-005` states: “Excluded causes in this synthetic policy: flood and intentional damage.” Its meaning is clear, but ontology 1.0.0 has no policy-level exclusion enumeration or membership pattern. The existing `ins:exceptionCause` belongs to `LimitException`; substituting it would turn a general policy statement into the wrong kind of exception. The justified outcome is therefore `ontology_gap`, as illustrated by `I-005`, not a forced mapping. If the source’s scope were unclear, ambiguity would be the better outcome.

A gap proposal should include the source definition, positive and negative examples, candidates considered, the missing class or relation, and migration impact. Activating a new ontology term is a governed ontology-evolution decision, not an extraction-time shortcut [SYN-ENGINE-GUIDE].

## Practical verification

For the compact companion, verify the contract, ontology, and taxonomy pins; mapping rationales; mapping-term existence; evidence IRIs; and dispositions. It has no ontology-slice or retrieval engine to rerun. For a slice-based implementation such as the teaching extension above, also verify the following before consulting any execution result:

- Recompute ontology and slice digests from the recorded inputs and confirm that every selected IRI exists in that snapshot.
- Repeat deterministic retrieval with identical inputs; selected identifiers and ranking should be stable. Record nondeterministic retrieval explicitly.
- Check that required definitions and logical dependencies survived bounding, and that no dangling references point outside the declared slice without an explicit external reference.
- Confirm that every chosen mapping has source evidence, a definition-based rationale, and reviewed alternatives where ambiguity is material.
- Add mutation tests: a near-synonym with opposite polarity must not inherit the original mapping; an empty candidate set must not become a forced choice.
- Evaluate correct mapping, false forced mapping, ambiguity detection, and ontology-gap precision and recall separately from extraction accuracy.

Only call these checks executed when `verification.json` records the corresponding command, artifact versions, and outcome.

## Common mistakes and trade-offs

- **Returning only labels.** Compact slices without definitions cannot reject superficial matches; unbounded closure instead recreates cost and ambiguity.
- **Treating retrieval emptiness as a gap.** First rule out bad seeds, aggressive filters, and incomplete dependency closure.
- **Collapsing alternatives or trusting formal fit.** Alternatives aid later review; constraints alone never prove source support.
- **Editing the ontology during extraction.** Immediate patches contaminate evaluation and old interpretations; use governed versions.

## Exercises and expected outcomes

1. **Slice audit:** Remove definitions from the “does not apply where” slice. Expected outcome: candidates may remain, but justified interpretation fails with a missing-context diagnostic.
2. **Negative alternative:** Compare `LimitException` with `CoverageProvision` plus `ins:covers`. Expected outcome: the coverage reading is rejected because no benefit is granted.
3. **Gap diagnosis:** Interpret `P-005` using only the 1.0.0 limit-exception pattern. Expected outcome: `ontology_gap` names the missing policy-level enumeration pattern; no `LimitException` is manufactured.
4. **Version sensitivity:** Change a definition and ontology digest but not labels. Expected outcome: caches invalidate and mappings are reassessed despite stable lexical rankings.

## Summary

Ontology interpretation is a reproducible decision about meaning, not nearest-label assignment. A bounded slice must contain enough definitions and logical context to justify a mapping while retaining its ontology and retrieval lineage. Similarity can propose candidates; rationale, alternatives, formal analysis, and review determine whether a mapping survives. Clear source meaning with no adequate target representation is an ontology gap, and leaving it explicit is safer than manufacturing a valid-looking assertion.

## References

- [STD-RDFS] — W3C, *RDF Schema 1.1*, https://www.w3.org/TR/rdf-schema/. Normative standard; verify current status before release.
- [STD-OWL2] — W3C, *OWL 2 Web Ontology Language Document Overview*, second edition, https://www.w3.org/TR/owl2-overview/. Normative standard; verify current status before release.
- [RES-EDC-2024] — Zhang, B., and Soh, H. (2024), “Extract, Define, Canonicalize: An LLM-based Framework for Knowledge Graph Construction,” *EMNLP 2024*, https://aclanthology.org/2024.emnlp-main.548/, DOI: 10.18653/v1/2024.emnlp-main.548. Primary research.
- [SYN-ENGINE-GUIDE] — Synanton, *Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-engine-guide.md`, especially Stages 4–5 and Section 7. Engineering recommendations; retrieved 2026-12-10.


# Chapter 10. Reference Resolution and Identity {#chapter-10}

> **Example status:** Conceptual and design-only identity records anchored to companion `proposals.jsonl`, `candidate_graph.ttl`, and `trusted_seed.ttl`. The reference- and identity-decision records below are teaching extensions, not claims that those companion files implement global merges. Consult `verification.json` for actual execution; none is independently claimed here.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish source-local reference resolution from global entity identity;
- apply an identifier evidence hierarchy without turning it into an automatic merge rule;
- create inspectable candidate merges and reversible decisions;
- explain why similar names and embeddings cannot authorize identity; and
- use `owl:sameAs` only when strong individual equality is intended.

Read Chapters 5, 8, and 9. You should understand evidence coordinates, mention identifiers, and the difference between a proposal and an accepted assertion.

## Two questions that must not be conflated

Reference resolution and identity resolution answer different questions:

| Question | Typical scope | Result |
|---|---|---|
| What does “This limit” or “the insurer” refer to in this source? | One canonical document revision, sometimes a tightly related document family | Source-local reference candidate |
| Do these records or mentions denote the same real-world entity across sources? | Across documents, systems, and time | Global identity candidate or governed decision |

A pronoun’s antecedent can be clear without establishing any real-world identifier. Conversely, two documents can share a policy number while leaving a pronoun’s antecedent ambiguous. Keep separate artifact types, confidence values, reviewers, and failure metrics for these tasks.

A mention is an occurrence, not automatically the entity. Give it a stable ID tied to revision and span; resolution must preserve its original surface and evidence.

## Source-local resolution first

Consider two adjacent synthetic sentences:

> The insurer will pay the reasonable cost of emergency repairs, up to $2,500 for any one occurrence. This limit does not apply where the damage results from an excluded cause.

“This limit” plausibly refers to the $2,500 monetary limit, not to the insurer, the repair cost, or the occurrence. A conservative source-local resolver can create a candidate link using both evidence spans, same-revision identity, adjacency, grammatical number, and semantic type. It should preserve the unresolved mention even after the link is accepted.

Useful local evidence includes:

- explicit discourse markers such as “this limit” or “the aforementioned endorsement”;
- compatible semantic type and number;
- section, paragraph, table-row, and clause structure;
- a unique plausible antecedent under the declared search window; and
- cross-references resolved by the source’s own numbering scheme.

Adjacency is a ranking signal, not proof. If two limits occur nearby, or a heading changes the discourse scope, leave the reference unresolved. A candidate should record the resolver version, considered antecedents, evidence identifiers, and rejection reasons. Do not replace “This limit” with invented source text such as “the emergency-repair limit” inside the exact quote.

## An identifier evidence hierarchy

**Engineering recommendation:** use a staged hierarchy to decide what evidence may generate candidates and what may support a merge decision [SYN-ENGINE-GUIDE]. The hierarchy is contextual, not a universal numerical scoring formula.

| Tier | Evidence | Appropriate use | Important qualification |
|---|---|---|---|
| 1 | Stable identifier with verified scheme, issuer, namespace, and exact value | Strong merge evidence | Check reuse, reassignment, validity interval, and identifier transcription. |
| 2 | Strong source-defined reference, such as a policy number tied to its issuing organization and document revision | Source-local resolution; possible cross-document candidate | A bare policy number may collide across insurers or years. |
| 3 | Corroborated structural and contextual attributes, such as insurer plus effective date plus jurisdiction | Candidate strengthening or reviewer support | A composite match can still describe distinct records or versions. |
| 4 | Discourse and document structure | Source-local antecedent candidates | It says little about cross-document real-world identity. |
| 5 | Names, labels, aliases, fuzzy string scores, and embeddings | Candidate generation only | Similarity cannot establish equality or difference. |

The strongest available tier does not eliminate the need for scope. An email address may be shared, a tax identifier may be mistyped, and a policy number may identify a policy series rather than a revision. Record identifier scheme and issuer as first-class evidence, not as a footnote.

Negative evidence also needs scope. Different spellings are weak evidence of difference; incompatible verified identifiers may be stronger, although one record may simply be wrong. Two IRIs alone do not assert that their referents differ [STD-RDF] [STD-OWL2].

## From candidate to reversible merge

A candidate merge should be an inspectable artifact, not a mutated database row. A design-only identity-decision contract should represent at least:

- candidate identifier and left/right mention or entity references;
- local or global scope and the canonical namespace involved;
- positive and negative evidence, with exact source references;
- method, configuration, and resolver version;
- alternatives and unresolved conflicts;
- `candidate`, `accepted`, `rejected`, or `reversed` disposition;
- decision policy, decider, timestamp, and rationale; and
- references to the decision superseded or reversed.

Keep candidate generation separate from authorization. A model or embedding service may propose that “Acme Mutual” and “ACME Mutual Insurance Ltd.” are the same organization. A deterministic check can confirm that an explicitly recorded identifier scheme and value agree. Governance then decides whether that evidence is sufficient for canonical identity.

Reversibility is easiest when source occurrences and pre-merge identities remain intact. Avoid physically concatenating records and deleting the losers. Maintain versioned canonical assignments or alias mappings so a reversal can restore separate identities and rebuild affected projections. Preserve the original merge: reversal is a new decision, not deletion of inconvenient history.

A reversal must identify downstream effects. Accepted assertions may remain source-supported even when their entity assignment changes, but any trusted projection containing the merged identity requires invalidation or replacement. Revalidate affected identity, assertion, and graph invariants rather than merely flipping a status flag.

## Worked global-identity example

Document A names “Acme Mutual Insurance Ltd.” and gives registration identifier `XM-4821` in a declared company-register scheme. Document B names “Acme Mutual” and gives the same scheme and identifier, plus the same registered jurisdiction. These records justify a strong merge candidate, subject to scheme validation and policy. The shared name alone would only generate a weak candidate.

If Document C names “Acme Mutual” but provides no identifier, keep it separate even when its embedding is closest to A. A document-local mention link without a cross-document merge is a valid conservative outcome.

The local and global teaching records should look conceptually different:

```jsonl
{"reference_id":"ref-local-17","mention_id":"m-this-limit","candidate_target":"qualifier-limit-16","scope":"document-revision:doc-17-r2","method":"typed-anaphora","evidence_ids":["ev-16","ev-17"],"status":"candidate"}
{"identity_candidate_id":"id-cand-9","left":"entity:doc-a-acme","right":"entity:doc-b-acme","scope":"global","identifier_scheme":"example-company-register","identifier_value":"XM-4821","evidence_ids":["ev-a-4","ev-b-2"],"status":"candidate"}
```

These fields are illustrative, not a standard identity vocabulary. Neither record is itself a merge.

## `owl:sameAs` is a strong assertion

**Normative standard:** OWL’s `owl:sameAs` states that two names refer to the same individual. It is not a similarity score, a “possible duplicate” edge, or a generic cross-reference [STD-OWL2]. Under equality reasoning, assertions about one individual can license corresponding conclusions about the other. That is exactly why casual use is dangerous.

Do not publish `owl:sameAs` between candidate entities, between a source occurrence and a real-world entity, or between a policy and its revision merely because applications want one search result. Use a clearly named application-specific candidate relation outside the trusted equality closure, and publish `owl:sameAs` only when the equality policy and evidence justify its logical consequences. If different individuals are known, represent that explicitly where appropriate rather than relying on different IRIs to imply it.

Also inspect inferred equality, not only authored triples. A correct authored merge can combine with other ontology axioms or erroneous external links to produce unintended consequences. Keep the evidence and decision trail behind every published equality edge.

## Practical verification

Use companion `P-002` as a source-local antecedent example and the policy number in `trusted_seed.ttl` as a starting identifier fixture, without assuming global uniqueness. Add adjudicated positive pairs, known-different pairs, hard name variants, recycled identifiers, and unresolved cases; evaluate local links and global merges separately.

Verification should include:

1. **Evidence integrity:** every identifier and contextual attribute resolves to exact source evidence and a declared scheme where applicable.
2. **Decision separation:** candidate-generation code cannot write accepted merges or trusted `owl:sameAs` triples directly.
3. **False-merge measurement:** report false merges and merge precision alongside recall; aggressive merging can inflate recall while corrupting identity [SYN-ENGINE-GUIDE].
4. **Split measurement:** report supported pairs left unresolved, distinguishing prudent abstention from false negatives established by reviewers.
5. **Reversibility tests:** accept a fixture merge, create a projection, reverse the decision, and verify restored distinct identities, intact history, and replacement of affected projections.
6. **Equality audit:** enumerate direct and inferred `owl:sameAs` edges and trace each to its identity decision.

Treat any commands and outcomes as executed only when listed in `verification.json`.

## Common mistakes and trade-offs

- **Canonicalizing too early.** Replacing mention surfaces loses discourse context.
- **Using a universal threshold.** Per-scheme policies handle varying collision risk but require more governance.
- **Optimizing only recall.** Over-merging corrupts identity; excessive precision leaves duplicates.
- **Ignoring scope or time.** Issuer namespaces and validity intervals prevent collisions.
- **Destroying history or publishing candidates.** Deletion prevents reversal; candidate `owl:sameAs` turns speculation into fact.

## Exercises and expected outcomes

1. **Two antecedents:** Add another limit before “This limit.” Expected outcome: retain both candidates or abstain; adjacency cannot decide.
2. **Namespace collision:** Give two insurers’ policies the same number. Expected outcome: no merge without issuer scope and corroboration.
3. **Strong identifier:** Add matching verified registration IDs to name variants. Expected outcome: a strong candidate, with acceptance still governed by policy.
4. **Reverse a merge:** Record an identifier transcription error and reverse the fixture. Expected outcome: a new projection separates the entities, history remains auditable, and unreviewed `owl:sameAs` leaves trusted state.

## Summary

Source-local reference resolution connects language to discourse context; global identity decides whether records denote the same entity. Stable, correctly scoped identifiers outrank contextual clues, while names and embeddings only generate candidates. Preserve occurrences, candidate evidence, decisions, and reversals as separate artifacts. Most importantly, `owl:sameAs` publishes logical equality, not a cautious suggestion. Conservative unresolved identity is often safer than an irreversible or logically explosive merge.

## References

- [STD-RDF] — W3C, *RDF 1.1 Concepts and Abstract Syntax*, https://www.w3.org/TR/rdf11-concepts/. Normative standard; verify current status before release.
- [STD-OWL2] — W3C, *OWL 2 Web Ontology Language Document Overview*, second edition, https://www.w3.org/TR/owl2-overview/. Normative standard; verify current status before release.
- [SYN-ENGINE-GUIDE] — Synanton, *Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-engine-guide.md`, especially Stage 3 and Section 8.4. Engineering recommendations; retrieved 2026-12-10.


# Chapter 11. Validation, Disposition, and Bounded Correction {#chapter-11}

> **Example status:** Conceptual validation cases anchored to companion `contract.json`, `shapes.ttl`, `candidate_graph.ttl`, and `tests/`. Correction records below are teaching examples, not claims of another artifact. `verification.json` is authoritative for commands and results; this chapter claims none independently.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- validate strict contracts and exact source evidence;
- explain the complementary boundaries of OWL and SHACL;
- separate graph checks from semantic review;
- assign typed dispositions without disguising uncertainty; and
- run bounded correction followed by complete revalidation.

Read Chapters 5, 8, 9, and 10. Familiarity with JSONL, RDF graphs, and basic SHACL shapes is helpful.

## Validation is not one boolean

A trustworthy pipeline asks several independent questions:

| Dimension | Question |
|---|---|
| Contract correctness | Does the artifact follow its pinned structural contract? |
| Evidence correctness | Do the cited revision, span, quote, and source context exist exactly as declared? |
| Semantic correctness | Does the evidence support the complete proposed meaning and ontology mapping? |
| Identity correctness | Are reference and merge decisions justified and reversible? |
| Projection correctness | Does the graph faithfully represent accepted assertions and provenance? |

Passing one dimension provides no automatic credit for another. A one-line JSON object can be valid but hallucinated; an exact quote can support a definition while the graph calls it a coverage grant; a SHACL-conformant graph can preserve the wrong subject perfectly [SYN-ENGINE-GUIDE].

**Engineering recommendation:** fail closed on broken integrity, but do not turn every unresolved semantic issue into `invalid`. Typed outcomes make safe behavior and remediation visible [SYN-DEVELOPER-GUIDE].

## Strict contracts come first

Validate before interpreting. **Engineering recommendation:** a strict JSONL contract should require one parseable object per non-empty line, no trailing content or duplicate object keys, valid types, required fields and references, and a recognized contract version. These are application rules, not guarantees supplied by JSONL itself. Preserve raw responses and line numbers. Declare whether one bad line invalidates its record or the whole chunk.

Do not silently repair malformed output or accept duplicate-key “last value wins” behavior. Any permitted correction creates a new artifact linked to the failure.

## Exact evidence is necessary but not sufficient

Evidence verification operates against the canonical text for the declared document revision. At minimum, check:

1. document, revision, and canonical-text identities agree;
2. the coordinate system is declared and offsets are within bounds;
3. the half-open source slice equals `exact_quote` character for character;
4. every evidence identifier resolves and belongs to the same declared scope;
5. subject, object, relation, and material qualifiers have the evidence required by policy; and
6. table cells retain row, column, header-path, and cell identity, with unit or currency normalization independently supported.

UTF-16 code-unit offsets, Unicode code-point indices, and UTF-8 byte offsets are not interchangeable. Companion `contract.json` explicitly uses zero-based Unicode code points; do not reinterpret its spans as UTF-16. Test non-ASCII and supplementary-plane characters rather than assuming native string slicing implements every coordinate system. Never normalize whitespace before comparison; a normalized search index needs a separate verifiable mapping to canonical evidence.

An exact quote proves location fidelity, not semantic support. The quote “Emergency repair means reasonable work needed to prevent further damage” exactly supports a definition. It does not, merely by being exact, support an operative grant. Evidence *existence* and evidence *adequacy* need separate check identifiers.

## OWL and SHACL have different jobs

**Normative standard:** OWL 2 supplies ontology constructs with formal logical semantics, including class and property axioms. Its reasoning is not a closed-world checklist that treats every absent statement as false [STD-OWL2]. RDFS domain and range declarations can also lead to type inferences; they should not casually be described as reject-on-write constraints [STD-RDFS].

**Normative standard:** SHACL validates RDF graphs against shapes and constraints, producing validation results according to SHACL semantics [STD-SHACL]. Shapes can express requirements such as cardinality, datatype, node kind, and class-related constraints. This is useful for checking the graph contract chosen by an application.

Neither mechanism answers all construction questions:

- OWL consistency, entailment, and SHACL conformance do not establish source support or mapping correctness.
- A missing qualifier need not be a logical inconsistency even when application policy rejects the incomplete record.
- An inferred type may reveal a modeling problem; deleting the inference does not repair the mapping.

Use OWL for justified ontology semantics, SHACL for explicit graph constraints, and application validators for source spans, identity policy, and provenance completeness. Avoid encoding every business rule as an OWL axiom merely to make a reasoner act like a validator.

## Graph checks and semantic review

Graph checks detect dangling evidence or interpretations, illegal candidate-to-trusted transitions, forbidden merges, orphan qualifiers, duplicate assertion IDs, missing provenance, and wrong versions. Run them against actual dataset boundaries, including named graphs, not just isolated triples.

Semantic review asks a different set of questions: Is this a definition or an operative grant? Is negation attached to the right provision? Does the source identify the obligated party? Is the monetary limit scoped per occurrence or aggregate? Does the candidate relation preserve direction? Are alternatives still plausible?

Review may use narrow rules, model-assisted prioritization, or required human adjudication. Record evidence, policy version, decision, decider, and rationale; confidence can route review but cannot replace it.

## Worked example: formally valid, semantically wrong

Suppose the exact source is:

> Emergency repair means reasonable work needed to prevent further damage.

A projected assertion could satisfy every declared shape while interpreting the sentence incorrectly:

```turtle
@prefix demo: <urn:demo:> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .

demo:assertion-017
    a demo:AcceptedAssertion ;
    demo:statementKind "coverage_grant" ;
    demo:subject demo:emergency-repair ;
    demo:relation demo:grantsCoverage ;
    demo:valueSurface "reasonable work" ;
    demo:fromInterpretation demo:interpretation-017 ;
    demo:supportedBy demo:occurrence-017 .

demo:occurrence-017
    demo:documentRevision "doc-17-r2" ;
    demo:startUtf16 120 ;
    demo:endUtf16 192 ;
    demo:exactQuote "Emergency repair means reasonable work needed to prevent further damage." .
```

A shape requiring these properties and datatypes may conform, and a real fixture can make the offsets exact. Yet “means” defines rather than grants, and “reasonable work” is no beneficiary. Reject or correct the interpretation; formal validity cannot accept it.

## Dispositions are workflow decisions

Use a small, documented vocabulary and keep stage-local reasons. A practical starting point is:

| Disposition | Meaning | Permitted next step |
|---|---|---|
| `accepted` | All applicable evidence, identity, formal, and semantic gates passed | Eligible for a trusted projection under the acceptance policy |
| `needs_review` | A plausible candidate requires adjudication | Route to an authorized reviewer |
| `ambiguous` | Multiple meanings or references remain viable | Preserve alternatives; seek evidence or review |
| `ontology_gap` | Clear supported meaning lacks adequate ontology representation | Create an ontology change proposal |
| `insufficient_evidence` | Source material does not support a reliable assertion | Abstain; do not project as trusted |
| `unsupported_mapping` | Source meaning and target term are not justified as equivalent | Revise interpretation or record a gap |
| `rejected` | Evidence contradicts the assertion or a hard semantic rule rejects it | Preserve reason; correction only if policy permits |
| `invalid` | Contract, digest, reference, or integrity failure | Fail closed and repair the artifact or upstream process |

Correct abstention is safe, false abstention is an extraction error, and an ontology gap is not automatically a model failure. Calling all three “invalid output” destroys actionable diagnostics [SYN-ENGINE-GUIDE].

## Bounded correction and revalidation

Correction is a controlled transformation, not “ask the model until validation passes.” A defensible loop is:

1. Preserve the original proposal, interpretation, raw output, evidence, and validation report.
2. Select only policy-correctable failures. Unknown contract versions, source-rights failures, and forbidden identity merges stop rather than enter creative repair.
3. Give the corrector the exact diagnostic, original evidence, and bounded slice. It cannot invent quotes, alter sources or offsets, or override constraints.
4. Limit attempts and scope—for example, one correction for a field category and two total attempts. The exact budget is policy, but it must be finite and recorded.
5. Mint new proposal or interpretation identifiers and link each attempt to its parent, corrector version, configuration, and diagnostic.
6. Revalidate **all** applicable gates. Changing a subject can invalidate evidence, formal compatibility, identity links, and assertion identity together.
7. Accept only through normal disposition policy. Budget exhaustion leaves the artifact unresolved or rejected, never promoted by default.

Human correction needs the same lineage and revalidation discipline as model correction.

## Practical verification

Build isolated fixtures: malformed JSONL with a correct quote, exact evidence with a wrong relation, a SHACL violation with plausible semantics, dangling identity, and ambiguous mapping. Author or adjudicate expected dispositions; never generate gold solely with the component under test.

For each correction, verify attempt count, immutable evidence, lineage, and full revalidation. Add cases where fixing one field breaks another; the loop must not stop when only the targeted check turns green. Pin ontology and shape versions in graph reports.

## Common mistakes and trade-offs

- **Using conformance as a semantic score.** Reassuring dashboards can hide wrong meanings; closed-world application completeness also needs the right validation mechanism rather than OWL alone.
- **Rejecting every uncertainty.** Simple queues lose valuable proposals and ontology gaps, while richer dispositions require reviewer training and queue management.
- **Unbounded or partial retries.** Retries can optimize against the validator, and checking only changed fields misses cross-field regressions. Finite budgets and full revalidation leave some artifacts unresolved by design.
- **Discarding rejected artifacts.** Clean stores are easier to browse, but deletion prevents audit and evaluation.

## Exercises and expected outcomes

1. **Exact but wrong:** Validate the definition-as-grant example. Expected outcome: evidence and shapes may pass; semantic review rejects statement kind and relation.
2. **Coordinate fault:** Shift a UTF-16 span across a supplementary-plane character. Expected outcome: `invalid`, not semantic retry.
3. **Cross-field correction:** Change the subject without updating evidence. Expected outcome: full revalidation catches the unsupported subject even after the original domain error is fixed.
4. **Gap routing:** Supply clear evidence for an absent policy-form concept. Expected outcome: `ontology_gap`, with no automatic edit or forced `Coverage` mapping.

## Summary

Strict parsing and exact spans protect integrity; OWL and SHACL answer different formal questions; graph checks protect dataset invariants; semantic review tests source support. Typed dispositions separate repair, abstention, ambiguity, and ontology evolution. Correction must be finite, evidence-bound, fully revalidated, and history-preserving. Formal validity never substitutes for semantic correctness.

## References

- [STD-RDFS] — W3C, *RDF Schema 1.1*, https://www.w3.org/TR/rdf-schema/. Normative standard; verify current status before release.
- [STD-OWL2] — W3C, *OWL 2 Web Ontology Language Document Overview*, second edition, https://www.w3.org/TR/owl2-overview/. Normative standard; verify current status before release.
- [STD-SHACL] — W3C, *Shapes Constraint Language (SHACL)*, https://www.w3.org/TR/shacl/. Normative standard; verify current status before release.
- [SYN-ENGINE-GUIDE] — Synanton, *Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-engine-guide.md`, especially Stages 6–7. Engineering recommendations; retrieved 2026-12-10.
- [SYN-DEVELOPER-GUIDE] — Synanton, *Developer Guide: Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-developer-guide.md`, especially Sections 6 and 8. Illustrative implementation guidance; retrieved 2026-12-10.


# Chapter 12. Provenance-Bearing Graph Projection {#chapter-12}

> **Example status:** Conceptual projection anchored to companion `proposals.jsonl`, `interpretations.jsonl`, `candidate_graph.ttl`, and `trusted_seed.ttl`. The companion uses separate RDF artifacts; the named-graph TriG below is an illustrative deployment view, not an extra artifact or execution claim. Actual commands and results belong only to `verification.json`.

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

![Figure 12.1 — Provenance lineage from source occurrence to query result](diagrams/v1-provenance-lineage.svg)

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


# Chapter 13. SPARQL and Evidence-Backed Retrieval {#chapter-13}

> **Example status:** Conceptual queries anchored to companion `queries/01_emergency_limit.rq`, `queries/04_evidence_lineage.rq`, and `candidate_graph.ttl`. Named-graph variants below are teaching examples. Engines, commands, generated trusted data, and results must be confirmed in `verification.json`; this chapter claims no independent execution.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- translate competency questions into explicit SPARQL query contracts;
- traverse accepted assertions back to exact source evidence;
- distinguish a valid empty result from a failed or uninformative query;
- optionally combine vector seeding with bounded graph expansion; and
- evaluate answers and citations separately.

Read Chapter 12 first. The companion carries proposal and interpretation IDs on trusted assertions and links them to contracts and evidence with `ins:` and `prov:` properties. Basic SELECT, WHERE, FILTER, and GRAPH syntax is assumed; the SPARQL 1.1 Query Language specification is authoritative [STD-SPARQL].

## Start with a competency-question contract

A competency question is a testable user need, not a vague prompt. “Show policy information” is too broad. A better question is:

> For policy SYN-HOME-001, which accepted emergency-repair limit assertions are in trusted projection v1, and which exact source passages support each complete assertion?

Before writing SPARQL, record:

- expected inputs and bindings, such as policy identifier and projection version;
- the required answer fields, including qualifiers needed to interpret a value;
- the required evidence fields and minimum acceptable provenance path;
- whether candidates, superseded assertions, or inferred statements are in scope;
- expected positive, negative, and empty fixtures; and
- the treatment of duplicates, timeouts, malformed results, and inaccessible graphs.

This contract prevents a technically valid query from answering the wrong question. It also gives evaluation a target: a returned limit without its per-occurrence scope or source identity is incomplete even if the number is correct.

## Query the assertion-to-evidence chain

A trusted assertion links to a mapping contract, a qualified domain resource, and evidence. If the build is loaded under Chapter 12’s illustrative graph name, an evidence-backed query can require every hop:

```sparql
PREFIX ins: <https://example.org/insurance/ontology#>
PREFIX prov: <http://www.w3.org/ns/prov#>

SELECT ?assertion ?proposalId ?interpretationId ?amount ?currency ?scope
       ?ontologyVersion ?contractDigest ?sourceDigest ?quote ?start ?end
WHERE {
  GRAPH <urn:example:insurance:trusted:v1> {
    ?assertion a ins:TrustedAssertion ;
        ins:proposalId ?proposalId ;
        ins:interpretationId ?interpretationId ;
        ins:assertedResource ?coverage ;
        ins:mappedByContract ?contract ;
        prov:wasDerivedFrom ?evidence .
    ?coverage a ins:EmergencyCoverageProvision ;
        ins:forPolicy ?policy ;
        ins:hasLimit ?limit .
    ?policy ins:policyNumber "SYN-HOME-001" .
    ?limit ins:maximumAmount ?amount ;
        ins:currency ?currency ;
        ins:limitScope ?scope .
    ?contract ins:ontologyVersion ?ontologyVersion ;
        ins:contractDigest ?contractDigest .
    ?evidence ins:sourceSha256 ?sourceDigest ;
        ins:evidenceText ?quote ;
        ins:startOffset ?start ;
        ins:endOffset ?end .
  }
}
ORDER BY ?assertion ?start ?end
```

Without a named-graph deployment, omit GRAPH as companion `04_evidence_lineage.rq` does. Every required pattern participates in the answer contract: a missing hop produces no row rather than an answer with a blank citation. The full proposal and interpretation remain in JSONL, so an audit application joins their returned IDs to those immutable records.

The qualified limit retains amount, currency, and scope. Acceptance of `USD` requires its separate source span, not merely a dollar sign. Exact quotes and code-point offsets must still be checked against the source digest; strings stored in RDF do not prove their own accuracy.

For multiple occurrences, specify whether all passages, a sufficient set, or one per component is required. `DISTINCT` may conceal duplicated assertions or evidence; understand duplicates before suppressing them.

## Multi-hop evidence is part of the answer

An answer is evidence-backed only when its citation chain is complete and relevant. Retain assertion and interpretation IDs, ontology and contract versions, source digest, exact quote, offsets, and acceptance lineage even when the user sees a compact response.

SPARQL property paths can shorten a known chain, for example when checking existence:

```sparql
PREFIX data: <https://example.org/insurance/data#>
PREFIX ins: <https://example.org/insurance/ontology#>
PREFIX prov: <http://www.w3.org/ns/prov#>

ASK WHERE {
  GRAPH <urn:example:insurance:trusted:v1> {
    data:trusted-P-001
      prov:wasDerivedFrom/ins:evidenceText ?quote ;
      ins:mappedByContract/ins:contractDigest ?digest .
  }
}
```

The ASK query tests path existence, not evidence support. Arbitrary-length paths such as `*` or `+` can cross unintended artifact types or versions and may be expensive. Use bounded, typed paths for evidence closure unless the graph model and query plan justify something broader.

Be cautious with `OPTIONAL`. It is valuable for genuinely supplementary data, such as a page number that may be unavailable. It is dangerous for mandatory citations: an answer can survive while its evidence variables remain unbound. Put required evidence in the main graph pattern, or add an explicit completeness audit for records that lack it.

Query separately stored provenance deliberately and join stable IDs; default-graph union behavior is deployment-specific. PROV-O derivation and acceptance links complement, rather than replace, source evidence [STD-PROV-O].

## Valid empty is not failed—and neither is always informative

A successful SPARQL SELECT query can return zero solutions. That is a valid result under the query semantics [STD-SPARQL]. It is different from a syntax error, rejected request, authentication failure, timeout, unavailable endpoint, or client parsing failure. Application code must not catch all of these conditions and convert them to “no evidence found.”

Unfortunately, an empty result does not always prove absence. A misspelled predicate, wrong named graph, stale projection, incompatible datatype, over-restrictive join, or authorization-filtered view can also yield no rows, depending on the deployment. Treat these states distinctly:

| State | Meaning | Required behavior |
|---|---|---|
| `answered` | Query succeeded and returned one or more contract-valid rows | Validate answer and citations |
| `valid_empty` | Query succeeded with zero rows after controls establish that the dataset and query were usable | Report absence only within the query’s scope |
| `query_failed` | Execution, transport, authorization, timeout, or result processing failed | Surface the diagnostic; never claim absence |
| `indeterminate` | Query succeeded but controls or dataset identity are insufficient to interpret emptiness | Inspect graph, query, and bindings before concluding |

The fourth state is an engineering safeguard for real systems, not a SPARQL result form.

Record query digest, bindings, engine, dataset digest, status, row count, and error category. A positive control with a known assertion must match; otherwise empty is not credible absence. Diagnose one hop at a time and check graph names and manifests before relaxing filters. Never “fix” emptiness by making evidence optional.

## Optional vector seeding with graph expansion

**Research synthesis and engineering recommendation:** hybrid retrieval can use lexical or vector search to propose starting points, followed by graph traversal for structured context and evidence. The supplied ontology guide is a secondary synthesis, so verify specific research claims against its original sources [SYN-KG-GUIDE]. The following workflow is a design choice, not a requirement of SPARQL:

![Figure 13.1 — Vector seeding with bounded graph expansion](diagrams/v1-hybrid-retrieval.svg)

*Figure 13.1. Vector search proposes starting points, identity and access filters reject stale or unauthorized seeds, and only bounded expansion through accepted assertions produces an evidence-bound answer with citations. Source: `shared/diagrams/v1-hybrid-retrieval.dot`.*

Vector similarity generates seeds, not facts or identity. Pin the model, index snapshot, source namespace, metric, and top-k. Resolve stale seeds against current authorized identifiers and source revisions before expansion.

Expand only required relationships with hop, node, time, and result budgets. A seed still needs an accepted assertion and evidence path. No seeds does not mean graph absence; use a structured fallback when appropriate and retain stage diagnostics.

Vector search tolerates paraphrase; structured queries excel at known identifiers and constraints. Hybrid retrieval adds another versioned failure surface, so adopt it only when evaluation justifies the complexity.

## Evaluate answers and citations separately

Build an adjudicated question set with expected answers, required evidence, alternatives, and unanswerable cases, using family-disjoint evaluation where possible. Include near misses: wrong scope or revision, non-supporting passages, and candidate-only evidence.

Measure at least:

- **Answer correctness:** values, entities, relations, qualifiers, polarity, and scope against adjudicated answers.
- **Answer completeness:** required assertions or qualifiers omitted from the result.
- **Citation precision:** returned citations that actually support the associated answer component.
- **Citation recall:** required supporting evidence recovered where the question demands exhaustive support.
- **Path validity:** every answer traverses the required accepted-assertion and provenance chain.
- **Empty/error behavior:** valid absences, true failures, and indeterminate states classified correctly.
- **Operational behavior:** latency, timeouts, result sizes, and graph-expansion budgets under a recorded configuration.

A correct answer can have an irrelevant citation, and a wrong answer can quote a real passage. Check quote/span integrity deterministically but adjudicate semantic support; answer accuracy and citation precision remain separate [SYN-ENGINE-GUIDE].

For vector-seeded runs, measure seed recall separately from final answer recall to localize retrieval failures.

## Practical verification

For the companion emergency-limit and evidence-lineage queries, verify these fixture classes before drawing conclusions:

1. a complete accepted chain returns the expected answer and exact evidence;
2. a missing evidence hop excludes the assertion and triggers the completeness audit;
3. a candidate-only assertion never appears in the trusted query;
4. a known-absent binding returns `valid_empty` only after positive controls pass;
5. a deliberately invalid query produces `query_failed`, never `valid_empty`;
6. a wrong graph or stale projection is detected as `indeterminate` by the run controls; and
7. a vector seed from an old source revision is rejected or remapped explicitly, not silently combined with current evidence.

Record the actual engine because query planning, dataset defaults, and errors at transport level are deployment concerns. Only `verification.json` can establish that a companion query was parsed or executed and what it returned.

## Common mistakes and trade-offs

- **Dropping qualifiers or requiring only OPTIONAL evidence.** Yield rises while meaning and citation guarantees fail.
- **Conflating empty and error.** Query, graph, dataset, and access bound emptiness; exceptions can hide outages.
- **Using unrestricted paths or returning all context.** Both mix irrelevant material and increase cost; enforce typed paths and budgets.
- **Reporting only answer accuracy.** Citations and failure behavior can regress unnoticed.

## Exercises and expected outcomes

1. **Break one hop:** Remove `prov:wasDerivedFrom` from a fixture copy. Expected outcome: SELECT omits that assertion and diagnostics locate the missing evidence link.
2. **Optional evidence:** Make the occurrence pattern OPTIONAL. Expected outcome: answers can have unbound citations; revert this for trusted retrieval.
3. **Empty versus failure:** Query an absent policy, then add a syntax error. Expected outcome: controlled `valid_empty` first, then `query_failed` without an absence claim.
4. **Stale vector seed:** Seed from an older revision. Expected outcome: revision checks prevent mixing and record empty, indeterminate, or documented fallback behavior.
5. **Citation scoring:** Pair a correct limit with a definition-only quote. Expected outcome: answer and quote-existence checks may pass, but semantic citation support fails.

## Summary

Evidence-backed retrieval begins with a precise competency-question contract and explicit graph state. SPARQL traverses accepted assertions to graph-resident contracts and exact occurrences; stable IDs join the external proposal and interpretation records. Required, typed paths keep citations bound. Zero rows, execution failures, and indeterminate emptiness remain distinct. Vector search can supply candidate seeds, never trusted evidence itself. Evaluate answers, citation support, provenance completeness, and failure behavior separately.

## References

- [STD-SPARQL] — W3C, *SPARQL 1.1 Query Language*, https://www.w3.org/TR/sparql11-query/. Normative standard; verify current status before release.
- [STD-PROV-O] — W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/. Normative standard; verify current status before release.
- [SYN-KG-GUIDE] — Synanton, *Ontologies & Knowledge Graphs in Practice*, `synanton/ontology_kg_guide.epub`. Secondary research synthesis and engineering reading guide; retrieved 2026-12-10. Verify original papers for specific reported results; snippets are not runtime-verified reference implementations.
- [SYN-ENGINE-GUIDE] — Synanton, *Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-engine-guide.md`, especially Section 8.6. Engineering recommendations; retrieved 2026-12-10.


# Chapter 14. Evaluating the Whole Pipeline {#chapter-14}

## Learning objectives and prerequisites

By the end of this chapter, you should be able to:

- construct an adjudicated, document-family-disjoint evaluation set;
- score contracts, evidence, assertions, ontology mappings, identity, retrieval, and citations without treating one as a proxy for another;
- use T-F1, G-F1, graph edit distance (GED), and semantic similarity as bounded diagnostics;
- organize failures with a shared taxonomy and negative fixtures; and
- define release gates whose results are reproducible.

Read Chapters 5–13 first. This harness is an **engineering recommendation**, not a standard or benchmark result. Examples are conceptual; only `examples/generic-insurance/verification.json` records companion execution.

## Why a single graph score is insufficient

Valid JSON can cite a real span and still reverse an exclusion; a correct source proposal can fail because the ontology lacks a suitable relation. Even a correct answer may have an unrelated citation.

Evaluate each decision at its own boundary, then their composition. SHACL establishes conformance to declared shapes, not source fidelity or semantic correctness [STD-SHACL]. This separation is Synanton engineering guidance, not independent experimental evidence [SYN-ENGINE-GUIDE].

![Figure 14.1 — Independent evaluation scorecards feeding a decision panel](diagrams/v1-evaluation-layers.svg)

*Figure 14.1. Adjudicated sources feed independent contract, evidence, assertion, mapping, identity, retrieval, and citation scorecards, and a decision panel combines per-layer gates instead of hiding one layer’s failure inside a single aggregate score. Source: `shared/diagrams/v1-evaluation-layers.dot`.*

A failed upstream item remains visible downstream as blocked or not evaluable. Do not silently remove it from every denominator.

## Build the reference before choosing metrics

**Family-disjoint means split before chunking.** Group revisions, translations, near-duplicates, and documents derived from the same original into one family. Assign whole families to training, validation, or test partitions; only then create chunks and assertions. Few-shot demonstrations and training examples come from the training partition, never the test partition.

Qualified reviewers should independently inspect the exact source, proposed assertion, mapping, and required citations. Adjudication resolves disagreements where possible, but the dataset must preserve dissent and genuinely unresolved cases. Include positive assertions, correct abstentions, ambiguous references, and ontology gaps. Model or teacher output is a candidate label, not gold.

Version the annotation guide, family IDs, source and split digests, reviewer decisions, and adjudication status. Freeze the test manifest before prompt or model selection. Small reviewed sets aid diagnosis but limit statistical conclusions.

## A layered metric contract

Report counts beside rates, confidence intervals where meaningful, and results by family and error type. Define zero-denominator behavior explicitly.

| Layer | Minimum measurements | What the layer cannot prove |
|---|---|---|
| Contract | parse rate; schema-valid rate; complete-chunk rate; duplicate-key and malformed-line counts | Evidence support or meaning |
| Evidence | exact quote/span accuracy; correct document revision; evidence precision/recall; unsupported-assertion rate | Correct assertion or mapping merely because a quote exists |
| Assertion | one-to-one assertion precision/recall/F1; subject, object, relation, statement-kind, polarity, modality, attribution, scope, and qualifier scores; redundancy; false abstention | Ontology conformance or graph identity |
| Mapping | class/relation mapping accuracy; domain/range and qualifier conformance; false forced-mapping rate; ontology-gap and ambiguity detection precision/recall | That lexical similarity establishes equivalence |
| Identity and projection | same/different decision precision/recall; false-merge and false-split rates; occurrence linkage; provenance completeness; accepted-assertion/RDF round-trip checks | Retrieval usefulness or source truth |
| Retrieval | competency-question answer accuracy or set precision/recall; unsupported-answer rate; abstention accuracy | Citation adequacy |
| Citation | resolvable citation rate; citation precision/recall; source-support adjudication for each answer–citation pair | Answer correctness by itself |

For assertions, use maximum one-to-one matching so duplicates cannot become multiple true positives. Keep exact matching and an adjudicated semantic-equivalence match as separate reports. A “complete assertion” match must include every material qualifier; component scores explain partial failures but must not inflate the strict score.

Validation itself also needs measurement: negative-fixture detection rate, false acceptance of should-reject cases, and false rejection of valid controls. For retrieval, pre-register each question’s expected answer set, acceptable abstention, and required evidence. A right answer with a non-supporting citation fails the combined answer-and-citation check.

## Worked scoring example

Suppose an adjudicated family contains four complete assertions. A system emits five; three match one-to-one under the frozen policy. Then assertion precision is `3/5 = 0.60`, recall is `3/4 = 0.75`, and F1 is `2PR/(P+R) ≈ 0.667`.

The unmatched gold assertion is one omission candidate. The two unmatched outputs are not automatically two hallucinations: adjudication may identify a wrong relation, an unsupported invention, or an unreviewed but source-supported assertion absent from an incomplete reference. Keep reference-set mismatch and source support as separate judgments. Record why each item matched or failed rather than storing only the three aggregates.

## What graph-oriented metrics add—and omit

Ghanem and Cruz evaluate flat text-to-triple construction with T-F1, G-F1, G-BS/GM-GBS, GED, and edit-path-based hallucination and omission analysis [RES-GHANEM-2025]. These are useful **primary research** results for that task, but transferring the metric names to this richer pipeline requires explicit definitions.

| Diagnostic | Appropriate use | Limitation requiring another layer |
|---|---|---|
| T-F1 | Compare triple precision/recall under a frozen normalization and matching rule | Sensitive to surface and identifier choices; ignores qualifiers and may hide broken graph connectivity |
| G-F1 | Assess graph-level correspondence with the implementation’s matching algorithm fully specified | Strict whole-graph variants can make one local error fail an entire graph; different “graph match” algorithms are not interchangeable |
| GED | Summarize node/edge insertion, deletion, and substitution cost; lower is better | Costs need not reflect semantic severity; a distance alone does not identify the responsible stage or provide an edit path |
| Semantic similarity | Flag plausible paraphrases and near misses for review | Similar labels or embeddings do not prove relation equivalence, evidence support, or identity |

The study’s observation that G-BS often remained high is a warning against reading lexical similarity as exactness. Its synonym threshold is likewise not an ontology-alignment rule. `covers`, `excludes`, and `is eligible for` can share vocabulary while differing operationally. Rich assertions also make a flat triple score incomplete even when its arithmetic is correct.

The paper’s postprocessing offers another caution: outputs lacking the desired structure could be replaced by an empty-graph sentinel, increasing omissions while underestimating hallucinations. Therefore report raw contract failures, empty-output rate, postprocessed graph scores, hallucination, and omission together. Never award a system for producing nothing [RES-GHANEM-2025].

## Error taxonomy and adversarial fixtures

Assign one primary cause and any secondary causes to every failure. Useful categories are `contract_error`, `evidence_mismatch`, `subject_error`, `object_error`, `relation_error`, `statement_kind_error`, `polarity_error`, `modality_error`, `attribution_error`, `scope_error`, `qualifier_error`, `unsupported_mapping`, `ontology_gap`, `identity_error`, `reference_resolution_error`, `projection_error`, `retrieval_error`, `citation_error`, `redundancy_error`, `false_abstention`, and `unsupported_assertion` [SYN-DEVELOPER-GUIDE].

Negative fixtures turn that vocabulary into repeatable tests:

| Fixture | Required outcome |
|---|---|
| Malformed JSONL or duplicate keys | Contract failure; no downstream acceptance |
| Exact quote from the wrong revision, or an altered span | Evidence failure even if the words appear elsewhere |
| Exclusion emitted as a positive coverage grant | Polarity/statement-kind failure; SHACL validity cannot rescue it |
| Table number without row/header context or supported currency | Quarantine; no invented subject or unit |
| Similar but unjustified ontology property | Unsupported mapping, not a successful canonicalization |
| Same-name distinct entities and known aliases | No name-only merge; separately measure missed valid links |
| Correct answer paired with an unrelated quotation | Citation-support failure |
| Changed source, prompt, ontology, or contract | New cache namespace; never reuse the stale artifact |

Pair every negative fixture with a near-neighbor valid control. Otherwise a validator that rejects everything appears perfect.

## Practical verification and release gates

Persist raw and parsed outputs, match pairs, item diagnostics, and metrics. Pin data digests, prompt/model revisions, decoding settings, ontology/shapes digests, identity policy, projection code, queries, and evaluator version. Reconcile summary counts with the item ledger. Test the scorer with known matches, duplicates, empty outputs, and zero denominators.

**Engineering release gate:** require every hard negative fixture to fail closed, no unresolved provenance link in accepted RDF, and no regression beyond a predeclared threshold in any critical layer. Do not compensate for a false merge or unsupported citation with a higher triple F1. The companion capstone’s actual command status and outputs must be read from `verification.json`; this chapter supplies no execution result.

## Common mistakes and trade-offs

- **Random chunk splits:** inflate scores through related passages. Family splitting costs dataset size but measures transfer more honestly.
- **Only strict matching:** penalizes valid paraphrases. Only similarity matching accepts semantic drift. Publish both with adjudication.
- **Micro-averaging alone:** lets large families dominate. Add per-family and macro views, accepting noisier small-sample estimates.
- **Optimizing abstention or hallucination alone:** rewards empty systems. Jointly measure omissions, false abstentions, and supported coverage.
- **Automatic reference completion:** can convert model bias into gold. Reference additions need source review and a versioned adjudication record.
- **Excessive release dimensions:** increase review effort. Start with a small fixture set, but never collapse safety-critical identity and citation gates into an average.

## Exercises and expected outcomes

1. **Detect leakage.** Split two revisions of one policy into different partitions, then repair the split. *Expected outcome:* both revisions and their chunks share one family and one partition; the split manifest changes.
2. **Score without hiding failure.** Add one duplicate prediction to the worked example. *Expected outcome:* the duplicate cannot add a true positive; redundancy rises and the one-to-one ledger explains the change.
3. **Interpret emptiness.** Compare an empty graph with an unsupported triple. *Expected outcome:* the former has omission/false-abstention risk but little generated-content hallucination; neither is accepted as generally better.
4. **Localize a defect.** Use a correct source proposal mapped from “excludes” to `covers`. *Expected outcome:* assertion extraction can pass while mapping and end-to-end citation-supported answering fail.
5. **Test the validator.** Reject every input. *Expected outcome:* negative detection is high, but valid-control false rejection exposes the useless policy.

## Summary

Trustworthy evaluation is a chain of explicit measurements, not a leaderboard scalar. Family-disjoint adjudication anchors the data; layered metrics localize defects; graph metrics provide constrained diagnostics; typed errors and negative fixtures make regressions actionable. Answers and citations must pass together, and only the companion verification record can establish execution.

## References

- **[RES-GHANEM-2025]** Ghanem, H., and Cruz, C. (2025). “Fine-tuning or prompting on LLMs: evaluating knowledge graph construction task.” *Frontiers in Big Data*, 8, 1505877. DOI: [10.3389/fdata.2025.1505877](https://doi.org/10.3389/fdata.2025.1505877). Primary article in `synanton/evaluating-kg-construction.epub`, especially ch003–ch005 (Sections 2–4). Reader-added ch009–ch016 are not additional experiments.
- **[STD-SHACL]** W3C. *Shapes Constraint Language (SHACL).* Normative specification: <https://www.w3.org/TR/shacl/>.
- **[SYN-ENGINE-GUIDE]** *Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-engine-guide.md`, Sections 8 and 12. Engineering recommendations for stage-separated evaluation and adjudicated data.
- **[SYN-DEVELOPER-GUIDE]** *Developer Guide: Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-developer-guide.md`, Sections 8–11. Illustrative diagnostics, fixture, reproducibility, and metric guidance; not a runtime result.


# Chapter 15. Prompting, Fine-Tuning, and Generalization {#chapter-15}

## Learning objectives and prerequisites

By the end of this chapter, you should be able to:

- describe the conditions actually compared by Ghanem and Cruz;
- distinguish zero-shot, few-shot, fine-tuned, and fine-tuned-plus-shots runs;
- interpret in-domain WebNLG results together with KELM-sub transfer results;
- explain hallucination, omission, and postprocessing interactions; and
- design a fair adaptation study without assuming that fine-tuning must win.

Chapter 14’s evaluation harness is a prerequisite. This chapter reports **primary research** from the supplied article and separately identifies **engineering recommendations**. It does not report a new model run.

## What the primary study tested

Ghanem and Cruz define text-to-knowledge-graph construction as turning text into factual `(subject, predicate, object)` triples. They compare Llama2 7B and 13B, Mistral-7B-v0.1, and Starling-7B. Their WebNLG+2020 data are the version curated by Han et al.; KELM-sub supports additional transfer experiments [RES-GHANEM-2025].

A crucial scope limit appears in Section 3.3: the main prompts contain task guidance and, for few-shot runs, demonstrations, **without a support ontology description**. Consequently, this is not an evaluation of ontology interpretation, ontology-gap detection, SHACL validation, identity governance, or evidence-backed RDF projection. Do not use its scores as evidence for those layers.

The source hierarchy also matters. EPUB ch001–ch008 contain the article front matter, article text, statements, and references. Ch009–ch016 are reader-added referenced-publication and developer-guide material. They are not eight more experiments by Ghanem and Cruz and cannot corroborate the article’s numerical findings.

## Four conditions, not three interchangeable labels

The naming convention encodes both parameter adaptation and inference-time demonstrations:

| Condition | Parameters | Demonstrations at inference |
|---|---|---|
| Base zero-shot (`model-0`) | Original base model | None |
| Base few-shot (`model-7` or `model-6`) | Original base model | Seven WebNLG examples, or six KELM-sub examples where stated |
| Fine-tuned zero-shot (`model-FT-0`) | WebNLG-trained adapter | None |
| Fine-tuned plus shots (`model-FT-7` or `FT-6`) | WebNLG-trained adapter | Examples from the named dataset |

Seven WebNLG shots were manually selected with graph sizes from one through seven triples; six KELM-sub shots corresponded to its maximum graph size. Fine-tuning used the WebNLG training data with 4-bit quantization and LoRA adapters through QLoRA/bitsandbytes/PEFT. Thus `FT-7` is not an alternative name for fine-tuning alone, and `FT-6` was not trained on KELM-sub. Shot provenance must accompany every comparison [RES-GHANEM-2025].

## In-domain results do not support a universal winner

The article reports substantial in-domain gains for some fine-tuned configurations, especially Mistral with added demonstrations. Selected values below are reported results, not reproductions. Higher G-F1 and T-F1 are better; lower GED is better.

| WebNLG+2020 condition | G-F1 | T-F1 | GED |
|---|---:|---:|---:|
| Mistral-7 | 18.72 | 28.44 | 10.13 |
| Mistral-FT-7 | 34.68 | 49.11 | 6.69 |
| Llama2-7b-7 | 11.80 | 20.88 | 12.66 |
| Llama2-7b-FT-0 | 3.82 | 15.41 | 15.78 |

The first pair supports fine-tuning plus shots for Mistral on these metrics. The second deliberately compares different shot conditions and shows why “fine-tuned” alone is not a sufficient conclusion: fine-tuned Llama2-7b with zero shots underperforms the original model with seven shots.

Even equal-shot comparisons require every metric. Starling-FT-0 improves G-F1 over Starling-0, but its reported G-BS falls from 86.29 to 72.86 and omissions rise from 33.24 to 42.78. Likewise, adding shots can improve structural metrics while worsening hallucination for a particular model. The defensible claim is conditional: an adaptation strategy improved a named model on a named dataset, metric, and configuration.

## Transfer is a separate acceptance test

On KELM-sub, WebNLG fine-tuning did not preserve the in-domain advantage. The following are again the article’s reported values:

| KELM-sub test condition | Shot source | G-F1 | T-F1 |
|---|---|---:|---:|
| Mistral-7 | WebNLG | 5.50 | 11.35 |
| Mistral-FT-0 | None | 2.17 | 8.55 |
| Mistral-FT-7 | WebNLG | 2.89 | 9.92 |
| Mistral-6 | KELM-sub | 12.00 | 31.08 |
| Mistral-FT-6 | KELM-sub | 4.00 | 17.66 |

Most diagnostic is the controlled last pair: with six KELM-sub demonstrations, the original Mistral outperforms the WebNLG-fine-tuned Mistral on both shown measures. The authors interpret the broader pattern as reduced generalizability after WebNLG specialization. This justifies testing transfer; it does not prove that every fine-tuning method causes forgetting, because the study is limited to its models, QLoRA setup, datasets, and prompts [RES-GHANEM-2025].

For an insurance system, analogous tests should include unseen document families, revised clause formulations, and a second domain or relation distribution. A model can learn benchmark-specific surface conventions rather than a reusable extraction policy.

## Hallucination, omission, and the empty-output trap

The paper uses **hallucination** for generated triples absent from the reference graph and **omission** for reference triples missing from the generation; redundancy is repeated generated information. These reference-relative counts are not identical to this book’s stronger source-support judgment. An incomplete gold graph can label a source-supported triple as a mismatch, while a reference-matching triple still needs its evidence checked.

Postprocessing complicates interpretation. The authors apply rules to remove corrupted text outside generated triple lists. When output lacks the desired structure, they substitute an empty-list sentinel so omissions remain measurable, explicitly noting that this underestimates hallucinations. Their discussion of Llama2 shows the practical consequence: very low hallucination can coincide with extremely high omission.

Therefore preserve and score two views:

1. **Raw-output view:** malformed output, contract failure, empty response, and recovery rate.
2. **Postprocessed-graph view:** graph metrics, hallucination, omission, and redundancy under a published deterministic transformation.

Never silently repair malformed output in the governed capstone. A repaired research graph may be useful for comparison, but it is not automatically an accepted assertion. Always inspect hallucination together with omission, empty-output rate, and raw parse failures [RES-GHANEM-2025].

Semantic similarity needs the same caution. The article introduces GM-GBS to treat sufficiently similar graph elements as synonyms and provides qualitative examples. That threshold is not a general ontology-equivalence rule, and the authors acknowledge the absence of a comprehensive error analysis. Use similarity to route cases for adjudication, not to authorize a mapping.

## A fair adaptation experiment

The following is an **engineering recommendation**, extending the study rather than claiming to reproduce it [SYN-ENGINE-GUIDE]. Establish reviewed labels and family-disjoint splits first. Then run four arms: base zero-shot, base few-shot, fine-tuned zero-shot, and fine-tuned with exactly the same demonstrations as the base few-shot arm. Repeat the comparison on a transfer dataset, labeling where every demonstration originated.

Keep canonical input text, extraction contract, decoding policy, raw parser, postprocessor, and evaluation implementation constant within each comparison. Pin base-model and tokenizer revisions, adapter digest, training/validation/test manifests, prompt bundle, shot IDs, and random seeds. Record training and inference cost, latency, failures, and raw responses separately from semantic scores.

Prompt demonstrations must come only from the training partition and should cover negation, modality, qualifiers, difficult references, and legitimate abstention—not merely easy positive triples. In this book’s architecture, prompts initially request source-level semantic proposals. Ontology interpretation follows against a bounded, versioned slice; forcing the target ontology into the extraction prompt would change the task being evaluated.

Fine-tune only when there is a reviewed reason to expect improvement over prompting, such as recurring source-language errors with adequate adjudicated examples. Do not train away ontology gaps or unresolved reviewer disagreement. Acceptance requires improvement in complete assertions and evidence support without unacceptable transfer, abstention, identity, or citation regressions. Lower training loss and higher JSON validity are insufficient.

## Practical verification

Before any separately authorized model execution, test the harness with stored synthetic responses. Verify that arm metadata cannot confuse base with adapter runs or WebNLG with KELM shots; that raw and postprocessed records remain linked; that empty outputs affect the intended denominators; and that the test partition is absent from prompts and training files.

For each reported comparison, produce a one-page evidence sheet: exact condition names, dataset and split digests, metric definitions, counts, postprocessing version, and execution status. Numerical values copied from the article must be labeled **recorded primary-research results**, while local outputs require their own verification record. The offline capstone does not require model downloads, GPU work, external APIs, or fine-tuning.

## Common mistakes and trade-offs

- **Comparing FT-0 with base few-shot and calling it a pure fine-tuning effect:** shot presence differs.
- **Borrowing shots from the test family:** leaks the target and invalidates transfer measurement.
- **Reporting only the best metric:** hides omission, hallucination, or cross-domain regressions.
- **Treating postprocessing as free:** it can convert malformed content into misleading empty graphs.
- **Adding ontology context midway through a comparison:** changes the task and prompt confound.
- **Fine-tuning too early:** spends compute and adds adapter/version maintenance before label quality justifies it.

Zero-shot minimizes preparation and supports rapid diagnosis. Few-shot adds prompt tokens and example-selection sensitivity but no training pipeline. Fine-tuning adds data, compute, deployment, and maintenance costs in exchange for possible specialization. Fine-tuned plus shots combines both cost profiles; none is universally preferable.

## Exercises and expected outcomes

1. **Decode the arms.** Explain `Mistral-FT-6` on KELM-sub. *Expected outcome:* WebNLG-fine-tuned Mistral evaluated with six KELM-sub demonstrations, not a model fine-tuned on KELM-sub.
2. **Reject an overclaim.** Assess “fine-tuning always improves extraction.” *Expected outcome:* rejected using Llama2-7b-FT-0 and the KELM-sub same-shot Mistral comparison, with conditions named.
3. **Diagnose suspicious hallucination.** A system emits almost no unsupported triples but has many empty outputs. *Expected outcome:* inspect raw parse failures, empty-output rate, omissions, and the empty-sentinel postprocessing rule before calling it precise.
4. **Protect ontology claims.** Propose citing the study to prove better ontology mapping. *Expected outcome:* rejected because its main prompts contain no support ontology and its task is flat triple construction.
5. **Design a controlled decision.** Choose between base few-shot and fine-tuned plus shots. *Expected outcome:* identical shots and evaluation inputs, family-disjoint holdout and transfer tests, layered metrics, and explicit cost/regression criteria.

## Summary

Ghanem and Cruz provide a nuanced comparison, not a universal fine-tuning endorsement. In-domain gains coexist with model- and metric-specific exceptions and weaker KELM-sub transfer. Faithful interpretation requires exact arm names, shot provenance, raw-versus-postprocessed accounting, and joint hallucination/omission analysis. For governed construction, adaptation is justified only by adjudicated, layered evidence.

## References

- **[RES-GHANEM-2025]** Ghanem H., and Cruz, C. (2025). “Fine-tuning or prompting on LLMs: evaluating knowledge graph construction task.” *Frontiers in Big Data*, 8, 1505877. DOI: [10.3389/fdata.2025.1505877](https://doi.org/10.3389/fdata.2025.1505877). Primary article in `synanton/evaluating-kg-construction.epub`: ch001–ch008; Sections 3.3–3.6 and 4.2–4.6 supply the prompts, postprocessing, tables, transfer analysis, and strategy guidance. Reader-added ch009–ch016 are secondary/reader material, not additional experiments.
- **[SYN-ENGINE-GUIDE]** *Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-engine-guide.md`, Sections 8–9 and 12. Engineering recommendations for adjudicated comparisons, family-disjoint data, version pinning, and training gates; not experimental evidence of a local improvement.


# Chapter 16. Capstone: Reproducible Knowledge Evolution {#chapter-16}

## Learning objectives and prerequisites

By the end of this chapter, you should be able to:

- run the synthetic insurance artifact chain offline through SPARQL-backed evidence retrieval;
- trace a returned value to its proposal, interpretation, validation, and exact citation;
- distinguish candidate quarantine from trusted promotion;
- evolve a source revision and an ontology without rewriting history; and
- add cache namespaces, artifact manifests, and architecture decision records (ADRs).

Read Chapters 5–14. Local files supply implementation evidence; only `examples/generic-insurance/verification.json` authorizes execution claims. No console output is invented. Evolution workspaces, caches, and ADRs are **design-only exercises**, not features of `run_demo.py`.

## One offline path, one promotion gate

The capstone uses hand-authored synthetic proposals rather than a model. It needs no credentials, model download, GPU, Synanton checkout, or runtime network service. RDF supplies the graph representation, SHACL checks declared graph constraints, PROV-O supplies derivation links, and SPARQL defines query behavior [STD-RDF] [STD-SHACL] [STD-PROV-O] [STD-SPARQL].

![Figure 16.1 — One offline path and one promotion gate](diagrams/v1-capstone-pipeline.svg)

*Figure 16.1. The capstone follows one offline artifact chain from pinned source and contracts through proposals, interpretations, validation, candidate graph, trusted seed, and queries; only the single promotion gate admits accepted assertions, while held review items and the run manifest remain auditable. Source: `shared/diagrams/v1-capstone-pipeline.dot`.*

Prepare dependencies in an approved environment before going offline, or use an already provisioned environment. From the repository root:

```bash
cd examples/generic-insurance
python3 -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check rdflib pyshacl
.venv/bin/python -m pip install --no-index -r requirements.txt
.venv/bin/python run_demo.py
.venv/bin/python -m unittest discover -s tests -v
```

The runner checks installed packages against `requirements.txt` and calls `run_pipeline()` for the demo and tests. Success should emit `build/trusted_graph.ttl`, `build/query_results.json`, and `build/report.json`; failure should emit no new success artifact. An old `build/` file does not prove a current run.

**Recorded result:** `verification.json` reports exit code 0 for the demo and tests: eight spans checked, P-001 through P-004 promoted, P-005 held, five queries checked, and six tests passed. A repeated run was byte-identical. These are preserved results, not an independent rerun for this chapter. Fresh installation required package access; executed demo/test runtime was offline.

## Follow the exact artifact chain

### 1. Source and contract

`source/policy.txt` contains the clause, exception, schedule rows, and exclusions sentence. `contract.json` pins its path, document IRI, and digest, plus ontology/taxonomy IRIs, versions, and digests. Offsets are half-open, zero-based Unicode code points—not UTF-8 bytes or UTF-16 units.

### 2. Source-level proposals

`proposals.jsonl` holds authored fixtures P-001 through P-005, preserving wording, statement kind, relation, qualifiers, evidence, and source digest. P-001, P-003, and P-004 separately cite `Currency: USD`; none is generated gold.

### 3. Versioned interpretations and dispositions

`interpretations.jsonl` pins every proposal to current contract/ontology/taxonomy digests with mapping rationale. I-001 through I-004 are mapped and accepted. I-005 is `ontology_gap` plus `hold`: ontology 1.0.0 lacks policy-level exclusion enumeration, and `LimitException`’s `exceptionCause` is not a substitute.

### 4. Deterministic validation

`run_pipeline()` checks versions, JSONL structure, identities, exact slices, ownership, mapped terms, dispositions, graph separation, and JSON/RDF evidence correspondence, then applies `shapes.ttl` to candidate and promoted data. Tests mutate evidence, a monetary amount, the gap decision, and ontology/contract digests through this same path. These controls do not replace semantic review.

### 5. Candidate RDF and accepted-only promotion

`candidate_graph.ttl` is a supplied candidate-projection fixture, not regenerated by the runner. It quarantines candidate assertions, evidence, and P-005’s review item; `trusted_seed.ttl` holds only reviewed context. Promotion copies accepted owned resources with their dependencies and creates `TrustedAssertion` records. CandidateAssertion and ReviewItem records cannot leak, so P-005 remains inspectable without becoming trusted.

### 6. SPARQL and expected answers

Queries 01–04 run against trusted data plus ontology/taxonomy vocabulary; query 05 deliberately reads the candidate review queue. `query_expectations.json` declares graphs, columns, and exact rows. Mismatch fails the run; actual results are stored only after all gates pass. Query execution does not prove semantic adequacy.

### 7. Citation closure

Use `04_evidence_lineage.rq` for proposal/interpretation IDs, offsets, exact text, and contract digest. Group by proposal, never by benefit label. P-001, P-003, and P-004 require main and currency evidence; P-002 requires its exception passage.

Resolve each evidence node’s source path/digest in trusted RDF and check `source_text[start:end] == evidenceText` against pinned source. Render answers with qualifiers and spans. Query 05 cites a **review item**, not an accepted exclusion.

Inspect `build/report.json` and `build/query_results.json`, then compare their identities with `verification.json`; expectations are not execution records.

## Add evolution management without adding a second promoter

Add cache and ADR management externally while retaining `run_pipeline()` as the only promoter. Copy the complete example for each variant and never overwrite baseline artifacts. Record every interpretation-bearing input in a manifest:

```text
cache_key = SHA256(canonical_json({
  source, proposals, interpretations, contract, ontology, taxonomy,
  shapes, candidate_graph, trusted_seed, query_files,
  query_expectations, runner_code, requirements, runtime, citation_policy
}))

build/runs/<run-id>/
  manifest.json          # externally authored full input/config digests
  report.json            # emitted by run_pipeline
  trusted_graph.ttl      # emitted only after all gates pass
  query_results.json     # emitted only after all gates pass
```

Reuse only exact key matches. Derive stage keys from that stage’s inputs; any input change still changes the full run key. Store variants in distinct output directories with the existing API:

```bash
.venv/bin/python -c 'from pathlib import Path; from run_demo import run_pipeline; run_pipeline(Path("build/runs/ontology-1.1.0"))'
```

Output must remain inside the example workspace. The runner creates neither manifest, cache registry, nor ADR. Exact cache namespaces and immutable artifacts are engineering recommendations [SYN-DEVELOPER-GUIDE].

## Evolution A: revise the source

In a **copy**, change `$2,500` to `$3,000` and nothing else. Expected outcome: a `source_reference` failure because the bytes no longer match `contract.json`, with no new trusted artifact. Equal length does not preserve identity.

For a valid source v2, propagate the change:

1. Assign `synthetic-policy-v2` and a new document IRI; recompute the source digest and every span. Update the contract, seed document, and RDF evidence references.
2. Create fresh proposal/statement IDs, such as P-101/S-101 through P-105/S-105. Update the emergency amount, surface, quote, and dependent limit reference, plus `source_sha256` in **all five** proposals.
3. Mint corresponding interpretation IDs, update the emergency mapping surface/rationale and every contract digest, and preserve the baseline bundle.
4. Update candidate RDF identifiers/owner links, contract/source pins, emergency amount/quote, every evidence digest, seed identity/digest, and affected query expectations.
5. Run into `build/runs/source-v2`. Expected outcome: the four mapped successors pass complete revalidation with 3000.00 and v2 citations; the exclusion successor remains held and baseline v1 is unchanged.

All source-scoped cache entries miss. Never reuse citations because offsets still select plausible text.

## Evolution B: close the ontology gap deliberately

Start from a fresh baseline copy and draft an ADR, following versioned ontology-change guidance [SYN-ENGINE-GUIDE]. Add a defined `PolicyExclusionEnumeration` class plus `exclusionForPolicy` and `enumeratesExcludedCause` properties with domains/ranges and SHACL requirements. Do not broaden `LimitException` or infer exclusion from SKOS hierarchy.

Bump ontology `owl:versionIRI` and `owl:versionInfo` to 1.1.0. Update the contract ontology pin and every interpretation’s ontology/contract pins; mint new interpretation IDs such as I-101 through I-105. Replace P-005’s review candidate with a mapped, reviewed candidate linked to `tax:flood` and `tax:intentional-damage`, retaining the baseline review item only in baseline history.

Update shapes, ownership/evidence links, and expectations. Query 05 should expect no current P-005 gap; add a trusted query for both causes and P-005’s exact citation, keeping query filenames and expectation keys aligned. Run into `build/runs/ontology-1.1.0` and revalidate every assertion.

The runner accepts only mapping contract `document-to-rdf-1.0.0`, so retain that version here. Changing the contract format requires a reviewed runner change and regression suite. Expected outcome: the new projection answers the exclusion question while historical 1.0.0 still explains P-005’s hold. No execution of this variant is claimed.

## Record decisions as ADRs

The secondary Synanton synthesis recommends ADRs for engineering choices; treat that as guidance, not research validation of this demo [SYN-KG-GUIDE]. Store each ADR with context, options, decision, consequences, approver, date, and affected artifact digests.

| ADR | Decision | Important consequence |
|---|---|---|
| 001 | Preserve source proposals independently from ontology interpretations | Source evidence survives mapping failures; reinterpretation creates new artifacts |
| 002 | Fail closed and quarantine ontology gaps | P-005 is auditable but absent from baseline trusted answers |
| 003 | Use exact-input cache keys and immutable run directories | More storage and bookkeeping, but safe rebuild, comparison, and rollback |
| 004 | Add a separate exclusion-enumeration pattern in ontology 1.1.0 | New query capability; old `LimitException` semantics and historical runs remain intact |

## Practical verification

Run the demo and tests, then confirm status in `verification.json`. For variants, verify unchanged baseline bytes, complete digest propagation, no new trusted graph after failure, candidate/trusted separation, and exact citation slices. Include valid controls so reject-everything cannot pass.

## Common mistakes and trade-offs

Mistakes include editing generated RDF, updating only P-001’s source digest, accepting P-005 without a mapping change, caching by version label, and treating expectations as observations. Immutable snapshots cost storage but enable rollback; fine-grained caches save work but complicate keys; additive ontologies ease migration but may accumulate parallel models. ADRs expose these trade-offs.

## Exercises and expected outcomes

1. **Evidence mutation:** Shift P-001’s offsets to the document heading. *Expected outcome:* `evidence_span` blocks promotion and emits no new trusted graph.
2. **Accepted but invalid:** Apply the negative-amount fixture. *Expected outcome:* candidate SHACL blocks it despite the accepted interpretation.
3. **Incomplete citation:** In an answer-renderer fixture, omit P-003’s currency citation. *Expected outcome:* the numeric answer may remain correct, but citation completeness fails.
4. **Source cache:** Change only the source bytes. *Expected outcome:* the run key changes and old evidence/citations are not reused.
5. **Ontology cache:** Change only the ontology. *Expected outcome:* exact source/proposal artifacts may be reused, but interpretation, projection, query, and citation namespaces change.
6. **Decision audit:** Attempt to map P-005 through `exceptionCause`. *Expected outcome:* the ADR rejects the domain/meaning mismatch; only the reviewed 1.1.0 pattern can make it eligible.

## Summary

The capstone is a reproducible artifact chain, not a triple-generation demonstration. Exact source evidence feeds proposals; versioned interpretations and validation govern candidate RDF; only accepted assertions reach trusted SPARQL results; citations close back to the pinned source. Source and ontology evolution create new cache namespaces, projections, expectations, and ADRs while preserving history. `verification.json` alone establishes what actually ran.

## References

- **Companion capstone — local implementation evidence:** `examples/generic-insurance/run_demo.py`, `contract.json`, `proposals.jsonl`, `interpretations.jsonl`, `candidate_graph.ttl`, `trusted_seed.ttl`, `shapes.ttl`, `queries/`, `query_expectations.json`, and `tests/`. Execution authority: `examples/generic-insurance/verification.json`.
- **[STD-RDF]** W3C. *RDF 1.1 Concepts and Abstract Syntax.* Normative graph model: <https://www.w3.org/TR/rdf11-concepts/>.
- **[STD-SHACL]** W3C. *Shapes Constraint Language (SHACL).* Normative graph-validation specification: <https://www.w3.org/TR/shacl/>.
- **[STD-PROV-O]** W3C. *PROV-O: The PROV Ontology.* Normative provenance vocabulary: <https://www.w3.org/TR/prov-o/>. It does not prove source authenticity or mapping correctness.
- **[STD-SPARQL]** W3C. *SPARQL 1.1 Query Language.* Normative query specification: <https://www.w3.org/TR/sparql11-query/>.
- **[SYN-DEVELOPER-GUIDE]** *Developer Guide: Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-developer-guide.md`, Sections 9–12. Engineering recommendations for artifacts, exact caches, testing, and vertical slices.
- **[SYN-ENGINE-GUIDE]** *Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-engine-guide.md`, Section 7 and Stage 8. Engineering recommendations for ontology evolution and accepted-only projection.
- **[SYN-KG-GUIDE]** *Ontologies & Knowledge Graphs in Practice*, `synanton/ontology_kg_guide.epub`, ch003, “Evaluation harness” and “Architecture decision records (ADRs).” Secondary research synthesis and engineering guidance, not primary validation of this capstone.
