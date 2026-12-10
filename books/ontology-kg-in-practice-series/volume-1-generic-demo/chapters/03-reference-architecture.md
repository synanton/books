# A Reference Architecture for Trustworthy Construction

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

![Figure 3.1 — Responsibility boundaries and the acceptance gate](../../shared/diagrams/build/v1-reference-architecture.svg)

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
