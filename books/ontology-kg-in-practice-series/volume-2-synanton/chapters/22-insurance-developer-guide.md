# Developer Guide: Build an Insurance Knowledge System with Synanton

**Companion implementation guide for Volume II**  
**Status:** Proposed developer walkthrough; implementation claims must be verified against pinned repository revisions before publication.

## Goal

Build a small insurance knowledge application that takes a controlled collection of policy documents from ingestion to evidence-backed search. The guide is for software developers who understand APIs and document processing but may not know ontology engineering, knowledge graphs, or insurance.

The reader should finish with a working, testable application—not merely an understanding of Synanton's architecture.

## The running example

Use an original, synthetic, rights-cleared insurance corpus. Do not use customer data or assume that public insurance documents are licensed for model processing or training.

Suggested documents:

- `policy-001.pdf`: fictional flood insurance policy.
- `schedule-001.pdf`: insured property and policy details.
- `endorsement-001.pdf`: additional basement-equipment coverage.
- `exclusions-001.pdf`: excluded events and property.
- `claims-guide-001.pdf`: claims procedures.
- `policy-002.pdf`: revised policy used to demonstrate change impact.

Prepare the expected document structure, extracted facts, relationships, evidence spans, and search answers independently of the processing pipeline. Freeze source checksums and gold-manifest versions.

All amounts and clauses in the tutorial are illustrative. The application is not an underwriting or claims-decision system.

## Learning path

### 1. Understand the business question

Start with a question such as:

> Does policy POL-001 cover basement equipment, what limit applies, and which clauses support that conclusion?

Explain why keyword search alone is insufficient: the answer can depend on policy identity, revision, effective dates, endorsements, exclusions, deductibles, and conditions.

### 2. Create the insurance domain pack

Define the domain vocabulary, ontology release, extraction contract, validation rules, and search requirements.

Introduce concepts in plain language:

- Policy, insured party, insured property, coverage, exclusion, condition, endorsement, claim, limit, deductible.
- Relationships such as `HAS_COVERAGE`, `HAS_EXCLUSION`, `MODIFIED_BY`, and `HAS_LIMIT`.
- Qualifiers such as jurisdiction, effective period, policy revision, and source section.

Do not treat this example vocabulary as an existing canonical Synanton ontology unless its exact release and identifiers are verified.

### 3. Register source documents

For every source, record a stable document identity, revision, checksum, format, language, jurisdiction, effective period, rights/use decision, and source location.

Keep original source bytes immutable. A new policy revision creates a new source identity/revision; it does not overwrite historical evidence.

### 4. Ingest and preserve document structure

Walk through the actual supported ingestion path:

1. Register the source and its revision.
2. Parse the document.
3. Preserve headings, tables, page/section coordinates, and canonical text.
4. Create stable chunks or evidence spans.
5. Record processing outcomes and artifacts.
6. Inspect the result and compare it with the independent structural gold manifest.

Show the real supported commands, APIs, schemas, and outputs from the pinned implementation. Do not invent endpoints or imply that a contract is a deployed integration.

### 5. Extract insurance concepts and assertions

Use a clause such as:

> Basement equipment is covered up to €5,000, subject to the conditions in this endorsement.

Show how an extractor proposes a structured candidate containing:

- Subject and predicate.
- Object and value, including currency.
- Policy and endorsement context.
- Effective dates and qualifiers.
- Exact source evidence.
- Extraction method and confidence/uncertainty where supported.

Candidates are not automatically trusted facts. Preserve ambiguity and abstain when evidence is insufficient.

### 6. Validate and admit knowledge

Demonstrate deterministic checks for:

- Schema and type validity.
- Allowed ontology concepts and relationships.
- Evidence existence and source coordinates.
- Policy/revision context.
- Required qualifiers.
- Contradictions and duplicate candidates.
- Human-review requirements.

Explain the distinction between syntactically valid output, logically consistent knowledge, and domain-correct knowledge. Only accepted assertions enter the governed knowledge product.

### 7. Bind the ontology and construct graph knowledge

Explain ontology identity, immutable release selection, compatibility, and provenance. Show how accepted assertions are represented as graph relationships while preserving their source evidence and historical interpretation.

Keep ownership boundaries explicit: Syntology owns canonical ontology identity/release lifecycle; Ontony researches and performs semantic interpretation; GraphLab supports research projections and experiments rather than becoming a second production ontology registry.

### 8. Make knowledge searchable

Demonstrate the actual supported search capabilities and distinguish:

- Full-text/lexical search.
- Semantic or vector retrieval, where implemented.
- Metadata filters.
- Graph traversal or relationship queries, where implemented.
- Combined retrieval.

Use questions such as:

- Find flood policies effective in 2026.
- Which policies mention basement equipment?
- Which accepted coverage assertions have an evidence path?
- Which exclusions apply to a particular policy revision?

For each search mode, state its implementation status and limitations. Do not imply that a planned query engine or integration is available.

### 9. Return evidence-backed answers

Build an application response that includes the conclusion, policy and revision, relevant endorsement, limits/conditions, source citations, and uncertainty.

A result must not claim that a particular loss is payable merely because a coverage phrase was found. Show how missing evidence, conflicting clauses, or unsupported questions produce a qualified answer or abstention.

### 10. Change a policy and update derived knowledge

Introduce `policy-002.pdf` with a changed deductible or new exclusion.

Trace the source revision change to affected evidence, assertions, projections, indexes, and cached answers. Preserve the old revision and historical results. Demonstrate selective recalculation only where the implementation supports it; otherwise label the flow as a design exercise.

### 11. Evaluate the complete application

Use a frozen, independently prepared gold set. Evaluate at least:

- Document and structural extraction.
- Concept and relationship precision/recall.
- Evidence-span correctness.
- Qualifier and temporal correctness.
- Unsupported-assertion and abstention behavior.
- Search relevance and answer evidence coverage.
- Revision/change handling.
- Reproducibility, failure recording, and recovery.

Report false positives and rejected candidates; a validator that rejects almost everything must not appear successful merely because accepted output is clean.

## Architecture and responsibility map

| Concern | Synanton responsibility | Domain developer responsibility |
|---|---|---|
| Source/evidence contracts | SCEP and content contracts | Supply authorized sources and metadata |
| Processing execution | Synflux and stage contracts | Configure and test domain workflow |
| Semantic interpretation | Ontony | Define domain task and review policy |
| Canonical ontology identity/releases | Syntology | Author and govern the insurance ontology |
| Graph and projections | Relix / GraphLab capabilities, with maturity stated | Define useful relationships and queries |
| Search and retrieval | Synquest and supported platform APIs | Define search use cases and relevance tests |
| Change impact | Resolutor / Equalix capabilities as verified | Define freshness and recalculation expectations |
| Experiment reproducibility | Experiment Factory | Supply frozen inputs, pins, and independent gold data |

The shared platform should be reusable; insurance vocabulary, relationships, interpretation, validation, and evaluation remain domain-specific.

## Suggested reference-project layout

This is an illustrative tutorial layout, not a claim that these directories or configuration formats already exist in Synanton:

```text
insurance-knowledge/
├── domain/
│   ├── ontology/
│   ├── extraction-contracts/
│   ├── validation-rules/
│   └── search-requirements/
├── corpus/
│   ├── source-manifest.yaml
│   └── synthetic-documents/
├── experiments/
│   ├── ingestion/
│   ├── extraction/
│   └── evaluation/
├── application/
│   ├── search/
│   └── api/
└── tests/
    ├── ingestion/
    ├── semantic/
    ├── graph/
    └── retrieval/
```

## Porting the guide to another domain

After completing insurance, show how to build a Geography or technical-documentation domain pack using the same execution, evidence, provenance, and evaluation machinery.

Reuse source identity, artifact recording, experiment execution, validation infrastructure, and search infrastructure where supported. Replace the domain ontology, extraction contract, validation rules, source adapters, and gold dataset. Do not reuse insurance labels or force different domain semantics into one ontology.

A portability proof should run two domain experiments with separate ontology releases, task contracts, and gold sets while sharing the common platform contracts. Record cross-domain leakage checks.

## Implementation-status labels

Every code sample and walkthrough step must carry one of these labels:

- **Verified:** executed successfully against a pinned revision; include commands, environment, commit, and test evidence.
- **Adapted:** uses existing verified components but requires tutorial-specific integration; identify the adaptation.
- **Proposed:** illustrates a target API or architecture that is not yet implemented; never present it as executable current functionality.

A closed tracker issue is not, by itself, proof that every deliverable exists. Link implementation claims to source, tests, reports, and immutable run artifacts.

## Existing research starting points

- [Ontony insurance task contract (#4)](https://github.com/synanton/ontony/issues/4)
- [Ontony insurance research coordination (#41)](https://github.com/synanton/ontony/issues/41)
- [Ontony synthetic insurance documents (#76)](https://github.com/synanton/ontony/issues/76)
- [GraphLab source-grounded insurance ontology and QA dataset (#68)](https://github.com/synanton/graphlab/issues/68)
- [GraphLab UK insurance convergence (#89)](https://github.com/synanton/graphlab/issues/89)
- [Platform reproducible ingestion benchmark (#936)](https://github.com/synanton/platform/issues/936)
- [Platform ontology binding and release pinning (#896)](https://github.com/synanton/platform/issues/896)

These are research and implementation references, not proof of a complete end-to-end insurance application. The current bounded Experiment Factory ingestion slice is not the full semantic-to-graph-to-search lifecycle.

## Publication acceptance criteria

1. Original synthetic insurance corpus with checksums and rights declaration.
2. Independently prepared frozen gold manifest.
3. Executable ingestion walkthrough against pinned code.
4. Verified extraction, validation, ontology binding, graph, and search examples—or explicit Proposed labels where not yet available.
5. Evidence trace from source passage to accepted assertion to search result.
6. At least one abstention/contradiction example.
7. Policy revision and change-impact example.
8. Automated tests and reproducible evaluation report.
9. Clear component ownership and integration boundaries.
10. A second-domain portability exercise.
11. All commands, APIs, schemas, and outputs checked against the pinned revisions before publication.
