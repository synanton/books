# Programmatic Labeling and Weak Supervision

## Learning objectives and prerequisites

After this chapter, you should be able to:

- represent domain knowledge as multiple imperfect labeling functions rather than one LLM call;
- measure coverage, overlap, conflict, and correlation among labeling sources;
- combine votes with provenance and confidence while keeping disagreements visible;
- decide when weak labels are eligible for training or must go to human review.

Prerequisites are Chapters 3–7 and basic probability/statistics.


## Background and source context

**Why it matters.** Expert labels are expensive, while documents contain many deterministic signals: a policy number follows a pattern, a table header gives context to a value, and a date label usually introduces a date. Programmatic labeling turns those partial signals into votes that can cover many documents quickly. The point is not to assume the rules are always right; it is to combine imperfect sources transparently, measure disagreements, and route uncertain cases to people.

**Where the ideas come from.** Snorkel's programmatic data-development approach popularized the idea of labeling functions that vote or abstain and a combiner that learns or applies reliability weights [RES-SNORKEL-PROGRAMMATIC]. In document processing, those functions may be regular expressions, table readers, reference lookups, small classifiers, or teacher models. This chapter applies the idea with one extra discipline from the book's overall design: preserve source lineage and field-specific evidence for every vote, so the resulting silver data can be audited and versioned.

## Why weak supervision belongs in document intelligence

Expert labels are expensive and slow. Documents also carry deterministic structure that a general model wastes effort learning: policy numbers follow a pattern, dates appear under labels, a table row has a known header, and an endorsement keyword signals scope. Programmatic labeling combines rules, dictionaries, regexes, small classifiers, schema validators, and model predictions into silver supervision. The point is not to pretend imperfect sources are correct; it is to measure and combine them transparently [RES-SNORKEL-PROGRAMMATIC].

Weak supervision is especially useful for:

- bootstrapping rare field values with high-precision patterns;
- providing negative/abstain signals without hand-labeling thousands of pages;
- detecting conflicts between sources so experts review only the contested cases;
- reducing dependence on a single teacher model revision.

## Data trace: labeling policy fields with multiple sources

### Input

For a batch of 120 synthetic packets, define several labeling functions. Each function receives a parsed document and returns a label or `ABSTAIN`; it also records its own version and rule reason:

```json
{
  "datasetVersion": "silver-candidate-2026-12-21",
  "task": "policy-field-extraction@2.1.0",
  "labelingFunctions": [
    {"id": "lf_policy_regex", "field": "policyNumber", "type": "regex", "rule": "\\bPL-[0-9]{4}\\b", "version": "1.2"},
    {"id": "lf_table_header", "field": "coverageLimit", "type": "table", "rule": "row where coverage = Commercial General Liability", "version": "1.0"},
    {"id": "lf_date_label", "field": "effectivePeriod", "type": "rule", "rule": "line starts with Policy Period:", "version": "1.1"},
    {"id": "lf_small_slm", "field": "effectivePeriod", "type": "model", "model": "policy-slm-4.2.0", "threshold": 0.80},
    {"id": "lf_teacher_flood", "field": "floodExclusion", "type": "teacher", "model": "large-model-x", "promptVersion": "3.2"},
    {"id": "lf_reference_zone", "field": "locationZone", "type": "reference-table", "rule": "lookup policy location list", "version": "2026-11"}
  ]
}
```

### Intermediate

The vote matrix shows per-document labels and abstentions. Agreement is not assumed: low-confidence or conflicting votes become explicit:

```json
[
  {"documentId": "doc-00421", "field": "policyNumber", "votes": {"lf_policy_regex": "PL-2048", "lf_small_slm": "PL-2048"}, "conflict": false},
  {"documentId": "doc-00421", "field": "coverageLimit", "votes": {"lf_table_header": {"amount": 2500000, "currency": "USD"}, "lf_small_slm": null}, "abstain": ["lf_small_slm"]},
  {"documentId": "doc-00421", "field": "effectivePeriod", "votes": {"lf_date_label": {"start": "2026-01-01", "end": "2026-12-31"}, "lf_small_slm": {"start": "2026-01-01", "end": "2026-12-31"}}, "conflict": false},
  {"documentId": "doc-00421", "field": "floodExclusion", "votes": {"lf_teacher_flood": "EXCLUDED", "lf_reference_zone": "NOT_FOUND"}, "conflict": true, "conflictReason": "scope depends on missing location zone"}
]
```

Correlations and coverage are measured across the batch:

```json
{
  "field": "effectivePeriod",
  "coverage": {"lf_date_label": 0.91, "lf_small_slm": 0.84},
  "agreementGivenBoth": 0.97,
  "conflicts": 4,
  "reviewQueue": 4
}
```

The combiner does not simply average all sources. It applies per-source precision estimates and dependency adjustments; sources derived from the same base model or regex family may share errors. The output is a labeled record with the vote trace and reason:

```json
{
  "documentId": "doc-00421",
  "field": "effectivePeriod",
  "label": {"start": "2026-01-01", "end": "2026-12-31"},
  "labelStatus": "SILVER",
  "confidence": 0.96,
  "sourceVotes": [
    {"lf": "lf_date_label", "value": {"start": "2026-01-01", "end": "2026-12-31"}},
    {"lf": "lf_small_slm", "value": {"start": "2026-01-01", "end": "2026-12-31"}}
  ],
  "combinerVersion": "vote-model-2.0",
  "eligibleForTraining": true,
  "requiresReview": false
}
```

### Output

The weak-supervision run produces a silver dataset, a conflict report, and a provenance summary. It does not silently promote labels to gold:

```json
{
  "runId": "ws-2026-12-21-01",
  "datasetVersion": "silver-2026-12-21",
  "summary": {"documents": 120, "fields": 5, "silverLabels": 492, "reviewItems": 37, "abstentions": 71},
  "conflictReport": [
    {"documentId": "doc-00421", "field": "floodExclusion", "votes": {"lf_teacher_flood": "EXCLUDED", "lf_reference_zone": "NOT_FOUND"}, "route": "HUMAN_REVIEW", "reason": "scope-missing"}
  ],
  "lineage": {
    "labelingFunctions": ["lf_policy_regex@1.2", "lf_table_header@1.0", "lf_date_label@1.1", "lf_small_slm@4.2.0", "lf_teacher_flood@3.2", "lf_reference_zone@2026-11"],
    "combiner": "vote-model-2.0",
    "sourceDataset": "parsed-2026-12-20"
  }
}
```

![Figure 8.1 — Weak supervision from labeling functions to silver dataset](../../shared/diagrams/build/v4-weak-supervision.svg)

*Figure 8.1. Labeling functions vote or abstain; conflicts and low-agreement cases go to review; silver data keeps source lineage. Source: `shared/diagrams/v4-weak-supervision.dot`.*

## Designing labeling functions carefully

- **Start with precision:** a regex that fires rarely but is always right is useful; a fuzzy rule that fires often and is wrong poisons training.
- **Treat abstention as first-class:** rules should return `ABSTAIN`, not a forced guess.
- **Record dependency:** two functions based on the same teacher model are not independent votes.
- **Stratify by field and family:** a labeling function good on typed policies may fail on scans; measure coverage separately.
- **Test leakage:** a rule that uses a downstream field to label an upstream field creates circular supervision.
- **Keep rule versions:** editing a regex changes label semantics; produce a new dataset version.
- **Use reference data as a source and as a validator:** dictionaries and location tables can vote and also check scope constraints.

## Verification and review

Evaluate weak supervision against a gold sample before training:

- precision/recall/coverage per labeling function;
- conflict rate and review burden;
- agreement conditioned on both sources voting;
- distribution shift between silver and gold;
- false positives on negative fixtures (e.g., property-damage row labeled as liability limit).

Expected outcome: an explicit decision about which fields are safe for silver-only training and which require gold review. A field with high conflict but high value should go to expert review, not into training noise.

## Implementation notes: labeling-function tests and combiner math

Every labeling function should have its own contract, version, and unit tests:

```python
def lf_policy_regex(segment: dict) -> dict:
    # returns a vote or abstains; never mutates input
    match = re.search(r"\bPL-[0-9]{4}\b", segment["text"])
    if not match:
        return {"decision": "ABSTAIN", "reason": "pattern_absent"}
    return {"decision": "FOUND", "value": match.group(0), "reason": "policy_regex"}
```

Test each labeling function on positive and negative fixtures; a regex for `PL-\d{4}` should abstain on invoice numbers and account IDs. For a simple probabilistic combiner, maintain per-function precision estimates `p_i` and compute a weighted vote score:

```text
score(field=value) = sum over functions voting value of log(p_i / (1 - p_i))
margin = top_score - second_score
```

Clip `p_i` away from 0/1 and calibrate on a held-out gold sample. Record `margin` and whether a quorum (at least two independent sources) exists; a high margin from a single function may still go to review. Track per-field coverage and conflict rates weekly, and version the combiner so a changed weight/threshold produces a new silver dataset version rather than silently altering old labels.

## Sampling signals and expert vocabulary as data

Production supervision is not only about combining votes; it is also about choosing which documents receive attention. DocuSign's vendor report describes a sampling pipeline using three signal families: diversity across agreement/extraction types and sources, user-feedback corrections, and known error patterns with deliberate oversampling of failure cases [RES-DOCUSIGN-SLM]. The custom-extraction report adds that user-provided examples and acceptance/revision feedback become part of the evaluation and improvement loop [RES-DOCUSIGN-CUSTOM-EXTRACTIONS]. TDS contributes another kind of programmatic asset: an expert dictionary that encodes synonyms, disambiguations and cross-product equivalences (for example, "franchise" = "deductible") which a generic embedding or frequency model cannot recover reliably [RES-TDS-DOC-INTEL]. In data-engineering terms, these dictionaries and sampling signals should be versioned alongside labeling functions and teacher outputs, so a change in coverage or vocabulary can be evaluated like a model change.

## Common mistakes and trade-offs

- Counting teacher output and LLM-derived regex as independent when they share the same error source.
- Optimizing coverage while ignoring precision on high-impact fields.
- Hiding abstentions or forcing a majority label with no quorum.
- Reusing one silver dataset across ontology versions without re-mapping fields.
- Letting automated labeling silently overwrite human gold labels.
- Assuming weak supervision solves domain understanding; it amplifies whatever definitions you encode.

## Exercises with expected outcomes

1. Add three labeling functions for `policyNumber` with different precision/coverage profiles. **Expected:** a vote matrix shows conflicts and abstentions per document, and each function has a version.
2. Create a conflicting `floodExclusion` example and route it to review. **Expected:** both votes, evidence references, and conflict reason are preserved.
3. Compare two combiner configurations: majority vote and source-weighted combiner. **Expected:** a written trade-off shows differences on conflict cases and confidence calibration.

## Summary

Programmatic labeling combines rules, dictionaries, reference data, small models, and teachers into auditable silver supervision. Its value comes from explicit coverage, conflict, dependency, and precision measurement, not from replacing expert truth. Keep silver labels versioned and traceable, route conflicts to review, and never let weak labels silently become gold.

## References

- **[RES-SNORKEL-PROGRAMMATIC]** Snorkel AI, "How we built better GenAI with programmatic data development," industry research, https://snorkel.ai/blog/how-we-built-better-genai-with-programmatic-data-development/ (retrieved 2026-12-24; vendor-reported).
- **[RES-DOCUSIGN-SLM]** DocuSign AI Team, "How a Small Model Learned to Do a Large Model's Job at Docusign's Scale," vendor engineering blog, 2026, https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale (vendor-reported).
- **[RES-DOCUSIGN-CUSTOM-EXTRACTIONS]** DocuSign AI Team, "Turning a Loose Field Definition Into a Reliable Contract Extraction," vendor engineering blog, 2026, https://www.docusign.com/blog/how-docusign-enables-custom-extractions (vendor-reported).
- **[RES-TDS-DOC-INTEL]** Angela Shi and Kezhan Shi, "Enterprise Document Intelligence: A Series on Building RAG Brick by Brick, from Minimal to Corpus scale," Towards Data Science, May 2026, https://towardsdatascience.com/document-intelligence-a-series-on-building-rag-brick-by-brick-from-minimal-to-corpus-scale/ (practitioner series; local snapshot reviewed).
