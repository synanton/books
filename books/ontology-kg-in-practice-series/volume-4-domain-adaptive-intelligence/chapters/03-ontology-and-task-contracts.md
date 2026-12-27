# Ontology and Task Contracts

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish an ontology, a task contract, a wire schema, and a validator;
- model insurance concepts, relationships, units, temporal scope, and status semantics;
- express requested fields and evidence requirements without hiding them in a prompt;
- handle missing, ambiguous, conflicting, and out-of-scope values explicitly.

Prerequisites are Chapter 1 and basic data modeling. RDF/OWL and SHACL are introduced only as optional standards, not as mandatory technology.


## Background and source context

**Why it matters.** The same word can mean different things in different teams, and a JSON object can be shaped correctly while still carrying the wrong meaning. An ontology gives domain concepts and relationships stable names. A task contract states what this particular extraction job wants and what evidence it requires. A wire schema states only how the answer is serialized. Keeping these layers distinct lets a team change an API format without silently changing what "active customer" or "coverage limit" means.

**Where the ideas come from.** Semantic-web standards provide reusable building blocks: RDF for graph statements, RDF Schema and OWL for classes and relationships, SHACL for validation shapes, and JSON-LD for carrying linked-data meaning in JSON [STD-RDF] [STD-OWL2] [STD-SHACL] [STD-JSONLD]. This chapter does not require a full semantic-web stack; it borrows the separation of meaning, constraints, and serialization and applies it to a practical insurance extraction contract.

## Three layers that must not collapse

A document-intelligence system needs three different contracts:

1. **Ontology / vocabulary:** what things mean and how they relate. For example, a `Policy` has an `effectivePeriod`, a `Coverage` has a `limit`, and an `Endorsement` can change a `Coverage` under conditions.
2. **Task contract:** which concepts and fields this task asks for, from which document family, with what evidence and authority. For example, extract the commercial general liability limit from a policy schedule, using the schedule or an endorsement if precedence rules say so.
3. **Wire schema / JSON Schema:** the serialization shape a candidate must satisfy. It tells the system that `effectivePeriod` is an object with date-like strings or null; it does not tell you that the end date must not precede the start date.

When these layers are collapsed into one prompt, a model can return syntactically valid JSON that means something different from the ontology, or an ontology version change silently changes what old labels mean. Keep versioned contracts and validate each layer separately [STD-OWL2] [STD-SHACL] [STD-JSONLD].

## Data trace: a task contract for insurance policy fields

### Input

A reduced ontology excerpt in Turtle defines a `Policy` and its effective period; SHACL can express validation shapes, while a JSON Schema expresses the wire format:

```turtle
@prefix ins: <https://example.org/insurance/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix sh:  <http://www.w3.org/ns/shacl#> .

ins:Policy a ins:Concept ;
    ins:hasPolicyNumber xsd:string ;
    ins:hasEffectivePeriod ins:PolicyPeriod ;
    ins:hasCoverage ins:Coverage .

ins:PolicyPeriod a ins:Concept ;
    ins:startDate xsd:date ;
    ins:endDate xsd:date .
```

The task contract binds the ontology to an extraction goal:

```yaml
task: policy-field-extraction
taskVersion: 2.1.0
ontologyRelease: insurance-core:2026-04
documentFamily: commercial-policy-packet
fields:
  - name: policyNumber
    concept: ins:Policy
    type: string
    required: true
    evidenceRequired: true
  - name: effectivePeriod
    concept: ins:PolicyPeriod
    type: dateInterval
    required: true
    evidenceRequired: true
    rules: [endNotBeforeStart]
  - name: coverageLimit
    concept: ins:Coverage
    type: money
    currencyFrom: documentContext
    required: true
    evidenceRequired: true
    selection: commercialGeneralLiability
statusCodes: [FOUND, NOT_FOUND, AMBIGUOUS, CONFLICT, ABSTAIN]
```

The wire schema only handles serialization:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "type": "object",
  "required": ["policyNumber", "effectivePeriod", "status"],
  "properties": {
    "policyNumber": {"type": ["string", "null"]},
    "effectivePeriod": {
      "type": ["object", "null"],
      "properties": {
        "start": {"type": "string", "format": "date"},
        "end": {"type": "string", "format": "date"}
      }
    },
    "status": {
      "enum": ["FOUND", "NOT_FOUND", "AMBIGUOUS", "CONFLICT", "ABSTAIN"]
    }
  }
}
```

### Intermediate

The model returns a candidate with a field value, status, evidence, and versions. The schema-valid candidate is then checked by semantic validators:

```json
{
  "task": "policy-field-extraction@2.1.0",
  "documentId": "doc-00421",
  "policyNumber": {"value": "PL-2048", "status": "FOUND", "evidence": [{"page": 1, "quote": "Policy Number: PL-2048"}]},
  "effectivePeriod": {"value": {"start": "2026-01-01", "end": "2026-12-31"}, "status": "FOUND", "evidence": [{"page": 1, "quote": "Policy Period: 2026-01-01 to 2026-12-31"}]},
  "coverageLimit": {"value": {"amount": 2500000, "currency": "USD"}, "status": "FOUND", "evidence": [{"page": 1, "tableRow": 0, "quote": "Commercial General Liability | USD 2,500,000"}]},
  "waterDamageCoverage": {"value": null, "status": "CONFLICT", "evidence": [{"page": 2, "quote": "Endorsement END-7: Flood damage is excluded for locations outside Zone X."}, {"page": 3, "quote": "Water damage caused by seepage is excluded unless caused by a sudden pipe burst."}]}
}
```

The validators report independent results rather than one combined boolean:

```json
{
  "validatorResults": [
    {"name": "schema", "status": "pass", "version": "policy-fields-2.1"},
    {"name": "evidenceSpans", "status": "pass", "resolved": 4, "attempted": 4},
    {"name": "dateOrder", "status": "pass", "rule": "endNotBeforeStart"},
    {"name": "ontologyDomainRange", "status": "pass", "ontologyRelease": "insurance-core:2026-04"},
    {"name": "conflictPolicy", "status": "review", "field": "waterDamageCoverage", "route": "HUMAN_REVIEW"}
  ]
}
```

### Output

A valid output separates accepted fields, missing fields, ambiguous fields, and conflicts:

```json
{
  "documentId": "doc-00421",
  "taskVersion": "2.1.0",
  "ontologyRelease": "insurance-core:2026-04",
  "accepted": [
    {"field": "policyNumber", "status": "FOUND", "value": "PL-2048"},
    {"field": "effectivePeriod", "status": "FOUND", "value": {"start": "2026-01-01", "end": "2026-12-31"}},
    {"field": "coverageLimit", "status": "FOUND", "value": {"amount": 2500000, "currency": "USD"}}
  ],
  "reviewQueue": [
    {"field": "waterDamageCoverage", "status": "CONFLICT", "reason": "endorsement scope requires location zone", "evidencePages": [2, 3]}
  ],
  "notFound": []
}
```

A rejected example makes the distinction concrete. If `effectivePeriod` is `{start: "2026-12-31", end: "2026-01-01"}`, JSON Schema passes but the task validator rejects it:

```json
{
  "field": "effectivePeriod",
  "status": "REJECTED",
  "failedRule": "endNotBeforeStart",
  "value": {"start": "2026-12-31", "end": "2026-01-01"},
  "route": "MODEL_ERROR"
}
```

![Figure 3.1 — Ontology, task contract, wire schema, and validation stack](../../shared/diagrams/build/v4-contract-stack.svg)

*Figure 3.1. Meaning, task requirements, serialization, validation, and result status are separate contracts. Source: `shared/diagrams/v4-contract-stack.dot`.*

## Versioning and change discipline

Contracts change when business definitions change. Treat ontology releases, task versions, and wire schemas as separate versioned artifacts:

- an ontology release changes concept meaning, relations, allowed values, or units;
- a task version changes requested fields, selection rules, evidence requirements, or status mapping;
- a schema version changes serialization shape and validation constraints.

Every candidate, dataset row, evaluation run, and model artifact should record the versions it used. When the ontology changes `PolicyPeriod` from inclusive to exclusive end dates, old labels remain interpretable only if the old ontology release is retained. Re-labeling is a new dataset version, not a silent rewrite.

## Verification and review

- Validate every field identifier against the ontology and task contract.
- Check that all status values are legal and that a non-null value never carries `NOT_FOUND`.
- Confirm `CONFLICT` is represented in the enum and route handling, not only mentioned in a checklist.
- Verify units, currency, timezone, date formatting, and inclusive/exclusive interval rules.
- Test unknown field names, renamed ontology terms, and version mismatch.

## Implementation notes: status semantics and compatibility

Treat status semantics as a small state machine. Suggested meanings for this volume:

| Status | Meaning | Typical route |
|---|---|---|
| `FOUND` | Value exists and evidence matches task selection | Validate, then accept if no conflict |
| `NOT_FOUND` | Requested field is absent from all relevant pages | Record absence; do not invent |
| `AMBIGUOUS` | Evidence exists but meaning/value is underdetermined | Review or clarification |
| `CONFLICT` | Two or more authoritative spans disagree or qualify each other | Human adjudication |
| `ABSTAIN` | Model cannot make a reliable proposal | Review/teacher/retry |
| `REJECTED` | Validator failure (schema/evidence/semantic) | Retain candidate and reason code |

Bump versions according to impact:

- **Patch** task version: wording/clarification that does not change accepted labels; still re-run regression tests.
- **Minor** task version: adds optional field or status; old candidates remain interpretable only if new fields are optional.
- **Major** ontology/task version: changes field meaning, cardinality, unit, selection rule, or required evidence; re-map or re-label affected datasets.

A compatibility test compares old and new contracts on the same packet; it reports fields added, removed, type-changed, or meaning-changed. If a model emits an old field and the task contract removed it, reject rather than silently drop; if a required new field is missing, route to retry/review. Store ontology RDF/OWL or JSON-LD artifacts with their release identifier and checksum so the task contract can resolve concepts deterministically [STD-RDF] [STD-OWL2] [STD-JSONLD].

### Insurance vertical slice and assertion qualifiers

The continuous case study uses a deliberately bounded insurance slice rather than a universal enterprise ontology. The slice covers policy/contract facts, coverages, endorsements, exclusions, limits, deductibles, conditions, parties, insured locations, and policy periods:

| Concept | Role in the slice | Example relations |
|---|---|---|
| `InsurancePolicy` | The contract and its identity | has coverage, has schedule, effective during |
| `Coverage` | A granted protection | has limit, has deductible, subject to exclusion/condition |
| `Endorsement` | A modification to a policy or coverage | modifies policy, modifies coverage, has effective date |
| `Exclusion` / `Condition` | Scope or eligibility limitation | applies to coverage, qualifies assertion |
| `InsuredParty` / `InsuredLocation` | Party/location context | named insured, property at location |
| `PolicyPeriod` / `MonetaryAmount` | Typed temporal and monetary values | effective interval, limit/deductible amount |

Formal standards for classes, relations, and validation belong to Volume I; this volume binds the slice to extraction fields, task contracts, and evidence rules. The slice is intentionally narrow: claims and FNOL reasoning, global identity resolution, and automatic ontology authoring are deferred until separately versioned.

Insurance language is conditional. A candidate assertion should carry qualifiers that affect meaning: polarity (positive/negative), modality (actual, possible, conditional, required), attribution (policy text, broker statement, allegation), temporal scope, jurisdiction, uncertainty, and applicable exclusions/conditions. Dropping a qualifier can reverse policy meaning even when the JSON remains valid: “covered” and “not covered”, or “covered up to €5,000 aggregate” and “covered up to €5,000 per occurrence”, are different assertions.

Two outcome rules are non-negotiable:

- **Abstention is a first-class outcome.** A model may return `ABSTAIN` or `CONFLICT` when evidence is insufficient, ambiguous, or contradictory; forcing a value is a failure, not a convenience.
- **Unknown is not negative.** `NOT_FOUND`, missing evidence, or an absent graph edge does not assert that no coverage exists; explicit negation requires supporting source evidence.

The full identity aliases for the synthetic insurance scenarios are registered in [`../../shared/identity-registry.md`](../../shared/identity-registry.md); assertion status semantics follow [`../../shared/terminology-and-evidence-contract.md`](../../shared/terminology-and-evidence-contract.md). Chapters 5 and 14 turn these boundaries into extraction and evaluation gates.

## Definition refinement and curated relational ontology

DocuSign's custom-extraction experience illustrates why a loose field definition is not yet a contract. A user might describe "Discount" as "a price reduction"; that phrasing leaves scope, units and exclusions unresolved. DocuSign reports an AI-assisted rewrite utility that validates and expands the user's definition, user-highlighted value/context examples that anchor extraction, and strict type/dropdown constraints that force deterministic outputs [RES-DOCUSIGN-CUSTOM-EXTRACTIONS]. This is a practical form of task-contract authoring. Separately, TDS argues that for many enterprise retrieval tasks an expert's vocabulary and routing knowledge are best captured as a small set of curated relational tables—cascade rules, concept keywords, concept relations, doctype routing and nomenclature—rather than an LLM-extracted knowledge graph [RES-TDS-DOC-INTEL]. The two approaches are compatible: use a lightweight curated contract for operational routing and dictionary/test rules, and use a formal ontology release when shared semantics, constraints or cross-domain inference justify it.

## Deep dive: designing schemas that survive evolution

A task contract is only as good as the semantic model behind it. The practical design problem is to represent enough domain structure to validate and interpret extracted fields, without turning a first extraction task into a multi-year enterprise ontology programme. A useful pattern is a **small, versioned core ontology** plus **task-specific projections**.

### From business concept to extraction field to decision

The chain from business meaning to operational action should be documented explicitly:

```text
Business concept: coverage limit for a commercial policy
  -> Ontology class: InsurancePolicy
  -> Property: coverageLimit (cardinality 0..1 per coverage type)
  -> Qualifier: coverageType = Commercial General Liability
  -> Task field: coverageLimit
  -> Typed value: Money { amount, currency }
  -> Evidence rule: quote must resolve to the CGL row in a coverage table
  -> Downstream decision: eligibility check compares limit >= underwriting threshold
```

If any link in that chain is implicit, different teams will fill it with different assumptions. The model predicts `$2.5M`, the validator sees a valid Money object, and the downstream policy engine compares it to a threshold without knowing whether it was the general liability limit, a property limit or an aggregate. The task contract must bind the field, the qualifier, the evidence rule and the downstream use. This is also why task contracts should be owned by domain and risk stakeholders, not only by ML engineers.

A small ontology should model at least the following shapes for a commercial policy:

| Element | Example | Contract purpose |
|---|---|---|
| Entity | `InsurancePolicy`, `Endorsement`, `Location`, `Coverage` | Gives extracted fields stable subjects and relationships |
| Identifier | `policyNumber`, `endorsementNumber` | Supports linking across schedule, endorsement and certificate pages |
| Temporal entity | `PolicyPeriod { start, end, basis: inclusive/exclusive }` | Makes date comparisons unambiguous |
| Typed value | `Money { amount, currency }`, `Percentage`, `Duration` | Prevents unit and currency drift |
| Controlled vocabulary | `coverageType`, `region`, `documentFamily` | Makes enums versioned and reviewable |
| Evidence relation | `supportedBy` from assertion to source span | Connects accepted values to inspectable evidence |
| Authority/status | `proposed`, `silver`, `gold`, `accepted`, `superseded` | Separates modelling status from business truth |

Inheritance is useful but should be kept narrow. For example, `CommercialPolicy` and `PersonalPolicy` may share `policyNumber`, `insuredParty` and `effectivePeriod`, while differing in coverage models and field constraints. In an RDF/OWL or JSON-LD representation, subclassing can express this; in a relational or JSON Schema representation, composition of shared `$defs` is often simpler and easier to migrate. Whichever is chosen, the task contract must know which properties are inherited and which constraints are refinements. A child class that tightens a currency or date rule can change validation outcomes, so inheritance changes are versioned changes.

### A realistic task-contract and schema fragment

Keep the ontology reference, task semantics, evidence policy and wire schema connected but separately versioned. The following illustrative YAML is the contract; the JSON Schema afterward is only the wire representation.

```yaml
# contracts/tasks/policy-field-extraction@2.1.0.yaml
kind: TaskContract
name: policy-field-extraction
version: "2.1.0"
ontologyRelease: "insurance-core:2026-04"
documentFamilies: [commercial-policy-packet]
outputSchema: "extraction-result@2.0.0"
fields:
  coverageLimit:
    concept: "insurance:coverageLimit"
    valueType: "Money"
    qualifiers:
      coverageType: "Commercial General Liability"
    selectionRule: "row where coverage column equals Commercial General Liability"
    required: false
    evidenceRequired: true
    routeOnMissing: "NOT_FOUND"
  effectivePeriod:
    concept: "insurance:effectivePeriod"
    valueType: "PolicyPeriod"
    validation: "start <= end; policy year must be explicit or documented"
    evidenceRequired: true
  waterDamageCoverage:
    concept: "insurance:waterDamageCoverage"
    valueType: "CoverageDisposition"
    allowedValues: [COVERED, EXCLUDED, SUBLIMIT, UNKNOWN]
    evidenceRequired: true
    conflictRoute: "HUMAN_REVIEW"
routes:
  highImpactFields: [coverageLimit, waterDamageCoverage]
  autoAcceptRequires: [schema, evidenceSpan, dateOrder, domainRange]
```

The wire schema can use shared definitions for evidence and money rather than duplicating them per field:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "extraction-result@2.0.0",
  "type": "object",
  "required": ["documentId", "taskVersion", "candidates"],
  "properties": {
    "documentId": {"type": "string", "pattern": "^doc-[0-9]+$"},
    "taskVersion": {"type": "string"},
    "candidates": {
      "type": "array",
      "items": {"$ref": "#/$defs/candidate"}
    }
  },
  "$defs": {
    "money": {
      "type": "object",
      "required": ["amount", "currency"],
      "additionalProperties": false,
      "properties": {
        "amount": {"type": "number", "minimum": 0},
        "currency": {"type": "string", "pattern": "^[A-Z]{3}$"}
      }
    },
    "evidence": {
      "type": "object",
      "required": ["documentId", "page", "quote"],
      "properties": {
        "documentId": {"type": "string"},
        "page": {"type": "integer", "minimum": 1},
        "quote": {"type": "string", "minLength": 1},
        "bbox": {"type": "array", "items": {"type": "number"}, "minItems": 4, "maxItems": 4},
        "tableId": {"type": "string"},
        "parserVersion": {"type": "string"}
      }
    },
    "candidate": {
      "type": "object",
      "required": ["field", "status", "evidence"],
      "additionalProperties": false,
      "properties": {
        "field": {"type": "string", "enum": ["policyNumber", "insuredName", "effectivePeriod", "coverageLimit", "waterDamageCoverage"]},
        "status": {"enum": ["FOUND", "NOT_FOUND", "AMBIGUOUS", "CONFLICT", "ABSTAIN"]},
        "value": {},
        "evidence": {"type": "array", "items": {"$ref": "#/$defs/evidence"}},
        "reason": {"type": "string"}
      }
    }
  }
}
```

This schema does not make the task correct. It prevents serialization drift, while separate semantic validators check date ordering, currency policy, ontology constraints and evidence-to-field alignment. Note the deliberate choice of `additionalProperties: false` at value/evidence boundaries: unexpected model keys should be surfaced, not silently accepted. At the top level, pipeline metadata such as parser version or retriever version can live in a separate envelope so the core candidate contract remains stable.

### Validation layers and their order

Validation should run as independent checks, with a stable reason code for every failure. A practical order is:

| Layer | Example check | Typical outcome on failure |
|---|---|---|
| Syntax | JSON parses, required keys exist, enum values legal | Retry once with validator feedback, then escalate |
| Evidence | Non-null field has a quote that resolves to pinned page text; table/header link present | Review or retry with better retrieval; preserve candidate |
| Semantic | `end >= start`, currency matches policy, coverage row is CGL | Route to review or a targeted correction step |
| Ontology/domain | Concept exists in pinned release; value class and units are allowed | Reject candidate as `REJECTED` with ontology version |
| Policy/authority | High-impact field requires human approval; tenant may not store certain data | Block auto-accept even if the value is correct |
| Consistency | Two fields or documents conflict on the same effective date | Emit `CONFLICT`; do not pick a winner silently |

Validate each field against the pinned versions emitted with the candidate. If the ontology release changed after the candidate was produced, the old candidate remains interpretable with its old release, but it must not be accepted under the new contract without migration or re-extraction. This is the operational meaning of **reproducibility**: the output is a function of source, parser, contract and model versions, not of “whatever is latest today”.

### Schema evolution and backward compatibility

Schema evolution should be explicit and boring. Classify every change before merging it:

| Change | Compatibility effect | Required migration/test |
|---|---|---|
| Add an optional field with a default or absent status | Usually backward compatible | Old candidates still validate; new field routes to `NOT_FOUND`/unknown as defined |
| Add a required field or status | Breaking for old candidates and existing datasets | New major task/schema version; re-extract or backfill gold; update evaluation |
| Rename a field or concept | Breaking for consumers and lineage | Versioned alias/mapping; reject old outputs on new contract; migrate dashboards and validators |
| Tighten a type or enum (e.g. currency list) | Potentially breaking | Measure affected historical rows; preserve old release for old evidence |
| Loosen a constraint | Usually compatible but can alter metrics | Re-evaluate distributions and precision assumptions; test model outputs |
| Change selection rule or meaning | Semantically breaking even if JSON shape is identical | Major version, re-label affected data, rerun calibration and evaluation |

Version numbers alone do not enforce compatibility. Add a contract compatibility test that introspects old and new schemas and runs a corpus of golden old candidates through both:

1. Parse all old gold candidates under the new schema and record schema/evidence/semantic errors.
2. Compare field names, requiredness, enums, type changes and selection-rule hashes.
3. Compare metric definitions; a renamed field can silently drop from slice reporting.
4. Verify that new output can be joined to old datasets only through an explicit mapping.

If an ontology term is deprecated, keep a deprecated alias with a pointer to its replacement and a date, rather than deleting it in place. For regulatory or contractual fields, preserve the historical ontology release and task version alongside the accepted assertion. That allows an audit to answer “what did this field mean when it was extracted?” even after the organisation refines its definitions.

### Practical implementation example

The following small Python validator illustrates how semantic checks sit beside schema and evidence validation. It does not implement a full ontology engine; it shows the shape a team can test quickly.

```python
from dataclasses import dataclass
from datetime import date

@dataclass(frozen=True)
class PolicyPeriod:
    start: date
    end: date

HIGH_IMPACT = {"coverageLimit", "waterDamageCoverage"}

def validate_candidate(candidate: dict, *, astart: date = None) -> list[str]:
    errors: list[str] = []
    if candidate["status"] == "FOUND" and not candidate.get("evidence"):
        errors.append("EVIDENCE_REQUIRED_FOR_FOUND")
    if candidate["field"] == "effectivePeriod" and candidate["status"] == "FOUND":
        value = candidate.get("value") or {}
        try:
            start = date.fromisoformat(value["start"])
            end = date.fromisoformat(value["end"])
        except (KeyError, TypeError, ValueError):
            errors.append("INVALID_PERIOD")
        else:
            if end < start:
                errors.append("END_BEFORE_START")
    if candidate["field"] == "coverageLimit" and candidate["status"] == "FOUND":
        value = candidate.get("value") or {}
        if value.get("currency") not in {"USD", "EUR", "GBP"}:
            errors.append("UNSUPPORTED_CURRENCY")
    if candidate["field"] in HIGH_IMPACT and candidate["status"] == "FOUND":
        errors.append("HUMAN_REVIEW_REQUIRED_FOR_HIGH_IMPACT")
    return errors
```

Real code would replace the hard-coded enums with schema/ontology lookups and return structured `ValidationResult` objects. The important testability property is that a candidate produces deterministic reason codes without calling a model.

A shared schema library for this volume lives at [`../../shared/schemas/`](../../shared/schemas/README.md), with reusable contracts for evidence references, extraction results and task manifests. Chapters 4–10 reuse those names and identifiers rather than inventing incompatible local variants. When a schema changes, update the library and the fixture tests together; a schema that only exists in a figure will drift immediately.

### Common design decisions

- **Use an ontology, a schema, or both?** Use JSON Schema/OpenAPI for wire shape and interoperability; use an ontology when concepts, relations, inheritance or shared semantics across systems matter. Do not duplicate the same constraint in two sources without declaring which is normative.
- **Should all fields be required?** No. Distinguish required at the task level (the request must return a candidate for every requested field) from required at the value level (a field may legally be absent). Require an explicit `NOT_FOUND` or `ABSTAIN` rather than omitting the candidate.
- **Should confidence be in the schema?** Keep model/calibration confidence and business authority separate. A model confidence can be present as metadata, but it must not bypass evidence or human-approval gates.
- **How do we model qualifiers?** Prefer explicit typed fields or a small `qualifier` map with a controlled key vocabulary over free-text notes. A qualifier that changes the meaning of a value must be validated and included in evidence selection.

Contracts are the cheapest place to enforce semantics and the hardest place to change later. Investing early in a small, versioned, tested contract pays for itself every time a parser, model or document family changes.

## Common mistakes and trade-offs

- Reusing the same enum for model status and review disposition; they mean different things.
- Using JSON Schema as the domain ontology; shape validity is not semantic truth.
- Letting a prompt imply a field instead of binding it to an ontology concept and evidence rule.
- Changing a definition in place so history becomes unreadable.
- Allowing a model to choose units/currency without a document or task rule.
- Making the task contract so broad that one model is asked to extract unrelated domains.

## Exercises with expected outcomes

1. Extend the task contract with `endorsementNumber` and `floodExclusion` fields, including evidence and selection rules. **Expected:** each field has a concept, type, required status, and route for ambiguity.
2. Write a validator for `endNotBeforeStart` and one for currency preservation. **Expected:** both produce independent pass/fail results with reason codes.
3. Model a `CONFLICT` between page 2 endorsement and page 3 exclusion. **Expected:** schema-valid output carries both evidence spans and a `HUMAN_REVIEW` route.

## Summary

The ontology tells you what concepts mean; the task contract tells you what to extract and under which evidence rules; the wire schema constrains serialization; validators enforce semantic and policy constraints. Keeping these layers separate and versioned makes model output interpretable, testable, and safe to route.

## References

- **[STD-JSONLD]** W3C, "JSON-LD 1.1," https://www.w3.org/TR/json-ld11/ (normative standard).
- **[STD-OWL2]** W3C, "OWL 2 Web Ontology Language Document Overview," https://www.w3.org/TR/owl2-overview/ (normative standard).
- **[STD-SHACL]** W3C, "Shapes Constraint Language (SHACL)," https://www.w3.org/TR/shacl/ (normative standard).
- **[STD-RDF]** W3C, "RDF 1.1 Concepts and Abstract Syntax," https://www.w3.org/TR/rdf11-concepts/ (normative standard).
- **[RES-DOCUSIGN-CUSTOM-EXTRACTIONS]** DocuSign AI Team, "Turning a Loose Field Definition Into a Reliable Contract Extraction," vendor engineering blog, 2026, https://www.docusign.com/blog/how-docusign-enables-custom-extractions (vendor-reported).
- **[RES-TDS-DOC-INTEL]** Angela Shi and Kezhan Shi, "Enterprise Document Intelligence: A Series on Building RAG Brick by Brick, from Minimal to Corpus scale," Towards Data Science, May 2026, https://towardsdatascience.com/document-intelligence-a-series-on-building-rag-brick-by-brick-from-minimal-to-corpus-scale/ (practitioner series; local snapshot reviewed).
