# Synthetic Data and Controlled Augmentation

## Learning objectives and prerequisites

After this chapter, you should be able to:

- define synthetic augmentation from a measured coverage gap rather than from a generator prompt;
- preserve provenance and domain constraints for generated documents and labels;
- evaluate realism, diversity, leakage, and privacy risk before using synthetic data;
- restrict synthetic examples to appropriate training/evaluation roles and versions.

Prerequisites are Chapters 1–10 and basic data-generation/testing experience.


## Background and source context

**Why it matters.** Some document layouts and edge cases are too rare or too expensive to collect in sufficient numbers for training. Synthetic examples can fill measured coverage gaps—for example, a rare endorsement template or a scanned page variation—when constraints ensure the generated documents are valid and privacy-safe. They cannot prove real-world performance, and they must not be mixed into a gold test set.

**Where the ideas come from.** Data documentation practice from Datasheets for Datasets emphasizes recording how data was generated, selected, and limited [RES-DATASHEETS]. Document-model research such as Donut illustrates both the promise and the difficulty of learning document structure directly from images [RES-DONUT], which is a reminder that synthetic page renderings can accidentally teach artifacts of the generator instead of domain semantics. This chapter therefore treats augmentation as a controlled, versioned engineering step tied to a measured gap.

## Why synthetic data needs controls

Synthetic examples can expand rare document layouts, low-resource languages, edge-case wording, or scanned-page variations when real examples are scarce. They cannot manufacture real-world validity. A generator can introduce impossible policy wording, inconsistent dates, wrong table geometry, private-data leakage, or a stylistic artifact that a model learns instead of the intended domain rule [RES-DATASHEETS] [RES-DONUT].

Use synthetic data when a measured coverage gap justifies it:

- a rare endorsement pattern has too few gold examples;
- scanned/rotated/low-quality pages are underrepresented;
- a new document template needs stress tests before real examples arrive;
- a known model failure mode (e.g., folded table header) needs controlled fixtures.

Do not use synthetic data to inflate a test score or avoid collecting representative real data. The generator, prompt, template, seed, constraints, and review status must be versioned.

## Data trace: augmenting a rare endorsement with a synthetic variant

### Input

A coverage analysis shows the `END-7` flood endorsement appears in only 2 of 120 synthetic packets. A gap record defines what is missing and what invariants must hold:

```json
{
  "gapId": "gap-2026-12-20-end7",
  "observed": {"task": "policy-field-extraction@2.1.0", "field": "floodExclusion", "realExamples": 2, "target": 20, "missingSlices": ["location-zone", "page-2-endorsement", "scanned-page"]},
  "constraints": {
    "domain": "commercial-insurance",
    "ontologyRelease": "insurance-core:2026-04",
    "mustPreserve": ["policyNumber pattern", "date interval validity", "table header hierarchy", "endorsement scope wording"],
    "mustNotContain": ["real personal names", "real company names", "valid policy identifiers from non-synthetic data"],
    "layoutVariants": ["clean-text", "scanned-rotated", "table-page-break"]
  },
  "generator": {"name": "packet-synth-template", "version": "2.4", "seed": 17},
  "requestedCounts": {"train": 18, "validation": 0, "test": 0}
}
```

### Intermediate

Each generated packet records its template, source gaps, transformations, and validation checks. A synthetic packet is just as auditable as a parsed real packet:

```json
{
  "syntheticId": "syn-2026-12-20-end7-001",
  "sourceGap": "gap-2026-12-20-end7",
  "generator": {"name": "packet-synth-template", "version": "2.4", "seed": 17},
  "targetSplit": "train",
  "layoutVariant": "scanned-rotated",
  "document": {
    "documentId": "syn-doc-2048-001",
    "sha256": "f3aa...9c01",
    "pages": 2,
    "template": "policy-schedule-2025-C",
    "synthetic": true
  },
  "contentChecks": [
    {"rule": "policyNumber regex PL-\\d{4}", "result": "pass"},
    {"rule": "period end >= start", "result": "pass"},
    {"rule": "endorsement references covered policy", "result": "pass"},
    {"rule": "no real entity lookup match", "result": "pass"}
  ],
  "label": {"field": "floodExclusion", "value": "EXCLUDED_OUTSIDE_ZONE_X", "labelStatus": "SYNTHETIC", "evidence": [{"page": 2, "quote": "Endorsement END-7: Flood damage is excluded for locations outside Zone X."}]}
}
```

Quality checks operate at document and dataset level:

```json
{
  "batchId": "synth-batch-2026-12-20-01",
  "requested": 18,
  "generated": 18,
  "constraintPass": 18,
  "leakageChecks": {"realEntityNameOverlap": 0, "exactDuplicateOfReal": 0},
  "templateCoverage": {"clean-text": 6, "scanned-rotated": 6, "table-page-break": 6},
  "warnings": ["3 generated pages simulate OCR noise; review scanner realism"]
}
```

### Output

The synthetic records join a versioned dataset update with a restricted eligibility policy. They are train-only unless a separate synthetic stress test is explicitly labelled:

```json
{
  "datasetUpdate": {
    "baseDataset": "ds-2026-12-22",
    "newDatasetVersion": "ds-2026-12-23",
    "added": {"synthetic": 18, "gold": 0, "silver": 0},
    "eligibility": {
      "train": true,
      "validation": false,
      "test": false,
      "rationale": "augment rare endorsement pattern; synthetic variants cannot estimate real-world generalization"
    },
    "labelStatus": "SYNTHETIC",
    "generatorLineage": {"name": "packet-synth-template", "version": "2.4", "seed": 17, "gap": "gap-2026-12-20-end7"}
  },
  "limitations": [
    "synthetic wording may be cleaner than real endorsements",
    "location-zone variation is simulated, not sampled from real policies",
    "must be re-evaluated on real gold after deployment"
  ]
}
```

![Figure 11.1 — Synthetic augmentation is attached to dataset lineage and split policy](../../shared/diagrams/build/v4-dataset-splits.svg)

*Figure 11.1. Synthetic variants are versioned, constraint-checked, and assigned to train-only roles unless a stress-test usage is explicit. Source: `shared/diagrams/v4-dataset-splits.dot`.*

## Synthetic-data quality gates

- **Domain constraints:** dates, currency, IDs, ontology classes, relations, and evidence references must obey the task contract.
- **Label consistency:** the generated answer must be derivable from generated evidence; no label without a matching span.
- **Realism/diversity:** vary layout, OCR quality, table structure, language, and template families; measure coverage against the gap.
- **Privacy:** never copy real sensitive values into generator prompts or seeds; test for entity/name overlap and memorization risk.
- **Deduplication:** reject exact duplicates and cluster near-duplicates so synthetic variants do not leak across splits.
- **Role restriction:** synthetic data is train-only by default; any separate synthetic stress set must not replace real gold evaluation.
- **Provenance:** record generator version, prompt/template version, seed, source gap, transformations, and validation version.

## Verification and review

1. Generate one synthetic variant from `syn-2026-12-20-end7-001` and verify every content constraint.
2. Mutate the date to violate order and confirm the generator rejects or flags it.
3. Inject a real-looking personal name from a prohibited list and verify the privacy check catches it.
4. Place a synthetic variant in test and verify leakage policy rejects the assignment.
5. Compare model performance on real gold vs synthetic variants; document the gap.

## Implementation notes: generator manifest and realism review

A synthetic generator should produce a manifest per document and a validation report per batch. Include a template variable grammar and explicitly list fields that may vary:

```json
{
  "generator": "packet-synth-template@2.4",
  "template": "policy-schedule-2025-C",
  "variables": {
    "policyNumber": {"pattern": "PL-\\d{4}", "range": "synthetic-only"},
    "periodStart": {"range": ["2025-01-01", "2027-01-01"], "constraint": "end=start+1year"},
    "coverageRows": {"min": 2, "max": 4, "mustInclude": ["Commercial General Liability"]}
  },
  "layoutTransforms": ["clean", "rotate-3deg", "scan-200dpi", "page-break-table"],
  "forbidden": ["real insured names", "real policy numbers"]
}
```

Validation should include both rule-based checks and a human realism review sample. Ask a domain expert to rate a sample for plausibility of wording, table structure, and coverage/endorsement relationships; a generator can pass JSON constraints while producing legally nonsensical clauses. Track realism ratings and rejection reasons as part of generator evaluation.

Version generators with the synthetic dataset so a later bug fix does not silently change prior training data. If a synthetic variant fails privacy or realism checks, delete it from the candidate dataset and record exclusion; do not mask the issue by keeping it in a separate unlabelled folder. Synthetic test fixtures for parser stress testing can live in a separate `stress-tests/` namespace so they are never confused with gold evaluation data.

## Synthetic candidates for custom-field evaluation

When a customer defines a brand-new field, no pre-labeled ground truth exists. DocuSign reports two offline evaluation strategies: repurposing existing internal annotated datasets as if they were custom fields, and generating synthetic candidate fields from real documents using an internal taxonomy; it also uses LLM-as-a-judge utilities to assess semantic correctness while accounting for model nondeterminism [RES-DOCUSIGN-CUSTOM-EXTRACTIONS]. This is a useful distinction for synthetic-data design: generated fields/documents can test a pipeline's behavior before activation, but they are not evidence of real-world accuracy and must remain separate from gold test sets. They also need lineage back to the real documents or taxonomy used to seed them so reviewers can inspect whether sensitive content was copied. The chapter's synthetic augmentation rules—domain constraints, privacy checks, generator versioning and train-only role—apply directly; a synthetic candidate field should be marked as evaluation scaffolding, not as a production ground-truth label.

## Deep dive: controlled synthetic data and acceptance gates

Synthetic data is useful when real examples are scarce, expensive or restricted—but it changes the distribution in ways that are easy to miss. The goal is not “more documents”; it is coverage of controlled variations that the model must handle, with provenance and an evaluation plan that detects synthetic-to-real failure.

### Where synthetic data helps

- **Rare events:** an endorsement type, exclusion phrase or table layout that appears only a few times in gold data.
- **Known failure modes:** simulate OCR slips on a critical digit, merged table headers, dropped footnotes or contradictory dates to test robustness.
- **Stress tests:** create negative examples and near-misses that a model should abstain on or route to review.
- **Unit-style fixtures:** small deterministic examples for validators, parsers and labeling functions.
- **Privacy-safe coverage:** approximate document structure when real source documents cannot be used for development.

Synthetic data is usually a poor substitute for real production distribution. Use it to complement a real gold core and evaluate on real holdout data; never report synthetic-only accuracy as evidence of production quality.

### Generation strategies and trade-offs

| Strategy | What it produces | Useful for | Main risks |
|---|---|---|---|
| Template variation | Re-render known policy structures with new field values/layout jitter | Testing schema/contract generalization | Overfitting to generator vocabulary; template bias |
| Controlled perturbation | Modify real or synthetic text: synonyms, date formats, OCR-like character swaps, table reflow | Robustness to surface variation | Unrealistic errors; corrupted ground truth if perturbation not tracked |
| Rare-event synthesis | Generate a new endorsement/exclusion clause from structured rules + human review | Filling slice gaps | Unnatural clauses; label semantics drift |
| Negative generation | Omit a field, add conflicting evidence or wrong table row | Training/calibration for `NOT_FOUND`/`CONFLICT`/abstention | Ambiguous negatives; false negatives in labels |
| Teacher-generated examples | Use teacher with constrained templates to create additional cases | Broad phrasing coverage | Teacher bias amplified; contamination of evaluation |
| Retrieval-composed documents | Combine pages/tables from a controlled fixture library | Multi-page/long-context tests | Unrealistic document coherence; attachment precedence errors |

Every synthetic generator needs a manifest: generator version, seed, input fixture IDs, transformation parameters, output digests, intended slice/tags and whether the output is intended for training, validation or tests only. A synthetic example must never have a label that is merely the generator's assumed label without a contract validator or reviewer check; distinguishing “known by construction” from “verified against source” matters.

### A controlled augmentation pipeline

1. **Specify the gap:** which slice/field/status is underrepresented, and why? Sample from real error analysis or evaluation slices.
2. **Choose a bounded operator:** for example, table header drop, date format variation, digit OCR confusion, endorsement insertion. Keep the operator deterministic and versioned.
3. **Preserve ground truth or mark uncertainty:** if a transformation makes the correct answer ambiguous (for example, smearing a critical digit), the resulting label is `AMBIGUOUS` or excluded, not the original value.
4. **Validate with the same pipeline:** run parser, schema, evidence and semantic validators on synthetic outputs; a synthetic case that fails the contract is a fixture for bug diagnosis, not a training label.
5. **Measure distribution distance:** compare vocabulary, field/status balance, page lengths, table complexity and template mix against real data. Report mismatches rather than treating synthetic as distributionally identical.
6. **Split carefully:** synthetic variants derived from a real document inherit its group ID and split; never place a synthetic variant in train while its source is in test. Keep dedicated synthetic-only test slices clearly labelled for robustness measurement.
7. **Evaluate synthetic-to-real transfer:** train with and without the synthetic batch on the same real train split and compare on real frozen evaluation slices. If synthetic data improves a synthetic benchmark but hurts real slices, reject it.

A compact augmentation manifest:

```json
{
  "generator": "policy-perturb@1.4.0",
  "seed": 20261225,
  "sourceFixture": "doc-00421",
  "sourceGroup": "pkt-00421",
  "operators": [
    {"name": "format_date", "from": "2026-01-01", "to": "01/01/2026"},
    {"name": "ocr_swap_digit", "page": 3, "token": "Seepage", "to": "Seepaqe", "severity": "medium"}
  ],
  "intendedSplit": "train",
  "labelPolicy": "retain_if_meaning_unchanged_else_ambiguous",
  "validatorStatus": "pass",
  "outputHash": "sha256:..."
}
```

### Privacy, contamination and quality gates

Synthetic generation can still leak data if it copies real snippets, memorizes rare identifiers or uses a model trained on private documents. Apply the same data-classification and retention rules as real documents; redact or synthesize identifiers rather than perturbing real ones. For LLM-based generators, document provider data-use terms, prompt retention and whether generated content may reproduce training data.

Contamination is a subtle risk: if a generator uses a teacher or retrieval model that saw evaluation documents, synthetic training data can encode evaluation information. Keep evaluation documents out of generation prompts and maintain a held-out real set created before generator runs.

Acceptance checklist for a synthetic batch:

- **Purpose and slice documented:** which real gap does it target, and which split is it eligible for?
- **Ground truth verified:** each label is either known by deterministic construction and verified by validators or reviewed; ambiguous transformations are labeled `AMBIGUOUS`/excluded.
- **No real-set contamination:** source documents and evaluation fixtures not used as generator prompts unless explicitly permitted and tracked.
- **Privacy reviewed:** identifiers removed or fictional; no memorized real personal data; retention understood.
- **Distribution report attached:** vocabulary/template/length/table complexity differences from real data measured and explained.
- **Leakage checks passed:** source-group inheritance and duplicate checks prevent train/test contamination.
- **Real-transfer evaluation planned:** a comparison on real frozen data is defined before training; synthetic-only gains are not sufficient.
- **Rollback path:** synthetic data version can be removed from a future dataset without rewriting old snapshots.

A useful rule is to treat synthetic examples as **fixtures and augmentation**, not as a substitute for domain gold. They are best at exposing brittle components and filling controlled gaps; the real evaluation set remains the arbiter of production quality.

## Graph-first corpus construction: scenario truth before documents

A distinctive method from Ontony's insurance field-guide research reverses the usual data-first order. Instead of annotating a large document collection and inferring labels, construct a small scenario graph with known semantic truth and render documents from it:

```text
scenario graph / facts → document-family templates → rendered documents + provenance
                                              ↓
                               candidate assertions + labels derived from scenario truth
```

Steps:

1. **Bound the ontology and task contract first.** Use the small insurance slice from Chapter 3; keep claims, FNOL, and out-of-scope concepts explicitly deferred.
2. **Generate scenario truth before text.** Define the hidden scenario (policy, coverages, limits, deductibles, endorsements, effective dates, and intended positive/negative/unknown candidate pairs) in a versioned format.
3. **Render documents second.** Produce multiple original template/rendering styles from the same scenario. Emit a sidecar mapping from rendered facts and spans back to graph facts so evidence references are known rather than guessed after the fact.
4. **Derive labels from scenario truth.** Positive, explicit-negative, and unknown candidate pairs come from the scenario, not from a model's guess; an absent fact is unknown unless the scenario explicitly states negation.
5. **Preserve fact-to-text provenance.** Each rendered fact records the scenario/fact ID, document template/version, renderer version/seed, and exact span/offset. This survives truncation, ranking, and model failures.
6. **Validate the corpus factory before scaling.** Check node/relation types against the pinned ontology, scenario constraints and unique entity IDs, positive/negative consistency, template rendering, and absence of target-label leakage into model-visible input.
7. **Split by scenario and template lineage.** All documents, candidate pairs, paraphrases, and chunks derived from one scenario family stay in one split; hold out at least one independently authored template family. Split before rendering, not after.

A compact scenario record makes the hidden truth explicit:

```json
{
  "scenarioId": "scn-example-graphfirst-v1",
  "product": "property",
  "policyPeriod": ["2026-01-01", "2026-12-31"],
  "facts": [
    {"factId": "f-policy-1", "type": "InsurancePolicy", "policyNumber": "SYN-EXAMPLE-001"},
    {"factId": "f-coverage-1", "type": "Coverage", "coverage": "building", "limit": {"amount": 50000, "currency": "EUR"}},
    {"factId": "f-endorsement-1", "type": "Endorsement", "effectiveDate": "2026-06-01", "changes": "adds water damage to building coverage"},
    {"factId": "f-deductible-1", "type": "Deductible", "amount": {"amount": 500, "currency": "EUR"}}
  ],
  "templateFamily": "commercial-policy-family-A",
  "renderSeed": 20261227,
  "intendedSplit": "train",
  "rendererVersion": "graph-first-renderer-1.0.0"
}
```

The method is a **controlled PoC generator**, not proof of real-document understanding. It creates known intended semantics and cheap variation, while template-held-out evaluation tests semantic recovery rather than exact template memorization. It does not by itself prove generalization to real insurer documents; keep a real/independently authored gold set as the ultimate arbiter. The source research fixture and its frozen experiment are tracked in the migration log.

### Tool-assisted scenario design and extraction (optional examples)

Two optional tool workflows appear in the field-guide research; both are wrappers around the contract, not the source of truth:

- **NVIDIA NeMo Data Designer** is useful for designing scenario tables/schemas, column dependencies, previewing a small sample before scale, running code validators, and optionally using an LLM column for wording/layout variation. The hidden scenario and gold assertion must be defined before document text; an LLM may not own the hidden truth or self-report consistency.
- **Bespoke Curator** is useful for executing model-driven structured extraction, transformation, scoring, filtering, and export over local documents/scenarios. Its output is an intermediate candidate DTO until a deterministic adapter validates it against the task/evidence contract.

Both tools are version-sensitive: preview before scale, record generator/prompt/model/backend/cache/seed versions, and verify provider terms before sending data. Keep the hidden scenario/gold out of model-visible prompts, and keep generated candidates in a silver/review lane unless an independent review accepts them. Synthetic candidates should not be mixed into a gold test set.

### Model input/output separation for graph-first training

The model sees only the rendered chunk and task context, never the hidden scenario graph, gold label, or renderer variables. A training row can keep input and target separate:

```json
{
  "exampleId": "ex-graphfirst-0001",
  "input": {"chunkId": "chunk-example-0001", "task": "candidate-match@0.1.0", "policyCandidate": "SYN-EXAMPLE-001", "coverageCandidate": "building"},
  "target": {"label": "positive", "evidence": [{"quote": "building coverage applies to the insured location"}]},
  "provenance": {"scenarioId": "scn-example-graphfirst-v1", "templateFamily": "commercial-policy-family-A", "rendererVersion": "graph-first-renderer-1.0.0"}
}
```

Inference returns a candidate assertion with evidence and a three-way label (`positive`, `negative`, `unknown`); a deterministic adapter validates schema/evidence and records the result. Do not send the hidden scenario or gold target in the inference request. A minimal request/response record, validation outcome, and immutable manifest should be preserved for every run. Examples in Chapters 14 and 20 show how recorded results and capstone artifacts remain linked to these provenance fields.

## Common mistakes and trade-offs

- Generating synthetic data before measuring a real coverage gap.
- Treating generated evidence as a citation to a real-world policy.
- Using synthetic examples in the gold test set.
- Letting near-duplicate synthetic templates cross train and test splits.
- Ignoring generator/style artifacts that a model learns instead of domain rules.
- Sending real customer data into an external generator without privacy review.

## Exercises with expected outcomes

1. Write a gap record with constraints and requested split counts for a rare policy endorsement. **Expected:** each constraint is testable by an automated check.
2. Generate one valid and one constraint-violating synthetic packet. **Expected:** valid packet has label evidence and lineage; invalid packet is rejected with a rule ID.
3. Define eligibility rules for synthetic data. **Expected:** train only by default; any stress-test uses are labelled separately and never mixed into gold test.

## Summary

Synthetic augmentation is useful when attached to a measured gap, versioned generator, domain constraints, privacy checks, and role restrictions. It can expand coverage for rare templates and edge cases, but it cannot replace real-world evaluation. Keep synthetic labels explicitly marked and excluded from the gold test path.

## References

- **[RES-DATASHEETS]** Gebru et al., "Datasheets for Datasets," https://arxiv.org/abs/1803.09010 (primary research).
- **[RES-DONUT]** Kim et al., "OCR-free Document Understanding Transformer," https://arxiv.org/abs/2111.15664 (primary research/preprint; verify publication status).
- **[RES-DOCUSIGN-CUSTOM-EXTRACTIONS]** DocuSign AI Team, "Turning a Loose Field Definition Into a Reliable Contract Extraction," vendor engineering blog, 2026, https://www.docusign.com/blog/how-docusign-enables-custom-extractions (vendor-reported).
