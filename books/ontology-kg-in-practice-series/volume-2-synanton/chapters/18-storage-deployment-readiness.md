# Storage, Deployment, and Production Readiness

## Learning objectives

After this chapter, you should be able to:

- define storage and search ports without leaking Cassandra- or YDB-specific behavior into domain logic;
- explain the draft YDB evaluation without treating it as a migration decision;
- operate GraphLab’s JSON workspace only within its single-writer research boundary;
- describe Ontony’s offline training deployment controls and current blockers; and
- turn authentication, tenancy, retention, migration, and recovery requirements into readiness tests.

**Prerequisites:** Chapters 12–17. This chapter evaluates deployment evidence; it does not supply a production installation recipe.

## Readiness is an evidence question

The inspected evidence establishes no live, production-ready end-to-end SCEP → Ontony → GraphLab → Platform pipeline. GraphLab is explicitly a standalone research application. Ontony contains offline contracts, inference/evaluation tooling, and experimental training assets, not a production extraction service. The platform’s storage and runtime descriptions below therefore mix **implemented/test-backed research components**, **recorded experiments**, and **design-only proposals**; none constitutes a production-readiness claim [GL-REPO] [ON-REPO].

A useful readiness review asks three separate questions:

1. Does the component implement its local contract at the pinned revision?
2. Can an operator reproduce the relevant behavior with pinned artifacts and explicit approvals?
3. Has the integrated system passed security, isolation, migration, failure, recovery, and workload gates?

A “yes” to the first does not imply the other two.

## Synvault and Synquest: ports before products

The draft YDB proposal assigns **Synvault** responsibility for semantic documents, chunks, metadata, provenance, and versions, and **Synquest** responsibility for lexical, vector, and hybrid retrieval. It proposes `SynvaultStore` and `SynquestEngine` ports with Cassandra, YDB, and in-memory adapters. Its central recommendation is to define stable interfaces first, not to select YDB immediately [SYN-YDB].

The ports should express domain invariants rather than reproduce the proposal’s illustrative Java signatures verbatim:

| Port concern | Synvault contract | Synquest contract |
|---|---|---|
| Identity | Tenant-scoped document, source-version, chunk, and provenance IDs | Projection/chunk IDs plus index and derivation signatures |
| Writes | Atomic batches where claimed, idempotency keys, expected-version preconditions | Idempotent index/delete, explicit refresh/visibility semantics |
| Reads | Fetch by ID, paginated scans, version/history and dependency lookup | Lexical/vector modes, stable filters, bounded top-*k*, ranked evidence references |
| Consistency | Document/chunk/metadata visibility and concurrency behavior | Lag, partial visibility, deletion propagation, rebuild state |
| Capabilities | Transactions, consistency level, JSON filters, versioning, provenance | Lexical, vector, hybrid, filters, highlights, explanations |
| Governance | Tenant on every key/query; retention, legal hold, hard purge | ACL/temporal eligibility, tenant filters, side-channel controls |

Keep CQL, YQL, HNSW parameters, and vendor-specific transaction promises inside adapters. Capability discovery must cause unsupported requests to fail explicitly; it must not silently weaken a transaction, filter, or search mode.

**Engineering recommendation:** keep cross-engine fusion policy above the storage port when comparable ranking is required. Otherwise a Cassandra adapter and a YDB adapter can each claim “hybrid” while applying different filters, rank normalization, and RRF semantics. Contract tests should verify not only CRUD but tenant isolation, conditional writes, restart persistence, duplicate delivery, deletion, and parity with a full rebuild.

## Cassandra baseline and the draft YDB proposal

The YDB paper is a **draft evaluation baseline**, not a current deployment inventory or migration decision. At pinned Platform revision `62c1ccdda9e5c22af7c7191260ca1aa2285f2c0e`, the `SynvaultStore` and `SynquestEngine` ports have YDB adapter source and contract tests alongside Cassandra and other adapters. The PoC also distinguishes the pre-existing Lucene search path from the later Cassandra search work. This is **Implemented/test-backed** adapter evidence; the tests were not independently run for this chapter, and it does not establish production parity, a completed comparative benchmark, or a decision to replace Cassandra. The proposal’s candidate is YDB v26.3, with full-text, vector, hybrid, JSON, transactional, and YQL behavior subject to PoC validation [SYN-YDB] [SYN-PLATFORM-LOCAL].

| Decision dimension | What a real evaluation must establish |
|---|---|
| Correctness | Identical domain results, transactional visibility, conditional updates, tenant isolation |
| Retrieval | Recall@10 and other qrel-based metrics, filter correctness, deterministic fusion behavior |
| Operations | Backup/restore, rolling upgrade, shard/rebalance behavior, observability, failure recovery |
| Cost | Storage, memory, compute, operational effort, data transfer, and migration effort |
| Exit | Cassandra→YDB ETL validation, shadow reads, rollback, and preservation of historical lineage |

Do not turn the proposal’s feature comparison into verified YDB product claims. In particular, “native” search support does not establish adequate recall or operational fit. MinIO/S3-compatible object storage and the specialized graph engine are explicit non-goals of this evaluation; a relational/search decision must not become a universal storage replacement [SYN-YDB].

## GraphLab: an atomic JSON file is still a single-writer workspace

At the pinned GraphLab revision, `Store` loads one JSON workspace, serializes mutations with an in-process `RLock`, deep-copies state for rollback on exceptions, writes a temporary file in the target directory, and uses `os.replace` for atomic replacement. Schema `g1-workspace-1` is migrated in memory to `g1-workspace-2`; unsupported versions are rejected without rewriting the file. Tests verify that migration does not write until `save()` and that an older reader rejects a newer schema [GL-REPO].

These are useful research properties, with hard limits:

- `RLock` coordinates threads in one process, not multiple processes or hosts.
- Atomic replacement avoids a partially written target file; it is not a multi-record database transaction, cross-process lock, durability guarantee, or backup.
- Independent processes can load stale state and overwrite one another’s updates.
- The API includes mutating endpoints and shows no authentication or tenant-authorization layer in the pinned implementation. Treat it as local research tooling, not an enterprise service boundary [GL-REPO].

The safe operating rule is **one writer process per workspace file**, with no shared-file multi-replica deployment. Copy workspaces only under a controlled quiesced procedure, retain versioned backups, restore into a new path, and compare status and lineage before replacing an active file. Read-only report viewing is a different workload and still needs filesystem/source-rights controls because reports can contain source text [GL-REPO].

## Ontony: offline training deployment, not a production model service

Ontony’s deployment material is narrower and more disciplined than a generic “train on Kubernetes” tutorial. The training image specification uses a digest-pinned base, hash-locked dependencies, a non-root UID/GID, read-only model/data mounts, persistent writable output, local-only model access, and no baked-in weights or credentials. Model and tokenizer revisions, adapter settings, dataset/split digests, hardware, seeds, and run manifests belong to the experiment record [ON-REPO].

The lifecycle scripts start and stop only approved training Deployments. They check the Kubernetes context, namespace, node placement, exclusive-GPU labels and allocation, then scale only the named workload. They deliberately do not configure the device plugin, alter node labels, delete volumes, or install GPU infrastructure. Their tests use fake `kubectl`; that is test-backed script behavior, not evidence of a live cluster rollout [ON-REPO].

The exclusive-GPU blueprint and runbook are review-only artifacts with separate approval gates for cluster mutation, GPU probes, image builds, model loading, and training. Historical Task 14 records one small QLoRA pipeline run; it does not make the current node configuration ready or independently reproduce that run here. Moreover, the current v3 `run_qlora.py` calls `build_baseline_prompt` without defining or importing it, leaving an unverified `NameError` path. **Do not publish or operate the current runner as a working tutorial.** Repair and test it in an isolated environment before any new run, and do not rewrite the historical result as a current reproduction [ON-REPO].

A minimal offline sequence is therefore: approve source/model rights; pin all artifacts; build in an isolated environment; run import and GPU-kernel smoke checks; verify physical GPU exclusivity; run the unchanged baseline; validate training targets and family-disjoint splits; execute the repaired runner under supervision; and compare semantic metrics on the untouched evaluation records. Stop at the first failed gate.

## Authentication, tenancy, retention, and migrations

These concerns must cross every port and asynchronous boundary:

| Area | Required design and verification |
|---|---|
| Authentication | Service-to-service identity, short-lived credentials, secret storage, rotation, and rejection of anonymous administrative calls |
| Authorization | Principal/action/resource policy at API and retrieval layers; derived artifacts cannot broaden source permission |
| Tenancy | Tenant in keys, queries, caches, object paths, runs, metrics, and deletion jobs; hostile cross-tenant tests |
| Asynchronous work | Immutable tenant/principal/ACL/temporal context in every command; retries cannot strip or weaken it |
| Retention | Per-plane policy for sources, cache, derived knowledge, indexes, logs, runs, and backups; legal holds override deletion |
| Erasure | Hard purge reaches text, embeddings, graph facts, facets, caches, traces, and eligible backups without breaking required audit records |
| Migration | Versioned schema, expand/migrate/contract rollout, backward-reader checks, resumable batches, counts/digests, rollback and restore drills |

Retention is not “delete the database row.” Soft deletion and end-dating preserve history; a compliance hard purge has different semantics and must cross temporal and derived planes [SYN-TEMPORAL]. Conversely, keeping every Processing Run forever conflicts with data minimization. Store integrity evidence and policy decisions with appropriately minimized payloads rather than assuming raw prompts and source quotations must be permanent.

### Readiness gates, not a readiness declaration

A deployment candidate should produce evidence for:

1. clean-checkout installation and tests at pinned commits;
2. authenticated and tenant-isolated API, query, cache, index, and administrative paths;
3. restart persistence, duplicate/retry safety, and concurrent-writer rejection;
4. backup, point-in-time restore, rebuild-from-source, and rollback drills;
5. migration with old/new readers and no silent data loss;
6. revocation and hard-purge propagation through every derived artifact;
7. representative quality, latency, capacity, and cost measurements; and
8. on-call diagnostics, bounded queues, resource limits, and an explicit degradation policy.

Until these integrated gates pass, describe the system as research or proof of concept, with the precise local capabilities that were actually inspected.

## Common mistakes and trade-offs

- **Interface cosmetic wrapping:** moving CQL/YQL into a file named “adapter” while domain code still expects vendor semantics. Test two adapters against the same contracts.
- **Premature distributed deployment:** microservices add retries and partial failure before local semantics are stable. Keep GraphLab modular and single-writer until workload evidence requires more.
- **Confusing historical success with current operability:** preserve old runs, but verify the current runner and environment independently.
- **Over-abstracting storage:** a least-common-denominator port can hide valuable strong transactions or search features. Use explicit capabilities and fail unsupported requests.
- **Retention afterthought:** immutable lineage and legal erasure can conflict. Separate required integrity metadata from erasable source/model payloads by design.

## Exercises and expected outcomes

1. **Write adapter contract tests** for duplicate indexing, tenant filtering, conditional document updates, and hard purge.  
   **Expected outcome:** the same test suite runs against in-memory and one real adapter; unsupported capabilities fail explicitly.

2. **Attempt a two-process JSON write design review.**  
   **Expected outcome:** identification of stale-read overwrite risk and an operational single-writer constraint; no claim that `os.replace` solves concurrency.

3. **Audit the current Ontony runner without executing it.**  
   **Expected outcome:** `build_baseline_prompt` is reported as an unresolved name and the runner is blocked pending repair/tests; Task 14 remains historical evidence only.

4. **Design a migration rehearsal.**  
   **Expected outcome:** expand/migrate/contract steps, old-reader compatibility, resumable checkpoints, digest reconciliation, rollback, and restore acceptance criteria.

## Summary

Synvault and Synquest should hide storage behind behavior-rich ports while a time-boxed PoC evaluates YDB against Cassandra. GraphLab’s JSON persistence is appropriate for a controlled single-writer research workspace, not concurrent enterprise service deployment. Ontony’s offline training assets provide useful controls but retain explicit cluster and current-runner blockers. Production readiness remains an unmet integrated evidence goal involving security, tenancy, retention, migration, recovery, and representative workloads.

## References

- **[SYN-YDB]** *Design Proposal: Evaluate YDB as a Synvault/Synquest Backend and Hide Storage Behind Stable Interfaces*, local source `/home/aminin/workspace/synanton/papers/Design Proposal Evaluate YDB.md`; **Draft for review**, candidate YDB v26.3, not a migration or production decision.
- **[SYN-PLATFORM-LOCAL]** Synanton Platform, local review commit `62c1ccdda9e5c22af7c7191260ca1aa2285f2c0e`: `java/synvault-api/src/main/java/org/synanton/synvault/api/SynvaultStore.java`; `java/synquest-api/src/main/java/org/synanton/synquest/api/SynquestEngine.java`; `java/synvault-ydb/src/main/java/org/synanton/synvault/ydb/YdbSynvaultStore.java`; `java/synquest-ydb/src/main/java/org/synanton/synquest/ydb/YdbSynquestEngine.java`; `java/synvault-ydb/src/test/java/org/synanton/synvault/ydb/YdbSynvaultStoreTest.java`; `java/synquest-ydb/src/test/java/org/synanton/synquest/ydb/YdbSynquestEngineTest.java`; and `docs/implementation/ydb-poc/README.md`, `conformance-reference.md`, and `036-decision-template.md`. Source and tests were reviewed, not executed for this chapter; the comparative decision template remains incomplete.
- **[GL-REPO]** GraphLab, pinned commit `eb298dc14454e67392193dc59b0a81c5170beeb4`: [`app/graphlab/store.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/app/graphlab/store.py), [`app/graphlab/api.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/app/graphlab/api.py), [`tests/test_workspace_migrations.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/tests/test_workspace_migrations.py), [`docs/architecture/graph-registry-persistence.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/architecture/graph-registry-persistence.md), and [`docs/architecture/research-workbench.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/architecture/research-workbench.md).
- **[ON-REPO]** Ontony, pinned commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: [`deployments/homelab/training/README.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/deployments/homelab/training/README.md), [`deployments/homelab/training/run_qlora.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/deployments/homelab/training/run_qlora.py), [`docs/operations/ONTONY_TRAINING_LIFECYCLE.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/operations/ONTONY_TRAINING_LIFECYCLE.md), [`deployments/homelab/blueprints/node3-exclusive-gpu/README.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/deployments/homelab/blueprints/node3-exclusive-gpu/README.md), and [`docs/experiments/TASK14_QLORA_PILOT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK14_QLORA_PILOT.md).
- **[SYN-TEMPORAL]** *Technical Addendum: The 29 Temporal Invariants of Design 1.34*, local source `/home/aminin/workspace/synanton/papers/Technical Addendum The 29 Temporal Invariants of Design 1.md`; approved design specification, particularly Invariants 12–13, 17–18, 26, and 28–29, not deployment conformance evidence.
