# Ontony’s Two Semantic Tracks

> **Baseline.** Ontony is reviewed at `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3` (`research/task21-v04-semantic-audit`). Code, contracts, fixtures, and reports were inspected read-only; no tests, teacher calls, inference, training, or GPU jobs were run for this chapter.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish InsRel concept-pair classification from document-to-assertion extraction;
- use the active 14-concept/10-relation insurance slice without treating it as a finished ontology;
- select evidence, splits, and evaluation criteria appropriate to each track;
- identify future InsRel-4K and OWL/SKOS assembly work without reporting it as existing results.

Prerequisites are basic relation classification, ontology identifiers, and source-span evidence. Chapter 3 explains upstream SCEP evidence; this chapter begins with Ontony-owned contracts.

## Why two tracks need separate ledgers

Both tracks involve “relations” and “ontologies,” but they answer different questions. InsRel asks whether an ordered pair of already identified concepts has a specified semantic relationship. Document extraction asks which evidence-bearing assertions a particular document revision supports under a pinned ontology and extraction contract.

Combining their records would destroy that distinction. A `broader` label between two concepts has no necessary document span, polarity, modality, attribution, or insured-policy subject. Conversely, `policy_has_coverage` extracted from a paragraph is not a hierarchy label between the concept `InsurancePolicy` and the concept `Coverage`. The cross-project readiness plan explicitly prohibits sharing labels, splits, or performance claims between the tracks [ON-REPO] [GL-REPO].

## Track A: InsRel concept-pair classification

The executable preparation schema is `ontony-insrel-prep-0.2.0`. Its `PairRecord` contains ordered `concept_a` and `concept_b` references, an optional relation, source evidence and IDs, label origin, review status, gold flag, split, and annotation metadata. Gold labels require human review or adjudication; teacher annotations are always pending review and non-gold. Self-pairs are rejected [ON-REPO].

The active four-class relation inventory is:

| Label | Meaning for ordered pair `(A,B)` | Review caution |
|---|---|---|
| `broader` | A is broader than B. | Direction is semantic, not alphabetical or based on label length. |
| `narrower` | A is narrower than B. | It is not interchangeable with `broader` unless the pair is reversed. |
| `equivalent` | A and B have the same intended meaning in the recorded context. | Synonym-like labels, mappings, and equivalence are not automatically identical. |
| `other` | None of the three relations holds under the contract. | It is not a generic `related` assertion or evidence of disjointness. |

The research protocol proposes optional `related` and `disjoint` labels only as a separately evaluated six-class extension. They must not leak into four-class scores. The protocol’s primary split is concept-disjoint, with source- and insurance-line generalization as additional evaluations; random pair splits risk leakage through shared concepts, synonyms, and source-derived variants [ON-REPO].

**Implemented/test-backed:** InsRel preparation models and review workflows exist at the pinned revision; the wider repository also has synthetic extraction data, validation, deterministic splits, and backend-neutral experiment plumbing. **Design-only:** a validated InsRel benchmark and demonstrated compact-model improvement remain unestablished. Preparation is not a measured relation classifier.

## Track B: document-to-assertion extraction

The separate extraction contract is `ontony-insurance-extraction` version `0.1.0`, schema `ontony-extraction-assertion-0.1.0`. It pins ontology and contract IDs, versions, and digests. An asserted proposition has a subject, predicate, object, explicit semantic fields, and evidence or a typed evidence exception. An abstention requires a reason and forbids an invented predicate/object [ON-REPO].

Three assertion kinds answer different provenance questions:

- `direct`: explicit in the cited passage and without premise references;
- `interpreted`: requires normalization or contextual reading, still with evidence;
- `inferred`: derived from existing asserted premises through an acyclic `derived_from_assertion_ids` graph.

Evidence references bind a GraphLab-owned document and revision to canonical text SHA-256, `utf8-nfc-lf-v1`, half-open **Unicode code-point** spans, and optional exact quote/page/section/chunk metadata. This convention is intentionally specific to the extraction contract; it must not be assumed to match SCEP’s UTF-8 source ranges or UTF-16 canonical ranges without an explicit adapter conversion.

The contract also requires polarity, modality, attribution, temporal scope, jurisdiction, uncertainty, adjudication, and provenance. Unknown fields are rejected, semantic fields are not silently defaulted, qualifiers must cite assertion evidence, and deductible/limit typed values are constrained. These checks can establish contract and evidence-coordinate integrity; they cannot prove semantic support or real-world truth.

## The active insurance slice is proposed, not promoted

The active extraction contract pins `ontony-insurance-policy-coverage-endorsement` version `0.1.0`, digest `01b79cc383111508aaaf74e2f4bdf113a58ead872d9cdabebdc356a5ba18b19a`. The JSON inventory itself says `"status": "proposed_slice"` [ON-REPO]. “Active” means used by the current contract and tests, not approved as a comprehensive insurance ontology.

| Concept group | Concepts in the 14-concept inventory |
|---|---|
| Policy structure | `InsurancePolicy`, `Coverage`, `Endorsement`, `Exclusion`, `Condition` |
| Financial/legal terms | `Deductible`, `Limit`, `MonetaryAmount`, `EffectivePeriod`, `Jurisdiction` |
| Parties and property | `Insured`, `Policyholder`, `Insurer`, `InsuredProperty` |

The ten relations are `policy_has_coverage`, `policy_has_endorsement`, `endorsement_modifies_policy`, `coverage_has_exclusion`, `coverage_has_limit`, `coverage_has_deductible`, `coverage_has_condition`, `coverage_applies_to_insured_property`, `policy_has_insured`, and `policy_has_insurer`, all in the `ontony:` namespace. Their domain/range declarations are executable validation inputs. Some inventory concepts support qualifiers or future expansion rather than appearing as relation endpoints; presence in the inventory does not create an assertion.

Current non-goals include claims and FNOL, cross-document reasoning, full ontology authoring, automatic ontology mapping/equivalence, global entity resolution, and live GraphLab persistence. Peril scope fails closed because no peril concept exists in this slice. A claim document should therefore produce an explicit out-of-scope abstention, not a newly invented `Claim` class.

## Side-by-side engineering contract

| Concern | InsRel track | Document extraction track |
|---|---|---|
| Input | Two identified concepts with labels/definitions and context. | Exact document revision and canonical evidence. |
| Output | One of four pair labels or an unlabelled/review outcome. | Source-scoped asserted or abstained assertion records, qualifiers, and provenance. |
| Evidence | Source relation/reference, rationale, annotation and review status. | Canonical digest and exact span/quote, or a typed evidence exception. |
| Split unit | Primarily concept-disjoint; source/domain holdouts proposed. | Implemented synthetic fixtures split by source family to reduce template leakage. |
| Quality question | Is the ordered semantic label correct and generalizable? | Is the proposition correct, supported, qualified, and in ontology scope? |
| Identity authority | Concept IDs and pair IDs in the InsRel dataset. | Assertion IDs scoped to pinned semantic artifacts; GraphLab IDs remain separate. |
| Current boundary | Preparation and contracts, not InsRel-4K results. | Strict contracts and research pipeline, not a production extraction service. |

The synthetic extraction generator is deterministic and rights-safe, but its examples are not adjudicated gold. Its family-disjoint smoke-test split is too small for reliable model-quality conclusions. Teacher agreement is also not independent truth in either track [ON-REPO].

## Recorded result: contract validity is insufficient

The v0.4 semantic audit reports that all 24 chunks were contract-valid. Offline review classified only **2 of 8 assertions correct**, with 2 partial and 4 incorrect; 17 abstentions were reviewed separately. Human confirmation remained pending, and the report recommends against training on those outputs [ON-REPO].

**Recorded result:** these numbers describe the preserved Task 21 review, not an independently reproduced benchmark. They provide a useful negative control: a pipeline can satisfy every structural rule while choosing the wrong concept, relation, subject, or scope. Evaluation must therefore report contract validity, evidence-span validity, semantic correctness, coverage/abstention, and adjudication separately.

## Future work with explicit gates

**Design-only:** InsRel-4K targets approximately 4,000 labelled concept pairs with independently reviewed gold; it is a target, not an existing dataset or fixed quota. Its gates include rights-cleared source inventories, adjudicated labels, hard negatives, frozen concept-disjoint splits, baselines, and independently measured quality/resource trade-offs.

**Design-only:** ontology assembly would turn predicted typed relationships into a candidate graph, apply deterministic hierarchy/equivalence validation, and evaluate graph structure and logical consistency before exporting OWL/SKOS or another representation. No such validated assembly result is claimed at the baseline. Logical consistency would still not establish domain correctness, and pairwise classification would not demonstrate document extraction or full ontology authoring [ON-REPO].

## Worked example

For the pair `(InsurancePolicy, Endorsement)`, `other` is the defensible four-class answer unless evidence establishes hierarchy or contextual equivalence; “both appear in policy documents” is insufficient for `broader`.

For “Policy P includes Coverage C with a USD 500 deductible,” extraction may propose `policy_has_coverage(P,C)` and `coverage_has_deductible(C, money(500,USD))`, each with exact evidence and required fields; any conditions remain separately scoped qualifiers. Expected outcome: two document-scoped candidates, not an InsRel `narrower` label or canonical GraphLab merge.

## A selected next domain experiment: implicit-reference resolution

The two semantic tracks above remain distinct: InsRel classifies ordered concept pairs, while document extraction produces source-scoped, evidence-bearing assertions. The next selected domain experiment belongs to the extraction track; it does not create a third semantic task or change the insurance ontology.

[Ontony issue #184](https://github.com/synanton/ontony/issues/184) proposes an **Implicit Reference Resolution Benchmark** using synthetic genealogy narratives. Its research question is whether a compact ontology-guided SLM can resolve people referred to indirectly across multiple sentences and extract supported `hasParent` assertions while preserving ambiguity.

The ontology is intentionally limited to `Person` and `hasParent` (child → parent). Pronouns, nominal descriptions, unnamed people, candidate antecedents, and coreference clusters are handled by the language/task layer and benchmark annotations; they are not added as ontology predicates or classes. Marriage, siblinghood, parent subtypes, and temporal/name-history properties are explicitly deferred.

The recommended corpus is graph-first: generate deterministic synthetic family graphs as hidden truth, derive discourse scenarios, and render them into independently authored multi-sentence narratives. Keep canonical person IDs, graph edges, gold mention clusters, renderer variables, and labels out of model-visible inputs. Split by graph/scenario family before rendering, hold out a realization family, and qualify ambiguous/unknown examples through human review. A small independently authored challenge set can test whether the benchmark has become overfitted to its own renderer.

The first model arm is the unmodified local `Qwen/Qwen3-4B-Instruct-2507` at the pinned revision recorded in issue #184. Fine-tuning is conditional on baseline error analysis, reviewed data, and a separate authorization gate. This proposal is **design-only**: it does not claim that the generator, dataset, Qwen run, or benchmark results already exist.

Keep source-local coreference separate from global identity resolution. The model proposes mention links and parent assertions; deterministic validation checks evidence and contract integrity. A missing graph edge is not a negative claim, and a plausible family relationship must not be inferred merely because it would make a complete tree.

## Practical verification and review

At the pinned Ontony checkout, a reviewer can run:

```bash
python3 -m pytest -q tests/test_extraction_contract.py tests/test_dataset_validation.py tests/test_jsonl_contract.py
```

**Expected outcome:** all selected tests pass on a clean checkout. **Execution status:** not run for this chapter; evidence is *Reviewed against implementation version*. Passing tests would validate executable contract behavior, not extraction quality or gold status.

Then review one artifact from each track:

1. Confirm InsRel schema version, ordered pair direction, source/review metadata, non-gold teacher status, and concept-disjoint split.
2. Confirm extraction ontology/contract digests, domain/range, required qualifiers, evidence revision/digest/span, and assertion kind/status.
3. Reconcile every rejection and abstention; do not delete them before computing coverage.
4. Require human-adjudicated evaluation data before reporting semantic quality. Expected outcome: no pair labels, extraction assertions, or metrics migrate between tracks.

## Common mistakes and trade-offs

- **Using extraction triples as hierarchy labels:** convenient data reuse, but semantic category error.
- **Treating `other` as `related` or `disjoint`:** enlarges the label meaning without an annotation contract.
- **Growing the slice during extraction:** increases coverage while invalidating pins and comparability; version a new slice instead.
- **Random splits:** maximize sample counts but leak concepts or template families. Stricter splits reduce apparent performance while improving generalization evidence.
- **Maximizing assertion yield:** fewer abstentions can look productive while increasing unsupported claims. Report accepted quality and coverage together.

## Exercises with expected outcomes

1. Classify `(PropertyInsurancePolicy, InsurancePolicy)` under InsRel. **Expected:** `narrower`, given definitions establishing that specialization; reverse the pair to obtain `broader`.
2. Map “the policy excludes flood” directly to `broader(Coverage,Exclusion)`. **Expected:** reject the mapping; extraction needs a document-scoped subject, `coverage_has_exclusion`, evidence, and qualifiers.
3. Encounter a claim/FNOL paragraph. **Expected:** `abstained` with `out_of_scope`; no new claim concept or InsRel training pair is created automatically.
4. Change a relation definition in slice 0.1.0. **Expected:** create/version new ontology and contract pins and re-evaluate affected artifacts; do not mutate historical digests silently.

## Summary

InsRel classifies ordered concept pairs; document extraction produces evidence-bearing, source-scoped assertions. Their schemas, evidence, splits, metrics, and promotion gates are intentionally different. The current extraction work pins a proposed 14-concept/10-relation slice, whose strict validation does not make it complete or its outputs true. InsRel-4K and OWL/SKOS assembly remain future research, while the v0.4 audit demonstrates why semantic review must remain independent of contract validity.

## References

- **[ON-REPO]** Ontony, commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: `ontony/schema.py`; `docs/research/INSURANCE_ONTOLOGY_BENCHMARK.md`; `docs/contracts/insurance-ontology-slice-0.1.0.json`; `docs/architecture/EXTRACTION_ASSERTION_CONTRACT.md`, `ONTOLOGY_CONTRACT.md`, `SYNTHETIC_INSURANCE_DATASET.md`, `GRAPH_LAB_ADAPTER.md`, and `OVERVIEW.md`; `docs/experiments/TASK21_V04_SEMANTIC_AUDIT.md`; tests named in the verification section.
- **[GL-REPO]** GraphLab, commit `eb298dc14454e67392193dc59b0a81c5170beeb4`, `docs/research/cross-project-readiness-plan.md` and `docs/architecture/ontony-adapter-integration.md`, for the independent-track rule and offline adapter boundary.
