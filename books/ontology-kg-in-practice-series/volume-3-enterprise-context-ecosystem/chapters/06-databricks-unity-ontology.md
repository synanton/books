# Databricks Unity Ontology and Unity Catalog

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain what Databricks Unity Catalog and Unity Ontology contribute to an enterprise context architecture;
- distinguish catalog governance from semantic/ontology modeling;
- describe the main concepts: domains, pages, typed pages, snippets, draft/publish, and MCP exposure;
- run a newbie-oriented, documented exploration and a portability check.

Prerequisites are Chapters 1–5 and basic familiarity with a lakehouse or SQL warehouse.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | Databricks Unity Catalog and Unity Ontology (Databricks) |
| Category | Data-platform context, catalog, governed ontology/knowledge assets |
| Target users | Data architects, governance teams, analytics engineers, AI/agent developers on Databricks |
| Primary use cases | Governed definitions and context attached to tables, domains, pages, and knowledge assets; exposing curated context to agents through MCP |
| Deployment | Databricks managed cloud workspace; account and region qualifications apply |
| Maturity | Catalog is established; Unity Ontology capabilities and packaging must be checked against current account/region release notes. Treat preview labels as binding. |
| Official links | Product: https://www.databricks.com/ ; Docs: https://docs.databricks.com/ ; Unity Catalog docs: https://docs.databricks.com/aws/en/data-governance/unity-catalog/ |
| Checked | 2026-12-21; status must be revalidated before publication |

**Newbie translation:** Unity Catalog is the governed inventory for data assets; Unity Ontology extends the platform's context story by attaching structured business knowledge and curated pages to those governed assets, so an agent can retrieve approved definitions rather than guess.

## The problem it solves

Databricks customers already store tables, views, notebooks, models, and lineage in Unity Catalog. Yet an LLM answering a question about "net revenue" or "enterprise account" still lacks reliable definitions, relationship semantics, and curated context. Unity Ontology addresses the gap inside the lakehouse governance boundary: context is attached to owned assets, edited by stewards, published deliberately, and exposed to agents through governed interfaces.

It complements rather than replaces the warehouse, catalog lineage, and semantic query layers. It is not a general-purpose OWL reasoner, and it does not remove the need for identity resolution across CRM/ERP systems.

## Conceptual model

![Figure 6.1 — Unity Ontology conceptual model](../../shared/diagrams/build/v3-databricks-unity-ontology.svg)

*Figure 6.1. Catalog assets, domains, pages, typed pages, snippets, governance, and agent exposure in the Databricks context pattern. Source: `shared/diagrams/v3-databricks-unity-ontology.dot`.*

| Concept | Role | Newbie explanation |
|---|---|---|
| Catalog and schema | Data asset namespace with permissions and lineage | Where tables and models live |
| Domain | Organizational grouping for ownership and context | A business area such as Finance or Sales |
| Page | Curated explanatory knowledge | A wiki-like page attached to governed assets |
| Typed Page | Page with a structured type and fields | A definition/entity/process page an agent can interpret more reliably |
| Snippet | Reusable piece of context embedded elsewhere | A short approved definition kept in one place |
| Draft / Publish | Review workflow | Changes are staged, reviewed, then made authoritative |
| MCP exposure | Agent tool/resource access | Way for an agent client to retrieve approved context |

Main verbs are attach, author, type, review, publish, search, retrieve, and expose. Identity and permissions are inherited from the Databricks account and workspace model, with domain/page ownership supplementing asset grants. Provenance is strongest at the catalog asset and published-version level; sentence-level evidence from external documents still requires upstream capture.

## Architecture and components

- **Control plane:** Unity Catalog governance, domains, asset ownership, draft/publish state, permissions, and policy configuration.
- **Data plane:** lakehouse tables/views, query engines, context retrieval, and MCP serving.
- **Ingestion path:** primarily metadata and curated content from Databricks assets; external documents and SaaS context need connectors or authored pages.
- **Interfaces:** SQL/API access to catalog metadata, UI browsing, and MCP tools/resources for agent clients. The exact tool inventory is product-version dependent.
- **Dependencies:** account/workspace configuration, region availability, enabled features, and agent runtime that supports MCP.

An engineering question to ask: which context lives in Unity Ontology pages versus a dbt semantic layer or external ontology? Avoid duplicating definitions in multiple places without a designated authority.

## Feature walkthrough

A documented evaluation sequence (labels must be checked in the current UI):

1. Choose a small domain, such as Northstar Finance, and identify two or three certified tables.
2. Create or inspect a domain and confirm ownership and grants.
3. Author a page defining "active customer" and link it to the relevant assets.
4. Convert or create a typed page so fields such as definition, owner, effective date, and source asset are structured.
5. Reuse a snippet for a shared dimension definition (for example, fiscal quarter).
6. Keep changes in draft, review with a domain steward, then publish.
7. Expose the context through the documented MCP interface to a test agent client.
8. Ask the agent a question and inspect which page/version it retrieved.
9. Revoke or unpublish the page and confirm the agent loses access.

Each step has a governance boundary: authoring is control plane; retrieval is data plane; publication is the promotion gate. The negative step (9) is essential.

## Quick start: first useful result

**Status:** Documented walkthrough; not independently executed for this draft. Requires a Databricks account and workspace; charges may apply for compute and feature usage. Check region, feature enablement, and permissions before starting.

**Prerequisites:** Databricks workspace with Unity Catalog enabled; permission to create/edit pages or a sandbox catalog; a supported agent client for MCP testing; synthetic data only.

1. Follow the official Unity Catalog and Unity Ontology documentation linked above; do not paste production data.
2. Create a sandbox catalog/schema with one synthetic table, such as `northstar.finance.invoices`.
3. Create a page for the metric definition "recognized revenue," including formula, grain, filters, owner, and source table.
4. Convert it to the documented typed-page form if available; add a snippet for "fiscal quarter."
5. Publish only after a second reviewer checks the wording against the table and metric definition.
6. Connect the documented MCP endpoint/tool to your agent client using least-privilege credentials stored in a secret manager.
7. Ask: *"Define recognized revenue and list its source table."* Verify the answer includes the published definition and asset reference.
8. Test a restricted role that should not see the page and confirm retrieval is denied.
9. **Cleanup:** delete or archive sandbox tables/pages, revoke test credentials, stop any SQL warehouse or compute, and remove test agent configuration.

**Expected result:** the agent answers from the published page and shows the evidence/asset reference, while the denied role sees nothing. A failure to enforce the negative test is a blocker.

**Common errors:** missing workspace feature enablement; MCP client misconfiguration; publishing while a draft remains the visible version; permissions inherited from a broader group; stale page after metric change.

## Worked use case

Northstar Finance owns the invoice table and defines `recognized_revenue`. Sales owns CRM opportunities. A Finance Analyst asks an agent for EMEA revenue by quarter; the agent retrieves the published typed page and source asset, uses the semantic query path, and returns the definition and table lineage. The page states Finance's definition; Sales' "active customer" definition is a separate page with explicit conflict resolution pointing to the governed enterprise definition. A Support Agent is denied access to contract pricing pages. An update to the revenue definition goes through draft, review by Finance steward, publish, and a version note.

**Result:** context is attached to governed assets and exposed under platform permissions. **Gap:** if Northstar needs cross-system canonical customer IDs, actions, or export to another ontology platform, those remain separate engineering work.

## Newcomer deep dive

The following table maps what a newcomer configures in Databricks to the context capability it provides. Use it when running the quick start or interviewing a Databricks team.

| Setup step | What you configure | Why it matters for context | Newbie tip |
|---|---|---|---|
| Catalog and schema | Namespace, owner, grants, tags | Gives context a stable asset target and lineage | Start with one sandbox schema; do not model the whole lakehouse |
| Domain | Business grouping and ownership | Connects technical assets to a domain steward | Ask who approves definitions in that domain before creating pages |
| Page | Explanatory prose attached to assets | Gives users and agents readable business knowledge | Keep one page per concept or decision; link rather than copy |
| Typed Page | Structured fields such as definition, owner, effective date, source | Makes context machine-interpretable and consistent | Confirm the current typed-page schema in your workspace |
| Snippet | Reusable approved fragment | Prevents conflicting copies of a shared definition | Use for cross-domain dimensions, not for whole policies |
| Draft / publish | Review state and published version | Separates proposals from authoritative context | Test that draft pages are not returned to agents |
| MCP exposure | Tool/resource access for agent clients | Lets agents retrieve context under platform permissions | Start read-only; log query and evidence IDs |
| Catalog lineage | Table/view/column relationships | Supports impact analysis when an upstream table changes | Lineage is technical provenance, not sentence-level evidence |

### Open-source branch versus managed experience

The product brief distinguishes an **OSS branch** of the ontology component from the managed workspace experience. Treat this as a planning question to verify in current documentation and repositories: Which component is open source? Can it run locally or outside Databricks? Does it offer the same typed-page, permission, and MCP behavior? Is the branch a development surface, a portability mechanism, or a separate release? Do not assume parity, and do not assume that a local branch can export managed-page permissions or domain ownership. A practical test is to represent one Northstar definition locally, import or author it in a sandbox workspace, and record which fields and governance states survive in each direction.

### Operating model, roles, and cost signals

- **Roles to involve:** Databricks account/workspace administrator, Unity Catalog data steward, domain owner, security/governance reviewer, and agent application owner.
- **Deployment prerequisites:** UC-enabled workspace, supported region, required feature enablement, SQL warehouse or compute for queries, and secret-managed credentials for MCP clients.
- **Likely cost drivers:** SQL warehouse/compute for retrieval and testing, context/AI feature SKUs if separately metered, storage, and engineering time for page stewardship and agent integration. Confirm with the account team; prices vary by cloud, region, and contract.
- **Operational tasks:** page review cadence, definition-to-query consistency checks, permission tests, MCP tool versioning, lineage monitoring, and export validation.

### How it compares

- **Versus Snowflake Horizon/Cortex:** Databricks attaches context to Unity Catalog assets and domains; Snowflake emphasizes Horizon governance plus semantic views and Cortex services. Choose primarily by where your governed data and AI workloads live, then test the other product's weaker areas (identity, ontology depth, actions, export).
- **Versus dbt Semantic Layer:** dbt is strongest for metric definitions and joins in code; Unity Ontology pages are strongest for readable, governed context attached to catalog assets. Use dbt as metric authority and reference its metrics from pages instead of duplicating formulas.
- **Versus Palantir Foundry Ontology:** Foundry is an operational object/link/action platform; Unity Ontology/Catalog is a lakehouse-governed context layer. If your problem is governed workflow actions, evaluate Foundry or a separate action service before assuming pages provide operational safety.

### Newcomer first-week path

Day 1: create a sandbox catalog with one synthetic table and read its lineage. Day 2: create a domain and an owner. Day 3: write a draft page for recognized revenue with source asset and formula. Day 4: convert to a typed page, add a snippet, and test review/publish. Day 5: connect one MCP client, ask one question, run the denied-role test, and export the page. Record each result in the Chapter 5 template.

## Data trace: catalog asset, typed page and MCP evidence

This synthetic trace follows a documented Databricks-style workflow; field names and UI/MCP shapes are illustrative and must be checked against the current workspace version.

### Input

`northstar.finance.invoices` (excerpt):

```csv
invoice_id,account_id,amount,tax,currency,status,posted_date,due_date
INV-1001,A-100,10000.00,1900.00,USD,POSTED,2026-09-10,2026-10-10
INV-1002,A-100,5000.00,950.00,USD,POSTED,2026-11-01,2026-12-01
INV-1003,A-200,7000.00,1330.00,USD,OPEN,2026-08-15,2026-09-15
```

Steward-authored draft page (conceptual YAML representation):

```yaml
domain: Finance
page: recognized_revenue
type: MetricDefinition
fields:
  definition: "Sum of posted invoice amounts excluding tax."
  formula: "sum(amount) where status = POSTED"
  owner: "Finance"
  effective_date: "2026-11-01"
  source_asset: "northstar.finance.invoices"
linked_snippet: fiscal_quarter
review_state: draft
```

### Intermediate

After review and publish, the typed page and its asset linkage are represented as a published record:

```json
{
  "page_id": "finance.recognized_revenue",
  "page_type": "MetricDefinition",
  "domain": "Finance",
  "version": 3,
  "status": "published",
  "fields": {
    "definition": "Sum of posted invoice amounts excluding tax.",
    "formula": "sum(amount) where status = POSTED",
    "owner": "Finance",
    "effective_date": "2026-11-01",
    "source_asset": "northstar.finance.invoices",
    "source_columns": ["amount", "status", "posted_date", "account_id"]
  },
  "linked_snippet": "fiscal_quarter",
  "permissions": {"viewers": ["FinanceAnalyst", "FinanceManager"]},
  "published_at": "2026-12-21T09:00:00Z"
}
```

An MCP-style retrieval call from an authorized agent client returns the page, version and asset link rather than an untracked summary:

```json
{
  "tool": "get_context_page",
  "arguments": {"query": "recognized revenue definition", "domain": "Finance", "asset": "northstar.finance.invoices"},
  "result": {
    "page_id": "finance.recognized_revenue",
    "version": 3,
    "status": "published",
    "definition": "Sum of posted invoice amounts excluding tax.",
    "owner": "Finance",
    "source_asset": "northstar.finance.invoices",
    "linked_snippet": {"name": "fiscal_quarter", "definition": "Fiscal quarter is derived from the calendar quarter per Finance calendar."}
  }
}
```

### Output

Authorized agent answer:

```text
Recognized revenue is defined by Finance as the sum of posted invoice amounts excluding tax.
Definition version: 3 (effective 2026-11-01).
Source asset: northstar.finance.invoices.
Formula: sum(amount) where status = POSTED.
For EMEA on 2026-12-21 the value is USD 15,000.00 from INV-1001 and INV-1002.
```

Denied or unapproved-version check:

```json
{
  "caller": "test-user-without-Finance-domain-grant",
  "request": "recognized revenue definition",
  "result": {"status": "denied", "content": null, "reason": "no domain/page permission"}
}
```

A new draft version (`version: 4`, `status: draft`) must not be returned to agents until published. If the page is exported to JSON, definition text and owner survive; domain ACLs, draft state, typed-page schema and UI linkage are platform-specific and must be listed as portability losses.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Context sits beside governed data assets, ownership, and lineage | Strongest inside Databricks; portability outside the platform must be verified |
| Steward-friendly authoring and draft/publish workflow | Not a full formal ontology/reasoner; constraint depth depends on product capability |
| Reduces context fragmentation for lakehouse agents | Feature availability, naming, and MCP details change quickly; preview boundaries matter |
| Permission model reuses account/workspace governance | Cross-system identity resolution and external document provenance remain customer responsibilities |
| Newbie-friendly: pages are readable before they become typed | Risk of documenting definitions that drift from actual SQL models without tests |

**Best at:** governed knowledge attached to lakehouse assets and exposed to agents in the same ecosystem. **Does not attempt to solve:** universal enterprise identity, all operational actions, or vendor-neutral ontology exchange.

## Limitations and risks

- **Maturity:** confirm whether typed pages, MCP tools, or ontology features are GA, preview, or region-limited on your account.
- **Lock-in:** typed pages and domain context are platform-specific; export may be lossy.
- **Definition drift:** a published page can diverge from the SQL/dbt implementation unless linked to tests and reviewed on change.
- **Permissions:** test object-level and row-level behavior; catalog grants do not automatically imply row filters on every retrieval path.
- **Provenance:** page-level citations do not replace sentence-level evidence for external documents.
- **Scale/cost:** MCP retrieval adds compute and latency; budget for warehouse use.
- **Action safety:** do not confuse read-only context retrieval with governed writes; Databricks jobs or applications performing writes need separate authorization and audit.

## Interoperability

- **Export:** catalog metadata via APIs; page content as text/structures; typed pages may not have a standard lossless export. Verify what is machine-readable.
- **Standards:** SQL, Unity Catalog REST APIs, MCP; RDF/OWL/SHACL are not the native representation unless the product explicitly supports them.
- **Portability test:** export one definition and its metadata, map to JSON or RDF in the Northstar example, and record lost fields (ownership, draft state, permissions, snippet links).
- **Alternative consumer:** a second MCP-capable agent client should be able to retrieve the same page if tools and auth permit; that tests protocol, not semantic portability.

## When to choose it

**Best fit:** organizations already standardizing data and AI on Databricks that want context next to governed assets with steward workflows and MCP access.

**Poor fit:** heterogeneous multi-cloud estates needing vendor-neutral ontology exchange, deep formal reasoning, or operational actions across non-Databricks systems.

**Questions for procurement:** Which capabilities are GA in our region? What is the typed-page schema? How are page versions and permissions exposed through MCP? What can be exported? How are page definitions tested against actual data?

**Acceptance checklist:** create one draft, review/publish; prove one allowed and one denied retrieval; show evidence and version in output; export content; document at least one limitation.

## Practical verification and review

A useful verification is to compare the page definition with the actual SQL result on a synthetic table. If the page says revenue excludes tax but the query includes tax, the context is wrong even if the page is "published." Record the reviewer, date, version, and test query. For the newbie, this demonstrates that governance workflows do not replace semantic testing.

## Common mistakes and trade-offs

- **Publishing prose without linking it to a query or model.** Context should be testable.
- **Assuming catalog lineage equals derivation provenance.** Lineage shows table flow, not sentence-level support.
- **Duplicating dbt metric definitions in pages.** Keep one authority and link to it.
- **Using a service identity for retrieval.** Propagate the user's identity to test leakage.
- **Treating a draft as visible to agents.** Verify draft/publish enforcement.

## Exercises with expected outcomes

1. Author a typed page for Northstar's "active customer" conflict with fields for Finance and Sales definitions. **Expected:** both are visible with owners and an explicit canonical resolution.
2. Ask the same question with two roles. **Expected:** one role receives the page; the other is denied, with an auditable reason.
3. Export the page content and map it to the Northstar JSON context structure. **Expected:** definition text and owner survive; permissions and draft workflow are identified as non-portable.

## Summary

Databricks Unity Ontology and Unity Catalog bring governed context close to lakehouse assets through domains, pages, typed pages, snippets, draft/publish workflows, and MCP exposure. They are a strong fit for Databricks-centric enterprises and newcomers who want readable definitions beside data, but they do not replace cross-system identity resolution, formal ontology reasoning, or portable export. Test maturity, permissions, provenance, and portability before adoption.

## References

- **[PROD-DATABRICKS-UC]** Databricks, *Unity Catalog documentation*, https://docs.databricks.com/aws/en/data-governance/unity-catalog/.
- **[PROD-DATABRICKS-ONTOLOGY]** Databricks, *official product and documentation portal*, https://www.databricks.com/ and https://docs.databricks.com/.
- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.
