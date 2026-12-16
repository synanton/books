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

- GraphLab: `8f309bde0b99b5e2851b3c6225adba4651a18ed2`, branch `main` (captured 2026-12-16).
- Ontony: `2817384dc53044c72380c0be0094b3f5ff5fa4d3`, branch `main` (captured 2026-12-16).
- Content Service: `084ad4c5a10db4f2c9ab2a8ef0754174c5681c82`, branch `main` (captured 2026-12-16).

These commits are documentation baselines only. No upstream test suites were run as part of this snapshot. The build report records generated outputs and chapter validation; it does not certify that every project behavior was independently reproduced.

Repository documentation is task- and date-scoped. Later task reports can supersede older README status statements, but recorded results are not automatically current reproductions.
