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

## Definition refinement and curated relational ontology

DocuSign's custom-extraction experience illustrates why a loose field definition is not yet a contract. A user might describe "Discount" as "a price reduction"; that phrasing leaves scope, units and exclusions unresolved. DocuSign reports an AI-assisted rewrite utility that validates and expands the user's definition, user-highlighted value/context examples that anchor extraction, and strict type/dropdown constraints that force deterministic outputs [RES-DOCUSIGN-CUSTOM-EXTRACTIONS]. This is a practical form of task-contract authoring. Separately, TDS argues that for many enterprise retrieval tasks an expert's vocabulary and routing knowledge are best captured as a small set of curated relational tables—cascade rules, concept keywords, concept relations, doctype routing and nomenclature—rather than an LLM-extracted knowledge graph [RES-TDS-DOC-INTEL]. The two approaches are compatible: use a lightweight curated contract for operational routing and dictionary/test rules, and use a formal ontology release when shared semantics, constraints or cross-domain inference justify it.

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
