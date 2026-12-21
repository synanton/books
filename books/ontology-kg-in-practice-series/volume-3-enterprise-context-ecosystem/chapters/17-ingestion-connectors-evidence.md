# Ingestion, Connectors, and Evidence Preservation

## Learning objectives and prerequisites

After this chapter, you should be able to:

- compare batch, change data capture (CDC), event, and document ingestion patterns;
- preserve source identity, timestamps, lineage, and evidence coordinates;
- design incremental refresh and handle connector failure modes;
- evaluate a vendor connector's evidence fidelity before trusting an answer.

Prerequisites are Chapters 1–5 and basic data pipeline experience.

## Why ingestion is part of context quality

An agent's answer can only be as trustworthy as the evidence behind it. If ingestion drops source IDs, overwrites history, or loses permissions, downstream ontology and retrieval cannot recover that trust. Ingestion is not merely "loading data"; it is the first governance boundary of the context system.

![Figure 17.1 — Ingestion and evidence preservation flow](../../shared/diagrams/build/v3-ingestion-evidence.svg)

*Figure 17.1. Source systems pass through acquisition, evidence capture, normalization, semantic/graph mapping, and evaluation while preserving lineage and identity. Source: `shared/diagrams/v3-ingestion-evidence.dot`.*

## Ingestion patterns

| Pattern | How it works | Strengths | Risks |
|---|---|---|---|
| Batch extract | Periodic snapshot/export | Simple, reproducible, easy backfill | Stale between runs; bulky; snapshot semantics must be clear |
| Incremental extract | Watermark, modified timestamp, or key range | Lower cost/latency than full batch | Missed updates, clock skew, deletes not captured |
| Change data capture | Log-based capture of inserts/updates/deletes | Near-real-time, preserves changes | Operational complexity, schema evolution, ordering |
| Event/stream | Publish/subscribe business events | Low latency, decoupled | At-least-once duplicates, ordering, replay, schema registry |
| Document ingestion | Crawl repositories, parse files, preserve offsets | Captures unstructured knowledge | Parsing loss, version drift, permissions, table structure |
| API polling | Read SaaS endpoints | Broad availability | Rate limits, pagination, inconsistent incremental semantics |

A practical enterprise design often combines them: warehouse snapshots for analytics, CDC for operational entities, document crawling for policies, and events for actions.

## Evidence preservation

For every ingested item, preserve enough to answer:

- **Which source?** system, account/tenant, dataset, object/table/document path, and connector version.
- **Which version?** source revision, snapshot ID, event offset, file hash, or update timestamp.
- **Which coordinates?** row key, page/section, character offsets, sentence IDs, or table cell coordinates.
- **When observed?** source event time, ingestion time, and validity interval when applicable.
- **Who can see it?** source ACLs or policy tags, mapped to the retrieval identity model.
- **How derived?** transformation/pipeline version and mapping rules, linked as provenance.

In standards terms, provenance can be represented with PROV-O concepts such as entities, activities, agents, and derivations [STD-PROV-O]. Even if a vendor uses proprietary structures, the same fields should be required in contracts.

For document evidence, preserve original bytes or an immutable snapshot plus parser version. If a chunk is regenerated with a new parser, earlier answers should still point to the evidence version they used.

## Source identity and timestamps

Two identity classes matter:

1. **Record identity:** the source's primary key or natural key. Do not lose it when mapping to canonical IDs.
2. **Context identity:** the canonical entity ID used by ontology/graph/agents. It must be traceable back to one or more source records.

Timestamps deserve explicit semantics:

- `event_time` when the business event occurred;
- `source_updated_at` when the source system recorded it;
- `ingested_at` when the pipeline saw it;
- `valid_from`/`valid_to` for business validity;
- `as_of` when a query or agent answer was produced.

A common bug is using ingestion time as business time, causing wrong historical answers. Document which timestamp filters apply to which metrics and relationships.

## Incremental refresh and schema drift

Incremental refresh must handle:

- **Inserts/updates/deletes:** soft deletes or tombstones so removed entities do not persist in agent answers.
- **Late-arriving data:** watermark strategies and reprocessing windows.
- **Schema evolution:** added/removed/renamed columns, changed data types, new enumerations.
- **Mapping changes:** ontology or semantic model versions that require re-projection and backfill.
- **Idempotency:** reruns produce the same canonical state without duplicates.

Schema discovery tools can suggest mappings, but every automated suggestion should be reviewed if it changes definitions, joins, security classifications, or canonical identity.

## Connector failure modes

A connector can fail silently in ways that look like normal answers:

- partial extraction after an API error leaves a truncated dataset;
- permission scope is too broad, indexing records the caller should not see;
- pagination bug skips records;
- time zone conversion shifts day boundaries and metric results;
- duplicate events create multiple edges or count inflation;
- document parser drops tables or footnotes;
- expired credentials stop refresh while the UI still serves cached data.

Operational controls include freshness indicators, row-count/anomaly checks, failed-run alerts, dead-letter queues, idempotent keys, backfill tooling, and replay tests. An agent should be able to disclose when context is stale or incomplete.

## Worked use case

Northstar ingests invoices from a warehouse snapshot, support tickets from a SaaS API, account master data from an ERP extract, and policy documents from a wiki. Invoices keep `invoice_id`, `source_snapshot_id`, and `event_time`; tickets keep `ticket_id`, `updated_at`, and URL; policy documents keep file path, commit/version, and character offsets. When the ERP account extract changes a parent organization relationship, the pipeline records the mapping version and reprojects affected graph edges. A stale wiki snapshot is flagged so the agent says the policy evidence predates the last change.

**Newbie lesson:** the answer is only as fresh and traceable as the ingestion contract. Start with small sources and prove evidence preservation before scaling connectors.

## Practical verification and review

Build a source-change test:

1. Ingest a small synthetic source and answer one question with evidence.
2. Update a record (amount changes) and a document (policy wording changes).
3. Re-run incremental ingestion and query again.
4. Verify: new evidence version appears, old answers are not silently overwritten if history is required, deletes remove from active retrieval, and freshness metadata updates.
5. Simulate a failed connector run and confirm the system surfaces staleness rather than serving silently stale data.

Expected outcome: evidence references and timestamps change correctly, and failure is visible.

## Common mistakes and trade-offs

- **Ignoring deletes.** Deleted or merged records continue to influence answers.
- **Using only ingestion time.** Business-time questions get wrong results.
- **Storing derived summaries without source pointers.** Review becomes impossible.
- **Assuming connectors capture permissions.** Test ACL and field-level mapping explicitly.
- **Over-coupling parsers and ontology versions.** Version them independently so re-projections are possible.
- **No backfill plan.** Historical reprocessing is needed after definition changes.

## Exercises with expected outcomes

1. Define an evidence contract for one Northstar source with six mandatory fields. **Expected:** includes source system, source key, version/snapshot, observation time, coordinates, and ACL/policy reference.
2. Simulate a CDC update and a delete. **Expected:** update creates a new version/timestamp; delete removes or tombstones the active entity.
3. Compare a batch snapshot and an event stream for invoice updates. **Expected:** list staleness, duplicate handling, ordering, and backfill trade-offs.

## Summary

Ingestion is a first-class context governance boundary. Batch, CDC, event, API, and document ingestion have different freshness and failure characteristics. Evidence preservation requires source identity, version, coordinates, timestamps, permissions, and lineage. Incremental refresh, schema drift, deletes, and stale-cache behavior must be tested before agents rely on the pipeline.

## References

- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md` and synthetic source fixtures.
- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, https://www.w3.org/TR/rdf11-concepts/.
