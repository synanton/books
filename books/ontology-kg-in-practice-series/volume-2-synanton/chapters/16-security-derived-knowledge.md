# Security of Derived Knowledge

> **Evidence status:** This is **design-only security architecture**, not a certification, penetration-test result, or claim that the pinned Synanton repositories implement these controls. The proposed tests were not executed. Secondary guide material is used for engineering synthesis, not as original security research or Synanton validation.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- enforce authorization and temporal eligibility before ranking;
- explain why derived artifacts can leak information without containing source text;
- choose derivation-specific release policies instead of universally unioning or intersecting ACLs;
- design masked representations and ACL-change invalidation; and
- test facets, graph topology, caches, logs, and asynchronous boundaries for side channels.

Read Chapters 13–15. The security model assumes exact provenance, dependency-based invalidation, observation and validity constraints, and coordinated rebuilds.

## Authorization belongs inside candidate generation

Post-filtering a top-K result page is insufficient. Unauthorized objects can affect ranker features, fusion scores, facet counts, snippets, caches, and model context before the filter runs; removing them afterward also reduces recall and can reveal that something was withheld. Design 1.34 therefore makes temporal filtering and authorization pre-ranking constraints, requires bounded vector traversal, and gives authorization precedence over temporal eligibility [SYN-TEMPORAL].

![Figure 16.1 — Authorization belongs inside candidate generation](../../shared/diagrams/build/v2-auth-retrieval.svg)

*Figure 16.1. Principal, tenant, purpose, temporal context, and policy epoch produce eligibility constraints for this exact snapshot before lexical, vector, or graph candidate generation. Side-channel controls must cover facets, logs, caches, topology, and model context. Source: `shared/diagrams/v2-auth-retrieval.dot`.*

**Engineering recommendation:** bind the policy epoch and decision snapshot to every asynchronous task, cache entry, reranker call, and generation prompt. Integrity-protect the context and reject missing or weakened constraints. If the retrieval engine cannot constrain candidates early enough, use an authorized partition or another enforceable candidate source rather than presenting post-filtering as equivalent. Defense-in-depth output checks are still useful.

The evolution document states fail-closed behavior for ambiguous security state [SYN-EVOLUTION]. This trades availability and sometimes recall for a lower false-allow risk; the policy should expose operational denial diagnostics to authorized operators without returning sensitive object details to the requester.

## Derivation changes the security question

A chunk can quote its source, an embedding can place it near related text, a graph edge can reveal a relationship, and an aggregate can expose a value through query differencing. Copying a document ACL is therefore only the beginning of a policy.

Let `D₁`, `D₂`, and `D₃` be synthetic revenue records for 100, 200, and 300, readable by Alice, Bob, and Carol respectively. Their derived total is 600. Who may receive it?

- A **union** would let any contributor's reader retrieve the fused total, potentially exposing other contributions.
- An **intersection** has no readers here, so availability is poor; even with readers, it is not a general inference-control proof.
- A per-principal aggregate over only authorized inputs changes the query's meaning and may still leak through repeated queries, auxiliary data, or small groups.

The release rule must be explicit: suppress the aggregate, require an authorized reporting policy, enforce minimum cohort sizes and anti-differencing controls, or release a clearly labeled principal-specific calculation where policy permits. No option follows automatically from the mapping type [SYN-ENTERPRISE-PROJECTIONS].

ACL set operations can be useful in narrower cases:

| Derivation semantics | Possible policy, not a universal rule | Residual risk |
|---|---|---|
| Container of independently retrievable fragments | Union for container discovery, then authorize every fragment separately | Joined snippets, counts, or container metadata may still combine facts |
| Fused chunk or summary containing all parents | Conservative intersection of equivalent allow-policy scopes | Group/deny semantics and inference make naive set intersection unreliable |
| Public plus restricted source | Policy-specific redaction or suppression | Union leaks restricted content; naive intersection denies public content unnecessarily |
| Aggregate or inferred graph fact | Explicit information-release and inference policy | Differencing, auxiliary knowledge, degree and path disclosure |
| Lossless transformation with unchanged information | Carry the source policy and epoch | Format-specific metadata, logs, and caches remain exposed |

The architecture papers propose security lattices and information-flow constraints: one security state is ordered relative to another according to how much it may reveal, and derivation must satisfy an allowed-release constraint [SYN-PROJECTIONS]. This is more expressive than allow-list arithmetic, but enterprise ABAC, ReBAC, deny rules, purpose, tenant, and time still require concrete evaluation semantics. A useful ideal is **noninterference**: unauthorized inputs must not change any requester-visible output. Real systems usually need scoped, testable approximations rather than a blanket proof claim.

## Masked representations and caches

Masking is a transformation with its own derivation and security contract, not a display afterthought. A masked chunk might remove a customer name, a masked entity might use an opaque identifier, and a masked graph view might suppress both an edge and its endpoints. Generate or select the appropriate representation before it enters ranking features or model context.

Do not reuse a raw embedding, raw nearest-neighbor response, prompt cache, or generated answer merely because the final renderer redacts strings. The raw representation can survive in telemetry or influence neighbors and generated text. Cache keys should include tenant, principal or authorized policy scope, policy epoch, observation cut, valid time, projection signature, and mask contract. Authorize before cache lookup where lookup metadata itself is sensitive.

Masked variants increase storage and rebuild fan-out. Share a variant only when its authorization scope is provably identical; per-user materialization is often prohibitively expensive, while coarse tenant-wide masks can over-disclose. The guide's schema-epoch cache pattern is a useful analogy for binding derived caches to authority-bearing versions, but does not itself solve security [SYN-KG-GUIDE].

## ACL changes are lifecycle events

An ACL or policy change needs an observed policy epoch and reverse provenance analysis. Find affected descendants: chunks, embeddings, graph facts, aggregates, lexical fields, facets, autocomplete, cached answers, and logs derived from protected values. Then classify the work:

1. **Revoke immediately at the decision boundary.** Reject stale policy epochs while asynchronous updates proceed; do not wait for index rebuild to deny access.
2. **Update eligibility projections.** Vector values may remain byte-identical, but their visibility metadata, partitions, caches, and release state change.
3. **Re-evaluate derived information.** A fused aggregate or masked view may require recomputation because an unauthorized contribution changes releasable meaning.
4. **Fence stale workers.** An old task must not publish artifacts under the previous epoch.
5. **Reconcile and audit.** Verify descendants and side channels, retaining only audit data that policy permits.

Separating content-derivation signatures from security-state versions avoids re-embedding unchanged text on every ACL edit. It also makes clear that unchanged content does not imply unchanged releasability. The maturity review specifically calls for controlled ACL-change tests across embeddings, graph facts, and derived results; it identifies this as evidence still needed, not a demonstrated differentiator [SYN-MATURITY].

## Side channels are query results too

| Channel | Example leak | Required control and test |
|---|---|---|
| Facets and counts | Restricted contract changes a customer-count facet | Compute over eligible candidates at the same temporal/security cut |
| Autocomplete and highlights | A protected name appears as a suggestion or snippet | Source suggestions and highlights only from authorized masked representations |
| Graph topology | Node degree, path existence, or neighbor identifiers reveal a hidden relation | Authorize nodes and edges before expansion; test counts, paths, errors, and empty results |
| Logs, traces, and metrics | Raw document IDs, query terms, source labels, or denial reasons expose facts | Minimize and tokenize where useful; apply separate operator authorization and retention |
| Cache and timing | Hit/miss behavior reveals whether a protected object exists | Scope caches and evaluate observable timing within a declared threat model |
| Model/tool context | Reranker or LLM receives unauthorized text before response filtering | Send only eligible masked inputs; apply the same context to every tool hop |
| Errors and absence | Distinct “exists but denied” responses disclose identity | Use policy-approved indistinguishable responses where enumeration is a threat |

The secondary guide treats the symbolic layer as a security boundary and emphasizes full rule provenance and attack-surface measurement. That supports testing derived conclusions and ontology edits as privileged operations; its reported research results are not Synanton security measurements [SYN-KG-GUIDE].

## Architecture verification and acceptance tests

These tests require positive authorized controls as well as attacks, so deny-everything cannot pass:

| Proposed test | Expected outcome |
|---|---|
| Give a forbidden document the best lexical and vector scores | It never enters ranking, fusion, model context, or final results; authorized recall remains present |
| Fuse Alice-only and Bob-only text under a union policy | No Alice- or Bob-only reader receives the fused artifact or its derived neighbors |
| Revoke Alice's source access while old caches and jobs exist | New requests fail closed immediately; stale publication is fenced; descendants and facets reconcile |
| Query an aggregate with and without a restricted contribution | The declared release policy blocks unauthorized inference, including differencing fixtures |
| Request masked and unmasked views | Each contains only its contract's fields and representations; raw caches are not reused across scopes |
| Traverse toward a hidden node | No hidden ID, edge, degree change, path, autocomplete value, or distinct enumeration error appears |
| Inspect logs and asynchronous retries | Protected values and raw evidence are absent; tenant, temporal, and policy constraints are not weakened |
| Make restricted content valid at the requested historical time | Authorization still excludes it, and no current-content fallback occurs |

Record false allows, false denies, authorized recall, revocation convergence time, and residual stale artifacts. A zero-leak count applies only to the tested corpus and threat model.

## Application authorization and agent boundaries

Derived-knowledge security is necessary but not sufficient for insurance applications. A policy-and-claim workflow also needs application-level authorization and agent boundaries:

- **Tenant and matter boundaries:** policy, claim, document, and matter-level permissions; tenant isolation; purpose limitation; field-level restrictions where appropriate.
- **Authorization before model/context:** enforce ACLs, authorization epoch, validity/observation cut, and tenant before retrieval, ranking features, caches, tool hops, or model prompts; prompt text is never an authorization boundary.
- **Auditable derived work:** every review package, summary, export, or task records source versions, evidence references, ontology/task versions, actor/decision provenance, and retention/deletion state.
- **Bounded agent actions:** an agent may retrieve authorized context, summarize with citations, identify missing records, draft a review memo, or create an authorized task/request. It must not implicitly bind cover, amend a policy, accept/deny a claim, approve payment, change a reserve, or make a regulated/legally consequential decision without an explicit permission, validated inputs, policy checks, auditable actor identity, and accountable human workflow.
- **Correction and promotion separation:** human corrections remain append-only review events, not automatic gold or immediate training data; curate, privacy-review, and version them before reuse (Chapter 7; Volume IV Chapter 9).

Enterprise context products, governed actions, and agent authorization are developed in [Volume III](../../volume-3-enterprise-context-ecosystem/index.md). The insurance application blueprint in Ontony describes the proposed workbench and controls; the acceptance tests above remain design-only until executed against an integrated deployment.

## Common mistakes and trade-offs

- **“Intersect ACLs everywhere.”** This is conservative for some fused content but harms availability and does not solve inference.
- **“Union ACLs for containers.”** It works only when every returned fragment and metadata channel is independently authorized.
- **Redaction after generation.** Sensitive input has already influenced embeddings, rankings, tools, and logs.
- **Immediate revocation versus rebuild cost.** Fail-closed policy checks protect revocation but add request-time dependency and denial risk.
- **Detailed traces versus confidentiality.** Rich audit aids investigation while becoming another protected derived store.

## Exercises and expected outcomes

1. **Policy comparison:** Apply union and intersection to the revenue example. *Expected outcome:* neither is accepted universally; a named aggregate-release policy and inference tests are required.
2. **ACL revocation:** Remove Bob's access after caching a response. *Expected outcome:* old cache keys are unusable immediately and all affected descendants enter reconciliation without rebuilding unrelated embeddings.
3. **Facet attack:** Search a term occurring only in a hidden document. *Expected outcome:* no nonzero facet, suggestion, highlight, or identifiable denial reveals it.
4. **Graph mask:** Hide one edge connecting two otherwise visible nodes. *Expected outcome:* paths, degree counts, explanations, and model context do not disclose the edge.
5. **Positive control:** Repeat all tests for an authorized principal. *Expected outcome:* permitted content remains retrievable under the declared mask and temporal policy.

## Summary

Derived knowledge needs information-flow security, not just inherited document permissions. Authorization and temporal eligibility must constrain candidate generation before ranking and survive every asynchronous and caching boundary. ACL union and intersection are local policy tools, not universal answers for fusion or aggregation. Masked representations, immediate revocation, dependency-based reconciliation, and explicit side-channel tests turn secure retrieval into an architecture-wide obligation. Until those tests run against an integrated deployment, the security model remains a design claim.

## References

- **[SYN-TEMPORAL]** Synanton, *Technical Addendum: The 29 Temporal Invariants of Design 1.34*, `/home/aminin/workspace/synanton/papers/Technical Addendum The 29 Temporal Invariants of Design 1.md`, Invariants 21, 23–24, and 26–27. Approved design specification, not a security test result; retrieved 2026-12-10.
- **[SYN-PROJECTIONS]** Synanton, *Materialized Projections in AI-Native Knowledge Architecture*, `/home/aminin/workspace/synanton/papers/Materialized Projections in AI-Native Knowledge Architecture.md`, Sections 4 and 7. Derivation, security-lattice, aggregation, and inference architecture; retrieved 2026-12-10.
- **[SYN-ENTERPRISE-PROJECTIONS]** Synanton, *Enterprise knowledge как поиск по онтологии над проекциями raw data*, `/home/aminin/workspace/synanton/papers/Enterprise knowledge как поиск по онтологии над проекциями raw data.md`, Sections 5–8 and 14. Local design analysis of ACL union/intersection, aggregation, and forward/backward security; retrieved 2026-12-10.
- **[SYN-EVOLUTION]** Synanton, *From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform: The Evolution of Synanton*, `/home/aminin/workspace/synanton/papers/From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform The Evolution of Synanton.md`, “Security as a Pre-Ranking Constraint” and “Durable Execution & Domain Isolation.” Historical and status synthesis; retrieved 2026-12-10.
- **[SYN-MATURITY]** Synanton, *Synanton — Uniqueness, Strengths, and Comparison with Similar Projects*, `/home/aminin/workspace/synanton/papers/Synanton — Uniqueness, Strengths, and Comparison.md`, review dated 2026-09-18, Sections 5, 16, 19, and 22. Maturity assessment identifying security-propagation evidence as needed; retrieved 2026-12-10.
- **[SYN-KG-GUIDE]** *Ontologies & Knowledge Graphs in Practice*, `synanton/ontology_kg_guide.epub`, ch008, “Neuro-Symbolic AI and Trustworthy Systems,” and ch012, “Shoonya” cache-epoch discussion. Secondary research synthesis and engineering analogy, not original security evidence for Synanton.
