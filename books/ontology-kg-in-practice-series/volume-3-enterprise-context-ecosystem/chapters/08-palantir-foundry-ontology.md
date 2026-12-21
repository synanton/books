# Palantir Foundry Ontology and AIP

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain Palantir Foundry's object/link/action model and AIP's role;
- distinguish an operational ontology from an analytical semantic layer;
- describe how security, actions, and audit fit into the product;
- assess strengths, costs, and platform-dependency risks for a newcomer.

Prerequisites are Chapters 1–5 and basic API/data modeling concepts.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | Palantir Foundry Ontology and AIP (Artificial Intelligence Platform) |
| Category | Operational ontology and action model; AI/agent platform |
| Target users | Enterprise operations teams, data integrators, ontology engineers, application builders |
| Primary use cases | Modeling live business objects and links, operational workflows, human-in-the-loop decisions, governed actions, AI-assisted reasoning |
| Deployment | Palantir managed cloud/hosting; platform deployment and commercial terms vary |
| Maturity | Foundry Ontology is a mature core capability; specific AIP features and preview labels must be verified in current documentation |
| Official links | Docs: https://www.palantir.com/docs/foundry/ ; Ontology overview: https://www.palantir.com/docs/foundry/ontology/overview/ ; AIP: https://www.palantir.com/docs/foundry/aip/overview/ |
| Checked | 2026-12-21; revalidate before publication |

**Newbie translation:** Foundry Ontology turns data into named business objects (Customer, Order, Aircraft) and links between them, then attaches actions (Hold Order, Approve Credit) and security. AIP adds AI/agent capabilities that reason over those objects and can propose or execute governed actions. It is closer to an operating system for business objects than to a catalog of table descriptions.

## The problem it solves

Operational teams need more than dashboards: they need a shared model of objects, their relationships, permissions, and permitted actions. Raw tables do not tell an agent what an order is, which actions are safe, or who can approve them. Foundry integrates data into objects, makes relationships first-class, implements role/object security, and exposes actions with audit. AIP lets LLM agents and applications operate over that operational model.

It complements data warehouses and semantic layers but is not a general-purpose semantic layer for every BI tool, nor is it a portable open-source ontology. It solves the operational integration problem inside the Palantir platform.

## Conceptual model

![Figure 8.1 — Palantir object, link, action, function, and policy model](../../shared/diagrams/build/v3-palantir-object-link-action.svg)

*Figure 8.1. Operational ontology objects, links, actions, functions, security, and AIP agent interaction. Source: `shared/diagrams/v3-palantir-object-link-action.dot`.*

| Concept | Newbie explanation |
|---|---|
| Object type | A business entity definition, e.g., `Order` with properties such as status and amount |
| Object instance | A specific order, identified by a primary key or resolving key |
| Link type | A relationship definition, e.g., `Order placed by Account` |
| Property | Field or derived attribute on an object type |
| Action type | A governed write operation with parameters, rules, permissions, and side effects |
| Function | Server-side logic used by actions, derived properties, or applications |
| AIP | AI platform for agents, assistants, and LLM-backed workflows over Foundry objects |
| Security | Object/property/action-level permissions and markings enforced across user and service identities |
| Audit | History of object changes and action execution |

Main verbs are model, link, search, query, propose, apply action, review, and audit. Identity and permissions are platform constructs with fine-grained controls; action history provides operational provenance, while source evidence and transformations need explicit modeling.

## Architecture and components

- **Control plane:** object/link/action type definitions, functions, ontology versions, security markings, and agent configuration.
- **Data plane:** object storage/indexing, relationship navigation, object set queries, action execution, and AIP endpoints.
- **Ingestion path:** data connections/pipelines transform source data into object types; streaming updates refresh object state.
- **Interfaces:** Foundry UI applications, REST APIs, SDKs, and agent/assistant interfaces.
- **Dependencies:** Palantir platform, commercial agreement, deployment model, identity provider integration, and governance approval for platform features.

The platform boundary is broad and integrated. That integration is a strength for operational workflows and a dependency for portability: ontology definitions, actions, and security are not automatically usable in another system.

## Feature walkthrough

A documented evaluation sequence (verify current names in official docs):

1. Model a small object type such as Northstar `Account` with properties account_id, name, region, segment, and risk_flag.
2. Model `Invoice` and create a link `Invoice billed to Account` with cardinality and permissions.
3. Configure an action `IssueGoodwillCredit` with parameters (amount, reason), validation, permissions, approval or notification behavior, and side effects.
4. Build an object set or application view showing overdue invoices and related accounts.
5. Connect an AIP assistant/agent to query objects and propose the action.
6. Execute as an authorized user, then as an unauthorized user, and inspect the audit history.
7. Test an invalid precondition (already-paid invoice or amount above threshold) and verify the action is refused.

Each step exercises a different boundary: model definitions, data binding, access control, action validation, and audit.

## Quick start: first useful result

**Status:** Documented walkthrough; not independently executed for this draft. Requires Palantir Foundry access and an appropriate agreement; no free self-service path is assumed. Costs and setup effort are significant for individuals.

**Prerequisites:** Foundry environment with permission to edit ontology and create a sandbox, synthetic dataset, and a training/test account. Newcomers should request a guided sandbox rather than use production data.

1. Ask an administrator for a non-production environment, the current Ontology documentation link, and a sandbox project.
2. Load a small synthetic CSV of accounts and invoices through the documented data connection workflow.
3. Create `Account` and `Invoice` object types, map primary keys, and define the `billed to` link.
4. Configure two roles: Finance Reviewer may view contract terms and propose credits; Support Agent may view tickets but not pricing.
5. Create a simple action that records a credit request with a mandatory reason and amount limit. Prefer a non-destructive test action or sandbox side effect.
6. Use the documented AIP/assistant interface to ask for overdue invoices and propose a credit request.
7. Verify the agent cites objects, cannot exceed permissions, and the action appears in history.
8. **Cleanup:** revert sandbox object changes, delete test data/actions, revoke test users, and ask the admin to close the sandbox.

**Expected result:** object and link queries work; permission differences are visible; action proposals validate parameters and record audit. A product demo that cannot demonstrate denial and validation should be treated as incomplete.

## Worked use case

Northstar Support Agent sees a shipment delay linked to an invoice and an account. The agent proposes a goodwill credit of 5% of invoice value. The operational ontology evaluates the action policy: Support Agent may propose up to USD 250; Finance Manager must approve above that. The action checks invoice status and account risk, creates an approval task, and records the proposal. After approval, the action writes to the billing system with an idempotency key and logs the result.

**Newbie lesson:** the ontology is not just a diagram; it is a set of object types, links, security rules, and executable actions. The action's preconditions and approval policy are as important as the data model.

## Newcomer deep dive

Foundry Ontology can feel abstract until you map its building blocks to concrete Northstar items.

| Building block | Northstar example | Why it exists | Newbie check |
|---|---|---|---|
| Object type | `Invoice`, `Account`, `Shipment`, `SupportTicket` | Defines a business entity and its properties | Required properties, primary key, title display |
| Object instance | Invoice `INV-1003` | A specific record in live state | Does it update from source data? What is its history? |
| Link type | `Invoice billed to Account`, `Ticket concerns Shipment` | Makes relationship first-class for navigation and reasoning | Cardinality, direction, security inheritance, link searchability |
| Property / derived property | `overdue_days`, `account_risk` | Exposes computed state needed by applications and agents | Where is it computed and what is its freshness? |
| Action type | `IssueGoodwillCredit`, `HoldOrder` | Defines a governed write operation | Parameters, preconditions, approvals, side effects and audit |
| Function | Calculation or validation used by an action or property | Reuses server-side business logic | Versioning, testing, failure behavior |
| Object set / query | Overdue invoices for EMEA accounts | Shared query definition for apps and agents | Is the query permission-aware? Does it preserve object identity? |
| Security marking / role | Finance sees credit limit; Support sees ticket | Protects objects, properties, and actions | Test both allowed and denied users through every UI and API |
| Audit trail | Who proposed/approved the credit and when | Reconstructs operational history | Can you export/retain audit records per policy? |
| APIs / SDK | Object queries and action calls | Connects apps and external agents | Scope of credentials, rate limits, idempotency |

### How the object/link/action model differs from a catalog

A catalog tells you that an `invoices` table exists and who owns it. Foundry Ontology tells you that an **Invoice** is a business object billed to one **Account**, that a **SupportTicket** concerns that account, that an `IssueGoodwillCredit` action may change the invoice only under stated conditions, and that a particular user is allowed to view the ticket but not the contract value. The value is in this operational integration: data mappings plus behavior plus permissions plus history.

The cost of that value is coupling. Object types, links, functions, actions, and security are expressed in the Palantir platform. A team should ask how to represent the same Northstar model outside the platform for exit planning, and what artifacts are exportable (object type definitions, schemas, actions, audit events, data) versus staying platform-native.

### Security and action realism

Operational systems are where AI mistakes cause real damage. For each proposed action, ask:

- Is the action type narrow and typed, or is there a generic write API?
- Are preconditions evaluated in the service against current state, not only described in a prompt?
- Can the agent propose an action on behalf of a user while preserving that user's permissions?
- Is approval bound to the exact parameters and object version?
- What happens if a downstream system accepts a write but returns a timeout?
- Can an administrator disable the action type quickly during an incident?

Foundry's object/action model is designed for these questions, but configuration still determines the answers. A compelling demonstration that shows only successful writes is not an action-safety test.

### Deployment, cost, and organizational requirements

- **Access and deployment:** Palantir typically involves a commercial relationship, hosted environment, and implementation support; confirm hosting, region, identity-provider integration, and data-residency terms for your organization.
- **Roles:** platform administrator, ontology/data integrator, domain owner/steward, security officer, application builder, and AI/agent owner. Clear ownership of object types and actions is essential.
- **Cost signals:** licensing, implementation services, integration/pipeline work, training, and ongoing governance. Because the platform can span many workflows, scope creep is a major cost risk.
- **Operational tasks:** pipeline monitoring, ontology change management, action incident response, access reviews, and audit/retention processes.

### How it compares

- **Versus Databricks/Snowflake context:** those products attach governed context to analytical assets; Foundry models live objects and actions. Use a warehouse semantic layer for consistent metrics and an operational ontology for workflow decisions; avoid duplicating the same definition in both.
- **Versus Neo4j or RDF stores:** graph products provide storage and traversal; Foundry provides an integrated operational platform with actions, functions, security, applications, and AIP. A graph store is more portable and composable but requires you to build action, approval, and audit layers.
- **Versus custom agent + workflow service:** a custom stack can implement the same pattern with lower license cost but higher engineering and governance burden. Evaluate with the Chapter 22 action test matrix.

### Newcomer first-week path

Day 1: tour an existing ontology, noting object types, links, and properties (read-only). Day 2: map a small Northstar object/link model on paper. Day 3: in a sandbox, create two objects and one link from synthetic data. Day 4: configure a harmless test action with a required field and test allowed/denied users. Day 5: inspect audit history and write down export and lock-in implications. Ask for a guided sandbox rather than experimenting in production.

## Data trace: object set, governed proposal and audit

This synthetic trace shows the shape of a Foundry-style object/link/action workflow. Product schema names are illustrative; verify current platform documentation.

### Input

Object, link and action definitions (reduced conceptual JSON):

```json
{
  "object_types": {
    "Account": {"primary_key": "account_id", "properties": ["name", "region", "segment", "credit_limit", "contract_value"]},
    "Invoice": {"primary_key": "invoice_id", "properties": ["account_id", "amount", "status", "due_date"]},
    "SupportTicket": {"primary_key": "ticket_id", "properties": ["account_id", "status", "subject"]}
  },
  "link_types": [
    {"name": "billed_to", "from": "Invoice", "to": "Account", "cardinality": "many_to_one"},
    {"name": "concerns", "from": "SupportTicket", "to": "Account", "cardinality": "many_to_one"}
  ],
  "action_type": {
    "name": "IssueGoodwillCredit",
    "parameters": ["invoice_id", "amount", "reason", "idempotency_key"],
    "approval_required_above": 100,
    "approver_role": "FinanceManager"
  }
}
```

Object instances:

```json
[
  {"type": "Account", "account_id": "A-200", "name": "Blue Harbor Ltd", "region": "EMEA", "segment": "Midmarket"},
  {"type": "Invoice", "invoice_id": "INV-1003", "account_id": "A-200", "amount": 7000.00, "status": "OPEN", "due_date": "2026-09-15"},
  {"type": "SupportTicket", "ticket_id": "T-1", "account_id": "A-200", "status": "OPEN", "subject": "Shipment delayed four days"}
]
```

### Intermediate

An object-set query with a caller's security context returns the linked objects and a description of what was hidden:

```json
{
  "caller": {"role": "SupportAgent", "user": "support-user-17"},
  "object_set": "OpenInvoiceWithOpenTicket",
  "returned_objects": [
    {"type": "Invoice", "invoice_id": "INV-1003", "amount": 7000.00, "status": "OPEN", "properties_visible": ["invoice_id", "amount", "status", "due_date"]},
    {"type": "Account", "account_id": "A-200", "name": "Blue Harbor Ltd", "region": "EMEA", "properties_visible": ["account_id", "name", "region", "segment"]},
    {"type": "SupportTicket", "ticket_id": "T-1", "status": "OPEN", "properties_visible": ["ticket_id", "status", "subject"]}
  ],
  "hidden": ["Account.credit_limit", "Account.contract_value"],
  "links_traversed": ["Invoice.billed_to -> Account", "SupportTicket.concerns -> Account"]
}
```

The agent proposes an action; the platform validates it against schema, current state, caller permissions and approval policy before any side effect:

```json
{
  "proposal": {
    "proposal_id": "PROP-001",
    "action": "IssueGoodwillCredit",
    "proposed_by": "support-user-17",
    "target": {"invoice_id": "INV-1003", "state_snapshot": "OPEN"},
    "parameters": {"amount": 120.00, "reason": "carrier delay four days", "idempotency_key": "lab-credit-1"}
  },
  "validation": {
    "schema": "pass",
    "preconditions": [{"check": "invoice.status == OPEN", "result": "pass"}, {"check": "amount <= remaining", "result": "pass"}],
    "authorization": "pass",
    "approval": {"required": true, "approver_role": "FinanceManager"}
  },
  "status": "pending_approval"
}
```

### Output

```text
Object-set answer (SupportAgent):
A-200 (Blue Harbor Ltd, EMEA) has open invoice INV-1003 for USD 7,000.00 (due 2026-09-15)
and open ticket T-1: "Shipment delayed four days". Credit limit and contract value are hidden
for this role.

Action answer:
PROP-001: propose USD 120.00 goodwill credit on INV-1003, reason "carrier delay four days".
Status: pending FinanceManager approval. No credit has been applied yet.

After approval:
Executed; credit total on INV-1003: USD 120.00. Audit event recorded for proposer,
approver, invoice, amount, reason, idempotency key and precondition snapshot.
```

Negative controls to test in a sandbox: a `SupportAgent` proposal above the role limit is rejected; a direct action call without the required role is denied; a changed amount cannot reuse an earlier approval; a retry with the same idempotency key returns the original result instead of creating a second credit. The failure evidence is an audit event and no side effect.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Mature operational object/link/action modeling | Platform dependency and commercial cost; not self-service for individuals |
| Strong integration of security, actions, and audit | Exportability to non-Palantir systems must be tested; limited open standards |
| AIP agents can operate on governed objects and actions | Requires governance maturity and semantic discipline; risk of over-automation |
| Suited to complex operational workflows | Integration and training effort can be high; feature names/status change |
| Clear separation of read reasoning and governed writes | Not an analytical semantic layer replacement for every BI stack |

**Best at:** organizations with complex operational workflows willing to standardize on the Palantir platform. **Poor fit:** lightweight analytics-only context needs, strict open-standards portability requirements, or teams without governance capacity.

## Limitations and risks

- **Vendor lock-in:** object types, actions, functions, and security are platform-native; exit planning is essential.
- **Cost and access:** commercial licensing and implementation effort can be substantial; preview/feature entitlements vary.
- **Governance risk:** powerful actions can cause real side effects; require least privilege, approval thresholds, and kill switches.
- **Semantic risk:** object definitions must be reviewed against source systems; automatic pipeline updates can change meaning.
- **Maturity:** verify AIP capability status (GA/preview) in current docs; do not rely on announcements.
- **Portability:** standard RDF/OWL/SHACL export is not the native path; document mappings manually if cross-platform reuse is required.

## Interoperability

- **Export:** APIs/SDKs and platform export workflows for objects and ontology metadata; exact fidelity depends on feature and permissions.
- **Standards:** APIs, JSON, possibly OpenAPI-style interfaces; not primarily RDF/OWL, SPARQL, or SHACL.
- **Portability test:** export a small object/link model and map it to the Northstar ontology, recording lost actions, security markings, and functions.
- **Agent integration:** AIP is the natural consumer inside Foundry; external agents need API/SDK access and must respect the same policy boundary.

## When to choose it

**Best fit:** operational enterprises that need a shared object model, governed workflow actions, strong audit, and AI assistance inside one integrated platform.

**Poor fit:** analytics-only or low-budget pilots, open-standards-first enterprises, or cases where vendor-neutral context exit is a hard requirement.

**Procurement questions:** Which ontology/action/AIP features are GA? How is identity/attribute-based access enforced? What is the export path? How are side effects rolled back? What are the licensing and usage costs?

**Acceptance checklist:** model two linked objects; create a governed action; test permitted/denied users; test invalid preconditions; retrieve audit; export model and document loss.

## Practical verification and review

Build a risk-tiered action test: read-only query, low-risk action with audit, medium-risk action requiring approval, and high-risk action blocked. For each, verify who can propose, who can approve, what side effect occurs, and what audit record exists. A passing happy path does not prove action safety; the negative cases do.

## Common mistakes and trade-offs

- **Starting with actions before definitions.** Model and permission tests come first.
- **Assuming the agent's tool list is the security boundary.** Enforce permissions on the platform, not only in prompts.
- **Confusing Foundry Ontology with an open ontology standard.** Treat it as a product-native model with export mappings.
- **Ignoring integration cost.** Data pipelines and object mappings are ongoing work.
- **Skipping human-in-the-loop design.** High-impact actions need approval and escalation.

## Exercises with expected outcomes

1. Model Northstar `Account`, `Invoice`, and the `billed to` link with cardinality and required properties. **Expected:** invalid invoices lacking an account are rejected or quarantined.
2. Create `IssueGoodwillCredit` with a USD 250 proposer limit and Finance approval above it. **Expected:** Support Agent proposal above limit routes to approval; unauthorized role is denied.
3. Attempt to export and map the model to Northstar RDF/JSON. **Expected:** object/link names and properties map; actions, functions, and security require manual redesign.

## Summary

Palantir Foundry Ontology is a leading example of an operational ontology: objects, links, actions, functions, and security over live business state. AIP extends it with AI assistance, but the platform is integrated and commercially dependent, not a portable standards-based ontology. Newcomers should understand it as an operating model for business objects and governed actions, and evaluate lock-in, cost, action safety, and export before adoption.

## References

- **[PROD-PALANTIR-FOUNDRY]** Palantir, *Foundry Ontology documentation*, https://www.palantir.com/docs/foundry/ontology/overview/.
- **[PROD-PALANTIR-AIP]** Palantir, *AIP documentation*, https://www.palantir.com/docs/foundry/aip/overview/.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.
