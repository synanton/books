# Canonical Text, Revisions, and Evidence Coordinates

> **Example status:** Conceptual teaching records. The companion source is [`source/policy.txt`](../../../../examples/generic-insurance/source/policy.txt), and [`contract.json`](../../../../examples/generic-insurance/contract.json) declares its actual code-point convention. Parsing and execution status is recorded only in [`verification.json`](../../../../examples/generic-insurance/verification.json).

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish a document series, an immutable source revision, and a derived canonical text;
- define a reproducible NFC/LF canonicalization profile without confusing it with the original file;
- verify exact quotes against half-open spans in an explicitly declared coordinate unit;
- explain why UTF-8 byte offsets, UTF-16 code-unit offsets, and Unicode code-point indices differ; and
- revise a document without silently invalidating its evidence history.

You should understand the source-evidence boundary from earlier chapters. No PDF library or model is required for this chapter.

## Why canonical evidence matters

A citation is useful only if another process can retrieve the same source revision and evaluate the same characters. “Page 8” is not enough: extraction order, Unicode normalization, line endings, and revised files can all change the result. Conversely, a quotation copied into a proposal is not independent evidence unless its location and identity can be checked.

**Source fidelity** preserves the original artifact and extraction lineage. **Coordinate fidelity** makes a quote reproducible in a named representation. Neither establishes semantic correctness: a verified span can support the wrong interpretation. The Synanton guides treat these as engineering controls [SYN-ENGINE-GUIDE].

## Identity before text

Use three distinct identities:

| Object | Meaning | Recommended identity material |
|---|---|---|
| Document | A logical document series across revisions | A governed, persistent `document_id` |
| Source revision | One immutable artifact as received | Revision ID, digest of the exact source bytes, media type, receipt lineage |
| Canonical text | Text derived by a specific extraction and canonicalization process | Canonical-text ID, digest, extractor version, canonicalization profile/version |

A digest identifies content, not authorship or semantic acceptance. Compute the **source digest over original bytes before decoding or normalization** and a separate canonical-text digest over the canonical string’s UTF-8 encoding. Identical bytes can be deduplicated, but a digest alone does not assign submissions to a governed document series.

Source revisions are append-only. A replacement, corrected scan, or redaction is a new revision with new lineage; it is not an in-place edit. PROV-O supplies general provenance vocabulary for entities, activities, and agents, but it does not prescribe this digest or offset design [STD-PROV-O]. SCEP is the relevant Synanton source-contract boundary; compact JSON in this chapter is not a replacement `DocumentPayload` [CE-REPO].

## One explicit canonical profile

**Engineering recommendation:** for this demo, canonical text is produced once from extracted source text by a versioned `nfc-lf-v1` profile:

1. Apply Unicode Normalization Form C (NFC).
2. Replace CRLF and lone CR line endings with LF.
3. Preserve every other code point, including spaces, punctuation, and LF characters.
4. Insert structural separators only according to a deterministic, versioned extraction rule.
5. Hash and publish the result together with the extractor and profile identities.

Do not trim, collapse whitespace, change punctuation, case-fold, or repair spelling. Search transformations belong in separate derived indexes, preserving exact canonical evidence.

NFC/LF is a project choice, not an RDF or PROV-O requirement; the original remains available for inspection. “Exact quote” means **exact in the identified canonical text**, not byte-for-byte identical to the original. OCR and generated descriptions must be labeled as extracted or derived rather than silently promoted to original wording.

## Spans and coordinate systems

A half-open span is written `[start, end)`: `start` is included and `end` is excluded. Its length is `end - start` in the declared unit. Bounds must satisfy `0 <= start <= end <= text_length`; a nonempty evidence quote should also match `canonical_text.slice(start, end)` exactly. No ellipsis, whitespace cleanup, or splicing of separated passages is permitted.

Always name the unit:

- **UTF-8 bytes** count encoded octets. In the example below, `é` takes two bytes and `😀` takes four.
- **Unicode code points** count scalar values after canonicalization. Both `é` and `😀` count as one.
- **UTF-16 code units** count 16-bit units. `é` takes one; `😀` takes a surrogate pair and therefore two.

Python string indices normally count code points, while other contracts use UTF-16 units; neither is a UTF-8 byte position. UTF-16 slicing must not split a surrogate pair. The compact companion declares code-point offsets, whereas the worked record below deliberately uses UTF-16. Never mix their coordinates.

Original-source offsets are another matter. PDF object offsets, source-file byte offsets, extracted-character offsets, page geometry, and canonical spans can have different origins and ordering. NFC composition and line-ending conversion already change lengths; layout extraction can reorder or duplicate text. **Do not assume an original-source offset can always be converted to a canonical offset.** Conversion is permissible only through an explicit, versioned mapping whose round-trip behavior is verified for that span. If no exact mapping exists, retain the source locator and canonical evidence independently and mark the unavailable translation as unknown. Never estimate it from page coordinates or normalized length [SYN-DEVELOPER-GUIDE].

## Worked example: one quote, three coordinates

Suppose extracted text contains decomposed `e` followed by U+0301 and uses CRLF. After `nfc-lf-v1`, its canonical character view is:

```text
Café 😀
Pay $2,500 once.
```

The canonical string contains one LF after `😀` and one final LF. For the exact quote `Pay $2,500`, the coordinates are:

| Coordinate unit | Start | End | Half-open span |
|---|---:|---:|---|
| UTF-8 bytes | 11 | 21 | `[11, 21)` |
| UTF-16 code units | 8 | 18 | `[8, 18)` |
| Unicode code points | 7 | 17 | `[7, 17)` |

The quote has ten characters and ten UTF-16 units, but its start differs because the preceding `é` and emoji encode differently. A conceptual evidence record selects exactly one of these systems:

```json
{
  "evidence_id": "ev-r1-pay",
  "document_id": "generic-policy",
  "revision_id": "generic-policy-r1",
  "canonical_text_id": "ct-r1-nfc-lf-v1",
  "element_id": "paragraph-1",
  "coordinate_unit": "utf16_code_units",
  "start": 8,
  "end": 18,
  "exact_quote": "Pay $2,500"
}
```

Validation loads canonical text using `revision_id` and `canonical_text_id`, slices by UTF-16 units, and compares the result byte-for-byte with the UTF-8 encoding of `exact_quote`. It does not normalize either side during comparison.

## Revisions without evidence amnesia

If revision 2 changes `$2,500` to `$3,000`, retain `generic-policy-r1` and create `generic-policy-r2`. The source digest changes, and the changed canonical content receives a new canonical identity. Existing proposals continue to cite revision 1; new extraction produces new evidence and proposals for revision 2. A later interpretation can link the revisions without rewriting history.

Same-length edits still require new identities: unchanged offsets do not imply unchanged evidence. If another extractor produces different canonical text from the same source revision, create a new canonical identity and record the change. Preserve superseded and unresolved artifacts for audit.

## Engineering guidance and verification

Keep an evidence ledger separate from model output, containing all identities, structural element, coordinate unit, span, quote, and process versions. Page geometry is an additional locator, never an implicit conversion. Use atomic writes and digests so retries cannot overwrite different input under one identity.

A canonical-evidence implementation should establish that:

1. Repeating extraction and canonicalization with identical pinned inputs reproduces the canonical digest.
2. Every evidence reference resolves to the declared revision and structural element.
3. Every span is in bounds, aligned to valid text boundaries, and yields exactly its quote.
4. Tests cover ASCII, accented and combining characters, supplementary-plane characters, and mixed input line endings.
5. A missing source-to-canonical mapping fails closed rather than generating a synthetic original offset.
6. A revision change invalidates affected caches while preserving prior artifacts.

These are required checks, not a statement that they have run. Consult [`verification.json`](../../../../examples/generic-insurance/verification.json) for the companion’s recorded status [SYN-DEVELOPER-GUIDE].

## Common mistakes and trade-offs

| Failure or choice | Consequence | Better boundary |
|---|---|---|
| Hash normalized text as the “source file” | Original byte identity is lost | Hash source bytes and canonical text separately |
| Normalize during quote verification | Different canonical strings can appear to match | Compare the exact declared representation |
| Use host-language indices implicitly | Emoji and combining-character fixtures fail | Name and test the coordinate unit |
| Recompute all old spans after an edit | Historical citations silently change meaning | Create a revision and new evidence |
| Infer PDF offsets from canonical text | Fabricated source locations | Preserve an explicit unknown |
| Maximal normalization | Easier matching, weaker fidelity | Keep search normalization derived and reversible where possible |

NFC improves consistency but can compose source character sequences; retaining both source and canonical representations costs storage and mapping effort. That trade-off is preferable to pretending one representation satisfies every purpose.

## Exercises

1. **Calculate coordinates.** In the worked canonical string, find the span of `😀` in all three units.  
   **Expected outcome:** UTF-16 `[5, 7)`, code points `[5, 6)`, and UTF-8 bytes `[6, 10)`. The preceding space remains outside the quote.
2. **Make a same-length revision.** Replace `$2,500` with `$3,000`.  
   **Expected outcome:** a new source revision and canonical identity, new evidence for revision 2, and unchanged revision-1 history. Equal span lengths do not permit reuse of the old quote.
3. **Handle an unavailable mapping.** Given only the canonical UTF-16 span for `Pay` and a PDF page number, report its original PDF byte span.  
   **Expected outcome:** canonical `[8, 11)` is reportable; the original byte span is unknown without a verified mapping. No arithmetic estimate is emitted.

## Summary

Treat source bytes, immutable revisions, and canonical text as different objects. A versioned NFC/LF profile makes text reproducible, while exact quotes and half-open spans make citations checkable. Coordinates are meaningful only with a declared unit and text identity. Original-source mappings may be unavailable; preserving that uncertainty is part of evidence correctness. Append revisions rather than rewriting the past.

## References

- **[STD-PROV-O] — Normative standard.** W3C, [*PROV-O: The PROV Ontology*](https://www.w3.org/TR/prov-o/). General provenance vocabulary, not a canonicalization algorithm.
- **[CE-REPO] — Contract and implementation evidence.** Content Extractor / SCEP, [`extraction_payload.proto`](https://github.com/synanton/content_extractor/blob/c58a097c3a6bb0744b3ea929a5a8a5512375d72e/java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_payload.proto), commit `c58a097c3a6bb0744b3ea929a5a8a5512375d72e`, branch `main`; source-contract boundary.
- **[SYN-ENGINE-GUIDE] — Engineering recommendation.** [*Semantic Extraction and Ontology Interpretation Engine*](../../../../synanton/semantic-extraction-ontology-interpretation-engine-guide.md), especially canonical evidence preparation.
- **[SYN-DEVELOPER-GUIDE] — Illustrative implementation guidance.** [*Developer Guide: Semantic Extraction and Ontology Interpretation Engine*](../../../../synanton/semantic-extraction-ontology-interpretation-developer-guide.md), especially exact evidence verification and coordinate handling.

Source IDs resolve in [`knowledge-base/sources/source-catalog.jsonl`](../../../../knowledge-base/sources/source-catalog.jsonl).
