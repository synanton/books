#!/usr/bin/env python3
"""Run the vendor-neutral Northstar Volume III labs offline."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agent.context_tools import NorthstarContext  # noqa: E402

BUILD = ROOT / "build"


def main() -> int:
    BUILD.mkdir(exist_ok=True)
    ctx = NorthstarContext()
    as_of = "2026-12-21"

    finance_active = ctx.active_customer_scope("finance", as_of)
    sales_active = ctx.active_customer_scope("sales", as_of)
    revenue = ctx.metric("recognized_revenue", "FinanceAnalyst", as_of)
    overdue = ctx.metric("overdue_balance", "SupportAgent", as_of)
    trusted_path = ctx.traverse("T-1", max_depth=3, include_proposed=False)
    proposed_path = ctx.traverse("T-1", max_depth=3, include_proposed=True)
    resolved = ctx.resolve_identity("crm", "C-1042")
    review = ctx.resolve_identity("support", "S-77")
    support_account = ctx.authorized_account_view("SupportAgent", "A-100")
    finance_account = ctx.authorized_account_view("FinanceAnalyst", "A-100")

    invalid = ctx.propose_credit(
        "SalesRep",
        {"invoice_id": "INV-1003", "amount": 50, "reason": "not allowed", "idempotency_key": "lab-1"},
    )
    proposal = ctx.propose_credit(
        "SupportAgent",
        {"invoice_id": "INV-1003", "amount": 120, "reason": "carrier delay four days", "idempotency_key": "lab-credit-1"},
    )
    execution = ctx.approve_and_execute(proposal["proposal_id"], "FinanceManager")
    duplicate = ctx.approve_and_execute(proposal["proposal_id"], "FinanceManager")

    export = ctx.export_context()
    (BUILD / "context_export.json").write_text(
        json.dumps(export, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (BUILD / "trusted_context.ttl").write_text(ctx.export_turtle(), encoding="utf-8")

    evaluation = ctx.evaluate(as_of)
    (BUILD / "evaluation_report.json").write_text(
        json.dumps(
            {
                "as_of": as_of,
                "passed": sum(1 for case in evaluation if case["passed"]),
                "total": len(evaluation),
                "cases": evaluation,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    report = {
        "lab": "northstar-enterprise-context-ecosystem",
        "as_of": as_of,
        "execution_status": "executed successfully",
        "lab1_scope_conflict": {
            "finance": finance_active,
            "sales": sales_active,
        },
        "lab2_metrics": {"recognized_revenue": revenue, "overdue_balance": overdue},
        "lab3_graph": {
            "trusted_edges": sorted(edge["id"] for edge in trusted_path["edges"]),
            "trusted_nodes": sorted(node["id"] for node in trusted_path["nodes"]),
            "excluded_proposed": trusted_path["excluded_proposed"],
            "proposed_edge_present_when_requested": any(
                edge["id"] == "E-7" for edge in proposed_path["edges"]
            ),
        },
        "lab4_identity": {"resolved": resolved, "review": review},
        "lab5_permissions": {
            "support_agent_view": support_account,
            "finance_analyst_view": finance_account,
        },
        "lab6_action": {
            "invalid_proposal": invalid,
            "proposal": proposal,
            "execution": execution,
            "duplicate_retry": duplicate,
            "audit_events": len(ctx.audit_trail()),
        },
        "lab7_portability": {
            "format": export["format"],
            "semantic_definitions": len(export["semantic_definitions"]),
            "portability_notes": export["portability_notes"],
        },
        "lab8_evaluation": {
            "passed": sum(1 for case in evaluation if case["passed"]),
            "total": len(evaluation),
        },
    }
    (BUILD / "report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    passed = sum(1 for case in evaluation if case["passed"])
    print("Northstar Volume III vendor-neutral labs")
    print(f"- Active customer conflict: Finance={finance_active['accounts']} Sales={sales_active['accounts']}")
    print(f"- Metrics: revenue EMEA={revenue['value']}, overdue all={overdue['value']}")
    print(f"- Graph trusted edges: {report['lab3_graph']['trusted_edges']} (excluded proposed: {report['lab3_graph']['excluded_proposed']})")
    print(f"- Identity: C-1042 -> {resolved.get('entity', {}).get('canonical_id')}; S-77 -> {review['status']}")
    print(f"- Permissions: SupportAgent redacted={support_account['redacted_fields']}; FinanceAnalyst region scope enforced")
    print(f"- Action: {proposal['status']} -> {execution['status']}; retry={duplicate['status']}; credited={execution.get('credit_total_on_invoice')}")
    print(f"- Evaluation: {passed}/{len(evaluation)} golden cases passed")
    print(f"- Outputs: {BUILD / 'report.json'}, {BUILD / 'context_export.json'}, {BUILD / 'trusted_context.ttl'}")
    if passed != len(evaluation):
        print("EVALUATION FAILURES PRESENT", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
