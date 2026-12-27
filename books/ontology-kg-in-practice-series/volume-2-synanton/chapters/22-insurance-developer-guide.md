# Developer Guide: Build an Insurance Knowledge System with Synanton

**Companion implementation guide for Volume II**  
**Status:** Proposed developer walkthrough. No step is Verified until executed against pinned code with retained test evidence.

## Learning objectives

Trace an insurance document from immutable source registration through parsing, semantic extraction, evidence validation, ontology binding, graph projection, retrieval, and policy revision. Distinguish an extracted candidate from an accepted, evidence-backed assertion.

## 1. Start with a business question

A customer asks: “Does policy POL-001 cover basement equipment damaged by flood water, what limit applies, and which conditions or exclusions qualify the answer?”

Keyword search alone is insufficient. The answer may depend on base wording, policy schedule, endorsement, exclusions, definitions, effective dates, and revision. A claims guide explains how to notify a loss; it does not itself grant coverage.

Use an original, synthetic, rights-cleared corpus:

| File | Role | Example content |
|---|---|---|
| policy-001.pdf | Base policy | Insuring agreement, definitions, general conditions |
| schedule-001.pdf | Contract schedule | Policy number, insured location, period, deductible |
| endorsement-001.pdf | Extension | Basement equipment sublimit and conditions |
| exclusions-001.pdf | Exclusions | Gradual seepage and excluded circumstances |
| claims-guide-001.pdf | Process guidance | Notification, mitigation, evidence submission |
| policy-002.pdf | Later revision | Changed deductible and a new exclusion |

All amounts, clauses, policy identifiers, and dates in this chapter are illustrative. Do not use customer policies or assume public PDFs are licensed for processing, redistribution, or model training.

### 1.1 Why policy and claims intelligence is the beachhead

Insurance decisions combine contractual interpretation with changing facts and evidence. A single commercial property claim may require an analyst to establish the legal entity and insured location, the applicable policy and period, effective schedules and endorsements, the insured property/interest, the event and its date, potentially relevant coverage grants, definitions, conditions, exclusions, sublimits and deductibles, the evidence for each factual proposition, what is missing or disputed, and which specialist or authority must review the case.

That work is document-heavy and evidence-sensitive, which makes policy-and-claims intelligence a bounded first application for Synanton. The initial promise is not an autonomous coverage decision. It is a **reviewable, evidence-backed work product** that assembles a traceable policy-and-claim context, shows potentially relevant terms, preserves conflicts and unknowns, and prepares a structured review package for an authorized specialist. Models propose candidates; deterministic validation and governed review decide what becomes accepted knowledge.

### 1.2 Central failure modes and required behavior

| Failure mode | Example | Required system behavior |
|---|---|---|
| Version ambiguity | Analyst reads an obsolete wording | Resolve applicable document/effective version; retain superseded record |
| Fragmented meaning | Limit appears in a schedule and is amended by endorsement | Connect clause, schedule, endorsement, and covered subject |
| Entity ambiguity | Similar insured names or multiple locations | Preserve candidate identities and require resolution where material |
| Unsupported inference | Model treats a reported cause as established fact | Separate allegation, observation, expert opinion, contractual text, and accepted fact |
| Missing evidence | Claim file lacks proof of damage date | State the gap; absence is not negation |
| Contradiction | Two reports give different incident dates | Preserve both assertions, provenance, and review status |
| Hidden dependency | Changed endorsement affects open claims | Identify potentially affected policies, coverages, and cases |
| Untraceable answer | Summary has no source coordinates | Return claim/evidence pairs with inspectable source references |

These failure modes are the acceptance target for this developer guide; they are not claims that every control is implemented in the current platform.

### 1.3 Users, scope, and authority boundary

Primary users are claims handlers, senior claims specialists, coverage counsel/legal reviewers, underwriters, claims operations managers, and knowledge/ontology stewards. Their common need is to understand a policy-and-claim context and see what remains uncertain—not to replace the systems of record or professional judgment.

The first workflow starts with a claim file and candidate policy package and ends with a reviewable analysis package for a qualified person. It does **not** bind or amend cover, make a final coverage determination autonomously, authorize payment or denial, infer fraud from weak signals, treat extracted statements as verified facts, or replace policy administration and claims systems. Coverage/claim decisions remain with the authorized business process; enterprise authorization and governed agent actions are developed in [Volume III](../../volume-3-enterprise-context-ecosystem/index.md).

### 1.4 Business-scenario variant: commercial-property water-damage claim

The `POL-001` home-flood example remains the reproducible tutorial fixture (`scn-v2-home-flood-v1`). A second, explicitly labelled business-scenario variant illustrates a commercial-property claim without creating a competing core identity. Its canonical records live in the shared registry under `scn-v2-iki-warehouse-v1`:

| Role | Canonical local ID | Qualified reference / note |
|---|---|---|
| Policy | `P-100` revision `v3` | `scn-v2-iki-warehouse-v1:policy:P-100` |
| Policy wording | `P-100` revision `v3` | `scn-v2-iki-warehouse-v1:document:P-100@v3` |
| Schedule | `S-100` revision `v2` | `scn-v2-iki-warehouse-v1:document:S-100@v2` |
| Endorsement | `E-17` | `scn-v2-iki-warehouse-v1:document:E-17@issued-after-inception` (qualified form required: another scenario also uses local label `E-17`) |
| First notification | `FNOL-900` | `scn-v2-iki-warehouse-v1:document:FNOL-900@v1` |
| Engineer report | `ENG-44` | `scn-v2-iki-warehouse-v1:document:ENG-44@v1` |
| Broker email | `EMAIL-31` | `scn-v2-iki-warehouse-v1:document:EMAIL-31@v1` |
| Claim | `C-900` | `scn-v2-iki-warehouse-v1:claim:C-900` |

A commercial insured reports water damage at a warehouse. The package includes policy wording, a schedule identifying the insured and location, an endorsement changing a property limit, a broker email requesting a location update, a first notification of loss, photographs, a mitigation invoice, an adjuster report, and a building engineer report. The initial notification says the incident occurred on 12 March; the engineer report suggests the visible damage may have developed over a longer period; the broker email requests a location amendment, but the records do not yet establish insurer acceptance or its effective date.

Questions to resolve: which policy/period are candidates; whether the schedule identifies the damaged warehouse; whether the location was included at the relevant time; what the endorsement changes and when; whether the broker email proves a request, agreement, or correspondence only; what chronology each source supports; which grants/exclusions/sublimits/deductibles a specialist should inspect; which facts are established, alleged, disputed, or unknown; and what evidence is missing. The expected result is a structured case context, not a binary coverage verdict:

| Topic | Candidate finding | Evidence state | Human action |
|---|---|---|---|
| Insured identity | Candidate legal entity matched to policy | Schedule-supported; identity resolution needs confirmation | Confirm entity |
| Location | Warehouse address appears in claim and engineering report | Address match; schedule relation needs validation | Confirm insured location |
| Policy period | Candidate policy covers reported date | Derived from policy dates and reported date | Verify date and contract |
| Location amendment | Broker requested a change | Request evidenced; acceptance/effective date not established | Retrieve insurer confirmation |
| Cause/chronology | Sudden event reported; gradual development suggested | Conflicting source assertions | Review technical evidence |
| Coverage terms | Water-damage wording and exclusions identified | Exact versions and citations retrieved | Interpret contract |
| Financial terms | Schedule/endorsement candidate limits | Amendment relationship needs effective-date resolution | Confirm applicable limit |
| Missing information | No clear acceptance record for location change | Explicit evidence gap | Request missing record |

This is a design-only business scenario; its entity and document IDs are registered so examples cannot drift into contradictory identities. Shared identity rules are in [`../../shared/identity-registry.md`](../../shared/identity-registry.md); evidence and epistemic terminology are in [`../../shared/terminology-and-evidence-contract.md`](../../shared/terminology-and-evidence-contract.md).

## 2. Prepare and freeze the corpus

Prepare expected document relationships, structural elements, evidence spans, assertions, and answers independently of the pipeline. Freeze source digests and the gold-manifest digest before model runs.

Illustrative manifest (not an existing Synanton API or schema):

~~~yaml
corpus_id: synthetic-home-flood-v1
rights:
  status: authored-synthetic
  permitted_uses: [local-testing, evaluation, publication]
documents:
  - document_id: POL-001
    revision_id: r1
    file: policy-001.pdf
    document_type: policy_wording
    jurisdiction: NL
    effective_from: 2026-01-01
  - document_id: POL-001-END-01
    revision_id: r1
    file: endorsement-001.pdf
    document_type: endorsement
    effective_from: 2026-01-01
~~~

For every original file preserve stable document ID, revision, SHA-256 digest, byte length, media type, source location, rights decision, jurisdiction, and effective period. A corrected scan or later edition is a new revision; never overwrite historical source bytes.

The commercial-property business-scenario variant uses the same manifest contract with the registered `scn-v2-iki-warehouse-v1` identities (`P-100`, `S-100`, `E-17`, `FNOL-900`, `ENG-44`, `EMAIL-31`, `C-900`). It is a labelled design variant, not a replacement for the canonical `POL-001` tutorial fixture; use the qualified form whenever `E-17` could be confused with the field-guide research fixture.

The independent gold package should include expected document identities, page/heading/table structure, exact source spans, expected entities and relations, positive/negative/ambiguous questions, and expected behavior after revision.

## 3. Register, parse, and preserve structure

### 3.1 Source identity and policy context

| Field | Example | Why it matters |
|---|---|---|
| document_id | POL-001-END-01 | Stable source identity |
| revision_id | r1 | Immutable edition |
| sha256 | Digest of original PDF bytes | Detects byte changes |
| policy_id | POL-001 | Connects related contract documents |
| document_type | endorsement | Selects interpretation task |
| effective_from/to | 2026-01-01 / open | Determines applicability |
| jurisdiction | NL | Constrains interpretation |
| rights_status | authored-synthetic | Controls permitted use |
| observed_at | Ingestion timestamp | Separates when known from when valid |

Do not connect two documents merely because filenames share a prefix. Resolve the policy relationship from explicit references in the schedule or source text; preserve unresolved links for review.

### 3.2 Parse more than plain text

Preserve page number, reading order, heading hierarchy, clause numbering, paragraphs, lists, footnotes, table boundaries, row labels, column headers, units, merged-cell relationships, and stable page coordinates where available.

Synthetic schedule:

| Coverage item | Sum insured | Deductible |
|---|---:|---:|
| Building | €350,000 | €500 |
| Contents | €75,000 | €500 |
| Basement equipment | See endorsement | See endorsement |

A flattened parser may retain “€500” but lose whether it is a deductible or a limit. That is a semantic failure even if text extraction succeeded.

Illustrative structural record:

~~~json
{
  "document_id": "POL-001-SCHEDULE",
  "revision_id": "r1",
  "page": 2,
  "block_id": "table-1-row-3",
  "row_label": "Basement equipment",
  "cells": [
    {"column": "Coverage item", "text": "Basement equipment"},
    {"column": "Sum insured", "text": "See endorsement"},
    {"column": "Deductible", "text": "See endorsement"}
  ]
}
~~~

This is explanatory JSON, not a claim about the current SCEP output schema.

### 3.3 Chunk without losing context

A chunk should retain clause heading, parent section, policy identity, page, table headers, and source offsets. Do not split “The limit is €5,000” from the heading that says the limit applies to basement equipment. Do not separate “This extension does not apply” from the text identifying “this extension.”

Store a stable chunk ID and canonical-text digest. If chunking changes, create a new processing artifact. Compare parser output with an independent structural gold manifest: page coverage, heading recovery, table-row/header recovery, reading order, and exact offset validity.

Typical failures include multi-column reading-order errors, footnotes detached from clauses, repeated page headers treated as content, scanned pages without a text layer, and numeric cells detached from units or row labels.

## 4. Extract insurance meaning as candidate assertions

Synthetic endorsement passage:

> Endorsement BE-01 — Basement equipment extension. Subject to the exclusions and conditions of the policy, accidental physical damage to fixed basement equipment caused by insured flood water is covered up to €5,000 in total during the period of insurance. The deductible shown in the schedule applies.

The extractor proposes structured meaning; it must not write directly to canonical graph identity.

~~~json
{
  "candidate_id": "cand-00017",
  "subject": {"type": "Coverage", "label": "Basement equipment extension"},
  "predicate": "has_sub_limit",
  "object": {"amount": 5000, "currency": "EUR"},
  "policy_id": "POL-001",
  "policy_revision": "r1",
  "source_document_id": "POL-001-END-01",
  "source_revision_id": "r1",
  "source_section": "Endorsement BE-01",
  "qualifiers": {
    "cause": "insured flood water",
    "damage_type": "accidental physical damage",
    "property_scope": "fixed basement equipment",
    "period": "period of insurance",
    "aggregate": true,
    "subject_to": ["policy exclusions", "policy conditions", "schedule deductible"]
  },
  "evidence": {
    "page": 1,
    "canonical_text_start": 0,
    "canonical_text_end": 999,
    "quoted_text": "Illustrative quote; offsets must be computed from canonical text"
  },
  "decision": "candidate"
}
~~~

Offsets above are placeholders. A real run must calculate offsets against frozen canonical text and verify the quote exactly. This is a teaching shape, not an existing Ontony response schema.

Extract related concepts separately:

| Candidate type | Source | Required interpretation |
|---|---|---|
| Policy identity | Schedule | Policy number, insured location, period |
| Coverage grant | Base wording | Insured event and property scope |
| Special extension | Endorsement | Basement-equipment extension |
| Sublimit | Endorsement | €5,000 aggregate limit |
| Deductible | Schedule / endorsement reference | Amount and applicable scope |
| Exclusion | Exclusions / policy wording | Excluded cause or circumstance |
| Condition | Policy wording | Requirement affecting applicability |
| Claims procedure | Claims guide | Notification steps, not coverage grant |

Preserve polarity, modality, attribution, time, jurisdiction, and conditions. “Is covered,” “is not covered,” “may request an inspection,” and “only while occupied” express different semantic types. An extractor that drops negation or scope can reverse policy meaning.

## 5. Validate evidence before admitting knowledge

Treat validation as separate gates:

1. Syntax: does the candidate satisfy the versioned task contract?
2. Source integrity: do document ID, revision, and digest match?
3. Span integrity: do offsets resolve to the exact quoted canonical text?
4. Semantic support: does the passage entail the complete subject–predicate–object assertion?
5. Qualifiers: are polarity, currency, period, jurisdiction, and conditions retained?
6. Ontology compatibility: are class and relation allowed by the pinned release?
7. Conflict checks: do competing assertions differ in scope or effective period?
8. Review policy: is human adjudication required?

A passage containing “€5,000” is not enough to support a sublimit unless it identifies what is limited, which policy it belongs to, and the applicable conditions.

| Candidate | Outcome | Reason |
|---|---|---|
| cand-00017 | Review, then accept only if all gates pass | Endorsement evidence and qualifiers checked |
| cand-00018 | Reject | Quote exists but supports a deductible, not a coverage limit |
| cand-00019 | Unresolved | “This extension” has two possible antecedents |
| cand-00020 | Reject | Evidence belongs to r0 while candidate claims r1 |
| cand-00021 | Review | Possible conflict; compare scope and effective dates |

Keep rejected and ambiguous candidates in the run record. They are necessary to calculate false positives, false negatives, and abstention quality. A reviewer should see the source page, highlighted evidence, candidate, ontology mapping, policy revision, competing evidence, and decision rationale. Approval does not authorize rewriting the source.

## 6. Bind the ontology and construct graph knowledge

An ontology provides the shared vocabulary and relationship rules. These labels are illustrative until tied to an exact, versioned insurance ontology release.

| Concept | Meaning |
|---|---|
| Policy | Contract and revision |
| Coverage | Grant of protection under defined circumstances |
| Exclusion | Circumstance or property outside the grant |
| Endorsement | Document that adds, removes, or modifies terms |
| Condition | Requirement affecting applicability or obligations |
| InsuredProperty | Property identified by the contract |
| InsuredEvent | Covered event category |
| Limit | Maximum amount within a defined scope |
| Deductible | Amount borne by the insured under the terms |
| Evidence | Source passage supporting or qualifying an assertion |

Potential relationships include HAS_COVERAGE, HAS_EXCLUSION, MODIFIED_BY, HAS_LIMIT, APPLIES_TO_PROPERTY, and SUPPORTED_BY. Exact identifiers, domains, ranges, and cardinalities must come from the selected release.

### Insurance concept families and epistemic status

The tutorial graph above is a small working slice, not a complete insurance ontology. A practical application model can grow across four concept families while remaining workflow-sized and versioned:

| Family | Initial concepts | Scope rule |
|---|---|---|
| Contract and product | Insurer, InsuranceProduct, Policy, PolicyVersion, PolicyPeriod, InsuredParty, AdditionalInsured, Broker/Intermediary, Schedule, Endorsement, Clause, Definition, CoverageGrant, Exclusion, Condition, Warranty, Limit, Sublimit, Deductible, Premium, TerritorialScope | Include only concepts used by the selected workflow |
| Risk and exposure | InsuredRisk, InsuredLocation, Building, Asset, BusinessActivity, Occupancy, ConstructionType, ProtectionMeasure, Hazard, Exposure, RiskSurvey, RiskImprovement, Valuation | Link to policy/claim evidence, not orphaned lists |
| Claim and loss | Claim, Claimant, LossEvent, Damage, CauseOfLoss, LossLocation, LossDate, ReportedCircumstance, ClaimCoverage, Reserve, Payment, Recovery, ServiceProvider, Adjuster, ExpertOpinion, Investigation | Separate allegation, observation, expert opinion, and accepted finding |
| Evidence and governance | SourceDocument, SourceVersion, EvidenceSpan, ExtractedAssertion, AssertionStatus, Provenance, Review, ValidationRun, Decision, Obligation, Task, User, Organization, Authorization, OntologyRelease | Bind to evidence/authority contracts; do not duplicate platform ownership |

Formal ontology vocabulary, classes, and validation patterns belong to Volume I; the ontology release lifecycle belongs to Syntology. This volume uses a bounded domain slice and the shared evidence contract rather than publishing a parallel glossary.

Insurance statements also need an **epistemic qualifier** separate from the candidate/accepted lifecycle. The shared contract defines `alleged`, `observed`, `asserted`, `expert_opinion`, `contractual_text`, `derived`, `reviewed`, `accepted_for_workflow`, `disputed`, and `unknown` as meaning/source-type qualifiers. A broker email is evidence of a request (`asserted`), not proof of contractual amendment; an engineer's cause assessment is `expert_opinion`; a clause sentence is `contractual_text`; an event-date-within-period check is `derived`; only an authorized workflow decision yields `accepted_for_workflow`. Keep polarity, modality, attribution, temporal scope, jurisdiction, and conditions on the assertion as well; dropping a qualifier can reverse policy meaning.

Responsibilities remain separate:
- Ontony proposes or interprets domain meaning under an explicit task and evidence contract.
- Syntology owns canonical ontology identity and release lifecycle.
- Deterministic binding verifies the intended immutable release and mapping compatibility.
- Graph construction consumes accepted assertions; it does not convert an unreviewed proposal into a fact.
- GraphLab supports research projections and experiments, not a second production ontology registry.

Conceptual accepted graph:

~~~text
Policy(POL-001, revision=r1)
  ├─ HAS_COVERAGE → Coverage(BasementEquipmentExtension)
  │    ├─ HAS_LIMIT → Limit(EUR 5000, aggregate=true)
  │    ├─ APPLIES_TO_PROPERTY → FixedBasementEquipment
  │    ├─ QUALIFIED_BY → InsuredFloodWater
  │    └─ MODIFIED_BY → Endorsement(BE-01)
  ├─ HAS_EXCLUSION → Exclusion(GradualSeepage)
  └─ HAS_SCHEDULE → Schedule(POL-001-SCHEDULE)
~~~

Every policy-fact edge must retain a path to the accepted assertion and its source evidence. A graph edge without source, revision, and interpretation provenance is not enough for an auditable answer.

### Cross-document claim assembly

Graph assembly is deliberately two-stage: local evidence interpretation proposes typed assertions for a clause, row, or short region; contextual assembly resolves references, versions, and scope across documents. For the `scn-v2-iki-warehouse-v1` commercial variant, assembly should:

1. resolve whether “ACME Warehousing” surfaces denote the same insured party;
2. resolve the claim address against location `L-2` without silently equating similar addresses;
3. connect `E-17` to `P-100` and the exact schedule item it amends;
4. compare the endorsement's asserted effective date with the reported event date;
5. preserve the `EMAIL-31` broker request as a request, not an accepted amendment;
6. preserve the `FNOL-900` cause as an allegation and the `ENG-44` assessment as expert opinion;
7. flag the tension between sudden-event and gradual-damage accounts as unresolved;
8. retrieve relevant coverage clauses/exclusions and emit a review package with explicit unknowns.

```text
Policy P-100 v3
  ├─ HAS_SCHEDULE → Schedule S-100 v2 → Location L-2
  ├─ HAS_ENDORSEMENT → Endorsement E-17 (amends candidate item; effective date unresolved)
  └─ HAS_COVERAGE → coverage terms subject to exclusions/conditions
Claim C-900
  ├─ CONCERNS → water-damage loss event
  ├─ SUPPORTED_BY → FNOL-900 (alleges burst pipe, 12 March)
  ├─ SUPPORTED_BY → ENG-44 (expert opinion: possible gradual ingress)
  └─ RELATED_TO → EMAIL-31 (records requested location amendment; acceptance unproven)
```

This graph labels candidate links and statement types; it does not promote a broker request to a contractual amendment or an FNOL statement to verified cause. Chapter 6's source-proposal/interpretation separation and Chapters 8–9's GraphLab/ontology-projection boundaries remain the authority for how local proposals become graph knowledge.

## 7. Search across documents, assertions, and evidence

| Retrieval mode | Example | Contribution |
|---|---|---|
| Lexical/full text | Find “basement equipment” | Exact term and clause discovery |
| Metadata | Policies effective in 2026 in NL | Policy/revision filtering |
| Semantic retrieval | Clauses discussing water ingress | Related wording, where implemented |
| Graph traversal | Which exclusions qualify this coverage? | Relationships among accepted assertions |
| Evidence lookup | Which page supports the €5,000 limit? | Trace from answer claim to source passage |

Test which policies are effective on a date; which endorsements mention basement equipment; which accepted assertions have valid evidence; which exclusions qualify a coverage in a specific revision; and which exact page supports the proposed answer.

Filter by tenant, authorization, policy identity, and applicable revision before showing results. Similarity is a retrieval signal, not proof of coverage. Do not present a planned vector index, graph query endpoint, or combined retrieval API as available unless pinned code and tests demonstrate it.

## 8. Compose an evidence-backed answer

Qualified answer for the synthetic example:

> For policy POL-001, revision r1, endorsement BE-01 provides a €5,000 aggregate sublimit for accidental physical damage to fixed basement equipment caused by insured flood water. The extension is subject to policy exclusions and conditions, and the schedule deductible applies. The documents alone do not establish whether a particular loss satisfies every condition.

Display policy and revision, source document and endorsement, page/clause, exact passage, amount and currency, conditions, effective period, jurisdiction, and unresolved questions. Return claim/evidence pairs rather than one untraceable generated paragraph. If the endorsement is missing, revision is unknown, or evidence conflicts, qualify the result or abstain.

A retrieved coverage clause does not establish that a specific claim is payable. Claim adjudication requires the complete contract, loss facts, and an authorized business process.

### Claims-workbench answer package

For a claims workbench, separate the work product into inspectable parts rather than one generated paragraph:

1. **Question and scope** — claim, candidate policy, location, date, and requested decision.
2. **Findings** — concise propositions with epistemic status (alleged, observed, expert opinion, contractual text, derived, disputed, unknown).
3. **Contract references** — exact policy wording, schedule, and endorsement versions.
4. **Supporting evidence** — source coordinates, exact passages/table cells, and document revision.
5. **Conflicts** — incompatible assertions, their sources, and unresolved status.
6. **Unknowns** — missing facts and unresolved applicability.
7. **Potential next steps** — records/questions for the responsible specialist.
8. **System provenance** — ontology release, validation/retrieval identities, and model/rule lineage where relevant.

A good result can be an explicit unresolved finding. For the commercial variant:

> **Location amendment — unresolved.** `EMAIL-31` records a broker request to add the warehouse location. The available evidence set does not include an insurer-issued endorsement or other authoritative confirmation establishing acceptance and effective date. `S-100` identifies a similarly named location, but address and entity equivalence have not been confirmed. A claims specialist should obtain the accepted amendment record before treating the location as covered.

This is a useful result even though it does not answer “covered or not covered”: it identifies the decision-critical gap and why it matters. Chapter 17 covers the retrieval/fusion mechanics and evidence-chain lineage that populate this package.

## 9. Process a policy revision and preserve history

Introduce policy-002.pdf as revision r2. In this synthetic fixture, the deductible increases from €500 to €750 and a new exclusion applies from 1 July 2026.

1. Register the new source revision and digest.
2. Preserve r1 and its evidence.
3. Compare structure and identify changed clauses.
4. Mark dependent assertions and projections as potentially stale.
5. Re-extract and validate affected scope where supported.
6. Create new accepted assertions with r2 provenance.
7. Refresh dependent graph projections and search artifacts.
8. Verify historical questions still resolve against r1.

| Changed element | Derived state to inspect | Example question |
|---|---|---|
| Deductible clause | Deductible assertion, summary, answer cache | What deductible applied under r1? |
| New exclusion | Exclusion assertion, graph paths, retrieval | Does the new exclusion qualify this extension? |
| Effective date | Applicability filters and temporal answer logic | Which terms applied on 15 June? |
| Unchanged claims guide | No content rebuild unless dependencies change | How do I notify a claim? |

Keep valid time (when a term applies) separate from observation time (when the system received it). Demonstrate selective invalidation only where implementation supports it; otherwise label it Proposed.

## 10. Evaluate the complete application

Freeze questions and expected evidence before running the pipeline. Include positive, negative, ambiguous, and missing-document cases.

| Test | Expected behavior |
|---|---|
| Direct endorsement limit question | Return €5,000 with exact endorsement evidence and conditions |
| Gradual seepage question | Return the relevant exclusion, not a positive coverage claim |
| Deductible question | Resolve schedule relationship and policy revision |
| Missing endorsement | Abstain; do not infer a sublimit |
| Ambiguous “this extension” | Preserve ambiguity or request review |
| Different effective dates | Preserve scopes and answer for requested date |
| Revision r2 | Use new deductible/exclusion only from effective date |
| Historical r1 | Preserve earlier terms and evidence |

Measure document and table structure, entity/relation precision and recall, exact evidence validity, semantic entailment, qualifier correctness, ontology compatibility, contradiction detection, search relevance, answer evidence coverage, unsupported-claim rate, abstention, revision impact, reproducibility, and recovery. Report denominators and rejected candidates; a validator that rejects nearly everything must not look successful.

### Task portfolio and product-oriented evaluation

Do not define one “insurance understanding” task. Use a portfolio of explicit, independently evaluable tasks, each with its own contract, ontology scope, positive/negative examples, uncertainty policy, and evaluator:

| Task | Input unit | Output |
|---|---|---|
| Document classification | Whole document or section | Document family/subtype and provenance |
| Table classification | Table plus context | Semantic table type and structural pattern |
| Clause segmentation | Page/section | Clause boundaries and hierarchy |
| Clause typing | Clause | Coverage, exclusion, condition, definition, limit, warranty, etc. |
| Entity extraction | Text/table region | Typed parties, locations, assets, policies, events |
| Attribute extraction | Local region | Dates, amounts, currencies, units, identifiers |
| Relation proposal | Small set of assertions | Typed candidate relation with evidence |
| Reference resolution | Cross-region candidates | Candidate identity links with alternatives |
| Evidence localization | Assertion and source | Minimal supporting spans or cells |
| Conflict detection | Related assertions | Conflict class and source set |
| Obligation extraction | Clause or correspondence | Actor, action, trigger, deadline, condition |
| Abstention | Ambiguous/insufficient input | Explicit unknown/needs-review result |

Product-oriented evaluation can track outcomes against a baseline without inventing universal thresholds:

| Product/workflow measure | Why it matters |
|---|---|
| Time to assemble claim context / locate controlling clause | Operational productivity against baseline |
| Percentage of findings with valid evidence | Traceability |
| Unsupported assertion rate | Dangerous overstatement |
| Correct unknown/abstention rate | Safe uncertainty handling |
| Conflict detection precision/recall | Visibility of disagreement |
| Reviewer correction rate by task | Weak extraction areas |
| Version applicability error rate | Critical contractual risk |
| Specialist acceptance rate | Practical usefulness |
| Cost per accepted, evidence-supported work product | Sustainable economics |

Model-adaptation metrics, model-selection controls, and the recorded Qwen case study live in [Volume IV](../../volume-4-domain-adaptive-intelligence/index.md) (Chapters 6, 14, 16); this volume keeps the application/evidence-ledger view and does not duplicate model-training chapters. Targets require pilot data and a measured baseline; they are not fixed thresholds before measurement.

## 11. How Synanton components fit the pipeline

| Stage | Synanton responsibility | Insurance developer responsibility |
|---|---|---|
| Source identity/evidence | SCEP and evidence contracts | Authorized PDFs, metadata, rights, expected structure |
| Processing execution | Synflux and stage contracts | Stage configuration and retry policy |
| Semantic interpretation | Ontony | Insurance tasks, vocabulary, examples, review policy |
| Ontology identity/releases | Syntology | Governed insurance ontology |
| Binding/compatibility | Deterministic ontology binding | Exact release and expected mappings |
| Graph/projections | Relix / GraphLab capabilities, maturity stated | Relationships, projection requirements, tests |
| Search | Synquest and supported APIs | Queries, filters, relevance judgments |
| Change impact | Resolutor / Equalix capabilities, where verified | Freshness and dependency expectations |
| Reproducible experiments | Experiment Factory | Pinned inputs, stages, independent gold data |

Intended data flow:

~~~text
Authorized PDFs
  → immutable source identities and revisions
  → parsing + structural evidence
  → stable chunks and exact spans
  → semantic candidate assertions
  → evidence / ontology / scope validation
  → review and accepted assertions
  → governed graph projections
  → policy-aware retrieval
  → answer claims linked to source evidence
  → revision impact and reproducible evaluation
~~~

This is an architectural walkthrough, not evidence that the full chain is integrated. The bounded Experiment Factory ingestion work demonstrates a reproducible ingestion slice and experiment controls; it does not demonstrate insurance semantic extraction through graph and search end to end. Ontology-binding work should not be described as a complete ontology management or activation API.

## 12. Suggested tutorial project layout

Illustrative only; these directories and formats are not asserted to exist in current repositories.

~~~text
insurance-knowledge/
├── domain/
│   ├── ontology/
│   ├── extraction-contracts/
│   ├── validation-rules/
│   └── search-requirements/
├── corpus/
│   ├── source-manifest.yaml
│   ├── synthetic-documents/
│   └── gold/
├── experiments/
│   ├── ingestion/
│   ├── extraction/
│   └── evaluation/
├── application/
│   ├── retrieval/
│   └── answer-composition/
└── tests/
    ├── source-integrity/
    ├── semantic/
    ├── graph/
    ├── retrieval/
    └── revision-impact/
~~~

### Staged implementation and exit gates

A narrow demonstrator should be staged with explicit exit gates rather than declared ready from a successful component test:

| Stage | Goal | Exit gate |
|---|---|---|
| 0 — Define demonstrator | One line of business/claim type, one document family, bounded ontology, representative scenarios, baseline manual workflow, agreed acceptance criteria | Team can state exactly which question is answered and which decisions are excluded |
| 1 — Evidence/document foundation | Immutable source registration, canonical extraction, stable coordinates, document/table classification, evidence viewer, scans/tables/attachments | Every material assertion traces to correct source version and location |
| 2 — Policy/claim ontology slice | Policy, period, party, location, endorsement, coverage, exclusion, condition, limit, deductible, claim/event/damage/opinion, temporal/epistemic status, deterministic validators | Domain experts agree model captures workflow distinctions without universal-ontology claims |
| 3 — Semantic extraction/graph assembly | Task extractors, local assertions, cross-document resolution, relation validation, conflict/unknown detection, review queues/corrections, graph projection with provenance | Independent non-training evaluation reaches agreed thresholds on representative data |
| 4 — Claims workbench experience | Claim-context view, policy/endorsement timeline, clause/evidence navigation, conflict view, missing-evidence checklist, draft memo, source-linked export/audit trail | Specialists complete target task faster or more consistently without unacceptable error increase |
| 5 — Controlled production integration | IAM, tenant/matter controls, system-of-record links, monitoring/incident response, retention/deletion, model/ontology release management, human approval gates, rollback | Security, legal, compliance, operational, and business owners approve the defined scope |

Product strategy, commercial positioning, expansion plans, and detailed delivery roadmaps are outside this public developer guide; it retains only neutral scope, implementation stages, and verifiable exit gates. Stage status follows the Volume II developer-walkthrough workflow labels (`Proposed`, `Adapted`, `Verified`) alongside the shared evidence labels in [`../../shared/evidence-status.md`](../../shared/evidence-status.md); a design-only step is not implementation evidence.

## 13. Common mistakes

- Flattening tables and losing row/column relationships can turn a deductible into a limit.
- Dropping qualifiers such as “aggregate,” “subject to,” effective dates, or jurisdiction changes meaning.
- Treating semantic retrieval as proof can return a clause from another policy or revision.
- Model agreement does not replace evidence entailment.
- Claims guidance does not amend contractual cover.
- Overwriting revisions destroys historical reproducibility.
- Valid JSON, evidence validity, and semantic correctness are separate gates.
- Component tests do not establish end-to-end capability.

## Verification and acceptance

Every runnable command, API, schema, and output in a publishable version must be checked against pinned revisions.

- **Verified:** executed successfully with commit, environment, commands, tests, and retained artifacts.
- **Adapted:** uses verified components but requires tutorial-specific integration.
- **Proposed:** target behavior not yet implemented; examples are explanatory, not executable.

Minimum acceptance evidence: rights-cleared synthetic corpus and digests; independent frozen gold data; exact source-to-chunk offsets; positive/negative/ambiguous/missing-evidence tests; ontology release pins; graph assertions linked to source; policy/revision-filtered search with evidence paths; a revision test preserving historical answers; run manifests and recovery evidence; and reproducible evaluation with denominators.

## Mistake to avoid

The most dangerous shortcut is to create a graph edge directly from a model's extracted sentence and let search present it as a policy fact. That bypasses source revision checks, evidence entailment, ontology compatibility, and review. Keep proposals separate from accepted knowledge.

## Exercise

Using the synthetic corpus:

1. Find the clause establishing the basement-equipment sublimit and record exact page and canonical-text offsets.
2. Create positive, negative, and ambiguous candidate assertions.
3. Explain why a table cell containing €500 cannot be interpreted without row label and column header.
4. Change the deductible in r2 and list dependent assertions, projections, and answers to reconsider.
5. Answer the original question with limit, conditions, source evidence, and uncertainty.

**Expected outcome:** each accepted claim traces to a policy revision and source passage; unsupported or ambiguous claims remain unresolved.

## Summary

An insurance knowledge application must do more than retrieve words from policy PDFs. It preserves source identity, document structure, table context, policy relationships, effective dates, and exact evidence. Semantic extraction proposes assertions; deterministic validation and governed review decide what becomes accepted knowledge. Ontology releases provide stable meaning, graph projections connect accepted assertions, and policy-aware retrieval returns evidence-backed answers. When a policy changes, the system creates a new historical state and recalculates only what the verified dependency model allows. The commercial-property water-damage variant shows the same discipline in a business scenario where the correct output surfaces missing acceptance records and conflicting cause evidence instead of forcing a coverage verdict.

Synanton's reusable value is its execution, evidence, provenance, governance, and evaluation machinery. Insurance-specific vocabulary, interpretation, conditions, and gold data remain domain work. The end-to-end insurance pipeline must be demonstrated by a pinned, reproducible implementation before any proposed step is promoted to Verified.

## References

- [ON-REPO] Synanton Ontony repository and pinned insurance and semantic-extraction research records.
- [GL-INSURANCE] Synanton GraphLab insurance ontology and source-grounded QA dataset work.
- [PLATFORM-INGESTION] Synanton Platform reproducible ingestion benchmark and Experiment Factory work.
- [PLATFORM-BINDING] Synanton Platform deterministic ontology binding and release-pinning work.
- [SYN-EVIDENCE] Shared Volume II evidence-status and source/evidence conventions.
- [INSURANCE-ISSUES] https://github.com/synanton/ontony/issues/4, https://github.com/synanton/ontony/issues/41, https://github.com/synanton/ontony/issues/76, https://github.com/synanton/graphlab/issues/68, https://github.com/synanton/platform/issues/936, and https://github.com/synanton/platform/issues/896.
