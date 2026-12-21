# Book Build Report

**Generated:** 2026-12-21  
**Status:** Technical draft; human approval pending  
**Series:** Ontology and Knowledge Graph Engineering in Practice

## Outputs

### Volume 1: From Documents to Trustworthy Knowledge Graphs

- Chapters: 16
- Diagrams: 11
- Markdown words: 30,000
- PDF engine: pandoc+xelatex
- PDF pages: 98

| Format | File | Size | SHA-256 |
|---|---|---:|---|
| MARKDOWN | `dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.md` | 231,594 B | `1a355c2a753268fbc774194cd00bf4a16ee40353a8656a1908e4ebb8d30aa09b` |
| HTML | `dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.html` | 490,593 B | `2a7eed79ced569400da51e969ec46723ee8edec2c7a28c7443eb80008b92c654` |
| EPUB | `dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.epub` | 157,924 B | `f87010afba179fff476e8045798304069a000aba9b1931142e2b7d293d9a12f8` |
| DOCX | `dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.docx` | 1,877,981 B | `d355548835aba69824affbc9fa0faa78016dcf70b1571ee74d89bffee7c37f9d` |
| PDF | `dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.pdf` | 606,946 B | `275deb64e8a26bc3ce4e4cdb4f797a82adccd3d74b86297f499e9b0ce3aa7ab4` |

Commands:

```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/synanton/books/publishers/diagram-filter.lua --standalone --embed-resources --css=/home/aminin/workspace/synanton/books/publishers/book.css --output=/home/aminin/workspace/synanton/books/dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.html /home/aminin/workspace/synanton/books/dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.md
```
```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/synanton/books/publishers/diagram-filter.lua --epub-chapter-level=1 --css=/home/aminin/workspace/synanton/books/publishers/book.css --output=/home/aminin/workspace/synanton/books/dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.epub /home/aminin/workspace/synanton/books/dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.md
```
```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/synanton/books/publishers/diagram-filter.lua --output=/home/aminin/workspace/synanton/books/dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.docx /home/aminin/workspace/synanton/books/dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.md
```
```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/synanton/books/publishers/diagram-filter.lua --top-level-division=chapter --pdf-engine=xelatex -Vdocumentclass=report -Vclassoption=oneside -Vgeometry:a4paper -Vgeometry:margin=20mm -Vmainfont=DejaVu Serif -Vmonofont=DejaVu Sans Mono -Vfontsize=10pt -Vcolorlinks=true -Vlinkcolor=blue -Vurlcolor=blue --include-in-header=/home/aminin/workspace/synanton/books/publishers/pdf-figures.tex --output=/home/aminin/workspace/synanton/books/dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.pdf /home/aminin/workspace/synanton/books/dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.md
```

### Volume 2: Synanton Knowledge Engineering

- Chapters: 20
- Diagrams: 17
- Markdown words: 39,300
- PDF engine: pandoc+xelatex
- PDF pages: 128

| Format | File | Size | SHA-256 |
|---|---|---:|---|
| MARKDOWN | `dist/volume-2-synanton-knowledge-engineering.md` | 320,915 B | `84ace3a75ed2e5e1717453776d95aff040d455608863d9dd5359d6e27e42b038` |
| HTML | `dist/volume-2-synanton-knowledge-engineering.html` | 690,300 B | `d463affc754759f6677e252252048885e270a028797d83ad9f0250b0ae980930` |
| EPUB | `dist/volume-2-synanton-knowledge-engineering.epub` | 218,293 B | `7db0f311f525d3843109c7ea48c7f05e5331be46980bc2c19482c5013c0b0aa5` |
| DOCX | `dist/volume-2-synanton-knowledge-engineering.docx` | 3,773,120 B | `15a280f278710e2a8ef94619ef2b140016e3998b862d69f8979e821d371b9c3d` |
| PDF | `dist/volume-2-synanton-knowledge-engineering.pdf` | 862,893 B | `b0de7fc7741c935d49056f4bdd6726fa2c0396725b7ac24fa7ae1aa5ab943314` |

Commands:

```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/synanton/books/publishers/diagram-filter.lua --standalone --embed-resources --css=/home/aminin/workspace/synanton/books/publishers/book.css --output=/home/aminin/workspace/synanton/books/dist/volume-2-synanton-knowledge-engineering.html /home/aminin/workspace/synanton/books/dist/volume-2-synanton-knowledge-engineering.md
```
```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/synanton/books/publishers/diagram-filter.lua --epub-chapter-level=1 --css=/home/aminin/workspace/synanton/books/publishers/book.css --output=/home/aminin/workspace/synanton/books/dist/volume-2-synanton-knowledge-engineering.epub /home/aminin/workspace/synanton/books/dist/volume-2-synanton-knowledge-engineering.md
```
```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/synanton/books/publishers/diagram-filter.lua --output=/home/aminin/workspace/synanton/books/dist/volume-2-synanton-knowledge-engineering.docx /home/aminin/workspace/synanton/books/dist/volume-2-synanton-knowledge-engineering.md
```
```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/synanton/books/publishers/diagram-filter.lua --top-level-division=chapter --pdf-engine=xelatex -Vdocumentclass=report -Vclassoption=oneside -Vgeometry:a4paper -Vgeometry:margin=20mm -Vmainfont=DejaVu Serif -Vmonofont=DejaVu Sans Mono -Vfontsize=10pt -Vcolorlinks=true -Vlinkcolor=blue -Vurlcolor=blue --include-in-header=/home/aminin/workspace/synanton/books/publishers/pdf-figures.tex --output=/home/aminin/workspace/synanton/books/dist/volume-2-synanton-knowledge-engineering.pdf /home/aminin/workspace/synanton/books/dist/volume-2-synanton-knowledge-engineering.md
```

### Volume 3: Enterprise Context Ecosystem

- Chapters: 24
- Diagrams: 29
- Markdown words: 48,080
- PDF engine: pandoc+xelatex
- PDF pages: 170

| Format | File | Size | SHA-256 |
|---|---|---:|---|
| MARKDOWN | `dist/volume-3-enterprise-context-ecosystem.md` | 348,337 B | `8135922d9e0cf26a7514f195ed53e4e7bbc209be9501df77926d631741da5d66` |
| HTML | `dist/volume-3-enterprise-context-ecosystem.html` | 853,678 B | `0db5b6bbc2f46ce550f77fc4933a37672586766302459defc3bbc810f4fb9cf8` |
| EPUB | `dist/volume-3-enterprise-context-ecosystem.epub` | 253,113 B | `d8f9f02c7ea4d4c68290bd097f9062538bd02c2b41392b5b0160bda76a8dcc03` |
| DOCX | `dist/volume-3-enterprise-context-ecosystem.docx` | 4,376,579 B | `c0305af18f71fb525e208282a7f97090c3c69f86b6043261a5d50e97d461279f` |
| PDF | `dist/volume-3-enterprise-context-ecosystem.pdf` | 911,936 B | `07a018d4a758503b7914631024a410f8485fe54d80fcd95a4b93333e28a4b2f2` |

Commands:

```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/synanton/books/publishers/diagram-filter.lua --standalone --embed-resources --css=/home/aminin/workspace/synanton/books/publishers/book.css --output=/home/aminin/workspace/synanton/books/dist/volume-3-enterprise-context-ecosystem.html /home/aminin/workspace/synanton/books/dist/volume-3-enterprise-context-ecosystem.md
```
```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/synanton/books/publishers/diagram-filter.lua --epub-chapter-level=1 --css=/home/aminin/workspace/synanton/books/publishers/book.css --output=/home/aminin/workspace/synanton/books/dist/volume-3-enterprise-context-ecosystem.epub /home/aminin/workspace/synanton/books/dist/volume-3-enterprise-context-ecosystem.md
```
```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/synanton/books/publishers/diagram-filter.lua --output=/home/aminin/workspace/synanton/books/dist/volume-3-enterprise-context-ecosystem.docx /home/aminin/workspace/synanton/books/dist/volume-3-enterprise-context-ecosystem.md
```
```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/synanton/books/publishers/diagram-filter.lua --top-level-division=chapter --pdf-engine=xelatex -Vdocumentclass=report -Vclassoption=oneside -Vgeometry:a4paper -Vgeometry:margin=20mm -Vmainfont=DejaVu Serif -Vmonofont=DejaVu Sans Mono -Vfontsize=10pt -Vcolorlinks=true -Vlinkcolor=blue -Vurlcolor=blue --include-in-header=/home/aminin/workspace/synanton/books/publishers/pdf-figures.tex --output=/home/aminin/workspace/synanton/books/dist/volume-3-enterprise-context-ecosystem.pdf /home/aminin/workspace/synanton/books/dist/volume-3-enterprise-context-ecosystem.md
```

## Validation

The build rendered every Graphviz source in SVG, PDF, and PNG; validated chapter counts, required section headings, balanced code fences, source-ID resolution, local links, diagram assets, assembled chapter numbering, embedded HTML/EPUB/DOCX images, and PDF page/text/image extraction.

## Limitations

- EPUBCheck is not installed. EPUB validation is structural (ZIP, package, navigation, metadata, XHTML presence), not full conformance.
- PDF verification checks page count and extractable text with pdfinfo/pdftotext; it does not establish visual perfection.
- All three volumes remain technical drafts until independent human editorial and technical approval.
- Volume III product status and quick starts are date-scoped documentation reviews; no cloud tenant walkthrough is claimed as independently executed, while the vendor-neutral Northstar labs are tested in the repository.
