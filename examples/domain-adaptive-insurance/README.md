# Domain Adaptive Intelligence — synthetic insurance capstone fixtures

A small, offline companion for **Volume IV: Domain Adaptive Intelligence**. It validates the synthetic `doc-00421` insurance packet trace used throughout the book:

- parser evidence and OCR warning;
- evidence-backed candidate extraction for four accepted fields;
- a high-impact `CONFLICT` (`floodExclusion`) routed to human review instead of guessed;
- teacher output retained as silver/review rather than gold;
- dataset grouping/leakage checks;
- evaluation gates and registry/rollback record.

All data is synthetic. The teacher/model behavior is represented by recorded fixtures, not live calls.

## Prerequisites

Python 3.12 with the standard library only; no network, GPU, external model, or vendor account is required. All data is synthetic.

## Run

```bash
cd examples/domain-adaptive-insurance
python3 run_lifecycle.py
python3 run_dispatch_lab.py
python3 run_demo.py
python3 -m unittest discover -s tests -v
```

Expected:

```text
PASS: complete synthetic domain-adaptive lifecycle
- Stages: 8
- Candidate: policy-slm@4.3.0-rc1 -> release: policy-slm@4.3.0
- Dataset: ds-2027-01-15
PASS: deterministic dispatch, corpus index, custom-field and cost lab
- Routes: ['SQL_FILTER', 'STRUCTURE_FIRST_RETRIEVAL', 'ABSTAIN']
- Table high-severity blocked: ['TF-01', 'TF-02', 'TF-03', 'TF-04']
- Custom field TFA bulk activation: True
PASS: Domain Adaptive Intelligence synthetic capstone fixtures
- Accepted fields: policyNumber, insuredName, effectivePeriod, coverageLimit
- Review fields: floodExclusion
- Dataset: ds-2027-01-15; release: rel-2027-01-20-policy-slm-4.3.0
```

## Verification

Run the commands above and compare the output with the expected summary; see [`VERIFICATION.md`](VERIFICATION.md) for the recorded run, test count, and limitations. A failing command or changed expected outcome indicates an implementation/fixture mismatch.

## Files

| Path | Purpose |
|---|---|
| `data/policy_packet.txt` | Synthetic policy schedule, endorsement, exclusion text |
| `data/parse_evidence.json` | Page/table/warning evidence from a synthetic parser |
| `data/candidates.jsonl` | Field candidates with statuses and evidence |
| `data/teacher_response.json` | Escalated teacher response (silver/review) |
| `data/review_event.json` | Expert adjudication event with authority/reason codes |
| `data/dataset_card.json` | Split/leakage-checked dataset card |
| `data/evaluation_report.json` | Illustrative evaluation results and gates |
| `data/registry_release.json` | Registry approvals, routing, and rollback |
| `run_lifecycle.py` | End-to-end deterministic lifecycle: SLM extraction → teacher → review → dataset → training candidate → frozen-gold evaluation → promotion |
| `run_dispatch_lab.py` | Deterministic dispatch, corpus index, expert vocabulary, custom-field TFA, table severity, abstention and cost model |
| `data/dispatch_fixtures.json` | Synthetic corpus index, curated ontology tables, questions, custom-field spec, table failures and cost assumptions |
| `run_demo.py` | Deterministic invariant checks and report writer |
| `tests/test_capstone.py` | Unit tests for fixture behavior |
| `tests/test_lifecycle.py` | Lifecycle, gate, and negative-path tests |
| `tests/test_dispatch.py` | Dispatch, SQL/RAG routing, dictionary, TFA, severity, abstention and cost tests |
| `VERIFICATION.md` | Recorded execution details and limitations |

## Limits

- Synthetic teaching data and illustrative metrics only.
- No production pipeline, legal compliance, or real insurer claim is made.
- Replace fixtures with real reviewed examples before operational use; revalidate model/source licenses.
