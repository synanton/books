# SCEP Document and Evidence Contracts

> **Baseline.** This chapter describes the actual Content Extractor protobuf and service at `c58a097c3a6bb0744b3ea929a5a8a5512375d72e`. Source and tests were inspected read-only; commands below were not independently executed for this book. Conceptual guide JSON is explicitly distinguished from literal SCEP.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- navigate `StructuredPayload`, `DocumentPayload`, and `ExtractionResult` without merging their roles;
- preserve payload-local element identity, source coordinates, canonical ranges, and execution lineage;
- use `ExtractionService` without coupling callers to parser or deployment topology;
- verify Markdown evidence claims while withholding unverified PDF and other-adapter claims.

Prerequisites are basic protobuf, half-open ranges, and content digests. No credentials, GPU, or live extraction service is needed for the review exercises.

## Why the envelope matters

SCEP’s central boundary is not “return some text.” It separates an immutable source object, an extraction operation, a versioned payload representation, structural elements, and several coordinate spaces. A consumer that collapses these layers can produce plausible citations that point to the wrong bytes or wrong normalized text.

**Implemented/test-backed:** at the pinned commit, the payload/service schemas and Markdown canonical-text/source-coordinate profile have source and tests [CE-REPO]. This does not establish equivalent evidence support for every declared media type.

## Three nested result objects

![Figure 3.1 — Nested SCEP result, payload, and document objects](../../shared/diagrams/build/v2-scep-result-envelope.svg)

*Figure 3.1. `ExtractionResult` wraps provenance, a compatibility flattened text, and the generic `StructuredPayload`; decoding it yields a `DocumentPayload` that preserves identity, source, elements, exact ranges, and projections. Element IDs remain payload-local. Source: `shared/diagrams/v2-scep-result-envelope.dot`.*

`ExtractionResult` is the service outcome for one item. `StructuredPayload` is the generic carrier, allowing inline bytes or object-storage reference. `DocumentPayload` is the decoded normalized document result; it is not simply a JSON field added directly to the RPC result. `PayloadDescriptor.schema_*` versions the representation independently of `processor_*`, so replacing a parser need not redefine the schema. Consumers should verify the payload digest and handle both content variants [CE-REPO].

Both `flattened_text` fields are compatibility projections derived from the structured payload and its `elements`, never a source reparse or a substitute for evidence and loss reporting.

## Identity is deliberately plural

`DocumentPayload.identity` contains `DocumentIdentity`: `document_id`, `document_class`, and `document_version`. `DocumentPayload.source` contains `SourceDescriptor`: media type, extensible source format, immutable source digest/version, URI, and filename. These fields respond to different questions from the caller-owned `content_ref_id` and the SCEP-owned `operation_id`.

Each `DocumentElement.id` is stable **within one payload**, exemplified by `p1-e07`. `child_ids` connect table or nested-list elements within that same payload; children also appear in the reading-order element list. An element ID is not a global document ID, Ontony entity ID, or GraphLab canonical ID. Persisting it without its payload, source, and extraction identity invites collisions.

Element types are structural, not semantic labels such as “insurance exclusion.” `ContentProvenance` separates embedded text, OCR, tagged structure, layout inference, generated content, and transcription; generated descriptions do not become source evidence by occupying an element field.

## Locations and canonical ranges are not interchangeable

A `DocumentElement` may carry legacy `ElementLocation` page/bounding-box data, typed `source_locations`, a `canonical_text_range`, and execution references. Keep them independent:

| Contract object | Coordinate/evidence space | Required interpretation |
|---|---|---|
| `SourceLocation.text_range` | Original source or an identified source text layer. | Half-open `[start,end)` with explicit offset unit, coordinate space, normalization, line endings, and text-layer identity where applicable. |
| `SourceLocation.pdf_geometry` | PDF page geometry. | Page, bounding box, coordinate system, unit, rotation, and optional transform; geometry does not prove a text range. |
| `SourceLocation.format_reference` | Format-specific reference. | Format and reference plus representation identity/digest where needed; opaque to generic consumers. |
| `CanonicalTextRange` | A derived canonical-text projection. | Half-open range with explicit unit and a complete `CanonicalTextIdentity`, including digest, encoding, source pins, execution, normalization, and projection contract. |
| `DocumentProjection` | A separate derived representation. | Format/contract version, digest, inline/reference content, outcome, and `LossReport`. |

Every `SourceLocation` also declares precision, reproducibility, and a `SourceBinding`. Binding origin remains the original document even when the location refers to a derived representation. **Engineering recommendation:** reject or quarantine a range whose identity is incomplete; never repair it by searching flattened text.

For the implemented Markdown profile, original-source ranges are half-open **UTF-8 byte** offsets, while canonical ranges are half-open **UTF-16 code-unit** offsets. Canonical text is NFC/LF-normalized structural text with `projection_id = canonical-text` and `contract_id = synanton.canonical-text`, version `1`. Comments and metadata preamble can remain as non-element, non-semantic segments [CE-REPO].

## Lineage is executable structure

`ExtractionProvenance` names a primary execution and a set of `ExtractionExecution` records. Each execution can pin extractor, engine, stage, and policy IDs/versions, outcome, parent links, quality, and opaque attributes. Parent links distinguish retry, fallback, input dependency, and merge. Elements reference their direct producers with `execution_ids`; merge contributors are discovered through `MERGE` links rather than copied indiscriminately.

Unset optional quality is unknown, not zero; `EXECUTION_ATTRIBUTION_UNKNOWN` is not `EXECUTION_ATTRIBUTION_NONE_KNOWN`. Elements in a partial or degraded result do not make the execution successful.

## The service boundary

`ExtractionService` is asynchronous by design: `SubmitExtraction`, `SubmitExtractionBatch`, `GetOperations`, `ListCompletedOperations`, `GetResult`, and `CancelOperation` cover the operational path. `ExtractSync` is for small interactive work but must use the same domain path and result model. Capacity and estimate calls are advisory; submission is authoritative. `GetCapabilities` reports supported media types and features, not workers, queues, hosts, or devices [CE-REPO].

The caller supplies tenant, idempotency key, caller-owned content reference, immutable object reference, declared media type, options, priority intent, and optional expiry. SCEP owns admission, routing, processor selection, scheduling, progress, feature states, and payload production. Reusing an idempotency key with the same request should return the same operation; changing the request under that key is invalid. `FeatureState` distinguishes applied, not applicable, unsupported, failed, and partial—requesting OCR is not evidence that OCR ran.

## The guide JSON is a conceptual projection

The developer guide labels its §4.2 example as a compact projection, not a replacement for `DocumentPayload` [SYN-DEVELOPER-GUIDE]. The distinction is mechanical, not stylistic:

| Illustrative guide shape | Actual protobuf requirement |
|---|---|
| `document.document_id`, `revision_digest` | Root `identity.document_id` and a separate `source` descriptor; no guide wrapper is literal SCEP. |
| `element_id`, `element_type: PARAGRAPH` | `DocumentElement.id` and enum `ELEMENT_PARAGRAPH`. |
| `start_utf16`, `end_utf16` | `canonical_text_range.unit = OFFSET_UNIT_UTF16_CODE_UNIT`, plus `start`, `end`, and full canonical identity. |
| `provenance.extractor`, `extractor_version` | `ExtractionProvenance.executions[]` with execution IDs and extractor/engine/stage/policy fields. |
| `canonical_text_identity` string | Structured `CanonicalTextIdentity`, not an opaque standalone alias. |

An adapter may publish a guide-like projection only under its own versioned contract and checked mappings. Guide JSON pasted into a SCEP client becomes a parallel schema; its PDF-flavored example is not evidence for PDF canonical ranges.

## Markdown support and the adapter boundary

The current Markdown implementation parses headings, paragraphs, nested lists, code blocks, and pipe-table hierarchy; it emits verified original-byte source spans, canonical projection identity/ranges, and execution/projection mapping in the documented profile [CE-REPO]. Tests cover CRLF bytes, supplementary Unicode, malformed UTF-8, missing source identity, table nesting, and canonical ranges. This is the strongest adapter evidence in the pinned baseline.

PDF is different. An OpenDataLoader PDF adapter and structural tests exist, but the current canonical-evidence document explicitly excludes PDF canonical ranges and source-byte translation. The adapter-readiness assessment also separates provider capability, emitted fields, and verified correspondence. Therefore: **Implemented/test-backed for specific PDF structural behavior; unverified for PDF canonical ranges and the newer evidence-field profile.** Other Tika text-like extraction and reserved audio/image/video payloads likewise do not inherit Markdown’s evidence guarantee. No Ontony- or GraphLab-specific live handoff API was found in the inspected baseline.

## Worked evidence check

Suppose a Markdown heading contains one supplementary Unicode character. That character occupies four UTF-8 bytes, two UTF-16 code units, and one Unicode code point. A reviewer slices the immutable source bytes using the emitted source range and independently recomputes the canonical projection and digest. The canonical range is then applied to canonical text using UTF-16 semantics—not Python code-point indexing and not source-byte slicing.

Expected outcome: raw and canonical slices match their declared representations, all source/canonical digests and execution pins agree, and mixing units fails the check. The test proves coordinate integrity, not that a downstream insurance assertion is semantically supported.

## Practical verification and review

At the pinned Content Extractor checkout, a reviewer can run:

```bash
./gradlew :java:extraction-contract:test :java:adapter-document-text:test
```

**Expected outcome:** `BUILD SUCCESSFUL`, including schema/service contract tests and Markdown adapter tests. **Execution status:** not run for this chapter; the chapter’s status is *Reviewed against implementation version*. In particular, `ExtractionServiceContractTest` uses an in-process mock plane, so its success would demonstrate generated-stub and contract behavior, not a deployed extraction cluster.

Then perform four manual gates:

1. Decode the payload and verify schema, processor, payload digest, and inline/reference handling.
2. Check every child/execution reference and ensure all IDs remain scoped to their payload or provenance collection.
3. Recompute raw/canonical slices under their declared units, normalization, and digests; require unavailable evidence to stay unavailable.
4. Inspect `FeatureState`, projection outcome, loss report, and partial quality before accepting the result. Expected outcome: no silent success, fabricated range, or reparsing fallback.

## Common mistakes and trade-offs

- **Schema equals adapter:** reserved messages and enum values make representations extensible, not providers complete.
- **One offset convention:** compact but wrong across UTF-8 bytes, UTF-16 units, and code points.
- **Generated text as evidence:** provenance must remain visible even when generated text is useful downstream.
- **Inline-only clients:** simpler initially, but large results legitimately use object references.
- **Strict completeness versus useful partial output:** partial payloads preserve value, but only if missing evidence and quality are not defaulted to success.
- **Canonical projection as original source:** canonicalization improves consistency while deliberately changing representation; both identities must survive.

## Exercises with expected outcomes

1. Map the guide’s `element_id` into a protobuf builder. **Expected:** `DocumentElement.id`, with no claim of global identity.
2. Receive a canonical range with UTF-16 units but no `CanonicalTextIdentity`. **Expected:** unavailable/invalid evidence and fail-closed handling, not a best-effort flattened-text search.
3. Request OCR on a digital Markdown document. **Expected:** an explicit state such as `FEATURE_NOT_APPLICABLE`, not inferred OCR success from a request flag.
4. Compare Markdown and PDF claims. **Expected:** Markdown canonical/source-coordinate behavior is implemented/test-backed; PDF structural support does not promote PDF canonical ranges to verified status.
5. Design an Ontony-facing adapter. **Expected:** a separately versioned mapping that validates source/canonical identities and performs explicit unit conversion or preserves an unavailable translation; no live integration claim.

## Summary

SCEP’s value lies in preserving distinctions: result versus payload, source versus projection, payload-local versus global identity, typed source location versus canonical range, and request versus actual feature outcome. Markdown has a concrete tested evidence profile at the pinned commit. PDF and other adapters must be assessed field by field. Guide JSON is a teaching projection; the protobuf files are the literal SCEP authority.

## References

- **[CE-REPO]** Content Extractor / SCEP, commit `c58a097c3a6bb0744b3ea929a5a8a5512375d72e`: `java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_payload.proto`; `java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_service.proto`; `doc/canonical-text-evidence.md`; `docs/markdown-structure-and-source-coordinates.md`; `doc/markdown-platform-parity.md`; `doc/proposals/adapter-readiness-assessment-v1.md`; and contract/adapter tests under `java/extraction-contract/src/test/` and `java/adapter-document-text/src/test/`.
- **[SYN-DEVELOPER-GUIDE]** *Developer Guide: Semantic Extraction and Ontology Interpretation Engine*, local source `synanton/semantic-extraction-ontology-interpretation-developer-guide.md` in this book workspace, §§1 and 4.2. The guide explicitly labels its JSON examples conceptual and non-normative.
