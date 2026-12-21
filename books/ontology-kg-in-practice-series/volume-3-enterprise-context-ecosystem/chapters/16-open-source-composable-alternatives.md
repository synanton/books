# Open-Source and Composable Alternatives

## Learning objectives and prerequisites

After this chapter, you should be able to:

- compare major open-source graph, ontology, semantic, and catalog components;
- decide which capabilities to buy, build, or combine;
- estimate the hidden operational cost of a composable stack;
- run a portability and standards test on a small Northstar model.

Prerequisites are Chapters 1–5 and basic Linux/Python experience.

## At a glance

| Component family | Examples | Primary role |
|---|---|---|
| RDF/OWL engines and libraries | Apache Jena, Eclipse RDF4J | RDF storage, SPARQL, OWL/RDFS reasoning, SHACL validation |
| Graph databases | Neo4j, GraphDB, Stardog, TerminusDB, TypeDB, Memgraph | Property graph or RDF graph storage/query |
| Metadata catalogs | OpenMetadata, DataHub | Data discovery, lineage, ownership, glossary, governance |
| Semantic/metric layers | dbt Semantic Layer/MetricFlow (open-core), Cube and similar | Governed metrics and query APIs |
| Ontology authoring/validation | Protégé, SHACL tools, RDF tooling | Model authoring, validation, curation |
| Agent integration | MCP servers, custom APIs, SDKs | Tool/resource exposure to agents |

Deployment is self-managed or managed third-party; licensing ranges from Apache 2.0/BSD to open-core/commercial. Verify each project's current license, release, security posture, and support options at evaluation time.

**Newbie translation:** instead of buying one platform, you can assemble open-source components: a graph or RDF store for meaning and relationships, a catalog for data governance, a semantic layer for metrics, and MCP/API wrappers for agents. You gain control and portability, but you become the integration and operations team.

## The problem it solves

Enterprises often need vendor neutrality, self-hosting, on-premises deployment, standards compliance, or lower license cost. Open-source and composable stacks address these by allowing best-of-breed components with explicit ownership. They also let a team start small with open standards (RDF/OWL/SHACL/SPARQL) and avoid committing to a vendor's proprietary ontology model.

The trade-off is engineering responsibility: connectors, identity propagation, upgrade testing, security patching, backup, performance tuning, and evaluation become internal work.

## Conceptual model

![Figure 16.1 — Open-source composable context stack](../../shared/diagrams/build/v3-open-source-composable-stack.svg)

*Figure 16.1. A composable stack combines catalogs, semantic models, RDF/graph stores, validation, policy, retrieval, and agent adapters. Source: `shared/diagrams/v3-open-source-composable-stack.dot`.*

| Component | What it gives you | What it does not give you by itself |
|---|---|---|
| RDF store/RDF4J/Jena | Standards-based triples, SPARQL, OWL/RDFS, SHACL | Managed connectors, steward UI, enterprise identity integration |
| Graph database | Efficient traversal, property graph or RDF model | Ontology discipline, canonical identity, governance workflow |
| Metadata catalog | Discovery, lineage, glossary, ownership | Formal reasoning, entity graph, action model |
| Semantic layer | Metric definitions and query compilation | Operational entities/relationships/actions |
| Policy engine | Authorization decisions | Policy authoring, identity resolution, context mapping |
| MCP/API adapter | Agent tool surface | Semantic interoperability between systems |

Verbs: assemble, ingest, validate, reason, query, serve, monitor, upgrade. Identity, provenance, and approval are cross-cutting concerns the team must design end to end.

## Architecture and components

- **Control plane:** Git-based ontology/model/config versions, review process, schema registry, policy administration, and access management.
- **Data plane:** RDF/graph stores, search/vector indexes, query services, semantic layer runtime, API/MCP servers.
- **Ingestion:** connector framework (Airbyte, custom Python/SQL, Kafka, document ETL), evidence store, identity resolution service.
- **Interfaces:** SPARQL, Cypher, SQL, GraphQL/REST, MCP tools/resources, SDKs.
- **Operations:** Kubernetes or VMs, service discovery, secrets, logging/tracing, backup/restore, disaster recovery, upgrade cadence, security scanning.

A minimal feasible stack for learning: RDF/triples or JSON graph fixture + SHACL-like validation + simple HTTP/MCP server + tests. For production, add HA storage, monitoring, access control, and change management.

## Feature walkthrough

1. Model the Northstar graph in Turtle/RDF or a property graph: Account, Invoice, Ticket, Policy with relationships.
2. Validate instances with SHACL or application constraints; reject an invoice missing an account.
3. Expose a SPARQL or graph query that returns overdue invoices with paths and evidence.
4. Add a simple policy filter that removes records not permitted for the caller.
5. Wrap the query as an MCP-style tool or local API returning answer + evidence.
6. Test round-trip export: RDF ↔ JSON/CSV ↔ property graph; record semantic loss.
7. Measure operational tasks: backup/restore, upgrade a package version, rotate credentials, add a new source.

## Quick start: first useful result

**Status:** Local Northstar example uses Python standard library and is tested without external services; optional RDF tools can be installed locally. No cloud account or paid license is required for the core exercise. The example's verification record records the actual execution.

**Prerequisites:** Python 3, repository checkout, and optionally Apache Jena/RDF4J command-line tools or a local graph database if you want to extend the exercise.

1. Open `examples/enterprise-context-ecosystem/` and read the README.
2. Run the local lab script:
   `python3 run_lab.py`
3. Inspect the ontology file, graph fixture, role/permission fixture, and generated verification outputs.
4. Run the tests:
   `python3 -m unittest discover -s tests -v`
5. Compare the Northstar JSON ontology with `ontology/northstar.ttl`; note what is expressible in RDF/OWL/SHACL and what is application logic.
6. Optional: load the Turtle file into Jena/RDF4J or a triplestore and run the sample SPARQL query.
7. **Cleanup:** remove generated build outputs and deactivate/delete any local environment you created.

**Expected result:** labs demonstrate metric conflict detection, graph traversal, permission filtering, governed action approval, and portability export; tests pass on the synthetic dataset. RDF tool results must be recorded separately as optional and not claimed unless executed.

## Worked use case

Northstar's team chooses an open-source stack: PostgreSQL/CSV fixtures + HTTP API in a small service + optional RDF triplestore for ontology validation + a policy filter in the service + MCP wrapper for agents. They model canonical customer IDs and approve actions through application code. Six months later, adding a new document source requires building a connector and evidence extraction pipeline; upgrading the triplestore requires regression testing queries and constraints. The architecture is portable and transparent, but consumes platform engineering time.

**Newbie lesson:** composability trades license cost for engineering ownership. You can start small and add components only when a question requires them.

## Newcomer deep dive: component product guide

The following comparison is a starting map, not a current license or feature audit. Verify licenses, releases, supported versions, and security posture on official project sites at evaluation time.

| Component | Primary role | Typical interfaces | Strengths for context systems | Cautions / what you operate |
|---|---|---|---|---|
| Apache Jena | RDF/OWL toolkit and SPARQL engine, with TDB storage and Fuseki server | Java APIs, SPARQL, SHACL tooling | Standards-first RDF/OWL/SPARQL; suitable for ontology validation and knowledge graph prototypes | JVM operations, performance tuning, reasoning configuration, UI/governance still needed |
| Eclipse RDF4J | Java framework and server for RDF, SPARQL, repositories | Java API, SPARQL, HTTP server | Modular RDF storage/query; good for embedding/integrating into Java services | Similar operational and modeling responsibilities as Jena |
| GraphDB | RDF database with reasoning and SPARQL | SPARQL, HTTP API, workbench | Enterprise RDF workloads, ontology reasoning features, connectors | Commercial editions/licensing; verify free vs enterprise limits |
| Stardog | Knowledge graph platform | SPARQL, GraphQL/APIs, virtual graphs | Combines RDF knowledge graph with virtualization and query interfaces | Commercial licensing/support; evaluate total cost and lock-in |
| Neo4j | Property graph database and graph tooling | Cypher/Bolt, HTTP APIs, SDKs, vector indexes | Developer-friendly traversal, multi-hop paths, graph algorithms, Context Engine layer | Community vs commercial licensing; semantic reasoning/standards differ from RDF/OWL |
| TerminusDB | Document/graph database with versioning features | JSON, GraphQL/API, CLI | Versioned graph/document store; interesting for auditable models | Smaller ecosystem; verify maturity and feature fit |
| TypeDB | Typed database with a logical type system and query language | TypeQL, drivers | Rich typed schema and constraint-oriented modeling | Product/community status and query skill needed; verify current documentation and license |
| Memgraph | In-memory property graph database | Cypher-compatible queries, APIs | High-performance graph traversal/analytics | Memory sizing, compatibility details, license terms need verification |
| OpenMetadata | Metadata catalog and governance platform | Web UI, REST APIs, connectors, ingestion framework | Data discovery, lineage, glossary, ownership, policies, collaboration | Connector maintenance, upgrade path, identity integration; not an OWL reasoner |
| DataHub | Metadata platform and catalog | Web UI, GraphQL/REST APIs, ingestion framework, stream events | Broad metadata/lineage ecosystem, extensible metadata model, search | Operational complexity, connector upkeep, governance process still required |
| dbt / MetricFlow | SQL transformation and semantic metrics (open-core) | SQL/YAML, CLI, Semantic Layer/MCP | Versioned metric definitions and tests close to warehouse data | Not an operational ontology/action layer; platform entitlements vary |

### Choosing among graph and semantic stores

Use requirements, not popularity:

1. **Do you need formal standards and reasoning?** If RDF/OWL/SHACL/SPARQL portability and ontology reasoning are required, evaluate Jena, RDF4J, GraphDB, or Stardog first.
2. **Are developer ergonomics and multi-hop traversal primary?** Property graphs such as Neo4j or Memgraph may be a faster fit for applications and agents; map ontology concepts explicitly and accept that formal reasoning is not native.
3. **Do you need metadata discovery and governance more than inference?** OpenMetadata or DataHub cover catalog, lineage, glossary, and ownership; pair them with a graph/semantic layer for entity relationships.
4. **Is versioning/bitemporality central?** Evaluate TerminusDB or graph stores with temporal modeling, and test point-in-time queries; do not assume every graph product preserves history.
5. **What query skills exist?** SPARQL, Cypher, TypeQL, SQL, and GraphQL have different learning curves. A product the team cannot operate becomes shelfware.

### Build-versus-buy operating cost model

A practical first-year comparison includes:

| Cost category | Managed platform | Composable open-source stack |
|---|---|---|
| Licensing/subscription | Subscription/SKU and usage fees | Often low license cost, but commercial editions/features may be needed |
| Connector development | Vendor connectors, limited to supported systems | Build/maintain per source unless a connector framework is adopted |
| Identity/policy integration | Integrated with cloud IdP (check gaps) | Design and operate across IdP, graph, catalog, semantic layer, and API |
| Security patching/upgrades | Vendor-managed (verify cadence) | Your on-call and change management |
| High availability/backup | Included/managed with SLA tiers | Configure, test, and monitor yourself |
| Governance/stewardship | Product workflow may help | Build review process/UI or adopt catalog features |
| Evaluation | Product demo/own tests | Own golden set and regression harness |
| Specialist skills | Product-specific administrators | Broad platform/data/ontology/DevOps skills |

The total is often closer than license price suggests. That does not make composable stacks worse; it makes the staffing and ownership decision explicit.

### Newcomer first-week path

Day 1: run the local Northstar labs and inspect the JSON/Turtle fixtures. Day 2: load `ontology/northstar.ttl` into Jena/RDF4J or a graph tool if available and run a SPARQL/Cypher query. Day 3: stand up one catalog component (or evaluate hosted demo) and ingest metadata for synthetic tables. Day 4: wrap one query as an API/MCP tool and test permission filtering in code. Day 5: write a build-versus-buy page comparing one managed platform against this stack for a defined Northstar workload.

## Data trace: RDF instances, SPARQL result and portability diff

This trace shows a standards-based slice of the Northstar fixture with input RDF, an intermediate query result and a portable output. The local JSON/Turtle example files are the tested artifacts; optional triplestore loading depends on installed tools.

### Input

Northstar Turtle extract (derived from the synthetic fixtures):

```turtle
@prefix ns: <https://example.org/northstar/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

ns:A_200 a ns:Account ;
    ns:accountId "A-200" ;
    ns:canonicalEntity "ENT-600" ;
    ns:region "EMEA" ;
    ns:segment "Midmarket" .

ns:INV_1003 a ns:Invoice ;
    ns:invoiceId "INV-1003" ;
    ns:amount "7000.00"^^xsd:decimal ;
    ns:status "OPEN" ;
    ns:dueDate "2026-09-15"^^xsd:date ;
    ns:billedTo ns:A_200 .
```

Associated SHACL shape (excerpt from `ontology/shapes.ttl`):

```turtle
ns:InvoiceShape a sh:NodeShape ;
    sh:targetClass ns:Invoice ;
    sh:property [ sh:path ns:invoiceId ; sh:minCount 1 ; sh:datatype xsd:string ] ;
    sh:property [ sh:path ns:amount ; sh:minCount 1 ; sh:datatype xsd:decimal ; sh:minInclusive 0 ] ;
    sh:property [ sh:path ns:billedTo ; sh:minCount 1 ; sh:maxCount 1 ; sh:class ns:Account ] .
```

### Intermediate

A SPARQL query retrieves open, overdue invoices with evidence-friendly fields:

```sparql
PREFIX ns: <https://example.org/northstar/>
SELECT ?invoice ?invoiceId ?amount ?dueDate ?account ?canonical
WHERE {
  ?invoice a ns:Invoice ;
           ns:invoiceId ?invoiceId ;
           ns:amount ?amount ;
           ns:status "OPEN" ;
           ns:dueDate ?dueDate ;
           ns:billedTo ?account .
  ?account ns:canonicalEntity ?canonical .
  FILTER (?dueDate < "2026-12-21"^^<http://www.w3.org/2001/XMLSchema#date>)
}
ORDER BY ?invoiceId
```

Reduced result (JSON binding style):

```json
{
  "results": [
    {
      "invoice": "ns:INV_1003",
      "invoiceId": "INV-1003",
      "amount": "7000.00",
      "dueDate": "2026-09-15",
      "account": "ns:A_200",
      "canonical": "ENT-600"
    }
  ],
  "validation": {
    "positive_invoice_shape": "pass",
    "negative_fixture_negative_amount": "fail-as-expected",
    "constraint": "amount >= 0 and exactly one billedTo account"
  }
}
```

A property-graph / Cypher equivalent for the same question (if the team chose Neo4j instead of an RDF store) is:

```text
MATCH (i:Invoice {status:'OPEN'})-[:BILLED_TO]->(a:Account)
WHERE i.due_date < '2026-12-21'
RETURN i.id AS invoice, i.amount AS amount, a.canonical_entity AS canonical
ORDER BY invoice
```

### Output

```text
Ground-truth answer:
Open overdue invoice INV-1003 has amount USD 7,000.00, due 2026-09-15, and is billed to
account A-200 (canonical entity ENT-600). Retrieved by SPARQL with SHACL pass for the
positive fixture; negative amount fixture rejected as expected.
```

Portability export/diff (what can move and what cannot):

```json
{
  "export_format": "northstar-context-export-v1",
  "portable": {
    "ontology_version": "1.0.0",
    "types": ["Account", "Invoice", "Order", "SupportTicket"],
    "semantic_definitions": ["recognized_revenue", "overdue_balance", "active_customer_finance", "active_customer_sales"],
    "graph_nodes": 9,
    "graph_edges": 7
  },
  "lossy_or_external": [
    "Role-based field redaction and region filtering are application policy, not encoded in the RDF extract.",
    "Action approval thresholds, idempotency state and audit events require a separate workflow service.",
    "Source snapshot timestamps and immutable byte digests need an evidence store beyond this graph export."
  ],
  "roundtrip_check": {
    "entities_preserved": "9/9",
    "edges_preserved": "7/7 including one proposed edge",
    "constraints_reevaluated": "InvoiceShape and AccountShape",
    "lost_or_mapped": "policy, action, evidence snapshots documented above"
  }
}
```

This trace is deliberately honest about portability: RDF/Turtle makes types, links and constraints portable, but it does not make permissions, approvals or evidence retention automatic. The companion example's portability lab asserts export counts and records the non-portable concerns.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Standards-based portability (RDF/OWL/SHACL/SPARQL) | Integration and operations are yours; higher engineering headcount |
| Self-hosting/on-prem/data-control options | Connector breadth and enterprise features may lag vendors |
| Lower license cost and vendor independence | Security patching, HA, upgrades, and support are not free |
| Flexible, best-of-breed architecture | Multiple identity and policy models to reconcile |
| Strong ecosystem for learning and experimentation | Risk of "platform sprawl" and unclear ownership |

**Best at:** engineering-led organizations with portability, self-hosting, or standards requirements, or teams building a small proof of concept. **Poor fit:** organizations without platform engineering capacity or needing rapid managed enterprise-wide adoption.

## Limitations and risks

- **Hidden cost:** connectors, identity, policy, evaluation, and operations usually exceed license savings.
- **Fragmentation:** separate catalogs, graph stores, and semantic layers may duplicate definitions.
- **Identity mapping:** open-source tools rarely solve cross-system canonical identity.
- **Security:** patching cadence, vulnerability management, and secret handling are your responsibility.
- **Standards do not equal semantics:** RDF/OWL do not make bad definitions correct; SHACL validates shapes, not truth.
- **Action safety:** composable components do not provide a ready-made approval/audit workflow.

## Interoperability

- **Export:** RDF (Turtle/N-Triples/JSON-LD), CSV/JSON, SQL, OpenAPI, MCP schemas — generally the strongest portability in this volume.
- **Standards:** RDF/OWL/SKOS/SPARQL/SHACL/PROV-O/JSON-LD/OpenAPI/MCP.
- **Portability test:** use the `portability` lab in the companion example: export Northstar entities/links to JSON/RDF-like output, re-import, and compare counts/properties; record lost platform-specific fields such as approval state or UI metadata.

![Figure 16.2 — Portability export and round-trip test](../../shared/diagrams/build/v3-portability-export-test.svg)

*Figure 16.2. Export, map, import, and compare a governed context model; document lost semantics instead of claiming seamless portability. Source: `shared/diagrams/v3-portability-export-test.dot`.*

## When to choose it

**Best fit:** organizations needing self-hosting, standards portability, or custom pipelines, with strong platform engineering and clear ownership.

**Poor fit:** teams needing fast business-user adoption, broad managed connectors, and low operations overhead.

**Procurement/build questions:** Which component owns each capability? Who operates it? What is the upgrade and security plan? What identity/policy model unifies them? What evaluation proves correctness? What is the exit path if a component is abandoned?

**Acceptance checklist:** build a minimal stack on Northstar data; pass validation; run permission test; export/import; measure setup and operational effort; document missing capabilities.

## Practical verification and review

Run the companion example's tests and inspect the portability output. Then compare two integration options for the same query: a custom API and an MCP wrapper. Verify both return identical facts and evidence, and that adding a new source requires touching one connector interface rather than ad hoc agent prompts.

## Common mistakes and trade-offs

- **Choosing components before requirements.** Start from questions, permissions, and actions.
- **Underestimating identity resolution.** This is usually the hardest part and rarely provided by a store.
- **Treating validation as correctness.** SHACL passes do not prove business truth.
- **Ignoring operational ownership.** Assign runbooks and on-call before production.
- **Duplicating definitions across components.** Declare a single authority per definition.

## Exercises with expected outcomes

1. Map the Northstar ontology to RDF classes/properties and SHACL shapes. **Expected:** core entities, identifiers, and at least one constraint are represented; application-only rules are identified.
2. Run the portability lab and compare exported JSON to source fixtures. **Expected:** entities and links survive; non-portable metadata is listed.
3. Write a one-page build-versus-buy assessment for Northstar. **Expected:** compares managed platform time-to-value with composable stack control and staffing.

## Summary

Open-source and composable alternatives provide standards-based portability, self-hosting, and customization through components such as RDF/OWL engines, graph stores, metadata catalogs, semantic layers, and MCP adapters. They shift integration, identity, governance, and operations onto the enterprise. They are an excellent learning path and a valid production choice when platform engineering capacity and ownership are real.

## References

- **[OSS-APACHE-JENA]** Apache Software Foundation, *Apache Jena documentation*, https://jena.apache.org/.
- **[OSS-RDF4J]** Eclipse Foundation, *Eclipse RDF4J documentation*, https://rdf4j.org/.
- **[OSS-GRAPHDB]** Ontotext, *GraphDB documentation*, https://graphdb.ontotext.com/.
- **[OSS-STARDOG]** Stardog, *Stardog documentation*, https://docs.stardog.com/.
- **[OSS-OPENMETADATA]** OpenMetadata, *Documentation*, https://docs.open-metadata.org/.
- **[OSS-DATAHUB]** DataHub, *Documentation*, https://docs.datahub.com/.
- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, https://www.w3.org/TR/rdf11-concepts/.
- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview*, https://www.w3.org/TR/owl2-overview/.
- **[STD-SHACL]** W3C, *Shapes Constraint Language (SHACL)*, https://www.w3.org/TR/shacl/.
- **[STD-SPARQL]** W3C, *SPARQL 1.1 Query Language*, https://www.w3.org/TR/sparql11-query/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.
