# Ontology and Knowledge Graph Engineering in Practice

A practical, research-backed engineering series for building trustworthy, AI-ready knowledge systems—from source documents and evidence to governed knowledge graphs, enterprise context, and domain-adaptive intelligence.

This repository combines four technical volumes and a standalone model-internals companion with standards and research references, source-grounded explanations, worked examples, Synanton case studies, and reproducible publication tooling. The publishing workspace also provides a foundation for the proposed **Ebook Agent Builder** in [`ebook_plan.md`](ebook_plan.md).

## Latest publication

[Latest release](https://github.com/synanton/books/releases/latest) publishes all four volumes and the **LLMs as a Rail Yard — Explained Visually** companion in PDF, EPUB, HTML, and Markdown (20 assets), built from the tagged source commit with publication validation passed. The editions remain technical drafts pending independent human editorial and technical approval; see the [publication policy](PUBLICATION.md). Volume III product status and quick starts are date-scoped research snapshots. This repository is a book-production workspace—not yet an autonomous research-and-writing agent or a production knowledge-graph platform.

## What this project is for

The books are written for software developers, solution architects, ontology and knowledge engineers, technical leads, and researchers. They focus on practical engineering decisions—not just definitions—including:

- How RDF, RDFS, OWL 2, SKOS, SPARQL, SHACL, and PROV-O fit together.
- How to move from source documents to evidence-bearing semantic proposals and governed graph assertions.
- How to evaluate correctness, provenance, identity, validation, and retrieval separately.
- How to inspect real project code and distinguish implemented behavior from recorded experiments, contracts, and proposed architecture.
- How to make examples reproducible and keep technical claims traceable to authoritative sources.

## The book series

The current publication is a standalone four-volume series plus the **LLMs as a Rail Yard — Explained Visually** companion. It is separate from the earlier three-volume proposal in [`ebook_plan.md`](ebook_plan.md).

### Volume I — From Documents to Trustworthy Knowledge Graphs

**A Standards-Based Engineering Demo**

A progressive, standards-first tutorial organized into five parts: foundations and knowledge modeling; source evidence and semantic interpretation; identity, normalization, and validation; provenance, retrieval, and evaluation; and adaptation, evolution, and compositional graphs. It builds a small synthetic insurance knowledge product across 18 chapters.

- [Read the volume outline and chapter links](books/ontology-kg-in-practice-series/volume-1-generic-demo/index.md)
- [PDF](https://github.com/synanton/books/releases/latest/download/volume-1-from-documents-to-trustworthy-knowledge-graphs.pdf) · [EPUB](https://github.com/synanton/books/releases/latest/download/volume-1-from-documents-to-trustworthy-knowledge-graphs.epub) · [HTML](https://github.com/synanton/books/releases/latest/download/volume-1-from-documents-to-trustworthy-knowledge-graphs.html) · [Markdown](https://github.com/synanton/books/releases/latest/download/volume-1-from-documents-to-trustworthy-knowledge-graphs.md)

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
- [PDF](https://github.com/synanton/books/releases/latest/download/volume-2-from-documents-to-trusted-knowledge.pdf) · [EPUB](https://github.com/synanton/books/releases/latest/download/volume-2-from-documents-to-trusted-knowledge.epub) · [HTML](https://github.com/synanton/books/releases/latest/download/volume-2-from-documents-to-trusted-knowledge.html) · [Markdown](https://github.com/synanton/books/releases/latest/download/volume-2-from-documents-to-trusted-knowledge.md)

<details>
<summary>Volume II at a glance</summary>

- 22 chapters and 17 diagrams. Generated word count and page count are refreshed by the build workflow.
- Repository baselines and implementation maturity are recorded in [`knowledge-base/repository-status/status.json`](knowledge-base/repository-status/status.json); each CI build also produces `dist/build-report.json` as a workflow artifact.

</details>

### Volume III — Enterprise Context Ecosystem

**Products, Architecture, and Practical Engineering for AI-Ready Knowledge**

A product-oriented, evidence-labelled field guide to the enterprise context ecosystem. It compares semantic layers, catalogs, ontologies, graphs, context engines, agent runtimes, and operational action models; gives each product an overview, pros/cons, limitations, quick-start path, and newcomer guidance; and connects everything to the synthetic Northstar labs.

- [Read the volume outline and chapter links](books/ontology-kg-in-practice-series/volume-3-enterprise-context-ecosystem/index.md)
- [PDF](https://github.com/synanton/books/releases/latest/download/volume-3-enterprise-context-ecosystem.pdf) · [EPUB](https://github.com/synanton/books/releases/latest/download/volume-3-enterprise-context-ecosystem.epub) · [HTML](https://github.com/synanton/books/releases/latest/download/volume-3-enterprise-context-ecosystem.html) · [Markdown](https://github.com/synanton/books/releases/latest/download/volume-3-enterprise-context-ecosystem.md)

<details>
<summary>Volume III at a glance</summary>

- 24 chapters in six parts, 28 source-controlled diagrams, approximately 55,130 words, and a 195-page PDF.
- Covers the context problem, 11 product studies, engineering the context layer, agents/actions, evaluation, and ecosystem selection.
- Includes synthetic input → intermediate → output data traces, deterministic dispatch/corpus-index and custom-field labs, and vendor/practitioner/research evidence notes for newcomers.
- Vendor-neutral companion example in [`examples/enterprise-context-ecosystem/`](examples/enterprise-context-ecosystem/).
- Product studies: Databricks Unity Ontology/Catalog, Snowflake Horizon/Cortex, Palantir Foundry Ontology/AIP, AWS Context, Google Cloud Knowledge Catalog, Microsoft Fabric IQ/Ontology, Neo4j Context Engine, NVIDIA Agent Knowledge Foundation/Auto-Ontology, dbt Semantic Layer/MCP, Atlassian Teamwork Graph/Rovo, and open-source/composable alternatives.
- Product status snapshots are recorded in [`knowledge-base/products/product-status.json`](knowledge-base/products/product-status.json). Cloud quick starts are **Documented walkthroughs**, not independently executed claims; the local Northstar labs are tested and recorded in [`examples/enterprise-context-ecosystem/VERIFICATION.md`](examples/enterprise-context-ecosystem/VERIFICATION.md).

</details>

### Volume IV — Domain Adaptive Intelligence

**Engineering Domain-Specific Document Intelligence with Specialized Models, Expert Feedback, and Controlled Learning**

A practical engineering reference for Synanton's domain-adaptive document-intelligence capability: domain semantics, specialized SLM inference, large-model teacher supervision, expert review, versioned datasets, fine-tuning, distillation, feedback-driven adaptation and client domain fine-tuning (CDF) model CI/CD, evaluation, deterministic dispatch and corpus indexing, governed model releases, and production orchestration.

- [Read the volume outline and chapter links](books/ontology-kg-in-practice-series/volume-4-domain-adaptive-intelligence/index.md)
- [PDF](https://github.com/synanton/books/releases/latest/download/volume-4-domain-adaptive-intelligence.pdf) · [EPUB](https://github.com/synanton/books/releases/latest/download/volume-4-domain-adaptive-intelligence.epub) · [HTML](https://github.com/synanton/books/releases/latest/download/volume-4-domain-adaptive-intelligence.html) · [Markdown](https://github.com/synanton/books/releases/latest/download/volume-4-domain-adaptive-intelligence.md)

<details>
<summary>Volume IV at a glance</summary>

- 21 chapters in five parts, 20 source-controlled diagrams, approximately 80,600 words, and a 254-page PDF, with a vendor/practitioner/research evidence map.
- Concrete input → intermediate → output data traces in every chapter and an offline synthetic capstone fixture set in [`examples/domain-adaptive-insurance/`](examples/domain-adaptive-insurance/).
- Continuous synthetic commercial-insurance case study, with reusable patterns for legal, finance, healthcare administration, and technical documents.
- Includes conceptual JSON schemas for extraction, review, dataset, training, model, evaluation, routing, and learning-cycle artifacts.
- Distinguishes teacher-generated silver labels from expert-adjudicated gold labels and accepted domain assertions.
- All examples are synthetic and are not claims of deployed production behavior.

</details>

### Companion — LLMs as a Rail Yard — Explained Visually

**From Tokens to Specialized Small Language Models**

A standalone, independently readable technical learning book explaining tokenization, embeddings/positional information, Transformer blocks, attention/QKV, KV cache, MHA/MQA/GQA, memory-aware optimization, quantization/pruning, distillation, LoRA/QLoRA, attention-head specialization, and compact-model design through a continuous railway sorting-yard analogy.

- [Read the companion manuscript](books/companions/llm-explained-visually/book.md) · [Editorial contract](books/companions/llm-explained-visually/editorial-contract.md) · [Provenance](books/companions/llm-explained-visually/PROVENANCE.json)
- [PDF](https://github.com/synanton/books/releases/latest/download/llm-explained-visually.pdf) · [EPUB](https://github.com/synanton/books/releases/latest/download/llm-explained-visually.epub) · [HTML](https://github.com/synanton/books/releases/latest/download/llm-explained-visually.html) · [Markdown](https://github.com/synanton/books/releases/latest/download/llm-explained-visually.md)

<details>
<summary>Companion at a glance</summary>

- 21 chapters across five parts, 16 source-controlled figures, two recorded experiments, and a separate multimodal representation-budget exercise.
- Owns model-internals teaching; Volumes I–IV link to it instead of duplicating Transformer/tokenization/SLM fundamentals.
- Recorded experiment outputs, pinned model/library versions, and source revision are preserved in [`books/companions/llm-explained-visually/PROVENANCE.json`](books/companions/llm-explained-visually/PROVENANCE.json); technical/reader review and copy-editing remain pending.

</details>

**Recommended reading order:** Volume I → Volume II → Volume III → Volume IV, with **LLMs as a Rail Yard — Explained Visually** available as optional model-internals background at any point. The volumes and companion can also be read independently, depending on your role and immediate goal.

| If you are… | Start with | Focus |
| --- | --- | --- |
| A developer learning semantic engineering | **Volume I** | Standards, document-to-graph workflows, evidence, validation, and retrieval. |
| A Synanton contributor or solution architect | **Volume II** | Ontony, GraphLab, SCEP, component boundaries, and implementation evidence. |
| An enterprise or AI-platform architect | **Volume III** | Enterprise context products, ontology and graph architectures, agent runtimes, and governed actions. |
| Building document intelligence or specialized models | **Volume IV** | SLM extraction, teacher escalation, expert review, datasets, fine-tuning, evaluation, and model promotion. |
| Learning model internals | **LLMs as a Rail Yard — Explained Visually** | Tokenization, attention/KV cache, optimization, fine-tuning, distillation, and head-specialization fundamentals. |
| A researcher or technical reviewer | **Volumes I–IV + companion** | Follow source references, claim evidence, examples, and stated implementation limitations. |

## Review-and-correction phase

The publication architecture is **frozen** after PR #40. The next phase is independent review and targeted correction—not another broad migration. Work is organized into three distinct tracks, defined in [`books/review/independent-review-plan.md`](books/review/independent-review-plan.md):

1. **Technical and evidence review** — verify claim/evidence labels, recorded experiments vs reproductions, technical consistency, identity/citation accuracy, and cross-volume ownership boundaries.
2. **Editorial, reader-path, and copy review** — test the series reader journeys, check prerequisites/terminology/navigation, and inspect generated PDF/EPUB rendering in multiple readers.
3. **Publication, CI, and release review** — re-run the full publisher tests/audits/build, verify the exact 20-asset release manifest/validator and workflow wiring, check README/publication metadata, and confirm publication-boundary cleanliness.

Corrections in this phase should be small, evidence-backed PRs tied to a track finding; shared contract changes still require the shared-contract change procedure and publisher tests. Automated gates validate structure, links, diagrams, and asset reproducibility, but do not replace independent technical/editorial judgment.

## Quick start

### Read the books

Open the PDF or EPUB links above. The generated Markdown editions are also available for review, search, and further editing.

### Automated builds

GitHub Actions validates relevant pull requests and rebuilds all four volumes and the companion after changes reach `main` using [`.github/workflows/build-books.yml`](.github/workflows/build-books.yml). The build workflow runs the Northstar companion labs, builds and validates all publications, checks product registries and publication outputs, and retains the generated editions as 30-day workflow artifacts.

To publish downloadable editions, create and push a version tag such as `v0.1.0`. The existing [`.github/workflows/release-books.yml`](.github/workflows/release-books.yml) workflow rebuilds all four volumes and the companion from that exact tagged commit, validates the exact expected publication/format pairs (20 files), prints the release version alongside the build date on each volume's first page, and attaches PDF, EPUB, HTML, and Markdown editions to a GitHub Release whose title matches the tag. It can also be manually dispatched with an explicit short `release_version` input to rebuild an existing release, and removes obsolete optional assets while preserving the publication files. Generated publication files are not committed to the source branch; only the PDF, EPUB, HTML, and Markdown editions are published. See [Publication and licensing policy](PUBLICATION.md) for publication review requirements.

### Rebuild the publications

From the repository root:

```bash
python3 publishers/build_books.py
```

The build script assembles all four volumes and the standalone companion, renders diagrams, validates chapter/citation/figure structure, checks local links and publication assets, and writes the generated editions and build reports under `dist/`. The companion is reported under `companions` in `dist/build-report.json` and included in release manifests.

**Build prerequisites:** Python 3, Pandoc, Graphviz, XeLaTeX, and Poppler utilities (`pdfinfo` and `pdftotext`). XeLaTeX is the sole PDF engine; LibreOffice is not used. The build date is injected into the publication metadata and the visible front matter on every build.

The build writes the exact file inventory, hashes, commands, validation coverage, and known limitations to `dist/BUILD.md` and `dist/build-report.json`; both are excluded from Git and retained in the latest **Build books** workflow artifact.

### Run the Northstar enterprise context labs

The Volume III companion example runs offline with the Python standard library and synthetic data:

```bash
cd examples/enterprise-context-ecosystem
python3 run_lab.py
python3 -m unittest discover -s tests -v
```

It demonstrates metric conflict scoping, identity resolution with review, graph trust boundaries, permission redaction, governed action approval/idempotency, evaluation, and portability export. See its [README](examples/enterprise-context-ecosystem/README.md) and [verification record](examples/enterprise-context-ecosystem/VERIFICATION.md).

### Run the Domain Adaptive Intelligence fixture checks

Volume IV's companion fixtures run offline with the Python standard library:

```bash
cd examples/domain-adaptive-insurance
python3 run_demo.py
python3 -m unittest discover -s tests -v
```

They validate the synthetic `doc-00421` packet and run the complete lifecycle: SLM extraction → teacher escalation → human adjudication → versioned dataset → fine-tuned candidate → frozen-gold evaluation → model promotion. See [`examples/domain-adaptive-insurance/`](examples/domain-adaptive-insurance/).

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
| `books/companions/llm-explained-visually/` | Standalone model-internals companion manuscript, figures, experiments, provenance, and editorial contract. |
| `books/migration/` | Source inventory, per-volume migration logs, chapter ownership matrix, and PR #40 cross-volume consistency/release report. |
| `books/review/` | Independent review-and-correction plan, three-track scope, status tracker, and acceptance criteria. |
| `examples/generic-insurance/` | Synthetic, offline document-to-RDF capstone, tests, and verification record. |
| `examples/enterprise-context-ecosystem/` | Synthetic Northstar context labs, ontology/graph fixtures, governed-action demo, tests, and verification record. |
| `examples/domain-adaptive-insurance/` | Synthetic Volume IV lifecycle and deterministic-dispatch fixtures/tests for evidence, conflict routing, teacher/review separation, dataset leakage checks, evaluation, model promotion, corpus indexing, custom fields, and routing. |
| `examples/project-sidebars/` | Verification records for optional project-specific examples. |
| `knowledge-base/sources/` | Source catalog and stable source identifiers used by chapter references. |
| `knowledge-base/claims/` | Claim register supporting traceability and review. |
| `knowledge-base/repository-status/` | Pinned repository baselines and implementation-maturity notes. |
| `knowledge-base/products/` | Volume III product catalog and date-scoped release-status snapshots. |
| `publishers/` | Book assembly, diagram rendering, styling, and validation tools. |
| `dist/` | Generated Markdown, HTML, EPUB, PDF editions, diagrams, and build reports. |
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

- All four volumes and the **LLMs as a Rail Yard — Explained Visually** companion are technical drafts pending independent human editorial and technical approval; the companion's edition 0.5 technical review, reader validation, and copy-editing remain pending.
- Companion experiments are preserved recorded results; the publisher build validates their files/provenance but does not rerun tokenizer/attention-head scripts or download model weights.
- Volume III product quick starts other than the local Northstar labs are documented walkthroughs, not independently executed tenant runs. Product names, GA/preview status, regions, pricing, and APIs change and must be revalidated before release.
- Volume III product coverage is a planning-date landscape, not a complete market census or a vendor ranking.
- EPUB validation is structural; EPUBCheck was not available when the recorded build was produced.
- PDF checks cover page count and extractable text, not a guarantee of visual perfection on every renderer.
- The generic capstone is intentionally small and synthetic; it demonstrates engineering controls, not a production insurance ontology.
- Generated files under `dist/` and `shared/diagrams/build/` are excluded from Git and are not live status. Use the latest successful **Build books** workflow artifact for the current build or the latest GitHub Release for published editions, and refresh repository baselines before publication.
- The Ebook Agent Builder is a proposed direction in `ebook_plan.md`; autonomous source discovery, research orchestration, and book generation are not yet delivered as an agent runtime.

## Next engineering priorities

1. Complete the three independent review tracks in [`books/review/independent-review-plan.md`](books/review/independent-review-plan.md): technical/evidence, editorial/reader/copy, and publication/CI/release review.
2. Apply targeted corrections from review findings; keep the publication architecture frozen and avoid another broad migration.
3. Revalidate pinned project claims and Volume III product status/links before each publication; close publication-quality gaps including EPUBCheck and visual PDF/EPUB inspection.
4. Turn the repeatable research, claim-tracking, chapter, and build conventions into explicit workflows for the planned Ebook Agent Builder once independent review is complete.

---

**Build workflow:** [`.github/workflows/build-books.yml`](.github/workflows/build-books.yml) · **Release workflow:** [`.github/workflows/release-books.yml`](.github/workflows/release-books.yml) · **Original product plan:** [`ebook_plan.md`](ebook_plan.md)
