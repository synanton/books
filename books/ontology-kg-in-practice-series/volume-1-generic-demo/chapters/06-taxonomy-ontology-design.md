# Engineering the Insurance Taxonomy and Ontology

> **Example status:** Design-focused excerpts of the synthetic companion model. The complete artifacts are [`taxonomy.ttl`](../../../../examples/generic-insurance/taxonomy.ttl) and [`ontology.ttl`](../../../../examples/generic-insurance/ontology.ttl), pinned with other inputs in [`contract.json`](../../../../examples/generic-insurance/contract.json). The companion’s recorded demo/test execution is in [`verification.json`](../../../../examples/generic-insurance/verification.json); this chapter makes no independent reasoning or execution claim.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- build a small SKOS concept scheme with definitions and hierarchical relations;
- define an OWL insurance ontology with stable IRIs, domains, and ranges;
- represent a monetary limit as a qualified assertion rather than an isolated number;
- explain why SKOS mapping is not OWL identity; and
- apply a version policy that protects consumers from silent semantic change.

This chapter assumes basic RDF triples and the evidence/revision distinctions from [Chapter 5](05-canonical-evidence.md). It designs the semantic contract; it does not yet map extracted clauses to that contract.

## Why two models are useful

A taxonomy helps people navigate and consistently tag a domain. An ontology defines classes and properties with formal semantics for data and inference. Treating one list of labels as both usually produces unstable hierarchies and unjustified mappings.

SKOS represents concepts, concept schemes, lexical labels, semantic relations, and mapping properties [STD-SKOS]. OWL 2 supplies classes, properties, axioms, and identity/equivalence semantics [STD-OWL2]. RDFS contributes class, subclass, label, domain, and range vocabulary [STD-RDFS]. These standards define the languages; the insurance terms and governance rules below are **engineering recommendations**.

![Figure 6.1 — SKOS navigation beside OWL semantics](../../shared/diagrams/build/v1-taxonomy-vs-ontology.svg)

*Figure 6.1. SKOS organizes concepts for navigation and terminology while OWL defines classes, axioms, and assertions for formal semantics; shared evidence and a reviewed alignment relate the models without making them identical or licensing `owl:sameAs`. Source: `shared/diagrams/v1-taxonomy-vs-ontology.dot`.*

An alignment relates selected resources for a documented purpose. It is not permission to merge every similarly named term.

## Stable IRIs and definitions first

Reserve a persistent namespace controlled by the project. The demo uses `https://example.org/insurance/taxonomy#` for SKOS concepts and `https://example.org/insurance/ontology#` for ontology terms. The host is intentionally non-production; a real deployment needs a publication and persistence policy. IRIs identify resources in RDF [STD-RDF].

Use stable, meaning-oriented local names such as `emergency-repairs`, not display labels containing spaces or transient source row numbers. Keep an IRI stable when its English label changes, but do not reuse it for a materially different meaning. Every concept and class receives a human-readable label and a definition stating its intended scope. Synonyms are alternative labels, not additional identifiers.

A useful definition indicates what belongs and what does not. For example, the taxonomy’s *Emergency repairs* concept organizes wording about prompt repairs to prevent further damage; membership alone does not create a broader coverage grant or establish that every similar product phrase is equivalent.

## Worked SKOS taxonomy

The companion scheme has three top-level branches:

![Figure 6.2 — The companion SKOS concept scheme](../../shared/diagrams/build/v1-skos-taxonomy.svg)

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

Useful fixtures establish that the Emergency repairs concept remains narrower than property-damage mitigation; a per-occurrence limit retains amount, scope, and supported currency; an ambiguous-dollar variant remains incomplete; and a close taxonomy mapping produces no `owl:sameAs`. RDF parsing and SHACL conformance are structural checks, not proof that definitions fit the business. Record actual outcomes in [`verification.json`](../../../../examples/generic-insurance/verification.json).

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
- **[SYN-ENGINE-GUIDE] — Engineering recommendation.** [*Semantic Extraction and Ontology Interpretation Engine*](../../../../synanton/semantic-extraction-ontology-interpretation-engine-guide.md), especially ontology engineering, interpretation, and change governance.

Source IDs resolve in [`knowledge-base/sources/source-catalog.jsonl`](../../../../knowledge-base/sources/source-catalog.jsonl).
