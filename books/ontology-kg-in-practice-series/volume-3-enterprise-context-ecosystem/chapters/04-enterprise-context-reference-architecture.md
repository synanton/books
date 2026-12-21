# The Enterprise Context Reference Architecture

## Learning objectives and prerequisites

After this chapter, you should be able to:

- describe the functional layers of an enterprise context architecture;
- separate control-plane governance from data-plane serving;
- explain deployment variants: warehouse-centric, graph-centric, cloud-managed, and composable;
- identify interfaces, failure domains, and evidence requirements at each boundary.

Prerequisites are Chapters 1–3. The architecture here is an engineering reference, not a vendor product or a mandatory standard.

## A reference architecture, not a product diagram

The purpose of a reference architecture is to make responsibilities and interfaces visible before a vendor is chosen. It answers: where does source evidence enter, where are definitions approved, where are entities and links materialized, how does a caller's identity reach retrieval, how are actions authorized, and how is the result evaluated?

![Figure 4.1 — Enterprise context reference architecture](../../shared/diagrams/build/v3-reference-architecture.svg)

*Figure 4.1. Source evidence, semantic models, ontology, graph projections, retrieval, agent tools, governance, and evaluation are connected by explicit interfaces. Source: `shared/diagrams/v3-reference-architecture.dot`.*

## Layers and responsibilities

### 1. Sources and acquisition

Enterprise systems include warehouses, operational databases, SaaS applications, collaboration tools, document repositories, and event streams. Acquisition must preserve source identity, timestamps, schema versions, and permissions. Batch extracts, change data capture, webhooks, and document ingestion are different mechanisms with different freshness and failure behavior.

### 2. Evidence and canonical records

Before semantic modeling, keep evidence that can be audited later: immutable raw snapshots, canonical text, offsets, source keys, extraction metadata, and lineage. This layer answers "what did the source actually say, and when?" It prevents a semantic definition or inferred relation from becoming unattributable.

### 3. Semantic models

Semantic models define metrics, dimensions, entities, joins, and validated query patterns. In warehouse-centric deployments, this layer may be built with dbt, native semantic views, or catalog business definitions. The critical contract is that approved definitions are versioned and queryable by name.

### 4. Ontology and constraints

The ontology layer defines types, properties, relationships, identifiers, cardinality, and rules. Depending on deployment, this may be a formal RDF/OWL ontology, a property-graph schema, object types in a platform, or a combination. Constraints such as SHACL shapes or platform validations protect consistency.

### 5. Identity and graph projection

This layer resolves duplicate entities across systems, creates canonical IDs, and projects curated entities and links into a graph or search index. It should record derivation provenance: which source keys, mappings, rules, and versions produced a link. Projection is not source of truth.

### 6. Retrieval and context serving

Retrieval combines structured query (SQL, SPARQL, Cypher, platform APIs), graph traversal, keyword search, and vector search. It applies caller identity, policy filters, freshness requirements, ranking, and context packaging. The output should carry evidence: source identifiers, version, timestamp, and confidence where applicable.

### 7. Agent interfaces and tools

Agents consume context through APIs, SDKs, MCP tools/resources, or managed agent runtimes. Tool definitions should be declarative, typed, and least-privileged. The agent layer should not bypass retrieval and policy by querying raw sources directly unless explicitly governed.

### 8. Actions and audit

Write actions need their own boundary: typed action definitions, preconditions, authorization, approval workflows, idempotency, transactions or compensation, and audit events. In a separate layer from read retrieval, this boundary can be tested independently.

### 9. Evaluation and operations

Evaluation measures semantic accuracy, retrieval quality, evidence coverage, permission leakage, freshness, action safety, latency, and cost. Operations include monitoring connectors, detecting drift, re-running validation, and handling incidents and rollback.

## Control plane versus data plane

A useful split borrowed from infrastructure engineering is **control plane** versus **data plane**.

- **Control plane:** definitions, ownership, review, approval, versioning, policy configuration, connector setup, and publishing. Changes are deliberate and auditable.
- **Data plane:** ingestion runs, query serving, retrieval, graph traversal, tool calls, and action execution. Traffic is high-volume and must enforce the control-plane decisions.

![Figure 4.2 — Control plane and data plane responsibilities](../../shared/diagrams/build/v3-control-vs-data-plane.svg)

*Figure 4.2. Control-plane approvals configure what the data plane may serve; data-plane enforcement must use the caller's identity and current policy. Source: `shared/diagrams/v3-control-vs-data-plane.dot`.*

A common failure is a control plane that stores definitions but a data plane that ignores them — for example, a catalog that labels a table "certified" while an agent queries raw tables directly. Another failure is a data plane that works in a demo tenant but has no way to propagate policy updates or revocations.

## Deployment variants

### Warehouse-centric

The warehouse or lakehouse owns data and often semantic definitions; a catalog or governance layer adds context; a context or ontology feature exposes business objects to agents; retrieval uses SQL or MCP tools against governed models. This variant minimizes data movement but ties context to the analytics platform.

### Graph-centric

Entity and relationship data are modeled in a graph database with ontology constraints or a graph context engine. Multi-hop questions and explainable paths are strong. The risk is graph freshness, identity resolution quality, and duplicating analytical metrics.

### Cloud-managed context services

A cloud provider manages connectors, context graphs, authorization integration, and retrieval. Time-to-value is high for organisations already in that cloud. Risks include region availability, product maturity, lock-in, and the boundary between managed context and your source-of-truth governance.

### Composable

Open-source or best-of-breed components — graph store, semantic layer, catalog, ingestion framework, policy engine, retrieval service — are assembled by the enterprise. Maximum control and portability, but the hidden cost is integration, operations, upgrades, and security testing across components.

A real enterprise may combine variants: warehouse semantic models plus a graph projection plus a cloud context service. The reference architecture should record which system is authoritative for each definition and identity.

## Interfaces and contracts

Document interfaces explicitly. A minimum interface inventory includes:

| Interface | Direction | Contract questions |
|---|---|---|
| Source connector | Source to evidence | Snapshot or CDC? Timestamps? Source permissions? Failure/retry? |
| Evidence store | Evidence to semantic/graph builders | Immutable IDs, offsets, version pins, access control? |
| Semantic API | Agent to semantic layer | Query interface, metric version, row/column policy? |
| Ontology/graph API | Agent to graph | Query language, identity filter, path evidence, limits? |
| Catalog API | Steward to assets | Ownership, certification, draft/publish, audit? |
| Agent tool interface | Agent runtime to tools | MCP/OpenAPI schema, auth, scopes, idempotency? |
| Action service | Agent to business system | Preconditions, approval, audit, compensation? |
| Evaluation service | Test harness to system | Golden set, expected evidence, leakage and action tests? |

## Failure domains

Design for partial failure:

- an ingestion connector stalls and context becomes stale;
- a semantic model version publishes a wrong metric;
- entity resolution merges two customers incorrectly;
- a policy change revokes access but caches still serve old results;
- an action succeeds in one system and fails in another;
- a cloud region or model provider is unavailable.

Each risk needs an operational control: freshness indicators, version rollback, re-linking with review, cache invalidation on policy change, outbox/idempotency patterns, and degraded-mode answers that disclose missing context.

## Data trace: one request through the reference architecture

This trace shows the input, intermediate payloads and final output for a read-only request executed by the reference architecture. The scenario uses synthetic Northstar data and the companion example's roles.

### Input

```json
{
  "request_id": "req-7f3a",
  "caller": {"principal": "user-1042", "role": "FinanceAnalyst", "tenant": "northstar"},
  "question": "What is recognized revenue for EMEA, and which accounts have overdue invoices?",
  "as_of": "2026-12-21",
  "purpose": "quarterly-finance-review"
}
```

### Intermediate

**Stage 1 — Evidence and catalog references** (ingestion/evidence layer):

```json
{
  "sources": [
    {"asset": "raw.invoices", "snapshot": "2026-12-21T06:00Z", "permission_tag": "finance"},
    {"asset": "raw.accounts", "snapshot": "2026-12-21T06:00Z", "permission_tag": "master-data"}
  ],
  "freshness": {"oldest_source": "2026-12-21T06:00Z", "stale": false}
}
```

**Stage 2 — Semantic and identity resolution** (semantic/ontology/identity layers):

```json
{
  "semantic": {
    "metric": "recognized_revenue",
    "definition_version": "1.0.0",
    "value": 15000.00,
    "evidence": ["INV-1001", "INV-1002"]
  },
  "overdue": {
    "metric": "overdue_balance",
    "value": 7000.00,
    "evidence": ["INV-1003"]
  },
  "identity": [
    {"source": "crm", "source_key": "C-1042", "canonical_entity": "ENT-500", "match": "deterministic"},
    {"source": "support", "source_key": "S-77", "canonical_entity": null, "match": "needs_review", "score": 0.62}
  ]
}
```

**Stage 3 — Policy decision and authorized graph context** (retrieval/security):

```json
{
  "caller_scope": {"roles": ["FinanceAnalyst"], "regions": ["EMEA"]},
  "policy_decision": {"allowed": true, "applied_filters": ["region = EMEA", "deny field tickets.subject"]},
  "graph_paths": [
    {"from": "T-1", "edge": "concerns", "to": "A-200", "status": "approved"},
    {"from": "INV-1003", "edge": "billed_to", "to": "A-200", "status": "approved"}
  ],
  "excluded": [{"edge": "T-1 disputed_invoice INV-1003", "reason": "proposed, not approved"}]
}
```

**Stage 4 — Context envelope** (agent interface contract):

```json
{
  "request_id": "req-7f3a",
  "facts": [
    {"name": "recognized_revenue", "value": 15000.00, "owner": "Finance", "definition": "posted invoice amount excluding tax"},
    {"name": "overdue_balance", "value": 7000.00, "owner": "Finance", "definition": "open invoice amount due before as-of"}
  ],
  "entities": [{"id": "ENT-600", "display": "Blue Harbor Ltd", "aliases": ["C-2001", "000777"]}],
  "evidence": ["INV-1001", "INV-1002", "INV-1003"],
  "freshness": {"as_of": "2026-12-21", "source_snapshot": "2026-12-21T06:00Z"},
  "policy": {"allowed": true, "redactions": ["tickets.subject"]},
  "excluded_proposed": ["E-7"]
}
```

### Output

```text
As of 2026-12-21, Finance-defined recognized revenue for EMEA is USD 15,000.00
(INV-1001 USD 10,000.00 and INV-1002 USD 5,000.00; tax excluded).

EMEA overdue balance is USD 7,000.00 for account A-200 (INV-1003, due 2026-09-15).
Approved path: T-1 concerns A-200; INV-1003 billed_to A-200.
A proposed disputed-invoice link is excluded pending review.
Caller: FinanceAnalyst (EMEA only). Source snapshot: 2026-12-21T06:00Z.
```

**Negative comparison — unauthorized caller.** If `SupportAgent` calls for account `A-100`, the same architecture proceeds through identity and graph resolution but the policy stage redacts restricted commercial fields before content reaches the model:

```json
{
  "policy_decision": {"allowed": true, "redactions": ["account.credit_limit", "account.contract_value"]},
  "account": {
    "account_id": "A-100",
    "name": "Northwind GmbH",
    "canonical_entity": "ENT-500",
    "region": "EMEA",
    "segment": "Enterprise",
    "owner": "Ana Silva"
  }
}
```

If a role requests an out-of-scope account such as `A-300` (APAC) for `FinanceAnalyst` (EMEA), retrieval returns a policy denial with no account fields rather than a partial record. The audit event records caller, request, decision and evidence IDs, not restricted content.

## Practical verification and review

Draw your current or proposed architecture on the reference diagram. Mark every arrow with:

1. the system that owns it;
2. whether it is control plane or data plane;
3. what identity it carries;
4. what evidence it preserves;
5. what happens when it fails.

Expected outcome: at least one previously invisible dependency or missing ownership becomes explicit. If two adjacent boxes are owned by different teams and there is no contract, that interface is a likely future incident.

## Common mistakes and trade-offs

- **Treating the graph as source of truth.** Projections can be rebuilt; source-of-truth decisions should be explicit.
- **Skipping the evidence layer.** Without it, explanations degrade to "the model said so."
- **Centralizing retrieval before permissions.** A shared retrieval service without identity propagation leaks data.
- **One giant control plane.** Governance should be federated by domain with consistent contracts.
- **Assuming cloud-region availability.** Managed context services vary by region and edition.

## Exercises with expected outcomes

1. Place the Northstar warehouse, dbt project, ontology, document wiki, collaboration workspace, and graph on the reference architecture. **Expected:** each artifact maps to a layer and names its owner.
2. Choose two deployment variants for Northstar and list one advantage and one risk for each. **Expected:** warehouse-centric reduces movement but locks context to the platform; graph-centric improves paths but adds freshness and identity work.
3. Define the identity and evidence fields that must cross the retrieval-to-agent interface. **Expected:** caller identity, policy context, source IDs, version, as-of time, and evidence references.

## Summary

The reference architecture separates source evidence, semantic models, ontology, identity, graph projection, retrieval, agent tools, actions, and evaluation, with a control plane governing a data plane. Warehouse-centric, graph-centric, cloud-managed, and composable deployments trade time-to-value, control, portability, and operational burden. Naming responsibilities and interfaces before choosing a product prevents vendor boundaries from becoming architecture boundaries.

## References

- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[STD-OPENAPI]** OpenAPI Specification, https://spec.openapis.org/oas/latest.html.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.
