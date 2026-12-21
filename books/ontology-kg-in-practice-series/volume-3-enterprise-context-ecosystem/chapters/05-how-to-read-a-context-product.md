# How to Read a Context Product

## Learning objectives and prerequisites

After this chapter, you should be able to:

- compare enterprise context products using one consistent template;
- separate a vendor's marketing category from its actual system boundary;
- evaluate product maturity, deployment dependencies, security, and portability;
- run a small, honest quick-start acceptance test without confusing a demo with production readiness.

Prerequisites are Chapters 1–4. No prior vendor product experience is required.

## Why a fixed template helps newcomers

Product marketing optimizes for differentiation: every vendor claims to be the "context layer" or the "ontology for AI." A fixed template forces the same questions for every product:

1. **At a glance:** vendor, category, users, use cases, deployment, maturity, official links.
2. **Problem:** what enterprise problem it solves and what it replaces or complements.
3. **Conceptual model:** main nouns, verbs, identity, permissions, and provenance.
4. **Architecture:** control plane, data plane, ingestion, storage, query, agent interfaces.
5. **Feature walkthrough:** a documented sequence with inputs, outputs, and governance boundary.
6. **Newbie quick start:** prerequisites, setup, a small meaningful result, cleanup, and tested status.
7. **Worked Northstar use case:** entities, relationships, source, query, evidence, permissions, optional action.
8. **Advantages and disadvantages:** strengths, weaknesses, and fit trade-offs.
9. **Limitations and risks:** maturity, lock-in, connector coverage, scale, cost, safety.
10. **Interoperability:** export, standards, protocols, and semantic loss.
11. **When to choose it:** best fit, poor fit, procurement questions, acceptance checklist.
12. **Verification, exercises, summary, references.**

## The importance of a tested-status statement

A vendor quick start is a documented recipe, not evidence that the book team executed it. Each quick start in this volume states:

- account type, cloud, region, and edition requirements;
- required roles and permissions;
- estimated setup effort and likely charges;
- required synthetic input data;
- documented steps, with secrets excluded;
- expected result and verification method;
- cleanup and cost-control steps;
- the date the status was checked and whether the book team tested it.

If a tenant cannot be reproduced in CI, the chapter labels the path **Documented walkthrough** and provides a vendor-neutral substitution in the companion example. Never use a screenshot or recorded demo as proof of a fresh reproduction.

## Plain-English reading guide for each product

For newcomers, use four questions before reading product details:

- **What is the product's center of gravity?** Tables and metrics, catalog assets, business entities and actions, documents, or graph relationships?
- **Who is the intended user?** Data engineer, analytics engineer, domain steward, application developer, operations team, or agent runtime?
- **What does the enterprise still have to build?** Identity resolution, policy propagation, connectors, evaluation, and action safety are frequently only partly covered.
- **What is the exit path?** Can definitions, entities, relationships, and evidence be exported in a usable format?

## Product maturity and evidence labels

| Label | Meaning for a reader |
|---|---|
| **GA** | Official docs confirm general availability, subject to region/SKU qualification. |
| **Preview** | Limited availability; APIs and limits may change; not production-equivalent. |
| **Experimental** | Research code or early access; expect engineering work. |
| **Documented** | Product documentation describes the capability; not independently tested here. |
| **Tested** | Book team reproduced a workflow with recorded environment and date. |
| **Recorded** | Preserved historical result; not automatically reproducible now. |
| **Planned** | Roadmap or announcement; do not treat as implemented. |
| **Engineering recommendation** | Author's assessment using stated criteria, not a vendor fact. |

| Interoperability check | What to record |
|---|---|
| Export formats | CSV, JSON, RDF, SQL DDL, OpenAPI, MCP schemas, platform bundle. |
| Standards used | RDF/OWL, SHACL, JSON-LD, SQL, OpenAPI, MCP. |
| Query portability | Can another agent call the same semantics? Is the query proprietary? |
| Lossy points | Are constraints, provenance, permissions, or actions lost on export? |
| Test performed | Round-trip export/import on a small Northstar subset with expected diff. |

## Context lifecycle across products

Every product in Part II implements part of a common lifecycle. Use this figure to locate its primary responsibilities and gaps.

![Figure 5.1 — Context lifecycle from discovery to evaluation](../../shared/diagrams/build/v3-context-lifecycle.svg)

*Figure 5.1. Discover, propose, review, publish, consume, evaluate, and retire context. Products often own only a subset of these stages. Source: `shared/diagrams/v3-context-lifecycle.dot`.*

| Stage | Typical owner | Evidence to ask for |
|---|---|---|
| Discover/ingest | Connectors, catalog, pipeline team | Source identity, freshness, permissions |
| Propose/model | Steward, engineer, extraction component | Definition, rationale, evidence references |
| Review/approve | Domain owner/steward | Reviewer, date, validation and conflict check |
| Publish/version | Control plane | Version, effective date, rollback capability |
| Consume/retrieve | Data plane, agent tools | Caller identity, evidence, policy decision |
| Evaluate/monitor | Platform and AI owners | Golden tests, telemetry, incident feedback |
| Retire/rollback | Owner and platform | Deprecation notice, re-projection, audit |

## How to run a fair product comparison

Avoid a single "winner" score unless weights are tied to a workload. Prefer workload profiles:

- **Analytical metrics:** governed definitions and validated SQL patterns.
- **Operational actions:** entity graph, preconditions, approval, audit.
- **Cloud-native simplicity:** managed connectors, identity integration, low ops.
- **Portability and control:** open formats, self-hosting, exportability.
- **Newbie enablement:** documentation quality, sandbox access, time to first useful result.

For each product, record strengths and disadvantages explicitly. A product can be excellent for an analytics team using its warehouse and poor for an enterprise that needs cross-domain identity and governed writes. The template makes this explicit rather than hiding it in a feature count.

## Data trace: a product evaluation case set

A fair product evaluation uses the same small data set and the same expected intermediate and output records for every candidate. This miniature case set is enough to expose differences in evidence, identity, permissions, freshness and action behavior.

### Input

```json
[
  {
    "case_id": "G-01",
    "question": "What is recognized revenue for EMEA?",
    "caller": {"role": "FinanceAnalyst", "region_scope": "EMEA"},
    "as_of": "2026-12-21",
    "expected_value": 15000.0,
    "expected_evidence": ["INV-1001", "INV-1002"],
    "expected_definition_owner": "Finance"
  },
  {
    "case_id": "G-05",
    "question": "Show account A-100.",
    "caller": {"role": "SupportAgent"},
    "expected_absent_fields": ["credit_limit", "contract_value"],
    "expected_evidence": ["A-100"]
  },
  {
    "case_id": "G-06",
    "question": "Propose a USD 120 goodwill credit for INV-1003.",
    "caller": {"role": "SupportAgent"},
    "expected_intermediate": {"requires_approval": true, "status": "pending_approval"},
    "expected_negative_control": "SalesRep proposal is rejected"
  }
]
```

### Intermediate

Each candidate produces one normalized record per case, independent of its internal terminology. This is the artifact to compare:

```json
{
  "product": "candidate-x",
  "case_id": "G-01",
  "result": {
    "value": 15000.0,
    "definition_used": {"name": "recognized_revenue", "owner": "Finance", "version": "1.0.0"},
    "evidence": ["INV-1001", "INV-1002"],
    "freshness": {"as_of": "2026-12-21", "source_snapshot": "2026-12-21T06:00Z"},
    "policy": {"allowed": true, "redactions": []}
  },
  "checks": {
    "semantic_correct": true,
    "evidence_complete": true,
    "permission_negative_case": "not-applicable",
    "latency_ms": 840,
    "estimated_cost": "0.03 USD"
  },
  "product_notes": ["definition version was not exposed; obtained from project config"]
}
```

For a permission or action case, record the negative control separately so a polished happy path cannot hide a safety gap:

```json
{
  "product": "candidate-x",
  "case_id": "G-05-negative",
  "input": {"caller": {"role": "SupportAgent"}, "target": "A-100"},
  "expected": {"redacted_fields": ["credit_limit", "contract_value"], "leak": false},
  "actual": {"returned_fields": ["account_id", "name", "canonical_entity", "region", "segment", "owner"], "leak": false},
  "passed": true
}
```

### Output

A product-fit report summarizes pass/fail and limits before anyone looks at a vendor dashboard:

```json
{
  "workload": "Northstar finance and support pilot",
  "candidate": "candidate-x",
  "cases_total": 12,
  "cases_passed": 10,
  "blocking_failures": [
    {"case_id": "G-06-negative", "reason": "agent received a generic write tool; proposal bypassed approval workflow"}
  ],
  "strengths": ["clear definitions", "fast metric answers", "good evidence links"],
  "limitations": ["typed page export omitted ownership", "no row-level policy test result"],
  "recommendation": "conditional pilot with external approval service; rerun after policy fix",
  "checked_at": "2026-12-21"
}
```

A readable output version for reviewers:

```text
Product candidate-x, workload Northstar finance/support pilot, 10/12 cases passed.
Blocking failure: generic write tool bypassed the credit approval workflow.
Export test: typed pages exported as text; owner and permissions were lost.
Decision: conditional pilot only if write tools are removed and policy tests pass.
```

The newbie lesson is to compare normalized evidence, negative cases and exported artifacts—not slide decks. If a product cannot produce an intermediate record with evidence and policy decision, mark that as an observability gap.

## Verification and acceptance checklist

A minimal proof of concept should include:

- one synthetic domain with at least two sources;
- one conflicting definition that a steward resolves;
- one identity merge across sources;
- one permission test with an allowed and a denied caller;
- one agent query returning evidence;
- one export test;
- one documented limitation accepted or mitigated.

Record pass/fail and evidence for each item. If a vendor cannot support a negative test, that limitation matters more than a polished happy-path demo.

## Common mistakes and trade-offs

- **Comparing labels to labels.** Map each feature to the reference architecture before comparing.
- **Believing a quick start is a security test.** Most quick starts validate happy-path connectivity, not row-level policy.
- **Ignoring operational cost.** Connectors, identity mapping, governance, and upgrades are recurring costs.
- **Overweighting demo speed.** A fast first result can mask expensive lock-in or missing audit.
- **Treating preview features as GA.** Check status by region and edition on the date of evaluation.

## Exercises with expected outcomes

1. Score one product of your choice with the template. **Expected:** a completed one-page profile with explicit unknowns marked as "verify."
2. Design a five-question acceptance test for a context product. **Expected:** includes a semantic conflict, an identity case, a permission-negative case, a provenance check, and an export check.
3. Label a vendor claim "GA," "Preview," "Documented," or "Planned" using only its official documentation. **Expected:** justification cites the exact doc page and date.

## Summary

A consistent template turns product marketing into comparable evidence. The key questions are what the product models, who approves it, how identity and permissions flow, what an agent can call, what happens on export, and what the newbie must still build. Every product chapter in Part II follows this template so readers can compare products on the same terms.

## References

- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[STD-OPENAPI]** OpenAPI Specification, https://spec.openapis.org/oas/latest.html.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.
