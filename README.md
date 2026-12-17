# Ontology and Knowledge Graph Engineering in Practice

A research-backed technical book series and reproducible publishing workspace for learning how to design, build, validate, and govern ontologies, taxonomies, and knowledge graphs.

This repository brings together standards and research references, source-grounded technical explanations, worked examples, Synanton project case studies, and deterministic publication tooling. Its immediate deliverable is a two-volume technical draft; it is also a foundation for the broader **Ebook Agent Builder** described in [`ebook_plan.md`](ebook_plan.md).

> **Status:** Two technical-draft volumes are assembled. Independent human editorial and technical approval is still pending. This repository is a book-production workspace, not yet an autonomous research-and-writing agent or a production knowledge-graph platform.

## What this project is for

The books are written for software developers, solution architects, ontology and knowledge engineers, technical leads, and researchers. They focus on practical engineering decisions—not just definitions—including:

- How RDF, RDFS, OWL 2, SKOS, SPARQL, SHACL, and PROV-O fit together.
- How to move from source documents to evidence-bearing semantic proposals and governed graph assertions.
- How to evaluate correctness, provenance, identity, validation, and retrieval separately.
- How to inspect real project code and distinguish implemented behavior from recorded experiments, contracts, and proposed architecture.
- How to make examples reproducible and keep technical claims traceable to authoritative sources.

## The book series

The current publication is a standalone two-volume series. It is separate from the earlier three-volume proposal in [`ebook_plan.md`](ebook_plan.md).

### Volume I — From Documents to Trustworthy Knowledge Graphs

**A Standards-Based Engineering Demo**

A progressive, standards-first tutorial organized into five parts: foundations and knowledge modeling; source evidence and semantic interpretation; identity, normalization, and validation; provenance, retrieval, and evaluation; and adaptation, evolution, and compositional graphs. It builds a small synthetic insurance knowledge product across 18 chapters.

- [Read the volume outline and chapter links](books/ontology-kg-in-practice-series/volume-1-generic-demo/index.md)
- [Download PDF](https://github.com/synanton/books/releases/latest/download/volume-1-from-documents-to-trustworthy-knowledge-graphs.pdf) · [EPUB](https://github.com/synanton/books/releases/latest/download/volume-1-from-documents-to-trustworthy-knowledge-graphs.epub) · [HTML](https://github.com/synanton/books/releases/latest/download/volume-1-from-documents-to-trustworthy-knowledge-graphs.html) · [DOCX](https://github.com/synanton/books/releases/latest/download/volume-1-from-documents-to-trustworthy-knowledge-graphs.docx) · [Markdown](https://github.com/synanton/books/releases/latest/download/volume-1-from-documents-to-trustworthy-knowledge-graphs.md)

<details>
<summary>Volume I at a glance</summary>

- 18 chapters organized into five architectural parts, with 13 diagrams. Generated word count and page count are refreshed by the build workflow.
- Chapter 18 adds context-aware semantic table interpretation and routes tables to registered structure handlers before graphlet extraction.
- Companion capstone: [`examples/generic-insurance/`](examples/generic-insurance/).
- The capstone uses synthetic data and runs locally without model calls, GPUs, external documents, or Synanton repositories. Initial dependency installation may require a package index or local package cache.

</details>

### Volume II — Synanton Knowledge Engineering

**Ontony, GraphLab, SCEP, and Governed Projections**

An evidence-disciplined engineering case study of the Synanton knowledge lifecycle. It examines component responsibilities, SCEP contracts, Ontony extraction and interpretation, GraphLab document graphs and projections, adapters, temporal behavior, security, retrieval, evaluation, and integration gaps.

- [Read the volume outline and chapter links](books/ontology-kg-in-practice-series/volume-2-synanton/index.md)
- [Download PDF](https://github.com/synanton/books/releases/latest/download/volume-2-synanton-knowledge-engineering.pdf) · [EPUB](https://github.com/synanton/books/releases/latest/download/volume-2-synanton-knowledge-engineering.epub) · [HTML](https://github.com/synanton/books/releases/latest/download/volume-2-synanton-knowledge-engineering.html) · [DOCX](https://github.com/synanton/books/releases/latest/download/volume-2-synanton-knowledge-engineering.docx) · [Markdown](https://github.com/synanton/books/releases/latest/download/volume-2-synanton-knowledge-engineering.md)

<details>
<summary>Volume II at a glance</summary>

- 21 chapters and 17 diagrams. Generated word count and page count are refreshed by the build workflow.
- Repository baselines and implementation maturity are recorded in [`dist/build-report.json`](dist/build-report.json) and [`knowledge-base/repository-status/status.json`](knowledge-base/repository-status/status.json).

</details>

**Recommended reading order:** Volume I → Volume II. Readers already familiar with semantic standards can start with Volume II and its evidence/maturity model.

## Quick start

### Read the books

Open the PDF or EPUB links above. The generated Markdown editions are also available for review, search, and further editing.

### Automated builds

GitHub Actions validates relevant pull requests and rebuilds both volumes after changes reach `main`. CI builds are retained as 30-day workflow artifacts. To publish downloadable editions, create and push a version tag such as `v0.1.0`; the release workflow rebuilds both volumes from that exact tagged commit, validates the outputs, and attaches the five publication formats (PDF, EPUB, HTML, DOCX, and Markdown) to a GitHub Release whose title matches the tag. The README download links above always resolve to the latest published release. Generated binaries are not committed to the source branch. See [Publication and licensing policy](PUBLICATION.md) for publication review requirements.

### Rebuild the publications

From the repository root:

```bash
python3 publishers/build_books.py
```

The build script assembles both volumes, renders diagrams, validates chapter and citation structure, checks local links and publication assets, and writes the generated editions and build reports under `dist/`.

**Build prerequisites:** Python 3, Pandoc, Graphviz, XeLaTeX, and Poppler utilities (`pdfinfo` and `pdftotext`). XeLaTeX is the sole PDF engine; LibreOffice is not used. The build date is injected into the publication metadata and the visible front matter on every build.

For the exact generated file inventory, hashes, commands, validation coverage, and known limitations, see [`dist/BUILD.md`](dist/BUILD.md) and [`dist/build-report.json`](dist/build-report.json).

### Run the generic insurance capstone

The companion example is independent of the book builder. Follow its [README](examples/generic-insurance/README.md) to create an isolated Python environment, install the pinned dependencies, run the demo, and execute its tests.

```bash
cd examples/generic-insurance
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run_demo.py
.venv/bin/python -m unittest discover -s tests -v
```

The recorded execution details and limitations are in [`VERIFICATION.md`](examples/generic-insurance/VERIFICATION.md). The published record reports a successful local run and six passing tests; it should not be confused with a fresh execution on every reader's machine.

## Repository map

| Path | Purpose |
| --- | --- |
| `books/ontology-kg-in-practice-series/` | Volume source chapters, indexes, shared editorial contract, evidence rules, and diagram sources. |
| `examples/generic-insurance/` | Synthetic, offline document-to-RDF capstone, tests, and verification record. |
| `examples/project-sidebars/` | Verification records for optional project-specific examples. |
| `knowledge-base/sources/` | Source catalog and stable source identifiers used by chapter references. |
| `knowledge-base/claims/` | Claim register supporting traceability and review. |
| `knowledge-base/repository-status/` | Pinned repository baselines and implementation-maturity notes. |
| `publishers/` | Book assembly, diagram rendering, styling, and validation tools. |
| `dist/` | Generated Markdown, HTML, EPUB, DOCX, PDF editions, diagrams, and build reports. |
| `synanton/` | Earlier research guides and source materials retained in the workspace. |
| `ebook_plan.md` | Broader proposed Ebook Agent Builder and original three-volume plan. |

## Evidence and editorial policy

The books deliberately separate different kinds of evidence. Important claims and examples are classified where relevant as:

- **Normative standard** — the official specification is authoritative.
- **Primary research** or **research synthesis** — original findings are distinguished from secondary summaries.
- **Implemented/test-backed** — code and tests exist at a pinned revision; this does not automatically mean the book independently executed them.
- **Recorded result** — a preserved historical run, not necessarily reproduced on the current checkout.
- **Contract-only** or **design-only** — a modeled interface or proposed capability, not a working implementation.

Repository examples identify pinned commits and avoid presenting roadmaps as deployed behavior. In particular, the books do **not** claim that a complete SCEP → Ontony → GraphLab → Platform production pipeline is already deployed.

The shared [chapter contract](books/ontology-kg-in-practice-series/shared/chapter-contract.md) defines chapter structure, terminology, evidence labels, example requirements, and citation rules. The [series plan](books/ontology-kg-in-practice-series/series-plan.md) defines the audience, scope, and relationship between the volumes.

## Current limitations

- Both volumes are technical drafts pending independent human editorial and technical approval.
- EPUB validation is structural; EPUBCheck was not available when the recorded build was produced.
- PDF checks cover page count and extractable text, not a guarantee of visual perfection on every renderer.
- The generic capstone is intentionally small and synthetic; it demonstrates engineering controls, not a production insurance ontology.
- The committed `dist/` reports and editions are generated snapshots, not live status. Treat them as stale after source or upstream changes; use the latest successful **Build books** workflow artifact for the current build, and refresh repository baselines before publication.
- The Ebook Agent Builder is a proposed direction in `ebook_plan.md`; autonomous source discovery, research orchestration, and book generation are not yet delivered as an agent runtime.

## Next engineering priorities

1. Complete independent technical and editorial review of both volumes.
2. Revalidate pinned project claims against current upstream commits before each publication.
3. Close publication-quality gaps, including EPUBCheck and visual PDF/EPUB inspection.
4. Turn the repeatable research, claim-tracking, chapter, and build conventions into explicit workflows for the planned Ebook Agent Builder.

---

**Build record:** [`dist/BUILD.md`](dist/BUILD.md) · **Machine-readable report:** [`dist/build-report.json`](dist/build-report.json) · **Original product plan:** [`ebook_plan.md`](ebook_plan.md)
