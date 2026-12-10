# Evaluating the Whole Pipeline

## Learning objectives and prerequisites

By the end of this chapter, you should be able to:

- construct an adjudicated, document-family-disjoint evaluation set;
- score contracts, evidence, assertions, ontology mappings, identity, retrieval, and citations without treating one as a proxy for another;
- use T-F1, G-F1, graph edit distance (GED), and semantic similarity as bounded diagnostics;
- organize failures with a shared taxonomy and negative fixtures; and
- define release gates whose results are reproducible.

Read Chapters 5–13 first. This harness is an **engineering recommendation**, not a standard or benchmark result. Examples are conceptual; only `examples/generic-insurance/verification.json` records companion execution.

## Why a single graph score is insufficient

Valid JSON can cite a real span and still reverse an exclusion; a correct source proposal can fail because the ontology lacks a suitable relation. Even a correct answer may have an unrelated citation.

Evaluate each decision at its own boundary, then their composition. SHACL establishes conformance to declared shapes, not source fidelity or semantic correctness [STD-SHACL]. This separation is Synanton engineering guidance, not independent experimental evidence [SYN-ENGINE-GUIDE].

![Figure 14.1 — Independent evaluation scorecards feeding a decision panel](../../shared/diagrams/build/v1-evaluation-layers.svg)

*Figure 14.1. Adjudicated sources feed independent contract, evidence, assertion, mapping, identity, retrieval, and citation scorecards, and a decision panel combines per-layer gates instead of hiding one layer’s failure inside a single aggregate score. Source: `shared/diagrams/v1-evaluation-layers.dot`.*

A failed upstream item remains visible downstream as blocked or not evaluable. Do not silently remove it from every denominator.

## Build the reference before choosing metrics

**Family-disjoint means split before chunking.** Group revisions, translations, near-duplicates, and documents derived from the same original into one family. Assign whole families to training, validation, or test partitions; only then create chunks and assertions. Few-shot demonstrations and training examples come from the training partition, never the test partition.

Qualified reviewers should independently inspect the exact source, proposed assertion, mapping, and required citations. Adjudication resolves disagreements where possible, but the dataset must preserve dissent and genuinely unresolved cases. Include positive assertions, correct abstentions, ambiguous references, and ontology gaps. Model or teacher output is a candidate label, not gold.

Version the annotation guide, family IDs, source and split digests, reviewer decisions, and adjudication status. Freeze the test manifest before prompt or model selection. Small reviewed sets aid diagnosis but limit statistical conclusions.

## A layered metric contract

Report counts beside rates, confidence intervals where meaningful, and results by family and error type. Define zero-denominator behavior explicitly.

| Layer | Minimum measurements | What the layer cannot prove |
|---|---|---|
| Contract | parse rate; schema-valid rate; complete-chunk rate; duplicate-key and malformed-line counts | Evidence support or meaning |
| Evidence | exact quote/span accuracy; correct document revision; evidence precision/recall; unsupported-assertion rate | Correct assertion or mapping merely because a quote exists |
| Assertion | one-to-one assertion precision/recall/F1; subject, object, relation, statement-kind, polarity, modality, attribution, scope, and qualifier scores; redundancy; false abstention | Ontology conformance or graph identity |
| Mapping | class/relation mapping accuracy; domain/range and qualifier conformance; false forced-mapping rate; ontology-gap and ambiguity detection precision/recall | That lexical similarity establishes equivalence |
| Identity and projection | same/different decision precision/recall; false-merge and false-split rates; occurrence linkage; provenance completeness; accepted-assertion/RDF round-trip checks | Retrieval usefulness or source truth |
| Retrieval | competency-question answer accuracy or set precision/recall; unsupported-answer rate; abstention accuracy | Citation adequacy |
| Citation | resolvable citation rate; citation precision/recall; source-support adjudication for each answer–citation pair | Answer correctness by itself |

For assertions, use maximum one-to-one matching so duplicates cannot become multiple true positives. Keep exact matching and an adjudicated semantic-equivalence match as separate reports. A “complete assertion” match must include every material qualifier; component scores explain partial failures but must not inflate the strict score.

Validation itself also needs measurement: negative-fixture detection rate, false acceptance of should-reject cases, and false rejection of valid controls. For retrieval, pre-register each question’s expected answer set, acceptable abstention, and required evidence. A right answer with a non-supporting citation fails the combined answer-and-citation check.

## Worked scoring example

Suppose an adjudicated family contains four complete assertions. A system emits five; three match one-to-one under the frozen policy. Then assertion precision is `3/5 = 0.60`, recall is `3/4 = 0.75`, and F1 is `2PR/(P+R) ≈ 0.667`.

The unmatched gold assertion is one omission candidate. The two unmatched outputs are not automatically two hallucinations: adjudication may identify a wrong relation, an unsupported invention, or an unreviewed but source-supported assertion absent from an incomplete reference. Keep reference-set mismatch and source support as separate judgments. Record why each item matched or failed rather than storing only the three aggregates.

## What graph-oriented metrics add—and omit

Ghanem and Cruz evaluate flat text-to-triple construction with T-F1, G-F1, G-BS/GM-GBS, GED, and edit-path-based hallucination and omission analysis [RES-GHANEM-2025]. These are useful **primary research** results for that task, but transferring the metric names to this richer pipeline requires explicit definitions.

| Diagnostic | Appropriate use | Limitation requiring another layer |
|---|---|---|
| T-F1 | Compare triple precision/recall under a frozen normalization and matching rule | Sensitive to surface and identifier choices; ignores qualifiers and may hide broken graph connectivity |
| G-F1 | Assess graph-level correspondence with the implementation’s matching algorithm fully specified | Strict whole-graph variants can make one local error fail an entire graph; different “graph match” algorithms are not interchangeable |
| GED | Summarize node/edge insertion, deletion, and substitution cost; lower is better | Costs need not reflect semantic severity; a distance alone does not identify the responsible stage or provide an edit path |
| Semantic similarity | Flag plausible paraphrases and near misses for review | Similar labels or embeddings do not prove relation equivalence, evidence support, or identity |

The study’s observation that G-BS often remained high is a warning against reading lexical similarity as exactness. Its synonym threshold is likewise not an ontology-alignment rule. `covers`, `excludes`, and `is eligible for` can share vocabulary while differing operationally. Rich assertions also make a flat triple score incomplete even when its arithmetic is correct.

The paper’s postprocessing offers another caution: outputs lacking the desired structure could be replaced by an empty-graph sentinel, increasing omissions while underestimating hallucinations. Therefore report raw contract failures, empty-output rate, postprocessed graph scores, hallucination, and omission together. Never award a system for producing nothing [RES-GHANEM-2025].

## Error taxonomy and adversarial fixtures

Assign one primary cause and any secondary causes to every failure. Useful categories are `contract_error`, `evidence_mismatch`, `subject_error`, `object_error`, `relation_error`, `statement_kind_error`, `polarity_error`, `modality_error`, `attribution_error`, `scope_error`, `qualifier_error`, `unsupported_mapping`, `ontology_gap`, `identity_error`, `reference_resolution_error`, `projection_error`, `retrieval_error`, `citation_error`, `redundancy_error`, `false_abstention`, and `unsupported_assertion` [SYN-DEVELOPER-GUIDE].

Negative fixtures turn that vocabulary into repeatable tests:

| Fixture | Required outcome |
|---|---|
| Malformed JSONL or duplicate keys | Contract failure; no downstream acceptance |
| Exact quote from the wrong revision, or an altered span | Evidence failure even if the words appear elsewhere |
| Exclusion emitted as a positive coverage grant | Polarity/statement-kind failure; SHACL validity cannot rescue it |
| Table number without row/header context or supported currency | Quarantine; no invented subject or unit |
| Similar but unjustified ontology property | Unsupported mapping, not a successful canonicalization |
| Same-name distinct entities and known aliases | No name-only merge; separately measure missed valid links |
| Correct answer paired with an unrelated quotation | Citation-support failure |
| Changed source, prompt, ontology, or contract | New cache namespace; never reuse the stale artifact |

Pair every negative fixture with a near-neighbor valid control. Otherwise a validator that rejects everything appears perfect.

## Practical verification and release gates

Persist raw and parsed outputs, match pairs, item diagnostics, and metrics. Pin data digests, prompt/model revisions, decoding settings, ontology/shapes digests, identity policy, projection code, queries, and evaluator version. Reconcile summary counts with the item ledger. Test the scorer with known matches, duplicates, empty outputs, and zero denominators.

**Engineering release gate:** require every hard negative fixture to fail closed, no unresolved provenance link in accepted RDF, and no regression beyond a predeclared threshold in any critical layer. Do not compensate for a false merge or unsupported citation with a higher triple F1. The companion capstone’s actual command status and outputs must be read from `verification.json`; this chapter supplies no execution result.

## Common mistakes and trade-offs

- **Random chunk splits:** inflate scores through related passages. Family splitting costs dataset size but measures transfer more honestly.
- **Only strict matching:** penalizes valid paraphrases. Only similarity matching accepts semantic drift. Publish both with adjudication.
- **Micro-averaging alone:** lets large families dominate. Add per-family and macro views, accepting noisier small-sample estimates.
- **Optimizing abstention or hallucination alone:** rewards empty systems. Jointly measure omissions, false abstentions, and supported coverage.
- **Automatic reference completion:** can convert model bias into gold. Reference additions need source review and a versioned adjudication record.
- **Excessive release dimensions:** increase review effort. Start with a small fixture set, but never collapse safety-critical identity and citation gates into an average.

## Exercises and expected outcomes

1. **Detect leakage.** Split two revisions of one policy into different partitions, then repair the split. *Expected outcome:* both revisions and their chunks share one family and one partition; the split manifest changes.
2. **Score without hiding failure.** Add one duplicate prediction to the worked example. *Expected outcome:* the duplicate cannot add a true positive; redundancy rises and the one-to-one ledger explains the change.
3. **Interpret emptiness.** Compare an empty graph with an unsupported triple. *Expected outcome:* the former has omission/false-abstention risk but little generated-content hallucination; neither is accepted as generally better.
4. **Localize a defect.** Use a correct source proposal mapped from “excludes” to `covers`. *Expected outcome:* assertion extraction can pass while mapping and end-to-end citation-supported answering fail.
5. **Test the validator.** Reject every input. *Expected outcome:* negative detection is high, but valid-control false rejection exposes the useless policy.

## Summary

Trustworthy evaluation is a chain of explicit measurements, not a leaderboard scalar. Family-disjoint adjudication anchors the data; layered metrics localize defects; graph metrics provide constrained diagnostics; typed errors and negative fixtures make regressions actionable. Answers and citations must pass together, and only the companion verification record can establish execution.

## References

- **[RES-GHANEM-2025]** Ghanem, H., and Cruz, C. (2025). “Fine-tuning or prompting on LLMs: evaluating knowledge graph construction task.” *Frontiers in Big Data*, 8, 1505877. DOI: [10.3389/fdata.2025.1505877](https://doi.org/10.3389/fdata.2025.1505877). Primary article in `synanton/evaluating-kg-construction.epub`, especially ch003–ch005 (Sections 2–4). Reader-added ch009–ch016 are not additional experiments.
- **[STD-SHACL]** W3C. *Shapes Constraint Language (SHACL).* Normative specification: <https://www.w3.org/TR/shacl/>.
- **[SYN-ENGINE-GUIDE]** *Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-engine-guide.md`, Sections 8 and 12. Engineering recommendations for stage-separated evaluation and adjudicated data.
- **[SYN-DEVELOPER-GUIDE]** *Developer Guide: Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-developer-guide.md`, Sections 8–11. Illustrative diagnostics, fixture, reproducibility, and metric guidance; not a runtime result.
