# Google Cloud Knowledge Catalog

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain Google Cloud Knowledge Catalog's role as a metadata aggregation and context enrichment layer;
- describe context sets, approved definitions, validated query patterns, and enrichment flows;
- assess how a BigQuery-centered agent uses approved context;
- identify product maturity, governance, and portability questions for newcomers.

Prerequisites are Chapters 1–5 and basic familiarity with Google Cloud, BigQuery, and metadata catalogs.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | Google Cloud Knowledge Catalog (formerly/adjacent to Dataplex Universal Catalog capabilities; verify official naming and packaging) |
| Category | Cloud metadata catalog and context enrichment for analytics and agents |
| Target users | Data governance teams, analytics engineers, AI engineers on Google Cloud |
| Primary use cases | Aggregate metadata across BigQuery and other sources; curate business definitions; build context sets and validated query patterns for agents |
| Deployment | Google Cloud managed service; project, region, and feature status vary |
| Maturity | Verify GA/preview status of context sets, semantic enrichment, and agent integration in current official docs; naming has evolved |
| Official links | Google Cloud: https://cloud.google.com/ ; Documentation: https://cloud.google.com/knowledge-catalog ; BigQuery: https://cloud.google.com/bigquery/docs |
| Checked | 2026-12-21; revalidate before publication |

**Newbie translation:** Knowledge Catalog is a governed map of your data assets plus business context. It tells an agent *what data exists*, *what it means*, and *which query patterns are approved*, so the agent does not invent table joins. It sits above BigQuery and other sources rather than storing the domain data itself.

## The problem it solves

In Google Cloud environments, data lives in BigQuery, Cloud Storage, operational databases, and SaaS tools. Metadata exists in each system, business definitions live in spreadsheets or wikis, and agents often guess schemas from raw information. Knowledge Catalog aggregates metadata, adds business context and quality signals, and can package context for AI use.

It complements BigQuery, dbt, and agent platforms. It does not replace authoritative source systems, a formal ontology with inference, or a governed operational action model unless those capabilities are explicitly documented.

## Conceptual model

![Figure 10.1 — Google Cloud Knowledge Catalog aggregation and context-set flow](../../shared/diagrams/build/v3-google-knowledge-catalog-flow.svg)

*Figure 10.1. Metadata aggregation, business definitions, validated query patterns, context sets, and agent consumption in Google Cloud. Source: `shared/diagrams/v3-google-knowledge-catalog-flow.dot`.*

| Concept | Newbie explanation |
|---|---|
| Data asset | A table, dataset, view, file set, model, or other cataloged resource |
| Metadata | Schema, lineage, ownership, tags, profile/quality information |
| Business definition / glossary term | Curated meaning of a business concept or metric |
| Context set | A curated bundle of assets, definitions, and relationships prepared for an agent or workload |
| Validated query pattern | A tested SQL template or query contract that an agent may reuse |
| Enrichment | Automated or human-added context such as descriptions, tags, classifications, or relationships |
| Policy / IAM | Access control determining who or what may see assets and context |

Verbs: discover, tag, enrich, curate, validate, package, retrieve, query. Identity and permissions are expected to integrate with Google Cloud IAM; provenance includes asset lineage and tagging source, while sentence-level source evidence depends on how documents and context are imported.

## Architecture and components

- **Control plane:** catalog asset registration, IAM, glossary/business metadata, context set curation, validation state, and enrichment jobs.
- **Data plane:** BigQuery and other source services hold data; catalog serves metadata/context APIs; agents query data or use validated patterns under their own credentials.
- **Ingestion:** automatic metadata sync from BigQuery and supported cloud sources; custom metadata import; document ingestion for context where supported.
- **Interfaces:** Google Cloud console, APIs/client libraries, BigQuery interfaces, and agent integration through documented context/MCP tools where available.
- **Dependencies:** Google Cloud project/organization, BigQuery datasets, IAM, region availability, and optional AI/agent services.

A key design decision is whether context sets merely describe assets or also expose executable, validated query patterns. The latter reduces SQL hallucination but requires maintenance as schemas change.

## Feature walkthrough

A documented evaluation sequence (verify current console/API labels):

1. In a sandbox project, create a small BigQuery dataset with synthetic Northstar invoices and accounts.
2. Let Knowledge Catalog discover the dataset/assets and inspect schema, lineage, and ownership metadata.
3. Add glossary/business definitions for `recognized_revenue` and `active_customer`, with owners and source references.
4. Create a validated query pattern that calculates revenue by region and quarter.
5. Build a context set combining the relevant tables, definitions, and query pattern.
6. Ask an agent or catalog query interface: *"What is recognized revenue by region last quarter, and which definition was used?"*
7. Test a restricted IAM principal that should see only one dataset or view; verify context and data access are filtered.
8. Update a table schema or definition and observe whether the query pattern and context set show stale/validation warnings.

## Quick start: first useful result

**Status:** Documented walkthrough; not independently executed for this draft. Requires a Google Cloud project and billing may apply for BigQuery/catalog usage. Some context/AI features may be preview; verify availability.

**Prerequisites:** sandbox project with BigQuery enabled, permissions to create datasets and edit catalog metadata, synthetic data only, and an agent client if testing retrieval.

1. Check official docs for current product naming, feature availability, and region; record the doc date.
2. Create a BigQuery dataset with synthetic `accounts` and `invoices` tables.
3. Register/discover the assets and add owner, description, and classification tags.
4. Add two business definitions — one metric and one entity concept — noting their source and owner.
5. Author one validated query pattern matching the Northstar expected metric result.
6. Package a context set for a specific agent role and query it through the supported interface.
7. **Cleanup:** delete the context set/glossary entries, drop the datasets, remove test service accounts/IAM bindings, and delete temporary query outputs.

**Expected result:** the agent identifies assets, uses the metric definition and query pattern, cites the definition, and respects IAM boundaries. A failure to explain why a table was chosen indicates context packaging is too opaque for production.

**Common errors:** project-level permissions too broad; business terms created without owners; query pattern not updated after schema change; agent queries raw tables instead of the context set; preview API not enabled.

## Worked use case

Northstar's BigQuery warehouse holds accounts, invoices, and orders. A Finance Analyst asks an agent for EMEA recognized revenue. Knowledge Catalog provides the context set: the `invoices` asset, the Finance definition of `recognized_revenue`, and a validated SQL pattern that excludes tax and restricts to posted invoices. The agent retrieves the context, runs the approved query under the analyst's identity, and cites both the table and the definition. A Support Agent asks about account risk and receives only ticket-related assets because IAM and context-set scoping exclude contract and pricing metadata.

**Result:** definitions and query patterns reduce metric drift. **Gap:** cross-system canonical identity and governed actions remain outside the catalog; they need an ontology/graph or application layer.

## Newcomer deep dive

Google Cloud's catalog and context features build on a longer metadata-management history, so first confirm current product naming and packaging in official documentation. The practical capabilities to look for are listed below.

| Capability | What it provides | Northstar example | Questions to ask in a trial |
|---|---|---|---|
| Metadata discovery | Automatic/batch collection of assets, schemas, lineage, ownership | Discover BigQuery `invoices` and `accounts` tables | Which sources are supported? How fresh is lineage? How are custom assets registered? |
| Business glossary / definitions | Curated terms and descriptions with owners | `recognized_revenue`, `active_customer`, `enterprise` | Who edits/approves terms? Can an agent cite the term version? |
| Tags and enrichment | Classification, quality, sensitivity, and business metadata | Mark credit limit column as restricted/Confidential | Can enrichment be automated? How are suggested tags reviewed? |
| Validated query patterns | Tested SQL or query contracts associated with assets | Revenue-by-region query that excludes tax | Are patterns enforced or advisory? How are they validated after schema change? |
| Context set | A packaged bundle of assets, definitions, and patterns for a workload | Finance analyst context set over `invoices` + definitions | How is membership/scoping governed? How is it retrieved by agents? |
| IAM integration | Access control over assets and context | Restricted dataset hidden from unauthorized role | Does agent retrieval and query execution both use caller identity? |
| Agent/tool interface | How an agent consumes catalog context | Tool call returns asset + definition + query pattern | Is there an MCP/API interface? What version and evidence are returned? |

### How context set assembly works conceptually

A context set is a packaging decision, not just a search result. To build one for Northstar:

1. Select the assets needed for a question class (for example `invoices` and `accounts` for revenue analysis).
2. Attach approved definitions for metrics and entity terms, each with an owner and version.
3. Attach validated query patterns for high-risk metrics so the agent does not invent joins or filters.
4. Declare the intended role and scope (Finance EMEA, Support all regions) and test which assets are visible.
5. Version the context set and re-run validation whenever a referenced table, column, or definition changes.

If the product treats context sets as advisory bundles that an agent may ignore, the evaluation should measure whether the agent actually used them. The golden question must inspect the route taken, not only the final number.

### Semantic definitions versus business glossary versus ontology

- **Glossary terms** explain meaning in human-readable language and connect terms to assets. They are excellent for discovery but usually do not enforce constraints or actions.
- **Validated query patterns** encode calculation logic for analytical questions and reduce SQL hallucination; they are closer to a semantic layer contract.
- **A formal ontology** adds typed relationships, constraints, and sometimes rules. A catalog may store ontology-like context, but do not assume OWL reasoning, SHACL-style validation, or operational actions unless documented.
- **Identity resolution** across CRM/ERP/support systems is usually a separate service. Catalog ownership metadata tells you who owns an asset; it does not resolve whether two customer records are the same legal entity.

### Google Cloud operating model and costs

- **Roles:** Google Cloud project/organization administrator, catalog administrator, data owner/steward, security administrator, and AI/agent owner.
- **Prerequisites:** BigQuery or other supported source, IAM and organization policies, appropriate API enablement, region selection, and any preview feature enrollment.
- **Cost signals:** BigQuery storage/query jobs, catalog API operations/storage, enrichment or metadata processing, document/AI processing services, and egress. Pricing and free-tier limits change; confirm in official pricing docs.
- **Operational tasks:** metadata freshness monitoring, glossary review, validation of query patterns on schema change, IAM negative tests, and context-set version management.

### How it compares

- **Versus dbt Semantic Layer:** dbt is a strong metric-definition authority close to transformation code; Google Knowledge Catalog is a catalog/context packaging layer over Google Cloud assets. A common architecture uses dbt to build models and metrics, then publishes metadata/definitions and validated query patterns into the catalog for agents.
- **Versus Snowflake Horizon/Cortex and Databricks Unity Catalog/Unity Ontology:** all three pair catalog governance with AI context in their own cloud. The main decision driver is where the governed data and identity live, plus how deep the ontology/agent features need to be. Use the same Northstar golden set to compare.
- **Versus Neo4j/graph context:** a catalog knows assets and definitions; a graph excels at entity paths. If your questions are "which accounts are linked through this contract and ticket?", expect to combine catalog context with a graph or operational ontology.

### Newcomer first-week path

Day 1: create a BigQuery dataset with synthetic accounts/invoices and see what metadata is discovered. Day 2: add owners, descriptions, and sensitivity tags. Day 3: define one metric term and one entity term. Day 4: author a validated revenue query pattern and package a context set for a Finance role. Day 5: query through the supported agent/API path, test a restricted IAM principal, change a column name to see validation warnings, and record the gaps.

## Data trace: BigQuery asset, glossary and context set

This synthetic trace follows a Google Cloud Knowledge Catalog-style flow. Product naming and feature availability have changed across releases; confirm current names and APIs in official documentation.

### Input

BigQuery synthetic tables (excerpt):

```sql
-- northstar.finance.invoices
invoice_id   account_id  amount    tax     status  posted_date  due_date
INV-1001     A-100       10000.00  1900.00 POSTED  2026-09-10   2026-10-10
INV-1002     A-100        5000.00   950.00 POSTED  2026-11-01   2026-12-01
INV-1004     A-300       20000.00  3800.00 POSTED  2026-10-01   2026-10-31
```

Curated metadata and definitions:

```json
{
  "assets": [
    {"id": "bigquery:northstar.finance.invoices", "owner": "Finance Data", "tags": ["finance", "invoice", "confidential"]},
    {"id": "bigquery:northstar.finance.accounts", "owner": "Master Data", "tags": ["account", "master"]}
  ],
  "business_definitions": [
    {"term": "recognized_revenue", "owner": "Finance", "definition": "Sum of posted invoice amounts excluding tax.", "source_asset": "bigquery:northstar.finance.invoices"},
    {"term": "active_customer", "owner": "Scoped", "note": "Finance 90-day invoice rule and Sales 180-day order rule both exist; query must request scope."}
  ],
  "validated_query_pattern": {
    "name": "revenue_by_region_quarter",
    "sql": "SELECT region, SUM(amount) AS recognized_revenue FROM northstar.finance.invoices WHERE status = 'POSTED' AND posted_date BETWEEN @quarter_start AND @quarter_end GROUP BY region",
    "required_parameters": ["quarter_start", "quarter_end"],
    "validated_on": "2026-12-21"
  }
}
```

### Intermediate

The catalog packages these assets and definitions into a context set for a specific workload. The intermediate artifact shows exactly what an agent is allowed to retrieve:

```json
{
  "context_set": "northstar.finance.emea_revenue",
  "version": "2026-12-21.1",
  "intended_callers": ["FinanceAnalyst"],
  "assets": [
    {"id": "bigquery:northstar.finance.invoices", "columns_exposed": ["invoice_id", "account_id", "region", "amount", "status", "posted_date", "due_date"]}
  ],
  "definitions": [
    {"term": "recognized_revenue", "version": "1.0.0", "owner": "Finance", "definition": "Sum of posted invoice amounts excluding tax."}
  ],
  "query_patterns": ["revenue_by_region_quarter"],
  "freshness": {"asset_snapshot": "2026-12-21T06:00Z", "validated_on": "2026-12-21"},
  "policy": {"iam_group": "northstar-finance-emea", "denied_for": ["RestrictedSupport"]}
}
```

The query pattern validation result for `2026 Q4` against synthetic rows, under the caller's EMEA identity:

```json
{
  "caller": "finance-analyst-emea",
  "context_set": "northstar.finance.emea_revenue",
  "pattern": "revenue_by_region_quarter",
  "parameters": {"quarter_start": "2026-10-01", "quarter_end": "2026-12-31"},
  "result": [{"region": "EMEA", "recognized_revenue": 5000.00}],
  "evidence": ["INV-1002"],
  "definition_used": "recognized_revenue@1.0.0"
}
```

### Output

```text
FinanceAnalyst answer:
EMEA recognized revenue for 2026 Q4 is USD 5,000.00 (INV-1002), using the validated
query pattern revenue_by_region_quarter and Finance definition recognized_revenue@1.0.0.
Tax is excluded and only POSTED invoices are included.

SupportAgent / RestrictedSupport negative test:
No business definition or query result is returned because the context set is not shared
with that principal. The catalog should not reveal restricted asset names or counts in the error.
```

When a column used by the pattern changes, the next validation run should produce a stale-context warning such as `{"pattern": "revenue_by_region_quarter", "status": "invalid", "reason": "column posted_date renamed"}` rather than silently generating wrong SQL. That warning is part of the output contract, not a cosmetic UI detail.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Tight integration with BigQuery and Google Cloud governance | Strongest inside Google Cloud; cross-cloud metadata needs connectors |
| Context sets and validated query patterns reduce SQL hallucination | Requires curation and maintenance as schemas/definitions change |
| Natural entry point for metadata discovery and ownership | Catalog metadata is not a full ontology; constraints/reasoning may be limited |
| IAM integration supports permission-aware access | Verify how context and query-pattern execution propagate identity |
| Managed service reduces operations | Preview/feature churn and naming changes require verification |

**Best at:** Google Cloud analytics teams wanting governed metadata plus curated context for agents. **Poor fit:** multi-cloud enterprises needing one portable RDF/OWL ontology, or operational action workflows.

## Limitations and risks

- **Product naming and maturity:** verify Knowledge Catalog vs adjacent service names and which capabilities are GA or preview.
- **Context freshness:** definitions and validated queries can drift from warehouses; establish validation tests.
- **Provenance:** glossary terms and asset lineage are not sentence-level document evidence.
- **IAM leakage:** context sets and query execution paths must be tested with restricted principals.
- **Lock-in:** context sets and catalog metadata may not export cleanly to another vendor.
- **Action safety:** catalog context is primarily read/analytics oriented; do not assume governed write actions.

## Interoperability

- **Export:** catalog APIs and metadata export; BigQuery DDL and SQL query patterns are portable; context-set packaging may be proprietary.
- **Standards:** Google Cloud APIs, IAM, SQL, OpenAPI/JSON where documented; RDF/OWL/SHACL support is not assumed.
- **Portability test:** export definitions and query pattern into Northstar JSON/SQL, compare expected results, and record lost ownership, freshness, and policy metadata.

## When to choose it

**Best fit:** organizations using BigQuery and Google Cloud that need a governed catalog, curated definitions, and validated query patterns for analytics agents.

**Poor fit:** enterprises needing deep operational ontology/actions or strict multi-vendor semantic portability.

**Procurement questions:** Which capabilities are GA? How are context sets assembled and consumed by agents? Are query patterns enforced or advisory? How is IAM enforced? What exports are supported?

**Acceptance checklist:** register assets; add definitions with owners; package context set; answer a metric question with definition citation; test restricted IAM; show stale warning after change.

## Practical verification and review

Compare the agent's answer against direct BigQuery SQL on synthetic data. Record the exact context set version, definition version, query pattern, and caller identity. Then break something intentionally — change a column name or add a conflicting definition — and verify the catalog surfaces a validation warning rather than silently returning a wrong answer.

## Common mistakes and trade-offs

- **Treating automatic metadata enrichment as approved semantics.** Machine-suggested descriptions need stewardship.
- **Allowing agents to bypass context sets.** Enforce tool design so they use governed assets.
- **Omitting owners on glossary terms.** Unowned definitions rot.
- **Assuming catalog lineage equals business provenance.** Lineage is technical; business provenance needs review.
- **Ignoring query-pattern maintenance.** Stale SQL templates are worse than no template.

## Exercises with expected outcomes

1. Create a business definition and a validated query pattern for Northstar revenue. **Expected:** result on synthetic data matches manual SQL and cites the definition.
2. Create a context set for a restricted role. **Expected:** unauthorized assets are absent from both retrieval and query execution.
3. Simulate a schema change and inspect validation. **Expected:** the query pattern or context set is flagged as stale or broken.

## Summary

Google Cloud Knowledge Catalog is a metadata aggregation and context-enrichment layer for Google Cloud analytics, with context sets and validated query patterns intended to ground agents. It is valuable for BigQuery-centric governance and reduces SQL hallucination, but it is not a full portable ontology or governed action platform. Newcomers should focus on ownership, validation, IAM enforcement, and context freshness.

## References

- **[PROD-GCP-KNOWLEDGE-CATALOG]** Google Cloud, *Knowledge Catalog and Google Cloud documentation*, https://cloud.google.com/knowledge-catalog and https://cloud.google.com/docs.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.
