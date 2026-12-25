# Deterministic Dispatch, Corpus Indexing, and Production Document Intelligence

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain the four-brick document-intelligence pipeline: document parsing, question/task parsing, structure-first retrieval, and controlled generation;
- distinguish deterministic dispatch and typed relational artifacts from autonomous agent loops and raw-string RAG prompts;
- design a corpus index backed by curated domain vocabulary and route column, document, and hybrid questions explicitly;
- connect parsing quality, table representation, OCR cost, caching, queues, and evaluation to production economics;
- decide when a problem should be solved by better parsing, retrieval, contracts, or adaptation—rather than by fine-tuning a model;
- map this deterministic document-intelligence layer to Synanton's component boundaries without claiming an integrated production deployment.

Prerequisites are Chapters 1–18, especially Chapters 2–5 for evidence/contracts, Chapter 14 for evaluation, Chapter 16 for routing, and Chapter 18 for privacy and security. The examples continue the synthetic commercial-insurance corpus used throughout this volume.

## Background and source context

**Why it matters.** Enterprise document work is often extraction and search before it is fluent generation. An underwriter needs a coverage amount, deductible, effective date, and clause list with citations; a compliance officer needs the clauses that survive termination. If the retrieval and parsing layers cannot find and preserve the right page and cell, a better generator cannot repair the answer. Deterministic dispatch makes those decisions explicit enough to audit and replay.

**Where the ideas come from.** A practitioner series on enterprise document intelligence argues for four bricks—document parsing, question parsing, retrieval, and generation—with deterministic dispatchers, expert dictionaries, relational intermediate artifacts, and per-failure-mode evaluation [RES-TDS-DOC-INTEL]. DocuSign's vendor-reported engineering posts describe a production AI Orchestrator with preprocessing, model routing, context compression, caching, live/bulk queues, and three-stage post-processing [RES-DOCUSIGN-SCALE-ARCH], plus custom-field definition refinement and retrieval-based extraction [RES-DOCUSIGN-CUSTOM-EXTRACTIONS]. Octus describes per-document fan-out ingestion, self-hosted OCR economics, table-first layout preservation, and severity-based OCR benchmarking [RES-OCTUS-DOC-PIPELINE]. A 2026 survey of document-parsing research organizes the field into modular pipelines and unified vision-language models and summarizes metrics, benchmarks, and open robustness/efficiency challenges [RES-DOCPARSING-SURVEY-2026].

**Evidence note.** DocuSign and Octus posts are vendor-reported engineering case studies; the TDS series is a practitioner synthesis with strongly held architectural opinions; the arXiv paper is a research survey/preprint. None is an independent benchmark of the exact Synanton implementation. Numbers such as daily document volume, cost reductions, recall gains, token reductions, or acceptance rates are reported with attribution and treated as context, not universal constants.

## Why deterministic dispatch is a design choice, not a slogan

The popular RAG recipe—chunk, embed, retrieve top-k, prompt an LLM—is one serving pattern, not an architecture for every enterprise document question. A practical enterprise system usually needs four separated responsibilities:

1. **Document brick:** parse pages, tables, columns, TOC, cross-references, images, and spans into typed artifacts; preserve the parser method and page coordinates.
2. **Question/task brick:** parse a question or extraction request into intent, filters, concepts, keywords, scope, and expected output shape.
3. **Retrieval brick:** use structure first—document type, corpus index, SQL filters, keywords, TOC, cross-references—then embeddings as a fallback for paraphrase, cross-language, or polysemy; rerank only where a broad candidate pool warrants it.
4. **Generation/extraction brick:** give the model typed evidence and a typed output contract; return values with citations or an auditable "I don't know".

The opposite of deterministic dispatch is not "no automation"; it is a process whose routing choices are hidden inside an agent or prompt. When a question arrives, the operator should be able to answer: Why did this document get selected? Which parser produced this table? Did SQL filter or vector search run? Why was this abstention returned? Explicit dispatch, typed artifacts, and audit records make those questions answerable.

TDS's "RAG is not machine learning" position is a useful corrective, not an absolute law. Parsing, retrieval, and schema design are usually higher-leverage than another fine-tuning run when the problem is wrong pages, missing table rows, or ambiguous definitions. Conversely, domain adaptation and fine-tuning become justified when parsing and retrieval are already controlled but the task needs learned field recognition, normalization, or classification. The decision table later in this chapter makes that trade-off explicit.

## Data trace: a corpus question through four bricks

### Input

Use a small synthetic insurance corpus with three policy packets and one endorsement bundle. The index is deliberately tiny so every handoff can be inspected:

```json
{
  "corpus": "northstar-insurance-synthetic",
  "documents": [
    {"fileId": "doc-00421", "family": "commercial-policy-packet", "effectiveYear": 2026, "pages": 3, "sha256": "9b1e...c72a"},
    {"fileId": "doc-00422", "family": "policy-endorsement", "effectiveYear": 2026, "pages": 1, "sha256": "1c4a...08be"},
    {"fileId": "doc-00423", "family": "commercial-policy-packet", "effectiveYear": 2027, "pages": 3, "sha256": "77de...1f02"}
  ],
  "question": {
    "questionId": "q-2026-12-25-001",
    "text": "Which EMEA commercial policies effective in 2026 have a commercial general liability limit above USD 1,000,000?",
    "caller": {"tenant": "northstar-demo", "role": "underwriter", "regionScope": "EMEA"}
  }
}
```

### Intermediate: parse brick and relational artifacts

The parser creates typed tables rather than one flat string. Each row carries the parsing method and page provenance:

```json
{
  "documentId": "doc-00421",
  "parsingMethod": "text-layer+layout-v1.4.2",
  "tables": {
    "line_df": [
      {"lineId": "p1-l1", "page": 1, "text": "Policy Number: PL-2048", "bbox": [72, 146, 420, 170], "parsingMethod": "text-layer"},
      {"lineId": "p1-l2", "page": 1, "text": "Policy Period: 2026-01-01 to 2026-12-31", "bbox": [72, 190, 520, 214], "parsingMethod": "text-layer"}
    ],
    "table_df": [
      {"tableId": "p1-t1", "page": 1, "caption": "COVERAGE LIMITS", "bbox": [72, 260, 540, 390]}
    ],
    "table_cells": [
      {"tableId": "p1-t1", "row": 0, "column": "coverage", "value": "Commercial General Liability", "parsingMethod": "text-layer"},
      {"tableId": "p1-t1", "row": 0, "column": "limit", "value": "USD 2,500,000", "parsingMethod": "text-layer", "numericValue": 2500000, "currency": "USD"}
    ],
    "toc": [{"title": "POLICY SCHEDULE", "page": 1}],
    "crossReferences": []
  },
  "warnings": [{"code": "OCR_LOW_CONFIDENCE_TOKEN", "page": 3, "token": "Seepage", "confidence": 0.62}]
}
```

A table representation ladder prevents flattening high-value grids. The same table may remain row lines when simple, become a separate `table_df` when layout matters, and become typed columns only when cells can be reliably normalized:

| Representation level | When to use | Risk if forced too early |
|---|---|---|
| Row as line | Simple one-row or non-tabular mentions | Column relationships lost |
| Separate table object | Grid needs structure/captions | Still fuzzy for arithmetic |
| Typed columns | Header/data types and units reliable | Wrong type coercion |
| Heterogeneous columns | Multiple value shapes or footnotes | High complexity and review burden |

The parser should escalate only when diagnostics show need—for example, a table with merged headers or a page where simple text extraction loses cell boundaries. Record `parsingMethod` per row so adaptive parsing can mix plain text extraction and a richer OCR/layout/VLM engine on one document without losing provenance. DocuSign's production pipeline similarly decouples text-layer parsing, OCR, rasterization, layout detection and table-focused vision-language models, then caches preprocessing artifacts for reuse across extraction tiers [RES-DOCUSIGN-SCALE-ARCH]. Octus reports treating tables as first-class objects and measuring OCR failures by severity because a misread digit can look valid while a garbled word is visibly wrong [RES-OCTUS-DOC-PIPELINE].

### Intermediate: question parsing and corpus index

Question parsing turns natural language into typed tables, not a prompt string:

```json
{
  "questionId": "q-2026-12-25-001",
  "intent": "column",
  "concepts": [
    {"term": "commercial general liability limit", "concept": "coverageLimit", "doctype": "commercial-policy-packet"},
    {"term": "EMEA", "concept": "region", "value": "EMEA"}
  ],
  "filters": [{"field": "region", "op": "=", "value": "EMEA"}, {"field": "effectiveYear", "op": "=", "value": 2026}],
  "keywords": ["commercial general liability", "coverage limit", "CGL limit"],
  "sqlCandidate": "SELECT file_id, file_name, policy_number FROM corpus_index WHERE region = 'EMEA' AND effective_year = 2026 AND doc_type = 'commercial-policy-packet'"
}
```

The corpus index is populated once per document by a hierarchical question cascade:

```json
{
  "row": {
    "fileId": "doc-00421",
    "fileName": "policy_packet.pdf",
    "doctype": "commercial-policy-packet",
    "effectiveYear": 2026,
    "region": "EMEA",
    "policyNumber": "PL-2048",
    "keywords": ["commercial general liability", "flood exclusion", "property damage"],
    "toc": ["POLICY SCHEDULE", "ENDORSEMENTS", "EXCLUSIONS AND CONDITIONS"],
    "sourceHash": "9b1e...c72a"
  },
  "provenance": {"cascadeVersion": "3.1", "questionId": "q-index-doc-00421", "parsingMethod": "text-layer+layout-v1.4.2"}
}
```

TDS describes encoding expert knowledge in five small relational tables—cascade rules, concept keywords, concept relations, doctype routing, and nomenclature—rather than relying on an LLM-extracted knowledge graph for every corpus classification [RES-TDS-DOC-INTEL]. The index helps filter the archive before retrieving text; it does not replace document-level evidence.

### Intermediate: retrieval and controlled extraction

The dispatcher sees a `column`-style intent and uses SQL filtering on the index before running any per-document extraction:

```json
{
  "dispatch": {
    "questionId": "q-2026-12-25-001",
    "route": "SQL_FILTER_THEN_DOCUMENT_EXTRACTION",
    "candidateFileIds": ["doc-00421"],
    "rejectedByFilter": ["doc-00423"],
    "reasons": ["region/effectiveYear filter", "doctype match"],
    "usedEmbeddingSearch": false,
    "auditLogId": "audit-2026-12-25-001"
  },
  "retrieval": [
    {"documentId": "doc-00421", "page": 1, "tableId": "p1-t1", "quote": "Commercial General Liability | USD 2,500,000", "bbox": [300, 292, 540, 316]}
  ],
  "extraction": {
    "schema": "policy-field-extraction@2.1.0",
    "field": "coverageLimit",
    "value": {"amount": 2500000, "currency": "USD"},
    "status": "FOUND",
    "evidence": [{"documentId": "doc-00421", "page": 1, "quote": "Commercial General Liability | USD 2,500,000"}],
    "grounding": "supported_by_span"
  }
}
```

For a question such as "Summarize the key exclusions and explain what they mean", the dispatcher chooses a hybrid or document route: SQL narrows candidate files, structure-first retrieval selects pages/TOC sections, and controlled generation composes text only over accepted extracted fields and cited passages. A question with no matching document or insufficient evidence returns an auditable abstention:

```json
{
  "questionId": "q-2026-12-25-002",
  "status": "NOT_FOUND",
  "answer": null,
  "evidence": {
    "parsedCoverage": {"documentsSearched": 3, "pagesParsed": 7, "tablesExtracted": 2},
    "vocabularySearched": ["business interruption", "cyber exclusion"],
    "candidatesReviewed": ["doc-00421", "doc-00422", "doc-00423"],
    "reason": "No policy in the filtered 2026 EMEA corpus contains the requested concept with a supporting span."
  }
}
```

![Figure 19.1 — Four-brick dispatch with typed artifacts and audit trail](../../shared/diagrams/build/v4-four-brick-dispatch.svg)

*Figure 19.1. Document parsing, question parsing, structure-first retrieval/SQL filtering, and controlled extraction exchange typed artifacts and explicit audit decisions. Source: `shared/diagrams/v4-four-brick-dispatch.dot`.*

## Parsing depth and the pipeline-versus-VLM choice

The 2026 document-parsing survey organizes parsing approaches into modular pipeline systems and unified vision-language models [RES-DOCPARSING-SURVEY-2026]. The modular track detects layout, recognizes text/OCR, parses tables, formulas, charts, and other visual elements, and composes them. The unified track lets a vision-language model map a page image directly to structured output, with end-to-end and multi-stage variants. In practice, production systems may use a mixture: lightweight text and layout detection for most pages, a VLM/OCR specialist for difficult tables or scans, and typed post-processing for validation.

| Question | Modular pipeline may win when | Unified VLM may win when |
|---|---|---|
| Need page/bbox evidence and auditable spans | Explicit blocks, spans, coordinates | Must require and verify coordinates |
| Rare table layouts or complex charts | Specialist table/visual models | End-to-end page understanding with multimodal context |
| Latency/cost at millions of pages | Cache/dedicated CPU/GPU components | Batch VLM with predictable page limits |
| Rapid new document family | Retrain/compose smaller components | Prompt/fine-tune unified model, but evaluate hallucination/evidence |
| Regulatory inspectability | Separate stages and cached artifacts | Need stronger structured output/verification wrapper |

DocuSign's production architecture separates CPU-heavy preprocessing from GPU inference, uses layout detection and specialized table handling, and caches preprocessing artifacts for reuse across multiple extraction tiers [RES-DOCUSIGN-SCALE-ARCH]. Octus runs per-document fan-out jobs with idempotent Prepare/Extract/Index stages and reports that ingestion quality caps retrieval quality: no reranker can surface a cell that OCR never extracted [RES-OCTUS-DOC-PIPELINE]. TDS adds a practical parser rule: preserve rich outputs—lines, tables, images, columns, TOC, cross-references—and escalate parsing adaptively only when a question or generation failure requires it [RES-TDS-DOC-INTEL].

## Question parsing, expert vocabulary, and the corpus index

A domain expert already knows that "franchise" may map to "deductible", that a policy may be called a "schedule" or "declarations page", and that an internal product code refers to a specific coverage form. Embeddings do not reliably preserve those exact equivalences. TDS's recommendation is to make expert vocabulary a central, versioned artifact: dictionaries of synonyms, disambiguations, cross-product equivalences, and typo variants [RES-TDS-DOC-INTEL]. In this book, those dictionaries are constrained by ontology/task contracts (Chapter 3) and subject to review (Chapters 9 and 20).

The curated relational ontology is an explicit alternative to a graph-first design for some workloads. Five small tables can route document types and questions more transparently than a large extracted knowledge graph:

```json
{
  "cascadeRules": [{"ruleId": "CR-01", "when": "docType=commercial-policy-packet", "ask": "policyNumber, effectiveYear, region, coverageLimit"}],
  "conceptKeywords": [{"concept": "coverageLimit", "terms": ["commercial general liability limit", "CGL limit", "general liability limit"]}],
  "conceptRelations": [{"from": "policy", "relation": "hasCoverage", "to": "coverageLimit"}],
  "doctypeRouting": [{"docType": "commercial-policy-packet", "handler": "policy-pipeline-v2"}],
  "nomenclature": [{"raw": "CGL", "canonical": "commercialGeneralLiability"}]
}
```

This is not an argument that formal ontologies or graphs are never useful. A curated table layer is strong for ownership, freshness, low-cost auditing, and deterministic routing; RDF/OWL, property graphs, or an operational ontology are better when you need cross-domain inference, path queries, shared identifiers, or action semantics. The Volume IV engineering reference should let teams choose explicitly rather than treating "ontology" and "knowledge graph" as automatic defaults.

In Synanton terms, this layer maps to SCEP/Content Extractor for source/evidence and parser artifacts [CE-REPO], Ontony for semantic extraction/interpretation contracts and review proposals [ON-REPO], Syntology for versioned ontology identity where used, Experiment Factory for pinned evaluation and reproducibility, and GraphLab/Relix for graph/projection boundaries only when accepted assertions cross that boundary [GL-REPO]. Platform orchestration and hardware/queue ownership remain design/architecture responsibilities rather than established whole-platform capabilities [SYN-MATURITY].

## Production orchestration, caching, queues, and economics

At scale, the expensive mistakes are rarely "we used the wrong prompt". They are re-OCR of the same archive, running every field through a frontier model, mixing live and bulk traffic, losing state on a retry, or paying for retrieval without measuring the cost of review and correction. Three vendor-reported patterns are useful reference points:

- **DocuSign architecture** describes decoupled application/storage/AI-platform layers, an AI Orchestrator with preprocessing, inference and post-processing, preprocessing artifact caching with TTL, model routing between small distilled models and frontier reasoning models, context compression from large documents to focused spans, and separate live/bulk/workflow queues [RES-DOCUSIGN-SCALE-ARCH].
- **Octus pipeline** describes one restartable job per document with large fan-out, idempotent re-runs, per-document status metrics, self-hosted OCR to control cost and data boundary, and a table-first ingestion contract [RES-OCTUS-DOC-PIPELINE].
- **TDS dispatch** describes deterministic routing and audit over four bricks, with a relational storage layer and query logs supporting replay, cost measurement and per-failure-mode evaluation [RES-TDS-DOC-INTEL].

A simple cost model for a corpus question should separate:

```text
cost_per_correct_decision =
  parsed_pages * OCR_or_parser_cost_per_page
  + retrieval/index cost
  + small_model_calls * cost_per_call
  + escalated_teacher_calls * teacher_cost
  + human_review_minutes * loaded_review_cost_per_minute
  + retry/reingest overhead
  + allocated training/eval cost (only when adaptation is used)
```

The denominator is correct decisions, no raw document count. Cache reuse and a cheap parser can improve the economics only if their failure modes do not create expensive downstream review. Similarly, a small distilled model's low per-call cost remains meaningful only when evaluation shows acceptable evidence support and high-risk slices. These patterns are vendor-reported; each team must measure its own page mix, OCR quality, model pricing and reviewer costs.

![Figure 19.2 — Curated relational ontology and corpus index](../../shared/diagrams/build/v4-corpus-index-ontology.svg)

*Figure 19.2. A small curated vocabulary/cascade layer populates a relational corpus index and routes column, document, or hybrid questions. Source: `shared/diagrams/v4-corpus-index-ontology.dot`.*

## Evaluation, security, and audit

TDS recommends evaluating process failure modes rather than one aggregate score: separate failures by question type, table representation, exact identifiers, negation, listing completeness, and absence justification. DocuSign's custom-extraction pipeline evaluates without pre-built ground truth using repurposed standard datasets, synthetic candidate fields and LLM-as-a-judge with online acceptance/revision telemetry [RES-DOCUSIGN-CUSTOM-EXTRACTIONS]. Octus grades OCR discrepancies by severity—missing table rows or headers, flattened tables, misread digits and spurious date symbols—because high-severity errors can look valid and poison downstream answers [RES-OCTUS-DOC-PIPELINE]. The arXiv survey adds a reminder that benchmark metrics are task- and application-dependent, and robustness to complex layouts, VLM reliability/hallucination, and inference efficiency remain open challenges [RES-DOCPARSING-SURVEY-2026].

Security requirements follow naturally from the architecture: extract-table and document text are untrusted content, so prompt injection embedded in a page cannot be allowed to invoke tools; tenant isolation and document-level access control must apply before parsing/retrieval/caching; derived artifacts such as OCR JSON, embeddings, `llm_raw_json`, query logs and corpus-index cells need retention and GDPR handling; and audit trails must connect question, filters, parser method, model/template version, evidence spans and final typed output [RES-TDS-DOC-INTEL]. DocuSign separates training data from live inference, anonymizes through a compliance process and restricts data use [RES-DOCUSIGN-SLM], while Octus emphasizes a self-hosted OCR boundary for access-controlled credit documents [RES-OCTUS-DOC-PIPELINE].

![Figure 19.3 — Production orchestration, queues, cache, and evaluation loop](../../shared/diagrams/build/v4-production-orchestration.svg)

*Figure 19.3. A production document pipeline isolates preprocessing/cache, model tiers, queue lanes, post-processing validation, storage/index, and evaluation feedback. Source: `shared/diagrams/v4-production-orchestration.dot`.*

## Verification and review

Use this checklist before treating a deterministic document-intelligence pipeline as production-ready:

1. **Parsed artifact completeness:** for a sample of pages, every table has caption/header/cell provenance and `parsingMethod`; low-confidence OCR tokens route to review rather than silent acceptance.
2. **Question parsing:** table/column questions produce valid typed filters; ambiguous questions expose clarification or an explicit route; typo/dictionary variants resolve against a versioned vocabulary.
3. **Dispatch audit:** every question records route, filters, candidate set, embedding fallback use, selected parser/model versions and rejected candidates with reasons.
4. **SQL vs RAG boundaries:** counting/aggregation questions produce parameterized SQL rather than document summaries; content questions cite exact pages; hybrid questions show both steps.
5. **Controlled generation:** extracted values validate against schema/domain rules; unsupported claims are rejected; "not found" responses include what was searched.
6. **Table quality:** test misread digit, dropped header/row, flattened table and merged-cell fixtures; high-severity errors must not be silently accepted.
7. **Economics:** cost and latency are measured per accepted/correct decision on live and bulk lanes, including OCR/parsing cache hits, retries, teacher escalation and review.
8. **Security:** prompt injection in a document cannot trigger tools; cross-tenant/corpus access and derived-data deletion tests pass.
9. **Synanton boundary:** document parsing/evidence and semantic extraction stay within their declared authority; no candidate is promoted to accepted assertion or graph projection without policy/review.

## Implementation notes: a compact deterministic dispatch fixture

A minimal local implementation can represent the four bricks with plain files and standard-library Python:

```text
dispatch-lab/
  corpus_index.jsonl          # one row per document; typed columns + source hash
  parsed/doc-00421/tables/    # line_df, table_df, table_cells, toc, cross_refs
  questions/q-001.json         # parsed intent, filters, keywords, scope
  ontology/
    cascade_rules.json
    concept_keywords.json
    concept_relations.json
    doctype_routing.json
    nomenclature.json
  runs/audit-...json           # dispatch decision, evidence, model/parser versions
```

For a first vertical slice, run three inspections: (1) ask a column/count question and confirm SQL filters candidates before document extraction; (2) ask a content question and confirm page citations come from retrieved spans; (3) ask an unanswerable question and confirm the response explains coverage/vocabulary/pages searched. Keep all values synthetic.

## Production boundary: deterministic dispatch integration and exception handling

Chapter 19's companion lab is an executable simulation of dispatch decisions, custom-field evaluation, table-failure severity and cost assumptions. It is deliberately small: it uses synthetic fixtures and Python files rather than production OCR, vector databases, queues, multi-tenant IAM or external model services. The production architecture should preserve the lab's contracts while adding the operational controls from Chapters 15–18.

| Capability | Deterministic lab in this repository | Production implementation requirement |
|---|---|---|
| Corpus index and SQL filtering | JSON/JSONL fixtures and in-memory filters | Tenant-scoped relational/columnar store with indexed typed columns and access controls |
| Parser artifacts | Synthetic parsed documents | Versioned PDF/OCR/layout pipeline with page/table/bbox provenance and failure recovery |
| Dispatch audit | Recorded route decisions | Append-only audit events with question/document/policy/parser/model versions and idempotency keys |
| Curated vocabulary | Versioned JSON dictionaries | Reviewed ontology/nomenclature release with ownership, change history and rollback |
| Custom-field TFA | Synthetic sample evaluation | Human-approved sample workflow, acceptance/revision telemetry and bulk-activation gates |
| Cost model | Illustrative assumptions | Measured page/model/teacher/review/cache costs per accepted correct decision, by slice |
| Security/tenant isolation | Not exercised | Tenant-scoped storage/keys, retrieval filters, redaction/minimization, prompt-injection tests and provider review |
| Feedback loop | Offline report | Ch17 monitoring/drift artifacts feeding review, dataset, training, evaluation and registry gates |

### Exception handling and integration contract

Dispatch rules should produce typed outcomes rather than free-form failure messages:

- **`NEEDS_CLARIFICATION`:** question intent/entity or filter is underspecified; return the missing slot(s) and do not run expensive extraction.
- **`NO_CANDIDATES`:** deterministic filters exclude every document; return filter scope and counts so the user can widen safely.
- **`PARSING_PARTIAL`:** a page/table needed for the requested field failed parsing or has unresolved critical warnings; route the affected field to retry/parse repair or review, while returning unaffected accepted fields.
- **`EXTRACTION_ABSTAINED`:** retrieval found candidates but no span supports the value; include pages/tables searched, vocabulary versions and candidate IDs.
- **`ROUTE_BUDGET_EXHAUSTED`:** cost/latency/retry budget exhausted; return a controlled partial/deferred response with audit ID and fallback route, never an unverified answer.
- **`POLICY_BLOCKED`:** security, tenant scope or high-risk authority gate forbids an action/value; explain the applicable policy class and review path without exposing protected content.

Integrate dispatch with the router from Chapter 16 by passing typed route decisions and budgets through one audit envelope. A request that changes route because a parser warning or model version changed must record why; otherwise a later reviewer or operator cannot tell whether the answer changed because the question changed, the documents changed, or the implementation changed. Keep cached parse artifacts reusable across questions, but never let a cached answer bypass current policy, access control or schema version checks.

## Common mistakes and trade-offs

- **Treating vector search as the only retrieval mechanism.** Structure, classification, TOC, keywords and SQL filters often produce better precision and auditability on enterprise corpora.
- **Flattening every table into text.** A correct word can still be attached to the wrong row/column; preserve table objects and escalate representation carefully.
- **Building a knowledge graph by default when a curated table answers the question.** Choose expressive graph/ontology only when inference, path semantics or shared cross-domain identity justify the cost.
- **Letting an agent choose tools invisibly.** Explicit dispatch and audit are easier to test and defend in regulated workflows.
- **Pricing only model calls.** OCR parsing, caching, retries, review and re-indexing dominate total cost at archive scale.
- **Confusing extracted values with accepted facts.** Typed extraction still needs evidence, validation and domain authority.
- **Ignoring scope limits.** PDF parsing, homogeneous corpora and case-file routing have different constraints; do not promise one architecture for all.

## Exercises with expected outcomes

1. **Build a corpus index:** create five synthetic policy rows with document type, effective year, region, keywords and source hash. Ask three questions—one column/count, one content lookup, one unanswerable—and route each via explicit decisions. **Expected:** SQL handles the count, retrieval/extraction cites pages for content, and the unanswerable question returns an evidence-backed abstention.
2. **Table escalation test:** convert one simple table and one merged-header table into representation levels, then deliberately misread a digit and drop a header. **Expected:** the severity check flags high-severity errors and blocks automatic acceptance.
3. **Vocabulary and dispatch audit:** add a typo/pseudonym for “commercial general liability limit” to an expert dictionary and show how the question parser resolves it. **Expected:** the parse records the dictionary version and matched keyword; no hidden agent route is used.
4. **Cost comparison:** compare a full-document frontier-model call, a cached small-model extraction, and a SQL-filtered retrieval path on the same five documents. **Expected:** a table reports cost/latency per correct decision and names assumptions.

## Summary

Deterministic dispatch adds a production-grade spine to domain-adaptive document intelligence: rich parsing artifacts, typed question/task parsing, structure-first retrieval and SQL filtering, controlled typed extraction/generation, a curated corpus index, explicit audit and per-failure-mode evaluation. It complements, rather than replaces, the model-adaptation lifecycle in earlier chapters: parsing and retrieval should fix what they can before expensive model training is considered. Vendor case studies and practitioner guidance provide useful patterns and reported economics, but their numbers and opinions must be scoped and locally verified. The next and final chapter integrates both the deterministic pipeline and the adaptive model lifecycle in a single end-to-end capstone.

## References

- **[RES-TDS-DOC-INTEL]** Angela Shi and Kezhan Shi, "Enterprise Document Intelligence: A Series on Building RAG Brick by Brick, from Minimal to Corpus scale," *Towards Data Science*, May 2026, https://towardsdatascience.com/document-intelligence-a-series-on-building-rag-brick-by-brick-from-minimal-to-corpus-scale/ (practitioner series; local snapshot reviewed; verify access/licensing before publication).
- **[RES-DOCUSIGN-SCALE-ARCH]** Docusign AI Team, "Architecting for Millions: How Docusign Processes Contracts at Scale," vendor engineering blog, 2026, https://www.docusign.com/blog/architecting-for-millions-how-docusign-processes-agreements-at-scale (vendor-reported).
- **[RES-DOCUSIGN-CUSTOM-EXTRACTIONS]** Docusign AI Team, "Turning a Loose Field Definition Into a Reliable Contract Extraction," vendor engineering blog, 2026, https://www.docusign.com/blog/how-docusign-enables-custom-extractions (vendor-reported).
- **[RES-OCTUS-DOC-PIPELINE]** Yihnew Eshetu and Jhonatan Acelas, "Inside the document extraction pipeline behind CreditAI," Octus engineering blog, Aug 2026, https://octus.com/resources/blog/inside-the-document-extraction-pipeline-behind-credit-ai/ (vendor-reported).
- **[RES-DOCPARSING-SURVEY-2026]** Qintong Zhang et al., "Document Parsing Unveiled: Techniques, Challenges, and Prospects for Structured Data Extraction," arXiv:2410.21169v5, 2026, https://arxiv.org/html/2410.21169v5 (research survey/preprint).
- **[RES-DOCUSIGN-SLM]** Docusign AI Team, "How a Small Model Learned to Do a Large Model's Job at Docusign's Scale," vendor engineering blog, 2026, https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale (vendor-reported).
- **[DOC-MLFLOW-EVAL]** MLflow, "MLflow Model Evaluation," https://mlflow.org/docs/latest/ml/evaluation (project documentation; verify current APIs).
- **[STD-PROV-O]** W3C, "PROV-O: The PROV Ontology," https://www.w3.org/TR/prov-o/ (normative standard).
- **[STD-NIST-GENAI]** NIST, "Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile (AI 600-1)," https://doi.org/10.6028/NIST.AI.600-1 (government framework).
- **[CE-REPO]** Synanton Content Extractor / SCEP, pinned repository baseline recorded in `knowledge-base/repository-status/status.json`.
- **[ON-REPO]** Synanton Ontony, pinned repository baseline recorded in `knowledge-base/repository-status/status.json`.
- **[GL-REPO]** Synanton GraphLab, pinned repository baseline recorded in `knowledge-base/repository-status/status.json`.
- **[SYN-MATURITY]** Synanton, "Uniqueness, Strengths, and Comparison," local architecture review document, `synanton/` collection.
