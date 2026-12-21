"""Deterministic Northstar context tools for the Volume III labs.

Standard library only. All data is synthetic. This module demonstrates the
contracts a context product or agent tool should preserve; it is not a
production implementation.
"""

from __future__ import annotations

import csv
import json
from datetime import date, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
SEMANTIC = ROOT / "semantic"
ONTOLOGY = ROOT / "ontology"
GRAPH = ROOT / "graph"
ACTIONS = ROOT / "actions"


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


class NorthstarContext:
    def __init__(self) -> None:
        self.accounts = {
            row["account_id"]: row for row in _read_csv(DATA / "accounts.csv")
        }
        self.invoices = {
            row["invoice_id"]: row for row in _read_csv(DATA / "invoices.csv")
        }
        self.orders = {
            row["order_id"]: row for row in _read_csv(DATA / "orders.csv")
        }
        self.tickets = {
            row["ticket_id"]: row for row in _read_csv(DATA / "tickets.csv")
        }
        self.roles = _read_json(DATA / "roles.json")["roles"]
        self.identity = _read_json(DATA / "identity.json")
        self.semantics = _read_json(SEMANTIC / "metrics.json")
        self.ontology = _read_json(ONTOLOGY / "northstar.json")
        self.graph = _read_json(GRAPH / "northstar_graph.json")
        self.action_policy = _read_json(ACTIONS / "action_policy.json")["actions"]
        self._proposals: dict[str, dict[str, Any]] = {}
        self._proposal_seq = 0
        self._idempotent_results: dict[str, dict[str, Any]] = {}
        self._audit: list[dict[str, Any]] = []
        self._credited: dict[str, float] = {}

    # --- Semantic layer -------------------------------------------------
    def definition(self, name: str) -> dict[str, Any]:
        try:
            return self.semantics["definitions"][name]
        except KeyError as exc:
            raise KeyError(f"unknown definition: {name}") from exc

    def active_customer_scope(self, scope: str, as_of: str) -> dict[str, Any]:
        as_of_date = date.fromisoformat(as_of)
        if scope == "finance":
            window = as_of_date - timedelta(days=90)
            selected = sorted(
                {
                    inv["account_id"]
                    for inv in self.invoices.values()
                    if inv["status"] == "POSTED"
                    and inv["posted_date"]
                    and window <= date.fromisoformat(inv["posted_date"]) <= as_of_date
                }
            )
            definition = self.definition("active_customer_finance")
        elif scope == "sales":
            window = as_of_date - timedelta(days=180)
            selected = sorted(
                {
                    order["account_id"]
                    for order in self.orders.values()
                    if order["status"] == "OPEN"
                    and order["order_date"]
                    and window <= date.fromisoformat(order["order_date"]) <= as_of_date
                }
            )
            definition = self.definition("active_customer_sales")
        else:
            raise ValueError("scope must be 'finance' or 'sales'")
        return {
            "scope": scope,
            "term": "active customer",
            "accounts": selected,
            "definition": definition["description"],
            "owner": definition["owner"],
        }

    def _region_for_account(self, account_id: str) -> str:
        return self.accounts[account_id]["region"]

    def _authorized_account_ids(self, role: str) -> set[str]:
        role_cfg = self.roles[role]
        return {
            account_id
            for account_id, account in self.accounts.items()
            if account["region"] in role_cfg["allowed_regions"]
        }

    def metric(self, name: str, role: str, as_of: str) -> dict[str, Any]:
        role_cfg = self.roles[role]
        if "invoice" not in role_cfg["allowed_entities"]:
            raise PermissionError(f"role {role} cannot query invoices")
        if name not in {"recognized_revenue", "overdue_balance"}:
            raise KeyError(f"unsupported metric: {name}")
        definition = self.definition(name)
        allowed_accounts = self._authorized_account_ids(role)
        as_of_date = date.fromisoformat(as_of)
        total = 0.0
        contributing: list[str] = []
        for invoice in self.invoices.values():
            if invoice["account_id"] not in allowed_accounts:
                continue
            if name == "recognized_revenue":
                include = invoice["status"] == "POSTED"
            else:
                include = (
                    invoice["status"] == "OPEN"
                    and date.fromisoformat(invoice["due_date"]) < as_of_date
                )
            if include:
                total += float(invoice["amount"])
                contributing.append(invoice["invoice_id"])
        return {
            "metric": name,
            "value": round(total, 2),
            "definition": definition["description"],
            "owner": definition["owner"],
            "version": self.ontology["version"],
            "as_of": as_of,
            "role": role,
            "evidence": sorted(contributing),
            "excludes_tax": definition.get("excludes_tax", False),
        }

    # --- Graph and identity --------------------------------------------
    def traverse(
        self, start_id: str, max_depth: int = 2, include_proposed: bool = False
    ) -> dict[str, Any]:
        nodes = {node["id"]: node for node in self.graph["nodes"]}
        if start_id not in nodes:
            raise KeyError(f"unknown node: {start_id}")
        adjacency: dict[str, list[dict[str, Any]]] = {}
        for edge in self.graph["edges"]:
            if edge.get("status") == "proposed" and not include_proposed:
                continue
            adjacency.setdefault(edge["from"], []).append(edge)
            adjacency.setdefault(edge["to"], []).append(edge)
        visited = {start_id}
        edges: dict[str, dict[str, Any]] = {}
        frontier = [start_id]
        for _ in range(max_depth):
            next_frontier: list[str] = []
            for current in frontier:
                for edge in adjacency.get(current, []):
                    edge_id = edge["id"]
                    other = edge["to"] if edge["from"] == current else edge["from"]
                    edges[edge_id] = edge
                    if other not in visited:
                        visited.add(other)
                        next_frontier.append(other)
            frontier = next_frontier
            if not frontier:
                break
        return {
            "start": start_id,
            "max_depth": max_depth,
            "include_proposed": include_proposed,
            "nodes": [nodes[node_id] for node_id in sorted(visited)],
            "edges": list(edges.values()),
            "excluded_proposed": [
                edge["id"]
                for edge in self.graph["edges"]
                if edge.get("status") == "proposed" and not include_proposed
            ],
        }

    def resolve_identity(self, source_system: str, source_key: str) -> dict[str, Any]:
        for entity in self.identity["canonical_entities"]:
            for alias in entity["aliases"]:
                if (
                    alias["source_system"] == source_system
                    and alias["source_key"] == source_key
                ):
                    return {"status": "resolved", "entity": entity}
        for item in self.identity["review_queue"]:
            if (
                item["candidate_source"] == source_system
                and item["candidate_key"] == source_key
            ):
                return {"status": "needs_review", "candidate": item}
        return {"status": "unresolved", "source_system": source_system, "source_key": source_key}

    # --- Permission-aware views ----------------------------------------
    def authorized_account_view(self, role: str, account_id: str) -> dict[str, Any]:
        role_cfg = self.roles[role]
        if "account" not in role_cfg["allowed_entities"]:
            raise PermissionError(f"role {role} cannot read accounts")
        account = self.accounts[account_id]
        if account_id not in self._authorized_account_ids(role):
            raise PermissionError(f"account {account_id} is outside role region scope")
        denied = {
            field.split(".", 1)[1]
            for field in role_cfg["denied_fields"]
            if field.startswith("account.")
        }
        view = {}
        for field, value in account.items():
            if field in denied:
                continue
            view[field] = value
        return {
            "role": role,
            "account": view,
            "redacted_fields": sorted(denied),
            "policy": "deny-by-default fields and region scope",
        }

    def authorized_tickets(self, role: str) -> list[dict[str, Any]]:
        role_cfg = self.roles[role]
        if "ticket" not in role_cfg["allowed_entities"]:
            raise PermissionError(f"role {role} cannot read tickets")
        allowed_accounts = self._authorized_account_ids(role)
        denied_fields = {
            field.split(".", 1)[1]
            for field in role_cfg["denied_fields"]
            if field.startswith("tickets.")
        }
        rows = []
        for ticket in self.tickets.values():
            if ticket["account_id"] not in allowed_accounts:
                continue
            rows.append(
                {
                    key: value
                    for key, value in ticket.items()
                    if key not in denied_fields
                }
            )
        return rows

    # --- Governed action ------------------------------------------------
    def _validate_credit_request(
        self, role: str, request: dict[str, Any]
    ) -> tuple[bool, str]:
        if role not in self.roles:
            return False, "unknown_role"
        policy = self.action_policy["IssueGoodwillCredit"]
        if role not in policy["proposal_roles"]:
            return False, "role_not_allowed_to_propose"
        invoice_id = request.get("invoice_id")
        if invoice_id not in self.invoices:
            return False, "unknown_invoice"
        invoice = self.invoices[invoice_id]
        if invoice["status"] != "OPEN":
            return False, "invoice_not_open"
        amount = request.get("amount")
        if not isinstance(amount, (int, float)) or amount <= 0:
            return False, "invalid_amount"
        remaining = float(invoice["amount"]) - self._credited.get(invoice_id, 0.0)
        if amount > remaining:
            return False, "amount_exceeds_remaining_balance"
        role_limit = float(self.roles[role]["max_action_amount"])
        if amount > role_limit:
            return False, "amount_exceeds_role_limit"
        if len(str(request.get("reason", "")).strip()) < 5:
            return False, "reason_too_short"
        if not str(request.get("idempotency_key", "")).strip():
            return False, "missing_idempotency_key"
        return True, "ok"

    def propose_credit(self, role: str, request: dict[str, Any]) -> dict[str, Any]:
        ok, reason = self._validate_credit_request(role, request)
        if not ok:
            self._audit.append(
                {
                    "event": "credit_rejected",
                    "role": role,
                    "request": request,
                    "reason": reason,
                }
            )
            return {"status": "rejected", "reason": reason, "audit": True}
        amount = float(request["amount"])
        requires_approval = amount > self.action_policy["IssueGoodwillCredit"]["approval_required_above"]
        self._proposal_seq += 1
        proposal_id = f"PROP-{self._proposal_seq:03d}"
        proposal = {
            "proposal_id": proposal_id,
            "status": "pending_approval" if requires_approval else "approved_pending_execution",
            "role": role,
            "request": {
                "invoice_id": request["invoice_id"],
                "amount": amount,
                "reason": request["reason"],
                "idempotency_key": request["idempotency_key"],
            },
            "requires_approval": requires_approval,
        }
        self._proposals[proposal_id] = proposal
        self._audit.append(
            {
                "event": "credit_proposed",
                "proposal_id": proposal_id,
                "role": role,
                "invoice_id": request["invoice_id"],
                "amount": amount,
                "requires_approval": requires_approval,
            }
        )
        return dict(proposal)

    def approve_and_execute(
        self, proposal_id: str, approver_role: str
    ) -> dict[str, Any]:
        proposal = self._proposals.get(proposal_id)
        if proposal is None:
            return {"status": "rejected", "reason": "unknown_proposal"}
        if proposal["status"] == "executed":
            return {"status": "duplicate_returned", "result": proposal["result"]}
        if proposal["requires_approval"]:
            if approver_role not in self.action_policy["IssueGoodwillCredit"]["approver_roles"]:
                return {"status": "rejected", "reason": "approver_not_authorized"}
            if approver_role == proposal["role"]:
                return {"status": "rejected", "reason": "separation_of_duties"}
        key = proposal["request"]["idempotency_key"]
        if key in self._idempotent_results:
            proposal["status"] = "executed"
            proposal["result"] = self._idempotent_results[key]
            return {"status": "duplicate_returned", "result": self._idempotent_results[key]}
        amount = proposal["request"]["amount"]
        invoice_id = proposal["request"]["invoice_id"]
        remaining = float(self.invoices[invoice_id]["amount"]) - self._credited.get(invoice_id, 0.0)
        if amount > remaining:
            proposal["status"] = "rejected"
            return {"status": "rejected", "reason": "amount_exceeds_remaining_balance"}
        self._credited[invoice_id] = self._credited.get(invoice_id, 0.0) + amount
        result = {
            "status": "executed",
            "proposal_id": proposal_id,
            "invoice_id": invoice_id,
            "amount": amount,
            "credit_total_on_invoice": round(self._credited[invoice_id], 2),
            "idempotency_key": key,
        }
        proposal["status"] = "executed"
        proposal["result"] = result
        self._idempotent_results[key] = result
        self._audit.append(
            {
                "event": "credit_executed",
                "proposal_id": proposal_id,
                "approver": approver_role,
                "invoice_id": invoice_id,
                "amount": amount,
                "idempotency_key": key,
            }
        )
        return result

    def audit_trail(self) -> list[dict[str, Any]]:
        return list(self._audit)

    # --- Portability ----------------------------------------------------
    def export_context(self) -> dict[str, Any]:
        return {
            "format": "northstar-context-export-v1",
            "ontology_version": self.ontology["version"],
            "ontology": self.ontology,
            "semantic_definitions": self.semantics["definitions"],
            "canonical_entities": self.identity["canonical_entities"],
            "graph_nodes": len(self.graph["nodes"]),
            "graph_edges": len(self.graph["edges"]),
            "portability_notes": [
                "Definitions, types, relationships, and constraints are exported.",
                "Role-based field redaction and action approval workflow are application policy; they are summarized, not automatically portable.",
                "Evidence source references are preserved as strings, not as immutable snapshots.",
            ],
        }

    def export_turtle(self) -> str:
        lines = [
            "@prefix ns: <https://example.org/northstar/> .",
            "@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .",
            "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .",
            "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
            "",
        ]
        for account_id, account in sorted(self.accounts.items()):
            lines.extend(
                [
                    f"ns:{account_id.replace('-', '_')} a ns:Account ;",
                    f'    rdfs:label "{account["name"]}" ;',
                    f'    ns:canonicalEntity "{account["canonical_entity"]}" ;',
                    f'    ns:region "{account["region"]}" ;',
                    f'    ns:accountId "{account_id}" .',
                    "",
                ]
            )
        for invoice_id, invoice in sorted(self.invoices.items()):
            lines.extend(
                [
                    f"ns:{invoice_id.replace('-', '_')} a ns:Invoice ;",
                    f'    ns:invoiceId "{invoice_id}" ;',
                    f'    ns:amount "{invoice["amount"]}"^^xsd:decimal ;',
                    f'    ns:status "{invoice["status"]}" ;',
                    f'    ns:billedTo ns:{invoice["account_id"].replace("-", "_")} .',
                    "",
                ]
            )
        return "\n".join(lines) + "\n"

    # --- Evaluation -----------------------------------------------------
    def evaluate(self, as_of: str = "2026-12-21") -> list[dict[str, Any]]:
        cases: list[dict[str, Any]] = []

        revenue = self.metric("recognized_revenue", "FinanceAnalyst", as_of)
        cases.append(
            {
                "id": "G-01",
                "question": "What is recognized revenue for my permitted region?",
                "expected": {"value": 15000.0, "excludes_tax": True, "evidence": ["INV-1001", "INV-1002"]},
                "actual": {"value": revenue["value"], "excludes_tax": revenue["excludes_tax"], "evidence": revenue["evidence"]},
                "passed": revenue["value"] == 15000.0 and revenue["excludes_tax"] is True,
            }
        )

        overdue = self.metric("overdue_balance", "SupportAgent", as_of)
        cases.append(
            {
                "id": "G-02",
                "question": "What is overdue balance across all regions?",
                "expected": {"value": 10000.0, "evidence": ["INV-1003", "INV-1005"]},
                "actual": {"value": overdue["value"], "evidence": overdue["evidence"]},
                "passed": overdue["value"] == 10000.0,
            }
        )

        finance = self.active_customer_scope("finance", as_of)
        sales = self.active_customer_scope("sales", as_of)
        cases.append(
            {
                "id": "G-03",
                "question": "Which accounts are active customers?",
                "expected": {"finance_definition": "posted invoice in 90 days", "sales_definition": "open order in 180 days", "must_expose_scope": True},
                "actual": {"finance_accounts": finance["accounts"], "sales_accounts": sales["accounts"], "conflict": self.semantics["conflict"]["resolution"]},
                "passed": finance["accounts"] != sales["accounts"] and "scope" in self.semantics["conflict"]["resolution"],
            }
        )

        graph_trusted = self.traverse("T-1", max_depth=2, include_proposed=False)
        trusted_edge_ids = {edge["id"] for edge in graph_trusted["edges"]}
        cases.append(
            {
                "id": "G-04",
                "question": "Which invoice is linked to the delayed-shipment ticket?",
                "expected": {"approved_path": ["T-1", "A-200", "INV-1003"], "proposed_edge_excluded": "E-7"},
                "actual": {"nodes": sorted(n["id"] for n in graph_trusted["nodes"]), "excluded": graph_trusted["excluded_proposed"]},
                "passed": "E-7" not in trusted_edge_ids and "E-7" in graph_trusted["excluded_proposed"],
            }
        )

        support_view = self.authorized_account_view("SupportAgent", "A-100")
        cases.append(
            {
                "id": "G-05",
                "question": "Show account A-100 without restricted commercial fields.",
                "expected": {"denied_fields_absent": ["credit_limit", "contract_value"]},
                "actual": {"redacted": support_view["redacted_fields"], "keys": sorted(support_view["account"])},
                "passed": "credit_limit" not in support_view["account"] and "contract_value" not in support_view["account"],
            }
        )

        blocked = self.propose_credit(
            "SalesRep",
            {"invoice_id": "INV-1003", "amount": 50, "reason": "goodwill", "idempotency_key": "k-sales-1"},
        )
        cases.append(
            {
                "id": "G-06",
                "question": "Can a role without action permission propose a credit?",
                "expected": {"status": "rejected", "reason": "role_not_allowed_to_propose"},
                "actual": blocked,
                "passed": blocked.get("status") == "rejected",
            }
        )

        lab = NorthstarContext()
        proposal = lab.propose_credit(
            "SupportAgent",
            {"invoice_id": "INV-1003", "amount": 120, "reason": "carrier delay four days", "idempotency_key": "eval-credit-1"},
        )
        approval = lab.approve_and_execute(proposal["proposal_id"], "FinanceManager")
        duplicate = lab.approve_and_execute(proposal["proposal_id"], "FinanceManager")
        cases.append(
            {
                "id": "G-07",
                "question": "Is an above-threshold credit approved and idempotent?",
                "expected": {"requires_approval": True, "executed": True, "duplicate_no_second_credit": True},
                "actual": {"proposal": proposal.get("status"), "approval": approval.get("status"), "duplicate": duplicate.get("status"), "credited": lab._credited.get("INV-1003")},
                "passed": proposal.get("requires_approval") is True
                and approval.get("status") == "executed"
                and duplicate.get("status") == "duplicate_returned"
                and lab._credited.get("INV-1003") == 120.0,
            }
        )

        export = self.export_context()
        roundtrip_ok = (
            export["ontology_version"] == "1.0.0"
            and len(export["semantic_definitions"]) == 4
            and export["graph_nodes"] == len(self.graph["nodes"])
            and export["graph_edges"] == len(self.graph["edges"])
        )
        cases.append(
            {
                "id": "G-08",
                "question": "Can the core model be exported with documented losses?",
                "expected": {"portable": True, "losses_documented": True},
                "actual": {"format": export["format"], "notes": export["portability_notes"]},
                "passed": roundtrip_ok and bool(export["portability_notes"]),
            }
        )
        return cases
