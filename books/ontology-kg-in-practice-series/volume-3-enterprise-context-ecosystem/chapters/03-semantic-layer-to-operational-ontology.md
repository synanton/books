# From Semantic Layer to Operational Ontology

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain what a semantic layer models and where its boundary lies;
- explain what an operational ontology adds beyond metrics and dimensions;
- distinguish read-only analytical context from state-changing action context;
- trace the Northstar order-to-cash example across both models.

Prerequisites are the vocabulary from Chapter 2 and basic familiarity with SQL tables and APIs.

## Two different questions

A semantic layer answers **analytical questions**: "What was revenue by region last quarter?" An operational ontology answers **state and action questions**: "May this agent place order `O-1042` on hold, and what changes if it does?"

Both are semantic. They differ in what they commit to:

| Dimension | Semantic layer | Operational ontology |
|---|---|---|
| Primary unit | Metric, dimension, entity, join | Object type, link type, property, action, function |
| Typical workload | BI, dashboards, analytical SQL, grounded metrics | Operations, workflow, agent reasoning and action |
| State | Derived from data refreshes or query-time aggregation | Represents live business state and transitions |
| Constraints | Valid joins, metric filters, dimension values | Cardinality, required properties, invariants, preconditions |
| Actions | Usually absent; read-only | First-class or explicitly governed through functions |
| Audit focus | Definition lineage and query reproducibility | Who changed which object, when, under which policy |
| Failure risk | Ambiguous metric or wrong join | Wrong object identity, unsafe write, stale state, unauthorized side effect |

A semantic layer is therefore a complement to, not a substitute for, an ontology; and an ontology without a metric layer may still be unable to answer governed analytical questions consistently.

![Figure 3.1 — Semantic layer, ontology, graph, and action model](../../shared/diagrams/build/v3-semantic-vs-ontology-vs-action.svg)

*Figure 3.1. Analytical metrics, entity ontology, graph relationships, and governed actions are separate but connected layers. Source: `shared/diagrams/v3-semantic-vs-ontology-vs-action.dot`.*

## What a semantic layer contains

A practical semantic model defines:

- **Entities:** business objects such as customer, order, or invoice, often with a primary key.
- **Dimensions:** attributes used for filtering or grouping, such as region, segment, product category, and fiscal quarter.
- **Metrics:** named calculations such as revenue, order count, overdue balance, and average days to pay.
- **Time semantics:** which date column a metric uses, how periods roll up, and whether values are additive.
- **Joins:** approved relationships between entities that avoid fan-out and duplicate counting.
- **Access rules and tests:** who may query which model and which validation tests protect definitions.

The important governance property is that a metric has **one approved implementation** for a given version and scope. Users ask for the metric by name; the layer generates SQL against governed tables.

## What an ontology adds

An ontology models the kinds of things that exist in a domain and how they relate. At a minimum it defines types, properties, relationships, identifiers, and constraints. In a richer form it includes:

- **Identifiers and identity constraints:** a customer may have a CRM ID, ERP ID, and billing ID, but one canonical entity.
- **Cardinality and required properties:** an order belongs to exactly one account and has at least one line item.
- **Relationship semantics:** `placed_by`, `billed_to`, `fulfilled_by`, `owned_by`, and their inverses or restrictions.
- **Rules and temporal validity:** a contract is active only between start and end dates; a discount needs approval above a threshold.
- **Actions and preconditions:** `hold_order`, `issue_credit`, or `escalate_ticket`, with required roles, state checks, and side effects.

An operational ontology adds **a live object graph and a governed action model**. That is a qualitative step: the system no longer only describes the business, it can participate in changing it.

## Northstar order-to-cash example

Northstar's order-to-cash flow includes customer, account, contract, order, order line, invoice, payment, shipment, and support ticket. A compact semantic model might define:

- `revenue` = sum of recognized invoice line amounts excluding tax, filtered to posted invoices;
- `open_order_value` = sum of order line amounts for orders not yet fulfilled or cancelled;
- `overdue_balance` = sum of unpaid invoice amounts where due date is earlier than the as-of date;
- dimensions for region, segment, product category, and fiscal period.

An ontology for the same domain adds:

- `Account` is linked to `Customer` through a parent/child or billing relationship;
- `Order` is placed by an `Account` and fulfilled by one or more `Shipment` records;
- `Invoice` is billed to a `BillingAccount` which may differ from the ordering account;
- `Contract` applies to a set of products over a validity interval;
- `SupportTicket` relates to orders, invoices, and shipments, and may block a collection action;
- an action `IssueGoodwillCredit` requires a reason, a contract reference, an amount below a role-specific threshold, and an approval record.

The semantic layer can answer "overdue balance by region." The ontology can explain which invoice is connected to which contract, which account owns it, whether a shipment dispute exists, and whether an agent may issue a credit.

## Where newbies get confused

Newcomers often ask whether an ontology replaces a semantic layer. Usually it does not. The cleanest division for many enterprises is:

- the semantic layer owns **governed metrics and analytical query contracts**;
- the ontology owns **entity types, relationships, constraints, and operational concepts**;
- the graph holds **instances and paths** derived from both;
- the agent layer owns **tool calling, approvals, and conversation**, consuming context through governed interfaces.

This division is an engineering recommendation, not a standard. Some platforms unify several functions; the important thing is to know which system is authoritative for each definition and how conflicts are resolved.

## From read-only reasoning to governed action

A read-only question has one main risk: the answer is wrong. A write action has additional risks:

1. **Precondition risk:** the target object changed after the agent read it.
2. **Authorization risk:** the caller or agent lacks permission for the action or field.
3. **Semantic risk:** the action's parameters violate ontology constraints.
4. **Side-effect risk:** external systems change inconsistently or partially.
5. **Audit risk:** the organization cannot reconstruct why the action happened.

A mature operational ontology represents these concerns explicitly. A pattern to demand in any product is:

- typed action definition with input schema and preconditions;
- policy check using caller identity and object-level permissions;
- approval or human-in-the-loop gate above a risk threshold;
- idempotency key and transaction or compensation behavior;
- immutable audit event linking actor, intent, context version, and result.

![Figure 3.2 — Layer tension in an operational context product](../../shared/diagrams/build/v3-semantic-vs-ontology-vs-action.svg)

*Figure 3.2. The same product may span analytical and operational responsibilities; identify which one is authoritative for each question. Source: `shared/diagrams/v3-semantic-vs-ontology-vs-action.dot`.*

## Data trace: order-to-cash from metric to governed action

This trace follows Northstar account `A-200` (`ENT-600`) through a read-only metric, a relationship path, and a governed credit action. All values are synthetic fixtures from the companion example.

### Input

```csv
# orders.csv
order_id,account_id,amount,status,order_date
O-2,A-200,6000,OPEN,2026-10-05
# invoices.csv
invoice_id,account_id,amount,tax,status,posted_date,due_date
INV-1003,A-200,7000.00,1330.00,OPEN,2026-08-15,2026-09-15
# tickets.csv
ticket_id,account_id,status,subject,priority,opened_date
T-1,A-200,OPEN,"Shipment delayed four days",HIGH,2026-11-28
```

Action request: `SupportAgent` proposes a goodwill credit of USD 120 on `INV-1003` with reason `"carrier delay four days"` and `idempotency_key = "lab-credit-1"`. `as_of = 2026-12-21`.

### Intermediate

**Analytical semantic result** — the overdue balance uses the governed metric and caller region:

```json
{
  "metric": "overdue_balance",
  "value": 7000.00,
  "as_of": "2026-12-21",
  "definition": "Sum of open invoice amounts excluding tax where due_date < as_of.",
  "owner": "Finance",
  "evidence": ["INV-1003"],
  "excludes_tax": true
}
```

**Ontology instance and link trace** — typed facts and a relationship path:

```json
{
  "entities": [
    {"id": "A-200", "type": "Account", "canonical_entity": "ENT-600", "region": "EMEA"},
    {"id": "INV-1003", "type": "Invoice", "status": "OPEN", "amount": 7000.00, "due_date": "2026-09-15"},
    {"id": "T-1", "type": "SupportTicket", "status": "OPEN", "subject": "Shipment delayed four days"}
  ],
  "links": [
    {"from": "INV-1003", "type": "billed_to", "to": "A-200", "status": "approved", "source": "invoices.csv"},
    {"from": "T-1", "type": "concerns", "to": "A-200", "status": "approved", "source": "tickets.csv"},
    {"from": "T-1", "type": "disputed_invoice", "to": "INV-1003", "status": "proposed", "confidence": 0.62}
  ]
}
```

Trusted retrieval returns the approved path only: `T-1 → concerns → A-200 ← billed_to ← INV-1003`. The proposed `disputed_invoice` edge is excluded until a steward approves it; it may still appear in a review queue with its confidence and source.

**Action proposal and policy evaluation** — the product must enforce this server-side:

```json
{
  "action": "IssueGoodwillCredit",
  "proposed_by": {"role": "SupportAgent", "principal": "support-user-17"},
  "target": {"invoice_id": "INV-1003", "status_snapshot": "OPEN"},
  "parameters": {"amount": 120.00, "reason": "carrier delay four days", "idempotency_key": "lab-credit-1"},
  "preconditions": [
    {"check": "invoice.status == OPEN", "result": "pass"},
    {"check": "0 < amount <= remaining_balance", "result": "pass", "remaining": 7000.00},
    {"check": "amount <= role limit (250)", "result": "pass"}
  ],
  "approval": {"required": true, "reason": "amount > 100", "approver_role": "FinanceManager"},
  "status": "pending_approval"
}
```

After `FinanceManager` approves, execution is bound to that request version and records an audit event:

```json
{
  "status": "executed",
  "proposal_id": "PROP-001",
  "invoice_id": "INV-1003",
  "amount": 120.00,
  "credit_total_on_invoice": 120.00,
  "idempotency_key": "lab-credit-1",
  "approver": "FinanceManager"
}
```

### Output

```text
Read-only answer:
A-200 (ENT-600) has overdue invoice INV-1003 for USD 7,000.00 as of 2026-12-21
(open, due 2026-09-15; Finance overdue_balance definition). Related approved ticket:
T-1, "Shipment delayed four days" (open). The proposed ticket-to-invoice dispute link is
excluded from trusted answers pending review.

Governed action answer:
PROP-001 (SupportAgent, USD 120.00 on INV-1003) is pending FinanceManager approval.
After approval: executed; credit total on INV-1003 = USD 120.00. Retrying the same
idempotency key returns the same result without creating a second credit.
```

Negative branches that the same trace must handle:

| Variation | Intermediate result | Output |
|---|---|---|
| `SalesRep` attempts proposal | policy check fails `role_not_allowed_to_propose` | rejected, no side effect, audit event |
| `SupportAgent` proposes USD 260 | role limit check fails | rejected `amount_exceeds_role_limit` |
| `INV-1001` (POSTED) target | precondition fails | rejected `invoice_not_open` |
| Reason `"no"` | validation fails | rejected `reason_too_short` |
| Missing idempotency key | validation fails | rejected `missing_idempotency_key` |
| Approval by SupportAgent | separation-of-duties check fails | rejected `approver_not_authorized` or `separation_of_duties` |

## Practical verification and review

For a real business question, write two columns:

| Column A: analytical part | Column B: operational part |
|---|---|
| Which metric and dimensions? | Which object and relationship path? |
| Which source and as-of date? | Which action or state transition? |
| Which semantic model version? | Which permissions, preconditions, and approvals? |

If a vendor product claims to cover both, ask for a concrete demonstration of each column, including a negative test for unauthorized or invalid actions.

## Common mistakes and trade-offs

- **Starting with action automation.** Many teams rush to let agents "do things" before definitions and identity are stable. Start read-only and add actions one at a time.
- **Using metrics as ontology.** A metric name such as `active_customer_count` does not define what an active customer is for every domain.
- **Over-modeling everything.** Model only concepts needed for governed questions and actions; an unused ontology is maintenance debt.
- **Hiding writes behind read tools.** An API named `get_or_update_customer` is a write path and needs write governance.
- **Forgetting temporal semantics.** Point-in-time state matters both for analytical restatements and operational preconditions.

## Exercises with expected outcomes

1. For Northstar, write one metric definition and one ontology constraint that supports it. **Expected:** the metric uses an approved table, grain, filter, and date; the constraint names a type, property, cardinality, or validity rule.
2. Design a `IssueGoodwillCredit` action with inputs, preconditions, approval rule, and audit fields. **Expected:** includes amount threshold by role, contract/account linkage, reason, idempotency key, approver, and status.
3. Classify three sample agent tasks as read-only, analytical read, or governed write. **Expected:** each classification is justified by the presence of state change, approval, and external side effects.

## Summary

A semantic layer governs metrics and analytical queries; an operational ontology models entities, relationships, constraints, and governed actions over live state. Most enterprises need both, connected through consistent identifiers and governance. The Northstar order-to-cash flow shows how a metric question and an action question use different but related context.

## References

- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview*, https://www.w3.org/TR/owl2-overview/.
- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, https://www.w3.org/TR/rdf11-concepts/.
- **[STD-SHACL]** W3C, *Shapes Constraint Language (SHACL)*, https://www.w3.org/TR/shacl/.
- **[PROD-DBT-SEMANTIC]** dbt Labs, *dbt Semantic Layer documentation*, https://docs.getdbt.com/docs/build/semantic-models.
- **[PROD-PALANTIR-FOUNDRY]** Palantir, *Foundry Ontology documentation*, https://www.palantir.com/docs/foundry/ontology/overview/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.
