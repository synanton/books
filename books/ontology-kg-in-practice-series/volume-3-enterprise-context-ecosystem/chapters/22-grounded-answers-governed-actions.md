# From Grounded Answers to Governed Actions

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish read-only reasoning, proposals, approvals, and executed actions;
- design a risk-tiered action model with preconditions, authorization, idempotency, and audit;
- explain compensation or transaction patterns for side effects;
- evaluate whether a context product's action capability is safe enough for a pilot.

Prerequisites are Chapters 1–21 and basic API/transaction concepts.

## Why actions require a different discipline

A wrong answer can mislead a user; a wrong action can change a customer's balance, send a shipment, delete a record, or violate a contract. The same model that helped retrieve context must not be given unrestricted write tools. Governed actions combine domain ontology, policy, workflow, and transactional reliability.

![Figure 22.1 — Agent action authorization sequence](../../shared/diagrams/build/v3-agent-action-authorization.svg)

*Figure 22.1. An agent proposes an action; the action service validates schema and preconditions, checks identity and risk policy, obtains approval when required, executes idempotently, and records audit. Source: `shared/diagrams/v3-agent-action-authorization.dot`.*

## A risk-tiered action model

| Tier | Examples | Typical controls |
|---|---|---|
| 0 — Read/analyze | Query metrics, search policy, explain graph path | Identity-aware retrieval, evidence, rate limits |
| 1 — Draft/propose | Draft a customer reply, propose a ticket update, recommend credit | No side effect; human reviews/commits |
| 2 — Low-risk automated write | Add a tag, create a draft record, log a note | Scoped permission, preconditions, idempotency, audit, easy undo |
| 3 — Business-impacting write | Issue credit, change account owner, update contract status | Explicit approval workflow, threshold by role, validation, audit, notification |
| 4 — High-risk/irreversible | Delete customer record, large payment, production change | Multi-party approval, break-glass policy, dry-run/simulation, strong audit |

Start pilots at Tier 1. Add Tier 2 only after identity, audit, and rollback are proven. Treat Tier 3/4 as workflow systems with AI assistance, not free-form agent actions.

## Action definition essentials

A well-designed action contract includes:

- **Name and semantic type:** `IssueGoodwillCredit` linked to an ontology action type.
- **Inputs/schema:** typed fields, required/optional, validation rules, currency/unit constraints.
- **Target object and preconditions:** object ID, current state requirements, optimistic concurrency/version check (e.g., invoice status still `OPEN`, no existing credit for the same request).
- **Authorization:** caller identity, role/attribute policy, object-level permission, separation of duties (proposer cannot approve above threshold).
- **Approval:** threshold, workflow, delegate, timeout/expiry, reason text, evidence link.
- **Side effects:** which external systems are called; ordering; whether partial failure can occur.
- **Idempotency:** unique request key/idempotency token so retries do not create duplicate credits.
- **Execution semantics:** synchronous or asynchronous status, outbox/transactional pattern, compensation if downstream fails.
- **Audit:** immutable event with actor, agent, tool/model version, request, approval, precondition snapshot, result, and timestamps.
- **Simulation/dry-run:** ability to evaluate action without side effects before execution.
- **Rate/size limits:** maximum amount, frequency, and scope to contain errors.

The action should be enforced by the server, not by prompt instructions. An LLM can propose invalid parameters; the action service must reject them.

## Human-in-the-loop design

Good HITL is not just "a human clicks approve." It requires:

- the reviewer sees the evidence, proposed action, parameters, and risk rationale;
- the reviewer can modify or reject with a reason;
- approval is bound to a specific request/context version (no replay of approval for different values);
- timeouts and escalation are defined;
- the reviewer's authority is verified at approval time, not only at proposal;
- there is an audit trail from proposal to execution.

For sensitive domains (finance, healthcare, employment), approvals and communications may require additional legal/policy review. The example in this book is synthetic and not domain advice.

## Failure handling and compensation

Actions touching multiple systems need explicit consistency design:

- **Synchronous atomic transactions** are rare across SaaS systems; do not assume them.
- **Outbox pattern:** write action intent and audit in a transaction, then process delivery asynchronously with retries.
- **Idempotency keys:** pass the same key to downstream APIs; store results.
- **Saga/compensation:** if step 2 fails after step 1 (e.g., credit created in billing but CRM note fails), record a compensating action or reconciliation task.
- **Unknown outcome:** if a timeout makes side-effect status uncertain, query/reconcile before retrying.
- **Poison requests:** quarantine repeatedly failing actions for human review.
- **Kill switch:** disable specific action types quickly if a defect is discovered.

## Worked use case

Northstar's `IssueGoodwillCredit` action:

1. **Proposal:** Support Agent sees a delayed shipment linked to invoice `INV-204`. It proposes a credit of USD 120 with reason "carrier delay 4 days" and evidence links.
2. **Validation:** action service checks amount ≥ 0, invoice is `OPEN`, credit less than remaining balance, reason present, no duplicate idempotency key.
3. **Policy:** Support Agent may propose up to USD 250; requires Finance Manager approval above USD 100. This proposal routes to a Finance Manager.
4. **Approval:** manager sees evidence, invoice state snapshot, and amount; approves. Approval records request version and context version.
5. **Execution:** action service re-checks invoice state version (optimistic lock), creates a credit in billing with idempotency key, then writes an audit event and updates the ontology object.
6. **Failure test:** billing API times out after accepting the request. Retry reuses the idempotency key; billing returns the same credit instead of creating a second. If integration still fails, a reconciliation task is created.
7. **Negative tests:** unauthorized user cannot propose; proposer cannot approve own high-risk request; stale invoice state rejects; exceeding balance rejects; duplicate request returns existing result.

**Newbie lesson:** most of the work is in validation, state checks, authorization, and reconciliation — not in the LLM prompt.

## Practical verification and review

A minimum action safety test matrix:

| Test | Expected result |
|---|---|
| Unauthorized proposer | Denied; no side effect; audit event |
| Proposer self-approval above threshold | Denied or routed to independent approver |
| Invalid parameter | Rejected with schema error before side effect |
| Stale object state | Rejected due to precondition/concurrency mismatch |
| Duplicate retry | Same result returned; single side effect |
| Partial downstream failure | Recorded as pending/failed; reconciliation or compensation path exists |
| Approval replay with changed amount | Rejected; approval bound to request version |
| Kill switch | New proposals blocked; status visible |

Expected outcome: every row is testable and produces audit evidence. If a product cannot demonstrate a row, document it as an implementation gap.

## Common mistakes and trade-offs

- **Giving the agent a general write API.** Actions should be specific and validated.
- **Relying on the model for preconditions.** Server-side enforcement is mandatory.
- **Approval bindings that do not pin parameters.** A changed amount could reuse approval.
- **No idempotency.** Retries create duplicate credits/orders.
- **Ignoring partial failure.** Cross-system writes fail in the middle.
- **Unbounded automation.** Thresholds and rate limits contain blast radius.
- **No kill switch or rollback plan.** Incidents become prolonged.

## Exercises with expected outcomes

1. Define `IssueGoodwillCredit` inputs, preconditions, policy thresholds, and audit fields. **Expected:** complete contract with idempotency and approval binding.
2. Write negative tests for unauthorized, stale state, duplicate retry, and self-approval. **Expected:** each test names expected status and audit event.
3. Simulate partial failure between billing and CRM. **Expected:** idempotent retry and reconciliation/compensation described.

## Summary

Governed actions extend context from answers to state changes. Use risk tiers, typed action definitions, server-side validation and authorization, approval bound to request versions, idempotency, reconciliation/compensation, and immutable audit. Products with operational ontology/action models are strong candidates, but the enterprise must still test negative cases and integrate with its own policy and workflow requirements.

## References

- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[PROD-PALANTIR-AIP]** Palantir, *AIP and Foundry action documentation*, https://www.palantir.com/docs/foundry/aip/overview/ and https://www.palantir.com/docs/foundry/ontology/overview/.
- **[PROD-PALANTIR-FOUNDRY]** Palantir, *Foundry Ontology documentation*, https://www.palantir.com/docs/foundry/ontology/overview/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/` action workflow and tests.
