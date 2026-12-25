# Generic insurance: offline document-to-RDF capstone

A complete, synthetic companion example for the two-book series. It demonstrates a standards-first path from prose and a table to SKOS, OWL/RDFS, qualified RDF individuals, evidence-linked candidates, governed promotion, SHACL, and SPARQL. It is not insurance advice and uses no real policy, person, or organization.

The runtime is offline and deterministic: no model calls, GPUs, external documents, network loaders, or Synanton repositories are used.

## Prerequisites

Python 3.12 and the pinned packages in `requirements.txt`; dependency installation needs a package cache or package-index access. The runtime itself is offline and deterministic.

## Run

From this directory (`examples/generic-insurance/`):

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run_demo.py
.venv/bin/python -m unittest discover -s tests -v
```

The initial dependency installation needs a package cache or package-index access. Once the pinned packages are installed, the demo and tests perform only local file operations. `requirements.txt` pins the actual direct and transitive package versions used for verification.

Expected demo summary:

```text
PASS: 8 evidence spans; 4 promoted, 1 held; SHACL candidate+trusted; 5 queries.
Trusted graph: build/trusted_graph.ttl (142 triples)
```

See `verification.json` and `VERIFICATION.md` for the executed commands, versions, and final results.

## Verification

Run the commands above and compare with the expected summary; see [`VERIFICATION.md`](VERIFICATION.md) and `verification.json` for the recorded environment, test results, and limitations.

## What the example represents

`source/policy.txt` contains the required emergency-repair wording, its excluded-cause limit exception, document-level currency context, and two schedule rows:

| Benefit | Maximum | Scope |
| --- | ---: | --- |
| Emergency repairs | USD 2500.00 | any one occurrence |
| Temporary accommodation | USD 1200.00 | any one occurrence |
| Debris removal | USD 500.00 | any one occurrence |

“Reasonable” and “prevent further damage” remain explicit qualifiers. The second prose sentence is a `LimitException` attached only to the emergency-repair limit; it is **not** interpreted as a new coverage grant for excluded causes.

The final sentence enumerating flood and intentional damage is deliberately held as `P-005` / `ontology_gap`. The taxonomy has both cause concepts, but ontology version 1.0.0 has no policy-level exclusion-enumeration pattern. Reusing `exceptionCause`, whose domain is `LimitException`, would be a false mapping. The review item and its evidence remain queryable in the candidate graph and are absent from the trusted graph.

## Artifact map

| Artifact | Role |
| --- | --- |
| `source/policy.txt` | Immutable synthetic prose, context, table rows, and reading notes. |
| `proposals.jsonl` | Five source-level records preserving statement kind, surface, relation, qualifiers, primary evidence, and qualifier evidence. |
| `contract.json` | Versioned source, ontology, and taxonomy paths and SHA-256 pins; evidence-offset and promotion rules. |
| `interpretations.jsonl` | One interpretation per proposal, mapping terms and rationale, contract/ontology/taxonomy pins, candidate ownership, evidence IRIs, and disposition. |
| `taxonomy.ttl` | SKOS scheme, broader/narrower hierarchy, preferred labels, alternative label, and definitions. |
| `ontology.ttl` | OWL classes/properties with RDFS labels, domains, ranges, and SKOS definitions under stable `https://example.org/insurance/` IRIs. |
| `candidate_graph.ttl` | Quarantined individuals, explicit limits/qualifiers, candidate assertion records, one review item, contract metadata, and exact PROV/evidence links. |
| `trusted_seed.ttl` | Reviewed document, policy, and insurer context only; no candidate coverage facts. |
| `shapes.ttl` | SHACL constraints for policies, coverage, emergency qualifiers, limits, exceptions, evidence, candidate/trusted records, review items, and contracts. |
| `queries/*.rq` | Five competency/review queries. |
| `query_expectations.json` | Exact graph choice, selected columns, row order, and row values expected from every query. |
| `run_demo.py` | The sole deterministic validation and promotion entry point. |
| `tests/` | Positive end-to-end checks and negative fixtures for evidence, SHACL, dispositions, and digest pins. |
| `build/trusted_graph.ttl` | Generated trusted graph; emitted only after every gate passes. |
| `build/query_results.json` | Actual deterministic SPARQL results. |
| `build/report.json` | Machine-readable execution summary, versions, counts, and source digests. |

## Pipeline and gates

1. **Resolve the contract.** Hash the local source, ontology, taxonomy, and contract bytes. Confirm the ontology and taxonomy IRIs are `owl:Ontology` subjects and their `owl:versionInfo` values match the contract.
2. **Verify source proposals.** Require unique proposal/statement IDs and the source-level fields. Every primary and qualifier evidence record must resolve to the pinned path and match an exact half-open `[start, end)` Unicode-code-point slice. Primary evidence must also equal the preserved surface text.
3. **Verify interpretations.** Require one interpretation per proposal, exact contract/ontology/taxonomy version and digest references, a nonempty mapping rationale, and mapping terms that exist in the supplied ontology or taxonomy.
4. **Verify candidate structure.** Check the RDF evidence against every JSON span, candidate/review set membership, proposal and interpretation IDs, contract links, primary resources, single assertion ownership, and evidence links. `TrustedAssertion` records are forbidden in the candidate graph; quarantine records are forbidden in the trusted seed.
5. **Gate dispositions.** Only `outcome = mapped` plus `decision = accept` is promotable. `ontology_gap` and `needs_review` must be held and cannot own promotable resources.
6. **Validate candidates with SHACL.** Validate `trusted_seed.ttl + candidate_graph.ttl` against `shapes.ttl`, with the local ontology and taxonomy supplied as the ontology graph. No RDFS/OWL inference is enabled.
7. **Promote selectively.** Copy only resources owned by accepted assertions and their evidence into a separate graph derived from the trusted seed. Remove candidate-membership markers, add new `TrustedAssertion` records, and reject dependencies on nonaccepted candidate assertions. Held review items and their evidence are not copied.
8. **Validate trusted output and answer queries.** Run SHACL again on the promoted graph. Execute all five SPARQL files and compare their columns and rows exactly with `query_expectations.json`.
9. **Emit success artifacts.** `trusted_graph.ttl`, `query_results.json`, and `report.json` are written only after all preceding gates pass. A failed run into a fresh output directory therefore cannot produce a trusted graph.

The runner also checks that installed package versions match every pin in `requirements.txt`.

## Competency queries

| Query | Graph | Expected result |
| --- | --- | --- |
| `01_emergency_limit.rq` | trusted + ontology + taxonomy | One emergency row: USD 2500.00, per occurrence, reasonable cost. |
| `02_limit_exception.rq` | trusted + ontology + taxonomy | One excluded-cause exception with exact evidence. |
| `03_schedule_limits.rq` | trusted + ontology + taxonomy | Two independently qualified schedule rows. |
| `04_evidence_lineage.rq` | trusted + ontology + taxonomy | Seven assertion-to-evidence rows for P-001 through P-004, including currency context. |
| `05_review_queue.rq` | candidate + seed + ontology + taxonomy | One P-005 `ontology_gap`; it is not a trusted fact. |

## Negative tests

All negative cases call the same `run_pipeline()` function as the real demo and assert that no trusted graph is emitted:

- `invalid_evidence.json`: in-bounds but incorrect offsets select the heading instead of P-001, producing `evidence_span`.
- `shacl_failure.json` + `negative_amount.ttl`: replace the accepted emergency limit with `-2500.00`, producing `candidate_shacl` despite an accepted disposition.
- An attempted `accept` for P-005 produces `disposition_gate`.
- Altered ontology and contract digest pins produce `ontology_reference` and `contract_reference` respectively.
- The positive test verifies four trusted assertions, no candidate/review leakage, all query counts, and the held P-005 outcome.

## Reproducibility and limits

- RDF uses standard SKOS, OWL, RDFS, PROV, SHACL, SPARQL, and XML Schema datatypes. Reified provisions and limit individuals preserve qualifiers instead of overloading a bare `covers` edge.
- SHA-256 pins are hashes of the exact local file bytes, not canonical RDF dataset digests. Harmless Turtle formatting changes therefore require intentional re-pinning.
- Evidence offsets count Unicode code points, not UTF-8 bytes. The supplied source is ASCII, so both currently coincide, but the contract states the general rule explicitly.
- SHACL is executed with `inference="none"`; the data asserts both parent and specialized coverage types needed by the shapes and queries.
- This small capstone does not claim general insurance-language understanding, an exhaustive exclusion model, actuarial correctness, or automated human review. The accepted dispositions are deterministic fixtures for the synthetic example.
