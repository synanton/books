# Neo4j Context Engine and Graph-Based Context

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain why graph-first context is useful for multi-hop and explainable enterprise questions;
- describe Neo4j Context Engine concepts and how they relate to a Neo4j graph platform;
- distinguish extracted/inferred relationships from human-approved knowledge;
- run a newbie-oriented graph query and explainability exercise.

Prerequisites are Chapters 1–5 and basic graph concepts; no prior Cypher knowledge is required, though examples use simple Cypher-like patterns.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | Neo4j Context Engine and Neo4j graph database platform (Neo4j) |
| Category | Graph database, graph-based context engine/retrieval |
| Target users | Knowledge graph engineers, solution architects, AI/agent engineers, data engineers |
| Primary use cases | Modeling explicit relationships, multi-hop retrieval, entity-centric agents, explainable graph paths, graph memory |
| Deployment | Managed cloud (Aura), self-managed, or hybrid; feature availability depends on offering |
| Maturity | Neo4j graph database is mature; Context Engine capabilities are newer and must be verified as GA, preview, or experimental in current docs |
| Official links | Neo4j: https://neo4j.com/ ; Docs: https://neo4j.com/docs/ ; Context Engine/GenAI docs via Neo4j documentation |
| Checked | 2026-12-21; revalidate before publication |

**Newbie translation:** a graph database stores entities as nodes and relationships as edges, so you can follow paths like Customer → Account → Invoice → Payment. Neo4j Context Engine packages this capability for agents: connect sources, model entities and relationships, retrieve relevant graph context, and return paths that explain why an answer was produced.

## The problem it solves

Many enterprise questions are relationship questions: "Which customers share a contract through a parent organization?", "Which orders are affected by a supplier issue two hops away?", "What is the shortest path between an invoice and a support ticket?" SQL and vector search can answer pieces, but multi-hop traversal and path explanation are natural in a graph. Neo4j Context Engine aims to make graph-native context accessible to agents without every team building retrieval and ontology plumbing from scratch.

It complements warehouses and vector search. It does not replace source-of-truth systems or automatically make extracted relationships correct; identity resolution and curation remain critical.

## Conceptual model

![Figure 12.1 — Neo4j graph context, multi-hop retrieval, and explainability](../../shared/diagrams/build/v3-neo4j-graph-context.svg)

*Figure 12.1. Graph entities, relationships, and explainable evidence paths, laid out vertically for narrow e-reader and EPUB screens. Source: `shared/diagrams/v3-neo4j-graph-context.dot`.*

| Concept | Newbie explanation |
|---|---|
| Node / vertex | An entity such as an Account, Product, or Policy |
| Relationship / edge | A typed, directed connection with properties, e.g., `BILLED_TO` |
| Label | Node category, e.g., `Account` |
| Property | Attribute stored on a node or edge |
| Graph pattern / traversal | A query following multiple relationships |
| Context retrieval | Selecting relevant subgraph(s) for a question |
| Approved vs inferred | Human-curated relationships versus machine-extracted/derived ones |
| Graph memory | Persisted context from interactions or agent state (verify product support) |

Verbs: ingest, resolve, connect, traverse, retrieve, explain, approve, update. Identity may integrate with Neo4j security features and application-level policies; provenance should be stored as properties or linked evidence nodes. The graph itself does not guarantee that an edge is true — approvals and evidence do.

## Architecture and components

- **Control plane:** schema/constraints, indexes, identity/permission configuration, curation workflows, and context engine configuration.
- **Data plane:** graph storage, Cypher traversal, vector/full-text indexes, context retrieval APIs, and agent tools.
- **Ingestion:** connectors or custom pipelines from relational databases, documents, SaaS, and streams; LLM-assisted graph extraction where supported.
- **Interfaces:** Cypher/Bolt, HTTP APIs, GraphQL/Bloom/Apps, SDKs, MCP tools if documented.
- **Dependencies:** Neo4j deployment (Aura/self-managed), source connectors, embedding model/services if using vector indexes, identity integration, and licensing.

Graph-first design works best when relationships are central. If most questions are simple aggregations over one warehouse table, a semantic layer is often simpler; if questions span multiple systems and paths, a graph adds significant value.

## Feature walkthrough

A documented evaluation sequence (verify current product labels):

1. Choose a synthetic schema: Account, Invoice, Contract, SupportTicket, and relationships `HAS_INVOICE`, `UNDER_CONTRACT`, `HAS_TICKET`.
2. Load Northstar synthetic data through the documented connector or Cypher import.
3. Add uniqueness constraints for canonical IDs and indexes for frequently retrieved properties.
4. Mark source-derived relationships with provenance properties (`source`, `observed_at`, `confidence`) and separate `APPROVED` vs `INFERRED` types or properties.
5. Create a retrieval query or Context Engine tool: given an account ID, return overdue invoices and related tickets with path evidence.
6. Ask an agent a multi-hop question; inspect nodes, edges, and provenance in the returned context.
7. Approve one inferred relationship and reject another; verify only approved edges appear in a trusted retrieval path.
8. Test row/entity-level permission filtering for two roles.

## Quick start: first useful result

**Status:** Documented walkthrough; not independently executed for this draft. Neo4j Aura free tier or local Neo4j Community may be used if available; verify licensing and product prerequisites. No paid subscription is required for the local graph exercise in the companion example.

**Prerequisites:** a Neo4j instance (Aura or local), synthetic Northstar data, and optionally an agent/MCP client. Never load production data for a first trial.

1. Start a local Neo4j or Aura sandbox following official docs; create a synthetic database.
2. Run the documented import for a small CSV or use simple Cypher statements from the official tutorial. Keep the dataset to ~20 nodes.
3. Create constraints for account and invoice IDs.
4. Load two tiers: approved relationships and an inferred relationship with `status: "proposed"`.
5. Run a traversal from an account to overdue invoices and tickets; verify the path and properties.
6. Ask whether the proposed edge appears in trusted retrieval; it should not until approved.
7. Connect a Context Engine/agent tool if available and inspect returned evidence.
8. **Cleanup:** stop/destroy the sandbox instance, remove synthetic data, delete API credentials, and delete any created indexes/embeddings.

**Expected result:** the multi-hop path is returned with nodes, edges, and provenance; proposed edges are excluded from trusted answers. A newbie should be able to point at each edge and say where it came from and whether it was approved.

## Worked use case

A Support Agent asks: *"Which accounts have overdue invoices and an open ticket mentioning a shipment delay?"* Neo4j traverses Account → Invoice (overdue) and Account → SupportTicket (open) → Shipment (delayed). Each edge carries source evidence. One relationship linking the ticket to a shipment was LLM-inferred with low confidence and is `proposed`; the trusted path excludes it, returning only the approved ticket-account link and indicating that the shipment link needs review. The agent explains what it knows and what remains uncertain.

**Newbie lesson:** graphs are excellent at path explanation, but the quality of an answer depends on edge provenance and approval status. Always model both the relationship and your confidence in it.

## Newcomer deep dive

Neo4j is a property-graph database and Neo4j Context Engine is the newer agent/context layer built around that graph. Keep the two in mind separately: database maturity is high; context-engine features and packaging must be verified as GA or preview.

| Element | What it means in Neo4j | Northstar example | Practical check |
|---|---|---|---|
| Node and label | Entity with one or more labels | `(:Account {account_id:"A-200"})` | Uniqueness constraint on canonical ID |
| Relationship and type | Typed, directed edge with properties | `(:Invoice)-[:BILLED_TO]->(:Account)` | Direction, cardinality in app checks, relationship indexes |
| Property | Attribute on node or relationship | `invoice.status`, `edge.source`, `edge.confidence` | Required properties, data types, indexes for frequent lookups |
| Constraint / index | Uniqueness, existence, range/full-text/vector indexes | Unique `account_id`, vector index on policy chunks | Create before load; test query plans and latency |
| Cypher query | Pattern-matching traversal | Multi-hop path from ticket to invoice | Bound depth and result size; do not return unbounded graphs |
| Context Engine retrieval | Connector/retrieval layer for agent context | Return relevant subgraph plus evidence | Verify connector support, ranking, packaging, and tool interface |
| Approved vs proposed edge | Governance status of an extracted/inferred relationship | `E-7 status:"proposed"` excluded from trusted answers | Filter by status before retrieval and show exclusion reason |
| Graph memory | Persisted interaction or agent context (where supported) | Prior investigation notes for an account | Verify feature status, retention, privacy, and deletion |
| MCP / API / SDK | Agent and application access | MCP tool returning subgraph + provenance | Test least privilege and user-specific filtering |

### Illustrative Cypher query

The following query is illustrative of the graph shape used by the Northstar labs; verify syntax and labels against your own schema before running it. It returns approved paths from a ticket to open invoices through its account and excludes proposed edges.

```cypher
MATCH (t:SupportTicket {ticket_id: $ticketId})-[c:CONCERNS]->(a:Account)
      <-[b:BILLED_TO]-(i:Invoice {status: 'OPEN'})
WHERE c.status = 'approved' AND b.status = 'approved'
RETURN t.ticket_id AS ticket,
       a.account_id AS account,
       i.invoice_id AS invoice,
       c.source AS relationship_source,
       b.source AS invoice_source
```

For a newbie, notice three things in the query: it traverses **two relationship types**, it **filters approval status inside the query**, and it returns **evidence fields** (`source`) alongside the facts. A graph query that returns only node names is a visualization, not explainable context.

### Modeling inferred relationships safely

LLM-assisted graph extraction is useful but risky. Use a two-layer pattern:

1. **Proposed layer:** store extracted edges with `status: "proposed"`, confidence, extraction model/version, source evidence, and timestamp. They may be inspected by stewards and used for review queues.
2. **Approved layer:** only approved edges participate in trusted retrieval. Approval records reviewer, date, and rationale; revoking approval removes the edge from future answers while preserving audit history.

Also think about edge properties for temporal validity (`valid_from`, `valid_to`), source identity, and access classification. For permission-sensitive graphs, remember that the **existence of a path** can leak information even if node properties are hidden. Apply authorization before traversal where possible and test denial on counts, paths, and error messages.

### Development, deployment, and licensing

- **Aura versus self-managed:** Neo4j Aura is a managed cloud offering; self-managed/community deployments give control but require operations, backup, monitoring, upgrading, and security. Verify current offering names and regions.
- **Licensing:** Neo4j has community and commercial licensing editions with different features and support; confirm the specific license for your deployment and any Context Engine component rather than assuming a single license covers all.
- **Cost signals:** instance size/memory (graphs are memory-sensitive for traversal), storage, backups, vector index resources, model/embedding calls if used, and operations staffing.
- **Roles:** graph data engineer, ontology/knowledge engineer, domain steward, security reviewer, and AI/agent engineer.
- **Operational tasks:** graph load/refresh, constraint checks, duplicate-node monitoring, proposed-edge review, index maintenance, query latency monitoring, and export tests.

### How it compares

- **Versus RDF/OWL stores (Jena, RDF4J, GraphDB, Stardog):** RDF/OWL offers standards-based semantics, SPARQL, and sometimes reasoning; property graphs are often more approachable for application developers and edge-centric traversal. Choose based on standards/portability requirements, reasoning needs, and team skills. Bridging is possible but lossy unless mapped deliberately.
- **Versus vector databases/RAG:** vector search finds semantically similar chunks; Neo4j adds explicit relationships, multi-hop paths, and path evidence. Many systems combine both (vector index for candidate discovery, graph traversal for relationships).
- **Versus Palantir Foundry Ontology:** Foundry integrates objects, links, actions, security, and AIP at platform scale; Neo4j is more composable and developer-oriented, leaving action/approval workflows to you or an adjacent service.

### Newcomer first-week path

Day 1: install/start a local or Aura sandbox and load 10–20 synthetic nodes. Day 2: create uniqueness constraints and indexes; run a one-hop query. Day 3: run a two-hop path query and inspect returned nodes/edges/properties. Day 4: add approved vs proposed edges, filter proposed edges, and simulate review. Day 5: add a vector or full-text index if needed, test a permission filter, export a subgraph, and record query latencies.

## Data trace: approved multi-hop path versus proposed edge

This trace uses the Northstar graph fixture. The figure earlier in this chapter is vertical for narrow screens so the same flow reads top-to-bottom.

### Input

Graph load (illustrative Cypher; labels/properties match the companion JSON sketch):

```cypher
CREATE (a200:AccountRecord {id: 'A-200', canonical_entity: 'ENT-600', status: 'approved'})
CREATE (ent600:Account {id: 'ENT-600', name: 'Blue Harbor Ltd', status: 'approved'})
CREATE (inv:Invoice {id: 'INV-1003', status: 'OPEN', amount: 7000.00})
CREATE (t:SupportTicket {id: 'T-1', status: 'OPEN', subject: 'Shipment delayed four days'})
CREATE (inv)-[:BILLED_TO {status: 'approved', source: 'invoices.csv'}]->(a200)
CREATE (a200)-[:CANONICAL_MEMBER {status: 'approved', source: 'identity.json'}]->(ent600)
CREATE (t)-[:CONCERNS {status: 'approved', source: 'tickets.csv'}]->(a200)
CREATE (t)-[:DISPUTED_INVOICE {status: 'proposed', confidence: 0.62, source: 'inferred-demo'}]->(inv)
```

Question: **"Which open invoices and accounts connect to ticket T-1?"** The caller is permitted to see approved links only.

### Intermediate

A trusted context query filters on `status = 'approved'` before returning paths; note the path is returned with edge provenance, and the proposed edge is excluded rather than silently hidden:

```cypher
MATCH (t:SupportTicket {id: 'T-1'})-[r:CONCERNS]->(a:AccountRecord)
      <-[b:BILLED_TO]-(i:Invoice)
WHERE r.status = 'approved' AND b.status = 'approved'
RETURN t.id AS ticket, a.id AS account_record, a.canonical_entity AS canonical_entity,
       i.id AS invoice, i.amount AS amount, i.status AS invoice_status,
       r.source AS r_source, b.source AS b_source
```

Reduced result:

```json
{
  "rows": [
    {
      "ticket": "T-1",
      "account_record": "A-200",
      "canonical_entity": "ENT-600",
      "invoice": "INV-1003",
      "amount": 7000.00,
      "invoice_status": "OPEN",
      "r_source": "tickets.csv",
      "b_source": "invoices.csv"
    }
  ],
  "paths": [
    {"from": "T-1", "via": "CONCERNS", "to": "A-200", "status": "approved", "source": "tickets.csv"},
    {"from": "INV-1003", "via": "BILLED_TO", "to": "A-200", "status": "approved", "source": "invoices.csv"},
    {"from": "A-200", "via": "CANONICAL_MEMBER", "to": "ENT-600", "status": "approved", "source": "identity.json"}
  ],
  "excluded_proposed": [
    {"from": "T-1", "via": "DISPUTED_INVOICE", "to": "INV-1003", "status": "proposed", "confidence": 0.62, "reason": "pending human review"}
  ]
}
```

If a vector or keyword index is also used, its intermediate match record should carry the same IDs and scores rather than becoming a second truth store:

```json
{
  "index": "doc_northstar_384",
  "matches": [
    {"chunk_id": "chunk-policy-credit-03", "score": 0.87, "source": "data/policy_credit.txt", "text": "A support agent may propose a goodwill credit up to USD 100 ..."},
    {"chunk_id": "chunk-policy-credit-04", "score": 0.74, "source": "data/policy_credit.txt", "text": "above USD 250 requires Finance Director approval"}
  ]
}
```

### Output

```text
Trusted graph answer (SupportAgent, approved edges only):
Ticket T-1 ("Shipment delayed four days", OPEN) concerns account record A-200, which is
the canonical record for ENT-600 (Blue Harbor Ltd). INV-1003 (USD 7,000.00, OPEN) is
billed to A-200. Evidence: tickets.csv row T-1; invoices.csv row INV-1003; identity.json.

Not included:
T-1 -> INV-1003 via DISPUTED_INVOICE is proposed (confidence 0.62) and must be reviewed
before retrieval can use it.
```

If the review queue approves `DISPUTED_INVOICE`, a new graph version adds it with reviewer and timestamp; future queries include it and audit history shows the change. If a caller lacks permission for the account, the path should be absent and the response should not reveal counts or edge existence. Test proposed-edge exclusion, approval transition and permission denial as separate acceptance cases.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Natural multi-hop traversal and path explanation | Requires graph modeling skills and Cypher for advanced use |
| Flexible property graph schema | Not a formal OWL reasoner; semantic constraints depend on design |
| Good fit for identity/relationship-centric agent context | Data freshness and duplicate entity resolution remain hard |
| Mature database ecosystem and tooling | Context Engine feature status/licensing must be verified |
| Vector + graph retrieval can complement each other | Operational cost and graph maintenance at scale |

**Best at:** relationship-rich domains, fraud/network analysis, supply chain, customer 360, and explainable multi-hop agent questions. **Poor fit:** pure metric reporting where a semantic layer is simpler, or teams without graph skills expecting automatic ontology correctness.

## Limitations and risks

- **Maturity:** Context Engine-specific features may be preview/early; distinguish database maturity from product-layer maturity.
- **Inference risk:** LLM-extracted edges can be wrong or duplicate; require evidence and review.
- **Identity:** row/entity-level security may need application-level enforcement; test thoroughly.
- **Semantic depth:** property graphs are flexible but not equivalent to RDF/OWL reasoning; map carefully if formal semantics are required.
- **Scale/cost:** large traversals and embeddings can be expensive; limit path depth and result size.
- **Lock-in:** Cypher and graph-specific modeling are relatively portable conceptually but not lossless to other platforms.

## Interoperability

- **Export:** CSV/JSON, Cypher dump, Neo4j APIs; RDF import/export through tooling may be possible but lossy for property graph specifics.
- **Standards:** Cypher, openCypher, Bolt, JSON; RDF/SPARQL not native though bridges exist.
- **Portability test:** export a subgraph of Northstar entities/links to JSON, compare with the companion graph fixture, and record lost provenance/constraints.
- **Agent portability:** retrieval API/tool schema may be reusable; graph query details and ranking are product-specific.

## When to choose it

**Best fit:** enterprises whose questions depend on relationships, paths, and explainability, and who can invest in identity resolution and graph curation.

**Poor fit:** metric-only analytics, strict RDF/OWL reasoning requirements without bridge tooling, or low-skill teams needing a fully managed turnkey ontology.

**Procurement questions:** Which Context Engine features are GA? How are inferred edges governed? How is identity enforced? What connectors exist? What is the export path? What are licensing and scale limits?

**Acceptance checklist:** load two-hop synthetic graph; return path with provenance; exclude proposed edge; test two identities; export subgraph; measure query latency.

## Practical verification and review

Create one correct edge, one wrong edge, and one inferred edge. Ask a multi-hop question and verify the system returns only approved correct edges, explains the excluded inferred edge, and never silently uses the wrong edge. This test distinguishes an explainable graph context system from a graph-shaped vector store.

## Common mistakes and trade-offs

- **Loading everything as nodes without a model.** Design entity types and relationship semantics first.
- **Treating graph edges as truth.** Store provenance and approval state.
- **Ignoring entity resolution.** Duplicate nodes destroy path quality.
- **Unbounded traversals.** Limit depth, fan-out, and result size for latency/cost.
- **Skipping permission tests.** Graph paths can reveal relationships that leak restricted information.

## Exercises with expected outcomes

1. Model Northstar Account, Invoice, Ticket, and two relationships. **Expected:** a multi-hop query returns a path with typed edges.
2. Add a proposed edge with low confidence and a trusted retrieval query. **Expected:** trusted query excludes it and explains exclusion.
3. Export your subgraph and compare to the Northstar fixture. **Expected:** entities and links map; approval state and query semantics require explicit mapping.

## Summary

Neo4j Context Engine builds on a mature graph database to provide graph-first context for agents: entities, typed relationships, multi-hop retrieval, and explainable paths. It is strong for relationship-rich and path-centric questions, but correctness depends on identity resolution, edge provenance, curation, and permission design. Newcomers should start with a small graph and a path test that proves both inclusion of approved edges and exclusion of proposed ones.

## References

- **[PROD-NEO4J-CONTEXT]** Neo4j, *Neo4j documentation and product portal*, https://neo4j.com/docs/ and https://neo4j.com/.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, https://www.w3.org/TR/rdf11-concepts/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.
