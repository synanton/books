# Evidence and Verification Status

The books distinguish the authority of a claim from the execution status of an example.

## Claim evidence

| Label | Meaning |
|---|---|
| Normative standard | Defined by an cited official specification. |
| Primary research | Reported by an original research publication. |
| Research synthesis | Summarized by a secondary book or guide; verify the original before relying on numerical results. |
| Engineering recommendation | A design judgment supported by stated rationale. |
| Implemented/test-backed | Source and tests exist at the pinned revision. |
| Recorded result | A preserved report exists; reproduction is separately stated. |
| Contract-only | Data contracts and fixtures exist without a complete processing engine. |
| Design-only | Proposed behavior without a current implementation claim. |
| GA | Official product documentation confirms general availability in stated scope; region/SKU qualifications apply. |
| Preview / Beta | Limited availability; behavior, APIs, limits, and pricing may change; not production-equivalent by default. |
| Experimental | Research code, early access, branch, or prototype capability. |
| Documented | Vendor or project documentation describes the capability; the book team did not independently test it. |
| Tested | Book team reproduced the workflow with recorded environment and date. |
| Recorded | Preserved historical result; reproduction on the current checkout/tenant is stated separately. |
| Planned | Roadmap or announcement; never described as implemented. |
| Independent assessment | Book team's reasoned fit evaluation with stated criteria. |

## Example verification

| Status | Meaning |
|---|---|
| Conceptual illustration | Intended to explain an idea; no execution claim. |
| Syntax checked | Parsing or syntax validation completed. |
| Executed successfully | The recorded command completed with the expected result. |
| Integration tested | Multiple components were exercised together. |
| Reviewed against implementation version | Behavior was checked against a specifically pinned project revision. |

A passing schema, JSONL parser, SHACL validation, or graph constraint check does not establish semantic correctness.

## Repository baselines

- GraphLab: `eb298dc14454e67392193dc59b0a81c5170beeb4`, branch `feature/tokenization-v1`.
- Ontony: `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`, branch `research/task21-v04-semantic-audit`.
- Ontony v0.4 teacher-run material: sibling commit `324b330`; do not assume its runner exists at the current baseline.
- Content Extractor: `c58a097c3a6bb0744b3ea929a5a8a5512375d72e`, branch `main`.

Repository documentation is task- and date-scoped. Later task reports can supersede older README status statements, but recorded results are not automatically current reproductions.

## Product status and quick starts

Volume III product claims retain the product and maturity labels above. A product quick start recorded as **Documented walkthrough** means the steps follow official documentation and were not independently executed for this draft. The vendor-neutral Northstar labs in `examples/enterprise-context-ecosystem/` are **Tested** only for the exact recorded environment and synthetic data in that example's `VERIFICATION.md`.
