# Schema-Guided Extraction

## Learning objectives and prerequisites

After this chapter, you should be able to:

- turn a task contract and ontology into a schema-guided extraction request;
- keep candidate values, statuses, and evidence separate from final acceptance;
- implement separate schema, evidence, semantic, and policy validators;
- route accepted, missing, ambiguous, conflicting, and unsupported candidates correctly.

Prerequisites are Chapters 1–4. Familiarity with JSON Schema and basic Python-like pseudocode is sufficient.


## Background and source context

**Why it matters.** Asking a generative model to "extract the policy details" invites plausible free text, missing evidence, and inconsistent field names. A schema-guided request narrows the job: produce a structured candidate for each requested field, attach the supporting source span, and state whether the value was found, missing, ambiguous, or conflicting. The model still proposes; validators and people remain responsible for what becomes accepted.

**Where the ideas come from.** The extract–define–canonicalize line of work in knowledge-graph construction separates candidate extraction from explicit definition and canonicalization, rather than treating one generated string as final truth [RES-EDC-2024]. Service-contract practice offers the complementary idea of typed interfaces and explicit schemas through OpenAPI-style specifications [STD-OPENAPI]. This chapter adapts those ideas to document fields: define the output contract first, then require evidence and semantic checks before a candidate is routed to acceptance or review.

## Why schema-guided extraction is safer than free-form answering

A general model asked "extract the insurance details from this packet" will produce plausible prose or JSON, but the output may omit uncertainty, invent a field, merge two coverage rows, or cite no evidence. Schema-guided extraction constrains the output space:

1. define the requested fields and their ontology concepts;
2. supply only the relevant evidence segments/fields;
3. require a status and evidence list for each candidate;
4. validate structure, evidence spans, semantics, and authority independently;
5. never let a model's self-reported confidence decide acceptance.

The model is a candidate generator, not the acceptance gate. This separation follows the extract–define–canonicalize pattern in knowledge graph construction: extraction is followed by explicit definition and canonicalization rather than trusting a single generated string [RES-EDC-2024]. The wire contract can be documented with OpenAPI-style schemas where a service exposes the task [STD-OPENAPI].

## Data trace: extracting policy fields with evidence

### Input

The task contract from Chapter 3 and the parsed segments from Chapter 4 are supplied as structured input. The extraction request contains only relevant snippets plus the schema; full-document context can include page/table metadata:

```json
{
  "requestId": "extract-00421-001",
  "task": "policy-field-extraction@2.1.0",
  "ontologyRelease": "insurance-core:2026-04",
  "document": {"documentId": "doc-00421", "sourceSha256": "9b1e...c72a", "parserVersion": "pdf-layout-1.4.2"},
  "segments": [
    {"segmentId": "seg-00421-p1", "page": 1, "text": "POLICY SCHEDULE\nPolicy Number: PL-2048\nPolicy Period: 2026-01-01 to 2026-12-31\nCOVERAGE LIMITS\nCommercial General Liability | USD 2,500,000\nProperty Damage | USD 500,000"},
    {"segmentId": "seg-00421-p2", "page": 2, "text": "ENDORSEMENTS\nEndorsement END-7: Flood damage is excluded for locations outside Zone X."},
    {"segmentId": "seg-00421-p3", "page": 3, "text": "EXCLUSIONS AND CONDITIONS\nWater damage caused by seepage is excluded unless caused by a sudden pipe burst."}
  ],
  "fields": [
    {"name": "policyNumber", "type": "string", "required": true},
    {"name": "effectivePeriod", "type": "dateInterval", "required": true},
    {"name": "coverageLimit", "type": "money", "required": true, "selection": "commercialGeneralLiability"},
    {"name": "waterDamageCoverage", "type": "coverageScope", "required": false}
  ],
  "evidenceRequired": true,
  "allowedStatuses": ["FOUND", "NOT_FOUND", "AMBIGUOUS", "CONFLICT", "ABSTAIN"]
}
```

### Intermediate

A model returns one candidate per field. In this synthetic example the output is deliberately imperfect:

```jsonl
{"field":"policyNumber","value":"PL-2048","status":"FOUND","evidence":[{"page":1,"quote":"Policy Number: PL-2048"}]}
{"field":"effectivePeriod","value":{"start":"2026-01-01","end":"2026-12-31"},"status":"FOUND","evidence":[{"page":1,"quote":"Policy Period: 2026-01-01 to 2026-12-31"}]}
{"field":"coverageLimit","value":{"amount":500000,"currency":"USD"},"status":"FOUND","evidence":[{"page":1,"quote":"Property Damage | USD 500,000"}]}
{"field":"waterDamageCoverage","value":"EXCLUDED","status":"FOUND","evidence":[{"page":2,"quote":"Flood damage is excluded for locations outside Zone X."}]}
```

The validators inspect each candidate independently:

```json
[
  {"field": "policyNumber", "schema": "pass", "evidenceSpan": "pass", "semantic": "pass", "route": "ACCEPT"},
  {"field": "effectivePeriod", "schema": "pass", "evidenceSpan": "pass", "semantic": "pass", "rules": [{"name": "endNotBeforeStart", "result": "pass"}], "route": "ACCEPT"},
  {"field": "coverageLimit", "schema": "pass", "evidenceSpan": "pass", "semantic": "fail", "reason": "evidence row is Property Damage, task requested Commercial General Liability", "route": "REVIEW"},
  {"field": "waterDamageCoverage", "schema": "pass", "evidenceSpan": "pass", "semantic": "conflict", "reason": "page 2 Flood exclusion uses location zone not present; page 3 seepage exception is separate", "route": "HUMAN_REVIEW"}
]
```

A schema failure is also separate from an evidence failure. If the model emits `"coverageLimit": "2.5 million dollars"` or omits `status`, schema validation rejects the candidate before any semantic logic:

```json
{"field": "coverageLimit", "rawValue": "2.5 million dollars", "schema": "fail", "errors": ["type must be object(money)", "status is required"], "route": "RETRY_OR_ESCALATE"}
```

### Output

The validated result splits accepted fields from review items and retains the rejected candidate for error analysis:

```json
{
  "documentId": "doc-00421",
  "taskVersion": "2.1.0",
  "accepted": [
    {"field": "policyNumber", "value": "PL-2048", "evidence": ["seg-00421-p1#policy-number"]},
    {"field": "effectivePeriod", "value": {"start": "2026-01-01", "end": "2026-12-31"}, "evidence": ["seg-00421-p1#policy-period"]}
  ],
  "reviewQueue": [
    {"field": "coverageLimit", "candidateValue": 500000, "reason": "wrong_coverage_row", "evidence": ["seg-00421-p1#table-row-1"], "expectedSelection": "commercialGeneralLiability"},
    {"field": "waterDamageCoverage", "status": "CONFLICT", "evidence": ["seg-00421-p2#end-7", "seg-00421-p3#seepage"], "reason": "missing_location_zone"}
  ],
  "summary": {"accepted": 2, "review": 2, "schemaFailures": 0}
}
```

![Figure 5.1 — Contract and validation stack used for schema-guided extraction](../../shared/diagrams/build/v4-contract-stack.svg)

*Figure 5.1. Candidate values pass through independent schema, evidence, semantic, and policy validators; the rejected candidate remains available for analysis. Source: `shared/diagrams/v4-contract-stack.dot`.*

## Designing the extraction schema

Practical rules that prevent expensive failures:

- **Limit candidate types:** use small enums/objects; avoid free-text values where a typed object is expected.
- **Require evidence per non-null field:** even when extraction is high-confidence, a candidate without a span should not be accepted.
- **Represent null explicitly:** `NOT_FOUND`/`ABSTAIN` is different from `null` due to a parse error.
- **Keep selection rules visible:** "Commercial General Liability" selection belongs in the task contract, not in a hidden prompt phrase.
- **Separate model output from normalized value:** "2,500,000" → `{amount: 2500000, currency: "USD"}` is a normalization step with its own evidence.
- **Version schema and prompt together:** a schema change can invalidate old model behavior even if the weights did not change.

## Verification and review

Use a small fixture matrix and assert each route:

| Fixture | Expected validator result |
|---|---|
| Valid field with matching quote and page | Schema/evidence/semantic pass → `ACCEPT` |
| Coverage limit from wrong table row | Semantic fail → `REVIEW` |
| Missing required status | Schema fail → `RETRY_OR_ESCALATE` |
| End date before start date | Semantic fail → `REVIEW` |
| Conflicting endorsement/exclusion scopes | `CONFLICT` → `HUMAN_REVIEW` |
| Quote exists on wrong page | Evidence fail → `REVIEW` |

Do not measure only "JSON parse rate" or exact-match accuracy on fields; include route correctness and evidence correctness.

## Implementation notes: tight output contracts and retries

Prefer a schema with explicit candidate objects per field rather than a single wide JSON object. That allows one field to fail validation without discarding the other fields in the same document. A compact schema fragment:

```json
{
  "type": "object",
  "required": ["documentId", "taskVersion", "candidates"],
  "properties": {
    "candidates": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["field", "status", "evidence"],
        "properties": {
          "field": {"type": "string"},
          "status": {"enum": ["FOUND", "NOT_FOUND", "AMBIGUOUS", "CONFLICT", "ABSTAIN"]},
          "value": {},
          "evidence": {"type": "array"},
          "reason": {"type": "string"}
        }
      }
    }
  }
}
```

Use bounded retry policy: retry once on schema/format failure with the validator error included; do not retry semantic failures blindly because the same evidence usually yields the same wrong answer. For semantic failures, route to a different model, teacher, or review. Capture the raw model completion before validation so a parser bug and a model error remain distinguishable. Normalize numeric/date/currency values through deterministic functions with their own tests, e.g. `"2.5 million"`→`2500000` only when a task rule permits that notation. If the source quote is ambiguous or inconsistent, return `AMBIGUOUS` instead of forcing a number.

## Retrieval-assisted custom extraction

DocuSign's custom-extraction pipeline shows how a schema-guided task can work without training a new model for every field. The user's definition is rewritten into a machine-readable specification; a query-understanding model generates diverse semantic search terms; dynamic snippet retrieval supplies a focused context window; extraction runs on that window; and post-processing parses and validates against a strict schema, including deterministic rules for constrained dropdown values [RES-DOCUSIGN-CUSTOM-EXTRACTIONS]. The vendor also describes a Test for Accuracy (TFA) step on a small controlled user sample before bulk activation, and online acceptance/revision telemetry after deployment [RES-DOCUSIGN-CUSTOM-EXTRACTIONS]. Octus reports the same general principle from the post-processing side: normalize dates/units/parties, check grounding against source text, apply domain constraints, and commit only after validation [RES-OCTUS-DOC-PIPELINE]. These practices reinforce that schema-guided extraction is a pipeline contract, not a single prompt: definition, retrieval context, extraction, normalization and validation each carry evidence.

## Common mistakes and trade-offs

- Letting a model self-report confidence and auto-accepting above a threshold.
- Flattening all fields into one object so one malformed field drops the whole document.
- Treating `CONFLICT` as `AMBIGUOUS`; conflicts need both evidence spans and explicit adjudication.
- Retrying schema failures indefinitely without noticing a prompt or schema incompatibility.
- Normalizing values before recording raw model output; analysis of systematic errors becomes impossible.
- Allowing free-form units/currency that later break comparisons.

## Exercises with expected outcomes

1. Add a `coverageType` field whose allowed values come from the ontology. **Expected:** an unknown value fails schema or semantic validation with a stable reason code.
2. Write a fixture where the model returns the Property Damage row for the requested liability coverage. **Expected:** the candidate is preserved, marked `REVIEW`, and carries the wrong row evidence span.
3. Add a validator that checks every non-null candidate has at least one evidence span. **Expected:** a candidate with `value` but empty evidence fails with `missingEvidence`.

## Summary

Schema-guided extraction converts an open generation problem into a bounded candidate-generation task. The schema constrains shape; validators test evidence, semantics, and policy; routing decides what is accepted, retried, escalated, or reviewed. The model remains replaceable because its output is a structured, evidence-bearing candidate rather than an unverified answer.

## References

- **[RES-EDC-2024]** Zhang et al., "Extract, Define, Canonicalize: An LLM-based Framework for Knowledge Graph Construction," https://aclanthology.org/2024.emnlp-main.548/ (primary research).
- **[STD-OPENAPI]** OpenAPI Initiative, "OpenAPI Specification," https://spec.openapis.org/oas/latest.html (interface specification).
- **[RES-DOCUSIGN-CUSTOM-EXTRACTIONS]** DocuSign AI Team, "Turning a Loose Field Definition Into a Reliable Contract Extraction," vendor engineering blog, 2026, https://www.docusign.com/blog/how-docusign-enables-custom-extractions (vendor-reported).
- **[RES-OCTUS-DOC-PIPELINE]** Yihnew Eshetu and Jhonatan Acelas, "Inside the document extraction pipeline behind CreditAI," Octus engineering blog, Aug 2026, https://octus.com/resources/blog/inside-the-document-extraction-pipeline-behind-credit-ai/ (vendor-reported).
