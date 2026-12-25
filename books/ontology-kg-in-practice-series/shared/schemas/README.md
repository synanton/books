# Volume IV shared schemas

These illustrative JSON Schemas are teaching contracts reused across Volume IV chapters and the synthetic companion fixtures. They are not a production API or a normative standard.

- `evidence-ref.schema.json` — page/quote/table provenance for an extracted candidate.
- `task-contract.schema.json` — versioned field, ontology, status and evidence policy.
- `extraction-result.schema.json` — envelope for per-field candidates, evidence and validator outcomes.

Version changes must preserve old snapshots and be accompanied by compatibility tests. Chapters cite these paths by relative link; published editions omit the non-chapter links because they are source-tree references.

```bash
python3 -m json.tool evidence-ref.schema.json >/dev/null
python3 -m json.tool task-contract.schema.json >/dev/null
python3 -m json.tool extraction-result.schema.json >/dev/null
python3 ../../../../publishers/schema_validation.py
python3 ../../../../publishers/audit_volume4_consistency.py
python3 ../../../../publishers/audit_volume4_integration.py
```

Canonical valid/invalid fixtures live in `examples/` and are checked in publisher tests. Schema evolution is tested for additive compatibility and breaking changes (new required fields, removed properties, narrowed enums, type changes).
