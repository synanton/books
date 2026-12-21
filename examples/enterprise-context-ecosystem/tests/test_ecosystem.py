"""Tests for the Northstar synthetic enterprise context labs."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from agent.context_tools import NorthstarContext  # noqa: E402


AS_OF = "2026-12-21"


class NorthstarContextTests(unittest.TestCase):
    def setUp(self) -> None:
        self.ctx = NorthstarContext()

    def test_recognized_revenue_excludes_tax_and_respects_region(self) -> None:
        result = self.ctx.metric("recognized_revenue", "FinanceAnalyst", AS_OF)
        self.assertEqual(result["value"], 15000.0)
        self.assertTrue(result["excludes_tax"])
        self.assertEqual(result["evidence"], ["INV-1001", "INV-1002"])
        self.assertEqual(result["definition"], self.ctx.definition("recognized_revenue")["description"])

    def test_overdue_balance_respects_role_scope(self) -> None:
        support = self.ctx.metric("overdue_balance", "SupportAgent", AS_OF)
        analyst = self.ctx.metric("overdue_balance", "FinanceAnalyst", AS_OF)
        self.assertEqual(support["value"], 10000.0)
        self.assertEqual(analyst["value"], 7000.0)
        self.assertEqual(support["evidence"], ["INV-1003", "INV-1005"])

    def test_active_customer_definitions_are_scoped_not_merged(self) -> None:
        finance = self.ctx.active_customer_scope("finance", AS_OF)
        sales = self.ctx.active_customer_scope("sales", AS_OF)
        self.assertEqual(finance["owner"], "Finance")
        self.assertEqual(sales["owner"], "Sales")
        self.assertIn("A-100", finance["accounts"])
        self.assertIn("A-200", sales["accounts"])
        self.assertNotEqual(finance["accounts"], sales["accounts"])
        self.assertIn("scope", self.ctx.semantics["conflict"]["resolution"])

    def test_graph_traversal_excludes_proposed_edges_by_default(self) -> None:
        trusted = self.ctx.traverse("T-1", max_depth=3, include_proposed=False)
        proposed = self.ctx.traverse("T-1", max_depth=3, include_proposed=True)
        trusted_edge_ids = {edge["id"] for edge in trusted["edges"]}
        proposed_edge_ids = {edge["id"] for edge in proposed["edges"]}
        self.assertNotIn("E-7", trusted_edge_ids)
        self.assertIn("E-7", proposed_edge_ids)
        self.assertIn("E-7", trusted["excluded_proposed"])
        self.assertIn("ENT-600", {node["id"] for node in trusted["nodes"]})

    def test_identity_deterministic_and_review_queue(self) -> None:
        resolved = self.ctx.resolve_identity("crm", "C-1042")
        self.assertEqual(resolved["status"], "resolved")
        self.assertEqual(resolved["entity"]["canonical_id"], "ENT-500")
        review = self.ctx.resolve_identity("support", "S-77")
        self.assertEqual(review["status"], "needs_review")
        self.assertEqual(review["candidate"]["match"]["status"], "needs_review")

    def test_permission_redaction_and_denial(self) -> None:
        support = self.ctx.authorized_account_view("SupportAgent", "A-100")
        self.assertNotIn("credit_limit", support["account"])
        self.assertNotIn("contract_value", support["account"])
        self.assertIn("credit_limit", support["redacted_fields"])
        with self.assertRaises(PermissionError):
            self.ctx.authorized_account_view("FinanceAnalyst", "A-300")

    def test_ticket_field_redaction_and_entity_denial(self) -> None:
        rows = self.ctx.authorized_tickets("SupportAgent")
        self.assertTrue(all("subject" in row for row in rows))
        with self.assertRaises(PermissionError):
            self.ctx.authorized_tickets("FinanceAnalyst")

    def test_action_validation_rejects_unauthorized_and_requires_approval(self) -> None:
        rejected = self.ctx.propose_credit(
            "SalesRep",
            {"invoice_id": "INV-1003", "amount": 50, "reason": "goodwill", "idempotency_key": "k-1"},
        )
        self.assertEqual(rejected["status"], "rejected")
        proposal = self.ctx.propose_credit(
            "SupportAgent",
            {"invoice_id": "INV-1003", "amount": 120, "reason": "carrier delay four days", "idempotency_key": "k-2"},
        )
        self.assertEqual(proposal["status"], "pending_approval")
        denied = self.ctx.approve_and_execute(proposal["proposal_id"], "SupportAgent")
        self.assertEqual(denied["status"], "rejected")
        approved = self.ctx.approve_and_execute(proposal["proposal_id"], "FinanceManager")
        self.assertEqual(approved["status"], "executed")
        self.assertEqual(approved["credit_total_on_invoice"], 120.0)

    def test_action_idempotency_and_role_limit(self) -> None:
        over_limit = self.ctx.propose_credit(
            "SupportAgent",
            {"invoice_id": "INV-1003", "amount": 260, "reason": "large credit reason", "idempotency_key": "k-over"},
        )
        self.assertEqual(over_limit["status"], "rejected")
        self.assertEqual(over_limit["reason"], "amount_exceeds_role_limit")
        proposal = self.ctx.propose_credit(
            "SupportAgent",
            {"invoice_id": "INV-1003", "amount": 80, "reason": "short goodwill", "idempotency_key": "k-80"},
        )
        first = self.ctx.approve_and_execute(proposal["proposal_id"], "SupportAgent")
        second = self.ctx.approve_and_execute(proposal["proposal_id"], "SupportAgent")
        self.assertEqual(first["status"], "executed")
        self.assertEqual(second["status"], "duplicate_returned")
        self.assertEqual(self.ctx._credited["INV-1003"], 80.0)

    def test_invalid_preconditions(self) -> None:
        bad_status = self.ctx.propose_credit(
            "SupportAgent",
            {"invoice_id": "INV-1001", "amount": 10, "reason": "posted invoice", "idempotency_key": "k-3"},
        )
        self.assertEqual(bad_status["reason"], "invoice_not_open")
        no_reason = self.ctx.propose_credit(
            "SupportAgent",
            {"invoice_id": "INV-1003", "amount": 10, "reason": "no", "idempotency_key": "k-4"},
        )
        self.assertEqual(no_reason["reason"], "reason_too_short")
        missing_key = self.ctx.propose_credit(
            "SupportAgent",
            {"invoice_id": "INV-1003", "amount": 10, "reason": "valid reason", "idempotency_key": ""},
        )
        self.assertEqual(missing_key["reason"], "missing_idempotency_key")

    def test_portability_export_has_documented_limits(self) -> None:
        export = self.ctx.export_context()
        self.assertEqual(export["format"], "northstar-context-export-v1")
        self.assertEqual(export["ontology_version"], "1.0.0")
        self.assertEqual(len(export["semantic_definitions"]), 4)
        self.assertEqual(export["graph_nodes"], 9)
        self.assertEqual(export["graph_edges"], 7)
        self.assertTrue(any("policy" in note for note in export["portability_notes"]))
        turtle = self.ctx.export_turtle()
        self.assertIn("ns:Account", turtle)
        self.assertIn("ns:billedTo", turtle)

    def test_evaluation_golden_set_passes(self) -> None:
        cases = self.ctx.evaluate(AS_OF)
        self.assertEqual(len(cases), 8)
        failed = [case["id"] for case in cases if not case["passed"]]
        self.assertEqual(failed, [])

    def test_fixture_files_are_valid_json(self) -> None:
        for path in sorted((ROOT / "data").glob("*.json")):
            json.loads(path.read_text(encoding="utf-8"))
        for path in sorted((ROOT / "ontology").glob("*.json")):
            json.loads(path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
