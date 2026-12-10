# The Semantic Standards Toolkit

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

![Figure 2.1 — Complementary semantic, validation, and provenance lanes](../../shared/diagrams/build/v1-standards-roles.svg)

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
