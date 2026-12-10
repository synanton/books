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

Use these distinctions consistently:

- **Source evidence:** identified source material supporting a proposal.
- **Semantic proposal:** source-level meaning before target ontology commitment.
- **Ontology interpretation:** a versioned mapping proposal with rationale and alternatives.
- **Accepted assertion:** a versioned claim that passed the applicable acceptance policy.
- **Projection:** a representation optimized for a graph, search, or analytical workload.
- **Canonical graph identity:** graph-level identity owned by GraphLab in the target Synanton boundary; do not imply its construction engine is already implemented.

Contract correctness, evidence correctness, semantic correctness, identity correctness, and projection correctness are separate quality dimensions.

## Citations

Use stable source IDs in square brackets, such as `[STD-SKOS]` and `[RES-GHANEM-2025]`. End each chapter with a References section resolving every ID used. Repository claims must cite a path at the pinned commit or a clearly identified local document. Secondary research syntheses must not be presented as original papers.

## Tone and scope

Write for developers and architects. Be precise, practical, and candid about uncertainty. Avoid marketing language, unsupported benchmarks, fake commands, invented APIs, and universal recommendations. Do not duplicate basic standards tutorials in Volume II.
