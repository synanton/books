# V1 Queries and the Q0/H0 Research Frontier

> **Evidence status:** V1 and the source-local candidate builder are implemented/test-backed at GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`; H0 is a specification plus reference harness, and Q0 remains **Contract-only**, with a specification and fixtures. This chapter did not run V1, H0, Q0, or tokenization tests. The H0 timings are preserved results, not fresh measurements.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- read the actual ten-question V1 catalog and its expected evidence paths;
- distinguish direct shared support from cross-document composition;
- explain H0 signature, instance, occurrence, type, and class identities;
- bound what the reference canonicalizer and recorded benchmark demonstrate; and
- separate the `feature/tokenization-v1` candidate builder from a token store, postings index, and Q0 matcher.

Read Chapters 8 and 9. V1 queries operate over the active shared G0 view, not over G1 projections or H0 token indexes.

## What V1 actually implements

V1 is a controlled, deterministic slice: two short documents, a rule-based extractor, a shared active view, and ten manually reviewed question/query pairs. `examples/v1/questions.json` supplies a graph query for each natural-language question. This is **catalog lookup, not open-domain question parsing** [GL-V1].

`app/graphlab/query.py` supports constant and variable nodes, directed edges, shared-variable joins, exact relation and type constraints, polarity, modality, temporal year, attribution, qualifier subsets, conflict reporting, and evidence paths. It does not provide optional patterns, arbitrary negation, aggregation, ranking, ontology-compatible relation relaxation, or token retrieval [GL-V1-QUERY].

| ID | Catalog question, abbreviated | Pre-revision expected answer/capability |
|---|---|---|
| q01 | Who leads Acme.EuropeanDivision? | Alice; direct fact supported by both documents. |
| q02 | Who founded Beta Corp? | Acme; direct fact. |
| q03 | What did Acme acquire in 2021? | Gamma Labs; temporal constraint. |
| q04 | Which organization does Bob work for? | Beta Corp; Doc B relation. |
| q05 | Who owns Bob’s employer? | Acme; two-edge cross-document join. |
| q06 | Who leads an organization owned by Acme? | Alice and Carol; shared-variable multi-hop. |
| q07 | What may Acme acquire according to analysts? | Epsilon Inc; possible modality and analyst attribution. |
| q08 | Did Acme acquire Gamma Labs? | Positive and negative paths plus one negation conflict. |
| q09 | Which sources disagree about that acquisition? | Source-oriented answer with both passages and one conflict. |
| q10 | What did Beta Corp acquire in 2019? | Delta Systems; temporal constraint. |

These expected values belong to the frozen V1 fixture. They are not benchmark results on arbitrary documents.

## Evidence paths and a worked join

Each query match contains selected bindings, ordered `QueryPathStep` records, source assertions, `SupportRef` lists, source document IDs, evidence IDs, and conflict groups. Evidence resolution follows G0 source contributions back to document/revision IDs, spans, and exact quotes. `multi_source_support` means the collected support spans multiple documents. `cross_document_composition` is narrower: a multi-edge match has no single document supporting every step [GL-V1-QUERY].

For q05, the required derivation is:

![Figure 10.1 — V1 cross-document join through a shared binding](../../shared/diagrams/build/v2-v1-query-join.svg)

*Figure 10.1. Doc A and Doc B retain separate evidence paths that join on Beta Corp to produce Acme. V1 is implemented/test-backed; the richer Q0 semantics remain contract-only and outside this result. Source: `shared/diagrams/v2-v1-query-join.dot`.*

Both flags are true for q05 because its two steps have different support. By contrast, q01 is multi-source but not cross-document composition: one shared `Alice --leads--> Acme.EuropeanDivision` assertion has support in both documents. The catalog records per-edge source documents and quotes for q05 so a test cannot pass by attaching an unrelated passage.

Revision behavior is equally concrete. After Doc A removes the 2021 acquisition, q03 has no match, q08/q09 retain only the negative Doc B path and no conflict, while unrelated answers remain stable. This demonstrates traceable view maintenance on a two-document fixture, not scalable indexing or general absence reasoning [GL-V1].

## H0: identity before indexing

H0 defines five identity layers so that structural sameness, entity binding, source appearance, and ontology interpretation are not conflated [GL-H0].

| Layer | Identity-bearing content | Deliberately excluded |
|---|---|---|
| Signature | Canonical labeled directed topology, source types/roles, relations, polarity, modality, attribution, temporal scope, qualifiers, resolution markers | Entity IDs, source locations, ontology/mapping versions, display labels |
| Instance | Signature plus canonical qualified entity keys | Evidence locations and ontology versions |
| Occurrence | Instance plus document, revision, evidence IDs, canonicalization and extractor versions | Ontology interpretation and labels |
| Type | Signature plus ontology/mapping/normalization versions and mapped type IDs | No structural rewrite |
| Class | Type plus generalization version and class IDs | Independent of source occurrence |

Consequently, identical content in two documents can share signature and instance while retaining two occurrence IDs. Ontology changes affect type identity without rewriting structural signature or instance identity. Query homomorphism is a matching relation, never permission to assign the same signature to a different graph.

The reference algorithm `permutation-min-json-v1` trims opaque identifiers without case-folding, normalizes lexical text separately, sorts/deduplicates set-valued fields, includes disconnected components, and enumerates node permutations to choose minimal canonical JSON. It fails closed above eight nodes. Occurrence creation also fails without document, revision, evidence, canonicalization, and extractor provenance [GL-H0-REFERENCE].

### Reference limitations and recorded result

The harness lives under `evaluation/h0/`; it is not imported by the application and is not a production canonical-labeling algorithm. Permutation enumeration is factorial. The preserved benchmark reports stable signatures over 50 iterations for two through six nodes on Python 3.14.7/Linux x86_64. For the six-node/five-edge chain it records median 31.8412 ms and p95 34.8792 ms. These numbers describe small synthetic chains in one environment, not index throughput, production latency, or semantic accuracy [GL-H0-BENCHMARK].

Open H0 questions include richer qualifier representations, whether identical parallel edges should matter, class generalization across ontology versions, provenance of structural roles, and a scalable canonicalization algorithm. Passing identity fixtures would not establish semantic similarity or Q0 query correctness.

## The token candidate builder on `feature/tokenization-v1`

The pinned branch adds `app/graphlab/tokenize.py`; this candidate-builder claim is specific to `feature/tokenization-v1`, not another branch or production release. Its `tokenize` function enumerates connected, source-local, edge-induced proposition subgraphs in deterministic order. It consolidates entity references, qualifies entity keys with `g0` and `workspace_scope`, retains document/revision/evidence references, and applies independent node, edge, emission, and work bounds. Exhaustion yields `complete`; emission/work limits yield `incomplete` with `emission_limit` or `work_limit`. Missing evidence is retained as an incomplete record rather than silently emitted as a complete occurrence [GL-TOKENIZE].

This is **candidate generation only**. The application `Candidate` does not receive an H0 signature, instance, occurrence, type, or class ID. `tests/test_tokenize.py` contains a test-local `_to_h0` conversion that maps candidate fields with `role=None` and supplies source versions before calling the reference canonicalizer; that compatibility check is not a production H0 adapter. Registry identity is provenance for the candidate result, not an H0 identity input.

At this pinned baseline there is no persistent token store, no exact postings index, no Q0 contract adapter or matcher, and no retrieval lifecycle for tokens. The roadmap places those responsibilities in later gated steps. Therefore V1’s successful graph-pattern queries cannot be described as token-index retrieval [GL-ROADMAP].

## Q0: a richer contract, not a hidden engine

Q0 `q0-query-semantics-0.1.0` generalizes matching, composition, evidence, result identity, and version handling. It distinguishes exact structural matching, ontology-compatible matching, and subgraph/homomorphism matching. It also specifies hard identity rules: resolved joins need identity evidence; ambiguous, unresolved provisional, or merely lexical joins cannot become confirmed answers. Related mappings are not substitutes, and ranking scores cannot relax hard constraints [GL-Q0].

The thirteen fixtures cover direct projection, shared-variable and temporal joins, optional patterns, bounded absence, exact and ontology-compatible matching, broader/narrower directionality, unresolved mappings, a polarity near miss, identity-safe and identity-unsafe composition, and stale results. `tests/test_q0_fixtures.py` validates fixture shape and selected contract statements; it explicitly does **not** execute those queries. Q0 still leaves context satisfaction, node reuse in homomorphism, bounded-scope syntax, optional-null serialization, aggregation vocabulary, and any override for `related` unresolved. V1 remains the smaller implemented reference point, not proof of Q0 conformance.

## Practical verification and review

For V1 review, inspect `tests/test_query_engine.py` against every catalog expectation, especially q05’s per-step evidence and the revision assertions. For H0, distinguish `tests/test_h0_token_identity.py` fixture checks from the preserved benchmark JSON. For Q0, do not turn fixture-validation passes into execution claims. For tokenization, test deterministic order, connectedness, evidence completeness, both overflow modes, workspace-key separation, and the test-local H0 parity checks. None of those checks was run for this chapter.

## Common mistakes and trade-offs

Common mistakes are treating multi-source as cross-document composition, citing any evidence rather than each path step’s evidence, interpreting an empty V1 result as global absence, folding identifiers during H0 normalization, treating the reference benchmark as production performance, and calling the candidate builder a retrieval system. The controlled V1 catalog buys determinism at the cost of language coverage; H0’s exhaustive canonicalizer buys a clear reference semantics at factorial cost; strict Q0 identity rules sacrifice convenient joins to prevent false merges.

## Exercises and expected outcomes

1. **Trace q01 and q05.** Expected outcome: both use two documents, but only q05 is marked cross-document composition because its steps lack common support.
2. **Revise Doc A.** Expected outcome: q03 becomes empty and q08/q09 lose the positive path and conflict; this remains scoped to the V1 view.
3. **Duplicate an assertion in another document.** Expected outcome: H0 signature/instance may match while occurrence IDs differ by document and evidence.
4. **Change only ontology mappings.** Expected outcome: H0 type identity changes; structural signature and instance do not.
5. **Set `max_work=1` in a candidate-builder test.** Expected outcome: `incomplete` with `work_limit`, not a complete truncated index.
6. **Execute q0-012 in a future matcher.** Expected outcome: lexical same-surface composition is rejected or candidate-only, never `supported`.

## Summary

V1 provides real, bounded graph-pattern queries with per-step evidence, conflict preservation, and revision behavior over a controlled corpus. H0 supplies rigorous but reference-scoped token identities and a factorial canonicalizer. The feature branch adds deterministic source-local candidates, not tokens in a store or an index. Q0 specifies a broader semantic frontier whose fixtures are not executed by a Q0 engine. Keeping these layers separate prevents V1’s working slice from becoming an unsupported retrieval claim.

## References

- **[GL-V1]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `docs/research/v1-vertical-slice.md`; `examples/v1/README.md`; `examples/v1/questions.json`; `tests/test_query_engine.py`.
- **[GL-V1-QUERY]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `app/graphlab/query.py`, especially `GraphQuery`, `QueryMatch`, `execute_query`, and `_make_match`.
- **[GL-H0]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `docs/research/h0-token-identity.md`; `evaluation/h0/fixtures/token_identity_cases.json`; `tests/test_h0_token_identity.py`.
- **[GL-H0-REFERENCE]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: `evaluation/h0/token_identity_reference.py`; `evaluation/h0/README.md`.
- **[GL-H0-BENCHMARK]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: **Recorded result** in `evaluation/h0/results/h0-reference-benchmark.json`; generator `evaluation/h0/benchmark.py`. Not reproduced here.
- **[GL-TOKENIZE]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`, branch `feature/tokenization-v1`: `app/graphlab/tokenize.py`; `tests/test_tokenize.py`.
- **[GL-Q0]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: **Contract-only** `docs/research/q0-query-semantics.md`; `evaluation/q0/fixtures/query_cases.json`; validation-only `tests/test_q0_fixtures.py`.
- **[GL-ROADMAP]** GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4`: **Design-only** `docs/architecture/implementation-roadmap-v1.1.md`, Steps 1–5 and acceptance gates.
