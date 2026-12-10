# Diagram Style Guide

All figures are source-controlled Graphviz files under `books/ontology-kg-in-practice-series/shared/diagrams/`.

## Visual system

- Font: DejaVu Sans; 10 pt nodes, 8.5–9 pt secondary text.
- White background; rounded boxes; restrained fills.
- Semantic colors:
  - Governance / orchestration: navy `#174A7E`, fill `#E8EDF5`.
  - Source and evidence: teal `#0F766E`, fill `#E8F3F1`.
  - Extraction: amber `#B45309`, fill `#FFF4E6`.
  - Ontology and semantics: blue `#1D4ED8`, fill `#EAF2FB`.
  - Validation and acceptance: green `#2F6B3A`, fill `#EAF5EA`.
  - Knowledge graph: slate `#334E68`, fill `#EEF0F3`.
  - Retrieval and projections: cyan/purple, fills `#E6F6FA` / `#F3F0FA`.
  - Rejected/review: red `#B42318`, fill `#FDECEC`.
- Use arrows for flow, dashed arrows for advisory/authority relationships, and dotted arrows for audit/trace relationships.
- Keep titles in the Markdown caption, not inside the graph.
- Target a printed width no greater than 6.5 inches.
- Use stable IDs prefixed `v1-` or `v2-`.
- Write `.dot` source only; generated `.svg`, `.pdf`, and `.png` files are build artifacts.

## Chapter embedding

```markdown
![Figure 3.1 — Responsibility boundaries and the acceptance gate](../../shared/diagrams/build/v1-reference-architecture.svg)

*Figure 3.1. Only accepted assertions cross into the trusted graph; rejected and unresolved proposals remain auditable. Source: `shared/diagrams/v1-reference-architecture.dot`.*
```

The publisher rewrites image paths for the assembled book and selects SVG for HTML/EPUB, PDF for print, and PNG for DOCX.
