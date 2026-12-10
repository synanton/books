# Ontony–GraphLab Adapter Verification

**Status:** Executed successfully — limited public offline adapter tests only  
**Captured:** 2026-12-10  
**Machine-readable record:** `adapter-verification.json`

## Baselines and scope

- GraphLab: `/home/aminin/workspace/synanton/graphlab`, branch `feature/tokenization-v1`, commit `eb298dc14454e67392193dc59b0a81c5170beeb4`.
- Ontony: `/home/aminin/workspace/synanton/ontony`, branch `research/task21-v04-semantic-audit`, commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`.
- Working directory for both commands: `/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph`.
- Existing interpreter: `/home/aminin/workspace/synanton/graphlab/.venv/bin/python`, Python 3.14.7, pytest 9.2.0, pydantic 2.14.4, Linux x86_64. The same dependency-compatible interpreter ran both selected files; no packages were installed.

Only the two adapter test files below were selected. Their public synthetic fixtures and in-memory negative mutations were inspected before execution. No `.env` file, provider/model service, private data, network call, full test suite, SCEP connector, canonical construction, storage mutation, automatic merge, or live integration was used. `PYTHONDONTWRITEBYTECODE=1` disabled bytecode writes and `-p no:cacheprovider` disabled pytest cache writes.

## GraphLab-side consumer

Command, copied exactly as run:

```bash
PYTHONDONTWRITEBYTECODE=1 "/home/aminin/workspace/synanton/graphlab/.venv/bin/python" -m pytest "/home/aminin/workspace/synanton/graphlab/tests/test_ontony_adapter.py" -p no:cacheprovider
```

Result:

```text
.....................                                                    [100%]
21 passed in 0.03s
```

Exit code: **0**. This exercised strict sidecar consumption and `graph_edges` at the pinned GraphLab commit using `examples/ontony/sidecar-ontony-to-graphlab.json` and `examples/ontony/sidecar-graphlab-to-ontony.json`.

## Ontony-side bidirectional adapter

Command, copied exactly as run:

```bash
PYTHONDONTWRITEBYTECODE=1 "/home/aminin/workspace/synanton/graphlab/.venv/bin/python" -m pytest "/home/aminin/workspace/synanton/ontony/tests/test_graphlab_adapter.py" -p no:cacheprovider
```

Result:

```text
============================= test session starts ==============================
platform linux -- Python 3.14.7, pytest-9.2.0, pluggy-1.7.0
rootdir: /home/aminin/workspace/synanton/ontony
configfile: pyproject.toml
plugins: anyio-4.16.0
collected 22 items

../../synanton/ontony/tests/test_graphlab_adapter.py ................... [ 86%]
...                                                                      [100%]

============================== 22 passed in 0.18s ==============================
```

Exit code: **0**. This exercised bidirectional conversion using `tests/fixtures/graphlab_adapter/examples.json` and the versioned sidecar schema snapshot.

## Repository integrity and interpretation

After both runs, `git status --porcelain=v1 --untracked-files=all` produced empty output in each repository. Both HEADs remained at the pinned commits above. No repository files were written by the test procedure.

Together, the **43 passing tests** verify the selected contract behavior: version/digest pins, unknown-field rejection, outcome/payload consistency, exact evidence checks, explicit mapping failures, native/Ontony ID separation, premise retention, and prevention of non-eligible records entering `graph_edges`. Only eligible lossless direct asserted records cross that in-memory seam.

This is not evidence of full-suite health, extraction accuracy, semantic adjudication, trusted acceptance, canonical construction, SCEP interoperability, storage publication, automatic merging, or live end-to-end readiness. Those remain outside this verification’s boundary.
