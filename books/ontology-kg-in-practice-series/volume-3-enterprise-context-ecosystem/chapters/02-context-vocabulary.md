# The Vocabulary: Context, Semantics, Ontology, Graph, Catalog, and RAG

## Learning objectives and prerequisites

After this chapter, you should be able to:

- define the core terms used by enterprise context products without collapsing them into one another;
- explain the difference between data, metadata, semantics, ontology, taxonomy, and knowledge graph;
- distinguish a semantic layer, a metadata catalog, a context engine, and a RAG system;
- use a layered model to classify a product's primary abstraction and its limitations.

This chapter supplies vocabulary for the rest of the volume. It intentionally avoids deep RDF/OWL tutorial material already covered in Volume I.

## Why vocabulary matters

Vendors use words such as *ontology*, *context*, *semantic layer*, and *knowledge graph* differently. One product's "ontology" is a set of business object types with actions; another's is a formal OWL class hierarchy; another's is a typed page in a catalog. If a team compares these products using the vendor's own label, it will compare incomparable things.

The practical rule is: **keep the vendor's term as its local name, then map it to a shared capability.** For example, "Typed Page in Databricks" might map to a governed knowledge asset backed by an ontology concept; "Business Ontology in Snowflake" might map to curated semantic definitions for analytics; "Object Type in Foundry" might map to an operational entity with links and actions. The shared map comes first; the product vocabulary second.

![Figure 2.1 — The enterprise context vocabulary map](../../shared/diagrams/build/v3-context-vocabulary-map.svg)

*Figure 2.1. Related terms overlap but are not interchangeable. Source: `shared/diagrams/v3-context-vocabulary-map.dot`.*

## Working definitions

| Term | Working definition | Typical question it answers |
|---|---|---|
| Data | Recorded values in tables, documents, events, or logs. | What happened or what is stored? |
| Metadata | Data about data: schema, ownership, tags, lineage, quality. | Who owns this, where did it come from, what does it contain? |
| Catalog | Searchable inventory of data and metadata assets with governance. | What assets exist and may I use them? |
| Semantic model | Explicit definitions of business metrics, dimensions, entities, and relationships for a workload. | What does revenue mean and which tables implement it? |
| Semantic layer | Query and governance interface over semantic models. | Can I ask for revenue by region consistently? |
| Taxonomy | Controlled hierarchy of concepts, often with broader/narrower relations. | How are products or risks categorized? |
| Ontology | Explicit model of classes/types, properties, relationships, constraints, and sometimes rules. | What kinds of things exist and how may they relate? |
| Knowledge graph | Instances of entities and relationships, usually with provenance, stored as a graph. | Who is connected to whom and through what path? |
| Context | The subset of knowledge, definitions, state, and evidence needed for a specific reasoning or action. | What must this agent know right now to act safely? |
| Context engine | System that ingests, models, retrieves, ranks, and serves context to agents under policy. | Which context should be given to this agent for this request? |
| RAG | Pattern that retrieves external material and augments a model prompt. | Which passages should inform this answer? |
| Operational ontology | Ontology plus actions, functions, policies, and state transitions over live business objects. | What may this agent change, under which rules? |

## What each term is not

A beginner-friendly checklist helps expose category confusion:

- **A catalog is not an ontology.** A catalog knows that a table exists and who owns it; it does not necessarily define what a customer is or how a contract relates to an invoice.
- **A semantic layer is not a full ontology.** A semantic layer defines metrics and dimensions for analytical queries; it usually does not model arbitrary entities, constraints, or governed actions.
- **A knowledge graph is not automatically an ontology.** A graph can contain data without a rigorous schema; an ontology can exist without any instances.
- **RAG is not a context architecture.** RAG is one retrieval-to-prompt pattern; it does not decide identity, authority, versioning, or action safety.
- **An ontology is not a database.** It is a model of meaning and constraints; products store or implement it in different ways.
- **MCP is not semantic portability.** MCP standardizes tool and resource exchange for clients; it does not guarantee that two systems interpret a concept or identifier the same way.

![Figure 2.2 — Semantic layer, ontology, graph, catalog, and RAG compared](../../shared/diagrams/build/v3-layer-comparison.svg)

*Figure 2.2. Each layer emphasizes a different property of context. Mature architectures combine them rather than choosing one. Source: `shared/diagrams/v3-layer-comparison.dot`.*

## A layered model for newcomers

Think of enterprise context as six cooperating layers:

1. **Source layer:** databases, warehouses, SaaS applications, documents, and events.
2. **Evidence layer:** immutable source snapshots, lineage, timestamps, and extraction coordinates.
3. **Semantic layer:** metric definitions, dimensions, joins, validated queries, and business terminology.
4. **Ontology layer:** concepts, types, relationships, constraints, identifiers, and rules.
5. **Graph and retrieval layer:** materialized entities, links, indexes, embeddings, and multi-hop queries.
6. **Agent and action layer:** tools, prompts, authorization, approvals, and audited writes.

A product may implement one layer deeply (for example, a metrics semantic layer) and integrate with others through APIs. A product may also span several layers (for example, an operational ontology platform with an object graph and actions). Neither pattern is inherently better; the enterprise must know which layer is owned, which is delegated, and which is still missing.

## Concrete Northstar example

Consider the question: *"Show revenue for active enterprise customers in EMEA."* Unpacking it reveals several kinds of context:

- **Data:** invoice and order rows in the warehouse.
- **Semantic model:** revenue is recognized invoice amount excluding tax; EMEA is a region dimension; enterprise is a customer segment.
- **Taxonomy or ontology:** "active" and "enterprise" are defined business concepts with owners and effective dates.
- **Catalog:** the finance table is certified and owned by Finance Data; the CRM opportunity table is owned by Sales Operations.
- **Graph:** an account links to contracts, invoices, support tickets, and parent organizations.
- **RAG:** a policy memo explains a temporary revenue exception for Q4.
- **Identity and policy:** a Sales Representative may see their accounts but not all EMEA contract terms.
- **Action model:** changing a customer's segment is a governed write, not an answer.

A single product might answer part of this question, but a safe end-to-end answer requires clear responsibility across layers.

## How to classify a product in one minute

Ask five questions when reading any product chapter:

1. **Primary abstraction:** is the product centered on tables, metrics, catalog assets, entities, graph relationships, documents, or actions?
2. **Authority:** where do definitions come from, and who approves changes?
3. **Identity:** how does it resolve duplicates and permission propagation?
4. **Interface:** does it expose SQL, SPARQL, Cypher, REST, GraphQL, SDKs, or MCP tools?
5. **Exit path:** what can be exported, and what semantics are lost?

Record the answers even when the product is unfamiliar. This keeps the comparison grounded in capabilities rather than names.

## Data trace: the same fact through each context layer

Consider the question: **"Is account A-200 an active customer?"** on `as_of = 2026-12-21`. The answer depends on which vocabulary layer owns "active".

### Input

Source facts for `A-200`:

```csv
# accounts.csv
account_id,name,canonical_entity,region,segment,owner,credit_limit,contract_value
A-200,Blue Harbor Ltd,ENT-600,EMEA,Midmarket,Ben Cohen,20000,90000
# invoices.csv
invoice_id,account_id,amount,tax,status,posted_date,due_date
INV-1003,A-200,7000.00,1330.00,OPEN,2026-08-15,2026-09-15
# orders.csv
order_id,account_id,amount,status,order_date
O-2,A-200,6000,OPEN,2026-10-05
```

### Intermediate

Each layer contributes a different intermediate object; none alone defines "active" across the enterprise.

**1. Metadata and catalog record** — asset identity, owner and lineage:

```json
{
  "asset": "northstar.finance.invoices",
  "owner": "Finance Data",
  "lineage": ["raw.invoices", "stg_invoices"],
  "tags": ["finance", "invoice"],
  "classification": "internal"
}
```

**2. Semantic metric definition** — one scoped rule and its owner:

```json
{
  "definition": "active_customer_finance",
  "owner": "Finance",
  "rule": "exists posted invoice with posted_date in [2026-09-22, 2026-12-21]"
}
```

**3. Ontology type and relationship assertions** — what kind of thing A-200 is:

```turtle
@prefix ns: <https://example.org/northstar/> .
ns:A_200 a ns:Account ;
    ns:canonicalEntity "ENT-600" ;
    ns:region "EMEA" .
ns:INV_1003 a ns:Invoice ;
    ns:status "OPEN" ;
    ns:billedTo ns:A_200 .
```

**4. Taxonomy term** — controlled grouping for reports:

```json
{
  "term": "Midmarket",
  "scheme": "northstar-segment",
  "broader": "BusinessAccount",
  "owner": "Sales Operations"
}
```

**5. RAG chunk** — a policy passage with source coordinates:

```json
{
  "chunk_id": "doc-policy-2026-11#s3",
  "source": "data/policy_credit.txt",
  "text": "A finance analyst may review overdue invoices for accounts in their permitted region.",
  "effective_date": "2026-11-01"
}
```

**6. Entity-resolution candidate** — identity decision with confidence:

```json
{
  "source_system": "support",
  "source_key": "S-77",
  "possible_canonical_id": "ENT-600",
  "status": "needs_review",
  "score": 0.62
}
```

**7. Context envelope for the agent** — the combination relevant to the question:

```json
{
  "term": "active customer",
  "scope_required": true,
  "finance": {
    "owner": "Finance",
    "definition": "posted invoice in the last 90 days",
    "accounts": ["A-100", "A-300", "A-400"]
  },
  "sales": {
    "owner": "Sales",
    "definition": "open opportunity or order in the last 180 days",
    "accounts": ["A-100", "A-200"]
  },
  "conflict_policy": "statement of scope required; no unscoped default"
}
```

### Output

```text
Question: Is A-200 an active customer?
- Finance scope: no. A-200 has no posted invoice in the 90-day window (INV-1003 is OPEN).
- Sales scope: yes. A-200 has open order O-2 dated 2026-10-05 within 180 days.
- Required answer: state the scope. "A-200 is Sales-active but not Finance-active as of 2026-12-21."
```

This is why definitions such as catalog, semantic layer, ontology, graph and RAG are distinct. The catalog tells us an asset exists; the semantic layer owns one scoped rule; the ontology carries the typed entities and links; RAG supplies the policy wording; the context envelope decides what the agent may say.

## Practical verification and review

Take a product landing page and a documentation page for any context product. For each claim, write:

- the product term used by the vendor;
- the shared term from the table above;
- whether the claim is GA, preview, or announced;
- what evidence would be needed to confirm it in a trial.

Expected outcome: you can explain the product to a newcomer in three sentences — what it models, who approves it, and how an agent consumes it — without repeating vendor jargon as if it were a category definition.

## Common mistakes and trade-offs

- **Equating catalog and ontology.** This leads teams to expect relationship reasoning from a metadata catalog.
- **Calling every graph a knowledge graph.** A graph without identity, evidence, or schema may be a visualization, not knowledge.
- **Using RAG as the whole strategy.** RAG optimizes passage retrieval, not authority or permissions.
- **Assuming MCP makes context portable.** Standard tools help integration, but concept and identifier mappings remain the hard problem.
- **Over-formalizing a prototype.** A small taxonomy or validated metric model may deliver more value than a large ontology nobody reviews.

## Exercises with expected outcomes

1. Classify these products in one sentence each: a metadata catalog, a dbt semantic layer, an operational ontology platform, and a graph context engine. **Expected:** each sentence names the primary abstraction, authority mechanism, and agent interface, not just the product category.
2. Mark each statement true or false: "A knowledge graph always has an ontology"; "A catalog stores definitions of business metrics"; "MCP guarantees that two systems share the same meaning." **Expected:** false, not necessarily, false; each answer includes a distinction from the table.
3. For Northstar's "active enterprise customer," list which layers own the definition, the data evidence, and the identity resolution. **Expected:** semantic/ontology layer for definition, evidence/catalog layer for source support, graph or identity service for cross-system identity.

## Summary

Context is an umbrella concept; catalogs, semantic layers, ontologies, knowledge graphs, RAG, and operational ontologies are different responsibilities. Keeping shared definitions separate from vendor vocabulary makes product comparison possible and prevents a newcomer from treating every new label as a new architecture.

## References

- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, https://www.w3.org/TR/rdf11-concepts/.
- **[STD-SKOS]** W3C, *SKOS Simple Knowledge Organization System Reference*, https://www.w3.org/TR/skos-reference/.
- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview*, https://www.w3.org/TR/owl2-overview/.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.
