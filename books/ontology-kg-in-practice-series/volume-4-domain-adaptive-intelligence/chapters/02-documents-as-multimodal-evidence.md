# Documents as Multimodal Evidence

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain why document evidence is not just flattened text;
- preserve page geometry, reading order, tables, checkboxes, signatures, and attachment relationships as addressable evidence;
- define evidence spans that can be validated against the exact source version;
- recognize failures caused by early flattening and design a reviewable evidence model.

Prerequisites are Chapter 1 and basic JSON/data modeling. No prior OCR or layout-model experience is required.


## Background and source context

**Why it matters.** People read documents using layout as well as words: a table header tells us what a number means, a footnote changes an exclusion, and a checkbox can change legal scope. A model that receives only flattened text loses those cues before it starts. Multimodal evidence keeps the original page image, text spans, coordinates, and table structure together so a reviewer can see why a field was extracted.

**Where the ideas come from.** Document-AI research has developed layout-aware and image-aware models that learn from both text and geometry. LayoutLMv3 jointly pre-trains on text and image layout [RES-LAYOUTLMV3]; Donut showed that some document tasks can be learned from page images without a separate OCR pipeline [RES-DONUT]; SlimDoc explores compacting document transformer models for deployment [RES-SLIMDOC]. Those papers motivate the representation choices in this chapter, while the evidence contract itself is an engineering recommendation: model outputs are useful only when they can be traced back to a page and region a person can inspect.

## Why multimodal evidence matters

A page's meaning often lives in structure. "2,500,000" is not a coverage limit until it is paired with "Commercial General Liability Limit" on the same schedule; "excluded" may apply only to the row beside it; a checkbox, initials box, or stamp can change the legal scope. Flattening a page into plain text early in the pipeline destroys the geometry needed to interpret and audit those relations [RES-LAYOUTLMV3].

Domain-adaptive systems therefore preserve original bytes, page renders, text-layer tokens, layout blocks, table structure, and reading order as separate, versioned evidence. A model may read a page image, an OCR stream, or a parsed table, but the pipeline should always be able to point back to the page and region that supported a field.

## Data trace: evidence representation for one page

### Input

A synthetic page from `doc-00421` has a text layer plus a table:

```text
page 1
text layer (low-level):
  POLICY SCHEDULE
  Policy Number: PL-2048
  Policy Period: 2026-01-01 to 2026-12-31
  COVERAGE LIMITS
  Commercial General Liability | USD 2,500,000
  Property Damage | USD 500,000
layout metadata:
  page size: 612 x 792 pt
  page rotation: 0
  scan: false
  textLayer: present
```

A naive extractor that stores only `"POLICY SCHEDULE PL-2048 2026-01-01..."` loses which value belongs to which column and cannot prove that a limit is not accidentally taken from the Property Damage row.

### Intermediate

Represent the page as addressable blocks with bounding boxes and reading order. Use one documented coordinate system and record it on the page:

```json
{
  "page": 1,
  "source": {"documentId": "doc-00421", "sourceSha256": "9b1e...c72a", "pageSize": [612, 792], "rotation": 0},
  "coordinateSystem": {"origin": "top-left", "unit": "pt", "xAxis": "right", "yAxis": "down"},
  "blocks": [
    {"id": "p1-b1", "kind": "heading", "readingOrder": 0, "text": "POLICY SCHEDULE", "bbox": [72, 78, 540, 108]},
    {"id": "p1-b2", "kind": "field", "readingOrder": 1, "label": "Policy Number", "text": "PL-2048", "bbox": [72, 146, 420, 170]},
    {"id": "p1-b3", "kind": "field", "readingOrder": 2, "label": "Policy Period", "text": "2026-01-01 to 2026-12-31", "bbox": [72, 190, 520, 214]},
    {"id": "p1-b4", "kind": "table", "readingOrder": 3, "bbox": [72, 260, 540, 390]}
  ]
}
```

The table is a separate evidence object, not a string. Preserve caption, header hierarchy, row/column positions, and merged cells:

```json
{
  "tableId": "p1-t1",
  "caption": "COVERAGE LIMITS",
  "columns": [
    {"key": "coverage", "header": "Coverage", "bbox": [72, 260, 300, 286]},
    {"key": "limit", "header": "Limit", "bbox": [300, 260, 540, 286]}
  ],
  "rows": [
    {"row": 0, "cells": {"coverage": "Commercial General Liability", "limit": "USD 2,500,000"}},
    {"row": 1, "cells": {"coverage": "Property Damage", "limit": "USD 500,000"}}
  ],
  "provenance": {"parser": "pdf-layout", "parserVersion": "1.4.2", "page": 1}
}
```

An evidence span now points to a page and region, with both text and data coordinates:

```json
{
  "evidenceId": "ev-00421-001",
  "documentId": "doc-00421",
  "sourceSha256": "9b1e...c72a",
  "page": 1,
  "blockId": "p1-t1",
  "tableCell": {"row": 0, "column": "limit"},
  "bbox": [300, 292, 540, 316],
  "pageText": "USD 2,500,000",
  "normalizedValue": {"amount": 2500000, "currency": "USD"},
  "quote": "Commercial General Liability | USD 2,500,000"
}
```

### Output

The extraction candidate carries the evidence object, so downstream validation can verify that the quote and page still match the pinned source:

```json
{
  "candidateId": "cand-00421-coverageLimit",
  "field": "coverageLimit",
  "value": {"amount": 2500000, "currency": "USD"},
  "status": "FOUND",
  "evidence": ["ev-00421-001"],
  "evidenceChecks": {
    "sourceVersionMatches": true,
    "pageResolves": true,
    "quoteMatchesSpan": true,
    "tableHeaderMatches": true
  }
}
```

A negative example demonstrates why geometry matters. If a candidate claims `coverageLimit = USD 500,000` with quote `"Property Damage | USD 500,000"`, the value is syntactically valid but contradicts the task field definition (`Commercial General Liability Limit`). The expected output is:

```json
{
  "status": "REJECTED",
  "reason": "evidence_does_not_match_requested_coverage_type",
  "candidateValue": 500000,
  "evidence": {"page": 1, "tableRow": 1, "quote": "Property Damage | USD 500,000"},
  "requiredCoverageType": "Commercial General Liability"
}
```

![Figure 2.1 — Multimodal document evidence pipeline](../../shared/diagrams/build/v4-evidence-pipeline.svg)

*Figure 2.1. Preserve page, layout, span, table, and candidate evidence separately so validation can check each link. Source: `shared/diagrams/v4-evidence-pipeline.dot`.*

## Evidence model rules for a new implementation

- **Immutable source:** hash bytes, record MIME, page count, and source version; never overwrite a page render used by an assertion.
- **Coordinate contract:** document origin, units, rotation handling, and page-size normalization. Store both original and normalized coordinates if you rescale images.
- **Reading order:** preserve block order and relationships; do not infer that reading order equals geometric top-to-bottom when multi-column layouts exist.
- **Tables:** preserve caption, header hierarchy, cell coordinates, and merged-cell semantics. A row without its header is not evidence.
- **OCR uncertainty:** store token-level confidence and alternative text when OCR is used; low-confidence tokens should affect routing, not be silently repaired.
- **Attachments and pages:** record page-to-document and endorsement-to-policy relationships; a field on an endorsement page may override a schedule page and needs explicit precedence rules.
- **Version pin:** every evidence pointer names the document digest and parser/model versions that produced it.

Layout-aware models such as LayoutLMv3 combine text and page geometry [RES-LAYOUTLMV3], while OCR-free models such as Donut learn page-to-structure mappings directly [RES-DONUT]. Neither model makes evidence governance optional: a model prediction still needs a page/bbox/offset link that a reviewer can inspect. Distillation work such as SlimDoc is relevant when reducing document transformers for deployment [RES-SLIMDOC], but model compression changes evidence fidelity and must be evaluated on document-family slices.

## Verification and review

Run this evidence-integrity test on a synthetic page:

1. Change one digit in the page quote; the evidence validator must reject or flag `quoteMismatch`.
2. Change the pinned document hash; all old evidence spans must become stale.
3. Reorder columns in a table fixture; the parser should preserve row/header mapping or flag structural uncertainty.
4. Add a footnote that changes an exclusion's meaning; check that the candidate links the footnote and page block, not only the main sentence.
5. Run a scanned page with low OCR confidence; confirm the candidate is `AMBIGUOUS` or sent to review when the value depends on uncertain glyphs.

Expected outcome: evidence validation catches every injected mismatch and route decisions distinguish source failure from model failure.

## Implementation notes: coordinates and table fixtures

Store a page contract alongside every parsed page so evidence consumers do not invent their own coordinate assumptions:

```json
{
  "pageContractVersion": "1.0",
  "page": {"number": 1, "widthPt": 612, "heightPt": 792, "rotationDegrees": 0},
  "coordinateSystem": {"origin": "top-left", "unit": "pt", "x": "right", "y": "down"},
  "normalization": {"scaleApplied": 1.0, "cropBox": [0, 0, 612, 792]},
  "ocr": {"used": false, "engine": null},
  "parser": {"name": "pdf-layout", "version": "1.4.2"}
}
```

For a source span, require a validator that recomputes the normalized text slice from `[start, end)` offsets and compares it with the stored quote. Keep both source-page and normalized-text offsets when scaling: a 200 DPI render is `(w*200/72)` pixels wide, while the contract above uses PDF points. If a consumer compares pixel coordinates to point coordinates, every evidence check fails or, worse, points at a neighboring field.

A compact table fixture makes header/row binding testable without a model:

```json
{
  "table": {
    "caption": "COVERAGE LIMITS",
    "headerRows": 1,
    "columns": ["coverage", "limit"],
    "rows": [
      ["Commercial General Liability", "USD 2,500,000"],
      ["Property Damage", "USD 500,000"]
    ],
    "pageBreaks": [],
    "mergedCells": []
  },
  "assertions": [
    {"query": {"coverage": "Commercial General Liability"}, "expectedLimit": "USD 2,500,000"},
    {"query": {"coverage": "Property Damage"}, "expectedLimit": "USD 500,000"}
  ]
}
```

When a table crosses a page break, duplicate caption and header into the continuation evidence object rather than leaving a bare row. A reviewer or model seeing `"USD 2,500,000"` without `"Commercial General Liability"` cannot tell whether it is the requested liability limit, a deductible, or a policy aggregate. Evidence tests should fail closed if the header link is missing.

## Production evidence and table fidelity

At corpus scale, evidence quality is judged by what survives ingestion, not by how much text an OCR service returns. Octus's vendor pipeline keeps a JSON layout file with word-level bounding boxes beside plain text, treats tables as first-class objects, and evaluates OCR errors by severity because a misread digit can look like valid data while a garbled word is visibly broken [RES-OCTUS-DOC-PIPELINE]. A practitioner series on enterprise document intelligence similarly emphasizes rich parser outputs—lines, tables, images, columns, TOC and cross-references—and warns that information lost during parsing cannot be recovered downstream [RES-TDS-DOC-INTEL]. This supports two design rules in this chapter: preserve table structure and parser-method provenance, and test high-severity errors explicitly. The parsing survey catalogues layout detection, OCR, table structure, formulas and visual elements as related but distinct research problems, each with its own failure modes and benchmarks [RES-DOCPARSING-SURVEY-2026].

## Common mistakes and trade-offs

- Storing only extracted text: it makes a wrong table lookup impossible to audit.
- Using character offsets without a canonical text version: offsets become meaningless after line-ending or OCR normalization.
- Recording a quote without page/bbox evidence: a reviewer cannot verify table or footnote interpretation.
- Normalizing before preserving originals: unit conversion or whitespace cleanup destroys the ability to compare with the source.
- Trusting an OCR-free parser without evidence coordinates: it may be accurate on average while unusable for high-impact fields.
- Treating attachments as independent documents when endorsement precedence matters.

## Exercises with expected outcomes

1. Model the page 1 table as JSON with header cells, row cells, and bbox coordinates. **Expected:** a `Commercial General Liability` limit candidate resolves to row 0 and includes the header in its quote.
2. Define an evidence validator that rejects a candidate whose quote text does not occur in the pinned page text. **Expected:** injected digit change produces a `quoteMismatch` rejection.
3. Add a page 2 endorsement that changes the flood exclusion for one location. **Expected:** the output records both the schedule evidence and endorsement evidence with an explicit precedence rule or `CONFLICT`.

## Summary

Documents are structured evidence, not bags of words. Page geometry, reading order, tables, attachments, OCR uncertainty, and immutable source versions must survive parsing so every candidate can point back to the exact source region. Layout-aware and OCR-free models can improve extraction, but their outputs remain candidates until evidence integrity and domain precedence rules pass.

## References

- **[RES-DONUT]** Kim et al., "OCR-free Document Understanding Transformer," https://arxiv.org/abs/2111.15664 (primary research/preprint; verify publication status).
- **[RES-LAYOUTLMV3]** Huang et al., "LayoutLMv3: Pre-training for Document AI with Unified Text and Image Masking," https://arxiv.org/abs/2204.08387 (primary research/preprint; verify publication status).
- **[RES-SLIMDOC]** SlimDoc, "SlimDoc: lightweight distillation of document transformer models," International Journal on Document Analysis and Recognition, https://link.springer.com/article/10.1007/s10032-025-00542-w (retrieved 2026-12-24; primary research).
- **[RES-OCTUS-DOC-PIPELINE]** Yihnew Eshetu and Jhonatan Acelas, "Inside the document extraction pipeline behind CreditAI," Octus engineering blog, Aug 2026, https://octus.com/resources/blog/inside-the-document-extraction-pipeline-behind-credit-ai/ (vendor-reported).
- **[RES-TDS-DOC-INTEL]** Angela Shi and Kezhan Shi, "Enterprise Document Intelligence: A Series on Building RAG Brick by Brick, from Minimal to Corpus scale," Towards Data Science, May 2026, https://towardsdatascience.com/document-intelligence-a-series-on-building-rag-brick-by-brick-from-minimal-to-corpus-scale/ (practitioner series; local snapshot reviewed).
- **[RES-DOCPARSING-SURVEY-2026]** Qintong Zhang et al., "Document Parsing Unveiled: Techniques, Challenges, and Prospects for Structured Data Extraction," arXiv:2410.21169v5, 2026, https://arxiv.org/html/2410.21169v5 (research survey/preprint).
