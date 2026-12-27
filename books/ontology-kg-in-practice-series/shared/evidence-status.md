# Evidence and Verification Status

The books distinguish the authority of a claim from the execution status of an example. Shared terminology, status semantics, coordinate-space rules, and provenance requirements are frozen in [`terminology-and-evidence-contract.md`](terminology-and-evidence-contract.md); synthetic insurance identities are registered in [`identity-registry.md`](identity-registry.md).

## Claim evidence

| Label | Meaning |
|---|---|
| Normative standard | Defined by an cited official specification. |
| Primary research | Reported by an original research publication. |
| Research synthesis | Summarized by a secondary book or guide; verify the original before relying on numerical results. |
| Engineering recommendation | A design judgment supported by stated rationale. |
| Implemented/test-backed | Source and tests exist at the pinned revision. |
| Recorded result | A preserved report exists; reproduction is separately stated. |
| Reproduced result | The book team reran the documented command in the recorded environment and observed the stated output. |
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

- GraphLab: `8f309bde0b99b5e2851b3c6225adba4651a18ed2`, branch `main` (captured 2026-12-16).
- Ontony: `2817384dc53044c72380c0be0094b3f5ff5fa4d3`, branch `main` (captured 2026-12-16).
- Content Service: `084ad4c5a10db4f2c9ab2a8ef0754174c5681c82`, branch `main` (captured 2026-12-16).

These commits are documentation baselines only. No upstream test suites were run as part of this snapshot. Chapter-specific claims may pin a different commit from the table above; the commit cited in that chapter governs its claim and scope. The build report records generated outputs and chapter validation; it does not certify that every project behavior was independently reproduced.

Repository documentation is task- and date-scoped. Later task reports can supersede older README status statements, but recorded results are not automatically current reproductions.

## Product status and quick starts

Volume III product claims retain the product and maturity labels above. A product quick start recorded as **Documented walkthrough** means the steps follow official documentation and were not independently executed for this draft. The vendor-neutral Northstar labs in `examples/enterprise-context-ecosystem/` are **Tested** only for the exact recorded environment and synthetic data in that example's `VERIFICATION.md`.

## Volume IV evidence notes

Volume IV separates vendor-reported cases (for example DocuSign and Snorkel materials), primary research/preprints (SlimDoc, LayoutLMv3, Donut, LoRA, QLoRA, Datasheets for Datasets, RAGAS), normative or government frameworks (NIST AI 600-1), and project documentation (Hugging Face PEFT, MLflow). Its task outputs, datasets, model metrics, costs, and identifiers are synthetic examples unless explicitly labelled otherwise. Synthetic teaching values do not establish production accuracy, legal compliance, or generalization to real insurer documents.

## Volume IV evidence categories

Volume IV additionally distinguishes **vendor-reported engineering cases** (DocuSign, Octus), **practitioner synthesis/opinion** (Towards Data Science series), **research surveys/preprints** (arXiv), and **synthetic book fixtures**. Vendor figures (throughput, cost, accuracy, recall, acceptance rate) are attributed and dated; they are not treated as independent benchmarks or universal constants. Practitioner recommendations are identified as opinionated guidance rather than normative requirements.
