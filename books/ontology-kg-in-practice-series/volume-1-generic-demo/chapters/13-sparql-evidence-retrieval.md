# SPARQL and Evidence-Backed Retrieval

> **Example status:** Conceptual queries anchored to companion [`queries/01_emergency_limit.rq`](../../../../examples/generic-insurance/queries/01_emergency_limit.rq), [`queries/04_evidence_lineage.rq`](../../../../examples/generic-insurance/queries/04_evidence_lineage.rq), and [`candidate_graph.ttl`](../../../../examples/generic-insurance/candidate_graph.ttl). Named-graph variants below are teaching examples. Engines, commands, generated trusted data, and results must be confirmed in [`verification.json`](../../../../examples/generic-insurance/verification.json); this chapter claims no independent execution.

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

![Figure 13.1 — Vector seeding with bounded graph expansion](../../shared/diagrams/build/v1-hybrid-retrieval.svg)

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
