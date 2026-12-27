# Dataset Engineering, Splits, and Lineage

## Learning objectives and prerequisites

After this chapter, you should be able to:

- define a dataset as a versioned, purpose-bound artifact with label-status and rights policy;
- design leakage-safe splits for document families, policy clusters, templates, and time;
- preserve lineage from source documents through annotations and transformations;
- distinguish gold, silver, synthetic, and rejected data for training and test eligibility.

Prerequisites are Chapters 1–9 and basic data-versioning concepts.


## Background and source context

**Why it matters.** A model's reported accuracy depends as much on how data was assembled and split as on the model architecture. In document collections, pages from the same policy, renewed templates, and near-duplicate forms can leak information between training and test sets. A dataset is therefore more than a folder of files: it is a versioned artifact with a purpose, inclusion rules, label statuses, split policy, and provenance.

**Where the ideas come from.** Datasheets for Datasets motivates structured documentation of motivation, composition, collection, preprocessing, uses, and limits [RES-DATASHEETS]. Provenance modeling, represented in standards such as PROV-O, reminds us to record which sources, activities, and versions led to derived artifacts [STD-PROV-O]. This chapter turns those principles into a practical dataset card and leakage checklist for synthetic insurance packets.

## Why dataset engineering determines model credibility

A model is only as credible as the dataset used to train and evaluate it. Two documents from the same policy renewal, two pages from one packet, or two synthetic variants generated from one template can land on opposite sides of a random split and create false confidence. Document datasets need grouping, deduplication, lineage, and explicit label-status policy [RES-DATASHEETS].

A dataset card answers: Why was the data collected? Which document versions and families are included? Who labeled it under which ontology/task contract? What is gold versus silver versus synthetic? What is excluded and why? How were splits constructed and checked for leakage? What rights and privacy constraints apply? Provenance records connect source, parser, annotation, transform, and dataset versions [STD-PROV-O].

## Data trace: building a release dataset from reviewed packets

### Input

A synthetic corpus snapshot contains 120 packets, reviewed labels, and source hashes:

```json
{
  "datasetCandidate": "ds-2026-12-22",
  "purpose": "evaluate and fine-tune policy-field extraction on commercial insurance packets",
  "sourceSnapshot": {"collection": "synthetic-insurance-packet-set", "capturedAt": "2026-12-21T06:00:00Z", "documents": 120},
  "taskVersion": "policy-field-extraction@2.1.0",
  "ontologyRelease": "insurance-core:2026-04",
  "documents": [
    {"documentId": "doc-00421", "sha256": "9b1e...c72a", "family": "commercial-policy-packet", "policyCluster": "policy-PL-2048", "templateFamily": "template-2025-C", "effectiveYear": 2026, "pages": 3},
    {"documentId": "doc-00422", "sha256": "1c4a...08be", "family": "policy-endorsement", "policyCluster": "policy-PL-2048", "templateFamily": "template-2025-C", "effectiveYear": 2026, "pages": 1},
    {"documentId": "doc-00423", "sha256": "77de...1f02", "family": "commercial-policy-packet", "policyCluster": "policy-PL-2049", "templateFamily": "template-2026-A", "effectiveYear": 2027, "pages": 3}
  ]
}
```

Annotations carry label status, evidence, and source events:

```json
{
  "documentId": "doc-00421",
  "annotations": [
    {"field": "policyNumber", "value": "PL-2048", "labelStatus": "GOLD", "evidence": ["seg-00421-p1#policy-number"], "reviewEvent": "rev-00421-001"},
    {"field": "floodExclusion", "value": {"scope": "OUTSIDE_ZONE_X", "zone": null}, "labelStatus": "GOLD", "reviewEvent": "rev-00421-008"},
    {"field": "endorsementSummary", "value": "END-7 flood exclusion; location zone missing", "labelStatus": "SILVER", "source": "teacher-2026-01-08-004"}
  ]
}
```

### Intermediate

Group documents before splitting. A policy cluster must remain in one split so an endorsement does not leak its policy between train and test:

```json
{
  "groups": [
    {"groupId": "policy-PL-2048", "documents": ["doc-00421", "doc-00422"], "family": "commercial-policy-packet", "effectiveYear": 2026, "templateFamily": "template-2025-C", "textSimilarityCluster": "cluster-041"},
    {"groupId": "policy-PL-2049", "documents": ["doc-00423"], "family": "commercial-policy-packet", "effectiveYear": 2027, "templateFamily": "template-2026-A", "textSimilarityCluster": "cluster-042"}
  ],
  "splitPolicy": {
    "groupKeys": ["policyCluster", "templateFamily", "textSimilarityCluster"],
    "holdout": {"kind": "effectiveYear", "testYears": [2027]},
    "constraints": ["same policyCluster cannot cross train/dev/test", "near-duplicate templates cannot cross train/test"]
  }
}
```

The split assignment stores counts and automated leakage checks:

```json
{
  "datasetVersion": "ds-2026-12-22",
  "splits": {
    "train": {"documents": 78, "families": {"commercial-policy-packet": 30, "policy-endorsement": 48}, "years": [2024, 2025]},
    "dev": {"documents": 18, "families": {"commercial-policy-packet": 8, "policy-endorsement": 10}, "years": [2026]},
    "test": {"documents": 24, "families": {"commercial-policy-packet": 12, "policy-endorsement": 12}, "years": [2027]}
  },
  "leakageChecks": [
    {"check": "policyClusterCrossSplit", "result": "pass"},
    {"check": "templateFamilyCrossTrainTest", "result": "pass"},
    {"check": "nearDuplicateCosSimAbove0.95", "result": "pass"},
    {"check": "goldTestUsedInTraining", "result": "pass"}
  ],
  "excluded": [
    {"documentId": "doc-00499", "reason": "missing source hash"},
    {"documentId": "doc-00500", "reason": "duplicate bytes of doc-00421"}
  ]
}
```

### Output

The dataset card becomes a frozen, versioned artifact referenced by every training and evaluation run:

```json
{
  "datasetId": "ds-2026-12-22",
  "version": "2026.12.22",
  "purpose": "commercial-insurance policy-field extraction benchmark and training",
  "source": {"collection": "synthetic-insurance-packet-set", "snapshot": "2026-12-21T06:00:00Z", "documentCount": 120, "transforms": ["parse-pdf-layout@1.4.2", "normalize@1.0", "label-aggregate@2.1"]},
  "labelStatusCounts": {"GOLD": 498, "SILVER": 112, "SYNTHETIC": 24, "REJECTED": 17},
  "splits": {"train": 78, "dev": 18, "test": 24, "splitUnit": "policyCluster"},
  "taskVersion": "policy-field-extraction@2.1.0",
  "ontologyRelease": "insurance-core:2026-04",
  "rights": {"synthetic": true, "distribution": "permitted-for-book-example", "reviewRequired": false},
  "limitations": ["synthetic templates only", "no handwritten documents", "single language (en)", "location-zone field missing in some packets"],
  "trainingEligibility": {
    "gold": true,
    "silver": "case-by-case with source lineage and confidence threshold",
    "synthetic": "train-only, never test",
    "rejected": false
  },
  "frozen": true,
  "createdAt": "2026-12-22T08:00:00Z",
  "lineage": {"sourceManifestSha256": "aa31...", "annotationEvents": 612, "codeVersion": "dataset-builder-1.8.0"}
}
```

![Figure 10.1 — Grouping, leakage-safe splitting, and dataset lineage](../../shared/diagrams/build/v4-dataset-splits.svg)

*Figure 10.1. Group before splitting; preserve source, annotation, transform, and split lineage in the dataset card. Source: `shared/diagrams/v4-dataset-splits.dot`.*

## Dataset portfolio, admission, and recipes

A local dataset portfolio should keep datasets separate by purpose; do not merge them into one undifferentiated training corpus:

| Dataset | Role in experiments | Main limitation / do not use as |
|---|---|---|
| Strata Insurance Corpus | Synthetic document breadth, ingestion/retrieval tests; multi-format and scanned documents | Do not treat QA/forms as ontology gold; create reviewed mappings to the task contract |
| GNOTHEIA Insurance v2 | Claim polycontexts, SBVR rules, and claim-related documents | Blank `status`/`statusReasoning` fields are unlabeled outcomes, not negatives; group splits by claimant/policy/scenario |
| ContractNLI | External contract evidence/entailment evaluation with official splits/hypotheses/spans | Not an insurance extraction SFT corpus; preserve its official task and labels |
| Policy-Structure-Pages | Deferred structural supervision over page images and trees | Research-only/gated access; do not redistribute images/text; do not make it a first experiment dependency |

Admission checklist for any corpus:

1. Pin the exact source revision and record a local digest; verify every file against the source manifest.
2. Record license/rights decision, permitted uses, redistribution limits, and retention, including whether derived text/output may be published.
3. Inspect real schema/manifests before parsing; do not assume a clean text layer or infer labels from missing fields.
4. Separate source document families, templates, and split groups before any annotation or synthetic generation; group related claims/policies/scenarios together.
5. Keep raw restricted data outside Git; publish only synthetic/approved aggregates and reviewed recipes.
6. Treat dataset-specific recipes as documented starting points requiring current verification, not guaranteed APIs; the migration log records the Ontony field-guide source and its rights boundary.

## Splits, duplicates, and label eligibility

- **Group before split:** policy, account, claim, template family, and near-duplicate clusters are split units, not individual pages.
- **Temporal holdout:** keep a future year/template out of training to estimate drift robustness.
- **Page/chunk rule:** pages/chunks of one packet never cross splits.
- **Duplicates:** collapse exact hash duplicates; cluster or flag near-duplicates.
- **Test policy:** test set is gold unless explicitly a synthetic stress set; synthetic augmentations are train-only.
- **Label policy:** gold, silver, synthetic, and rejected are explicit; silver requires source lineage and confidence eligibility.
- **Leakage tests:** check group keys, template families, similarity clusters, and prompt-tuning history; record results in the card.

## Verification and review

Validate a candidate dataset before freezing:

1. Recompute source hashes and confirm every included document resolves.
2. Run group/similarity leakage tests and inspect any cross-split group.
3. Verify every gold label has reviewer and evidence; silver has source/version metadata.
4. Check split counts by family, year, OCR quality, and field.
5. Compare card claims with manifest and split records.
6. Freeze the version and reference its digest in every training/evaluation run.

## Implementation notes: manifest hashing and split checks

A dataset is reproducible when every input can be resolved by digest. A minimal manifest-hash procedure:

1. canonicalize each document manifest entry (sorted keys, UTF-8, newline normalized);
2. compute `sha256` over each source document and parsed artifact;
3. compute `sourceManifestSha256` over the sorted list of document IDs and hashes;
4. compute `annotationManifestSha256` over sorted annotation/review event IDs;
5. store both in the dataset card and in every training/evaluation run.

Split leakage tests should be executable and recorded:

```python
def assert_no_group_crosses_splits(rows, group_key):
    groups = {}
    for row in rows:
        groups.setdefault(row[group_key], set()).add(row["split"])
    leaked = {g: sorted(s) for g, s in groups.items() if len(s) > 1}
    assert not leaked, f"leaked groups: {leaked}"
```

Run checks on `policyCluster`, `templateFamily`, `textSimilarityCluster`, and source-document hash. For near-duplicate detection, report the threshold used (for example character n-gram Jaccard or embedding cosine) and keep pairs above threshold in the same split or mark one as duplicate. Maintain a small append-only split history: if a group is reassigned for a new dataset version, record the reason; do not silently reshuffle between versions when comparing experiments.

## Consent, sampling, and corpus-level structure

DocuSign's vendor reports state that real-time inference data and training data are separated, raw identifiable customer data is not used for training, and training data passes through a compliance/anonymization process [RES-DOCUSIGN-SLM]. The sampling pipeline also selects documents for diversity, user feedback and known error patterns across extraction types [RES-DOCUSIGN-SLM], while custom fields add user-provided examples and synthetic candidate fields to evaluation [RES-DOCUSIGN-CUSTOM-EXTRACTIONS]. These are dataset-lineage facts, not just privacy notes: consent/anonymization status, sampling signal, document family and error slice belong in the dataset card and should be reproduced when a new model is evaluated. TDS's corpus-index design offers a complementary operational dataset: one typed row per document built by a hierarchical question cascade from curated cascade/concept/doctype/nomenclature tables [RES-TDS-DOC-INTEL]. That index supports filtering, auditability and cost control; it should be versioned separately from training datasets because its purpose is retrieval and routing, not supervision.

## Deep dive: dataset schema, grouping and release mechanics

A training dataset is a release artifact, not a folder of JSONL. The dataset contract should make each example traceable to a source document, parser version, contract version, teacher/reviewer event and split decision. If a reviewer or auditor cannot reconstruct why an example is in the training split and not the test split, the dataset is not ready for model training.

### A practical dataset record

Store examples in an immutable snapshot directory with a manifest that points to content-addressed or copied records. A single record can look like this:

```json
{
  "exampleId": "ex-00421-coverageLimit-001",
  "documentId": "doc-00421",
  "groupIds": {"packetId": "pkt-00421", "insuredEntityId": "ent-88ac", "templateId": "policy-packet-v3"},
  "split": "train",
  "taskVersion": "2.1.0",
  "ontologyRelease": "insurance-core:2026-04",
  "schemaVersion": "extraction-result@2.0.0",
  "source": {
    "sha256": "9b1e...c72a",
    "pages": [1],
    "parserVersion": "pdf-layout-1.4.2"
  },
  "field": "coverageLimit",
  "input": {
    "evidence": [{"segmentId": "seg-00421-p1", "quote": "Commercial General Liability | USD 2,500,000"}],
    "contextRefs": ["table:p1-t1"]
  },
  "label": {
    "status": "FOUND",
    "value": {"amount": 2500000, "currency": "USD"},
    "evidence": [{"page": 1, "quote": "Commercial General Liability | USD 2,500,000", "tableId": "p1-t1", "row": 1}],
    "labelOrigin": "human_gold",
    "reviewEventId": "rev-00421-008",
    "authority": "senior_underwriter"
  },
  "createdAt": "2026-12-22",
  "checksum": "sha256:2f9c..."
}
```

`labelOrigin` must distinguish `human_gold`, `teacher_silver`, `programmatic_silver`, `synthetic` and `rejected_candidate`. The record's evidence block is input context; the label's evidence is the approved citation. Do not collapse them, because a model may have seen a different context than the reviewer used to approve the label, and future debugging needs both.

The dataset manifest should capture:

```json
{
  "datasetId": "ds-2027-01-15",
  "version": "1.0.0",
  "status": "frozen",
  "createdAt": "2027-01-15",
  "taskVersion": "2.1.0",
  "ontologyRelease": "insurance-core:2026-04",
  "sourceCutoff": "2027-01-14",
  "recordCounts": {"train": 1240, "validation": 310, "test": 310},
  "splitPolicy": {
    "groupBy": ["packetId", "insuredEntityId"],
    "temporalHoldout": true,
    "dedupKey": ["source.sha256", "taskVersion", "field"]
  },
  "labelOriginCounts": {"human_gold": 380, "teacher_silver": 1420, "programmatic_silver": 60},
  "classBalance": {"FOUND": 1520, "NOT_FOUND": 210, "AMBIGUOUS": 70, "CONFLICT": 60},
  "fileHashes": {"examples.jsonl": "sha256:...", "manifest.json": "sha256:..."},
  "exclusions": ["packets with unreadable page 2", "duplicate template family"]
}
```

### Grouping, deduplication and leakage

The unit of grouping must be broader than the example. In document extraction, one packet can produce many field examples, and the same document may appear under two filenames or as a re-rendered scan. Grouping by `packetId` alone is insufficient if an insured entity or template appears across multiple packets. Define the group keys in advance and assert that no group appears in more than one split.

Leakage checks should include:

- **Content leakage:** identical or near-duplicate document digests/text across splits; normalize whitespace and test shingle similarity for re-rendered copies.
- **Entity/group leakage:** same policy, insured party, endorsement chain or claim appears in train and test.
- **Template leakage:** the same form/template version appears in both; report whether the test measures template generalization or field generalization.
- **Temporal leakage:** future documents/events used in training to predict earlier ones, especially in drift evaluation.
- **Label leakage:** a feature or context field derived from the target label itself; remove it before training.
- **Cross-task leakage:** a derived field's label computed using a field that is also a model input in the same task.

Deduplication must preserve meaning. Two policy pages can have identical boilerplate but different bboxes or page numbers; do not deduplicate blindly. Instead, store a canonical content hash for exact duplicates and record the duplicate group; choose one representative per split group for training, while retaining provenance for audit.

### Temporal splits and evolving contracts

For a system that will be retrained over time, random splits overestimate performance. Prefer:

- **Rolling temporal evaluation:** train on documents before a cutoff, validate on the next slice, test on a later slice. This measures generalization to future document versions.
- **Grouped holdout:** reserve an entire document family, template or entity type that will never appear in training until final evaluation.
- **Version-aware splits:** never put labels from task version 2.1.0 in a test set evaluated under task version 2.2.0 without accounting for the definition change.
- **Replay sets:** maintain a fixed regression set of high-value and known-failure examples to compare every candidate release.

A split assignment must be deterministic from a pinned splitter version and a seed-free hash of group IDs; if split membership changes between runs, artifacts cannot be compared. A practical scheme is:

```python
import hashlib

def stable_bucket(group_id: str, salt: str) -> float:
    digest = hashlib.sha256(f"{salt}:{group_id}".encode()).digest()
    return int.from_bytes(digest[:8], "big") / 2**64

def split_for(group_id: str, dataset_version: str) -> str:
    bucket = stable_bucket(group_id, dataset_version)
    if bucket < 0.70:
        return "train"
    if bucket < 0.85:
        return "validation"
    return "test"
```

The proportions are illustrative; the important properties are group-level assignment, deterministic reproducibility, and recording the salt/dataset version. Once an evaluation snapshot is frozen, do not re-bucket it when adding new data; extend a new dataset version instead.

### Immutable snapshots and release workflow

A dataset release should have a dead-simple lifecycle:

1. **Collect events:** reviewed gold, eligible silver, rejected candidates and metadata into a candidate store.
2. **Normalize schema:** validate records against the pinned dataset schema; quarantine malformed records with reason codes.
3. **Build groups and deduplicate:** compute group keys, canonical hashes and duplicate clusters.
4. **Split deterministically:** assign groups to train/validation/test according to the split policy; run leakage assertions.
5. **Generate manifest and card:** counts, label-origin mix, slice coverage, exclusions, known limitations and checksums.
6. **Freeze:** write the dataset snapshot to immutable storage; mark as `frozen` and reference its hash in training runs.
7. **Supersede, don't mutate:** corrections or new examples create a new dataset version; keep old versions readable for reproducing earlier evaluation.

Dataset cards should state provenance and limitations: what documents are included, what is excluded, how labels were produced, who reviewed them, what agreement/quality metrics were observed, and which known biases or gaps remain. This is essential both for engineering review and for downstream users deciding whether a model trained on the dataset fits their documents.

### Production checks

- Assert test-set hashes and group sets do not overlap training groups; fail the release if leakage checks fail.
- Compare label-origin and slice distributions between train and production samples; large shifts invalidate evaluation assumptions.
- Track retention and access-control requirements for source documents and derived text; deleting a source under policy must propagate to derived records or be documented as an allowed derived retention.
- Preserve the mapping from model version to dataset version and split manifest; retraining from an unversioned dataset is not reproducible.
- Include negative and abstention examples deliberately; a dataset of only accepted positives teaches overconfidence and poor `NOT_FOUND` behaviour.

## Common mistakes and trade-offs

- Randomly splitting pages or packets from one policy.
- Treating synthetic augmentations as independent test data.
- Recording final labels while dropping source evidence and transform versions.
- Using gold test data for prompt iteration and still calling it unseen.
- Hiding review status inside a generic "silver" label.
- Freezing before fixing ontology mapping; later silent changes make history unreadable.

## Exercises with expected outcomes

1. Assign three documents from one policy cluster to splits. **Expected:** all remain in one split and the leakage check reports `pass`.
2. Add exact and near-duplicate documents to the manifest. **Expected:** exact duplicate is excluded/collapsed; template-family leakage test catches a cross-split near-duplicate.
3. Write a dataset card for a 20-document subset. **Expected:** includes purpose, label counts, versions, rights, limitations, and lineage.

## Summary

Dataset engineering is where evidence, labels, and evaluation integrity converge. Treat datasets as versioned, purpose-bound artifacts with lineage, label-status eligibility, and leakage-safe group splits. A dataset card plus automated leakage checks makes training and evaluation reproducible; random split convenience is the fastest route to misleading accuracy.

## References

- **[RES-DATASHEETS]** Gebru et al., "Datasheets for Datasets," https://arxiv.org/abs/1803.09010 (primary research).
- **[STD-PROV-O]** W3C, "PROV-O: The PROV Ontology," https://www.w3.org/TR/prov-o/ (normative standard).
- **[RES-DOCUSIGN-SLM]** DocuSign AI Team, "How a Small Model Learned to Do a Large Model's Job at Docusign's Scale," vendor engineering blog, 2026, https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale (vendor-reported).
- **[RES-DOCUSIGN-CUSTOM-EXTRACTIONS]** DocuSign AI Team, "Turning a Loose Field Definition Into a Reliable Contract Extraction," vendor engineering blog, 2026, https://www.docusign.com/blog/how-docusign-enables-custom-extractions (vendor-reported).
- **[RES-TDS-DOC-INTEL]** Angela Shi and Kezhan Shi, "Enterprise Document Intelligence: A Series on Building RAG Brick by Brick, from Minimal to Corpus scale," Towards Data Science, May 2026, https://towardsdatascience.com/document-intelligence-a-series-on-building-rag-brick-by-brick-from-minimal-to-corpus-scale/ (practitioner series; local snapshot reviewed).
