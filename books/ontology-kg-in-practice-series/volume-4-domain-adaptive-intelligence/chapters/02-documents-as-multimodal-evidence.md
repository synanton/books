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

## Deep dive: from source bytes to verifiable evidence

A PDF is not a text file with pages. It is a container of objects, page content streams, fonts, images, annotations and optional structure tags. The visible page is a rendering of those objects; extracted text is an interpretation of that rendering. Scanned pages add another layer because the page image itself contains the text, and OCR turns pixels into token candidates. Treating all three views—source bytes, rendered page and extracted representation—as one string discards exactly the information needed to debug high-impact errors.

### PDF structure and the evidence it exposes

A production parser records, at minimum, the following layers for every page:

| Layer | What it contains | Why evidence consumers need it |
|---|---|---|
| Source | File digest, page count, MIME, encryption/security status | Proves which bytes were interpreted and makes evidence stale when the file changes |
| Page geometry | MediaBox/CropBox, rotation, units, rendering DPI | Makes bounding boxes comparable across parser, model and reviewer UI |
| Native text layer | Glyphs, fonts, text runs, reading streams | Distinguishes searchable text from pixels; exposes encoding and extraction problems |
| Raster content | Embedded images, scan DPI, color/bit depth, handwriting regions | Explains OCR dependence and image-only evidence |
| Layout structure | Blocks, columns, tables, headers/footers, reading order, attachments | Prevents false relationships when text is visually adjacent but semantically separate |
| Provenance | Parser name/version, OCR engine/model, layout model digest, normalization rules | Makes re-parsing and replay testing possible |

The parser should preserve the difference between a **source span** (for example, PDF coordinates on page 1) and a **normalized span** (character offsets in normalized text). A quote such as `Commercial General Liability | USD 2,500,000` may be reconstructed from separate cells; its evidence object should retain both cell spans and the composed display quote. If the normalized text digest changes, old offsets must be invalidated rather than silently re-pointed.

A page contract can be as small as this:

```json
{
  "documentId": "doc-00421",
  "source": {"sha256": "9b1e...c72a", "pages": 3, "encrypted": false},
  "page": {"number": 1, "mediaBox": [0, 0, 612, 792], "cropBox": [0, 0, 612, 792], "rotation": 0},
  "render": {"dpi": 200, "pixelWidth": 1700, "pixelHeight": 2200},
  "coordinates": {"origin": "top-left", "unit": "pt", "xAxis": "right", "yAxis": "down"},
  "parserProfile": "commercial-policy-v3"
}
```

The contract above defines points at the PDF page level while the render is in pixels. A reviewer crop is computed with `x_px = x_pt * dpi / 72`, `y_px = y_pt * dpi / 72`; the evidence store keeps the point coordinates authoritative and the DPI as a rendering parameter. Mixing the two is a common source of boxes that look almost right on a laptop but drift on a different renderer.

### OCR, layout detection and reading order

OCR is a probabilistic stage, not a transcription guarantee. Modern stacks usually combine several components, and each component has a distinct failure mode:

- **Page routing:** detect whether a page has usable native text, is a scan, mixes text and images, is rotated, or contains handwriting/annotations. Routing the whole document from its first page is unsafe; a packet often mixes digitally generated schedules with scanned endorsements.
- **Page rendering:** choose DPI and grayscale/color policy. Too low a DPI loses small table digits; too high a DPI increases cost without improving layout detection. Record the DPI so OCR coordinates can be compared with native geometry.
- **Text detection and recognition:** locate text lines/words and decode glyphs. Recognition errors matter most on identifiers, dates, amounts and negation words; confidence should be attached to tokens or lines, not only to a page average.
- **Layout detection:** label blocks such as title, paragraph, table, figure, header, footer, signature and form field. Layout labels are hypotheses; they need confidence and a fallback when two models disagree.
- **Reading order:** establish the sequence of logical content. A two-column page with a full-width heading cannot be ordered by naive top-to-bottom, left-to-right sorting; a footnote or margin note may modify an earlier clause.
- **Table reconstruction:** detect rows, columns, merged cells, header relationships and continuation across page breaks. Table structure is usually harder than word recognition because a single missing header can make every downstream cell ambiguous.
- **Post-processing:** dehyphenation, whitespace cleanup and script normalization. These operations are derived views; keep the raw token stream and record the rules used.

A parser choice table helps teams make the decision explicit instead of defaulting to one engine everywhere:

| Situation | Reasonable first strategy | Escalation trigger | Evidence to retain |
|---|---|---|---|
| Clean digital PDF with simple paragraphs | Native text extraction plus coordinate blocks | Paragraph order or field alignment fails validation | Text runs, block geometry, page digest |
| Digital PDF with complex tables | Native text plus table/layout model | Cell/header confidence low or validator finds row ambiguity | Cell spans, header mapping, table confidence |
| Scanned policy packet | OCR plus layout analysis; route critical fields to review | Low-confidence token on amount/date/exclusion or table failure | Token confidence, OCR/layout versions, page image |
| Rotated or mixed-orientation pages | Orientation detection before OCR | Orientation confidence below threshold or text channels disagree | Detected angle, original render, retry trace |
| Handwritten annotations or signatures | Specialized handwriting model or human review | Any handwritten value affects a high-impact field | Handwriting region coordinates and alternative readings |
| Image-only page with diagrams/charts | Vision-language model as candidate generator | No verifiable span; model output inconsistent across runs | Image region, caption, model/version, confidence |

The table is a decision aid, not a claim that one commercial OCR engine dominates another. The 2026 parsing survey groups OCR, layout analysis, table recognition, formula recognition and visual-element understanding as separate research problems, and notes that unified vision-language parsers still face robustness and efficiency challenges [RES-DOCPARSING-SURVEY-2026]. That is why evaluation must be slice-based: a parser that is strong on clean paragraphs can be weak on merged table headers.

### Tables, damaged input and conflicting evidence

Three realistic cases are worth designing for from the beginning.

**A table split across pages.** A coverage table begins on page 1 and continues on page 2 with a repeated header or without one. A naive parser may emit page 2 rows without a header or link them to the wrong caption. The evidence model should preserve a `tableId`, `continuationOf`, `headerRows`, and cell coordinates, and mark the table `incomplete` when the continuation header cannot be resolved. A model should not be asked to infer `Commercial General Liability` from row position alone.

**A damaged or partial scan.** A page corner is cut off, a stamp obscures a number, or OCR fails on a seal. Treat these as explicit gaps: `CODE_OCR_LOW_CONFIDENCE`, `PAGE_REGION_MISSING` or `IMAGE_UNREADABLE`. The candidate can still be returned as `AMBIGUOUS` or `NOT_FOUND` with a scope note (“searched page 1 and page 2; page 2 lower-left region unreadable”), rather than as a confident negative. A `NOT_FOUND` produced from an unparsed page is an invalid claim about the source.

**Conflicting documents.** A policy schedule says the flood exclusion is absent, while an endorsement on page 2 adds one for a location; or two schedules list different limits with different effective dates. The system should not collapse these into a single “best” answer. It should preserve both evidence spans, record each document's role and effective date, apply a precedence policy if one is defined, and otherwise return `CONFLICT` for human adjudication. Conflict is a first-class output, not a model failure.

For damaged input, recovery is a staged ladder: try native extraction and page rendering; retry OCR with a different language/orientation setting once; run a layout/table fallback; use a vision model only for bounded regions; then route to human review. Every retry records why it happened, how much it cost and whether the resulting evidence changed. Retrying blindly until a plausible answer appears is a way to launder uncertainty into false confidence.

### Evidence versus claims: a Python validation sketch

The following standard-library sketch shows the minimum check behind a quote-level evidence reference. In production the text slice would come from the pinned parser output and the quote would be normalized with the same contract version; the important point is that resolution is deterministic and fails closed.

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class EvidenceRef:
    document_id: str
    source_sha256: str
    page: int
    start: int
    end: int
    quote: str

@dataclass(frozen=True)
class ParsedPage:
    source_sha256: str
    page: int
    normalized_text: str

def resolve_evidence(ref: EvidenceRef, pages: dict[int, ParsedPage]) -> str:
    page = pages.get(ref.page)
    if page is None:
        raise ValueError("EVIDENCE_PAGE_MISSING")
    if page.source_sha256 != ref.source_sha256:
        raise ValueError("EVIDENCE_STALE_SOURCE")
    if not (0 <= ref.start < ref.end <= len(page.normalized_text)):
        raise ValueError("EVIDENCE_SPAN_OUT_OF_RANGE")
    observed = page.normalized_text[ref.start:ref.end]
    if observed != ref.quote:
        raise ValueError("EVIDENCE_QUOTE_MISMATCH")
    return observed
```

A validator can also check that the evidence page belongs to the same packet, that the table cell resolution includes its header row, and that a non-null candidate has at least one valid evidence reference. None of these checks requires a model; they are the contract that makes model-assisted extraction auditable.

### Failure recovery and production considerations

Evidence extraction should emit a health summary per stage so that recovery decisions are based on facts:

- page coverage: pages parsed / pages expected, by page kind (native/scan/rotated);
- token confidence distribution on critical fields and on table headers;
- table integrity: tables found, incomplete tables, continuation links unresolved;
- coordinate consistency: blocks outside page bounds, negative or zero-size bboxes;
- replay determinism: digest differences between repeated parses under the same profile.

Store the raw page image and the parser version together when high-impact fields are cited; an audit six months later must reproduce the crop the reviewer saw. Apply retention and access controls to page images and OCR text because they may contain more personal data than the extracted fields. At corpus scale, caching parsed artifacts by source digest and parser profile reduces cost, but the cache key must include parser and OCR versions; otherwise a parser upgrade silently serves stale evidence.

The engineering standard is simple: if a downstream consumer cannot point to a source span, a page render and the versions that produced them, the output is not yet evidence. It may be a useful candidate, but it must not be promoted to a fact.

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
