# Enterprise Context Ecosystem — Northstar companion example

A vendor-neutral, synthetic companion for **Volume III: Enterprise Context Ecosystem**. It runs offline with the Python standard library and demonstrates the practices the book calls for:

- separating metric definitions from entity/relationship semantics;
- keeping conflicting definitions explicitly scoped instead of silently merging them;
- canonical identity with aliases, review queue, and provenance;
- graph paths that exclude proposed/inferred edges by default;
- identity-aware field and region filtering;
- governed actions with preconditions, approval, idempotency, and audit;
- portability export with documented losses;
- an executable golden-question evaluation set.

All data is synthetic. No cloud account, model provider, GPU, or Synanton repository is required.

## Prerequisites

Python 3.12 with the standard library only; no network, cloud account, GPU, or external package is required. All data is synthetic.

## Quick start

From this directory (`examples/enterprise-context-ecosystem/`):

```bash
python3 run_lab.py
python3 -m unittest discover -s tests -v
```

Expected summary:

```text
Northstar Volume III vendor-neutral labs
- Active customer conflict: Finance=['A-100', 'A-300', 'A-400'] Sales=['A-100', 'A-200']
- Metrics: revenue EMEA=15000.0, overdue all=10000.0
- Graph trusted edges: ['E-2', 'E-5', 'E-6'] (excluded proposed: ['E-7'])
- Identity: C-1042 -> ENT-500; S-77 -> needs_review
- Permissions: SupportAgent redacted=['contract_value', 'credit_limit']; FinanceAnalyst region scope enforced
- Action: pending_approval -> executed; retry=duplicate_returned; credited=120.0
- Evaluation: 8/8 golden cases passed
```

Exact output is recorded in `VERIFICATION.md` and `build/report.json`; rerun the commands to reproduce.

## Directory map

| Path | Purpose |
|---|---|
| `data/` | Synthetic accounts, invoices, orders, tickets, policy text, roles, identity crosswalk |
| `semantic/metrics.json` | Metric definitions and the active-customer conflict record |
| `dbt/models/northstar.yml` | Example dbt semantic model/metric definitions for comparison with Chapter 14 |
| `ontology/northstar.json` | Machine-readable ontology: types, properties, relationships, constraints, action |
| `ontology/northstar.ttl` | Equivalent Turtle/RDF sketch of types and properties |
| `ontology/shapes.ttl` | SHACL shapes for valid/invalid invoice and account examples |
| `graph/northstar_graph.json` | Entity graph with approved and proposed edges |
| `actions/action_policy.json` | Policy thresholds, approval, idempotency, audit requirements |
| `agent/context_tools.py` | Deterministic context tools implementing the contracts |
| `run_lab.py` | Runs eight labs and writes `build/` artifacts |
| `tests/test_ecosystem.py` | Positive and negative automated tests |
| `build/` | Generated report, context export, trusted Turtle, evaluation report |

## Labs and expected outcomes

| Lab | What to run/inspect | Expected outcome |
|---|---|---|
| 1 Context landscape | `semantic/metrics.json` and `ontology/northstar.json` | Metric definitions and entity relationships are separate; the action is governed |
| 2 Governed metrics | `ctx.metric("recognized_revenue", "FinanceAnalyst", as_of)` | 15,000.00 for EMEA, tax excluded, evidence = INV-1001/INV-1002 |
| 3 Ontology and graph | `ctx.traverse("T-1")` | Trusted path excludes proposed edge E-7; proposed edge absent unless requested |
| 4 Identity | `ctx.resolve_identity("crm","C-1042")` and `("support","S-77")` | Deterministic match resolves ENT-500; fuzzy candidate waits for review |
| 5 Permissions | `ctx.authorized_account_view("SupportAgent","A-100")` | `credit_limit` and `contract_value` redacted; out-of-region access denied |
| 6 Conflict handling | `ctx.active_customer_scope("finance" / "sales", as_of)` | Different account lists; each answer exposes its scope and owner |
| 7 Governed action | `ctx.propose_credit(...)` then `ctx.approve_and_execute(...)` | Approval required above 100; duplicate retry returns same result; audit trail grows |
| 8 Evaluation and portability | `ctx.evaluate(as_of)` and `ctx.export_context()` | 8/8 cases pass; export lists portable vs non-portable concerns |

## Verification

Run the commands above and compare with the expected summary; see [`VERIFICATION.md`](VERIFICATION.md) for the recorded execution, test outcomes, and limitations.

## Newcomer walkthrough

1. Read `README.md` for Volume III and Chapters 1–4.
2. Run the lab and tests and open `build/report.json`.
3. Change one synthetic invoice amount, rerun, and observe metric/evidence changes.
4. Add a new role or deny a field in `data/roles.json` and write a negative test.
5. Try exporting the context and map the RDF/Turtle file to your own triplestore if available.
6. Compare the same questions against one real product in a sandbox using the Chapter 5 template and Chapter 24 scorecard.

## Deliberate limitations

- The "ontology" is a small synthetic exercise, not a general OWL reasoner.
- Policy, approval, and redaction are implemented in application code to demonstrate required contracts; a product may implement them differently or not at all.
- `ontology/northstar.ttl` and `shapes.ttl` are illustrative and are not loaded by an RDF validator in the core run (no external dependencies). Optional validation is noted in `VERIFICATION.md`.
- Action side effects are simulated in memory; idempotency and audit are demonstrated, not distributed-transaction hardened.
- Cloud vendor quick starts in the book are documented walkthroughs; none is executed by this example.
