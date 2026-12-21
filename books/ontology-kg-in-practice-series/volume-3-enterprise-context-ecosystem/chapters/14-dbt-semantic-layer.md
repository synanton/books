# dbt Semantic Layer, MetricFlow, and MCP

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain what dbt semantic models and the dbt Semantic Layer govern;
- describe metrics, dimensions, entities, joins, and query interfaces in dbt;
- explain the role of dbt MCP for agent access;
- distinguish metric governance from full ontology coverage.

Prerequisites are Chapters 1–5 and basic SQL/dbt concepts.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | dbt Semantic Layer, MetricFlow, semantic models, and dbt MCP (dbt Labs) |
| Category | Governed analytical metrics/semantic layer; agent integration through MCP |
| Target users | Analytics engineers, BI teams, data platform teams, AI engineers needing consistent metrics |
| Primary use cases | Define metrics once, query consistently across BI and agents; expose dbt project metadata and semantic queries to agent clients |
| Deployment | dbt Cloud Semantic Layer (managed) or supported dbt platform configurations; verify current edition and entitlements; dbt-core/MetricFlow for local development |
| Maturity | dbt semantic models and Semantic Layer are documented capabilities; dbt MCP availability and supported tools depend on platform version and access. Verify status and prerequisites. |
| Official links | Docs: https://docs.getdbt.com/ ; Semantic models: https://docs.getdbt.com/docs/build/semantic-models ; dbt MCP: https://github.com/dbt-labs/dbt-mcp |
| Checked | 2026-12-21; revalidate before publication |

**Newbie translation:** dbt builds your warehouse tables and views. A dbt semantic model declares what those tables mean: entities (customer, order), dimensions (region, month), and metrics (revenue, active customers). The dbt Semantic Layer answers metric questions through one governed definition. dbt MCP exposes project metadata and semantic queries to AI agents as tools, so the agent asks for a metric instead of writing SQL from scratch.

## The problem it solves

Metric definitions spread across dashboards, notebooks, and prompts drift. dbt semantic models centralize metric definitions alongside transformation code, making them testable and versioned. The dbt Semantic Layer serves those metrics via a consistent query interface, and dbt MCP enables agent clients to discover models and request metrics under governance.

It is a complement to a full ontology, not a substitute. A semantic model is optimized for analytical metrics and dimensions; it generally does not model arbitrary operational entities, constraints, or governed write actions. Use it as the analytical metric component of the enterprise context architecture.

## Conceptual model

![Figure 14.1 — dbt metric definitions and query path](../../shared/diagrams/build/v3-dbt-metric-query-path.svg)

*Figure 14.1. dbt models feed semantic models; entities, dimensions, and metrics are queried consistently by BI and MCP-connected agents. Source: `shared/diagrams/v3-dbt-metric-query-path.dot`.*

| Concept | Newbie explanation |
|---|---|
| dbt model | SQL transformation that builds a table/view |
| Semantic model | Declaration binding a dbt model to entities, dimensions, and measures |
| Entity | Key that identifies a business concept and enables joins (e.g., customer_id) |
| Dimension | Attribute used to filter/group (region, order_date, segment) |
| Measure / metric | Aggregation or ratio with defined input, filters, and time behavior |
| MetricFlow | Query compiler that translates metric requests into SQL |
| dbt MCP | MCP server exposing tools/resources for dbt project and semantic layer (verify tool list) |
| Exports/caching | Precomputed metric tables or cached query paths for performance (where supported) |

Verbs: define, test, compile, query, cache/export, expose. Authority comes from the dbt project and code review/CI; identity and access are enforced through platform integration and warehouse grants. Provenance is strong at model/column/lineage level but does not capture sentence-level policy evidence.

## Architecture and components

- **Control plane:** dbt project Git repository, semantic model YAML, tests, CI checks, and dbt platform access controls.
- **Data plane:** warehouse tables/views, MetricFlow query compilation, semantic query service, and MCP server/tool execution.
- **Ingestion:** dbt models transform source data into governed tables; semantic models reference those models.
- **Interfaces:** dbt CLI/Cloud, SQL via MetricFlow, BI integrations, dbt Semantic Layer APIs, and MCP tools.
- **Dependencies:** warehouse, dbt platform edition/features, semantic layer configuration, MCP client supporting stdio/HTTP as applicable, and credentials.

The key architectural question: which system is authoritative for metrics? If dbt is authoritative, catalog/ontology pages should reference the dbt metric rather than duplicate its formula.

## Feature walkthrough

A documented evaluation sequence using the companion example as the local analog:

1. Create a dbt model for invoices and accounts with clean grain and tested keys.
2. Add a semantic model declaring entities `invoice` and `account` with a supported join.
3. Define dimensions `region`, `fiscal_quarter`, `invoice_status` and metrics `recognized_revenue`, `overdue_balance`.
4. Add tests/validation for non-null keys, uniqueness, and accepted values.
5. Query the metrics through MetricFlow or the Semantic Layer query interface; compare to manual SQL.
6. Configure dbt MCP according to official docs and connect an agent client.
7. Ask the agent for recognized revenue by region; inspect the tool call and returned data/evidence.
8. Test an unauthorized query or metric if access controls apply; verify warehouse permissions still hold.
9. Check MCP tool inventory and avoid exposing write/admin tools to read-only agents.

## Quick start: first useful result

**Status:** Documented walkthrough plus a fully local companion example; the cloud MCP path is not independently executed for this draft. Local example runs offline with Python standard library and synthetic Northstar data.

**Prerequisites (local):** Python 3 and the repository's `examples/enterprise-context-ecosystem/`. **Prerequisites (cloud):** a dbt project, warehouse, dbt platform access with Semantic Layer/MCP entitlements as required, and synthetic data.

1. **Local path:** in the companion example, inspect `dbt/models/northstar.yml` and run the local semantic query script to see metric definitions and results. This demonstrates the concept without a paid account.
2. **Cloud path:** follow official dbt docs to define a semantic model in your project and query it with MetricFlow using a sandbox warehouse and synthetic data.
3. Configure dbt MCP per the repository README; use environment variables or a secret manager for credentials, never committed files.
4. Expose only the minimum tools to the agent (metadata discovery and semantic query), not administrative operations.
5. Ask: *"What was recognized revenue by region for last quarter?"* Compare the agent's returned values with direct Semantic Layer query results.
6. Test a restricted warehouse role and confirm unauthorized rows are not leaked.
7. **Cleanup:** revoke MCP credentials, remove sandbox models/data, stop warehouse compute, and remove local environment artifacts if needed.

**Expected result:** metric query returns identical values through direct query and agent tool; the agent can explain the metric definition and source model. If the agent writes its own SQL instead of using the governed metric tool, the integration pattern is wrong.

## Worked use case

Northstar defines `recognized_revenue` and `overdue_balance` in dbt semantic models. A BI dashboard and an agent both ask for EMEA revenue; both receive the same compiled result because both use the same metric definition. When Finance changes revenue recognition from invoice date to posted date, the team updates and tests the dbt semantic model; both dashboard and agent reflect the change. For the ontology-style question "which accounts have overdue invoices and open support tickets?", dbt provides the overdue metric by account but does not define support ticket relationships; the agent must combine the metric with another context service.

**Newbie lesson:** dbt is excellent for consistent metrics and trustworthy joins, but you still need an ontology/graph for broader entity relationships and actions.

## Newcomer deep dive

dbt is one of the easiest products in this volume to try locally because definitions live in version-controlled YAML and SQL. The companion example includes a semantic model sketch in `dbt/models/northstar.yml`.

| Construct | What it declares | Northstar example | Tests/checks to add |
|---|---|---|---|
| dbt model | SQL transformation producing a table/view at a defined grain | `stg_invoices` at invoice grain | `not_null`, `unique`, relationship tests, freshness |
| Semantic model | Binds a model to entities, dimensions, and measures | `northstar_finance` over `stg_invoices` | Validate grain and join paths; avoid fan-out |
| Entity | Key used to join semantic models | `invoice_id`, `account_id` | Uniqueness and referential checks at the SQL layer |
| Dimension | Attribute used for filtering/grouping | `invoice_status`, `due_date`, `posted_date` | Accepted values and time-granularity correctness |
| Measure | Aggregation expression | `sum(amount)` as `invoice_amount` | Business-defined exclusions such as tax or cancelled status |
| Metric | Named business calculation with filters | `recognized_revenue`, `overdue_balance` | Golden values against synthetic rows and edge cases |
| Semantic query interface | Compiles metric requests to SQL | Revenue by region and quarter | Compare compiled SQL/results with direct validated query |
| dbt MCP | Agent-facing tool/resource layer | Discover models and query metrics | Least-privilege tool list, credential scoping, version pinning |

### What dbt solves and what it leaves to other layers

dbt is strong at **analytical precision**: one metric definition, tested joins, reviewed YAML, lineage, and consistent results for BI and agents. It deliberately does not solve:

- canonical entity identity across CRM/ERP/support (you still need identity resolution);
- arbitrary ontology types, constraints, or operational state machines;
- graph path traversal for questions such as ticket → shipment → account → invoice;
- governed write actions, approvals, and side effects;
- document/policy evidence retrieval and sentence-level provenance.

A clean enterprise design often uses **dbt as metric authority**, a catalog/ontology for concepts and relationships, a graph/context service for paths, a document retrieval service for evidence, and an action service for writes. dbt MCP then exposes the metric slice to agents.

### dbt MCP integration checklist

MCP support is evolving; verify the current tool inventory in the official repository and docs. For a pilot:

1. Pin the MCP server version and record its license and configuration.
2. Connect with a **read-only** role scoped to the sandbox project/warehouse; never commit credentials. Use environment variables or a secret manager.
3. Inspect the available tools/resources/prompts. Remove or avoid admin, write, or broad SQL execution tools unless specifically required and governed.
4. Document the tool schema and test two agent clients where feasible.
5. Verify that the agent calls the semantic query tool for metrics and does not silently fall back to arbitrary SQL.
6. Log tool calls and results with user identity and metric version; avoid logging restricted row data.
7. Test failure behavior: unknown metric, invalid dimension, warehouse permission denial, timeout, and stale metadata.

### Local versus cloud development

- **Local/dbt Core + MetricFlow:** useful for defining and testing semantic models and comparing compiled SQL; check which MetricFlow/semantic features are available in your installed versions and license. The book's local lab does not install dbt, so treat the YAML as illustrative rather than a tested dbt project.
- **dbt platform Semantic Layer:** provides managed query service, caching/exports, and integrations; requires a dbt account/edition and warehouse connection. Verify current entitlements and pricing.
- **Cost signals:** warehouse compute per metric query, Semantic Layer/platform subscription, MCP/agent call overhead, caching/export storage, and analytics engineering time for model maintenance.
- **Roles:** analytics engineer (model/metric owner), data steward, platform/warehouse admin, security reviewer, and AI/agent owner.

### How it compares

- **Versus Snowflake semantic views/Cortex:** both express metrics over warehouse tables. dbt definitions live in Git and are portable across warehouses; native semantic layers are integrated with one platform's governance and AI services. Many teams combine them, choosing one authority per metric.
- **Versus Databricks Unity Ontology/Catalog and Google Knowledge Catalog:** dbt provides metric semantics; catalogs provide asset discovery, ownership, glossary, and context packaging. Catalog definitions should link to dbt metrics rather than duplicate formulas.
- **Versus Fabric semantic models:** Power BI semantic models are strong for BI and Fabric agents; dbt is strong for transformation-centric, warehouse-agnostic metric governance. Choose based on where transformations and BI definitions already live.

### Newcomer first-week path

Day 1: identify one metric and read its current SQL in dashboards/notebooks. Day 2: create a small dbt model at the correct grain and add uniqueness/referential tests. Day 3: declare one entity, two dimensions, and two metrics in a semantic model YAML. Day 4: compare metric results with manual SQL and test an edge case (tax, duplicates, cancelled rows). Day 5: inspect the MCP server tools and repository docs, run a read-only query from an agent client, and record which questions dbt cannot answer.

## Data trace: semantic model to agent metric call

This trace uses the Northstar semantic model sketch and the companion synthetic data. The final MCP tool names are illustrative; verify the current server's actual tools and schemas.

### Input

`models/semantic/northstar.yml` (excerpt):

```yaml
semantic_models:
  - name: northstar_finance
    model: ref('stg_invoices')
    entities:
      - name: invoice
        type: primary
        expr: invoice_id
      - name: account
        type: foreign
        expr: account_id
    dimensions:
      - name: invoice_status
        type: categorical
        expr: status
      - name: posted_date
        type: time
        type_params:
          time_granularity: day
        expr: posted_date
    measures:
      - name: invoice_amount
        agg: sum
        expr: amount

metrics:
  - name: recognized_revenue
    description: Sum of posted invoice amounts excluding tax.
    type: simple
    type_params:
      measure: invoice_amount
    filter: "{{ Dimension('invoice__invoice_status') }} = 'POSTED'"
```

Input rows (excerpt after dbt model):

```csv
invoice_id,account_id,amount,tax,status,posted_date
INV-1001,A-100,10000.00,1900.00,POSTED,2026-09-10
INV-1002,A-100,5000.00,950.00,POSTED,2026-11-01
INV-1003,A-200,7000.00,1330.00,OPEN,2026-08-15
```

### Intermediate

A semantic query request asks for the metric and dimensions; MetricFlow-style compilation resolves the measure, filter and grain:

```json
{
  "metric": "recognized_revenue",
  "group_by": ["account.region", "posted_date__quarter"],
  "where": ["posted_date__quarter = '2026-Q4'"],
  "grain": "invoice",
  "as_of": "2026-12-21"
}
```

Reduced compiled-result envelope:

```json
{
  "metric": "recognized_revenue",
  "definition": "Sum of posted invoice amounts excluding tax.",
  "definition_source": "models/semantic/northstar.yml",
  "group_by": ["region", "quarter"],
  "result": [
    {"region": "EMEA", "quarter": "2026-Q4", "recognized_revenue": 5000.00}
  ],
  "evidence": ["INV-1002"],
  "tests": ["unique invoice_id: pass", "not_null invoice_id: pass", "relationships account_id: pass"]
}
```

An MCP-style tool call from an agent returns the governed metric result and definition; it should not execute arbitrary SQL supplied by the model:

```json
{
  "request": {
    "method": "tools/call",
    "params": {
      "name": "semantic_query",
      "arguments": {
        "metric": "recognized_revenue",
        "group_by": ["region", "quarter"],
        "filters": [{"dimension": "quarter", "value": "2026-Q4"}]
      }
    }
  },
  "response": {
    "metric": "recognized_revenue",
    "definition": "Sum of posted invoice amounts excluding tax.",
    "rows": [{"region": "EMEA", "quarter": "2026-Q4", "recognized_revenue": 5000.00}],
    "definition_version": "git:7f3a1c2/northstar.yml",
    "caller": "analyst-role"
  }
}
```

### Output

```text
Agent answer:
EMEA recognized revenue for 2026 Q4 is USD 5,000.00 (INV-1002), using the governed
dbt metric recognized_revenue. The definition excludes tax and filters status = POSTED.
Source: models/semantic/northstar.yml; test status pass.

Agent boundary test:
The agent attempted to call a generic SQL tool with "SELECT SUM(amount) FROM invoices".
The tool was not exposed; the governed semantic_query tool was used instead. No arbitrary
SQL returned data.
```

Use this trace to test two governance properties: (1) changing the metric filter in a sandbox changes both the direct Semantic Layer result and the MCP result; and (2) the MCP tool list contains only the read-only metadata/semantic tools assigned to that agent. A generic SQL or admin tool in the list is a finding, not a convenience.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Metrics defined in version-controlled code with tests | Limited to analytical semantics; not a full operational ontology |
| Consistent results across BI and agents | Requires warehouse/dbt platform and discipline in model design |
| Lineage and model context available to agents via MCP | MCP tool availability and entitlements change; verify current docs |
| Strong fit for analytics engineers already using dbt | Complex joins and fan-out still need careful modeling; performance/caching config |
| Local, reproducible metric logic in project files | Governance of PII/row access relies on warehouse/platform controls |

**Best at:** governed analytical metrics and agent access to trusted definitions. **Poor fit:** operational entity graphs, constraints/rules beyond metrics, governed actions, or document evidence without additional layers.

## Limitations and risks

- **Scope:** metrics/dimensions/entities are not arbitrary ontology classes, actions, or policy expressions.
- **MCP maturity:** dbt MCP tools/resources cover specific project/semantic capabilities; do not assume full ontology or write governance.
- **Access control:** verify how Semantic Layer credentials and warehouse roles combine; avoid broad service credentials in MCP.
- **Prompt injection/tool misuse:** treat tool descriptions and outputs as untrusted; constrain tool scope.
- **Definition drift:** semantic YAML must stay aligned with model changes; CI tests help.
- **Edition/feature changes:** verify current entitlements and pricing.

## Interoperability

- **Export:** semantic model YAML, metric definitions, dbt manifest/catalog, compiled SQL; metrics can be reimplemented elsewhere but not automatically portable.
- **Standards:** SQL, YAML, dbt manifest JSON, MCP, OpenAPI where supported.
- **Portability test:** map a dbt semantic model metric definition to the Northstar JSON metric format and compare outputs on identical synthetic data; record lost time/join semantics.
- **Second consumer:** a BI tool and an MCP agent consuming the same metric demonstrate multi-consumer governance but not cross-vendor ontology portability.

## When to choose it

**Best fit:** dbt/warehouse-centric analytics teams that need trusted metrics for dashboards and agents, with existing CI and analytics engineering discipline.

**Poor fit:** organizations needing an operational ontology, graph relationships, or governed write actions as the primary context problem.

**Procurement questions:** Which Semantic Layer/MCP features are included? How are credentials scoped? Can tool inventory be restricted? What is the export path? How do caching and freshness work?

**Acceptance checklist:** define two metrics; query locally and through agent; compare exact results; test restricted role; confirm agent uses metric tool rather than raw SQL; document scope limits.

## Practical verification and review

Test a definition change end-to-end: modify a metric filter in a sandbox, run tests, query via the Semantic Layer and via MCP, and confirm both change while an unrelated metric remains stable. Record versions and lineage. This proves the metric is truly governed and not hard-coded in prompts or dashboards.

## Common mistakes and trade-offs

- **Letting the agent bypass the semantic layer.** Prompt/harness should require governed tools.
- **Using dbt metrics as an ontology.** Do not stretch dimensions to represent operational actions.
- **Broad service credentials.** Use least privilege and user/role context where supported.
- **Ignoring metric grain.** Duplicate rows from joins are the most common wrong-number bug.
- **Not exposing metric definitions to agents.** The definition string is useful context alongside the number.

## Exercises with expected outcomes

1. Compare a dbt-style semantic metric definition with the local Northstar metric in `examples/enterprise-context-ecosystem/`. **Expected:** identical result on synthetic invoices for total revenue.
2. Classify three questions as dbt-appropriate or needing another context layer. **Expected:** metric-by-region is dbt; invoice-to-ticket multi-hop and credit action are not.
3. Inspect a tool list exposed to an agent. **Expected:** identify at least one tool that should be removed or read-only-scoped for least privilege.

## Summary

The dbt Semantic Layer and MetricFlow provide governed, versioned analytical metrics and trusted joins; dbt MCP exposes project and semantic capabilities to agent clients. They are a strong analytical complement to an enterprise context ecosystem and a good first step for newcomers because definitions live in reviewable code. They do not replace an operational ontology, graph context, or governed action model.

## References

- **[PROD-DBT-SEMANTIC]** dbt Labs, *dbt Semantic Layer and semantic models documentation*, https://docs.getdbt.com/docs/build/semantic-models.
- **[PROD-DBT-MCP]** dbt Labs, *dbt MCP repository*, https://github.com/dbt-labs/dbt-mcp.
- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[STD-OPENAPI]** OpenAPI Specification, https://spec.openapis.org/oas/latest.html.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.
