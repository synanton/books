# Verification record

**Status: PASSED — executed locally on 2026-12-10.**

All commands below ran from `examples/generic-insurance/`. The complete demo and all tests executed successfully. No success claim depends on an unrun model, external service, external document, GPU, or Synanton repository.

## Commands and actual outcomes

### Isolated environment and dependencies

```bash
python3 -m venv .venv && .venv/bin/python -m pip install --disable-pip-version-check rdflib pyshacl
```

Exit code 0. The environment was created inside this example and all packages were installed only there. One package-index read-timeout retry occurred before installation completed successfully.

The fully pinned requirements were then checked without an index:

```bash
.venv/bin/python -m pip install --no-index -r requirements.txt
```

Exit code 0; every requirement was already satisfied at its exact pin. A fresh installation on another machine can require package-index access or a local wheel cache. That installation consideration is separate from the demo's offline runtime.

### Complete demo

```bash
.venv/bin/python run_demo.py
```

Exit code 0, with exact stdout:

```text
PASS: 8 evidence spans; 4 promoted, 1 held; SHACL candidate+trusted; 5 queries.
Trusted graph: build/trusted_graph.ttl (142 triples)
```

The run verified:

- 5 proposals and 8 exact primary/qualifier evidence spans;
- source, contract, ontology, and taxonomy paths, versions, and digests;
- mapping-term existence and candidate RDF/JSON agreement;
- disposition gating, candidate ownership, promotion closure, and candidate/trusted separation;
- candidate SHACL conformance and trusted SHACL conformance;
- exact SPARQL columns and rows for all five query expectations.

P-001 through P-004 were promoted. P-005 remained held as `ontology_gap`, which is the intended governance result rather than a failed execution.

### Tests

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Exit code 0:

```text
Ran 6 tests in 0.218s

OK
```

Six passed; zero failures, errors, or skips. The suite verified these negative outcomes through the same `run_pipeline()` entry point used by the demo, and asserted that no trusted graph was emitted:

| Fixture or mutation | Required outcome |
| --- | --- |
| `invalid_evidence.json`: valid bounds selecting the wrong source text | Blocked by `evidence_span`. |
| `shacl_failure.json` + `negative_amount.ttl`: accepted P-001 with amount `-2500.00` | Blocked by `candidate_shacl`; acceptance cannot bypass SHACL. |
| P-005 changed from `hold` to `accept` while retaining `ontology_gap` | Blocked by `disposition_gate`. |
| P-001 interpretation given an incorrect ontology digest | Blocked by `ontology_reference`. |
| P-001 interpretation given an incorrect contract digest | Blocked by `contract_reference`. |
| Unmodified inputs | Passed end to end; four trusted assertions and no quarantine leakage. |

## Actual environment

| Component | Version |
| --- | --- |
| Python | 3.12.3 |
| rdflib | 7.6.0 |
| pyshacl | 0.40.2 |
| owlrl | 7.6.2 |
| html5rdf | 1.2.1 |
| packaging | 26.4 |
| prettytable | 3.19.0 |
| pyparsing | 3.3.3 |
| wcwidth | 0.9.6 |

Platform: Linux. All eight package versions match `requirements.txt` and `build/report.json`.

## Query results

| Query | Rows | Status |
| --- | ---: | --- |
| `01_emergency_limit.rq` | 1 | Exact expectation passed. |
| `02_limit_exception.rq` | 1 | Exact expectation passed. |
| `03_schedule_limits.rq` | 2 | Exact expectation passed. |
| `04_evidence_lineage.rq` | 7 | Exact expectation passed. |
| `05_review_queue.rq` | 1 | Exact expectation passed; P-005 is visible only in the candidate review graph. |

Full values are in `build/query_results.json`; validation counts and versions are in `build/report.json`.

## Repeatability and hashes

The demo was run again and SHA-256 values before and after that run were compared. All three generated artifacts were byte-identical.

### Pinned inputs

```text
cfbf33e960164b8a76b387a66150900c5fcb871ed099ea46a0b58a8ea088cc38  source/policy.txt
2cfac70134401e98aa3879135f33b471fcb3c761a4fca708016e9ff188562544  ontology.ttl
844a70ace5de3d456f757a1de8482f40006d8af44b23180b5add1f03567e1d7e  taxonomy.ttl
ffd357a823da248d0e9d82a0b9f8d606c4f5988fd9050a3c8a66e42aab5968b3  contract.json
```

### Verified generated outputs

```text
76256bcd57bac46499fa1d407db19a706e62d5602d6bce0cc311d54825f22ff4  build/trusted_graph.ttl
8d55385f0185d980f4f3676cdbbd40a02e3e8ba9aa6a62e7f569167c9bcb976a  build/query_results.json
15abf661e0bb94165ee6e91aeace005e987b75669c0de031d2b522fd0414b0ac  build/report.json
```

## Limitations

There are no unexecuted verification steps. The scope limitations documented in `README.md` still apply: this is a small synthetic example, file-byte hashes are not canonical RDF dataset hashes, and the unresolved policy-level exclusion enumeration is intentionally not represented as trusted knowledge.
