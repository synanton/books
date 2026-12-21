# Snowflake Horizon Context, Business Ontology, and Cortex

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain Snowflake Horizon Catalog, semantic views, Business Ontology, Cortex Analyst, and Cortex Agents in the context architecture;
- distinguish a metric question from an ontology question using Northstar examples;
- describe how governance, definitions, and agent retrieval fit together in Snowflake;
- evaluate strengths, trade-offs, and portability for newcomers.

Prerequisites are Chapters 1–5 and basic SQL knowledge.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | Snowflake Horizon Catalog/Context, semantic views, Business Ontology, Cortex Analyst, Cortex Agents (Snowflake) |
| Category | Data-platform context, semantic governance, managed AI/agent services |
| Target users | Data and analytics engineers, governance teams, AI engineers on Snowflake |
| Primary use cases | Governed metric definitions, semantic views, business context, natural-language analytics, agent access under Snowflake governance |
| Deployment | Snowflake-managed cloud; account edition/region and feature availability vary |
| Maturity | Horizon Catalog and Cortex capabilities have mixed GA/preview status by feature and region; Business Ontology naming/status must be verified in official docs |
| Official links | Docs: https://docs.snowflake.com/ ; Horizon: https://docs.snowflake.com/en/user-guide/snowflake-horizon ; Cortex Agents: https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents |
| Checked | 2026-12-21; revalidate before publication |

**Newbie translation:** Snowflake combines a data catalog, a way to define trusted business semantics and queries, and AI services that let users ask questions in natural language. Horizon provides governance and context; semantic views and Business Ontology describe what terms mean; Cortex Analyst and Agents use those definitions to answer or act.

## The problem it solves

Snowflake users can store massive amounts of data, but raw tables do not tell an LLM what "net revenue," "active account," or "enterprise segment" means, nor which joins avoid double-counting. If every user or agent writes its own SQL, definitions drift and governance is bypassed. Snowflake's context capabilities put curated semantics and business definitions into the governed data platform and let Cortex services consume them with access controls.

They complement dbt or other transformation tooling: dbt may build modeled tables and metrics, while Snowflake governs data access and may host semantic views or ontology definitions. They do not eliminate the need to decide which system is authoritative for each definition.

## Conceptual model

![Figure 7.1 — Snowflake Horizon, semantic views, Business Ontology, and Cortex](../../shared/diagrams/build/v3-snowflake-horizon-cortex.svg)

*Figure 7.1. Governed data, semantic definitions, business context, and Cortex query/agent paths in Snowflake. Source: `shared/diagrams/v3-snowflake-horizon-cortex.dot`.*

| Concept | Newbie explanation | Main question |
|---|---|---|
| Horizon Catalog / governance | Inventory, lineage, tags, policies, and discovery over Snowflake objects | What data exists and who may use it? |
| Semantic view | Defined dimensions, facts, metrics, and relationships over tables/views | What does a metric mean and how is it computed? |
| Business ontology / context | Curated business concepts, definitions, and relationships exposed to AI services | What do these terms mean and how do they relate? |
| Cortex Analyst | Natural-language-to-SQL service grounded in semantic definitions | How do I answer a metric question reliably? |
| Cortex Agents | Orchestration over tools, search, and data services under Snowflake governance | How does an agent use context and tools? |
| Cortex Search/Search services | Retrieval over documents/text where configured | What does the policy/document say? |

Verbs: govern, tag, define, validate, ask, retrieve, orchestrate, explain. Identity flows from Snowflake roles and policies; provenance includes object lineage and query history, while document-level evidence needs explicit retrieval metadata.

## Architecture and components

- **Control plane:** role-based access control, masking/row policies, tags, semantic view definitions, business ontology curation, and agent configuration.
- **Data plane:** tables/views, query engine, Cortex managed services, search, and agent execution.
- **Ingestion path:** Snowflake native tables, stages, shares, streams/tasks, external tables, and document ingestion for search.
- **Interfaces:** SQL, Snowflake REST APIs, Cortex Analyst APIs, Cortex Agents, and MCP/SDK integration where supported.
- **Dependencies:** account edition, enabled Cortex features, region, cross-region inference settings, and network policies.

Key boundary: semantic views are reliable for analytical metric questions; ontology/business context is needed for entity meanings and relationships; Cortex Search handles unstructured retrieval; agents need explicit tool and policy design for actions.

## Feature walkthrough

A documented evaluation sequence (verify current UI labels):

1. Identify a certified table and define a semantic view with a fact, dimensions, and one metric such as `net_revenue`.
2. Test a metric question through the documented Cortex Analyst interface.
3. Add a business definition for "enterprise account" and link it to the relevant entities.
4. Ask an ontology-style question: *"Which contracts belong to the account that owns this invoice?"* Observe whether the product answers through defined relationships, semantic joins, or generic SQL generation.
5. Add a document source to Cortex Search for a policy and ask a policy question.
6. Use a Cortex Agent with the data/semantic tool and search tool; inspect the tool trace.
7. Test with a role that has row-level restrictions and verify the answer respects policy.
8. Review lineage/query history and note which evidence is preserved.

## Quick start: first useful result

**Status:** Documented walkthrough; not independently executed for this draft. Requires a Snowflake account; compute and Cortex usage may incur charges. Check region, edition, cross-region settings, and feature availability.

**Prerequisites:** synthetic database/schema; role able to create views and use Cortex features; least-privilege test role; no production data.

1. Create a sandbox database with a synthetic `invoices` table (account_id, invoice_id, amount, tax, currency, posted_date, region).
2. Follow official docs to create a semantic view exposing `recognized_revenue` excluding tax and dimensions for region and posted quarter.
3. Ask Cortex Analyst: *"What was recognized revenue by region last quarter?"* Verify the generated query uses the semantic view and excludes tax.
4. Create a restricted role that can see only one region via a row access policy; ask the same question and verify filtering.
5. If available in your account, add a Business Ontology entry defining "enterprise account" and test whether an agent cites the definition.
6. Add a synthetic policy document to Cortex Search and ask: *"What is the approval threshold for a goodwill credit?"*
7. **Cleanup:** drop sandbox database and semantic objects, remove the test role/policy, remove documents from search, and suspend any warehouses created for the test.

**Expected result:** metric answer matches manual SQL; restricted role sees only permitted rows; document answer cites the policy chunk; definition answers identify whether they came from ontology/context or inference.

**Common errors:** metric includes tax due to missing filter; role has broader inherited grants; Cortex feature unavailable in region; semantic view not linked to agent tool; search returns superseded policy version.

## Worked use case

Northstar Finance asks for quarterly revenue by region; Cortex Analyst uses the semantic view and produces a governed query. Sales asks "which enterprise accounts have overdue invoices but no open ticket?" This is not just a metric: it requires account/customer identity, invoice/ticket relationships, and an ontology or validated relationship model. If the semantic view contains the needed joins, the agent can answer with SQL; otherwise the agent must call a separate context or graph service. A steward updates the definition of "overdue" and the team tests both the metric and the relationship question to see which path used which definition.

**Newbie lesson:** a semantic layer excels at consistent metrics; it does not automatically provide a complete operational ontology. Verify the product path for each question type.

## Newcomer deep dive

Snowflake is easiest to understand by separating the data, the definition, and the AI consumer.

| Layer | Snowflake constructs to inspect | Question it answers | Verify before relying on it |
|---|---|---|---|
| Data and governance | Databases, schemas, tables/views, tags, lineage, masking policies, row access policies | What data exists, who owns it, and who may see which rows/fields? | Policy behavior through every Cortex tool path, not only direct SQL |
| Analytical semantics | Semantic views: facts/measures, dimensions, entities, relationships, metrics | What does revenue mean, at what grain, with which joins? | Whether all joins avoid fan-out; whether the view version is pinned in agent traces |
| Business context | Business Ontology entries/concepts and Horizon context features | What do terms such as enterprise account or active customer mean and relate to? | GA/preview status, supported entity types, how context is linked to assets |
| Analytical Q&A | Cortex Analyst and verified query patterns | How does a natural-language metric question become governed SQL? | Tax/exclusion rules, time filters, and explanation of the SQL used |
| Agent orchestration | Cortex Agents with tools, search, and guardrails | How does an agent combine structured data, documents, and definitions? | Tool allow-list, least-privilege roles, traces, and policy enforcement |
| Document retrieval | Cortex Search services and indexed documents | What policy, contract, or wiki passage supports the answer? | Source version, effective date, chunk citations, and access filtering |
| Operations | Query history, account usage, resource monitors, roles | Who asked what, at what cost, and was policy applied? | Retention, audit export, and alerting on policy or freshness failures |

### Routing different question types

A useful design exercise is to map each Northstar question to the Snowflake capability that should answer it:

1. **"Recognized revenue by region last quarter?"** → semantic view metric + Cortex Analyst. Evidence: SQL, metric definition/version, source objects.
2. **"Which enterprise accounts have overdue invoices?"** → semantic view if the join is governed, otherwise a validated relationship service or ontology context. Evidence: account set, overdue definition, scope.
3. **"What is the credit approval threshold?"** → Cortex Search over the approved policy document + policy metadata. Evidence: policy chunk, version/effective date.
4. **"Issue a USD 120 goodwill credit."** → not a natural-language analytics query. It needs a typed action service with approval, idempotency, and audit, even if the agent runs in Cortex Agents.

Writing this routing table before configuring the product prevents a common failure: expecting one agent or semantic view to solve metric, document, relationship, and action questions with equal reliability.

### Semantic views versus Business Ontology versus dbt

- **Semantic views** are closest to a governed analytical contract. They let you expose dimensions, facts, and metrics over tables/views without sending every user to raw SQL. Check whether the product supports verified queries, synonyms, and relationship definitions in your edition.
- **Business Ontology/context** supplies curated business concepts and definitions for AI consumers. It is not automatically a formal OWL ontology with reasoners, nor a replacement for canonical identity across CRM/ERP. Ask how concepts are versioned, who approves them, and how an agent cites the definition it used.
- **dbt Semantic Layer** can coexist with Snowflake. Many teams define transformations and metrics in dbt, materialize tables in Snowflake, and expose a semantic view or Cortex service on top. Choose one authority for each metric and record the mapping; do not let a dbt metric and a semantic view diverge silently.

### Deployment, cost, and roles

- **Roles:** account administrator, security administrator, data steward/owner, analytics engineer, AI/agent owner, and a restricted test role for permission-negative tests.
- **Feature prerequisites:** check Snowflake edition, region, cross-region inference settings, network policies, and whether Cortex features are enabled; Business Ontology naming and availability may lag planning briefs.
- **Cost signals:** warehouse compute per query, Cortex feature consumption/credits, cross-region data transfer/inference where applicable, and storage. Agent use can multiply warehouse/Cortex usage, so set resource monitors and budgets before a pilot.
- **Operational tasks:** semantic view tests after schema changes, verified query review, policy tests through every tool, freshness checks, and monitoring of agent traces.

### How it compares

- **Versus Databricks Unity Ontology/Catalog:** Snowflake is strong where analytics and AI stay near Snowflake tables and roles; Databricks is strong where Unity Catalog and lakehouse assets are already the governance center. Evaluate both with the same Northstar golden set, not with product demos on different data.
- **Versus Fabric IQ/Power BI:** Fabric ontology reuses Power BI semantic models; Snowflake semantic views reuse Snowflake objects. Fit usually follows the organization's existing analytics platform and identity model.
- **Versus Neo4j/operational ontology:** Snowflake semantic views are analytical; deep multi-hop relationship queries, graph paths, and governed business actions usually need a graph/ontology or action service. Snowflake may still be the source-of-truth system behind those layers.

### Newcomer first-week path

Day 1: inspect one table's lineage, tags, and grants in Horizon. Day 2: build a semantic view with one fact, two dimensions, and one metric. Day 3: ask Cortex Analyst a metric question and compare the generated SQL with manual SQL. Day 4: add a restricted role and test the same question; inspect query history. Day 5: add a synthetic policy document to Cortex Search and test a cited answer. Optionally test a Business Ontology entry if available, and record its maturity status.

## Data trace: semantic view question versus ontology question

This synthetic trace illustrates Snowflake's analytical path; SQL syntax is a sketch and exact semantic-view/Cortex syntax must be verified in current documentation.

### Input

Semantic definition (illustrative):

```sql
-- Sketch only: verify current Snowflake semantic view syntax.
CREATE OR REPLACE SEMANTIC VIEW northstar.finance.revenue_semantics
  TABLES (invoices AS northstar.finance.invoices)
  DIMENSIONS (
    region AS invoices.region,
    invoice_status AS invoices.status,
    posted_date AS invoices.posted_date
  )
  METRICS (
    recognized_revenue AS SUM(CASE WHEN invoice_status = 'POSTED' THEN amount ELSE 0 END)
  );
```

Source rows (excerpt):

```csv
invoice_id,account_id,region,amount,tax,status,posted_date,due_date
INV-1001,A-100,EMEA,10000.00,1900.00,POSTED,2026-09-10,2026-10-10
INV-1002,A-100,EMEA,5000.00,950.00,POSTED,2026-11-01,2026-12-01
INV-1003,A-200,EMEA,7000.00,1330.00,OPEN,2026-08-15,2026-09-15
INV-1004,A-300,APAC,20000.00,3800.00,POSTED,2026-10-01,2026-10-31
```

Role context: `FinanceAnalyst` has EMEA row access; a Finance-only semantic view grant is denied to `SupportAgent`.

### Intermediate

For **"What is recognized revenue by region for 2026 Q4?"**, Cortex Analyst should resolve the question against the semantic view, generate SQL using the metric definition, and return structured evidence:

```json
{
  "question": "recognized revenue by region for 2026 Q4",
  "semantic_view": "northstar.finance.revenue_semantics",
  "definition_used": {
    "metric": "recognized_revenue",
    "owner": "Finance",
    "formula": "SUM(CASE WHEN status = 'POSTED' THEN amount ELSE 0 END)",
    "excludes_tax": true
  },
  "compiled_query_semantics": "group by region; filter posted_date in 2026-10-01..2026-12-31",
  "result_rows": [
    {"region": "EMEA", "recognized_revenue": 5000.00},
    {"region": "APAC", "recognized_revenue": 20000.00}
  ],
  "policy": {"caller": "FinanceAnalyst", "row_filter": "region = EMEA", "visible_rows": [{"region": "EMEA", "recognized_revenue": 5000.00}]},
  "status": "verified_metric_answer"
}
```

For a **relationship/ontology question** — *"Which enterprise accounts have overdue invoices and an open ticket?"* — the semantic view alone is insufficient unless the approved model includes that relationship. The trace must show whether the join came from the semantic view or another context service:

```json
{
  "question_type": "relationship-and-ontology",
  "metric_value": 7000.00,
  "semantic_contribution": ["overdue_balance = 7000.00", "evidence INV-1003"],
  "relationship_contribution": [
    {"from": "INV-1003", "relation": "billed_to", "to": "A-200", "source": "approved semantic join or graph service"},
    {"from": "T-1", "relation": "concerns", "to": "A-200", "source": "approved relationship context"}
  ],
  "definition_used": "open invoice amount excluding tax where due_date < as_of",
  "unresolved": ["enterprise-account definition requires Sales/Finance scope"]
}
```

A Cortex Search/agent question over a synthetic policy document returns a passage plus version:

```json
{
  "source": "data/policy_credit.txt",
  "version": "2026-11-01",
  "chunk": "A goodwill credit up to USD 100 may be proposed by a support agent and requires Finance Manager approval.",
  "permission": {"role": "SupportAgent", "allowed": true}
}
```

### Output

```text
Metric answer (FinanceAnalyst, EMEA filter applied):
Recognized revenue for EMEA in 2026 Q4 is USD 5,000.00 (INV-1002), using Finance
recognized_revenue, which excludes tax and counts only POSTED invoices.

Denied variant (no Finance semantic-view grant):
The question cannot be answered from the governed semantic view; the caller has no grant.
No row values or underlying table names are returned.

Relationship answer:
Overdue balance for A-200 is USD 7,000.00 (INV-1003). The invoice is billed to A-200,
and open ticket T-1 concerns A-200. The "enterprise account" label is not asserted
because Finance and Sales definitions differ; scope is required.

Policy answer:
A support agent may propose a goodwill credit up to USD 100; above that, Finance
Manager approval is required (policy version 2026-11-01).
```

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Governance and semantics close to the data; less movement | Strongest inside Snowflake; external context needs integration |
| Natural-language analytics grounded in semantic views | Semantic views are mainly analytical; operational entities/actions need more |
| Role-based policies and masking are native | Must verify Cortex service respects all policies in every tool path |
| Managed experience speeds first useful result | Feature status, pricing, and region vary; preview features change |
| Documented lineage/query history aids audit | Sentence-level evidence and ontology reasoning may be limited |

**Best at:** Snowflake-centric analytics and governed Q&A over metrics and documents. **Not a substitute for:** cross-system identity resolution, full operational ontology/action governance, or vendor-neutral export.

## Limitations and risks

- **Feature status:** Business Ontology and some agent capabilities may be preview or limited; verify GA status and region.
- **Semantic depth:** metrics and dimensions are not the same as arbitrary ontology constraints or actions.
- **Policy propagation:** test row/column policies through Cortex Analyst/Agents, not only direct SQL.
- **Cost:** Cortex and warehouse compute charges can grow with agent usage; monitor.
- **Portability:** semantic views, ontology entries, and agent configurations may not export losslessly.
- **Freshness:** materialized/semantic definitions can lag source updates; state refresh contracts.

## Interoperability

- **Export:** SQL and semantic view definitions (as DDL/API objects), lineage metadata; business ontology export depends on feature implementation.
- **Standards:** SQL, Snowflake REST APIs, Cortex APIs, MCP/SDK support where documented.
- **Portability test:** reimplement one semantic view in the Northstar local semantic JSON and compare metric results on the same synthetic rows; list lost governance/agent fields.
- **Agent portability:** a Cortex Agent configuration is unlikely to move directly to another runtime; tool schemas and prompts may be portable, policies are not.

## When to choose it

**Best fit:** enterprises standardizing analytics and AI on Snowflake that want governed metrics and managed natural-language access without moving data.

**Poor fit:** multi-warehouse organizations needing one vendor-neutral ontology, or use cases dominated by operational actions across non-Snowflake systems.

**Procurement questions:** Which features are GA in our region/edition? How do semantic views and Business Ontology interact? How are policies enforced in Cortex Agents? What is exported? What are the unit economics?

**Acceptance checklist:** answer one metric question with verified SQL; answer one relationship question; test allowed/denied roles; test document freshness; export definitions.

## Practical verification and review

Compare a Cortex answer with a manually written SQL query against the same synthetic data. Record the semantic view version, role, policy applied, and retrieved documents. For ontology claims, verify whether the answer came from a curated definition or was inferred by the model. If the product cannot show evidence or version, treat the answer as advisory.

## Common mistakes and trade-offs

- **Building semantic views that hide business complexity.** Overly clever views are hard to govern.
- **Expecting the LLM to enforce policy.** Policy must be enforced by Snowflake roles/policies.
- **Confusing Cortex Search citations with governed definitions.** A passage can be outdated.
- **Ignoring agent tool boundaries.** Analytics tools should not silently become write tools.
- **Assuming preview features are production-ready.** Require an explicit GA check.

## Exercises with expected outcomes

1. Define `recognized_revenue` and `gross_revenue` in a semantic view. **Expected:** both metrics return different values on synthetic tax-inclusive data, and the definitions state inclusion/exclusion.
2. Test a restricted role's question. **Expected:** answer is filtered or refused, with no leakage in the explanation or citations.
3. Classify a Northstar question as metric, ontology/relationship, or document retrieval. **Expected:** each class names the Snowflake capability that should answer it and the evidence expected.

## Summary

Snowflake Horizon, semantic views, Business Ontology, and Cortex bring governed data, analytical semantics, and agent services together inside Snowflake. They are strong for analytics-grounded Q&A and Snowflake-native governance, but operational ontology depth, cross-system identity, preview boundaries, and export require explicit evaluation. For newcomers, the key distinction is between a metric question answered by a semantic view and a relationship or action question that needs richer ontology and policy.

## References

- **[PROD-SNOWFLAKE-HORIZON]** Snowflake, *Horizon documentation*, https://docs.snowflake.com/en/user-guide/snowflake-horizon.
- **[PROD-SNOWFLAKE-CORTEX]** Snowflake, *Cortex documentation*, https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents.
- **[PROD-DBT-SEMANTIC]** dbt Labs, *dbt Semantic Layer documentation*, https://docs.getdbt.com/docs/build/semantic-models.
- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.
