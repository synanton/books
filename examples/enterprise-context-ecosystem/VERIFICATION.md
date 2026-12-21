# Verification record — Northstar enterprise context ecosystem

**Recorded:** 2026-12-21  
**Status:** Executed successfully in the repository workspace; this is a recorded run, not a claim about other machines or vendor tenants.

## Environment

| Item | Value |
|---|---|
| Python | 3.12.3 (standard library only) |
| OS | Linux workspace |
| External packages | None for core labs |
| Network/model calls | None |
| Data | Synthetic Northstar fixtures in `data/`, `semantic/`, `ontology/`, `graph/`, `actions/` |
| Vendor accounts tested | None |

## Commands executed

From `examples/enterprise-context-ecosystem/`:

```bash
python3 run_lab.py
python3 -m unittest discover -s tests -v
```

## Recorded result

- `run_lab.py` exited 0 and wrote:
  - `build/report.json`
  - `build/evaluation_report.json` (8/8 cases passed)
  - `build/context_export.json`
  - `build/trusted_context.ttl`
- `unittest` discovered and passed all tests (positive and negative cases, including permission denial, action approval/idempotency, metric grain/evidence, scoped definition conflict, graph exclusion of proposed edges, identity review, and portability export).
- Exact outputs and counts are preserved in `build/report.json` and the test log referenced by the publication build report.

## What is tested

| Area | Evidence |
|---|---|
| Metric definitions and taxonomy exclusion | `test_recognized_revenue_excludes_tax_and_respects_region` |
| Role/region filtering and redaction | `test_overdue_balance_respects_role_scope`, `test_permission_redaction_and_denial` |
| Semantic conflict kept scoped | `test_active_customer_definitions_are_scoped_not_merged` |
| Graph trusted vs proposed edges | `test_graph_traversal_excludes_proposed_edges_by_default` |
| Identity deterministic + review queue | `test_identity_deterministic_and_review_queue` |
| Action validation, approval, separation of duties | `test_action_validation_rejects_unauthorized_and_requires_approval` |
| Action idempotency and role limit | `test_action_idempotency_and_role_limit`, `test_invalid_preconditions` |
| Portability and documented loss | `test_portability_export_has_documented_limits` |
| Golden evaluation set | `test_evaluation_golden_set_passes` |

## Not tested / limitations

- No RDF/OWL/SHACL reasoner or SHACL engine was invoked; Turtle/shape files are illustrative artifacts for optional external validation.
- No cloud product walkthrough was executed; vendor quick starts in Volume III are labelled **Documented walkthrough**.
- No distributed transaction or production IAM integration is claimed.
- Each recorded run reflects the workspace state on the recorded date; rerun to reproduce on another machine.

## Optional RDF validation

If Apache Jena/RDF4J or a SHACL validator is installed, you may load `ontology/northstar.ttl`, `ontology/shapes.ttl`, and the classes/individuals in `build/trusted_context.ttl` according to the tool's documentation. Record the tool version and result separately; do not treat a passing shape check as semantic correctness.
