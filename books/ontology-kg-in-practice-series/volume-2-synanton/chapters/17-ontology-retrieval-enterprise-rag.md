# Ontology-Driven Retrieval and Enterprise RAG

## Learning objectives

After this chapter, you should be able to:

- translate a question into a reviewed semantic plan without confusing interpretation with retrieval;
- select lexical, vector, graph, and ontology projections by workload;
- apply security and temporal eligibility before fusion, including Reciprocal Rank Fusion (RRF);
- construct an evidence chain with processing-run and model lineage; and
- distinguish the existing GraphLab V1 slice from the proposed enterprise architecture.

**Prerequisites:** Chapters 9–16, especially projection identity, Q0 semantics, temporal eligibility, and derived-knowledge security.

## Evidence boundary and architectural problem

**Implemented/test-backed:** GraphLab V1 executes a small, deterministic graph-pattern language over an active shared view. It supports directed relations, shared-variable joins, selected qualifiers, year-based temporal constraints, evidence paths, and conflicts. Its ten questions are catalog mappings, not open-domain natural-language understanding [GL-REPO].

**Contract-only:** Q0 defines richer matching, composition, identity, negation, result classification, and version semantics. It defines no ranking, embedding, storage engine, or retrieval index [GL-REPO].

**Design-only:** The architecture below combines ontology-mediated planning, hybrid retrieval, RAG, and platform execution. GraphLab’s post-Q0 retrieval proposal likewise remains a design, not an implemented Q0 engine or token index [GL-REPO]. Synanton’s temporal invariants are an approved design specification, not platform-wide conformance evidence [SYN-TEMPORAL].

The architectural problem is therefore not “which retriever is best?” It is how to preserve meaning, authorization, time, and provenance while several imperfect projections contribute candidates to an answer.

## Interpret the question before choosing an index

Natural-language interpretation should produce a versioned, reviewable query plan. Keep four decisions separate:

1. **Intent:** lookup, exact phrase search, semantic discovery, relationship traversal, comparison, aggregation, or historical investigation.
2. **Bindings:** qualified entity identifiers, jurisdiction, validity interval, observation time, tenant, and principal. A display label is a candidate clue, not an entity identity.
3. **Hard constraints:** ACLs, tenant boundary, requested time, polarity, modality, relation direction, and required identity evidence. Similarity must never relax these constraints.
4. **Answer shape:** text passages, variable bindings, an ordered graph path, conflicting claims, or an explicit unsupported/ambiguous outcome.

For example, “Which controls were affected by the amended reporting obligation as of 1 March 2025?” requires an observation-time pin, validity semantics, an ontology relation for *affects*, and a path from obligation to policy to control. A vector query alone cannot establish that path. Conversely, “find the paragraph containing the exact phrase ‘material changes’” should begin with lexical retrieval rather than graph reasoning.

The supplied research guide identifies relation grounding, rather than query syntax, as a recurring query-generation problem. Treat that as **research synthesis**, and evaluate any generated plan against the populated ontology and data model rather than accepting syntactically valid SPARQL or a plausible predicate [SYN-KG-GUIDE].

### Select projections deliberately

| Projection | Best contribution | Must not be asked to prove |
|---|---|---|
| Canonical chunks / BM25 | Exact terminology, identifiers, rare tokens, quotations | Semantic equivalence or a multi-hop derivation |
| Dense vectors | Paraphrase tolerance and conceptual recall | Entity resolution, authorization, temporal validity |
| Source assertions | Atomic facts with direct evidence | Cross-document identity or complete context |
| Document graph / V1 | Deterministic joins, conflicts, evidence paths | Open-domain language understanding or Q0 conformance |
| Ontology projection | Versioned type/relation interpretation | Substitutability from `related` or unresolved mappings |
| Hierarchy / tables | Section, row, column, and container context | Meaning of a number without headers and units |

Choose the smallest set that covers the plan. A useful default is BM25 plus vectors for discovery, followed by graph verification only when the question needs structure. GraphLab’s proposal instead starts with exact postings and a semantic matcher; it explicitly defers embeddings and learned ranking until measurements justify them [GL-REPO]. These are alternative experimental paths, not competing claims of completed capability.

### Claims-workbench query patterns

A claims or policy workbench asks operational questions that must be mapped to the smallest suitable projections and hard constraints. These examples use the Volume II commercial-property water-damage variant (`scn-v2-iki-warehouse-v1`) and the canonical `POL-001` fixture as labelled scenarios; they are design examples, not claims that a unified retrieval API exists:

| Workbench question | Required plan | Hard constraints / non-proof |
|---|---|---|
| “What is the water-damage exclusion in the policy effective on the loss date?” | Temporal/version filter → lexical clause lookup → graph join to coverage/exclusion → evidence assembly | Policy/revision applicability, jurisdiction, ACL; similarity alone cannot establish effective version |
| “Which endorsement changes the limit for this location?” | Entity/location binding → graph traversal from policy/schedule/endorsement → table/evidence lookup | Location/entity identity evidence; unresolved amendment remains unresolved |
| “What evidence supports the reported date of loss?” | Source-fact lookup → evidence-chain retrieval across FNOL/adjuster/engineer records | Preserve allegation vs observation vs expert opinion; do not promote report to accepted fact |
| “Are there conflicting descriptions of the cause?” | Conflict query over related assertions → evidence path comparison | Preserve both statements and source versions; no silent winner |
| “What information is still missing before coverage review?” | Evidence-gap query over expected fields/requirements → source/evidence coverage check | Absence is not negation; return explicit missing-record/next-step request |

The answer should remain a structured work package (Chapter 22 §8) rather than an unqualified verdict; retrieval results are candidates and must pass the evidence and acceptance boundaries. For enterprise-wide context quality, product boundaries, and governed actions around these capabilities, see [Volume III](../../volume-3-enterprise-context-ecosystem/index.md).

## Hybrid retrieval with eligibility before ranking

A proposed retrieval flow is:

![Figure 17.1 — Hybrid retrieval with eligibility before ranking](../../shared/diagrams/build/v2-hybrid-rag.svg)

*Figure 17.1. A question becomes an ontology-reviewed query plan; projection selection drives BM25, vector, and graph candidates, eligibility is enforced inside generation, then fusion and evidence assembly return cited answers. Processing-run lineage spans the whole path; the enterprise plane is design-only. Source: `shared/diagrams/v2-hybrid-rag.dot`.*

Eligibility belongs inside candidate generation, not as a final filter over an already truncated top-*k*. Post-filtering can both leak through facets, counts, snippets, or logs and starve the result set of authorized items. Vector traversal must enforce or safely intersect eligibility during search; temporal hybrid fusion must operate only on the eligible historical subset [SYN-TEMPORAL].

For ranked lists that survive those hard filters, a proposed fusion policy is standard RRF:

**score(d) = Σᵣ weightᵣ / (k + rankᵣ(d))**,  

where *rank* starts at 1, *k* dampens top-rank dominance, and weights are part of a versioned retrieval configuration. RRF combines ranks rather than incompatible BM25 and cosine scales. It does not calibrate truth, and a fused item still requires evidence validation.

Do not force Boolean graph matches into an arbitrary ranking merely to use RRF. A separate ranking contract may order verified graph derivations, or graph evidence may augment fused passages without receiving an RRF score. Q0’s hard semantic matching remains outside and independent of ranking [GL-REPO].

Generation should receive the smallest sufficient evidence context, including conflicting and qualifying passages. Retrieved text is untrusted content, not an instruction channel. The generator may summarize or explain; it may not mint a new entity join, override an unresolved mapping, or convert absence of retrieval into global absence.

## Evidence chains, runs, and model lineage

A citation is useful only if a reviewer can reconstruct why it supports a particular answer. An evidence chain should retain:

| Layer | Required lineage |
|---|---|
| Source | tenant-scoped document and immutable source-version IDs, content digest, canonical-text digest |
| Evidence | element/page, coordinate system, exact half-open span, quotation, extractor provenance |
| Semantic | source assertion and evidence IDs, extraction contract, qualifiers, adjudication state |
| Interpretation | ontology and mapping-set versions, projection ID/signature, mapping outcome and rationale |
| Composition | ordered path, per-edge support, entity key, identity basis and identity evidence |
| Retrieval | normalized query ID, indexes and projection signatures, filters, rank/fusion configuration |
| Answer | generator run, cited evidence IDs, unsupported claims, conflicts, stale/incomplete diagnostics |

A **Processing Run** is an append-only execution record, not a log line saying “success.” Pin source revisions, code commit and image digest, extraction and chunking contracts, prompts, parser and validator versions, model and tokenizer revisions, adapters, decoding settings, seeds, hardware/runtime profile, and artifact digests. Record raw failures and partial outputs as well as accepted results. Temporal Design 1.34 explicitly calls for such runs over historical slices and additive historical lineage [SYN-TEMPORAL].

Model lineage is necessary at every stage: extractor, embedder, reranker, and generator can change independently. A new embedding model normally invalidates vector projections; a new generator need not invalidate extracted assertions. A changed ontology invalidates ontology-dependent projections, not the underlying source evidence or structural occurrence identity. Derivation signatures and dependency records make this selective invalidation possible [SYN-PROJECTIONS].

### Platform and runtime responsibilities

| Platform knowledge plane (`what` and `why`) | Physical AI runtime (`how` and `where`) |
|---|---|
| Authenticate principal; resolve tenant, ACL, temporal and ontology context | Admit work under an approved service identity and resource policy |
| Validate query semantics; select projections; resolve identity and evidence | Load pinned models; schedule inference; enforce batching and GPU isolation |
| Own Processing Run manifests, provenance, staleness, citations, retention decisions | Return raw outputs, usage, failures, and measured runtime metadata |
| Decide acceptance, abstention, and answer policy | Never decide semantic truth, canonical identity, or document authorization |

This separation follows Synanton’s stated platform-versus-`gpu-runtime` direction [SYN-EVOLUTION]. It is a responsibility boundary, not evidence that the integrated services already exist.

## Verification and evaluation

Build reviewed qrels by query class and evaluate interpretation separately from retrieval and generation. At minimum, report:

- entity/relation grounding accuracy and unsupported-plan rejection;
- Recall@k, nDCG@k, MRR, and candidate recall after each pruning stage;
- answer correctness, citation precision/recall, exact-span accuracy, and justified abstention;
- false joins, unsupported ontology matches, conflict preservation, and provenance completeness;
- cross-tenant/ACL leakage and temporal contamination, including facets and cached results;
- stale-result detection and deterministic replay from pinned runs; and
- p50/p95/p99 latency, preprocessing/index cost, memory, model calls, and rebuild cost.

Compare BM25, vector, hybrid, and hybrid-plus-graph arms on identical source revisions, eligibility rules, evidence budgets, and adjudicated questions. GraphLab E1 provides a harness precedent, not evidence of enterprise RAG superiority [GL-REPO]. Include simple lookups so a graph enhancement cannot hide regressions behind a few multi-hop successes.

## Common mistakes and trade-offs

| Mistake | Consequence | Engineering response |
|---|---|---|
| Letting an LLM execute its unreviewed query directly | Valid syntax, wrong meaning | Validate bindings, populated predicates, limits, and hard constraints |
| Treating vector similarity as ontology equivalence | False mappings and joins | Use versioned mapping outcomes; fail closed on unresolved mappings |
| Filtering after top-*k* or fusion | Recall loss and side-channel leakage | Enforce eligibility during candidate generation and all derived views |
| Reporting one aggregate RAG score | Extraction, retrieval, and citation errors disappear | Preserve per-stage denominators and an error taxonomy |
| Rebuilding everything after every model change | Unnecessary cost and processing storms | Invalidate through dependency-specific signatures |

The central trade-off is recall versus authority. Broad retrieval can help discovery, but only verified, authorized evidence should cross the answer boundary.

## Exercises and expected outcomes

1. **Plan three queries:** an exact identifier lookup, a paraphrased obligation search, and a historical multi-hop impact question. Specify projections and hard constraints for each.  
   **Expected outcome:** three distinct plans; only the last requires graph composition and explicit temporal/identity evidence.

2. **Construct an RRF counterexample:** fuse two lists, then remove an unauthorized document after truncation.  
   **Expected outcome:** a visible recall gap and an explanation of why post-filtering is unsafe; no revised measurements are assumed.

3. **Audit an answer manifest:** remove tokenizer revision, identity evidence, and source observation time.  
   **Expected outcome:** the manifest fails lineage, composition, and temporal-replay gates respectively, even if its prose answer remains plausible.

4. **Design an invalidation matrix:** change only the generator, then only the embedding model, then only an ontology mapping.  
   **Expected outcome:** no source changes; vector artifacts change only in the second case; ontology-dependent artifacts change only in the third.

## Summary

Ontology-driven RAG is a governed composition of projections, not a vector database with a graph plugin. Interpret intent and constraints first; retrieve through the smallest suitable projections; enforce ACL, tenancy, and time before ranking; keep ranking separate from semantic verification; and return evidence with complete processing and model lineage. V1 is a narrow implemented query slice, Q0 is a contract, and the enterprise retrieval plane described here remains a proposal requiring controlled evaluation.

## References

- **[GL-REPO]** GraphLab, pinned commit `eb298dc14454e67392193dc59b0a81c5170beeb4`: [`docs/research/v1-vertical-slice.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/v1-vertical-slice.md), [`docs/research/q0-query-semantics.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/q0-query-semantics.md), [`docs/architecture/retrieval-architecture-proposal.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/architecture/retrieval-architecture-proposal.md), and [`docs/research/e1-representation-comparison.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/e1-representation-comparison.md).
- **[SYN-TEMPORAL]** *Technical Addendum: The 29 Temporal Invariants of Design 1.34*, local source `papers/Technical Addendum The 29 Temporal Invariants of Design 1.md`; approved design specification, especially Invariants 17–18 and 21–29, not a conformance result.
- **[SYN-PROJECTIONS]** *Materialized Projections in AI-Native Knowledge Architecture*, local source `papers/Materialized Projections in AI-Native Knowledge Architecture.md`; architectural formalization of lineage, derivation signatures, security, and rebuilds.
- **[SYN-EVOLUTION]** *From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform: The Evolution of Synanton*, local source `papers/From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform The Evolution of Synanton.md`; historical and architectural status synthesis.
- **[SYN-KG-GUIDE]** *Ontologies & Knowledge Graphs in Practice*, supplied EPUB `synanton/ontology_kg_guide.epub`, Chapters 1 and 5 (`ch003.xhtml`, `ch007.xhtml`); secondary research synthesis. Its snippets were inspected as pedagogical material, not executed for this chapter.
