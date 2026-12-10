# Lossless Chunking and Table Evidence

> **Example status:** The chunk and structural-cell records below are conceptual teaching views. Concrete companion inputs and proposals live in [`source/policy.txt`](../../../../examples/generic-insurance/source/policy.txt) and [`proposals.jsonl`](../../../../examples/generic-insurance/proposals.jsonl); [`contract.json`](../../../../examples/generic-insurance/contract.json) declares their code-point offset convention. Only [`verification.json`](../../../../examples/generic-insurance/verification.json) states which generation, tests, or integration checks actually ran.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- split canonical prose into deterministic, lossless sentence chunks;
- protect common punctuation patterns without pretending sentence segmentation is infallible;
- handle oversized sentences without silent truncation;
- preserve table, row, column, header-path, and cell evidence; and
- distinguish numeric parsing from unsupported currency inference.

This chapter uses immutable identities, NFC/LF text, and half-open spans from [Chapter 5](05-canonical-evidence.md). Chunking is deterministic evidence preparation, not semantic extraction.

## Why losslessness is an engineering requirement

A chunk is a processing window, not a new source. Dropped whitespace, skipped sentences, or isolated table values cannot be recovered downstream. Token limits never justify changing evidence.

Identical canonical input and configuration must produce identical chunks, and the declared coverage policy must account for every character. Determinism means repeatable output, not perfect linguistic boundaries; segmentation still needs adversarial fixtures [SYN-DEVELOPER-GUIDE].

## A deterministic sentence policy

Use a small, inspectable `sentence-greedy-0.1.0` policy:

1. Load canonical text by revision and canonical-text identity. Never rerun normalization inside the chunker.
2. Scan without rewriting text. Candidate terminators include `.`, `?`, and `!` when the configured grammar treats them as sentence-final.
3. Protect configured abbreviations, initials, decimals, money, dates, and clause references from false splits. Examples include `Dr.`, `A.`, `12.5`, `$2,500.50`, and `Section 4.2`.
4. Retain intervening spaces and line endings as source segments. A display may visualize them, but stored text is not trimmed.
5. Prefer paragraph or section boundaries, then greedily pack whole sentence segments up to a declared sequence budget.
6. If one sentence exceeds the budget, split only at safe punctuation or whitespace under the same versioned policy. If an unbroken token cannot fit, fail with its source range and required budget.
7. Emit exact text, half-open canonical ranges, coordinate unit, chunker/configuration versions, and content-derived stable IDs. Default overlap is zero.

Declare whether the token budget includes instructions, ontology context, and output reserve, and pin its tokenizer. Teacher and student comparisons receive identical chunk text even when their token counts differ; tokenization never alters evidence.

An oversized-sentence split changes only the partition, never the content. Every emitted piece must fit. If no safe partition satisfies the limit, emit `unchunkable_sentence` and stop that unit according to policy. **Never return a successful prefix as though it were the whole sentence.**

## Proving a lossless partition

For chunks sorted by canonical start under a full-document contiguous policy:

```text
chunk[0].start = 0
chunk[i + 1].start = chunk[i].end
concat(chunk[i].text for every i) = canonical_text
last(chunk).end = declared_unit_length(canonical_text)
```

Use the declared slicing unit; UTF-16 slicing must not split a surrogate pair. Selected-region extraction needs a coverage manifest listing included and excluded spans and reasons rather than an unqualified losslessness claim.

Assign each table region to either the prose serializer or table adapter, preventing omission and duplication. Generated Markdown is derived text, not original layout.

## Worked prose example

The companion’s coverage paragraph contains the following two sentences separated by one space, followed by LF:

```text
The insurer will pay the reasonable cost of emergency repairs to prevent further damage, up to $2,500 for any one occurrence. This limit does not apply where the damage results from an excluded cause.
```

The companion declares zero-based Unicode code-point offsets, with start inclusive and end exclusive. Because this passage is ASCII, its code-point and UTF-16 positions happen to be identical; that coincidence must not become a general conversion rule. The document-level segments are:

| Segment | Code-point span | Length | Content boundary |
|---|---|---:|---|
| Sentence 1 | `[190, 315)` | 125 | Ends at its full stop |
| Separator | `[315, 316)` | 1 | Space |
| Sentence 2 | `[316, 390)` | 74 | Ends at its full stop |
| Final separator | `[390, 391)` | 1 | LF |

Retain each following separator in its sentence segment or store separators separately; either convention is valid if it reconstructs the text. Evidence quotes can select `[190, 315)` and `[316, 390)` without separators. A conceptual chunk covering the paragraph is:

```json
{
  "chunk_id": "chunk:ct-policy-r1:190:391:sentence-greedy-0.1.0",
  "document_id": "synthetic-policy-v1",
  "revision_id": "synthetic-policy-v1",
  "canonical_text_id": "ct-policy-r1",
  "element_id": "coverage-wording-paragraph",
  "coordinate_unit": "unicode_code_points",
  "start": 190,
  "end": 391,
  "text": "The insurer will pay the reasonable cost of emergency repairs to prevent further damage, up to $2,500 for any one occurrence. This limit does not apply where the damage results from an excluded cause.\n",
  "chunker_version": "sentence-greedy-0.1.0",
  "overlap": "zero"
}
```

A content digest should additionally bind the ID to text and configuration. Position-only IDs are meaningful only within an immutable canonical identity; they are not portable across revisions.

## Tables require structural context

A numeric cell is not a self-contained fact. The companion schedule is:

| Benefit | Limit | Scope |
|---|---:|---|
| Temporary accommodation | $1,200 | any one occurrence |
| Debris removal | $500 | any one occurrence |

The value `$1,200` depends on the row *Temporary accommodation* and column *Limit*. It must not become the debris-removal value or an aggregate policy limit. A reading note separately says the schedule’s `Limit` column is a per-row maximum and states no aggregate limit; preserve that note for interpretation rather than relying on column order.

Preserve source-supplied table, row, column, and cell IDs where available. If derived IDs are necessary, generate them deterministically and label them as derived rather than pretending they came from the extractor [CE-REPO]. A complete cell-evidence record should retain:

- document revision, canonical-text identity, table ID, and source location;
- row ID and role (`header`, `data`, `footnote`, or another versioned role);
- column and cell IDs, exact cell quote, and canonical span where available;
- row-label cells and an ordered header path, including multi-level headers;
- caption, footnote, unit-row, and cross-page continuation links as candidates or resolved relations; and
- normalization status and separate evidence for units or currency.

The companion proposal for temporary accommodation cites the whole exact row at `[448, 501)`. The following teaching record makes its implicit cell and header context explicit; its structural IDs are derived examples:

```json
{
  "evidence_id": "table-ev-r1-accommodation-limit",
  "document_id": "synthetic-policy-v1",
  "revision_id": "synthetic-policy-v1",
  "canonical_text_id": "ct-policy-r1",
  "table_id": "derived:schedule-additional-benefits",
  "row_id": "derived:schedule-row-1",
  "row_role": "data",
  "column_id": "derived:limit-column",
  "cell_id": "derived:schedule-r1-limit",
  "row_evidence": {"start": 448, "end": 501, "exact": "Temporary accommodation | $1,200 | any one occurrence"},
  "row_label": {"start": 448, "end": 471, "exact": "Temporary accommodation"},
  "header_path": [{"start": 434, "end": 439, "exact": "Limit"}],
  "cell_text": "$1,200",
  "coordinate_unit": "unicode_code_points",
  "start": 474,
  "end": 480,
  "value_hint": {"normalized_value": "1200.00", "currency": "USD"},
  "currency_evidence": {"start": 158, "end": 171, "exact": "Currency: USD"},
  "normalization_status": "number_and_currency_supported"
}
```

The cell and header spans select their exact strings in `source/policy.txt`. Removing thousands separators to produce decimal string `"1200.00"` is declared normalization; it neither changes `cell_text` nor uses a binary float. The separate `Currency: USD` line supports USD here. In a variant without that line or another explicit rule, preserve `currency: null`. A dollar sign may denote USD, CAD, AUD, or another currency: **never invent `USD`**.

Preserve merged headers as ordered paths, and do not promote footnotes or continuations to data cells without review. If an exact cell span is unavailable, retain the structural reference and omit the span. Oversized rows require smaller structural records or explicit failure, never truncated columns presented as complete.

## Engineering guidance and verification

Before connecting a model, verify repeatable byte-identical chunks, lossless reconstruction, stable IDs, configuration-sensitive manifests, and exact ranges. Test true stops, protected patterns, emoji near offsets, empty input, and unbroken oversized tokens.

Independently test table quote/span equality, structural resolution, row roles, merged headers, footnotes, continuations, numeric datatypes, and currency evidence. Schema validity cannot decide what `$` means or whether a header is correct.

Keep manifests and evidence immutable, with typed diagnostics instead of failures disguised as empty output. These are engineering recommendations, not normative W3C behavior [SYN-ENGINE-GUIDE] [SYN-DEVELOPER-GUIDE]. Actual companion checks remain in [`verification.json`](../../../../examples/generic-insurance/verification.json).

## Common mistakes and trade-offs

| Mistake or trade-off | Risk | Preferred response |
|---|---|---|
| Split on every period | Names, decimals, and clauses fragment | Version protected patterns and test true stops |
| Trim chunks for neat display | Reconstruction and offsets fail | Store exact text; normalize only a view |
| Overlap by default | Duplicate proposals and harder accounting | Use zero overlap unless a measured need justifies otherwise |
| Truncate an oversized sentence | Source material disappears silently | Split safely or fail with a diagnostic |
| Flatten tables to values | Headers, units, and footnotes detach | Preserve structural evidence and rendering lineage |
| Infer USD from `$` | Unsupported semantic enrichment | Retain the raw value and require currency evidence |

Larger chunks reduce boundary ambiguity but increase model cost and can mix unrelated provisions. Smaller chunks improve focus but increase anaphora and cross-chunk context problems. Prefer faithful sentence/paragraph units and resolve references later rather than tuning boundaries to obtain a desired answer.

## Exercises

1. **Protect a decimal.** Add `The deductible is $250.50. This limit applies once.` to a fixture.  
   **Expected outcome:** the decimal point does not split the first sentence; its final full stop does. Reconstruction includes every character.
2. **Exceed the budget.** Configure a budget smaller than an unbroken token in an oversized sentence.  
   **Expected outcome:** an `unchunkable_sentence` diagnostic with source range and budget details, no truncated chunk, and no successful-completion claim for that unit.
3. **Remove currency context.** Parse the temporary-accommodation cell in a variant without `Currency: USD` or another currency rule.  
   **Expected outcome:** raw `$1,200`, decimal value `"1200.00"`, row/header context intact, and `currency: null`.
4. **Add different explicit evidence.** In that variant, add a source caption stating that all amounts are in Canadian dollars.  
   **Expected outcome:** a versioned rule may propose CAD with caption evidence; USD remains unsupported, and the prior revision is unchanged.

## Summary

Chunking is a deterministic partition of identified canonical text, not text cleanup. Lossless reconstruction, safe overflow behavior, and versioned sentence rules make model inputs auditable. Tables require row, header, column, and cell lineage in addition to quotes. Numeric parsing is not currency recognition; unsupported currency stays null, while explicit context such as the companion’s USD line is cited separately.

## References

- **[CE-REPO] — Contract and implementation evidence.** Content Extractor / SCEP, [`extraction_payload.proto`](https://github.com/synanton/content_extractor/blob/c58a097c3a6bb0744b3ea929a5a8a5512375d72e/java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_payload.proto), commit `c58a097c3a6bb0744b3ea929a5a8a5512375d72e`, branch `main`; source structure and evidence boundary.
- **[SYN-ENGINE-GUIDE] — Engineering recommendation.** [*Semantic Extraction and Ontology Interpretation Engine*](../../../../synanton/semantic-extraction-ontology-interpretation-engine-guide.md), especially deterministic chunking and table evidence requirements.
- **[SYN-DEVELOPER-GUIDE] — Illustrative implementation guidance.** [*Developer Guide: Semantic Extraction and Ontology Interpretation Engine*](../../../../synanton/semantic-extraction-ontology-interpretation-developer-guide.md), especially sentence overflow, lossless tests, and table normalization.

Source IDs resolve in [`knowledge-base/sources/source-catalog.jsonl`](../../../../knowledge-base/sources/source-catalog.jsonl).
