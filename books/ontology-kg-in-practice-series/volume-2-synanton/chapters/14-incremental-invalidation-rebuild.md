# Incremental Invalidation and Rebuild

> **Evidence status:** The full Resolutor/Equalix rebuild pipeline described here is **design-only platform architecture**. The pinned Platform revision has source and focused tests for the narrower AAP-2 annotation-definition recalculation slice, not evidence for this full pipeline [SYN-PLATFORM-LOCAL]. The local Equalix overview also reports component-level scheduling behavior and tests, but this chapter did not inspect a pinned standalone Equalix checkout or reproduce them. Neither evidence source demonstrates integration with Synanton temporal state, durable recovery, or projection publication. All examples and acceptance tests below are proposed, not executed.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- derive a rebuild blast radius from an explicit dependency DAG;
- separate semantic impact planning from resource scheduling and durable workflow ownership;
- classify metadata-only and content-affecting corrections;
- design retries and idempotent writes for at-least-once execution;
- recover from worker crashes, stale attempts, and partial publication; and
- state which evidence would substantiate a platform-level rebuild claim.

Read Chapter 13 and the temporal responsibilities in Chapter 15. Familiarity with queues, leases, and atomic compare-and-swap operations is sufficient; no particular orchestration product is assumed.

## Invalidation is a graph problem

A source edit can affect chunks, embeddings, graph assertions, lexical records, cached answers, and facets. Rebuilding everything is simple but potentially disruptive; rebuilding only the edited record silently retains stale derivatives. The architectural middle path is a **dependency DAG** whose nodes are immutable input or output versions and whose edges mean “depends on.” Ontology, transformation, model, configuration, and relevant security-policy versions are dependency nodes, not invisible ambient state [SYN-PROJECTIONS].

![Figure 14.1 — A dependency DAG from changed inputs to derived artifacts](../../shared/diagrams/build/v2-invalidation-dag.svg)

*Figure 14.1. A changed contract version affects its derived business object and descendants, while the independent `contract-777` branch remains outside the conservative blast radius. Edges describe dependencies, not event delivery. Source: `shared/diagrams/v2-invalidation-dag.dot`.*

For a changed node `n`, the conservative blast radius is `Descendants(n)`, including publication and cache nodes. A planner may prune branches when a declared change class cannot affect their contract. For example, a metadata-only validity correction may update Search records without rerunning extraction, whereas a content correction must enter the full recalculation path [SYN-TEMPORAL]. Pruning is an optimization justified by contracts; omitting an edge is a correctness hazard.

The dependency DAG is not the event flow. An event says that something happened; a dependency edge says which exact artifact must be recomputed. Keep both, and reject cycles within a sealed processing plan so that completion and provenance remain well-defined.

## Resolutor, Equalix, and durable execution have different jobs

The evolution document assigns impact planning to **Resolutor** and coordinated recalculation to **Equalix** [SYN-EVOLUTION]. The temporal addendum additionally forbids independent temporal recalculation outside Equalix coordination [SYN-TEMPORAL]. Neither responsibility turns a scheduler into a durable workflow system.

| Component | Owns | Must not be credited with |
|---|---|---|
| Resolutor | Change classification, affected-subgraph calculation, expected signatures, plan construction | Fair tenant scheduling or durable execution merely by producing a plan |
| Equalix | Admission, weighted dispatch, backpressure, capacity allocation across recalculation work | Semantic blast-radius decisions or multi-step workflow history |
| Durable workflow owner | Sealed plan reference, stage state, timers, retries, recovery, publication decision, audit events | Recomputing semantic dependencies itself |
| Idempotent workers | Deterministic transformation and conditional staged writes | Unconditional publication or independent replanning |
| Projection/release store | Immutable artifacts, signature checks, atomic visibility changes | Source authority or semantic acceptance |

The Equalix overview describes persistent virtual-time scheduling, weighted fairness, adaptive throttling, and crash-recovery mechanisms. It also explicitly advises against using Equalix when durable workflow orchestration is required [SYN-EQUALIX]. A fair dispatch decision can still be followed by a crash, duplicate delivery, or abandoned multi-stage plan. Conversely, a durable workflow can resume correctly while allowing one tenant to monopolize workers. Both properties are necessary, and neither implies the other.

**Engineering recommendation:** persist the plan and workflow state in a durable execution owner; submit dispatchable units to Equalix with immutable security and temporal context. Workers return signed outcomes to the workflow, never directly advance unrelated stages.

## A controlled rebuild protocol

![Figure 14.2 — A controlled rebuild protocol from change to publication or quarantine](../../shared/diagrams/build/v2-invalidation-protocol.svg)

*Figure 14.2. A committed change yields dependency impact, a sealed Resolutor plan, durable workflow state, Equalix coordination, and rebuild validation, ending in publish or quarantine with rollback history. The full pipeline is design-only; only a narrower AAP-2 slice is implemented/test-backed. Source: `shared/diagrams/v2-invalidation-protocol.dot`.*

A conceptual plan could contain:

```yaml
plan_id: plan-0142
change: contracts/contract-555@155
classification: content-affecting
observation_cut: obs-88210
rebuild: [business-123, chunk/X, embedding/X, graph-assertion/X, lexical-record/X]
expected_composites: {business-123: X2, chunk/X: C2, embedding/X: E2}
security_context_digest: sec-71
publication_barrier: all-required-nodes-valid
```

This is not an existing API. `observation_cut` prevents a recovering workflow from silently switching to newer inputs. New changes produce new plans or an explicitly versioned supersession policy; they do not mutate the meaning of an in-flight plan.

### Retry and idempotency rules

Assume at-least-once delivery. Derive an operation idempotency key from `plan_id`, node identity, sealed input composite, and destination contract—**not** from the attempt number. A duplicate attempt then addresses the same logical artifact.

- Write to content-addressed or operation-addressed staging locations, and record completions transactionally with workflow state or an outbox. Exact-input caching is a useful complement, not a substitute for these write safeguards [SYN-KG-GUIDE].
- For a nondeterministic model, retain and reuse the first accepted staged result for duplicate attempts. Idempotency guarantees one logical visible outcome, not byte-identical independent stochastic reruns; deliberately generating another output requires a new processing-run record.
- Use conditional writes against expected predecessor signatures. Attach a lease generation or fencing token so a timed-out worker cannot overwrite a newer attempt.
- Retry bounded transient failures with backoff and jitter. Do not blindly retry invalid evidence, authorization denial, deterministic contract violations, or poison input; quarantine them with a diagnostic.
- Publish only after all required nodes, provenance, security checks, and signatures satisfy the plan barrier. A release-pointer compare-and-swap makes visibility atomic where the store supports it.
- On recovery, resume the persisted plan at its original observation cut. Replanning is a new audited decision, not an implicit retry side effect.

Rollback changes the active release pointer while retaining prior artifacts and publication events. Reconciliation scans remain necessary for crashes outside workflow coverage: they detect missing, orphaned, stale, and invalid state using Chapter 13's checks.

## Worked blast radii

If contract 155 is content-affecting, the worked DAG marks `business-123` and all five shown descendants stale. `business-777/Y` remains valid. Only FileNET, CRM, and the new contract version required by `business-123` are read; unrelated tenants and branches are not rebuilt.

If instead a correction changes only `valid_from`, invariant 15 requires the metadata-only path: update affected Search projections directly and bypass the heavy Resolutor/Equalix computation loop. The classification and Search update still need durable audit, temporal context, and protection against stale workers. “Bypass computation” does not mean “bypass coordination, authorization, or history.” If an aggregate's visibility depends on that metadata, the projection contract must declare whether direct field updating is sufficient; otherwise the conservative DAG path wins.

## Architecture verification and acceptance tests

| Proposed test | Fault or change injected | Expected outcome |
|---|---|---|
| Exact blast radius | Apply content change to contract 155 | Exactly its sealed descendants rebuild; branch Y and unrelated signatures remain unchanged |
| Metadata classification | Change only a validity boundary | No extraction/embedding jobs; Search metadata changes with an audit trail and immutable source history |
| Duplicate delivery | Deliver the same work request three times | One logical output and no additional temporal-index state mutation |
| Crash before staging commit | Kill a worker after computation | Retry reuses or recreates the same operation key; no partial visible release |
| Crash after publication | Kill the workflow after pointer update but before completion recording | Recovery observes the release and records completion without republishing |
| Zombie attempt | Pause attempt 1 beyond its lease, then complete it after attempt 2 | Fencing rejects the stale write |
| Poison input | Supply deterministic invalid content | Bounded attempts end in quarantine; other plans continue |
| Fairness under load | Backlog two tenants with declared weights | Dispatch shares follow the configured policy while output correctness is unchanged |
| Reconciliation | Inject missing and orphaned artifacts outside the workflow | Scanner reports both and creates separately auditable repair work |
| Rollback | Publish release N+1, then restore N | Both releases and pointer events remain traceable; N is byte-identical |

Passing only a scheduler fairness test would satisfy one component concern, not these platform tests. Evidence must identify the plan store, fault-injection harness, projection repositories, security fixtures, commits, and actual reports.

## Common mistakes and trade-offs

- **Conservative invalidation versus cost.** Marking every descendant stale is safer but can trigger storms; aggressive pruning saves work but requires tested change semantics.
- **Fine-grained DAG versus operational simplicity.** Exact versions improve reuse and audit while increasing metadata, garbage-collection, and snapshot complexity.
- **Workflow state versus scheduler state.** Keeping both creates coordination overhead; conflating them loses either recovery or fairness.
- **Immutable releases versus in-place updates.** Immutable staging eases rollback but consumes storage. The temporal specification's direct metadata update reduces work but requires especially careful auditing.
- **Idempotency keys based on content alone.** Reusing output across destinations or policy contexts can be unsafe; include the destination contract and relevant context.

## Exercises and expected outcomes

1. **Plan pruning:** Add an edge from ontology v7 to only graph assertions. *Expected outcome:* an ontology change invalidates that branch, not unrelated raw-content caches.
2. **Retry storm:** Duplicate every request and inject one crash per stage. *Expected outcome:* no duplicate visible artifacts, temporal mutations, or publication events beyond the defined idempotent records.
3. **Concurrent corrections:** Start plan A, then commit plan B for the same node. *Expected outcome:* fencing and conditional publication prevent A from overwriting B; both plans remain auditable.
4. **Evidence review:** Receive a report showing perfect Equalix fairness. *Expected outcome:* classify it as scheduling evidence only and request the platform recovery and rebuild matrix above.

## Summary

Incremental rebuild starts with exact dependency versions and ends with controlled publication. Resolutor determines what must change; Equalix determines how competing work receives capacity; a durable workflow owns progress, retry, recovery, and release decisions. Idempotent operation keys, fencing, sealed observation cuts, and reconciliation make at-least-once execution survivable. Component-level scheduling evidence is valuable but cannot prove the integrated knowledge lifecycle.

## References

- **[SYN-PROJECTIONS]** Synanton, *Materialized Projections in AI-Native Knowledge Architecture*, `/home/aminin/workspace/synanton/papers/Materialized Projections in AI-Native Knowledge Architecture.md`, Sections 5 and 8. Architecture formalization; retrieved 2026-12-10.
- **[SYN-TEMPORAL]** Synanton, *Technical Addendum: The 29 Temporal Invariants of Design 1.34*, `/home/aminin/workspace/synanton/papers/Technical Addendum The 29 Temporal Invariants of Design 1.md`, Invariants 14–20 and “Implementation Mapping.” Approved design specification, not a conformance result; retrieved 2026-12-10.
- **[SYN-EVOLUTION]** Synanton, *From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform: The Evolution of Synanton*, `/home/aminin/workspace/synanton/papers/From a Lucene PoC to a Bi-Temporal Enterprise Knowledge Platform The Evolution of Synanton.md`, “Derived Knowledge Has Lineage & Recalculation” and “Durable Execution & Domain Isolation.” Historical and status synthesis; retrieved 2026-12-10.
- **[SYN-PLATFORM-LOCAL]** Synanton Platform, local review commit `62c1ccdda9e5c22af7c7191260ca1aa2285f2c0e`: `docs/implementation/annotations-analytics-plane/02-recalculation.md`; `java/annotations/src/main/java/org/synanton/annotations/domain/resolutor/ResolutorService.java`; `java/annotations/src/main/java/org/synanton/annotations/domain/equalix/EqualixScheduler.java`; `java/annotations/src/test/java/org/synanton/annotations/domain/resolutor/ResolutorServiceTest.java`; and `java/annotations/src/test/java/org/synanton/annotations/domain/equalix/EqualixSchedulerTest.java`. Evidence for the narrower AAP-2 slice only; source and tests were reviewed, not executed for this chapter.
- **[SYN-EQUALIX]** *Equalix Project Overview*, `/home/aminin/workspace/synanton/papers/equalix/Equalix Project Overview.md`, Sections 1–4, especially the durable-workflow limitation. Local component overview reporting repository behavior; no pinned standalone Equalix revision or independent reproduction was used for this chapter; retrieved 2026-12-10.
- **[SYN-KG-GUIDE]** *Ontologies & Knowledge Graphs in Practice*, `synanton/ontology_kg_guide.epub`, ch003, “Batch and cache the expensive steps” and “Production hardening”; ch012, “Shoonya” cache-epoch discussion. Secondary engineering synthesis used for cache-discipline analogies, not platform validation.
