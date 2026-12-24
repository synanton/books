# 02. Documents as Multimodal Evidence

## Learning objectives

After this chapter, readers should be able to:

- Explain the capability and its system boundary.
- Distinguish source evidence, domain meaning, model behavior, and workflow policy.
- Select an appropriate schema, method, and validation strategy.
- Trace a model output to its source and the versions that produced it.
- Identify failure modes and define observable acceptance criteria.
- Explain which parts are engineering recommendations rather than normative requirements.

**Prerequisites:** basic software engineering, JSON, APIs, and introductory machine-learning concepts.

## Why this matters

Meaning can depend on page geometry, tables, headers, footnotes, checkboxes, signatures, handwriting, stamps, visual grouping, and attachment relationships. Flattening too early destroys evidence.

A production system must make the boundary between observation and decision explicit. A document contains evidence; a parser creates observations; a model proposes an interpretation; validators test contracts and domain rules; and an authorized workflow accepts or rejects the proposal. Collapsing these stages into a single "AI answer" makes errors difficult to locate and governance difficult to enforce.

The examples use a synthetic commercial-insurance domain. Names, policy identifiers, and values are illustrative. Schemas are teaching contracts, not claims about deployed Synanton endpoints.

## Core concepts and terminology

- **Observation:** source-derived text, bounding box, table cell, or OCR token.
- **Prediction:** unreviewed model output.
- **Candidate:** prediction that passed basic parsing and contract validation.
- **Silver label:** machine-generated supervision not fully adjudicated.
- **Gold label:** accepted human-reviewed reference.
- **Accepted assertion:** domain claim that passed evidence and business policy.

Design principles:

1. Keep source evidence immutable and addressable.
2. Version task contracts, ontology releases, datasets, and models independently.
3. Preserve disagreement and uncertainty instead of forcing a single answer.
4. Use the smallest component that meets quality and operational constraints.
5. Keep inference, learning, evaluation, and approval paths logically separate.

## Methodology

Hash and preserve original bytes. Render pages immutably. Store OCR spans, layout blocks, coordinates, reading order, tables, and page images as versioned observations. Normalize while retaining mappings to source offsets and coordinates.

Make each step observable. Record input and output artifacts, implementation version, configuration digest, execution status, and warnings. A failed stage must not emit a successful result or leave stale evidence from a previous retry. Replays should preserve source identity.

Recommended sequence:

1. Define the task and decision boundary.
2. Pin source, schema, ontology, and implementation versions.
3. Produce a candidate with provenance and explicit status.
4. Validate syntax, evidence, semantics, and policy separately.
5. Record review or adjudication when required.
6. Evaluate against a frozen set before changing production behavior.

## Schema and data contract

The following JSON is a conceptual teaching example, not a vendor API.

```json
{
  "documentId": "doc-00421",
  "contentSha256": "sha256:example",
  "mediaType": "application/pdf",
  "pages": [
    {
      "page": 2,
      "blocks": [
        {
          "blockId": "p2-b17",
          "kind": "table_cell",
          "text": "Each occurrence",
          "bbox": [
            0.11,
            0.42,
            0.31,
            0.47
          ],
          "readingOrder": 17,
          "ocrConfidence": 0.98
        }
      ]
    }
  ]
}
```

The schema validates shape; semantic validators enforce domain invariants. Examples include date ordering, currency presence, source-span resolution against the exact document version, and required approval for high-impact fields. Unknown or ambiguous values should have explicit status codes rather than plausible guesses.

## Worked example

A declarations page lists a limit under 'Each occurrence'. Flattening leaves a number without its qualifier. A structure-aware representation preserves the header-to-cell relationship.

Keep original prediction, evidence, and final decision separate. A reviewer correction is a new event linked to the prior candidate. Do not overwrite the original model response: retaining it makes error analysis, retraining, and audit reconstruction possible.

## Verification and evaluation

- [ ] Every non-null value has resolvable source evidence.
- [ ] Source, parser, schema, ontology, model, and policy versions are recorded.
- [ ] NOT_FOUND, AMBIGUOUS, CONFLICT, and ABSTAIN are explicit.
- [ ] Gold evaluation data is not used for training or prompt tuning.
- [ ] Results are reported by document family, field, language, and risk tier.
- [ ] High-impact fields follow the required human approval policy.

Report evidence correctness separately from normalized value correctness. A wrong value with convincing but unrelated evidence may be more dangerous than an explicit abstention. Use severity-weighted gates where workflow impact warrants them.

## Common mistakes and trade-offs

- Treating valid JSON as proof of semantic correctness.
- Using one average confidence score for every field and document family.
- Training on unreviewed predictions and evaluating against similarly generated labels.
- Splitting near-duplicate documents randomly and overstating generalization.
- Changing ontology or task definitions without versioning data and evaluation.
- Optimizing inference cost while ignoring review, retries, and downstream correction.

The trade-off includes review effort, false-assertion impact, latency, data residency, operational complexity, and reversibility—not merely accuracy versus cost.

## Practical exercise

A declarations page lists a limit under 'Each occurrence'. Flattening leaves a number without its qualifier. A structure-aware representation preserves the header-to-cell relationship.

Write a task charter and positive/negative fixtures. Specify evidence requirements, status codes, reviewer authority, leakage boundaries, and a measurable acceptance rule.

**Expected outcome:** a written contract, representative fixtures, an evaluation plan, and a clear statement of which authority can approve the result.

## Summary

- Domain adaptation is a lifecycle, not a one-time fine-tuning job.
- Evidence, schema, ontology, model, and workflow versions must remain linked.
- Uncertainty and abstention are valid outputs.
- Human review and evaluation are part of system design.
- Deployment is a governed decision, not an automatic consequence of training completion.

## References

- [RES-LAYOUTLMV3]
- [RES-DONUT]
- [RES-SLIMDOC]
