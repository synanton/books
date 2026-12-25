# Document Parsing and Normalization Pipeline

## Learning objectives and prerequisites

After this chapter, you should be able to:

- design a parse pipeline that separates routing, extraction, normalization, segmentation, and quality control;
- preserve page and table provenance through normalization and chunking;
- route scanned, rotated, and mixed documents without silently lowering evidence quality;
- diagnose parser failures before they reach a model or reviewer.

Prerequisites are Chapters 1–2 and basic data-pipeline experience.


## Background and source context

**Why it matters.** A model can only reason over the text and layout the parser gives it. If a parser drops a table header, changes a date, or sends a low-quality scan through without warning, later steps may produce a confident but ungrounded answer. Parsing is therefore not an invisible technical preprocessing step; it is where source evidence first becomes structured enough to validate and review.

**Where the ideas come from.** Document parsing combines classical PDF/text extraction, OCR, and layout understanding. Layout-aware models such as LayoutLMv3 introduce geometry into text models [RES-LAYOUTLMV3], while OCR-free approaches such as Donut explore direct page-to-output learning [RES-DONUT]. Empirical work in this space shows that document format and scan quality materially affect performance. That motivates the chapter's conservative engineering advice: record parser and OCR versions, preserve coordinates and warnings, and evaluate each stage separately instead of blaming a downstream model for an upstream extraction loss.

## Why parsing is a model boundary

A domain-specific extraction model only sees what the parser hands it. If the parser drops a table header, reorders a two-column page incorrectly, turns a scanned signature into garbage, or normalizes dates into an ambiguous format, the model cannot recover the lost meaning. Parser quality is therefore an evidence-quality gate, not an implementation detail [RES-LAYOUTLMV3] [RES-DONUT].

Separate the pipeline into observable stages: MIME and document-family routing, page rendering/OCR, layout detection, reading-order reconstruction, table extraction, canonical text normalization, segmentation, and quality checks. Each stage should emit a status, version, warnings, and enough coordinates for later validators.

## Data trace: parsing a mixed policy packet

### Input

```json
{
  "documentId": "doc-00421",
  "filename": "policy_packet.pdf",
  "mime": "application/pdf",
  "sha256": "9b1e...c72a",
  "receivedAt": "2026-01-08T10:00:00Z",
  "family": "commercial-policy-packet",
  "pages": [
    {"page": 1, "kind": "text-layer", "rotation": 0, "widthPt": 612, "heightPt": 792},
    {"page": 2, "kind": "text-layer", "rotation": 0, "widthPt": 612, "heightPt": 792},
    {"page": 3, "kind": "scan", "rotation": 0, "widthPt": 612, "heightPt": 792}
  ]
}
```

### Intermediate

The parser emits a stage trace. The trace makes a partial failure visible instead of returning only final text:

```json
{
  "documentId": "doc-00421",
  "parserRun": "run-00421-001",
  "stages": [
    {"stage": "route", "status": "ok", "route": "pdf-text+scan", "familyRule": "policy-packet-v3"},
    {"stage": "render", "status": "ok", "dpi": 200, "pagesRendered": 3},
    {"stage": "ocr", "status": "partial", "pages": [3], "meanConfidence": 0.81, "lowConfidenceTokens": 7},
    {"stage": "layout", "status": "ok", "model": "layout-blocks-1.2", "blocks": 24},
    {"stage": "tables", "status": "warning", "tablesFound": 1, "warnings": ["row 1 split across page break"]},
    {"stage": "normalize", "status": "ok", "textSha256": "44ac...91de", "removedNul": 0},
    {"stage": "segment", "status": "ok", "segments": 3, "chunks": 5}
  ],
  "warnings": [
    {"code": "PAGE_BREAK_TABLE", "page": 1, "detail": "table continuation on page 2 is linked to page 1 header"}
  ]
}
```

A parsed segment keeps page and coordinate anchors:

```json
{
  "segmentId": "seg-00421-p1",
  "documentId": "doc-00421",
  "page": 1,
  "text": "POLICY SCHEDULE\nPolicy Number: PL-2048\nPolicy Period: 2026-01-01 to 2026-12-31\nCOVERAGE LIMITS\nCommercial General Liability | USD 2,500,000\nProperty Damage | USD 500,000",
  "blocks": [
    {"blockId": "p1-b2", "kind": "field", "bbox": [72, 146, 420, 170]},
    {"blockId": "p1-t1", "kind": "table", "bbox": [72, 260, 540, 390]}
  ],
  "normalization": {
    "lineEndings": "LF",
    "trailingWhitespace": "removed",
    "nulCharacters": "removed",
    "offsets": "unicode-code-points",
    "textVersion": "44ac...91de"
  }
}
```

A scan page’s OCR output should not be silently trusted as equal to a text layer. Record the confidence distribution and route low-confidence critical fields to review:

```json
{
  "page": 3,
  "ocr": {"engine": "tesseract", "version": "5.x", "meanConfidence": 0.81},
  "tokens": [
    {"text": "Seepage", "confidence": 0.62, "bbox": [72, 310, 142, 333]},
    {"text": "excluded", "confidence": 0.94, "bbox": [150, 310, 248, 333]}
  ],
  "qualityGate": {"status": "REVIEW", "reason": "critical exclusion token has low OCR confidence"}
}
```

### Output

The parsed output is a versioned artifact that downstream extraction can cite. The pipeline returns a manifest plus segments, not an implicit mutable text file:

```json
{
  "documentId": "doc-00421",
  "sourceSha256": "9b1e...c72a",
  "parserVersion": "pdf-layout-1.4.2",
  "status": "PARSED_WITH_WARNINGS",
  "segments": ["seg-00421-p1", "seg-00421-p2", "seg-00421-p3"],
  "tables": [{"tableId": "p1-t1", "continuationPages": [2], "headerRows": 1}],
  "quality": {
    "criticalFieldRisk": "medium",
    "lowConfidenceTokens": ["Seepage@page3"],
    "requiresReview": true
  },
  "warnings": ["PAGE_BREAK_TABLE", "OCR_LOW_CONFIDENCE_CRITICAL_TOKEN"]
}
```

![Figure 4.1 — Parsing, normalization, segmentation, and extraction pipeline](../../shared/diagrams/build/v4-parsing-extraction.svg)

*Figure 4.1. Independent stages make parser failures observable before schema-guided extraction runs. Source: `shared/diagrams/v4-parsing-extraction.dot`.*

## Normalization rules and failure modes

Normalization exists to make text comparable and offsets stable, not to erase evidence:

- Normalize `
` and `
` to `
`; collapse blank runs; trim trailing whitespace.
- Define whether offsets count Unicode code points, UTF-16 units, or bytes, and use the same rule in evidence spans and chunking.
- Remove NUL characters before computing offsets, and record the operation in the parser trace.
- Preserve original text and page images for review; normalized text is a derived view with its own digest.
- Do not silently repair dates, currencies, or OCR mistakes. Flag them with reason codes.

A realistic failure matrix:

| Failure | Detection | Required behavior |
|---|---|---|
| Scanned page has no text layer | Page render + OCR route | Route to OCR; record confidence and review low-confidence critical fields |
| Table spans a page break | Header/row geometry + page links | Carry caption/header across pages or mark table incomplete |
| Two-column order swapped | Reading-order model + layout blocks | Preserve block coordinates; do not flatten by naive y/x sort |
| Unexpected NUL in PDF text | Byte scan before normalization | Record count; strip before offsets; verify text digest |
| Parser version change | Manifest/version pin | Reprocess old evidence as new version, not overwrite old spans |
| Truncated OCR or parser output | Word/token count and page coverage warning | Mark partial; block downstream acceptance for missing pages |

A parser that reports only `"text": "...", "status": "ok"` cannot support any of these controls.

## Verification and review

Test the parser with at least five fixtures:

1. native-text page with a table;
2. scanned page with one low-confidence token;
3. rotated page;
4. table continuation across pages;
5. malformed/empty page.

For each fixture, assert stage status, warning code, page/token coverage, and whether the output is allowed to proceed to extraction. Record parser version, OCR engine/model version, and coordinate convention. A passing output must include warnings where warnings exist; silent success is a bug.

## Implementation notes: a parser manifest and replay test

Version the parser and every component that can change coordinates or text. A compact manifest makes replay possible:

```json
{
  "parserProfile": "commercial-policy-v3",
  "components": {
    "pdfText": {"name": "pdf-text", "version": "2.0.1"},
    "ocr": {"name": "ocr-engine", "version": "5.3.0", "language": "en"},
    "layout": {"name": "layout-model", "version": "1.2.0", "weightsSha256": "77aa..."},
    "table": {"name": "table-parser", "version": "0.9.4"}
  },
  "normalization": {"lineEndings": "LF", "offsetUnit": "unicode-code-points", "nulRemoval": true},
  "warningsPolicy": {"tablePageBreak": "link-or-warn", "lowOcrCriticalField": "review"}
}
```

Replay tests use deterministic fixtures and compare outputs against stored expectations:

1. parse fixture; assert page count, block count, table cell coordinates, warnings;
2. run with text layer vs forced OCR; assert warning/confidence differences;
3. change parser version and verify old evidence references remain pinned to old manifest;
4. run the same fixture twice and confirm identical normalized text digest (unless OCR nondeterminism is explicitly documented).

Do not hide nondeterminism. If an OCR or layout model is stochastic or version-dependent, record its weights/digest and evaluate critical-field stability across repeated runs. For document families where page geometry is essential, store both raw and normalized page images at a fixed DPI. The reviewer UI should use the same coordinate contract; otherwise bbox overlays point to the wrong region even when JSON values look plausible.

## Common mistakes and trade-offs

- Treating parser output as trusted plain text instead of a versioned evidence artifact.
- Sending all pages to OCR when a text layer exists; cost and error behavior differ.
- Using page images at different DPI than the coordinates expected by the reviewer UI.
- Letting a newer parser overwrite evidence referenced by earlier accepted assertions.
- Deduplicating pages or headers without tracking which original occurrence was cited.
- Optimizing parser latency before measuring critical-field coverage.

## Exercises with expected outcomes

1. Add a `PAGE_BREAK_TABLE` fixture to the parsing trace and define how continuation rows link to the page 1 header. **Expected:** downstream table extraction still resolves a candidate to the correct header and page coordinates.
2. Lower one OCR token confidence below threshold and change the output route. **Expected:** the critical field becomes `AMBIGUOUS` or enters review; the pipeline does not mark it `FOUND` with high confidence.
3. Compare two normalization settings that use different offset units. **Expected:** the trace records the convention and the evidence validator rejects mismatched spans.

## Summary

Parsing is where evidence integrity is won or lost. Route by family and modality, keep stage-level traces and warnings, preserve page/bbox/table coordinates, normalize without destroying originals, and block or flag low-quality pages before extraction. OCR and layout models help, but only an observable, versioned parser output gives the rest of the lifecycle something trustworthy to reason about.

## References

- **[RES-DONUT]** Kim et al., "OCR-free Document Understanding Transformer," https://arxiv.org/abs/2111.15664 (primary research/preprint; verify publication status).
- **[RES-LAYOUTLMV3]** Huang et al., "LayoutLMv3: Pre-training for Document AI with Unified Text and Image Masking," https://arxiv.org/abs/2204.08387 (primary research/preprint; verify publication status).
