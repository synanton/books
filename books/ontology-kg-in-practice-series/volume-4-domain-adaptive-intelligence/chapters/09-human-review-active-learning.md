# Human Review and Active Learning

## Learning objectives and prerequisites

After this chapter, you should be able to:

- design a review event contract that captures decisions, evidence, authority, and reason codes;
- prioritize review using uncertainty, risk, conflict, and coverage gaps rather than random sampling;
- measure annotation quality and agreement;
- feed reviewed events into datasets and model improvements without leakage.

Prerequisites are Chapters 1–8 and basic annotation/QA experience.


## Background and source context

**Why it matters.** A model should be able to say "I am not sure" and have that uncertainty handled by an accountable person. Human review is the point where a domain expert examines the source evidence, applies business definitions, and records a decision that later becomes trustworthy training data or a released result. Active learning is the companion question: when review time is limited, which examples should people look at first?

**Where the ideas come from.** Active learning is a long-standing ML idea: select examples where uncertainty, impact, or representativeness suggests the next label will teach the most. Human-centered evaluation and dataset documentation work, such as Datasheets for Datasets, emphasizes recording how data was collected and what limitations it carries [RES-DATASHEETS]. Programmatic-labeling practice from Snorkel highlights conflict and agreement signals as useful review triggers [RES-SNORKEL-PROGRAMMATIC], while NIST AI 600-1 frames human oversight as part of risk management for generative AI [STD-NIST-GENAI]. This chapter combines those threads into a structured review-event and batch-selection design.

## Why review is a system interface, not a checkbox

Human review in document pipelines is often treated as "someone approves the output." That loses the most valuable information: which evidence the reviewer used, which definition was ambiguous, what rule the reviewer applied, and how confident they were. A useful review is an append-only event linking an evidence-bearing candidate to a reviewer, an authority boundary, a decision, and a reason code [RES-DATASHEETS].

Active learning is the complementary decision: with a fixed review budget, which documents should a person inspect? Random sampling wastes expert time on easy cases; model uncertainty alone can over-focus on indecision rather than business impact. A practical selector mixes uncertainty, risk tier, conflict, novelty, and underrepresented document slices, with human oversight tied to risk management obligations [STD-NIST-GENAI] [RES-SNORKEL-PROGRAMMATIC].

## Data trace: an active-learning review batch

### Input

The selector receives candidate scores and document metadata for a batch of synthetic Northstar packets:

```json
{
  "batchId": "review-batch-2026-01-10",
  "budget": 12,
  "candidates": [
    {
      "documentId": "doc-00421",
      "family": "commercial-policy-packet",
      "fields": [
        {"name": "policyNumber", "status": "FOUND", "evidenceValid": true, "confidence": 0.99},
        {"name": "coverageLimit", "status": "FOUND", "evidenceValid": true, "confidence": 0.94},
        {"name": "waterDamageCoverage", "status": "CONFLICT", "evidenceValid": true, "confidence": 0.52},
        {"name": "floodExclusion", "status": "AMBIGUOUS", "evidenceValid": true, "confidence": 0.61}
      ],
      "riskTier": "high",
      "containsTable": true,
      "ocrQuality": "medium"
    },
    {
      "documentId": "doc-00422",
      "family": "endorsement-only",
      "fields": [{"name": "endorsementNumber", "status": "NOT_FOUND", "evidenceValid": true, "confidence": 0.31}],
      "riskTier": "medium",
      "containsTable": false,
      "ocrQuality": "high"
    }
  ]
}
```

The selector records why each document was selected; this prevents "active learning" from becoming an opaque random sampler:

```json
[
  {"documentId": "doc-00421", "priority": 0.93, "reasons": ["CONFLICT", "high-risk", "new-family-slice"], "estimatedReviewMinutes": 11},
  {"documentId": "doc-00422", "priority": 0.44, "reasons": ["NOT_FOUND", "low-confidence"], "estimatedReviewMinutes": 4}
]
```

### Intermediate

The review task presents the exact evidence, definitions, and allowed actions. It should not force a reviewer to leave the interface to discover that the candidate cited the wrong page:

```json
{
  "reviewTaskId": "rt-00421-001",
  "documentId": "doc-00421",
  "sourceVersion": "9b1e...c72a",
  "field": "floodExclusion",
  "candidate": {
    "status": "CONFLICT",
    "value": null,
    "evidence": [
      {"page": 2, "bbox": [72, 180, 560, 214], "quote": "Endorsement END-7: Flood damage is excluded for locations outside Zone X."},
      {"page": 3, "bbox": [72, 310, 560, 340], "quote": "Water damage caused by seepage is excluded unless caused by a sudden pipe burst."}
    ]
  },
  "ontologyDefinition": "Coverage exclusion scope; distinguish flood, seepage, and location zone",
  "allowedActions": ["GOLD_ACCEPT", "GOLD_EDIT", "AMBIGUOUS", "NEEDS_POLICY_CLARIFICATION", "REJECT"],
  "allowedReasonCodes": ["MISSING_LOCATION_ZONE", "CONFLICTING_ENDORSEMENT", "EVIDENCE_MISMATCH", "DEFINITION_UNCLEAR"],
  "reviewerRole": "insurance-expert",
  "authorityLimit": "high-impact-scope"
}
```

The reviewer submits a structured event:

```json
{
  "reviewEventId": "rev-00421-008",
  "reviewTaskId": "rt-00421-001",
  "reviewer": {"id": "expert-07", "role": "insurance-expert", "authVersion": "authz-2026-01"},
  "decision": "GOLD_EDIT",
  "value": {"floodExclusion": "EXCLUDED_OUTSIDE_ZONE_X", "locationZone": null},
  "reasonCodes": ["MISSING_LOCATION_ZONE"],
  "evidenceUsed": ["seg-00421-p2#end-7", "seg-00421-p3#seepage"],
  "comment": "END-7 applies only outside Zone X; packet does not list insured locations, so retain scope qualifier.",
  "timeSpentSeconds": 280,
  "createdAt": "2026-01-10T10:40:00Z"
}
```

Batch quality metrics are produced alongside the labels:

```json
{
  "batchId": "review-batch-2026-01-10",
  "tasks": 12,
  "completed": 12,
  "meanTimeSeconds": 172,
  "duplicateTasks": 2,
  "agreement": {"exact": 0.83, "normalized": 0.92, "reasonCode": 0.78},
  "reviewerNotes": {"policyClarificationNeeded": 3}
}
```

### Output

The batch emits gold events, clarification requests, and dataset-update candidates while keeping review authority distinct from raw annotation:

```json
{
  "reviewBatchId": "review-batch-2026-01-10",
  "goldEvents": 8,
  "editedEvents": 3,
  "clarificationRequests": 1,
  "datasetUpdateCandidate": {
    "baseDataset": "gold-2026-12-20",
    "newEvents": ["rev-00421-008"],
    "requiresSecondReview": ["doc-00421.floodExclusion"],
    "leakageCheck": {"documentFamilies": "pass", "policyClusters": "pass"}
  },
  "modelFeedback": [
    {"field": "floodExclusion", "issue": "scope qualifier dropped", "recommendation": "prompt/schema revision"},
    {"field": "waterDamageCoverage", "issue": "confused seepage with flood", "recommendation": "add ontology definition and training slice"}
  ]
}
```

![Figure 9.1 — Human review and active-learning feedback loop](../../shared/diagrams/build/v4-human-active-learning.svg)

*Figure 9.1. Active learning selects evidence-bounded review tasks; review events update datasets, prompts, and ontology definitions. Source: `shared/diagrams/v4-human-active-learning.dot`.*

## Designing review and active learning

- **Batch selection:** use uncertainty, risk tier, conflict, evidence validity, family coverage, and reviewer capacity. Record selection reasons.
- **Task UX:** show the exact source page, bbox, quote, definitions, and allowed reason codes. Do not show only the model's preferred value.
- **Authority:** a reviewer may edit a field but not invent evidence; high-impact fields may require a second expert or policy owner.
- **Append-only events:** a correction is a new review event linked to the prior candidate; earlier labels remain auditable.
- **Quality control:** duplicate tasks, agreement metrics, reviewer calibration, and handling of contradictions.
- **Feedback classification:** route findings to the right loop (prompt, task contract, ontology, gold data, model retraining).

## Verification and review

Run these review fixtures:

1. **Duplicate task:** two independent reviewers; store exact/normalized/reason-code agreement and resolution.
2. **Evidence mismatch:** candidate cites wrong page; reviewer can mark `EVIDENCE_MISMATCH` without editing the value.
3. **Authority violation:** non-expert attempts a high-impact edit; access denied and audit recorded.
4. **Stale candidate:** source version changes during review; task is invalidated or reissued, never silently applied.
5. **Leakage check:** reviewed document family also appears in test; split validation must flag it.

## Implementation notes: review batching and active-learning score

A simple auditable active-learning score for a candidate field can be computed from interpretable components:

```text
priority(field) = 0.35 * normalized_uncertainty
                + 0.25 * risk_weight
                + 0.20 * conflict_or_abstain
                + 0.15 * slice_underrepresentation
                + 0.05 * evidence_quality_risk
```

Keep the weights in configuration and record them in the batch audit. For a field with `CONFLICT`, the normalized uncertainty term should not be the only reason it is selected; conflict/risk must dominate. A batch should include some coverage-exploration cases (new template/family) even if uncertainty is lower, otherwise the review system overfits to frequent families.

Reviewer UI controls that prevent accidental data damage:

- evidence panel shows source page render, zoomed bbox, extracted text, and alternative hypotheses;
- field editor accepts typed values, units, and date formats with inline validation;
- reason codes are required when decision is not `GOLD_ACCEPT`;
- second-review flag is required for high-impact fields;
- **Save** creates an immutable review event; correcting a previous event creates a new event with `supersedes` link;
- stale-task banner appears if source hash or task/ontology version changed while review was open.

Measure reviewer calibration with duplicate tasks and periodic gold audits. If agreement on reason codes is low even when exact value agreement is high, clarify definitions or UI categories before expanding active-learning volume.

## TFA, adjudication, and feedback without per-field retraining

DocuSign's custom-extraction workflow adds a practical human gate called Test for Accuracy: before activating a user-defined field across a large backlog, the user runs a small controlled sample and manually verifies or corrects the normalized outputs [RES-DOCUSIGN-CUSTOM-EXTRACTIONS]. For standard fields, legal SMEs and independent annotators created triple-annotated evaluation data and used panel review to resolve disagreements [RES-DOCUSIGN-SLM]. In production, acceptance and revision telemetry gives an online signal of field health; the vendor reports high acceptance rates and describes a future feedback loop where user corrections become persistent rules rather than triggering a full retraining [RES-DOCUSIGN-CUSTOM-EXTRACTIONS]. The review lesson is to separate three artifacts: candidate extraction, human adjudication event, and the downstream use of corrected examples. A TFA-style sample saves review effort by testing the definition and extraction contract on a small slice before spending review time on a full archive.

## Common mistakes and trade-offs

- Showing the predicted value before evidence; reviewer anchoring biases labels.
- Recording only corrected values, not reason codes and evidence used.
- Allowing corrections to overwrite prior gold labels without an event trail.
- Calling any low-confidence sample "active learning" without business-impact weighting.
- Measuring reviewer speed instead of quality and consistency.
- Mixing prompt-fix feedback into training data without a dataset version.

## Exercises with expected outcomes

1. Write a review event schema with candidate ID, source version, reviewer authority, decision, reason codes, evidence IDs, and timestamp. **Expected:** original candidate and corrected result are both reconstructible.
2. Define a batch-priority function over the 120-packet pool. **Expected:** selected batch includes one high-risk conflict and one underrepresented family.
3. Create a duplicate-review fixture and compute exact/normalized agreement. **Expected:** disagreement produces a resolution record rather than silent label selection.

## Summary

Human review is structured evidence adjudication with authority, reason codes, and append-only events. Active learning spends scarce review capacity on uncertain, risky, conflicting, and uncovered slices. The feedback must be classified and versioned so it improves the right part of the system without contaminating evaluation data.

## References

- **[RES-DATASHEETS]** Gebru et al., "Datasheets for Datasets," https://arxiv.org/abs/1803.09010 (primary research).
- **[RES-SNORKEL-PROGRAMMATIC]** Snorkel AI, "How we built better GenAI with programmatic data development," industry research, https://snorkel.ai/blog/how-we-built-better-genai-with-programmatic-data-development/ (retrieved 2026-12-24; vendor-reported).
- **[STD-NIST-GENAI]** NIST, "Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile (AI 600-1)," https://doi.org/10.6028/NIST.AI.600-1 (government framework).
- **[RES-DOCUSIGN-CUSTOM-EXTRACTIONS]** DocuSign AI Team, "Turning a Loose Field Definition Into a Reliable Contract Extraction," vendor engineering blog, 2026, https://www.docusign.com/blog/how-docusign-enables-custom-extractions (vendor-reported).
- **[RES-DOCUSIGN-SLM]** DocuSign AI Team, "How a Small Model Learned to Do a Large Model's Job at Docusign's Scale," vendor engineering blog, 2026, https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale (vendor-reported).
