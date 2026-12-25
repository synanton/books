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
    {"rule": "policyNumber regex PL-\d{4}", "result": "pass"},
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
    "policyNumber": {"pattern": "PL-\d{4}", "range": "synthetic-only"},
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
