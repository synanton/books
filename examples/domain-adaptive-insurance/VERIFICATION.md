# Verification record — Domain Adaptive Intelligence capstone fixtures

**Recorded:** 2026-12-29  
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
python3 run_demo.py
python3 -m unittest discover -s tests -v
```

## Recorded result

- `run_demo.py` exits 0 and writes `build/report.json`.
- Tests cover evidence quote resolution, high-impact conflict routing, silver-vs-gold teacher/review separation, dataset split grouping/leakage checks, evaluation/release gates, and full validation.
- Exact counts are preserved in `build/report.json`.

## Limitations

- Synthetic fixtures only; the teacher/model is represented by recorded JSON, not live inference.
- Evaluation numbers are illustrative teaching data and are not benchmark claims.
- No real insurer, legal, privacy, or production compliance claim is made.
