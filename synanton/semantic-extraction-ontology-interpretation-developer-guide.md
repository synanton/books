# Developer Guide: Semantic Extraction and Ontology Interpretation Engine

**Companion to:** *Semantic Extraction and Ontology Interpretation Engine Guide*  
**Audience:** Developers implementing Ontony, GraphLab adapters, SCEP consumers, validators, and Synanton Platform orchestration  
**Status:** Implementation-oriented design guide; examples are illustrative, not new normative contracts  
**Primary objective:** Build a reproducible pipeline that transforms canonical document evidence into source-grounded semantic proposals, interprets those proposals against a versioned ontology, validates them, and hands eligible assertions to GraphLab without losing provenance.

---

## 1. How to use this guide

The companion architecture guide explains the concepts and design rationale. This document turns those concepts into developer workflows and concrete transformations.

It provides:

- A reference pipeline and component boundaries.
- Two worked document examples: prose clauses and a table.
- Example transformations from source evidence to chunks, semantic proposals, ontology interpretations, validation reports, and GraphLab handoff records.
- Pseudocode for the main processing stages.
- Error handling, reproducibility, testing, and implementation sequencing.

The JSON examples are **conceptual payloads**. They must be reconciled with the existing versioned SCEP, Ontony, and GraphLab contracts before implementation. Do not copy these examples into production as an unversioned parallel schema.

### 1.1 Non-goals

This guide does not authorize or prescribe:

- New model downloads, teacher API calls, inference, GPU jobs, or fine-tuning.
- Processing documents whose rights or processing permissions have not been established.
- Automatic promotion of teacher outputs to gold labels.
- Automatic ontology activation or graph identity merges.
- Replacing SCEP with a new document-extraction contract.
- Making GraphLab depend on Ontony's internal classes or implementation.

---

## 2. Target architecture and ownership

<pre>
                         ┌─────────────────────────────┐
                         │ Source documents             │
                         │ PDF / HTML / DOCX / etc.     │
                         └──────────────┬──────────────┘
                                        │
                                        ▼
                         ┌─────────────────────────────┐
                         │ Content Extractor / SCEP    │
                         │ canonical text + structure  │
                         │ source locations + lineage  │
                         └──────────────┬──────────────┘
                                        │ DocumentPayload
                                        ▼
                         ┌─────────────────────────────┐
                         │ Ontony: evidence adapter    │
                         │ identity/offset validation  │
                         └──────────────┬──────────────┘
                                        │
                                        ▼
                         ┌─────────────────────────────┐
                         │ Deterministic chunker       │
                         │ sentence-based, lossless    │
                         └──────────────┬──────────────┘
                                        │ CanonicalChunk[]
                                        ▼
                         ┌─────────────────────────────┐
                         │ Semantic proposal extractor │
                         │ source meaning, not target  │
                         │ ontology commitment         │
                         └──────────────┬──────────────┘
                                        │ SemanticProposal[]
                                        ▼
                         ┌─────────────────────────────┐
                         │ Entity/reference resolution │
                         │ source-local, conservative  │
                         └──────────────┬──────────────┘
                                        │
                                        ▼
                         ┌─────────────────────────────┐
                         │ Ontology slice retrieval    │
                         │ bounded + versioned         │
                         └──────────────┬──────────────┘
                                        │ OntologySlice
                                        ▼
                         ┌─────────────────────────────┐
                         │ Ontology interpretation    │
                         │ candidate mappings + reason │
                         └──────────────┬──────────────┘
                                        │ Interpretation[]
                                        ▼
                         ┌─────────────────────────────┐
                         │ Deterministic validation    │
                         │ evidence + schema + ontology│
                         └──────────────┬──────────────┘
                                        │
                           ┌────────────┴────────────┐
                           ▼                         ▼
                 ┌──────────────────┐      ┌──────────────────┐
                 │ Review / ontology│      │ Eligible accepted│
                 │ gap / abstention│      │ assertion records│
                 └──────────────────┘      └─────────┬────────┘
                                                     │
                                                     ▼
                                          ┌────────────────────┐
                                          │ GraphLab adapter   │
                                          │ occurrences, IDs,  │
                                          │ candidate/trusted  │
                                          │ graph projections  │
                                          └────────────────────┘
</pre>

### 2.1 Component responsibility

| Component | Owns | Must not own |
|---|---|---|
| SCEP / Content Extractor | Canonical document evidence, source structure, element identity, locations, extraction provenance | Ontology meaning or graph identity |
| Ontony evidence adapter | SCEP contract validation, explicit offset/reference mapping | Reconstructing source text from PDFs when SCEP already supplies it |
| Ontony chunker | Versioned deterministic chunk policy | Semantic interpretation |
| Semantic extractor | Source-level mentions, statement kind, relation phrase, qualifiers, evidence references | Forced target ontology mapping |
| Entity resolver | Conservative source-local reference candidates | Global identity commitment |
| Ontology interpreter | Versioned mapping proposals against a bounded ontology slice | Graph canonical identity |
| Validator | Deterministic integrity and conformance checks | Guessing missing meaning |
| GraphLab | Evidence occurrences, canonical assertion identity, graph identity, reversible merge history, retrieval | Ontony model internals or source text reconstruction |
| Platform | Orchestration, lifecycle, policy, approvals, configuration | Duplicating project-specific domain logic |

---

## 3. Core data flow and invariants

Every pipeline stage should consume immutable, versioned inputs and produce a versioned artifact. The pipeline should be restartable from any persisted stage output.

### 3.1 Required invariants

1. **Source fidelity:** extracted evidence text is not silently normalized, paraphrased, or rewritten.
2. **Coordinate fidelity:** every span declares its coordinate system; UTF-16 offsets are not interchangeable with UTF-8 byte offsets or code-point indices.
3. **Lineage:** every proposal resolves to a document revision, canonical text identity, chunk, and one or more evidence occurrences.
4. **Stage separation:** semantic extraction does not need to decide the target ontology predicate.
5. **Ontology pinning:** every interpretation records ontology ID, version, and content digest.
6. **Fail-closed validation:** missing or mismatched evidence/ontology references do not become accepted assertions.
7. **Reversibility:** proposals, mappings, corrections, human decisions, and graph identity changes are append-only or versioned.
8. **Determinism where possible:** chunking, hashing, schema validation, evidence checks, ontology constraints, and adapters are deterministic.
9. **Model isolation:** model output is untrusted data; it cannot invoke tools, modify files, or change graph state.
10. **Same source input:** teacher/student comparisons use the same canonical chunk content, even if their tokenizers count tokens differently.

### 3.2 Version bundle

A run manifest should pin at least:

```json
{
  "pipeline_id": "ontony-semantic-pipeline",
  "pipeline_version": "0.1.0",
  "scep_contract_version": "resolved-from-input",
  "chunker": {
    "id": "sentence-greedy",
    "version": "0.1.0",
    "config_digest": "sha256:..."
  },
  "semantic_contract": {
    "id": "semantic-proposal",
    "version": "0.1.0",
    "schema_digest": "sha256:..."
  },
  "ontology": {
    "id": "insurance-policy",
    "version": "0.1.0",
    "digest": "sha256:..."
  },
  "ontology_retriever": {
    "id": "bounded-slice",
    "version": "0.1.0",
    "config_digest": "sha256:..."
  },
  "interpreter": {
    "id": "insurance-interpreter",
    "version": "0.1.0"
  },
  "validator": {
    "id": "semantic-validator",
    "version": "0.1.0"
  },
  "model": {
    "provider": "local-or-approved-provider",
    "model_id": "pinned-model-id",
    "revision": "immutable-revision-or-null"
  }
}
```

The manifest is an example of the information to pin, not a declaration that these exact version identifiers already exist.

---

## 4. Worked example A: a prose insurance clause

This example demonstrates the central separation between source meaning and ontology mapping.

### 4.1 Source document excerpt

Assume a rights-cleared policy document contains the following exact paragraph:

> The insurer will pay the reasonable cost of emergency repairs to prevent further damage, up to $2,500 for any one occurrence. This limit does not apply where the damage results from an excluded cause.

This paragraph contains at least two distinct semantic statements:

1. An operative grant/payment provision with a monetary limit.
2. A limitation/exception relationship involving an excluded cause.

Do not collapse them into one triple. The second sentence modifies the scope of the first provision and needs its own evidence.

### 4.2 SCEP evidence (conceptual projection)

SCEP remains the authoritative source contract. The following is a compact **projection** to show the fields the Ontony adapter needs; it is not a proposed replacement for `DocumentPayload`.

```json
{
  "document": {
    "document_id": "policy-demo-001",
    "revision_digest": "sha256:doc-revision-digest",
    "canonical_text_identity": "scep-text-identity-001"
  },
  "elements": [
    {
      "element_id": "paragraph-17",
      "element_type": "PARAGRAPH",
      "text": "The insurer will pay the reasonable cost of emergency repairs to prevent further damage, up to $2,500 for any one occurrence. This limit does not apply where the damage results from an excluded cause.",
      "location": {
        "page": 8
      },
      "canonical_text_range": {
        "start_utf16": 1200,
        "end_utf16": 1385
      }
    }
  ],
  "provenance": {
    "extractor": "content-extractor",
    "extractor_version": "pinned-version",
    "source_sha256": "sha256:source-pdf-digest"
  }
}
```

**Adapter requirements:**

- Validate the SCEP contract and document digest.
- Retain the original element ID and canonical text identity.
- Do not infer the shown offsets from this example. In production, use the actual SCEP canonical text/range mapping.
- If an offset cannot be mapped exactly into Ontony's evidence coordinate system, preserve the SCEP reference and mark the translated span unavailable. Never guess.

### 4.3 Deterministic chunk

For this short paragraph, the chunker may produce one chunk:

```json
{
  "chunk_id": "chunk-policy-demo-001-00017",
  "document_id": "policy-demo-001",
  "document_revision_digest": "sha256:doc-revision-digest",
  "canonical_text_identity": "scep-text-identity-001",
  "chunker_version": "sentence-greedy-0.1.0",
  "text": "The insurer will pay the reasonable cost of emergency repairs to prevent further damage, up to $2,500 for any one occurrence. This limit does not apply where the damage results from an excluded cause.",
  "source_ranges": [
    {
      "element_id": "paragraph-17",
      "start_utf16": 1200,
      "end_utf16": 1385
    }
  ]
}
```

The chunk's `text` must be a verbatim slice of canonical text. The range shown is illustrative. A real implementation should include a deterministic chunk digest computed from the exact content and chunking provenance.

### 4.4 Semantic proposal extraction

The extraction stage should produce source-level meaning. It should not need to know that the target ontology contains a class named `Coverage`.

Illustrative JSONL output (one JSON object per line):

```jsonl
{"proposal_id":"prop-001","chunk_id":"chunk-policy-demo-001-00017","statement_kind":"grant","subject":{"mention_id":"m-insurer","surface":"The insurer","role":"actor"},"relation":{"surface":"will pay","candidate_meaning":"pays_or_reimburses"},"object":{"kind":"literal_or_cost-concept","surface":"the reasonable cost of emergency repairs","role":"payment_basis"},"polarity":"positive","modality":"obligation_or_commitment","attribution":{"surface":"The insurer","role":"obligated_party"},"qualifiers":[{"kind":"purpose","surface":"to prevent further damage","evidence_ids":["ev-001"]},{"kind":"monetary_limit","value_surface":"$2,500","scope_surface":"for any one occurrence","evidence_ids":["ev-001"]}],"evidence_ids":["ev-001"],"status":"proposed"}
{"proposal_id":"prop-002","chunk_id":"chunk-policy-demo-001-00017","statement_kind":"exception","subject":{"mention_id":"m-limit","surface":"This limit","role":"modified_provision"},"relation":{"surface":"does not apply where","candidate_meaning":"not_applicable_under_condition"},"object":{"kind":"condition","surface":"the damage results from an excluded cause"},"polarity":"negative","modality":"asserted","qualifiers":[],"evidence_ids":["ev-002"],"status":"proposed"}
```

Evidence ledger:

```json
[
  {
    "evidence_id": "ev-001",
    "element_id": "paragraph-17",
    "exact_quote": "The insurer will pay the reasonable cost of emergency repairs to prevent further damage, up to $2,500 for any one occurrence.",
    "start_utf16": 1200,
    "end_utf16": 1324
  },
  {
    "evidence_id": "ev-002",
    "element_id": "paragraph-17",
    "exact_quote": "This limit does not apply where the damage results from an excluded cause.",
    "start_utf16": 1325,
    "end_utf16": 1385
  }
]
```

The quotes and spans are examples. The production evidence adapter must compute and verify them against the exact canonical source string. The second sentence's subject, “This limit”, is a reference that may need source-local resolution to the monetary limit in the first sentence. Preserve that reference instead of inventing a new subject.

### 4.5 Source-local reference resolution

A conservative resolver may create a candidate link:

```json
{
  "reference_id": "ref-001",
  "mention_id": "m-limit",
  "candidate_target": "qualifier:monetary-limit-in-prop-001",
  "resolution_method": "adjacent_sentence_anaphora",
  "evidence_ids": ["ev-001", "ev-002"],
  "status": "candidate"
}
```

This is not a global entity identity decision. It is a local discourse link with explicit provenance. If multiple antecedents are plausible, keep it unresolved.

### 4.6 Retrieve a bounded ontology slice

For the two proposals, retrieve only relevant ontology elements, for example:

```json
{
  "ontology_id": "insurance-policy",
  "version": "0.1.0",
  "digest": "sha256:ontology-digest",
  "slice_id": "slice-payment-limits-001",
  "classes": [
    {"id": "ins:Insurer", "definition": "An entity that underwrites or provides insurance."},
    {"id": "ins:PolicyProvision", "definition": "A provision of an insurance policy."},
    {"id": "ins:MonetaryLimit", "definition": "A monetary cap on a defined obligation or benefit."},
    {"id": "ins:ExcludedCause", "definition": "A cause for which the policy does not provide the specified benefit."}
  ],
  "relations": [
    {"id": "ins:hasObligatedParty", "domain": "ins:PolicyProvision", "range": "ins:Insurer"},
    {"id": "ins:hasMonetaryLimit", "domain": "ins:PolicyProvision", "range": "ins:MonetaryLimit"},
    {"id": "ins:limitedByCondition", "domain": "ins:PolicyProvision", "range": "ins:Condition"}
  ]
}
```

The example IDs and definitions are placeholders. Real slices must be generated from the pinned ontology and carry its digest.

### 4.7 Ontology interpretation

The interpreter proposes mappings while preserving source terms:

```json
{
  "interpretation_id": "int-001",
  "proposal_id": "prop-001",
  "ontology": {
    "id": "insurance-policy",
    "version": "0.1.0",
    "digest": "sha256:ontology-digest",
    "slice_id": "slice-payment-limits-001"
  },
  "mapping": {
    "subject_class": "ins:PolicyProvision",
    "relation_id": "ins:hasObligatedParty",
    "object_class": "ins:Insurer",
    "qualifier_mappings": [
      {
        "source_kind": "monetary_limit",
        "target_id": "ins:hasMonetaryLimit",
        "status": "candidate"
      }
    ]
  },
  "rationale": "The source describes an insurer commitment within a policy provision and a monetary cap. The exact payment basis remains represented by the source-level proposal.",
  "alternatives": [],
  "outcome": "mapped_candidate"
}
```

Notice that the source proposal's `will pay` is not automatically equated to a target predicate simply because a nearby ontology relation exists. The example mapping is deliberately a candidate; the actual ontology may require a different representation or a richer n-ary assertion model.

For `prop-002`, the interpreter may return:

```json
{
  "interpretation_id": "int-002",
  "proposal_id": "prop-002",
  "ontology": {
    "id": "insurance-policy",
    "version": "0.1.0",
    "digest": "sha256:ontology-digest",
    "slice_id": "slice-payment-limits-001"
  },
  "mapping": {
    "relation_id": "ins:limitedByCondition",
    "object_class": "ins:Condition"
  },
  "rationale": "The sentence states a condition under which the previously mentioned limit does not apply. The anaphoric link to the limit is still a source-local candidate.",
  "outcome": "needs_review",
  "unresolved_references": ["ref-001"]
}
```

Do not mark this interpretation accepted until the reference and the ontology's intended exception semantics are validated.

### 4.8 Validation report

```json
{
  "validation_id": "val-001",
  "proposal_id": "prop-001",
  "interpretation_id": "int-001",
  "checks": [
    {"check_id": "schema.valid", "status": "pass"},
    {"check_id": "evidence.quote_exact", "status": "pass"},
    {"check_id": "evidence.subject_supported", "status": "pass"},
    {"check_id": "evidence.relation_supported", "status": "pass"},
    {"check_id": "evidence.qualifier_supported", "status": "pass"},
    {"check_id": "ontology.ids_exist", "status": "pass"},
    {"check_id": "ontology.domain_range", "status": "pass"},
    {"check_id": "ontology.mapping_reviewed", "status": "not_evaluated"}
  ],
  "disposition": "needs_review",
  "reasons": ["Ontology mapping has not yet been adjudicated."]
}
```

The distinction matters: passing deterministic checks does not automatically mean the mapping is semantically correct. If policy requires human adjudication for a mapping class, the disposition remains `needs_review`.

---

## 5. Worked example B: a table value

Tables require explicit structural evidence. A number without its header path and row context is not a meaningful fact.

### 5.1 Source table

Assume a source document contains:

| Coverage option | Per occurrence limit | Deductible |
|---|---:|---:|
| Emergency repair | $2,500 | $250 |
| Debris removal | $1,000 | $100 |

A cell containing `$2,500` is not sufficient by itself. Its meaning depends on:

- The table identity.
- The row identity (`Emergency repair`).
- The column identity (`Per occurrence limit`).
- The header path.
- The unit/currency evidence.
- The cell's exact source location and text span.

### 5.2 SCEP table structure

SCEP should preserve the table, row, cell, and source-location identities. The following is a compact consumer-side projection:

```json
{
  "table_id": "table-8-1",
  "element_id": "table-8-1",
  "rows": [
    {
      "row_id": "row-1",
      "row_role": "header",
      "cells": [
        {"cell_id": "c-1-1", "column_id": "col-1", "text": "Coverage option"},
        {"cell_id": "c-1-2", "column_id": "col-2", "text": "Per occurrence limit"},
        {"cell_id": "c-1-3", "column_id": "col-3", "text": "Deductible"}
      ]
    },
    {
      "row_id": "row-2",
      "row_role": "data",
      "cells": [
        {"cell_id": "c-2-1", "column_id": "col-1", "text": "Emergency repair"},
        {"cell_id": "c-2-2", "column_id": "col-2", "text": "$2,500"},
        {"cell_id": "c-2-3", "column_id": "col-3", "text": "$250"}
      ]
    }
  ]
}
```

Production adapters should use the actual SCEP element hierarchy and the versioned table evidence contract. Do not synthesize stable row/cell identities from visual order if SCEP already supplies them.

### 5.3 Ontony table evidence record

A normalized evidence record can expose the contextual chain to downstream extraction:

```json
{
  "evidence_id": "table-evidence-001",
  "document_id": "policy-demo-002",
  "document_revision_digest": "sha256:table-doc-digest",
  "table_id": "table-8-1",
  "row_id": "row-2",
  "column_id": "col-2",
  "cell_id": "c-2-2",
  "row_role": "data",
  "row_label": "Emergency repair",
  "header_path": ["Per occurrence limit"],
  "cell_text": "$2,500",
  "value_hint": {
    "raw_value": 2500,
    "currency": "USD",
    "currency_evidence": "explicit-symbol"
  },
  "location": {
    "page": 8,
    "bbox": [72.0, 210.0, 180.0, 230.0]
  },
  "canonical_text_span": {
    "start_utf16": 4500,
    "end_utf16": 4506
  },
  "evidence_status": "accepted"
}
```

The currency normalization is allowed only if the extraction policy explicitly defines `$` as USD for this source/jurisdiction. If `$` is ambiguous in the source context, preserve the literal `$2,500` and leave normalized currency unresolved. Do not silently add USD.

### 5.4 Table semantic proposal

```json
{
  "proposal_id": "table-prop-001",
  "statement_kind": "declaration",
  "subject": {
    "surface": "Emergency repair",
    "role": "coverage_option"
  },
  "relation": {
    "surface": "Per occurrence limit",
    "candidate_meaning": "has_limit"
  },
  "object": {
    "kind": "monetary_literal",
    "surface": "$2,500",
    "normalized_value": 2500,
    "currency": null
  },
  "qualifiers": [
    {
      "kind": "scope",
      "surface": "per occurrence"
    }
  ],
  "evidence_ids": ["table-evidence-001"],
  "status": "proposed"
}
```

This proposal deliberately leaves currency `null`. The table cell shows a dollar sign, but whether that denotes USD, CAD, AUD, or another currency must be established by source-level evidence or a documented source rule.

### 5.5 Table validation rules

A table-value validator should reject or quarantine a candidate when:

- The cell is not a data row.
- The header path is missing or ambiguous.
- The row label is missing when required to identify the subject.
- The cell's source span cannot be verified.
- The cell is a caption, footnote, unit row, or descriptive row rather than a data value.
- A numeric value is extracted without its associated header and row context.
- A normalized unit/currency is not supported by source evidence or an explicit source policy.
- Cross-page continuation is only a candidate and has not been resolved.

A table candidate with incomplete context remains in diagnostics; it must not be silently promoted to a complete assertion.

---

## 6. Implementation patterns

### 6.1 Suggested package boundaries

One possible Python package layout for an Ontony implementation:

```text
ontony/
  contracts/
    scep_refs.py             # typed references/projections; no duplicate SCEP schema
    chunks.py
    semantic_proposal.py
    interpretation.py
    validation.py
  evidence/
    adapter.py               # SCEP -> Ontony evidence references
    offsets.py               # explicit coordinate conversion and verification
    quotes.py                # exact quote/span checks
    tables.py                # table/row/column/cell context adapter
  chunking/
    sentence_splitter.py
    packer.py
    manifest.py
  extraction/
    backend.py               # model/provider protocol
    prompt_bundle.py
    parser.py                # strict JSONL parser
    cache.py
  resolution/
    source_local.py
  ontology/
    registry.py
    slice_retriever.py
    interpreter.py
    constraints.py
  validation/
    structural.py
    evidence.py
    ontology.py
    disposition.py
  graphlab/
    adapter.py               # Ontony contract -> GraphLab contract
  evaluation/
    metrics.py
    adjudication.py
    reports.py
```

This is a suggested logical layout, not a requirement to reorganize an existing repository wholesale. Keep existing project conventions and avoid introducing unnecessary abstractions for the first vertical slice.

### 6.2 Strict JSONL parsing

JSONL is useful for independent record framing and partial recovery. It does not make model output semantically correct.

Parser requirements:

- One JSON object per non-empty line.
- Reject duplicate object keys.
- Reject malformed JSON and trailing non-whitespace content.
- Validate each record against a pinned schema.
- Preserve the original raw response.
- Record line number and exact parser failure.
- Do not repair malformed output silently.
- Do not treat a partially parsed response as a complete chunk result.

Pseudocode:

```python
def parse_jsonl(raw_text: str, schema):
    records = []
    failures = []

    for line_number, line in enumerate(raw_text.splitlines(), start=1):
        if not line.strip():
            continue

        try:
            value = json.loads(
                line,
                object_pairs_hook=reject_duplicate_keys,
            )
        except Exception as exc:
            failures.append({
                "line": line_number,
                "kind": "json_parse_error",
                "message": str(exc),
            })
            continue

        errors = validate_schema(value, schema)
        if errors:
            failures.append({
                "line": line_number,
                "kind": "schema_error",
                "errors": errors,
            })
            continue

        records.append(value)

    return records, failures
```

If the contract requires all-or-nothing chunk validity, the caller must mark the chunk failed when any line fails. Do not infer the policy from this pseudocode.

### 6.3 Exact evidence verification

Evidence validation must operate on the exact canonical source string associated with the document revision.

```python
def verify_evidence(source_text, start, end, quote):
    if not (0 <= start <= end <= utf16_length(source_text)):
        return Failure("span_out_of_bounds")

    extracted = slice_by_utf16(source_text, start, end)

    if extracted != quote:
        return Failure("quote_span_mismatch")

    return Success()
```

`utf16_length` and `slice_by_utf16` must be implemented and tested explicitly. Python string indices count Unicode code points, not UTF-16 code units. A direct `source_text[start:end]` is therefore not a valid general implementation for UTF-16 offsets.

Test at least:

- ASCII text.
- Accented Latin characters.
- Combining characters.
- Supplementary-plane characters such as emoji.
- Mixed line endings, if the canonical text contract permits them.
- Quotes spanning sentence boundaries, if allowed by the contract.

Never normalize the source string before checking the span. If normalization is needed for search or candidate matching, keep that as a separate derived representation and preserve a verifiable mapping to canonical text.

### 6.4 Deterministic sentence chunking

The chunker should:

1. Read canonical text and its identity.
2. Identify sentence boundaries while protecting abbreviations, decimals, money, dates, initials, and clause references.
3. Prefer paragraph/section boundaries when packing sentences.
4. Greedily pack whole sentences up to the configured sequence budget.
5. Split an oversized sentence only at safe punctuation or whitespace.
6. Fail if a single unbroken token cannot fit; never truncate.
7. Emit exact text and half-open canonical offsets.
8. Derive stable IDs from document digest, chunker version/config, and source ranges/content.

Pseudocode:

```python
def chunk_document(document, policy, tokenizer):
    sentences = split_sentences_losslessly(
        document.canonical_text,
        protect=policy.protected_patterns,
    )

    chunks = []
    current = []

    for sentence in sentences:
        if fits(current + [sentence], policy, tokenizer):
            current.append(sentence)
            continue

        if current:
            chunks.append(build_chunk(document, current, policy))
            current = []

        if fits([sentence], policy, tokenizer):
            current = [sentence]
        else:
            pieces = split_oversized_sentence_safely(sentence, policy, tokenizer)
            if not all(fits([piece], policy, tokenizer) for piece in pieces):
                raise UnchunkableSentence(sentence.source_range)
            chunks.extend(
                build_chunk(document, [piece], policy)
                for piece in pieces
            )

    if current:
        chunks.append(build_chunk(document, current, policy))

    assert_lossless_partition(document.canonical_text, chunks)
    return chunks
```

The actual policy must specify whether the token budget includes system prompt, ontology context, and output reserve. Pin the tokenizer revision used for student sequence budgeting. Teacher and student should still receive the same chunk text.

### 6.5 Ontology slice retrieval

A bounded slice retriever should be reproducible and return both content and retrieval provenance.

```python
def retrieve_ontology_slice(proposal, ontology_snapshot, config):
    candidates = lexical_and_structural_candidates(
        proposal=proposal,
        ontology=ontology_snapshot,
        config=config,
    )

    candidates = apply_domain_range_filters(candidates, proposal)
    candidates = include_required_ancestors_and_definitions(candidates)
    candidates = deterministic_rank(candidates, config)

    selected = candidates[:config.max_elements]

    return OntologySlice(
        ontology_id=ontology_snapshot.id,
        ontology_version=ontology_snapshot.version,
        ontology_digest=ontology_snapshot.digest,
        retriever_version=config.version,
        config_digest=config.digest,
        selected_element_ids=[x.id for x in selected],
        elements=selected,
    )
```

Important:

- Similarity retrieves candidates; it does not establish equivalence.
- Keep the candidate set and ranking trace for diagnostics.
- Include definitions and constraints, not just labels.
- Do not retrieve the entire ontology by default.
- If no candidate survives, return an explicit empty slice and allow `ontology_gap`.

### 6.6 Deterministic ontology checks

```python
def validate_mapping(proposal, interpretation, ontology_snapshot):
    checks = []

    checks.append(check_ids_exist(interpretation, ontology_snapshot))
    checks.append(check_domain_range(proposal, interpretation, ontology_snapshot))
    checks.append(check_required_qualifiers(proposal, interpretation, ontology_snapshot))
    checks.append(check_literal_datatypes_and_units(proposal, interpretation))
    checks.append(check_statement_kind_compatibility(proposal, interpretation))

    if any(check.is_hard_failure for check in checks):
        disposition = "rejected"
    elif any(check.is_unknown for check in checks):
        disposition = "needs_review"
    else:
        disposition = "eligible_for_semantic_review"

    return ValidationReport(checks=checks, disposition=disposition)
```

Formal validity is necessary but not sufficient. A mapping can pass domain/range and still be semantically wrong. Preserve semantic review as a separate gate where required.

---

## 7. Ontony-to-GraphLab handoff

The handoff should be an adapter between versioned contracts, not a direct import of Ontony's model or internal Python objects into GraphLab.

### 7.1 Conceptual mapping

| Ontony artifact | GraphLab concept |
|---|---|
| SCEP document/evidence reference | Source/evidence occurrence reference |
| Semantic proposal | Candidate assertion input |
| Ontology interpretation | Versioned semantic projection metadata |
| Accepted assertion | Eligible canonical assertion candidate |
| Evidence span / table-cell reference | Evidence occurrence |
| Source-local mention link | Candidate identity/reference edge |
| Human decision | Governance/curation event |

### 7.2 Example handoff envelope

```json
{
  "handoff_id": "handoff-001",
  "source_contract": {
    "producer": "ontony",
    "contract_id": "ontony-accepted-assertion",
    "contract_version": "0.1.0",
    "payload_digest": "sha256:..."
  },
  "source": {
    "document_id": "policy-demo-001",
    "document_revision_digest": "sha256:doc-revision-digest",
    "canonical_text_identity": "scep-text-identity-001"
  },
  "assertion": {
    "assertion_id": "assertion-001",
    "subject_reference": "mention:m-insurer",
    "relation_id": "ins:hasObligatedParty",
    "object_reference": "mention:insurer-entity",
    "qualifiers": [
      {
        "kind": "monetary_limit",
        "value_surface": "$2,500",
        "scope_surface": "for any one occurrence"
      }
    ],
    "ontology": {
      "id": "insurance-policy",
      "version": "0.1.0",
      "digest": "sha256:ontology-digest"
    }
  },
  "evidence_occurrences": [
    {
      "evidence_id": "ev-001",
      "element_id": "paragraph-17",
      "start_utf16": 1200,
      "end_utf16": 1324,
      "quote_digest": "sha256:..."
    }
  ],
  "acceptance": {
    "status": "eligible",
    "policy_version": "acceptance-policy-0.1.0",
    "validation_report_id": "val-001",
    "human_adjudication": "not_required_or_pending"
  }
}
```

The handoff example is intentionally not a GraphLab G0 schema. The GraphLab adapter must map it into the exact current GraphLab contracts and identity rules.

### 7.3 GraphLab rules

- Preserve evidence occurrences independently from canonical assertion identity.
- Keep candidate and trusted graph states distinct.
- Do not infer entity identity from label similarity or embeddings.
- Do not let Ontony assign GraphLab canonical entity IDs.
- Do not commit identity merges without GraphLab's own evidence and governance rules.
- Keep ontology projection metadata separate from graph identity.
- Preserve the original source assertion and interpretation when an ontology version changes.
- Make projection updates reversible and auditable.

---

## 8. Error and disposition model

Errors should be typed and stage-local. A failure at one stage should not be disguised as an empty result from another.

| Stage | Example error | Disposition |
|---|---|---|
| SCEP adapter | Unknown contract version | Stop; unsupported input |
| Evidence mapping | Offset coordinate system unknown | Preserve source reference; no fabricated span |
| Chunking | Unbroken sentence exceeds budget | Fail chunk/document with diagnostic |
| JSONL parsing | Duplicate key or malformed line | Fail according to chunk atomicity policy |
| Evidence validation | Quote does not equal source slice | Reject proposal |
| Semantic extraction | Subject or relation unsupported | Abstain / insufficient evidence |
| Reference resolution | Multiple antecedents | Keep unresolved; review if material |
| Ontology retrieval | No candidate concepts | Empty slice; possible ontology gap |
| Ontology interpretation | Superficially similar but incompatible relation | Unsupported mapping |
| Ontology validation | Domain/range hard failure | Reject mapping |
| Human review | Meaning unresolved | Preserve unresolved disposition |
| GraphLab adapter | Contract incompatibility | Reject handoff; do not partially write |

### 8.1 Do not conflate these outcomes

- `invalid`: structural or integrity failure.
- `insufficient_evidence`: source does not support a reliable claim.
- `ambiguous`: more than one interpretation is plausible.
- `ontology_gap`: source meaning is clear, target ontology lacks representation.
- `unsupported_mapping`: proposed target concept/relation is not justified.
- `false_abstention`: a reviewer establishes that a supported assertion was omitted.
- `needs_review`: valid candidate requiring adjudication.

A correct abstention is a successful safe outcome. A false abstention is an extraction failure. An ontology gap is a modeling backlog item, not automatically a model error.

---

## 9. Persistence, caching, and reproducibility

Persist each stage output independently. A minimal run directory layout could be:

```text
runs/<run-id>/
  manifest.json
  inputs/
    document_refs.jsonl
    chunk_manifest.jsonl
  chunks/
    <chunk-id>.json
  extraction/
    raw/
      <chunk-id>.txt
    parsed/
      <chunk-id>.jsonl
    failures/
      <chunk-id>.json
  resolution/
    <chunk-id>.json
  ontology-slices/
    <proposal-id>.json
  interpretations/
    <proposal-id>.json
  validation/
    <proposal-id>.json
  graphlab-handoff/
    <assertion-id>.json
  reports/
    metrics.json
    summary.md
```

This is a logical example. Private source documents and raw model outputs must be stored in an appropriately access-controlled location, not committed to a public repository.

### 9.1 Cache key

A semantic extraction cache key should include all interpretation-bearing inputs:

```text
SHA256(
  canonical_json({
    "chunk_content_digest": "...",
    "chunk_source_identity": "...",
    "semantic_contract_digest": "...",
    "prompt_bundle_digest": "...",
    "model_id": "...",
    "model_revision": "...",
    "decoding_config_digest": "..."
  })
)
```

An ontology interpretation cache key should additionally include:

- Semantic proposal digest.
- Ontology ID/version/digest.
- Ontology slice digest.
- Retriever version/configuration.
- Interpreter version/configuration.
- Interpretation contract digest.

Reuse only exact cache matches. A prompt, ontology, model, contract, or decoding change creates a different cache namespace. Preserve raw responses, parsed outputs, failures, usage, and costs. Never store API keys in run artifacts.

### 9.2 Idempotency

- Re-running a completed stage with identical pinned inputs should produce the same deterministic output or an explicit nondeterministic model-run record.
- Writes should be atomic.
- A retry should target only failed/missing work.
- Retries must not overwrite earlier raw responses.
- A changed input digest should produce a new artifact, not mutate the old one.

---

## 10. Testing strategy

Build tests around stage contracts and transformation invariants before connecting expensive model execution.

### 10.1 Unit tests

**Evidence adapter**
- Known SCEP version accepted.
- Unknown version rejected.
- Document and canonical-text identities retained.
- Source byte offsets are not confused with UTF-16 offsets.
- Missing mapping fails closed.

**Chunker**
- Lossless reconstruction.
- Stable IDs under identical inputs.
- Different config yields different manifest digest.
- Abbreviations, decimals, dates, money, initials, and clause references protected.
- Oversized sentence handling is explicit.
- No silent truncation or dropped whitespace.

**Parser**
- Valid JSONL accepted.
- Duplicate keys rejected.
- Invalid line reported with line number.
- Schema-invalid record rejected.
- Raw response retained.
- Chunk completion follows declared atomicity policy.

**Evidence validator**
- Exact quote passes.
- One-character mismatch fails.
- Wrong document revision fails.
- Out-of-range span fails.
- Supplementary Unicode character offset tested.
- Table evidence requires row/header/cell context.

**Ontology interpreter**
- Valid mapping candidate returned.
- Domain/range mismatch rejected.
- Missing ontology element returns ontology gap or unresolved result.
- Similar labels do not bypass semantic definition checks.
- Ontology digest mismatch rejected.

**GraphLab adapter**
- Contract version compatibility enforced.
- Evidence occurrence identity preserved.
- Ontony IDs are not mistaken for GraphLab canonical IDs.
- Candidate state does not become trusted state.
- Rejected handoff has no partial side effect.

### 10.2 Golden fixture tests

Keep small hand-authored fixtures for:

1. Definition versus operative grant.
2. Coverage grant versus exclusion.
3. Eligibility versus coverage.
4. Modification versus description.
5. Negative and conditional clauses.
6. Attribution to insurer, insured, regulator, or quoted party.
7. Monetary values with explicit and ambiguous currency.
8. Table cell with complete row/header context.
9. Table numeric cell without context (must reject).
10. Ontology gap.
11. Ambiguous source-local reference.
12. Unsupported or partial ontology mapping.

Fixtures should contain source text, exact evidence spans, expected semantic proposal, expected interpretation disposition, and rationale. Keep expected outputs authored/adjudicated by humans; do not derive gold labels automatically from teacher output.

### 10.3 Property and metamorphic tests

Useful invariants:

- Adding irrelevant text outside a chunk must not change its exact evidence span.
- Reordering ontology catalog serialization must not change interpretation when the ontology digest and semantic content are unchanged.
- Changing ontology version/digest must invalidate the interpretation cache.
- Changing chunker configuration must change the chunk manifest digest.
- Re-running deterministic stages must preserve output digests.
- A failed evidence check must never become accepted after ontology mapping.
- A candidate identity link must not become a canonical identity merge without GraphLab authorization.

---

## 11. Evaluation and diagnostics

Report each stage separately and end-to-end.

| Layer | Key measurements |
|---|---|
| Extraction contract | Parse rate, schema validity, complete-chunk rate |
| Semantic extraction | Subject/object/relation/statement-kind accuracy; polarity, modality, attribution, qualifier accuracy |
| Evidence | Exact quote/span accuracy; evidence precision/recall; unsupported assertion rate |
| Reference resolution | Correct links, false links, unresolved rate |
| Ontology interpretation | Class/relation mapping accuracy; ontology-gap precision/recall; false mapping rate |
| Validation | Hard-failure detection, false acceptance, false rejection |
| GraphLab | Occurrence linkage, assertion identity, false-merge rate, reversibility |
| Retrieval | Competency-question answer accuracy and evidence citation accuracy |
| Operations | Latency, tokens, cost, cache hit rate, retry count |

A syntactically valid response is not a semantically correct assertion. A low training loss is not evidence of improved extraction. A high abstention rate is not necessarily bad if abstentions are correct; measure false abstentions separately.

Use a human-adjudicated, document-family-disjoint evaluation set. Preserve historical runs and negative results. Do not tune against holdout data.

---

## 12. Suggested first vertical slice

The first implementation should be deliberately narrow. It should prove the transformation chain, not solve every ontology and document type.

### Scope

- One already rights-cleared document family.
- A small set of text paragraphs with clear evidence.
- One pinned ontology version.
- One sentence chunker configuration.
- A deterministic/fake extraction backend for pipeline integration tests.
- Hand-authored semantic proposal fixtures.
- One ontology slice and a small set of deterministic checks.
- A GraphLab adapter test that creates candidate records only.

### Sequence

1. Read a real SCEP `DocumentPayload` fixture.
2. Validate source identity, element IDs, and canonical text references.
3. Produce deterministic sentence chunks.
4. Load a hand-authored semantic proposal JSONL fixture for each chunk.
5. Verify every evidence quote/span against the exact canonical source.
6. Retrieve a bounded ontology slice from a pinned local ontology snapshot.
7. Interpret each proposal using deterministic rules or a fake interpreter.
8. Produce a validation report and typed disposition.
9. Convert only eligible accepted examples into GraphLab candidate handoff fixtures.
10. Verify the complete provenance chain and stable digests.

### Exit criteria

- Every output resolves to its exact source document revision and evidence.
- Chunking is lossless and deterministic.
- Proposals preserve source phrases independently from ontology IDs.
- Ontology mappings record pinned version/digest and rationale.
- Unsupported mappings and ontology gaps remain explicit.
- Validation failures cannot be bypassed by later stages.
- GraphLab receives candidate records without losing evidence occurrence identity.
- No trusted graph promotion or identity merge occurs in the vertical slice.
- The full run can be reproduced from the manifest and immutable inputs.

Only after this offline vertical slice is correct should a separate decision consider real model inference. Fine-tuning requires a further gate: adjudicated labels, a stable baseline, and an evaluation split that remains untouched.

---

## 13. Implementation checklist

### Input and evidence
- [ ] Consume the existing SCEP contract; do not define a competing document payload.
- [ ] Pin SCEP contract and extraction versions.
- [ ] Verify document/source digests.
- [ ] Preserve element, table, row, column, cell, and location identities.
- [ ] Make coordinate systems explicit.
- [ ] Verify exact quote/span identity.

### Chunking
- [ ] Use deterministic sentence-based splitting.
- [ ] Preserve exact source text and offsets.
- [ ] Protect abbreviations, decimals, money, dates, initials, and clause references.
- [ ] Record chunker version/config and chunk digests.
- [ ] Keep teacher/student chunk text identical.

### Semantic proposal
- [ ] Separate statement kind from ontology predicate.
- [ ] Preserve source surfaces and candidate relation phrases.
- [ ] Capture polarity, modality, attribution, temporal/jurisdictional scope, and qualifiers.
- [ ] Support explicit abstention and unresolved references.
- [ ] Require evidence per assertion and material qualifier.

### Ontology interpretation
- [ ] Pin ontology ID/version/digest.
- [ ] Retrieve bounded slices with definitions and constraints.
- [ ] Treat similarity as candidate retrieval only.
- [ ] Check domain/range and qualifier compatibility.
- [ ] Emit ontology gap/ambiguity rather than forcing a mapping.
- [ ] Preserve alternatives and rationale.

### Validation and governance
- [ ] Reject duplicate JSON keys and malformed JSONL.
- [ ] Validate exact evidence and source revision.
- [ ] Separate structural, evidence, ontology, and semantic review.
- [ ] Preserve typed diagnostics and correction history.
- [ ] Require human review where policy says so.

### GraphLab
- [ ] Use a versioned adapter.
- [ ] Preserve evidence occurrences.
- [ ] Keep candidate and trusted graph states distinct.
- [ ] Keep canonical identity under GraphLab authority.
- [ ] Make identity changes reversible.

### Operations
- [ ] Persist manifests and all stage artifacts.
- [ ] Cache by exact, interpretation-bearing input digests.
- [ ] Keep private data out of public repositories.
- [ ] Enforce separate approvals for external calls, model execution, training, and infrastructure changes.
- [ ] Preserve negative results and historical artifacts.

---

## 14. References

### Companion design guide

1. **Semantic Extraction and Ontology Interpretation Engine Guide** (companion document). Concepts, rationale, stage responsibilities, ontology evolution, evaluation, SLM strategy, and Synanton project boundaries.

### Supplied books and research

2. `evaluating-kg-construction.epub`, including:
   - Ghanem, H., and Cruz, C. (2025). “Fine-tuning or prompting on LLMs: evaluating knowledge graph construction task.” *Frontiers in Big Data*, 8, 1505877. [https://doi.org/10.3389/fdata.2025.1505877](https://doi.org/10.3389/fdata.2025.1505877)

3. `ontology_kg_guide.epub`, supplied ontology and knowledge-graph engineering guide. Used for practical synthesis on ontology-grounded correction, provenance, validation, identity curation, retrieval, and competency questions. Consult the EPUB and its cited original works for specific claims.

4. Zhang, B., and Soh, H. (2024). “Extract, Define, Canonicalize: An LLM-based Framework for Knowledge Graph Construction.” *Proceedings of EMNLP 2024*, 9820–9836. [ACL Anthology](https://aclanthology.org/2024.emnlp-main.548/). DOI: [10.18653/v1/2024.emnlp-main.548](https://doi.org/10.18653/v1/2024.emnlp-main.548)

5. Zhong, L., Wu, J., Li, Q., Peng, H., and Wu, X. (2023). “A Comprehensive Survey on Automatic Knowledge Graph Construction.” *ACM Computing Surveys*, 56, 1–62. [https://doi.org/10.1145/3618295](https://doi.org/10.1145/3618295)

6. Dettmers, T., Pagnoni, A., Holtzman, A., and Zettlemoyer, L. (2023). “QLoRA: Efficient Finetuning of Quantized LLMs.” *NeurIPS 2023*. [https://arxiv.org/abs/2305.14314](https://arxiv.org/abs/2305.14314)

### Standards and implementation contracts

7. W3C, [OWL 2 Web Ontology Language](https://www.w3.org/TR/owl2-overview/).
8. W3C, [Shapes Constraint Language (SHACL)](https://www.w3.org/TR/shacl/).
9. W3C, [PROV-O: The PROV Ontology](https://www.w3.org/TR/prov-o/).
10. W3C, [RDF 1.1 Concepts and Abstract Syntax](https://www.w3.org/TR/rdf11-concepts/).
11. Synanton Content Extractor / SCEP, [`extraction_payload.proto`](https://github.com/synanton/content_extractor/blob/main/java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_payload.proto).
12. [Synanton Ontony repository](https://github.com/synanton/ontony).
13. [Synanton GraphLab repository](https://github.com/synanton/graphlab).

---

## 15. Final implementation principle

Implement the pipeline as a sequence of explicit, inspectable transformations:

**SCEP evidence → canonical chunks → source-level semantic proposals → source-local resolution → bounded ontology slice → ontology interpretation → deterministic validation → governed disposition → GraphLab candidate/trusted projection.**

At every boundary, preserve the input, output, version, digest, evidence references, and failure reason. A developer should be able to take any graph assertion and walk backwards to the exact source passage or table cell, see what the extractor proposed, inspect the ontology version and mapping rationale, and reproduce why the system accepted, rejected, or left the assertion unresolved.
