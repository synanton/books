# Shared Editorial Contract

## Chapter structure

Each chapter should be substantial and self-contained while preserving the series learning path. Use this sequence where applicable:

1. Learning objectives and prerequisites.
2. Why the topic matters.
3. Core concepts and terminology.
4. Standards, architecture, or implementation boundaries.
5. A small worked example.
6. Practical engineering guidance and verification.
7. Common mistakes and trade-offs.
8. Exercises with observable expected outcomes.
9. Summary.
10. References.

Use a compact ASCII/text diagram when it clarifies a data flow or responsibility boundary. Diagrams must agree with the prose and render in plain Markdown, HTML, EPUB, and PDF.

## Evidence labels

Label important material inline where ambiguity is possible:

- **Normative standard** — the official specification is authoritative.
- **Primary research** — a result reported by the original paper.
- **Research synthesis** — a secondary summary requiring original-source verification for specific claims.
- **Engineering recommendation** — a justified design choice, not a standard requirement.
- **Implemented/test-backed** — code and tests exist at the pinned commit; independent execution is stated separately.
- **Recorded result** — a preserved historical run, not automatically reproduced on the current checkout.
- **Reproduced result** — the book team reran the documented command in the recorded environment and observed the stated output.
- **Contract-only** — models or fixtures exist without the corresponding engine.
- **Design-only** — a proposed architecture or workflow.

Never turn a project's roadmap into a description of existing behavior.

## Examples

- The generic capstone is synthetic and rights-safe.
- Core examples require no credentials, external model calls, GPU, private corpus, or Synanton checkout.
- Keep conceptual JSON distinct from actual SCEP, Ontony, and GraphLab contracts.
- State exact execution status; never say “executed” for code that was only inspected.
- Project examples must identify repository, commit, command, expected output, and whether the command was independently run for this book.

## Terminology

Use these distinctions consistently. The full frozen definitions, status vocabularies, coordinate-space rules, provenance requirements, and identity scheme live in:

- [`terminology-and-evidence-contract.md`](terminology-and-evidence-contract.md)
- [`identity-registry.md`](identity-registry.md) and [`identity-registry.json`](identity-registry.json)

Core distinctions:

- **Source evidence:** identified source material supporting a proposal.
- **Semantic proposal:** source-level meaning before target ontology commitment.
- **Ontology interpretation:** a versioned mapping proposal with rationale and alternatives.
- **Candidate assertion:** a structured proposed claim with evidence/provenance; not accepted knowledge.
- **Accepted assertion:** a versioned claim that passed the applicable acceptance policy.
- **Projection:** a representation optimized for a graph, search, or analytical workload.
- **Canonical graph identity:** graph-level identity owned by GraphLab in the target Synanton boundary; do not imply its construction engine is already implemented.

Contract correctness, evidence correctness, semantic correctness, identity correctness, and projection correctness are separate quality dimensions.

## Citations

Use stable source IDs in square brackets, such as `[STD-SKOS]` and `[RES-GHANEM-2025]`. End each chapter with a References section resolving every ID used. Repository claims must cite a path at the pinned commit or a clearly identified local document. Secondary research syntheses must not be presented as original papers.

## Tone and scope

Write for developers and architects. Be precise, practical, and candid about uncertainty. Avoid marketing language, unsupported benchmarks, fake commands, invented APIs, and universal recommendations. Do not duplicate basic standards tutorials in Volume II.

## Volume III product chapters

Product chapters (Volume III, Chapters 6–16) use a common template so readers can compare products on the same terms:

1. At a glance (vendor, category, users, deployment, maturity, official links, checked date).
2. The problem it solves and system boundary.
3. Conceptual model (nouns, verbs, identity, permissions, provenance).
4. Architecture and components (control plane, data plane, ingestion, interfaces, dependencies).
5. Feature walkthrough with governance boundaries.
6. Quick start: first useful result (prerequisites, steps, expected output, cleanup, tested status).
7. Worked Northstar use case.
8. Advantages and disadvantages, limitations and risks, interoperability, when to choose it.
9. Practical verification, common mistakes, exercises, summary, references.

A cloud quick start is labelled **Documented walkthrough** unless the exact environment and date were tested and recorded. Never describe preview or roadmap capabilities as GA. Product status is date-scoped and tracked in `knowledge-base/products/product-status.json`; source IDs used in product chapters resolve in `knowledge-base/sources/source-catalog.jsonl`.
