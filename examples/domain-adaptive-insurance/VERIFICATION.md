# Verification record — Domain Adaptive Intelligence capstone fixtures

**Recorded:** 2026-12-25  
**Status:** Executed successfully in the repository workspace; this records the local synthetic fixture run, not a production model or vendor-tenant execution.

## Environment

| Item | Value |
|---|---|
| Python | 3.12 (standard library only) |
| External packages | None |
| Network/model calls | None |
| Data | Synthetic `data/policy_packet.txt` and JSON/JSONL fixtures |
| Vendor accounts tested | None |

## Commands

```bash
cd examples/domain-adaptive-insurance
python3 run_lifecycle.py
python3 run_dispatch_lab.py
python3 run_demo.py
python3 -m unittest discover -s tests -v
```

## Recorded result

- `run_lifecycle.py` exits 0 and writes `build/lifecycle/01_slm_candidates.jsonl` through `08_service_response.json` plus `lifecycle_manifest.json`.
- `run_demo.py` exits 0 and writes `build/report.json`.
- `run_dispatch_lab.py` exits 0 and writes `build/dispatch/report.json`, covering SQL-first count routing, structure-first document retrieval with citations, auditable abstention, table-failure severity, custom-field TFA and cost per correct decision.
- `unittest` discovers and passes 19 tests: 6 fixture tests, 6 lifecycle tests and 7 deterministic-dispatch tests.
- Exact counts and artifact hashes are preserved in `build/report.json` and `build/lifecycle/lifecycle_manifest.json`.

## Limitations

- Synthetic fixtures only; the teacher/model is represented by recorded JSON, not live inference.
- Evaluation numbers are illustrative teaching data and are not benchmark claims.
- No real insurer, legal, privacy, or production compliance claim is made.
