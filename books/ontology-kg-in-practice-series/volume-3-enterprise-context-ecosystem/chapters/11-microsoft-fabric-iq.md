# Microsoft Fabric IQ and Ontology

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain how OneLake, semantic models, Fabric IQ, and Fabric ontology relate;
- describe ontology types, relationships, source bindings, query paths, and agent use;
- clearly mark preview-only features and platform prerequisites;
- evaluate strengths, trade-offs, and portability for newcomers.

Prerequisites are Chapters 1–5 and basic familiarity with Power BI or Microsoft Fabric.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | Microsoft Fabric IQ and Fabric Ontology (Microsoft) |
| Category | Analytics platform context, semantic-model reuse, ontology for AI/agents |
| Target users | Power BI/Fabric developers, analytics engineers, data architects, AI developers in Microsoft ecosystem |
| Primary use cases | Reusing semantic models and ontology-bound data for agents and analytical applications; unify entities across OneLake sources |
| Deployment | Microsoft Fabric managed service; capacity, tenant, region, and preview settings apply |
| Maturity | Fabric ontology and IQ capabilities are likely preview or evolving; confirm each feature's status in Microsoft Learn for your tenant and region |
| Official links | Fabric docs: https://learn.microsoft.com/en-us/fabric/ ; Power BI semantic models: https://learn.microsoft.com/en-us/power-bi/connect-data/service-datasets-understand ; Ontology docs via Microsoft Learn |
| Checked | 2026-12-21; revalidate before publication |

**Newbie translation:** Microsoft Fabric is an analytics platform with OneLake storage and Power BI semantic models. Fabric IQ/ontology aims to let you describe business entities and relationships, bind them to data, and let agents query them using the semantic definitions and ontology you already govern — rather than starting from raw tables in every agent.

## The problem it solves

Many Microsoft customers already have governed Power BI semantic models (dimensions, measures, relationships) and data in OneLake. Agents and apps need a business-level representation that can combine these models with entity relationships, source bindings, and query patterns. Fabric ontology/IQ bridges analytical semantics and AI context inside the Microsoft ecosystem.

It complements Power BI semantic models; it does not replace them automatically, nor does it provide a universal vendor-neutral ontology. A key question is how much richer the ontology is than the underlying semantic model and whether preview features support production security and scale.

## Conceptual model

![Figure 11.1 — Fabric IQ ontology and semantic-model reuse](../../shared/diagrams/build/v3-fabric-iq-ontology.svg)

*Figure 11.1. OneLake data, Power BI semantic models, ontology entity types and relationships, source bindings, query paths, and agent consumption. Source: `shared/diagrams/v3-fabric-iq-ontology.dot`.*

| Concept | Newbie explanation |
|---|---|
| OneLake | Unified storage layer for Fabric data |
| Semantic model | Power BI model with tables, relationships, measures, and dimensions |
| Entity type | Business entity definition in the ontology, e.g., Customer or Order |
| Property | Attribute of an entity type, often bound to a source column |
| Relationship | Typed link between entity types with cardinality |
| Source binding | Mapping from ontology entity/property to data in semantic model or lakehouse |
| Query path | Approved way to traverse entities/relationships and retrieve data |
| Agent consumption | Copilot/agent or API using the ontology to answer questions |

Main verbs are model, bind, query, validate, and govern. Identity and permissions derive from Fabric/Power BI and underlying data sources; provenance is tied to source bindings and model lineage, while sentence/document evidence depends on external sources not natively in the model.

## Architecture and components

- **Control plane:** Fabric tenant/capacity, workspace permissions, ontology authoring, semantic model governance, and agent configuration.
- **Data plane:** OneLake storage, Power BI semantic model engine, ontology query serving, and Copilot/agent runtime.
- **Ingestion/binding:** semantic models over lakehouse/warehouse data; ontology entity bindings map to model entities/columns.
- **Interfaces:** Fabric/Power BI UI, REST APIs, query endpoints where documented, and agent/Copilot integration.
- **Dependencies:** Fabric capacity, tenant settings, preview feature flags, Entra ID identity, and region availability.

The product's strategic value is reuse: one governed semantic model can serve dashboards and an ontology-bound agent. The risk is that preview ontology capabilities may assume a particular binding path and may not cover non-Fabric sources or complex constraints.

## Feature walkthrough

A documented evaluation sequence, **Preview caveat: verify every step against current Microsoft Learn because labels and availability change**:

1. Create a small Fabric lakehouse or use an existing Power BI semantic model with synthetic Northstar data.
2. Confirm semantic model measures and relationships (for example, Revenue, Account → Invoice).
3. Create an ontology and add entity types such as Account and Invoice.
4. Bind entity properties to the semantic model or lakehouse source.
5. Add a relationship between Account and Invoice with cardinality.
6. Test a query path that retrieves overdue invoices by account for an authorized user.
7. Connect a supported agent/Copilot experience and ask a question; inspect whether the answer uses the semantic model measure and ontology relationship.
8. Test tenant/workspace permissions for a restricted user and verify no leakage.
9. Check whether the ontology can be exported in a documented format.

## Quick start: first useful result

**Status:** Documented walkthrough with preview caveat; not independently executed for this draft. Requires Microsoft Fabric capacity or trial, tenant admin permission to enable preview features, and appropriate workspace roles. Charges may apply.

**Prerequisites:** synthetic data only, a Fabric trial/capacity, a semantic model or lakehouse, and a second restricted test user.

1. Verify official docs for ontology availability, preview requirements, supported regions, and tenant settings.
2. Load synthetic accounts/invoices into OneLake or a small Power BI semantic model.
3. Add two entity types and bind minimal properties; avoid modelling everything.
4. Add one relationship and test retrieval of linked records.
5. Ask a natural-language question through the supported agent interface; confirm the measure and relationship used.
6. Remove one property binding or restrict a workspace; confirm the agent no longer sees it.
7. **Cleanup:** delete the ontology and test workspace items, revoke test access, and stop Fabric capacity/trial usage if applicable.

**Expected result:** agent answers using governed semantic measure and ontology relationship, with clear source binding; restricted user is denied. If the agent ignores the ontology or cannot explain the binding, document the gap.

## Worked use case

Northstar's Finance dashboard already uses a Power BI semantic model with `Revenue` and `Overdue Balance` measures. The ontology adds `Account`, `Invoice`, and `SupportTicket` entity types and relationships. An agent asked "which accounts have overdue balances and open tickets?" traverses Account → Invoice and Account → Ticket using governed bindings. A Sales user without contract permissions sees invoices but not contract values. The team tests whether the ontology can also represent a contract validity constraint and records the result; if constraints are insufficient for action preconditions, they keep actions in a separate governed application.

## Newcomer deep dive

Fabric combines storage, analytics, semantic models, and AI experiences. For context engineering, separate what each layer owns.

| Fabric layer | What it contains | Northstar example | What it does not solve by itself |
|---|---|---|---|
| OneLake | Unified storage for lakehouse/warehouse data and shortcuts | `invoices` and `accounts` tables | Business definitions, permissions beyond data access, actions |
| Lakehouse / warehouse | Tables, schemas, SQL/Spark workloads | Synthetic Northstar tables | Reusable metric definitions for agents unless modeled |
| Power BI semantic model | Tables, relationships, measures, dimensions, row-level/object-level security | `Revenue`, `Overdue Balance`, Account → Invoice relationship | Arbitrary ontology constraints, cross-system identity, governed actions |
| Fabric ontology entity type | Business entity definition and properties | `Account`, `Invoice`, `SupportTicket` | Automatic truth: bindings must map to governed data |
| Source binding | Maps ontology entities/properties to semantic model or lakehouse | `Invoice.amount` → `invoices.amount`; `Account` → `accounts` | Handling all schema changes automatically; plan validation/refresh |
| Relationship / query path | Typed entity relationship and approved traversal | `Account` has many `Invoice`; retrieve overdue invoices by account | Multi-hop reasoning beyond represented bindings; action semantics |
| Agent / Copilot experience | Natural-language interface using semantic model/ontology | "Show overdue accounts with open tickets" | Guaranteed permission enforcement or citation completeness unless tested |

### Semantic model versus ontology: a practical rule

A Power BI semantic model is optimized for measures and analytical relationships. An ontology is useful when you need typed business entities and relationships that can be traversed or explained across sources. In Fabric, the ontology often **binds to** semantic model entities so that an agent can reuse the governed measure while navigating entity relationships.

Practical test on synthetic data:

1. Ask for `Revenue` by region. Confirm the result uses the semantic model measure (not a hand-written sum) and does not double-count invoices per account.
2. Ask for "overdue invoices for Account A-200 with open tickets." Confirm whether the answer traverses the ontology relationship and ticket data, and which binding/source it used.
3. Ask a constraint question ("show invoices whose due date precedes posted date") and check whether the product rejects or flags the invalid row. If not, the ontology is not enforcing your constraint and validation belongs in the data pipeline or application.

### Preview status and change management

Fabric ontology/IQ features may be preview, tenant-gated, or region-limited. Before building on them:

- Note the exact feature name, status (preview/GA), required tenant setting, and capacity SKU in the evaluation record.
- Check whether APIs, query endpoints, or export formats are subject to preview change.
- Have a fallback design: Power BI semantic model + a controlled agent/tool layer, or a separate graph/ontology service.
- Revalidate documentation before each release and before renewing a production commitment.

### Licensing, capacity, and security

- **Licensing/capacity:** Fabric requires capacity (F SKU or equivalent trial/capacity arrangement); certain features require specific SKUs or preview flags. Power BI semantic models have their own governance and refresh behavior. Verify current licensing terms.
- **Identity and security:** Entra ID identity, workspace roles, Power BI RLS/OLS, lakehouse permissions, and tenant settings must be tested together. A semantic model that enforces RLS in Power BI may expose equivalent results to an agent only if the agent query path propagates the caller's identity.
- **Operational tasks:** semantic model refresh monitoring, ontology binding checks after schema changes, preview feature inventory, permission negative tests, and Copilot/agent trace review.

### How it compares

- **Versus Power BI semantic model alone:** A semantic model gives governed metrics and relationships for analytics; Fabric ontology adds entity/relationship context oriented to agents. If your only need is dashboard consistency, the semantic model may be sufficient. Add the ontology when cross-entity agent questions justify its preview risk.
- **Versus Databricks/Snowflake/Google catalog context:** Fabric is strongest for Microsoft-centric organizations with OneLake/Power BI investments. Evaluate multi-cloud and portability requirements honestly; ontology definitions and bindings are likely platform-specific.
- **Versus Neo4j/Palantir operational ontology:** Fabric ontology is aimed at analytics/agent context; operational actions, preconditions, approvals, and audit still require a workflow/action platform or custom service.

### Newcomer first-week path

Day 1: open an existing Power BI semantic model and list measures/relationships. Day 2: verify Fabric feature availability and preview flags in Microsoft Learn and your tenant. Day 3: create a small ontology with `Account` and `Invoice`, bind minimal properties. Day 4: ask a linked-entity question through the supported agent path and compare the measure with direct query. Day 5: test a restricted user, record preview and export limitations, and write the fallback plan.

## Data trace: semantic measure and ontology binding

This synthetic trace shows how a Fabric-style ontology can bind to a Power BI semantic model. Ontology features may be preview or tenant-gated; verify current field names and availability in Microsoft Learn.

### Input

OneLake tables (excerpt):

```csv
# accounts
account_id,name,region,segment,credit_limit
A-100,Northwind GmbH,EMEA,Enterprise,50000
A-200,Blue Harbor Ltd,EMEA,Midmarket,20000
# invoices
invoice_id,account_id,amount,status,due_date
INV-1002,A-100,5000.00,POSTED,2026-12-01
INV-1003,A-200,7000.00,OPEN,2026-09-15
# tickets
ticket_id,account_id,status,subject
T-1,A-200,OPEN,"Shipment delayed four days"
```

Power BI semantic model (conceptual):

```text
Model: northstar_finance
Measures:
  Overdue Balance = SUMX(FILTER(invoices, invoices[status] = "OPEN" && invoices[due_date] < TODAY()), invoices[amount])
  Recognized Revenue = CALCULATE(SUM(invoices[amount]), invoices[status] = "POSTED")
Relationships:
  invoices[account_id] -> accounts[account_id]   (many-to-one)
```

Ontology authoring input:

```json
{
  "entity_types": [
    {"name": "Account", "key": "account_id", "bindings": {"account_id": "accounts.account_id", "name": "accounts.name", "region": "accounts.region"}},
    {"name": "Invoice", "key": "invoice_id", "bindings": {"invoice_id": "invoices.invoice_id", "amount": "invoices.amount", "status": "invoices.status", "due_date": "invoices.due_date"}},
    {"name": "SupportTicket", "key": "ticket_id", "bindings": {"ticket_id": "tickets.ticket_id", "status": "tickets.status", "subject": "tickets.subject"}}
  ],
  "relationships": [
    {"name": "AccountHasInvoice", "from": "Account", "to": "Invoice", "cardinality": "one_to_many", "join": "invoices.account_id = accounts.account_id"},
    {"name": "AccountHasTicket", "from": "Account", "to": "SupportTicket", "cardinality": "one_to_many", "join": "tickets.account_id = accounts.account_id"}
  ]
}
```

### Intermediate

The bound query path returns entities, source bindings and the semantic measure used:

```json
{
  "question": "Which accounts have overdue invoices and open tickets?",
  "caller": {"role": "FinanceAnalyst", "rls_filter": "region = EMEA"},
  "ontology_query": {
    "start": "Account",
    "paths": ["AccountHasInvoice -> Invoice[status=OPEN,due_date<2026-12-21]", "AccountHasTicket -> SupportTicket[status=OPEN]"],
    "bindings_used": ["accounts.account_id", "invoices.account_id", "tickets.account_id"]
  },
  "measure_binding": {"name": "Overdue Balance", "semantic_model": "northstar_finance", "value": 7000.00, "evidence": ["INV-1003"]},
  "result": [
    {"account_id": "A-200", "name": "Blue Harbor Ltd", "overdue_balance": 7000.00, "open_ticket": "T-1", "ticket_subject": "Shipment delayed four days"}
  ],
  "ontology_status": "preview-verify-tenant-flag"
}
```

A restricted user without access to the Finance semantic model should receive no measure value, even if the ontology entity is visible:

```json
{
  "caller": {"role": "RestrictedSupport", "rls_filter": "none"},
  "result": {"status": "denied", "reason": "semantic model or field permission required", "returned_rows": []}
}
```

### Output

```text
FinanceAnalyst answer (EMEA RLS applied):
Account A-200 (Blue Harbor Ltd) has an overdue balance of USD 7,000.00 for open invoice
INV-1003 and open ticket T-1: "Shipment delayed four days".
Measure: Overdue Balance from semantic model northstar_finance. Ontology paths:
AccountHasInvoice and AccountHasTicket. Definition and binding version: preview schema
checked 2026-12-21.
```

Test the grain trap explicitly: if the ontology query joins multiple invoices to an account and then reads the semantic measure per row, it can duplicate totals. The expected intermediate record must show that the measure came from the semantic model's governed aggregation, not a hand-written sum over the joined rows. Also record whether the ontology feature is preview and what fallback (semantic model + controlled tool) is used in production.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Reuses existing Power BI semantic models and Fabric/OneLake data | Strong Microsoft ecosystem dependency; cross-cloud support limited |
| Familiar to Power BI developers; governance via workspaces/Entra | Ontology features may be preview; changing interfaces and tenant flags |
| Can unify analytical definitions with entity relationships | Source binding complexity; not all constraints/actions supported |
| Agent/Copilot integration reduces integration effort | Copilot behavior and evidence transparency require validation |
| Existing semantic models reduce duplicate metric definitions | Portability and export of ontology to other platforms uncertain |

**Best at:** Microsoft-centric enterprises that already invest in Power BI semantic models and want ontology-bound agents without duplicating data. **Poor fit:** multi-cloud open-standards-first organizations or companies needing deep operational actions and formal reasoning.

## Limitations and risks

- **Preview status:** mark and verify preview-only features; avoid production commitments without GA confirmation.
- **Lock-in:** Fabric ontology and semantic models are proprietary; export path may be partial.
- **Semantics:** a semantic model plus entity types is not automatically a formal ontology with rich constraints or reasoning.
- **Security:** validate workspace/RLS/OLS and how ontology queries propagate permissions.
- **Freshness:** model refresh and ontology binding updates must be coordinated.
- **Actions:** do not assume ontology entities enable safe writes; action governance is separate.

## Interoperability

- **Export:** Power BI model metadata via APIs/tools; ontology export depends on product status and may be limited.
- **Standards:** Microsoft APIs, DAX/TMDL for Power BI models, Entra ID; RDF/OWL/SHACL support is not assumed.
- **Portability test:** express two Northstar entities/relations in the ontology, then map them to Northstar JSON/RDF and record missing constraints, permissions, and bindings.

## When to choose it

**Best fit:** organizations already using Fabric and Power BI semantic models that want to extend governed analytical definitions into agent-accessible ontology context.

**Poor fit:** enterprises requiring vendor-neutral ontology interchange, complex reasoning, or operational actions beyond Fabric.

**Procurement questions:** Which features are GA vs preview? What sources can be bound? How is RLS/OLS enforced in agent queries? What is the query/agent API? What export exists?

**Acceptance checklist:** bind a semantic model measure; create entity/relationship; query through agent with binding evidence; test restricted user; verify preview feature status; document export limits.

## Practical verification and review

Test definition consistency: compare the Power BI measure value with the agent's answer on synthetic data. Then test relationship traversal with a case where a join would duplicate rows (for example, multiple invoices per account) to see whether the ontology query path preserves metric grain. This exposes whether the ontology is truly using governed semantic relationships or improvising SQL.

## Common mistakes and trade-offs

- **Assuming preview ontology is production-ready.** Confirm GA and support commitments.
- **Duplicating metrics in ontology properties.** Reuse semantic model measures where possible.
- **Ignoring row-level security.** Test with restricted users through the agent path.
- **Binding too many columns.** Start minimal and expand based on questions.
- **Treating Ontology as an action platform.** Keep writes in governed workflows.

## Exercises with expected outcomes

1. Create two entity types and one relationship over a synthetic semantic model. **Expected:** agent can answer a linked-entity question and shows the relationship.
2. Compare a measure result with a raw table query containing duplicate invoices. **Expected:** semantic measure avoids duplication; ontology path does not change metric grain.
3. Identify one preview dependency and one portability risk in your environment. **Expected:** documented with official link, status, and mitigation.

## Summary

Microsoft Fabric IQ and Ontology extend Power BI semantic models and OneLake data toward agent-accessible entity/relationship context. They offer strong reuse for Microsoft-centric organizations, but preview status, binding depth, permission propagation, and export limitations require careful verification. Newcomers should begin with one governed semantic model and two entities, prove answer consistency and security, and avoid treating the ontology as a full open standards or action platform.

## References

- **[PROD-MS-FABRIC-IQ]** Microsoft, *Fabric documentation*, https://learn.microsoft.com/en-us/fabric/ ; *Power BI semantic models*, https://learn.microsoft.com/en-us/power-bi/connect-data/service-datasets-understand.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview*, https://www.w3.org/TR/owl2-overview/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.
