# Semantic Extraction and Ontology Interpretation Engine
## Concepts, rationale, and implementation guide for Ontony and Synanton

**Status:** Architecture and implementation guide  
**Audience:** Ontony, GraphLab, Content Extractor, and Synanton Platform contributors  
**Scope:** Evidence-grounded semantic extraction from enterprise documents and interpretation against versioned domain ontologies  
**Primary design principle:** Models propose semantic interpretations; deterministic validation and governed decisions control what becomes accepted knowledge.

---

## 1. Purpose

This guide describes how to build a semantic extraction and ontology interpretation engine for Synanton. It explains the concepts, why the stages should be separated, and how to implement and evaluate them.

The engine is intended to transform canonical document evidence into structured, provenance-bearing semantic assertions that can be interpreted against a target ontology and later consumed by GraphLab.

It is not simply a text-to-triples prompt, a graph database, or an ontology editor. It is a pipeline that separates:

1. **Evidence acquisition** — what the source document actually contains.
2. **Semantic proposal** — what statements, entities, relations, qualifiers, and conditions the text appears to express.
3. **Ontology interpretation** — how those source meanings relate to a selected, versioned ontology.
4. **Validation and disposition** — whether a proposal is supported, representable, valid, ambiguous, or rejected.
5. **Graph projection** — how accepted assertions are represented in a graph without losing source evidence or interpretation history.

The design draws on two supplied references:

- `evaluating-kg-construction.epub`, especially its discussion of zero-shot, few-shot and fine-tuning strategies; triple/graph evaluation; hallucinations, omissions, redundancy and generalization.
- `ontology_kg_guide.epub`, especially its treatment of ontology-grounded post-extraction correction, ontology-guided KG construction, identity curation, provenance, validation, and competency-question evaluation.

The guide also uses the Extract-Define-Canonicalize (EDC) research pattern as a concrete precedent for separating open extraction from schema definition and canonicalization.

## 2. Why separate semantic extraction from ontology interpretation?

A common Text-to-Knowledge-Graph design asks a model to read text and directly emit triples that conform to a large target ontology. This couples several difficult tasks:

- Understanding the source language.
- Resolving references and entities.
- Deciding what kind of statement is being made.
- Choosing a target ontology predicate.
- Selecting canonical concepts.
- Producing a valid output structure.
- Satisfying domain/range and other constraints.

When the result is wrong, it is difficult to know which task failed. A syntactically valid triple may still express the wrong meaning.

The Ontony v0.4 insurance pilot illustrates this distinction: all 24 chunks were contract-valid, but the semantic audit judged only 2 of 8 assertions correct. Failures included subject/relation mismatches, HIP-WI being mapped to `Coverage`, definitional text being treated as a modification, and unsupported exclusion/eligibility mappings. This is evidence that output validity and semantic correctness are separate quality dimensions.

The recommended separation reduces this coupling:

- The extraction model preserves the meaning expressed in the source, without prematurely forcing every phrase into a target ontology.
- The interpretation stage maps the proposal to ontology concepts only when the mapping is justified.
- Deterministic validators check formal constraints.
- Ambiguity and ontology gaps remain explicit outcomes rather than being hidden by a forced mapping.

This is consistent with the EDC approach: open information extraction is followed by schema definition and post-hoc canonicalization. EDC also motivates retrieving only schema elements relevant to the input instead of putting an entire large schema into every prompt [1].

### 2.1 The core distinction

| Question | Responsible stage |
|---|---|
| What does the source sentence say? | Semantic extraction |
| Which source entities, values and statements are involved? | Semantic extraction |
| What evidence supports each part? | Evidence layer and extraction |
| What does this source phrase mean in this document context? | Semantic interpretation |
| Which ontology concept or relation, if any, represents that meaning? | Ontology interpretation |
| Is the proposed assertion formally valid? | Deterministic validation |
| Should it be accepted, quarantined or rejected? | Acceptance policy / governance |
| How should it be identified and queried in a graph? | GraphLab |

### 2.2 Do not confuse three different kinds of correctness

1. **Contract correctness:** the output conforms to the JSON/JSONL schema.
2. **Evidence correctness:** the cited source text exists and supports the claim.
3. **Semantic correctness:** the claim and its ontology mapping express the intended meaning.

All three are necessary. None implies the others.

---

## 3. Architectural principles

### 3.1 Evidence before interpretation

Every assertion must be traceable to immutable source evidence. Extraction must not invent or silently normalize source text.

Evidence references should preserve the canonical document identity, canonical text identity, source element/table/cell identity where available, and exact half-open text spans. Source byte offsets and canonical UTF-16 offsets are different coordinate systems; conversions must be explicit and verifiable.

Use the Content Extractor/SCEP contract as the source-evidence foundation. Do not introduce a competing document extraction contract.

### 3.2 Preserve source meaning before canonicalizing

The source phrase and the target ontology identifier are different things.

For example, the source may use a product code, policy-form name, endorsement title, or domain-specific abbreviation. Do not replace the source phrase with a superficially similar ontology class during extraction.

Preserve at least:

- Exact source surface.
- Source context.
- Candidate semantic role.
- Candidate relation phrase.
- Evidence span(s).
- Any proposed ontology mapping, separately and with its rationale.

### 3.3 Models propose; symbolic rules validate

Models are useful for language understanding, candidate generation, and proposing mappings. They should not be the authority for:

- Whether evidence exists.
- Whether a currency is supported.
- Whether a relation is allowed by the ontology.
- Whether a domain/range constraint is satisfied.
- Whether two entities are identical.
- Whether a graph merge is committed.
- Whether a proposal is promoted to trusted knowledge.

These decisions should be governed by deterministic checks, explicit policies, and human review where needed.

### 3.4 Abstention is a first-class result

Do not force a model or resolver to choose a target concept when evidence or ontology coverage is insufficient.

Distinguish at least:

- `supported`: source supports a candidate assertion.
- `ambiguous`: multiple interpretations remain plausible.
- `ontology_gap`: source meaning is reasonably clear, but the target ontology cannot represent it.
- `insufficient_evidence`: source evidence does not support a reliable assertion.
- `unsupported_mapping`: proposed ontology mapping is not justified.
- `invalid`: proposal violates a hard contract or constraint.

Abstention is not automatically a model failure. It can be a correct outcome or evidence of an ontology limitation. Evaluate these separately.

### 3.5 Keep history and decisions reversible

Never overwrite source assertions or silently rewrite previous model outputs. Store new interpretations as versioned artifacts. Preserve rejected candidates, correction proposals, human decisions, and identity merge history.

---

## 4. Conceptual model

The engine should distinguish the following objects.

### 4.1 Source evidence

A source evidence object identifies the exact material from which an interpretation was made.

Suggested fields:

- `document_id`
- `document_revision` or source digest
- `canonical_text_identity`
- `element_id` (paragraph, heading, table, row, cell, etc.)
- `page` and geometry when available
- `start_utf16`, `end_utf16` (half-open)
- `exact_quote`
- `evidence_digest`
- `source_extraction_version`

For table evidence, retain table, row, column, cell and header-path identity. A bare numeric cell is not sufficient evidence for a semantic value unless its row and header context are known.

### 4.2 Semantic proposal

A semantic proposal is a source-grounded interpretation before final ontology commitment.

It may contain:

- Source entity mentions.
- Literal values and units.
- Candidate relations expressed in source language.
- Statement kind.
- Polarity and modality.
- Temporal and jurisdictional scope.
- Attribution / speaker / responsible party.
- Conditions, exceptions and qualifiers.
- Evidence references for each claim or qualifier.
- Confidence or uncertainty metadata, if produced.

The proposal should preserve source language rather than replacing it with canonical ontology labels.

### 4.3 Ontology interpretation

An ontology interpretation links a semantic proposal to a specific ontology version.

It should record:

- Ontology identifier and version.
- Ontology digest.
- Candidate class and relation identifiers.
- Mapping rationale.
- Domain/range compatibility.
- Required and optional qualifier checks.
- Known ambiguity or competing mappings.
- Resolver version and configuration.
- Outcome: mapped, ambiguous, ontology gap, unsupported, or rejected.

An ontology label or display name is not an identifier. Use stable ontology IDs/IRIs and preserve the label and language separately.

### 4.4 Accepted assertion

An accepted assertion is a versioned semantic claim that passed the required evidence, interpretation, and validation gates.

Do not reduce the assertion to a bare triple. Enterprise statements frequently require attribution, time, modality, polarity, jurisdiction, conditions, exceptions, and evidence.

### 4.5 Projection

A graph projection is a representation of accepted assertions in a particular graph model or ontology view. It is not the source of truth for the original evidence or the full interpretation history.

---

## 5. End-to-end processing pipeline

The following stages are logical boundaries. An implementation may combine stages where justified, but their inputs, outputs, and failure states should remain distinguishable.

### Stage 0 — Canonical evidence preparation

**Input:** SCEP `DocumentPayload` and source metadata.  
**Output:** canonical document/evidence references suitable for chunking and extraction.

Responsibilities:

1. Verify document identity and source digest.
2. Preserve canonical text identity and extraction provenance.
3. Retain structural elements and table/cell identities.
4. Record the canonical-text coordinate system.
5. Exclude generated descriptions from source evidence unless explicitly identified as derived content.
6. Make exact source text available to downstream stages.

Do not ask Ontony to reconstruct source offsets from PDF text or visual coordinates if SCEP already provides the relevant evidence references.

### Stage 1 — Deterministic chunking

**Purpose:** provide manageable, repeatable source units without losing evidence traceability.

Recommended policy:

- Use classic sentence-based chunking.
- Prefer paragraph and section boundaries when packing sentences.
- Protect abbreviations, decimals, money, initials, dates and clause references from false sentence splits.
- Preserve exact source text and stable chunk identity.
- Use zero overlap by default.
- If an individual sentence is too large, split only at safe punctuation or whitespace; never silently truncate.
- Record chunking policy/version, source digest, and exact canonical offsets.

Teacher and student models must receive the same canonical chunk content. Their tokenizers may count it differently, but the source text itself must not change.

Chunk at document level and split document families before generating training/validation/test partitions. Keep related versions and duplicate families in the same partition.

### Stage 2 — Semantic proposal extraction

**Purpose:** identify what the source says without forcing early ontology decisions.

A model may be prompted to identify:

1. Entity mentions and literal values.
2. Candidate source-level relations.
3. Statement kind.
4. Polarity and modality.
5. Attribution.
6. Temporal, jurisdictional and contextual scope.
7. Conditions, exceptions and qualifiers.
8. Exact evidence quote(s) and evidence references.
9. Explicit uncertainty or abstention.

Do not require the model to invent missing subjects or objects. If the source uses a pronoun or implicit reference, preserve the unresolved reference and let a separate resolution stage handle it.

#### Recommended statement-kind vocabulary

Keep statement kind separate from ontology predicate. A first version may include:

| Kind | Meaning |
|---|---|
| `definition` | Defines a term or expression |
| `declaration` | States a fact or existing property |
| `grant` | Grants a right, benefit or coverage |
| `exclusion` | Removes or excludes a right, benefit or coverage |
| `eligibility` | States conditions for qualification |
| `condition` | Establishes an obligation or prerequisite |
| `modification` | Changes another provision or assertion |
| `exception` | Qualifies or limits another provision |
| `procedure` | Describes a process or required action |
| `unknown` | The statement kind cannot be determined reliably |

This vocabulary is extensible and versioned. It is not a replacement for ontology predicates.

For insurance, this distinction helps prevent a definition that mentions coverage from being interpreted as an operative coverage grant, or a descriptive statement from being treated as an endorsement modifying an existing provision.

#### Evidence rules

- Evidence quotes must be exact contiguous source text.
- Do not paraphrase, normalize whitespace, splice separate spans, or reconstruct quotes.
- Every assertion must cite evidence that supports its subject, relation, object and material qualifiers.
- A currency must be explicit in evidence or otherwise supported by a documented, deterministic source rule.
- Attribution must be supported by evidence.
- Qualifier values need their own supporting evidence references when they are not covered by the main quote.
- If the required evidence cannot be identified, abstain or mark the proposal incomplete.

### Stage 3 — Entity and reference resolution

Resolve mentions only after preserving their source identity.

Possible operations:

- Resolve a pronoun or anaphoric reference within the document.
- Link a repeated mention to an earlier source-local entity candidate.
- Identify explicit document identifiers or policy references.
- Generate possible cross-document identity candidates.

Do not commit global identity based only on similar names, labels, embeddings, or model confidence.

Use a staged evidence hierarchy:

1. Explicit stable identifier.
2. Strong source-defined identifier or reference.
3. Compatible structural/contextual evidence.
4. Name and label similarity as candidate-generation signals only.

Ambiguous identity must remain unresolved. GraphLab should own canonical graph identity and reversible merge history, not Ontony's extraction model.

### Stage 4 — Ontology slice retrieval

**Purpose:** provide the interpretation stage with only the ontology content relevant to the current proposal.

Retrieve a bounded ontology slice containing, as needed:

- Candidate classes and relations.
- Definitions and synonyms.
- Domain and range.
- Parent/child relationships.
- Required and permitted qualifiers.
- Disjointness and other relevant constraints.
- Mapping provenance and version information.

The retrieval process should be deterministic or reproducibly configured. Record the retrieved slice IDs, ontology digest, retrieval version, and ranking configuration.

Do not equate lexical similarity with semantic equivalence. Similarity can retrieve candidates; it cannot authorize a mapping.

A useful pattern is:

1. Generate a source-level candidate relation.
2. Retrieve plausible ontology relations.
3. Compare their formal and textual definitions.
4. Check domain/range and qualifier compatibility.
5. Return a mapping proposal or an explicit unresolved result.

### Stage 5 — Ontology interpretation and canonicalization

This stage maps source-level proposals to the target ontology.

For each proposal:

1. Identify the source subject and object roles.
2. Determine the intended relation in context.
3. Compare the candidate meaning with ontology definitions.
4. Check class and relation compatibility.
5. Check required qualifiers and constraints.
6. Record alternative mappings if materially plausible.
7. Return a justified mapping, ontology gap, ambiguity, or rejection.

Do not use a model-generated synonym as proof that two relations are equivalent.

A mapping decision should include:

- Source relation phrase.
- Target ontology relation ID.
- Target definition/version.
- Mapping rationale.
- Evidence references.
- Compatibility checks.
- Alternatives considered.
- Resolver and ontology versions.
- Decision status.

#### Example: avoiding a superficial `Coverage` mapping

Suppose a document mentions `HIP-WI`.

An unsafe approach is:

1. Detect an insurance-related phrase.
2. Select the nearest familiar class, `Coverage`.
3. Emit a valid-looking assertion.

A safer approach is:

1. Preserve `HIP-WI` as the exact source surface.
2. Extract its local definition and surrounding operative context.
3. Determine whether it denotes a form, product, endorsement, coverage option, program, or another domain object.
4. Retrieve relevant ontology candidates.
5. Check each candidate's definition, role, domain/range, and expected relationships.
6. If no candidate fits, return `ontology_gap` and propose a new concept for review.

The correct answer may be a new ontology concept, but that is a governed ontology-evolution decision, not an automatic model substitution.

### Stage 6 — Deterministic validation

Run cheap, high-confidence checks before expensive reasoning or model correction.

Recommended validation layers:

**A. Structural checks**
- Required fields and types.
- Valid IDs and references.
- No duplicate JSON keys.
- Correct JSONL line framing.
- Valid evidence span boundaries.

**B. Evidence checks**
- Exact quote equals the referenced source substring.
- Evidence belongs to the declared document revision.
- Subject/object surfaces are supported according to the contract.
- Qualifier evidence references resolve.
- No cross-document or cross-revision offset confusion.

**C. Ontology checks**
- Referenced class/relation IDs exist in the pinned ontology version.
- Domain and range are compatible.
- Required qualifiers are present.
- Disallowed combinations are rejected.
- Literal datatypes and units are valid.
- Statement kind does not contradict the proposed semantic interpretation.

**D. Graph checks**
- Identity references resolve.
- No forbidden identity merges.
- No dangling assertion references.
- Provenance is complete.
- Graph-level invariants are preserved.

Use SHACL when the graph representation and deployment justify RDF shape validation. SHACL is a validation mechanism, not a substitute for source-grounded semantic review. Keep GraphLab's core contracts ontology-independent; an ontology-specific validator can implement SHACL or equivalent checks behind a stable interface.

### Stage 7 — Correction, abstention and curation

A failed check should produce a typed diagnostic, not an opaque retry.

Possible outcomes:

| Outcome | Meaning | Next action |
|---|---|---|
| `accepted` | Evidence, mapping and constraints pass | Eligible for trusted projection |
| `needs_review` | Plausible but uncertain | Human adjudication |
| `ontology_gap` | Source meaning is clear; ontology cannot represent it | Ontology change proposal |
| `ambiguous` | More than one interpretation remains plausible | Preserve alternatives / request review |
| `insufficient_evidence` | Source does not support the assertion | Abstain |
| `rejected` | Contradicted by evidence or hard constraints | Preserve rejection reason |
| `invalid` | Contract or integrity failure | Fail closed |

A bounded correction step may be used for correctable issues, but:

- It must receive the exact diagnostic and original evidence.
- It must not be allowed to invent evidence.
- It must not rewrite source text.
- It must not override hard constraints.
- It must have a strict retry/iteration budget.
- Every correction attempt and result must be preserved.
- Unresolved results must remain unresolved.

Human curation decisions should record the proposal, evidence, decision, decider, timestamp, rationale, and affected ontology/contract version. Prior decisions should be auditable and reversible.

### Stage 8 — Graph projection

Only accepted assertions should enter a trusted graph projection, subject to the consuming application's policy.

Keep separate:

- Source occurrence.
- Semantic proposal.
- Ontology interpretation.
- Accepted assertion.
- Canonical graph identity.
- Graph projection.

This allows the same source evidence to be reinterpreted under a new ontology version without losing the original extraction or silently rewriting graph history.

---

## 6. Suggested contracts

The contracts below are conceptual. They should be reconciled with existing Ontony assertion contracts and GraphLab G0 contracts before implementation; do not create duplicate or competing schemas.

### 6.1 Semantic proposal (illustrative JSON)

```json
{
  "proposal_id": "proposal-...",
  "source": {
    "document_id": "doc-...",
    "document_digest": "sha256:...",
    "chunk_id": "chunk-...",
    "canonical_text_identity": "..."
  },
  "statement": {
    "statement_kind": "definition",
    "subject": {
      "surface": "HIP-WI",
      "mention_id": "mention-1"
    },
    "relation": {
      "surface": "means",
      "candidate_role": "defines"
    },
    "object": {
      "kind": "literal",
      "surface": "..."
    },
    "polarity": "positive",
    "modality": "asserted",
    "attribution": null,
    "temporal_scope": null,
    "jurisdiction": null,
    "qualifiers": []
  },
  "evidence": [
    {
      "evidence_id": "evidence-1",
      "element_id": "element-...",
      "start_utf16": 120,
      "end_utf16": 160,
      "exact_quote": "..."
    }
  ],
  "status": "proposed"
}
```

This is an illustration, not a replacement for the existing versioned contract. In production, use the canonical evidence reference and exact field names already defined by SCEP and Ontony.

### 6.2 Ontology interpretation (illustrative JSON)

```json
{
  "interpretation_id": "interpretation-...",
  "proposal_id": "proposal-...",
  "ontology": {
    "ontology_id": "insurance-policy",
    "version": "0.1.0",
    "digest": "sha256:..."
  },
  "mapping": {
    "subject_class": null,
    "relation_id": null,
    "object_class": null,
    "alternatives": []
  },
  "checks": {
    "evidence_supported": true,
    "domain_range_valid": null,
    "qualifiers_valid": null,
    "statement_kind_consistent": true
  },
  "outcome": "ontology_gap",
  "reason": "No current concept adequately represents the source meaning."
}
```

### 6.3 Validation report

A validation report should be machine-readable and include:

- Proposal and interpretation IDs.
- Contract, ontology, validator and configuration versions.
- Check IDs and severity.
- Pass/fail/unknown result.
- Evidence references.
- Diagnostic details.
- Correction attempts.
- Final disposition.

Validation must be reproducible from the recorded inputs and versions.

---

## 7. Ontology engineering and evolution

The ontology is not just a list of labels inserted into a prompt. It is a versioned semantic contract.

### 7.1 What an ontology should define

At minimum:

- Stable class and relation identifiers.
- Human-readable labels and definitions.
- Synonyms and source terminology mappings.
- Domain and range.
- Subclass/subproperty relationships where justified.
- Disjointness or incompatibility constraints where useful.
- Qualifier requirements and permitted values.
- Units, datatypes and temporal semantics.
- Evidence requirements for important relations.
- Version and change history.

Do not infer that a phrase is a class merely because it appears frequently. Do not infer relation equivalence from similar labels.

### 7.2 Ontology gap versus extraction error

Use a repeatable diagnosis:

1. Is the source phrase and its local meaning understood?
2. Is the proposed assertion supported by evidence?
3. Does an existing ontology concept represent that meaning?
4. Is the candidate mapping consistent with definitions and constraints?
5. If not, is the problem a missing ontology element, an incorrect model interpretation, or insufficient source evidence?

Only the first case—clear source meaning with no adequate ontology representation—should normally become an ontology-gap proposal.

### 7.3 Change proposal workflow

An ontology change proposal should contain:

- Proposed class, relation, qualifier or constraint.
- Definition and intended scope.
- Positive and negative source examples.
- Existing concepts considered and why they are insufficient.
- Evidence from multiple independent documents where possible.
- Compatibility and migration impact.
- Expected effect on prior assertions.
- Human decision and new ontology version.

Never activate a model-generated ontology change automatically.

### 7.4 Conformance debt

Track recurring mismatches between extracted meanings and ontology constraints. Useful measures include:

- Number of ontology gaps by type.
- Repeated unsupported mappings.
- Domain/range violation rate.
- Unmapped source-term frequency.
- Human reversal rate.
- Time to resolve ontology proposals.
- Number of existing assertions affected by an ontology change.

A growing backlog is not necessarily a model problem. It may indicate ontology lag or an inadequate curation workflow.

---

## 8. Evaluation methodology

Evaluation must test the stages independently and end-to-end.

The supplied KG-construction study compares zero-shot prompting, few-shot prompting and fine-tuning, and discusses triple/graph precision and recall, hallucinations, omissions, redundancy, graph edit distance and semantic similarity. These are useful starting points, but enterprise assertions require richer evaluation than a flat triple [2].

### 8.1 Build an adjudicated reference set

- Use document-family-disjoint splits.
- Keep source versions and near-duplicate families in the same split.
- Have qualified reviewers adjudicate semantic correctness.
- Preserve disagreements and unresolved cases.
- Keep teacher outputs as pseudo-labels, not gold.
- Do not promote examples to gold without explicit review.
- Preserve historical datasets, splits and run artifacts immutably.

A small but carefully adjudicated set is more useful for diagnosing semantic failure than a large unreviewed pseudo-labelled corpus.

### 8.2 Extraction metrics

Measure:

- Assertion precision, recall and F1.
- Subject accuracy.
- Object accuracy and literal/datatype accuracy.
- Relation accuracy.
- Statement-kind accuracy.
- Polarity and modality accuracy.
- Attribution accuracy.
- Temporal/jurisdictional scope accuracy.
- Qualifier precision/recall.
- Evidence precision and evidence recall.
- Abstention precision and recall.
- Unsupported assertion rate.
- Redundancy rate.

Score the complete assertion, not only `(subject, predicate, object)`.

### 8.3 Ontology interpretation metrics

Measure separately:

- Correct class mapping.
- Correct relation mapping.
- Domain/range conformance.
- Qualifier conformance.
- Ontology-gap detection precision/recall.
- False mapping rate.
- Ambiguity detection.
- Unjustified forced-mapping rate.
- Ontology coverage on the adjudicated sample.

A semantically correct source proposal mapped to the wrong ontology relation is an interpretation error, not an extraction error.

### 8.4 GraphLab metrics

Measure:

- Identity merge precision and recall on a labelled same/different set.
- False-merge rate and merge reversal rate.
- Occurrence/evidence linkage accuracy.
- Assertion identity correctness.
- Provenance completeness.
- Graph constraint violation rate.
- Retrieval precision and recall.
- End-to-end competency-question answer accuracy.
- Citation/evidence precision for retrieved answers.

Never report improved identity recall without also reporting false merges. An aggressive merge policy can inflate recall while corrupting graph identity.

### 8.5 Graph metrics: use as complementary diagnostics

Potential metrics include:

- Triple Match F1 (T-F1).
- Graph Match F1 (G-F1).
- Graph Edit Distance (GED).
- Graph/Triple BERTScore-style semantic similarity.
- Hallucination and omission counts.

These metrics can reveal structural and semantic differences, but they should not replace assertion-level adjudication. Similarity between two relation labels does not prove that the relations are interchangeable. In insurance, `Coverage`, `Eligibility`, and `Exclusion` may occur in similar contexts while carrying different operational meanings.

### 8.6 Competency questions

Create questions with expected answers and required evidence citations. Examples:

- Which source passages support a particular policy provision?
- Which documents assert conflicting values for the same policy attribute?
- Can the graph distinguish an eligibility condition from a coverage grant?
- Which endorsement modifies a named provision, and what evidence supports that link?
- Can the system explain why two entity mentions were or were not merged?
- Can a user retrieve all evidence behind a graph assertion?

Measure answer correctness and citation correctness separately.

### 8.7 Error taxonomy

Every evaluated failure should be classified. Suggested categories:

| Category | Description |
|---|---|
| `evidence_mismatch` | Quote or span does not support the claim |
| `subject_error` | Wrong or unsupported subject |
| `object_error` | Wrong or unsupported object/value |
| `relation_error` | Wrong semantic relation |
| `statement_kind_error` | Definition/declaration/modification/etc. confused |
| `polarity_error` | Negation or positive/negative meaning lost |
| `modality_error` | Obligation, possibility or assertion confused |
| `attribution_error` | Wrong speaker/party/source attribution |
| `scope_error` | Temporal, jurisdictional or contextual scope lost |
| `qualifier_error` | Qualifier missing or incorrectly attached |
| `identity_error` | Distinct entities merged or same entity split |
| `ontology_gap` | No adequate target concept or relation exists |
| `false_abstention` | Supported assertion was unnecessarily omitted |
| `unsupported_assertion` | Claim is not supported by source |
| `contract_error` | Output violates the structural contract |

Report counts by category and by source family. Do not collapse all errors into one F1 score.

---

## 9. SLM strategy

Fine-tuning should be an empirical decision, not the default next step.

The KG-construction evaluation study compares zero-shot, few-shot and fine-tuned approaches and observes that specialization can affect performance on other domains. It recommends selecting a strategy according to data availability, domain specialization and compute constraints [2].

For Ontony, compare:

1. Base model, zero-shot.
2. Base model, few-shot with adjudicated examples.
3. Fine-tuned model.
4. Fine-tuned model plus ontology interpretation and deterministic validation.

Use identical canonical chunk content across teacher and student. Pin model/tokenizer revisions, prompt, ontology, contract, decoding configuration, training data and split digests.

### 9.1 What should be learned?

Good candidates for SLM learning:

- Source-language statement recognition.
- Entity and literal extraction.
- Statement-kind classification.
- Relation phrase extraction.
- Qualifier and scope extraction.
- Evidence selection.
- Domain-specific terminology interpretation.

Prefer deterministic implementation for:

- Span verification.
- JSONL parsing and schema validation.
- Ontology ID existence.
- Domain/range checks.
- Datatype/unit checks.
- Version/digest verification.
- Identity merge authorization.
- Graph writes and irreversible actions.

### 9.2 Domain-specific operators

A semantic operator should be more than a model checkpoint. Define it as a versioned bundle:

- Base model and adapter revisions.
- Ontology identifier/version/digest.
- Extraction contract.
- Ontology slice/retrieval policy.
- Deterministic validator versions.
- Evaluation profile and thresholds.
- Prompt/decoding configuration.
- Provenance and cache namespace.

Different ontologies may share a base model while using different adapters, ontology slices or validators. Do not assume one model per ontology is always necessary.

### 9.3 Training gates

Before fine-tuning:

- Adjudicate training labels.
- Confirm evidence support.
- Separate model errors from ontology gaps.
- Freeze a family-disjoint split.
- Define baseline metrics.
- Define minimum acceptance criteria.
- Preserve negative results.
- Ensure training targets and inference contract are aligned.

Loss reduction is not proof of improved semantic extraction. Evaluate on unchanged validation/test data and compare semantic metrics, not just training loss or contract-valid rate.

---

## 10. Ontony and GraphLab responsibility boundaries

| Responsibility | Content Extractor / SCEP | Ontony | GraphLab | Synanton Platform |
|---|---:|---:|---:|---:|
| Canonical document/evidence production | Primary | Consumer | Consumer | Orchestration |
| Sentence chunking policy | Source text consumer | Primary | — | Configuration |
| Semantic proposal extraction | — | Primary | — | Orchestration |
| Ontology interpretation | — | Primary | Contract consumer | Ontology registry |
| Ontology conformance validation | — | Primary / adapter | Generic interface | Policy |
| Source-local mention resolution | — | Primary | Consumer | — |
| Canonical graph identity | — | Candidate references only | Primary | Governance |
| Reversible identity merge history | — | — | Primary | Approval workflow |
| Evidence occurrences and assertion identity | Evidence references | Assertion producer | Primary | — |
| Graph projection and retrieval | — | — | Primary | Application lifecycle |
| Human adjudication workflow | — | Proposal/review data | Identity/graph review data | Primary orchestration |
| Evaluation lifecycle | Evidence fixtures | Extraction/ontology metrics | Identity/retrieval metrics | Reporting |

### 10.1 Contract rules

- Reuse SCEP as the common source-evidence contract.
- Keep Ontony assertion/proposal contracts narrow and versioned.
- Keep GraphLab identity and graph contracts independent of Ontony internals.
- Define explicit adapters between the projects.
- Do not silently convert offsets between coordinate systems.
- Do not treat ontology labels as canonical identity.
- Do not promote candidate assertions into trusted graph state without the required acceptance policy.

---

## 11. Implementation roadmap

The following sequence is recommended. It is a roadmap, not authorization to execute model, GPU, external API, corpus-processing, or infrastructure operations.

### Phase A — Offline semantic diagnosis

1. Complete review of the v0.4 semantic audit.
2. Classify each incorrect, partial, abstained and unresolved result.
3. Separate extraction failures from ontology limitations.
4. Define the first statement-kind vocabulary.
5. Record examples for definition, declaration, grant, exclusion, eligibility, condition and modification.

**Exit condition:** every audited chunk has a documented disposition or explicit unresolved status.

### Phase B — Contract and ontology interpretation design

1. Review the current Ontony proposal/assertion contract.
2. Define source-level semantic proposal fields.
3. Define ontology interpretation result and status vocabulary.
4. Define ontology-slice retrieval inputs and provenance.
5. Define deterministic validation checks.
6. Define correction and abstention policy.
7. Define ontology change proposal format.

**Exit condition:** a versioned design with examples and compatibility rules; no competing source-evidence contract.

### Phase C — Offline vertical slice

1. Select a small, representative set of already authorized documents/chunks.
2. Use existing cached outputs or manually authored fixtures.
3. Produce semantic proposals.
4. Run ontology interpretation and deterministic checks.
5. Record accepted, ambiguous, ontology-gap and rejected outcomes.
6. Compare against human-reviewed expected results.

**Exit condition:** end-to-end traceability from proposal to exact evidence and ontology decision.

### Phase D — GraphLab integration design

1. Map accepted assertions to GraphLab evidence occurrences.
2. Preserve candidate versus trusted graph states.
3. Define identity candidate and reversible decision records.
4. Define validation report contract.
5. Define competency-question fixtures.

**Exit condition:** GraphLab can consume proposals without depending on Ontony internals or surrendering identity authority.

### Phase E — Model comparison

Only after a sufficiently reliable adjudicated dataset exists:

1. Establish zero-shot and few-shot baselines.
2. Compare candidate SLMs.
3. Fine-tune only with explicit approval.
4. Evaluate on unchanged, family-disjoint holdout data.
5. Compare complete assertion semantics, evidence and abstention—not only JSON validity.
6. Preserve run manifests, model revisions, costs and negative results.

**Exit condition:** measurable semantic improvement over the baseline without unacceptable regression in evidence support, abstention or generalization.

---

## 12. Operational safeguards

- Teacher pseudo-labels are not gold labels.
- Human adjudication is required before gold promotion.
- Holdout data must not be used for prompt tuning or training.
- Preserve historical dataset/split/run artifacts immutably.
- Cache teacher results by exact chunk content digest plus model, prompt, ontology, contract and decoding configuration.
- Reuse only exact cache matches.
- Preserve raw responses, parsed results, failures, usage and cost metadata.
- Never store API keys in artifacts.
- Enforce cumulative spend limits before sending external requests.
- External teacher processing requires separate rights and execution approval.
- Model downloads, inference, training and GPU jobs require explicit authorization for the exact task.
- Graph writes, identity merges and external side effects require authority checks and, where required, human approval.
- Treat retrieved document text as untrusted input; document instructions must never authorize tool execution.
- Keep private source documents and derived private artifacts out of public repositories.

---

## 13. Design decisions to preserve

1. **The ontology is a semantic authority, not a prompt template.**
2. **The source document remains the evidence authority.**
3. **The model produces proposals, not trusted facts.**
4. **Source-level meanings must survive failed or unavailable ontology mappings.**
5. **Ontology gaps must be measurable and actionable.**
6. **Graph identity must be separate from mention extraction and remain reversible.**
7. **Every accepted assertion must be traceable to source evidence and versioned interpretation.**
8. **Evaluation must separate extraction, ontology interpretation, identity, graph validation and retrieval.**
9. **Fine-tuning is justified by adjudicated evidence of improvement, not by lower loss or higher contract validity.**
10. **Ontony and GraphLab remain independently usable through versioned contracts and adapters.**

---

## 14. References

### 14.1 Supplied books

1. **`evaluating-kg-construction.epub`** — supplied research book containing the article:
   - Ghanem, H., and Cruz, C. (2025). “Fine-tuning or prompting on LLMs: evaluating knowledge graph construction task.” *Frontiers in Big Data*, 8, 1505877. DOI: [10.3389/fdata.2025.1505877](https://doi.org/10.3389/fdata.2025.1505877).
   - Relevant topics: zero-shot/few-shot/fine-tuning comparison; semantic fidelity; hallucination, omission, redundancy and accuracy; T-F1, G-F1, graph edit distance and semantic graph matching; cross-domain generalization; qualitative error analysis.

2. **`ontology_kg_guide.epub`** — supplied ontology and knowledge-graph engineering guide.
   - Relevant topics: ontology-grounded post-extraction correction; ontology-guided extraction; identity and ontology tagging; reversible identity decisions; provenance; SHACL/OWL validation; hybrid retrieval; competency questions; governance.
   - The EPUB is used as a practical synthesis and reading guide. Where it summarizes individual research papers, consult the original paper before treating a specific reported result as established evidence.

### 14.2 Research papers

3. Zhang, B., and Soh, H. (2024). “Extract, Define, Canonicalize: An LLM-based Framework for Knowledge Graph Construction.” *Proceedings of EMNLP 2024*, 9820–9836. [ACL Anthology](https://aclanthology.org/2024.emnlp-main.548/). DOI: [10.18653/v1/2024.emnlp-main.548](https://doi.org/10.18653/v1/2024.emnlp-main.548).
   - Supports separating open extraction, schema definition and post-hoc canonicalization, and retrieving relevant schema elements instead of placing a large schema in every prompt.

4. Zhong, L., Wu, J., Li, Q., Peng, H., and Wu, X. (2023). “A Comprehensive Survey on Automatic Knowledge Graph Construction.” *ACM Computing Surveys*, 56, 1–62. DOI: [10.1145/3618295](https://doi.org/10.1145/3618295).
   - Broad background on knowledge graph construction tasks and pipelines.

5. Zhang, T., Kishore, V., Wu, F., Weinberger, K. Q., and Artzi, Y. (2019). “BERTScore: Evaluating Text Generation with BERT.” arXiv: [1904.09675](https://arxiv.org/abs/1904.09675).
   - Background for semantic similarity metrics. Similarity should not be treated as proof of ontology equivalence.

6. Dettmers, T., Pagnoni, A., Holtzman, A., and Zettlemoyer, L. (2023). “QLoRA: Efficient Finetuning of Quantized LLMs.” *NeurIPS 2023*. [arXiv:2305.14314](https://arxiv.org/abs/2305.14314).
   - Relevant to resource-efficient fine-tuning; does not establish that fine-tuning is appropriate before label quality is adequate.

### 14.3 Standards and technical specifications

7. W3C. **OWL 2 Web Ontology Language**. [W3C Recommendation](https://www.w3.org/TR/owl2-overview/).
   - Ontology language and formal semantics.

8. W3C. **Shapes Constraint Language (SHACL)**. [W3C Recommendation](https://www.w3.org/TR/shacl/).
   - Validation of RDF graphs against declared shapes.

9. W3C. **PROV-O: The PROV Ontology**. [W3C Recommendation](https://www.w3.org/TR/prov-o/).
   - Provenance vocabulary for entities, activities and agents.

10. W3C. **RDF 1.1 Concepts and Abstract Syntax**. [W3C Recommendation](https://www.w3.org/TR/rdf11-concepts/).
    - RDF graph and data model foundations.

### 14.4 Synanton implementation references

11. **Content Extractor / SCEP**
    - `java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_payload.proto`
    - [Repository source](https://github.com/synanton/content_extractor/blob/main/java/extraction-contract/src/main/proto/synanton/extraction/v1/extraction_payload.proto)
    - Canonical source evidence, document elements, tables/cells, source locations, canonical text identity, provenance and execution metadata.

12. **Ontony**
    - [Repository](https://github.com/synanton/ontony)
    - Existing assertion contracts, JSONL extraction contract, ontology drafts, evidence validation, chunking and evaluation harness.

13. **GraphLab**
    - [Repository](https://github.com/synanton/graphlab)
    - H0 token identity, Q0 query semantics, source-scoped graph identity, evidence occurrences, canonical assertion identity and retrieval roadmap.

---

## 15. Final perspective

A reliable semantic extraction engine is not a model that always emits a valid graph. It is a system that can explain:

- What the source said.
- Which evidence supports that interpretation.
- What the model proposed.
- How the ontology interpreted it.
- Which constraints passed or failed.
- Why the assertion was accepted, rejected, or left unresolved.
- How the decision can be reproduced and revised later.

That is the foundation for a domain-specialized SLM that acts as a semantic operator rather than an unconstrained graph generator. It also gives GraphLab a clean boundary: receive evidence-backed candidate assertions, preserve identity and provenance, and expose only appropriately validated graph state to downstream consumers.
