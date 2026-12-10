# Chunking and Table Evidence in Ontony

> **Evidence and example status:** Ontony behavior is **implemented/test-backed** at commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: source and tests exist, but this chapter did not execute them. The `108 / 1,228` table figure is a **recorded result**, not a reproduction or an accuracy score. Examples marked conceptual are **conceptual illustrations**, not additional Ontony schemas [ON-REPO].

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain Ontony’s deterministic sentence segmentation and greedy packing policy;
- preserve document-family partitions before chunks reach teacher or student workflows;
- distinguish code-point, UTF-16 code-unit, and UTF-8 byte coordinates;
- retain table, row, column, header, cell, and source-location evidence; and
- interpret the recorded table-extraction gate without overstating readiness.

Read Chapters 3 and 4 first. You should be comfortable with immutable canonical text, half-open spans, and the difference between evidence preparation and semantic extraction.

## Why chunking is an evidence boundary

Ontony’s chunker creates model-input windows; it does not perform OCR, inference, semantic or embedding chunking, training, or table flattening. Its output must remain reproducible from canonical text, a complete chunking configuration, and a pinned token counter. A chunk is never a new evidence authority [ON-REPO].

![Figure 5.1 — Chunking as an evidence boundary](../../shared/diagrams/build/v2-chunk-evidence-boundary.svg)

*Figure 5.1. Canonical text, partition, configuration, and tokenizer pin produce deterministic chunks with exact UTF-16 ranges and structured table metadata. Lossless or manifest-digest mismatch, `unbreakable_sentence`, and `family_partition_leak` fail closed rather than silently degrading evidence. Source: `shared/diagrams/v2-chunk-evidence-boundary.dot`.*

The implemented version is `ontony-sentence-chunking-0.1.0`, with manifest schema `ontony-chunk-manifest-0.1.0`. The default 8,192-token sequence budget reserves 512 tokens for prompt/context and 512 for output, leaving 7,168 document tokens. A 16,384-token configuration is supported as a controlled option, not as evidence that a particular model or GPU can process that sequence length.

## Deterministic segmentation and packing

The policy is deliberately inspectable:

1. Scan canonical text without rewriting it. Recognize ordinary and Unicode sentence terminators, closing punctuation, and following whitespace.
2. Suppress false stops for configured abbreviations, decimals, money, dates, initials, and numbered clauses or section references. Tests include `Acme Inc.`, `$1.50`, `J. Smith`, `No. 4.2`, and `section 4.2`.
3. Greedily pack whole units up to the document-token budget. Prefer a paragraph break once the current group reaches the configured fraction of that budget.
4. Recount the packed text: tokenization across sentence boundaries need not equal the sum of separate counts.
5. Split an oversized sentence first at semicolons or colons, then at whitespace. Record sentence identity, fragment index/count, and fallback reason. Fail with `unbreakable_sentence` when no safe split fits; never truncate.
6. Emit exact chunk text, absolute half-open UTF-16 ranges, configuration and manifest digests, tokenizer identity/revision, and content-derived chunk IDs. Non-zero sentence overlap is rejected by this version.

The default offline counter is a deterministic regular-expression counter for tests and dry runs. Adapters also exist for a local `tokenizer.json` and a locally available Hugging Face tokenizer. The default model-tokenizer pin is recorded, but using the fallback counter does not establish that the pinned model tokenizer was loaded. Teacher and student receive the same chunk text even if their token counts differ [ON-REPO].

For a prose-only contiguous fixture, verification should establish:

```text
concat(chunks in source order) == canonical_text
utf16_slice(canonical_text, chunk.start, chunk.end) == chunk.text
repeat(document, config, counter).manifest_digest == prior manifest_digest
```

Table regions need an explicit coverage policy as well; do not assume arbitrary overlapping caller-supplied regions form a safe partition.

## Family partitions come before chunks

`CanonicalDocument` distinguishes `source_family`, `document_family`, and `partition`. Every chunk inherits these values. `chunk_documents` builds a family-to-partition map and raises `family_partition_leak` if one document family appears in multiple partitions. This prevents a later chunk-level split from leaking related documents into train and holdout sets [ON-REPO].

The check does **not** discover related documents, assign near-duplicate families, or freeze a dataset. Family construction and the initial document-level partition remain upstream governance tasks. Put revisions, duplicates, shared templates, and related endorsements in one family unless the experiment explicitly tests revision generalization.

**Recorded result:** the 32-document chunking report describes 25 document families, 233 chunks at 8,192 tokens, and 117 at 16,384. It also says that no document family crossed partitions and that the candidate split was still not frozen. No structured table regions were supplied for those private PDFs. These are preserved run facts, not current corpus contents or independent verification [ON-REPO].

## The coordinate distinction is contractual

These Ontony/SCEP coordinate contracts must not be collapsed:

| Producer or contract | Canonical range convention |
|---|---|
| Ontony extraction assertions (`EvidenceRef`) | Half-open **Unicode code-point** offsets, `unicode_code_points` |
| Ontony chunk manifests and table extraction | Half-open **UTF-16 code-unit** offsets, `utf16_code_units` |
| SCEP canonical Markdown ranges | Half-open **UTF-16 code-unit** ranges into the normalized structural projection |
| SCEP Markdown original-source ranges | Half-open **UTF-8 byte** offsets into immutable source bytes |

Ontony’s extraction and chunking contracts both name `utf8-nfc-lf-v1`, but sharing a canonicalization label does not make their offset units interchangeable. SCEP’s Markdown profile uses NFC/LF canonical text and explicitly separates canonical ranges from original-source spans [ON-REPO] [CE-REPO].

For conceptual text `A😀B`, the coordinates differ as follows:

| Character | Code-point range | UTF-16 range |
|---|---:|---:|
| `A` | `[0, 1)` | `[0, 1)` |
| `😀` | `[1, 2)` | `[1, 3)` |
| `B` | `[2, 3)` | `[3, 4)` |

Thus `😀B` is `[1, 3)` in code points and `[1, 4)` in UTF-16 code units. ASCII examples hide this difference. An adapter must select or convert against the exact identified text, reject a range that splits a surrogate pair, and never repair a mismatch by relabeling the numbers. Original source bytes are a third coordinate space, not an intermediate through which canonical offsets should be guessed [CE-REPO].

## Table evidence is structural, not a flattened value

The chunker accepts `TableRegion` metadata containing a table ID, UTF-16 region, header-row count, rectangular rows, and optional caption. A `ChunkTable` preserves that structure and marks whether the chunk covers only part of the region. It does not invent cell-level semantics.

The separate `ontony-bbox-table-extraction-0.1.2` slice consumes Poppler `pdftotext -bbox-layout` word geometry together with layout text. It emits table, row, column, and cell IDs; page and bounding boxes; row roles; header paths; row labels; unit hints; numeric/type hints; and canonical UTF-16 spans. It performs no OCR or model calls [ON-REPO].

A numeric cell is eligible as evidence only when its context and location survive the gate:

- it belongs to a `data` row, not a caption, header, units, or descriptive row;
- a row label and non-empty ordered header path are present;
- its exact source span resolves against the identified canonical text; and
- ambiguous or unresolved matches remain rejected or quarantined.

A whitespace-normalized match is acceptable only when unique and ordered; `source_text` then retains the exact canonical substring while display `text` may contain normalized spacing. Extracted candidates and diagnostics remain visible. “Accepted” describes this evidence gate, not semantic correctness, ontology compatibility, or permission to train.

## Recorded table result and teacher-readiness warning

**Recorded result only:** the seven-document header-reconstruction report records **108 accepted numeric cells out of 1,228 total numeric cells**. The categories reconcile as 108 accepted data-row cells, 1,119 rejected data-row cells, and one numeric cell in a caption. The report states 8.8% accepted coverage [ON-REPO].

Do not turn this ratio into extraction precision, recall, table-detection accuracy, or semantic accuracy. It is a fail-closed coverage result on seven selected crop-insurance documents. The same report records zero detected unit rows, only two continuation candidates, and no ontology-compatibility evaluation. It explicitly concludes that the output is **not teacher-ready**. No teacher call, inference, training, or ontology activation is implied, and this chapter did not access the private manifests.

## Practical verification

At the pinned Ontony checkout, the focused source tests are:

```bash
python3 -m pytest -q tests/test_chunking.py tests/test_table_extraction.py
```

Expected outcome from the test design: deterministic reruns, exact UTF-16 slicing, protected punctuation, safe overflow failure, family-leak rejection, structured multi-level headers, ordered offset resolution, and bare-numeric diagnostics. **Execution status for this chapter: not run.** The existence of these tests is implementation evidence; it is not a fresh test result [ON-REPO].

For new fixtures, additionally test emoji before a span, combining characters, repeated cell text, ambiguous whitespace matches, cross-page candidates, empty input, and an unbroken oversized token. Verify exact `source_text` where normalized display text differs. Treat skipped private-data tests as “not evaluated,” never as proof that private files or rights are present.

## Common mistakes and trade-offs

| Mistake or trade-off | Consequence | Required response |
|---|---|---|
| Splitting at every period | Decimal and clause corruption | Version protected patterns and test true stops |
| Budgeting document text alone | Prompt/output overflow | Pin the complete sequence budget and tokenizer |
| Splitting families after chunking | Train/holdout leakage | Partition families upstream; inherit and validate |
| Reusing code-point spans as UTF-16 | Wrong quotes after supplementary characters | Convert explicitly or fail closed |
| Flattening a table into prose | Detached headers, units, and rows | Preserve structured regions and cell lineage |
| Accepting every resolved number | Context-poor pseudo-evidence | Apply data-row/header/row-label/span gates |
| Reporting 108/1,228 as quality | Misleading readiness claim | Preserve the recorded scope and blocked-teacher warning |

Larger chunks reduce boundary problems but increase cost and mix contexts. Smaller chunks focus extraction but increase anaphora and cross-chunk dependencies. Deterministic boundaries improve auditability, not linguistic perfection.

## Exercises and expected outcomes

1. **Supplementary character:** Place `😀` immediately before an evidence quote. Expected outcome: code-point and UTF-16 ranges differ by one; each resolves only under its declared slicer.
2. **Family leak:** Assign two revisions of one document family to train and holdout. Expected outcome: `family_partition_leak`; no corpus manifest is accepted.
3. **Oversized token:** Use a token longer than the complete document budget with no safe break. Expected outcome: `unbreakable_sentence`, not a successful truncated prefix.
4. **Repeated cell:** Resolve two identical values in source order, then request an earlier value after the cursor has advanced. Expected outcome: ordered matches succeed; backward recovery is unresolved rather than guessed.
5. **Headerless matrix:** Supply numeric cells without row labels or header paths. Expected outcome: candidates remain diagnostically visible but are ineligible as accepted numeric evidence or teacher input.

## Summary

Ontony’s chunker deterministically partitions identified canonical text, budgets complete sequences, and preserves family partitions and exact UTF-16 ranges. Table extraction adds structural and geometric evidence rather than flattening values. Extraction assertions instead use code-point spans, while SCEP distinguishes canonical UTF-16 ranges from original UTF-8 bytes. The recorded 108/1,228 result is a narrow fail-closed coverage report and an explicit teacher-readiness warning—not a quality benchmark.

## References

- **[ON-REPO] — Implemented/test-backed and recorded result.** Ontony, commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`, branch `research/task21-v04-semantic-audit`: [`ontony/chunking.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/ontony/chunking.py), [`ontony/table_extraction.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/ontony/table_extraction.py), [`ontony/extraction_contract.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/ontony/extraction_contract.py), [`tests/test_chunking.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/tests/test_chunking.py), and [`tests/test_table_extraction.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/tests/test_table_extraction.py). Recorded reports: [`TASK72_CORPUS_CHUNKING.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK72_CORPUS_CHUNKING.md) and [`TASK77_TABLE_HEADER_RECONSTRUCTION.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK77_TABLE_HEADER_RECONSTRUCTION.md); neither was reproduced here.
- **[CE-REPO] — Implemented/test-backed contract evidence.** Content Extractor / SCEP, commit `c58a097c3a6bb0744b3ea929a5a8a5512375d72e`: [`markdown-structure-and-source-coordinates.md`](https://github.com/synanton/content_extractor/blob/c58a097c3a6bb0744b3ea929a5a8a5512375d72e/docs/markdown-structure-and-source-coordinates.md), [`CanonicalRange.java`](https://github.com/synanton/content_extractor/blob/c58a097c3a6bb0744b3ea929a5a8a5512375d72e/java/extraction-spi/src/main/java/org/synanton/extraction/spi/model/CanonicalRange.java), and [`extraction_payload.proto`](https://github.com/synanton/content_extractor/blob/c58a097c3a6bb0744b3ea929a5a8a5512375d72e/java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_payload.proto). The protobuf permits typed coordinate units; the Markdown profile supplies the specific UTF-16 canonical and UTF-8 original-source behavior.
- **[SYN-DEVELOPER-GUIDE] — Illustrative implementation guidance.** [*Developer Guide: Semantic Extraction and Ontology Interpretation Engine*](../../../../synanton/semantic-extraction-ontology-interpretation-developer-guide.md), especially coordinate verification, sentence packing, and table-context checks. Its pseudocode is not a replacement for the executable Ontony contracts.

Source IDs resolve in the [source catalog](../../../../knowledge-base/sources/source-catalog.jsonl).
