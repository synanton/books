# Ontology and Knowledge Graph Engineering in Practice

This workspace contains a standalone two-book technical series:

1. **From Documents to Trustworthy Knowledge Graphs** — a standards-first generic insurance demo.
2. **Synanton Knowledge Engineering** — Ontony, GraphLab, SCEP, governed projections, temporal behavior, security, and evaluation.

The series is independent of the earlier three-volume plan in `ebook_plan.md`.

## Layout

- `books/ontology-kg-in-practice-series/`: chapter sources and shared editorial rules.
- `examples/generic-insurance/`: offline companion capstone and its verification record.
- `examples/project-sidebars/`: optional pinned-project examples.
- `knowledge-base/`: source, claim, repository-status, and coverage artifacts.
- `publishers/`: deterministic assembly and validation tooling.
- `dist/`: generated publications.

## Generated editions

Both volumes are assembled in Markdown, HTML, EPUB, DOCX, and PDF:

- Volume I: [`dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.pdf`](dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.pdf) — 16 chapters, 11 vector diagrams, 98 PDF pages.
- Volume II: [`dist/volume-2-synanton-knowledge-engineering.pdf`](dist/volume-2-synanton-knowledge-engineering.pdf) — 20 chapters, 17 vector diagrams, 124 PDF pages.
- Full hashes, commands, validation results, and limitations: [`dist/BUILD.md`](dist/BUILD.md) and [`dist/build-report.json`](dist/build-report.json).

Rebuild and revalidate both editions with:

```bash
python3 publishers/build_books.py
```

All editions remain technical drafts until independent human editorial and technical approval is complete. EPUBCheck was unavailable; EPUB validation is structural rather than full conformance.
