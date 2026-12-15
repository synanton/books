# Book Build Report

**Generated:** 2026-12-10  
**Status:** Technical draft; human approval pending  
**Series:** Ontology and Knowledge Graph Engineering in Practice

> **Rebuild required on this branch:** Volume II source now contains 21 chapters, including the new parallel-SLM research chapter. The generated Markdown/HTML/EPUB/DOCX/PDF files and the output statistics below are still from the 2026-12-10 build (20 chapters) and do not yet include Chapter 21. Run `python3 publishers/build_books.py` before treating the generated editions as current.

## Outputs

### Volume 1: From Documents to Trustworthy Knowledge Graphs

- Chapters: 16
- Diagrams: 11
- Markdown words: 30,000
- PDF engine: pandoc+xelatex
- PDF pages: 98

| Format | File | Size | SHA-256 |
|---|---|---:|---|
| MARKDOWN | `dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.md` | 231,594 B | `a7c20733122eb4088e36f748ede1fe786e2337304b9682a6e4cddfb91d5f827d` |
| HTML | `dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.html` | 490,593 B | `18c9631e5e2ae097f141461433bfea8ebf5f886fcad68e33a4bfb28d6a786599` |
| EPUB | `dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.epub` | 157,923 B | `b926f3f6af901fff8346c6ef43110a2950fe4cbb79e680340aa0e8c64ba474d7` |
| DOCX | `dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.docx` | 1,877,982 B | `04b8e30dc312ebcd4efaceb7e6945b8420b2b4f3a0ff9924dd531b9d2c301f78` |
| PDF | `dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.pdf` | 606,950 B | `73f00d56597449dbb32512b212be63365aa46b8dca177ebed7b646381034c3e9` |

Commands:

```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/publishers/diagram-filter.lua --standalone --embed-resources --css=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/publishers/book.css --output=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.html /home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.md
```
```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/publishers/diagram-filter.lua --epub-chapter-level=1 --css=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/publishers/book.css --output=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.epub /home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.md
```
```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/publishers/diagram-filter.lua --output=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.docx /home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.md
```
```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/publishers/diagram-filter.lua --top-level-division=chapter --pdf-engine=xelatex -Vdocumentclass=report -Vclassoption=oneside -Vgeometry:a4paper -Vgeometry:margin=20mm -Vmainfont=DejaVu Serif -Vmonofont=DejaVu Sans Mono -Vfontsize=10pt -Vcolorlinks=true -Vlinkcolor=blue -Vurlcolor=blue --include-in-header=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/publishers/pdf-figures.tex --output=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.pdf /home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/dist/volume-1-from-documents-to-trustworthy-knowledge-graphs.md
```

### Volume 2: Synanton Knowledge Engineering

- Chapters: 20
- Diagrams: 17
- Markdown words: 37,682
- PDF engine: pandoc+xelatex
- PDF pages: 124

| Format | File | Size | SHA-256 |
|---|---|---:|---|
| MARKDOWN | `dist/volume-2-synanton-knowledge-engineering.md` | 308,182 B | `35e478d5582c765e6c12d2030fb9a8e0a85a71750b02d6c8fca7b9069ef524a6` |
| HTML | `dist/volume-2-synanton-knowledge-engineering.html` | 674,757 B | `8394840d6e3d2d3eaa9b54a1d32c07976a48d22b8491370c62f9c2b5b96f509b` |
| EPUB | `dist/volume-2-synanton-knowledge-engineering.epub` | 213,812 B | `acbe93e9f261fae5381fcfa89028f9b28479b9cd9c22a29c48e9f6d6984b8e2e` |
| DOCX | `dist/volume-2-synanton-knowledge-engineering.docx` | 3,767,669 B | `5f4c19bac4bbf371bdb51da46722b4305f503b54529bf1cdb07dcca2a22f0ce0` |
| PDF | `dist/volume-2-synanton-knowledge-engineering.pdf` | 851,201 B | `21626706580507bf6c11e17d2ac70bd9984b77131824081b12e24efd7e5a7097` |

Commands:

```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/publishers/diagram-filter.lua --standalone --embed-resources --css=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/publishers/book.css --output=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/dist/volume-2-synanton-knowledge-engineering.html /home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/dist/volume-2-synanton-knowledge-engineering.md
```
```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/publishers/diagram-filter.lua --epub-chapter-level=1 --css=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/publishers/book.css --output=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/dist/volume-2-synanton-knowledge-engineering.epub /home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/dist/volume-2-synanton-knowledge-engineering.md
```
```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/publishers/diagram-filter.lua --output=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/dist/volume-2-synanton-knowledge-engineering.docx /home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/dist/volume-2-synanton-knowledge-engineering.md
```
```bash
pandoc --from=markdown+smart+pipe_tables+task_lists-implicit_figures --toc --toc-depth=2 --metadata=lang:en --lua-filter=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/publishers/diagram-filter.lua --top-level-division=chapter --pdf-engine=xelatex -Vdocumentclass=report -Vclassoption=oneside -Vgeometry:a4paper -Vgeometry:margin=20mm -Vmainfont=DejaVu Serif -Vmonofont=DejaVu Sans Mono -Vfontsize=10pt -Vcolorlinks=true -Vlinkcolor=blue -Vurlcolor=blue --include-in-header=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/publishers/pdf-figures.tex --output=/home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/dist/volume-2-synanton-knowledge-engineering.pdf /home/aminin/workspace/research_books/ontology_taxonomy_knowledge_graph/dist/volume-2-synanton-knowledge-engineering.md
```

## Validation

The build rendered every Graphviz source in SVG, PDF, and PNG; validated chapter counts, required section headings, balanced code fences, source-ID resolution, local links, diagram assets, assembled chapter numbering, embedded HTML/EPUB/DOCX images, and PDF page/text/image extraction.

## Limitations

- EPUBCheck is not installed. EPUB validation is structural (ZIP, package, navigation, metadata, XHTML presence), not full conformance.
- PDF verification checks page count and extractable text with pdfinfo/pdftotext; it does not establish visual perfection.
- Both volumes remain technical drafts until independent human editorial and technical approval.
