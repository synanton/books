# Large Models as Teachers

## Learning objectives and prerequisites

After this chapter, you should be able to:

- use a large model as a candidate supervisor rather than ground truth;
- structure teacher prompts with ontology, evidence, status, and explicit abstention rules;
- validate teacher output for schema, evidence, and domain consistency;
- decide which teacher outputs become silver labels, which go to review, and which are rejected.

Prerequisites are Chapters 3–6 and basic prompt/api experience.


## Background and source context

**Why it matters.** Most organizations have far more unlabeled documents than expert-reviewed labels. A larger model can help bridge that gap by proposing answers for difficult cases, explaining ambiguous language, or suggesting edge cases. But a teacher's answer is a candidate label, not ground truth. Using teacher output safely requires a clear separation between silver proposals, validated candidates, and expert-approved gold data.

**Where the ideas come from.** Distillation and weak-supervision discussions from Snorkel describe several ways larger-model behavior can be turned into smaller-model training signal [RES-SNORKEL-DISTILL]; DocuSign's vendor engineering report discusses a small model taking on work previously associated with a larger model [RES-DOCUSIGN-SLM]. Both are vendor-reported examples and need local validation. The teaching contract in this chapter is an engineering recommendation built around those ideas: give the teacher definitions and evidence, require structured output and abstention, validate the result, and never silently promote a teacher proposal to gold.

## Why teacher models are useful but not authoritative

Large models can recognize patterns, explain ambiguous fields, and generate candidate extractions or rationales for long-tail documents. Those outputs can accelerate supervision when expert labeling is scarce. They are not truth: teacher quality depends on prompt, context window, model revision, retrieval/evidence, and domain definitions. A teacher can be confidently wrong, cite a plausible sentence that does not support the value, or invent a coverage rule not present in the document [RES-DOCUSIGN-SLM] [RES-SNORKEL-DISTILL].

Use teachers in a controlled loop:

1. route only selected cases (uncertain, novel, low-confidence, new template);
2. supply exact evidence segments and ontology subset;
3. require structured output with status and quotes;
4. validate schema/evidence/domain rules;
5. store teacher outputs as silver labels with model/prompt versions;
6. send high-impact or conflicting outputs to expert review.

## Data trace: teacher escalation on an endorsement

### Input

The small model abstains on a complex endorsement. The escalation request includes the task contract, relevant evidence, and why the fast path failed:

```json
{
  "escalationId": "esc-00421-003",
  "documentId": "doc-00421",
  "reason": "small-model returned UNSUPPORTED on endorsement END-7; location zone absent",
  "task": "policy-field-extraction@2.1.0",
  "ontologySubset": {
    "classes": ["Policy", "Coverage", "Endorsement", "Exclusion"],
    "properties": ["hasEndorsement", "appliesToCoverage", "exclusionScope"]
  },
  "evidenceSegments": [
    {"segmentId": "seg-00421-p2", "page": 2, "text": "ENDORSEMENTS\nEndorsement END-7: Flood damage is excluded for locations outside Zone X."},
    {"segmentId": "seg-00421-p3", "page": 3, "text": "EXCLUSIONS AND CONDITIONS\nWater damage caused by seepage is excluded unless caused by a sudden pipe burst."}
  ],
  "instructions": {
    "format": "JSONL one object per field",
    "requireEvidence": true,
    "allowedStatuses": ["FOUND", "NOT_FOUND", "AMBIGUOUS", "CONFLICT", "ABSTAIN"],
    "doNotInvent": true
  }
}
```

### Intermediate

A teacher returns candidates plus a short rationale. The raw response is retained for audit:

```jsonl
{"field":"floodExclusion","value":"EXCLUDED_OUTSIDE_ZONE_X","status":"AMBIGUOUS","evidence":[{"page":2,"quote":"Flood damage is excluded for locations outside Zone X."}],"rationale":"Scope depends on location zone; packet does not provide insured locations."}
{"field":"waterDamageSeepage","value":"EXCLUDED_UNLESS_SUDDEN_BURST","status":"FOUND","evidence":[{"page":3,"quote":"Water damage caused by seepage is excluded unless caused by a sudden pipe burst."}]}
{"field":"floodExclusion","value":"EXCLUDED","status":"FOUND","evidence":[{"page":2,"quote":"Flood damage is excluded for locations outside Zone X."}],"rationale":"Treats all flood as excluded"}
```

Validation catches the duplicated conflicting candidate and the unsupported simplification:

```json
{
  "teacherValidation": [
    {"field": "floodExclusion", "candidate": 1, "schema": "pass", "evidenceSpan": "pass", "semantic": "pass", "disposition": "SILVER_REVIEW_REQUIRED", "reason": "scope depends on missing location zone"},
    {"field": "waterDamageSeepage", "candidate": 2, "schema": "pass", "evidenceSpan": "pass", "semantic": "pass", "disposition": "SILVER_REVIEW_REQUIRED", "reason": "exception wording needs legal scope review"},
    {"field": "floodExclusion", "candidate": 3, "schema": "pass", "evidenceSpan": "pass", "semantic": "fail", "disposition": "REJECTED", "reason": "drops locations outside Zone X qualifier; contradicts ontology scope rule"}
  ]
}
```

The teacher model can also be used to propose synthetic edge cases or candidate labeling functions, but those are proposals too; they must be tested against reviewed fixtures and never enter gold data unmarked.

### Output

The system emits a teacher run record and silver-label artifacts:

```json
{
  "teacherRunId": "teacher-2026-01-08-004",
  "model": {"provider": "example", "name": "large-model-x", "revision": "2026-01-01"},
  "prompt": {"id": "extract-with-ontology", "version": "3.2", "temperature": 0},
  "requestId": "esc-00421-003",
  "results": {
    "silverCandidates": [
      {"field": "floodExclusion", "status": "CONFLICT", "value": null, "evidencePages": [2, 3], "reviewReason": "missing_location_zone"}
    ],
    "rejected": [
      {"field": "floodExclusion", "reason": "semantic_scope_loss", "rawEvidencePage": 2}
    ]
  },
  "cost": {"inputTokens": 1840, "outputTokens": 310, "latencyMs": 2140},
  "silverLabelPolicy": {"requiresReview": true, "eligibleForTraining": false}
}
```

A human review event, when completed, marks the accepted label as gold and records the reviewer, reason, and evidence:

```json
{
  "reviewEventId": "rev-00421-008",
  "candidateId": "teacher-2026-01-08-004/esc-00421-003",
  "decision": "GOLD_ACCEPT",
  "reviewer": "expert-07",
  "value": {"floodExclusion": "EXCLUDED_OUTSIDE_ZONE_X", "locationZone": null},
  "reasonCode": "SCOPE_REQUIRES_LOCATION",
  "timestamp": "2026-01-09T09:15:00Z"
}
```

![Figure 7.1 — Teacher escalation and validation loop](../../shared/diagrams/build/v4-teacher-supervision.svg)

*Figure 7.1. Teacher outputs pass through independent validation and remain silver labels until expert review. Source: `shared/diagrams/v4-teacher-supervision.dot`.*

## Prompt and audit contract for teachers

- Include the ontology subset, field definitions, date/currency rules, and exact evidence segments.
- Require `status`, `value`, `evidence` (page/quote/bbox if available), and rationale when abstaining.
- Ask for `ABSTAIN`/`NOT_FOUND` instead of forcing a value; reject invented spans.
- Use deterministic settings where possible and record model revision, prompt version, temperature, and retrieved context.
- Keep teacher outputs in a separate silver layer with model metadata; never promote automatically to gold.
- Evaluate teacher on a frozen gold sample by field and slice before trusting it as a source of supervision.

## Verification and review

Test a teacher run with three fixtures:

1. **Well-supported field:** teacher output passes validators, enters silver queue, and remains ineligible for gold until review.
2. **Unsupported assertion:** teacher cites a quote that does not contain the value or drops a qualifier; validation rejects it and records the reason.
3. **Ambiguous scope:** teacher must return `AMBIGUOUS`/`CONFLICT`, not force a value; route to review.

Also record token/latency cost and compare teacher-plus-review cost with the small-model fast path. If teacher calls are unreliable or expensive, escalation routing must be revised rather than hiding cost in averages.

## Implementation notes: teacher prompt and validation fixtures

A teacher prompt should be generated from the task contract, not kept as an unversioned manual string. Render the ontology subset and field table into a template and hash the resulting prompt template plus input segment IDs. A reduced teacher prompt structure:

```text
System: You extract evidence-backed fields for a synthetic insurance task.
Do not use outside knowledge. Do not invent quotes or page numbers.
Return JSONL, one object per field with keys:
  field, status (FOUND|NOT_FOUND|AMBIGUOUS|CONFLICT|ABSTAIN),
  value, evidence[{page, quote}], rationale.
Use ABSTAIN when no span supports the value.
Fields: policyNumber, coverageLimit, floodExclusion.
Ontology subset: Endorsement, Exclusion, Coverage, appliesToCoverage.
Evidence segments: {{segments}}
```

Add teacher validation fixtures:

- **Correct field:** quote contains exact value and page; passes evidence validator, stays silver.
- **Missing quote:** value present without evidence; rejected `missingEvidence`.
- **Wrong page:** quote appears in a different page segment; rejected `spanMismatch`.
- **Qualifier drop:** teacher returns `EXCLUDED` while quote says `outside Zone X`; rejected `scopeLoss`.
- **Hallucinated tool action:** teacher output includes a command; schema rejects it and no tool executes.

Compare teacher labels on a frozen gold sample before scaling. If teacher precision differs sharply by field or template, restrict it to fields/slices where it meets thresholds and keep other cases in human review or gold collection. Record token cost and latency per successful silver label; a teacher that is cheap per call but mostly rejected is expensive per useful label.

## Expert guidelines and production teacher workflows

DocuSign's vendor-reported teacher-student workflow emphasizes that teacher quality begins with definitions. Legal subject-matter experts wrote extraction guidelines to resolve ambiguity (for example, what "effective date" means across different contract structures), and those guidelines became the backbone of teacher prompts and the evaluation dataset [RES-DOCUSIGN-SLM]. The evaluation set used independent triple annotation plus panel review to settle disagreements; human annotations were also cross-checked against LLM predictions to catch inconsistencies [RES-DOCUSIGN-SLM]. Each of 50+ extraction types had a tightly optimized teacher prompt with reasoning frameworks and few-shot examples, and the student learned from teacher-generated pseudo-labels using a simpler unified prompt extracting multiple fields per call [RES-DOCUSIGN-SLM]. For a book implementation this suggests keeping teacher prompts, SME guidelines and annotation decisions as versioned artifacts, not hidden prompt strings. The self-same teacher reports are vendor-authored and do not establish that their guidelines or prompt structures transfer unchanged to another insurer; they demonstrate the value of an explicit supervision contract.

## Common mistakes and trade-offs

- Calling teacher output "gold" because it came from a larger model.
- Letting the teacher see the entire noisy packet without segment/page anchors; evidence validation becomes impossible.
- Prompting for "best guess" without an abstention path.
- Training a student on teacher outputs that were never filtered by validators or reviewed samples.
- Ignoring model/prompt version drift: a new teacher revision can change silver-label distribution overnight.
- Using teacher rationales as evidence; the evidence is the source span, not the model's explanation.

## Exercises with expected outcomes

1. Write a teacher prompt schema that requires status, value, evidence, and abstention reason. **Expected:** malformed or unsupported output fails validation with a stable reason.
2. Take the `END-7` escalation and create one valid silver candidate and one rejected candidate. **Expected:** rejected candidate retains evidence and reason; silver candidate is marked `requiresReview: true`.
3. Add a cost record to the teacher run and compute cost per accepted gold example after review. **Expected:** cost includes teacher tokens plus expert review time.

## Summary

Large models are valuable teacher candidates for long-tail and ambiguous document cases, but they are not ground truth. Use them behind evidence validation, explicit statuses, versioned prompts/models, and a silver-layer governance boundary. Teacher output becomes training data only through filtering and, for high-risk cases, human adjudication.

## References

- **[RES-DOCUSIGN-SLM]** DocuSign, "How a Small Model Learned to Do a Large Model's Job at DocuSign's Scale," vendor engineering case study, https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale (retrieved 2026-12-24; vendor-reported).
- **[RES-SNORKEL-DISTILL]** Snorkel AI, "Two approaches to distill LLMs for better enterprise value," vendor research case study, https://snorkel.ai/blog/two-approaches-to-distilling-llms-for-better-enterprise-value/ (retrieved 2026-12-24; vendor-reported).

