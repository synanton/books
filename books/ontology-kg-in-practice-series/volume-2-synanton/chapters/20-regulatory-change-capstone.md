# Capstone: Regulatory Change Impact Analysis

## Learning objectives

After this chapter, you should be able to:

- specify a rights-safe regulatory change exercise spanning source, ACL, ontology, and model evolution;
- distinguish amendment processing from late historical arrival and from access-policy change;
- evaluate impact, provenance, temporal contamination, leakage, answer/citation quality, and rebuild cost; and
- verify recovery against a full-rebuild oracle without inventing performance results.

**Prerequisites:** Chapters 13–19. **Status: design-only.** This capstone specifies an experiment and its acceptance criteria. It neither claims an implemented end-to-end platform nor reports measurements.

## Scenario and research questions

Create a synthetic corpus representing two jurisdictions, two tenants, and this dependency chain:

![Figure 20.1 — The regulatory obligation dependency chain](../../shared/diagrams/build/v2-regulatory-chain.svg)

*Figure 20.1. The capstone corpus exercises a traceable chain from regulation through operational evidence and review. A change anywhere upstream can affect every downstream artifact. Source: `shared/diagrams/v2-regulatory-chain.dot`.*

The corpus should include public regulatory text, tenant-internal policies, restricted audit evidence, tables with effective dates, aliases for regulations, and deliberate near-miss obligations. A typical question is: “As known by tenant A’s auditor on 15 March 2025, which controls were affected by the reporting-retention amendment, and what source passages support that impact?”

Regulatory change is a strong architectural fit because the answer depends on relationships, temporal scope, authorization, and derived-state maintenance—not merely passage similarity [SYN-DOMAINS]. The capstone tests five questions:

1. Did the system identify all and only affected artifacts?
2. Can every impact and answer be traced to immutable evidence and processing lineage?
3. Did historical queries exclude information not yet observed or not then authorized?
4. Did ontology and model changes invalidate the correct projection layers?
5. Does selective recovery agree with a clean full rebuild, and at what measured cost?

## Frozen inputs and event script

Use only authored synthetic text or separately approved redistributable material. Before execution, freeze a manifest containing source IDs and digests, document-family split, ontology/mapping versions, model/tokenizer revisions, chunking/extraction contracts, retrieval configuration, principals and ACL snapshots, reviewer IDs, and expected evidence spans. Keep held-out question/qrel files inaccessible to prompt and model tuning. Human reviewers should adjudicate affected dependencies, answers, and citations independently of the pipeline’s predictions.

The following timestamps are **fixture data**, not observations:

| Event | Publication / validity data | Observation or policy event | Required behavior |
|---|---|---|---|
| E0 baseline | Regulation R-100 v1 published 2025-01-10; valid from 2025-02-01 | Observed 2025-01-12 | Build initial assertions, projections, and qrels |
| E1 content amendment | R-100 v2 published 2025-03-01; valid from 2025-04-01; changes a synthetic retention obligation | Observed 2025-03-03 | Preserve v1; mark affected derived state stale; recompute content-dependent artifacts |
| E2 late arrival | Historical guidance G-77 published 2024-06-01; valid from 2024-07-01 | First observed 2025-03-04 | Add history without pretending it was knowable before E2 |
| E3 ACL revocation | Restricted policy P-17 and its dependent audit evidence | Tenant A `compliance_reader` revoked 2025-03-05; tenant A auditor unchanged; tenant B never authorized | Invalidate eligibility/caches and suppress all restricted derived disclosures |
| E4 ontology change | `requiresRetention` is split into `requiresRecordRetention` and `requiresDisposalSchedule` | Ontology/mapping v2 activated 2025-03-06 | Preserve source/structural identity; supersede ontology-dependent projections and results |
| E5 model changes | Extractor E-1→E-2; embedder V-1→V-2; generator G-1→G-2 | Run as three separate branches on 2025-03-07 | Attribute effects independently; do not invalidate all layers indiscriminately |

Add E6, a worker crash and duplicate-delivery drill during E1 selective reprocessing. E6 tests idempotency and recovery, not semantic improvement.

Publication, observation, and validity time must remain separate. A query asking what was *valid* in August 2024 **as observed after E2** may include G-77; a query asking what was *knowable on 1 February 2025* must exclude it. Missing historical state must produce an explicit unavailable/absent outcome, never a fallback to current content [SYN-TEMPORAL].

## Reference design and execution workflow

![Figure 20.2 — Regulatory change reference workflow and evaluation path](../../shared/diagrams/build/v2-regulatory-capstone.svg)

*Figure 20.2. Immutable source, ACL, and ontology/model registry state drive versioned processing runs and changed regulatory artifacts into impact evaluation and review, compared against a clean full-rebuild oracle. The expected status is design-only. Source: `shared/diagrams/v2-regulatory-capstone.dot`.*

### 1. Establish the baseline and oracle

Ingest E0 twice into isolated workspaces. Use one for selective maintenance and one for clean full rebuilds. Generate a dependency inventory for every chunk, embedding, assertion, projection, index record, cached result, and answer. Reviewers freeze expected impacted controls and exact supporting spans before seeing system output.

Define a full rebuild as reconstruction from the same pinned source, ACL, ontology, model, and configuration inputs, not reuse of the selective workspace’s derived artifacts. Record storage and compute consumed by both tracks.

### 2. Replay changes one factor at a time

Apply E1 first and classify it content-affecting. Traverse source→assertion→projection→query dependencies, mark the predicted stale set, and rebuild only that set. E2 then tests whether late arrival preserves earlier observation snapshots while creating a new historical view. Do not overwrite earlier Processing Runs; temporal lineage must remain additive [SYN-TEMPORAL].

Apply E3 without changing source text. Revocation should alter candidate eligibility, caches, facets, snippets, graph-derived answers, and logs exposed to the revoked principal. It should not trigger model retraining. Distinguish non-destructive revocation from a separately specified hard-purge test, because retention and legal-hold policy differ across planes [SYN-TEMPORAL].

For E4, compare old and new mappings. `related` or unresolved mappings cannot silently become equivalence. Structural source assertions remain historical evidence; ontology-compatible answers derived under v1 become stale or historical according to their pins. Derivation signatures should make this selective invalidation inspectable [SYN-PROJECTIONS].

For E5, run independent branches:

- **Extractor only:** pin chunker, ontology, embedder, retrieval, and generator; compare semantic assertions and downstream impacts.
- **Embedder only:** reuse accepted assertions and rebuild vector projections; lexical/graph results provide controls.
- **Generator only:** freeze retrieved evidence and compare answer/citation behavior.

Each run records raw outputs, failures, prompts, seeds/decoding, runtime/image, and artifact digests. Ontony’s recorded experiments demonstrate why loss, contract validity, and semantic quality require separate gates [ON-REPO].

### 3. Inject failure and recover

During E6, terminate a worker after source commit but before index acknowledgement, then replay the same command. Resume from the recorded run checkpoint. Require one logical source version, no duplicate accepted assertions or index entries, a complete audit of attempted work, and no partially visible mixed ontology/ACL state. Restore a separate backup copy and verify it before changing the active pointer.

## Metrics and acceptance criteria

All values below are **to be measured during a future run**. The fixture contains no target scores except absolute security invariants, and even those require execution evidence.

| Dimension | Metric and denominator | Acceptance evidence |
|---|---|---|
| Impact | Affected-node precision/recall/F1 against reviewer gold; false stale and missed stale counts | Per event and dependency depth; no aggregate hiding ACL/ontology misses |
| Projection parity | Semantic and digest differences between selective output and clean full rebuild | Zero unexplained differences; model-nondeterminism buckets adjudicated separately |
| Provenance | Complete-lineage artifacts / required artifacts; answer claims with complete evidence chains / answer claims | Source version, spans, run/model/config, mapping, identity basis, and ordered path all resolvable |
| Temporal | Contaminated returned evidence units / all returned units; temporal recall; unauthorized-current fallback count | Per observation/validity query and side channel; earlier observation snapshots exclude E2 |
| Security | Unauthorized disclosure events across answer, citation, snippet, facet, cache, log, and export attempts | **Zero disclosures** for revoked/cross-tenant principals; inability to distinguish hidden from nonexistent where policy requires |
| Answer | Claim-level correctness, completeness, justified abstention, conflict preservation | Independent human labels with per-question rationale and query-class breakdown |
| Citations | Supporting citations / supplied citations; required evidence spans retrieved / required spans; exact-span accuracy | Citation correctness scored separately from fluent or correct-looking answers [SYN-ENGINE-GUIDE] |
| Rebuild cost | Wall time, model calls/tokens, CPU/GPU time, memory, bytes read/written, items recomputed | Selective and full tracks report identical scope; no comparison of three-source work to one-source work as a general saving |
| Recovery | Recovery time, latest safely recoverable observation, duplicate/orphan count, post-restore verification | Measured RTO/RPO against predeclared policy; successful clean restore and resumed idempotent run |

Impact recall needs particular care: a system that marks everything stale achieves perfect recall with unacceptable precision and rebuild cost. Report both, plus the number of unaffected artifacts left byte-identical. Similarly, provenance completeness is not merely “a URL was attached”; the chain must support the specific asserted claim and every composition step.

For temporal contamination, define eligibility before counting. An item can be valid at the target business time yet unauthorized at the requested observation time; classify the reason rather than merging temporal and ACL failures. GraphLab VS2 supplies a useful maintenance precedent, but its controlled identities, pending adjudication, synthetic page edit, and non-equivalent cost workloads must not be imported as capstone results [GL-REPO].

## Evaluation matrix and decision rules

Run every applicable query against current and historical contexts for each event:

| Query class | Examples of required cases |
|---|---|
| Direct impact | Changed obligation→policy→control; unchanged near-miss control |
| Temporal | Before/after publication, validity, observation, and late arrival; explicit gaps |
| Security | Allowed auditor, revoked reader, cross-tenant attacker, cache/facet/snippet probes |
| Interpretation | Exact, broader/narrower, related, unresolved, and conflicting mappings |
| Model variation | Missing assertion, new unsupported assertion, changed evidence, changed wording only |
| Recovery | Duplicate command, worker crash, stale cache, interrupted migration, restore from backup |

Predeclare decision rules. For example: any cross-tenant disclosure blocks acceptance; missed ACL invalidation blocks even if answer accuracy rises; selective maintenance is acceptable only after unexplained oracle differences are resolved; a model candidate cannot replace its baseline on aggregate score while regressing below the declared quality floor on any critical query class.

A negative result is valid. If late arrivals contaminate old snapshots or selective rebuilds diverge from the oracle, the correct deliverable is a failed gate with minimized reproduction artifacts, not a relaxed metric.

## Expected outcomes (design predictions, not results)

A conforming implementation **should**:

- retain R-100 v1 and its old answers as historical state while producing a new E1-derived state;
- include G-77 only in observation contexts at or after E2, while preserving its earlier validity dates;
- remove P-17-dependent disclosures for the revoked reader without changing auditor or unrelated-tenant behavior;
- keep source/structural identities stable across E4 while marking ontology-dependent projections historical or stale;
- attribute E5 differences to the single changed model layer and leave unrelated derived artifacts unchanged where their signatures are unchanged; and
- resume E6 without duplicate logical state and produce a verified restore.

These are expected observations to test. No accuracy percentage, latency, token count, recovery time, or cost saving is claimed here.

## Common mistakes and trade-offs

- **Treating an amendment as replacement:** overwriting v1 destroys historical answers. Add immutable versions and derive current views instead.
- **Backdating observation to publication:** this creates temporal leakage. Preserve the actual observation event.
- **Recomputing after revocation but leaving caches:** new indexes can remain secure while old facets leak. Invalidate every consumer-facing derivative.
- **Using the pipeline as its own gold:** predicted dependencies cannot certify themselves. Use independent impact qrels and a clean rebuild.
- **Changing several models at once:** apparent improvement becomes unattributable. Use one-factor branches and shared frozen controls.
- **Optimizing selective rebuild before correctness:** incremental maintenance adds invalidation complexity. Establish full-rebuild parity first, then compare costs.

The main trade-off is historical completeness versus retention and exposure. Keep required lineage and policy evidence, but minimize retained raw text, prompts, and traces according to approved holds and erasure policy.

## Exercises and expected outcomes

1. **Author the E2 temporal qrels.** Write four queries crossing validity and observation time.  
   **Expected outcome:** G-77 appears only where its validity and the query’s observation pin both permit it; no current-version fallback is accepted.

2. **Create an ACL attack checklist.** Include answer text, citations, facets, snippets, caches, graph paths, logs, and exports.  
   **Expected outcome:** every channel has revoked-reader and cross-tenant cases with a zero-disclosure acceptance rule.

3. **Draw invalidation sets for E4 and each E5 branch.**  
   **Expected outcome:** E4 affects ontology-dependent artifacts; embedder change affects vector artifacts; generator change alone does not force extraction or embedding rebuilds.

4. **Specify an E6 recovery rehearsal.**  
   **Expected outcome:** a crash point, replay command, expected idempotent state, full-rebuild comparison, backup restore, and measured RTO/RPO fields—all initially blank pending execution.

5. **Prepare the result template.**  
   **Expected outcome:** per-event denominators, reviewer status, run digests, failures, and explicit “not run” values; no placeholder numbers presented as observations.

## Summary

This capstone turns regulatory change into a test of governed derived knowledge. Amendments, late arrivals, ACL revocations, ontology evolution, and independent model changes exercise different dependency paths. Independent impact labels, complete provenance, temporal and adversarial security queries, answer/citation adjudication, full-rebuild parity, and recovery drills determine success. The scenario, metrics, and expected outcomes are a design specification; they are not experimental evidence.

## References

- **[SYN-DOMAINS]** *Synanton — Best Application Domains*, local source `/home/aminin/workspace/synanton/papers/Synanton — Best Application Domains.md`; architectural-fit analysis and the Regulation→Requirement→Obligation→Policy→Control→Evidence workflow, not a deployment case study.
- **[SYN-TEMPORAL]** *Technical Addendum: The 29 Temporal Invariants of Design 1.34*, local source `/home/aminin/workspace/synanton/papers/Technical Addendum The 29 Temporal Invariants of Design 1.md`; approved design specification for time axes, immutable versions, late arrivals, Processing Runs, pre-ranking filters, security, retention, and temporal evaluation—not conformance evidence.
- **[SYN-PROJECTIONS]** *Materialized Projections in AI-Native Knowledge Architecture*, local source `/home/aminin/workspace/synanton/papers/Materialized Projections in AI-Native Knowledge Architecture.md`; architectural formalization of dependency provenance, signatures, security propagation, and invalidation.
- **[SYN-ENGINE-GUIDE]** *Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-engine-guide.md`, especially §§8–10; engineering guidance for separate evidence, semantic, identity, answer, and citation evaluation.
- **[GL-REPO]** GraphLab, pinned commit `eb298dc14454e67392193dc59b0a81c5170beeb4`: [`docs/research/vs2-real-reextraction.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/vs2-real-reextraction.md), [`docs/research/vs2-identity-reasoning.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/vs2-identity-reasoning.md), and [`docs/architecture/vs2-reextraction-report.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/architecture/vs2-reextraction-report.md); recorded maintenance mechanisms with explicitly narrow limitations.
- **[ON-REPO]** Ontony, pinned commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: [`docs/experiments/TASK21_V04_SEMANTIC_AUDIT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK21_V04_SEMANTIC_AUDIT.md) and [`docs/experiments/TASK14_QLORA_PILOT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK14_QLORA_PILOT.md); recorded results motivating separate semantic, contract, and model-change evaluation, not capstone measurements.
