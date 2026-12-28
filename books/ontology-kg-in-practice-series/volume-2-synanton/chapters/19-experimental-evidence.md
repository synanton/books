# What the Experiments Actually Demonstrate

## Learning objectives

After this chapter, you should be able to:

- interpret Ontony v0.4, table extraction, and historical QLoRA results without upgrading their claims;
- explain why GraphLab E1, DP3, and VS2 do not establish retrieval or profile superiority;
- distinguish a recorded result from a current reproduction; and
- design the next experiment around unresolved evidence rather than another broad benchmark.

**Prerequisites:** Chapters 4–12 and the shared evidence-status definitions. All numerical results below are read from preserved reports; **no experiment was rerun for this chapter**.

## An evidence ledger, not a leaderboard

The repository baselines are GraphLab `eb298dc14454e67392193dc59b0a81c5170beeb4` and Ontony `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`. A report at one of these revisions is a **recorded result**, not proof that today’s checkout, dependencies, private artifacts, model provider, and hardware reproduce it. Source and tests can establish that a harness exists while its semantic output remains wrong or unreviewed.

The central analytical rule is to keep five questions separate:

1. Was the output contract-valid?
2. Was the evidence located and structurally complete?
3. Was the proposed meaning correct?
4. Were identity and ontology interpretation correct?
5. Did the complete system improve the target task under controlled comparison?

A positive answer at one layer cannot substitute for the others.

## Ontony v0.4: excellent parsing, weak assertions

The v0.4 teacher run is preserved on sibling commit `324b33052cfb2e1436c849fb9563608d6fefdc64`; the semantic audit is on the current baseline. The commits share a parent, so the teacher-run material must not be assumed to exist in the audit checkout. The run used OpenRouter `anthropic/claude-sonnet-5.5`, processed 24 authorized development chunks, used no holdout chunks, and produced 25 records. Its manifest digest begins `701c357c` [ON-REPO].

| Recorded v0.4 result | Count | Defensible interpretation |
|---|---:|---|
| Authorized/processed chunks | 24/24 | Full execution coverage for this small development pilot |
| Contract-valid chunks | 24/24 | The JSONL representation and validator accepted every chunk |
| Failed chunks | 0 | No chunk-level execution/validation failure was recorded |
| Assertion records | 8 | Eight candidates required semantic review |
| Correct / partial / incorrect assertions | 2 / 2 / 4 | Only one quarter were judged correct by the agent audit |
| Abstention records | 17 | High abstention requires its own error analysis |
| Correct / ontology-limit / false / unresolved abstentions | 8 / 7 / 1 / 1 | Abstention reflects both caution and missing ontology coverage |

The audit classified all 24 chunks offline without new inference. It judged **2/8 assertions correct**, with two partial and four incorrect; **human confirmation remains pending**. Errors include treating HIP-WI as `Coverage` rather than an endorsement, interpreting a definition as modification, and mapping exclusions or eligibility to unsupported subject/relation combinations. One false abstention omitted an exact WFRP coverage statement. Seven abstentions exposed crop-ontology limitations rather than missing source evidence [ON-REPO].

Thus “100% contract-valid” means exactly that. It does not mean 100% extraction accuracy, evidence adequacy, or training readiness. The audit explicitly recommends against training on these outputs. The next gate is human-confirmed adjudication and a compact verified candidate set, not automatic gold promotion.

Do not confuse this later teacher run with Task 20’s earlier offline v0.4 contract experiment, which made no teacher calls and therefore measured no v0.4 semantic quality. That distinction is a useful example of why run IDs and report scope matter [ON-REPO].

## Table evidence: fail-closed acceptance with 8.8% coverage

The header-reconstruction report covers seven crop-insurance documents, preserving five train and two holdout partitions. Across 178 tables and 11,355 cells, extraction version `0.1.2` records:

| Metric | Recorded value |
|---|---:|
| Numeric cells | 1,228 |
| Accepted numeric evidence from data rows | **108** |
| Rejected numeric cells from data rows | 1,119 |
| Numeric cell in a caption row | 1 |
| Exact resolved offsets / normalized exact spans | 10,763 / 304 |
| Unresolved offsets rejected | 288 |
| Captioned tables / header rows | 92 / 207 |
| Unit rows detected / continuation candidates | 0 / 2 |

The categories reconcile exactly: **108 + 1,119 + 1 = 1,228**. Acceptance requires a data row, row label, non-empty header path, and exact canonical span. The accepted 108 cells therefore have stronger structural evidence, but represent only **108/1,228 ≈ 8.8%** of numeric cells [ON-REPO].

This is successful fail-closed behavior for a narrow accepted set, not successful table understanding at corpus scale. Zero detected unit rows, only two continuation *candidates*, and unevaluated ontology compatibility block teacher use. Also, 10,763 exact offsets concern all cells, not a claim that 10,763 numeric facts were accepted. “Accepted,” “parsed,” and “semantically usable” must remain distinct columns in future reports.

## Historical QLoRA: pipeline completion without quality improvement

Task 14 was one controlled smoke experiment: seven training records, three validation/test records, one GPU, and one seed on a ten-record synthetic corpus. Baseline and QLoRA used different images by design; model, dataset, split, adapter, and run artifacts were pinned [ON-REPO].

| Metric | Baseline | Fine-tuned | Interpretation |
|---|---:|---:|---|
| Contract-valid rate | 2/3 | 1/3 | Regression |
| Exact assertion F1 | 0.0 | 0.0 | No exact assertion improvement |
| Evidence F1 | 0.0 | 0.5 | One valid abstention with matching evidence |
| Mean latency | 7,423.9 ms | 28,236.1 ms | Substantially slower in this run |
| Output tokens | 333 | 1,057 | More verbose, including malformed continuations |

Training loss fell from 1.043 to 0.279 and the adapter was saved and evaluated, but two outputs degenerated into repeated keys and unterminated strings. The preserved report supports pipeline mechanics and a format/target-learning diagnosis, not domain performance or a general property of QLoRA.

The broader Ghanem and Cruz study reports fine-tuning benefits on WebNLG-style text-to-graph construction but also degraded cross-domain generalization. Its main prompts omit a support ontology, so it does not measure Ontony’s ontology-interpretation task and cannot override Ontony’s negative pilot [RES-GHANEM-2025]. Different datasets, objectives, models, and evaluation procedures prohibit a direct numerical comparison.

Finally, the current v3 `deployments/homelab/training/run_qlora.py` references `build_baseline_prompt` without defining or importing it. This unverified `NameError` path makes the current runner unsuitable as a working tutorial. Task 14 remains a historical recorded run, **not a current reproduction** [ON-REPO].

## Qwen: an ontology-constrained candidate-match vertical slice

This development experiment tests a narrower question than general document extraction: can a small, locally served instruction model classify a supplied policy–coverage candidate as positive, explicitly negative, or unknown while returning evidence that is self-contained and tied to both candidate surfaces?

The experiment uses the graph-first candidate-match contract. The model receives the source chunk and candidate surfaces; it does not receive hidden graph truth, evaluation labels, or expected decisions. Its output is a proposal, not a graph write. A deterministic adapter validates the response and rejects malformed or contradictory drafts. Prompt changes are not allowed to weaken that adapter.

### Prompt progression

The three development examples cover one positive, one explicit negative, and one unknown outcome. Prompt iterations improved output-contract compliance:

| Prompt | Positive | Negative | Unknown | Development interpretation |
|---|---|---|---|---|
| v0.1 | Valid | Invalid | Invalid | Negative evidence omitted candidate identity; unknown mixed abstention with asserted fields |
| v0.6 | Valid | Invalid | Invalid | Candidate-grounded evidence still incomplete |
| v0.7 | Valid | Valid | Invalid | Negative path aligned; unknown remained invalid |
| **v0.8.0** | **Valid** | **Valid** | **Valid** | All three outputs passed the unchanged strict adapter |

**v0.8.0 achieved 3/3 valid outcomes with zero silent repairs.** This is a development smoke result on three examples, not an estimate of reliability, semantic accuracy, or generalization. Contract validity and semantic correctness remain separate measurements.

The v0.8 prompt makes evidence requirements explicit:

- Evidence must name both candidate surfaces and be an exact contiguous substring of the source chunk.
- Positive evidence must support the specific candidate association, not an unrelated positive statement.
- Negative evidence must include both candidates and explicit exclusion wording; a generic status line is insufficient.
- Unknown evidence must name both candidates and state uncertainty, while the output abstains without asserted relationship fields.
- Labelled schedules and certificates require the complete block from policy identity through disposition; FAQ evidence includes both question and answer lines.
- Original line breaks are preserved. For short chunks, copying the complete chunk is preferred over extracting a detached status line.

For EX-SC-0002-negative, Qwen's v0.8 response was accepted as a valid negative. Its evidence span covered the policy, coverage, and explicit "not included" disposition. The raw response is not reproduced here because the preserved run artifact, rather than a paraphrase, is the authoritative record.

### Pinned development runtime

| Setting | Recorded value |
|---|---|
| Model | Qwen/Qwen3-4B-Instruct-2507 |
| Model revision | cdbee75f17c01a7cc42f958dc650907174af0554 |
| Tokenizer | Same repository and revision |
| Precision | bf16; no quantization |
| Serving runtime | vLLM 0.29.0 |
| Served model name | qwen3-extraction |
| Context window | 8192 tokens |
| Maximum output | 512 tokens |
| GPU deployment after smoke | replicas=0 |

The model and tokenizer revision were verified against the Hugging Face cache tree. This records the identity used by the development run; it should not be generalized into a claim that every deployment manifest independently enforces the same immutable revision.

The v0.8 implementation record is preserved in Ontony PR #176; the development-robustness and serialization-fixture record is commit `062237c` with **433 tests**. The preserved invalid generations from v0.1, v0.6, and v0.7 remain regression evidence. Raw model response, parsed result, adapter decision, and rejection reason are stored as distinct artifacts; this separation makes it possible to diagnose generation behavior without hiding it behind parser or validator transformations.

### Development robustness v1

The three-example smoke was followed by a separate development robustness run using the same frozen v0.8.0 prompt, adapter, model revision and decoding policy. Nine development documents covering all four development templates and all three outcomes were run three times each: 27 calls at temperature 0.0. No evaluation inputs or labels were used.

| Robustness measure | Recorded result |
|---|---:|
| Development examples | 9 |
| Repeats per example | 3 |
| Total calls | 27 |
| Adapter-valid outputs | 24 / 27 (88.9%) |
| Invalid outputs | 3 / 27 |
| Semantically correct among valid outputs | 24 / 24 (100%) |
| Positive valid / correct | 12 / 12 |
| Negative valid / correct | 9 / 12 |
| Unknown valid / correct | 3 / 3 |
| Mean latency | 2.872 s |
| Total prompt tokens | 37,830 |
| Total completion tokens | 3,603 |

All three invalid outputs came from the same FAQ-negative example and repeated across all three runs. The model produced the correct candidate-grounded exclusion, but inserted literal line breaks inside a JSON string; the strict parser rejected the output as malformed JSON. This is a **serialization/contract-compliance failure**, not a semantic decision failure. The invalid generations were retained as regression fixtures and were not repaired or silently accepted.

Every example produced one stable decision across its three repeats. The FAQ-negative serialization failure was itself stable. These results support repeatable feasibility on the accepted development outputs; they do not establish representativeness, independence, reliability, or cross-model superiority. Contract validity, semantic correctness and serialization failures are reported as separate metrics.

### What the result does and does not establish

The result supports a limited feasibility claim: with a carefully specified ontology-constrained task contract and candidate-grounded evidence instructions, Qwen 3-4B produced valid positive, negative, and unknown drafts for this three-example development slice. The strict adapter did not need to be relaxed.

It does **not** establish:

- semantic correctness across a representative corpus;
- stability across repeated runs or decoding settings;
- transfer to unseen document structures, domains, or candidate combinations;
- superiority to a larger model, another SLM, or a non-LLM baseline; or
- independent evaluation performance.

No evaluation labels were used or released, no hosted provider was called, no fine-tuning was performed, and no independent evaluation was run. The GPU deployment was returned to zero replicas after each smoke. The robustness run repeated the frozen prompt on structurally different development documents; the independent evaluation corpus remains a separate, sealed experiment. Contract validity, evidence sufficiency and semantic correctness must remain separate measurements.

This is an important distinction for ontology-driven SLM work: the prompt expresses the task contract in model-readable form, but the ontology and deterministic adapter remain the authority for permitted concepts, relations, evidence shape, and acceptance. A prompt is neither an ontology nor a substitute for validation.

## GraphLab: useful harnesses, bounded conclusions

### E1 — representation comparison

Stage 1 runs four adapters over two controlled Acme documents and ten reviewed questions. Document graphs and deterministic one-hop units achieve perfect recorded evidence and answer metrics, while fixed text chunks have zero exact-span F1 because chunks are larger than sentence-level gold spans. These results validate metric plumbing; they do not establish graph superiority [GL-REPO].

The corpus is tiny and regular, gold spans align with extracted assertions, and the graph-unit arm is not H0 tokenization. Text chunks do not construct bindings, paths, or conflicts. Timings are environment-specific, storage boundaries differ, and no embeddings or production index were evaluated. Stage 2 is deferred because upstream extraction cannot support reviewer-verified heterogeneous cases: the audit records zero verified cases in each of three domains and only 0/5, 1/5, and 1/5 defensible diagnostic samples. That small sample is not a corpus-precision estimate. No heterogeneous four-arm retrieval comparison was run [GL-REPO].

### DP3 — profile-aware extraction

The live development run made 6/6 successful model calls over six synthetic development cases, with 16 accepted propositions and held-out cases excluded. Provisional adjudication labels 16/16 core propositions semantically correct and evidence-supported, but only 15/16 completely correct; independent human labels remain pending. A second-pass agent review had imperfect blinding and is not independent confirmation [GL-REPO].

Scoring went through preserved corrections for surface normalization and evidence-first pairing. The run also began from a dirty working tree and needed a provenance correction. Automatic and provisional human labels disagree over unresolved mappings and bare formal “is” relations. Consequently, DP3 supports a repaired prompt/contract path and a review protocol—not profile superiority, held-out performance, or readiness for E1 Stage 2.

### VS2 — real documents and maintenance

The VS2 query run uses four selected pages, two adjacent pages from the same narrative book. It records 34 accepted assertions/evidence occurrences and 44 rejected propositions, but the report explicitly withholds any claim of semantic reliability. Cross-source composition initially depends on an unresolved surface key; controlled identity experiments reject composition without explicit identity evidence, and every identity adjudication remains `pending` [GL-REPO].

The re-extraction experiment applies a deterministic textual edit to a real page; it is **not a different published edition**. Its diff records 2 added, 4 removed, 1 changed, and 1 unchanged assertion. Some additions/removals arise from extraction variability rather than the edit, so this is not a pure causal diff. One dependent query becomes stale and is recomposed without model calls while unrelated queries remain current. The three-source baseline and one-source re-extraction costs are not a controlled performance comparison, and identity/answer adjudication remains pending [GL-REPO].

## What a credible next evaluation must change

The next experiments should be smaller in claim and stronger in control:

- obtain independent human decisions before promoting v0.4, DP3, or identity outputs;
- report evidence, core semantics, qualifiers, ontology mapping, and identity separately with denominators;
- improve table header/unit reconstruction before adding teacher supervision;
- freeze family-disjoint, rights-cleared evaluation sets and preserve held-out data;
- keep run code, dependency images, source state, prompts, models, and scoring versions immutable;
- compare representations only after upstream extraction is adequate, using hard negatives and exact evidence qrels; and
- compare maintenance cost against a genuinely equivalent full-rebuild baseline.

A negative or deferred result can still be valuable: it identifies the blocking layer and prevents an invalid downstream metric from looking precise.

## Research boundary and cross-volume ownership

This chapter is Volume II's evidence ledger: what the preserved records demonstrate, what they do not, and what a credible next evaluation must change. It intentionally does not duplicate model-adaptation mechanics:

- **Volume IV** owns the field-guide migration, graph-first corpus method, frozen Qwen3-4B QLoRA case study ([Chapter 14](../../volume-4-domain-adaptive-intelligence/chapters/14-evaluation-and-error-analysis.md)), model-selection/evaluation/registry/routing lifecycle, and recorded-result limitations. Volume II keeps the application-level evidence ledger and links to those pinned results rather than restating them as generic performance claims. Note that the development candidate-match run summarized above (Qwen v0.8.0, no QLoRA adapter) and the frozen v0.1 QLoRA case study in Volume IV are distinct versioned experiments; neither result transfers to the other.
- [**LLMs as a Rail Yard — Explained Visually**](../../../companions/llm-explained-visually/book.md) owns model-internals background (tokenization, architecture, optimization, fine-tuning, distillation, evaluation mechanics); this series references that companion rather than teaching the same material in multiple volumes.
- **[Volume III](../../volume-3-enterprise-context-ecosystem/index.md)** owns enterprise context products, organization-level authorization, and governed agent actions; this volume keeps the evidence/application boundary those actions must cite.
- **Ontony** remains authoritative for the full research sequence, experiment reports, frozen artifacts, manifests, and scripts; out-of-scope product strategy and roadmap material is not published as architecture here. Volume II consolidates the neutral insurance application/evidence boundary (Chapter 22) and preserves the recorded baseline.

The insurance task portfolio and product-oriented evaluation measures are consolidated in Chapter 22 §10; model-specific evaluation metrics and release gates remain Volume IV Chapters 14–16. Any future joint claim must cite both the application evidence and the model/data lineage at pinned revisions.

## Common mistakes and trade-offs

| Mistake | Better reading |
|---|---|
| “24/24 valid, so extraction is solved” | 2/8 assertions were judged correct; human confirmation is pending |
| “108 accepted cells means table coverage is good” | Accepted evidence is narrow; coverage is 8.8% and unit detection failed |
| “Loss decreased, so fine-tuning worked” | Contract validity regressed and exact assertion F1 stayed zero |
| “Perfect E1 scores prove graphs win” | Tiny aligned corpus validates the harness, not general superiority |
| “24/27 valid means the model is reliable” | Three serialization failures were reproducible; nine development examples are not an evaluation set |
| “A later agent agreed with adjudication” | Imperfectly blinded agent agreement is not independent human review |
| “Selective recomputation was cheaper” | Costs were measured, but the compared workloads were not equivalent |

The trade-off is speed of iteration versus strength of evidence. Running more models is easy; establishing labels, controls, and comparable workloads is slower but determines whether the numbers mean anything.

## Exercises and expected outcomes

1. **Build a claim ledger for v0.4.** Assign each number to execution, contract, semantic, abstention, or human-review status.  
   **Expected outcome:** 24/24 appears only under execution/contract; 2/8 under provisional semantic audit; training readiness remains blocked.

2. **Reconcile the table counts.**  
   **Expected outcome:** 108 accepted + 1,119 rejected data-row cells + 1 caption cell = 1,228; accepted coverage rounds to 8.8%, with no teacher-readiness inference.

3. **Rewrite three overclaims.** Use “QLoRA works,” “graphs outperform chunks,” and “VS2 proves incremental savings.”  
   **Expected outcome:** replacements name the historical pipeline result, E1’s controlled harness, and VS2’s non-equivalent maintenance workloads respectively.

4. **Specify the next gate, not the next run.** Choose one experiment and list its missing labels, controls, and immutable artifacts.  
   **Expected outcome:** an executable gate with a stop condition and no requirement to fabricate new measurements.

## Summary

The recorded evidence is most useful when read narrowly. The recorded Ontony v0.4 run achieved 24/24 contract-valid chunks without demonstrating semantic quality. Table extraction accepts a small, well-grounded subset while rejecting most numeric cells. Historical QLoRA completed a pipeline without extraction improvement, and the current runner has a blocking unresolved-name path. The later Qwen v0.8.0 development slice achieved 3/3 contract-valid candidate-match outcomes with zero silent repairs, and a follow-on 9-example × 3-repeat development run produced 24/27 contract-valid outputs with 24/24 semantic correctness among accepted outputs. That run also exposed a reproducible FAQ-negative JSON serialization failure. These are development results, not an independent evaluation or reliability estimate. GraphLab demonstrates comparison, composition, and maintenance mechanisms, but E1, DP3, and VS2 retain corpus, adjudication, provenance, identity, and control limitations. None of these reports has been independently reproduced for this chapter.

## Appendix A — Rendered Qwen prompt v0.8.0

The following is the rendered development prompt for EX-SC-0002-negative. It is preserved as an experimental artifact, not offered as a universal prompt template. The candidate and source chunk are synthetic.

~~~~text
You are an ontology-constrained information extraction model.

TASK:
Decide whether the supplied policy-coverage candidate is positive, explicitly negative,
or unknown using only the source chunk. Return exactly one JSON object with one assertion draft.

OUTPUT SCHEMA:
{"assertions":[{
  "status": "asserted" or "abstained",
  "subject_concept_id": "ontony:InsurancePolicy",
  "subject_surface": "candidate policy surface",
  "subject_label": "candidate policy label",
  "predicate": "ontony:policy_has_coverage" or null,
  "object_concept_id": "ontony:Coverage" or null,
  "object_surface": "candidate coverage surface",
  "object_label": "candidate coverage label",
  "polarity": "positive" or "negative" or "unknown",
  "modality": "actual" or "unknown",
  "evidence_quote": "exact contiguous substring of the source chunk",
  "attribution_type": "policy" or "unknown",
  "abstention_reason": null or "insufficient_evidence"
}]}

ALLOWED CONCEPTS:
- ontony:Condition
- ontony:Coverage
- ontony:Deductible
- ontony:EffectivePeriod
- ontony:Endorsement
- ontony:Exclusion
- ontony:InsurancePolicy
- ontony:Insured
- ontony:InsuredProperty
- ontony:Insurer
- ontony:Jurisdiction
- ontony:Limit
- ontony:MonetaryAmount
- ontony:Policyholder

ALLOWED RELATIONS:
- ontony:coverage_applies_to_insured_property (ontony:Coverage -> ontony:InsuredProperty)
- ontony:coverage_has_condition (ontony:Coverage -> ontony:Condition)
- ontony:coverage_has_deductible (ontony:Coverage -> ontony:Deductible)
- ontony:coverage_has_exclusion (ontony:Coverage -> ontony:Exclusion)
- ontony:coverage_has_limit (ontony:Coverage -> ontony:Limit)
- ontony:endorsement_modifies_policy (ontony:Endorsement -> ontony:InsurancePolicy)
- ontony:policy_has_coverage (ontony:InsurancePolicy -> ontony:Coverage)
- ontony:policy_has_endorsement (ontony:InsurancePolicy -> ontony:Endorsement)
- ontony:policy_has_insured (ontony:InsurancePolicy -> ontony:Insured)
- ontony:policy_has_insurer (ontony:InsurancePolicy -> ontony:Insurer)

RULES:
- Positive means the chunk explicitly supports the candidate association.
- For a positive decision, evidence_quote must identify both the candidate policy and the
  candidate coverage; an unrelated positive statement elsewhere in the chunk is insufficient.
- Negative means the chunk explicitly excludes the candidate association, with exclusion
  wording such as "does not include" or "not included".
- For a negative decision, evidence_quote must contain the candidate policy, the candidate
  coverage and the explicit exclusion wording. Never quote only a generic status line such
  as "Status: not included".
- Unknown means the chunk does not resolve the candidate association. Return status
  "abstained", polarity "unknown", modality "unknown", attribution_type "unknown",
  abstention_reason "insufficient_evidence", predicate null, object_concept_id null,
  object_surface null and object_label null. Do not include any asserted relationship fields.
- For unknown, evidence_quote must identify the candidate policy and coverage and state the
  uncertainty; a generic statement that does not name them is insufficient.
- A missing relationship is never negative.
- evidence_quote must be an exact contiguous substring of the source chunk.
- Evidence must be self-contained. If the supporting line omits the candidate policy or
  coverage, expand the contiguous quote to include adjacent line(s) that name them.
- For labelled schedule or certificate text, include all lines from the policy name through
  the disposition.
- For FAQ text, include the question line and the answer line.
- Never return only a bare status line such as "Status: not included" or
  "Coverage status: included".
- The SOURCE CHUNK in this task is short. Prefer copying the complete SOURCE CHUNK
  verbatim as evidence_quote. Do not shorten it to a status line or an answer line.
- Preserve original line breaks exactly, including the line break between an FAQ question
  and its answer. Do not concatenate lines.
- If you use a shorter quote, it must still contain BOTH candidate strings verbatim.
- Do not invent facts, concepts, predicates, policy IDs, coverage IDs or evidence.
- Return JSON only. Do not return Markdown or explanations.

EXAMPLES:
Negative WRONG evidence_quote: "Status: not included" (does not name the candidates).
Negative RIGHT evidence_quote:
"Policy: Policy A
Coverage: coverage C
Status: not included"
Negative full JSON:
{"assertions":[{"status":"asserted","subject_concept_id":"ontony:InsurancePolicy","subject_surface":"Policy A","subject_label":"Policy A","predicate":"ontony:policy_has_coverage","object_concept_id":"ontony:Coverage","object_surface":"coverage C","object_label":"coverage C","polarity":"negative","modality":"actual","evidence_quote":"Policy: Policy A
Coverage: coverage C
Status: not included","attribution_type":"policy","abstention_reason":null}]}

Unknown WRONG evidence_quote: "The excerpt does not state whether coverage C is included." (omits the policy).
Unknown RIGHT evidence_quote:
"Q: Does Policy A include coverage C?
A: The excerpt does not state whether coverage C is included."
Unknown full JSON:
{"assertions":[{"status":"abstained","subject_concept_id":"ontony:InsurancePolicy","subject_surface":"Policy A","subject_label":"Policy A","predicate":null,"object_concept_id":null,"object_surface":null,"object_label":null,"polarity":"unknown","modality":"unknown","evidence_quote":"Q: Does Policy A include coverage C?
A: The excerpt does not state whether coverage C is included.","attribution_type":"unknown","abstention_reason":"insufficient_evidence"}]}

CANDIDATE:
Policy: Dwelling policy HOME-0002-A
Coverage: contents coverage

SOURCE CHUNK:
Policy: Dwelling policy HOME-0002-A
Coverage: contents coverage
Status: not included
Insured property: insured property 0002
~~~~

**Serialization note:** the rendered examples above display multi-line evidence values with literal line breaks inside quoted JSON strings. A strict JSON string must represent those line breaks with the JSON escape sequence consisting of a backslash followed by the letter n. The prompt rendering is reproduced as supplied so readers can inspect the actual instructional text; implementations should verify the raw prompt bytes and keep JSON-valid output examples in their regression fixtures. The model's accepted output is not replaced here with a reconstructed or normalized response.

## Next selected experiment: implicit-reference resolution

The insurance-domain Qwen PoC established a graph-first synthetic workflow and a local Qwen training/evaluation path, but it did not test indirect entity references distributed across sentences. The next selected Ontony domain experiment is therefore a focused **Implicit Reference Resolution Benchmark** in synthetic genealogy narratives ([issue #184](https://github.com/synanton/ontony/issues/184)).

The research question is narrower than “can a model build a family tree?”: can it resolve a mention such as “she”, “her daughter”, “the couple”, or “their first child” to the right person within one narrative, then extract only the `hasParent` edges supported by that narrative? Ambiguous antecedents, unnamed intermediate people, and omitted context are first-class test cases. The benchmark must reward a justified unresolved outcome over a false merge or invented parent edge.

The proposed ontology has only `Person` and `hasParent` (child → parent). Mention spans, coreference clusters, antecedent candidates, and resolution statuses are task annotations, not ontology expansion. The experiment is not global cross-document identity reconciliation, and it does not add marriage, sibling, or parent-subtype predicates.

The dataset should be graph-first. Generate deterministic family graphs, derive discourse scenarios, and render original multi-sentence narratives through independent realization families. Use graph facts and renderer provenance to create hidden gold mention links, parent edges, and evidence spans. The model must not see the graph, canonical IDs, gold links, renderer variables, or target labels. Split by graph/scenario family before rendering, hold out a separately authored realization family, audit exact and near-duplicate leakage, and human-review all ambiguous/unknown challenge cases.

The first comparison should use the unmodified local `Qwen/Qwen3-4B-Instruct-2507` at the pinned revision specified in issue #184. Do not assume the insurance LoRA adapter transfers to genealogy. Run a base-model baseline first; consider QLoRA only if the error analysis and reviewed dataset justify it and a separate authorization is granted.

### Evidence boundary

This is a **planned experiment**, not an implemented benchmark or recorded model result. Synthetic performance will establish only controlled feasibility under the generated scenarios. Natural genealogical records, real personal data, other languages, and transfer to other domains remain untested. Keep the insurance v0.1 corpus, checkpoint, and one-time evaluation immutable.

## References

- **[ON-REPO]** Ontony baseline `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: [`TASK21_V04_SEMANTIC_AUDIT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK21_V04_SEMANTIC_AUDIT.md), [`TASK20_V04_OFFLINE_EXPERIMENT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK20_V04_OFFLINE_EXPERIMENT.md), [`TASK77_TABLE_HEADER_RECONSTRUCTION.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK77_TABLE_HEADER_RECONSTRUCTION.md), [`TASK14_QLORA_PILOT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK14_QLORA_PILOT.md), and [`run_qlora.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/deployments/homelab/training/run_qlora.py). Teacher-run report: [`TEACHER_PILOT_RUN_V04.md` at sibling commit `324b330`](https://github.com/synanton/ontony/blob/324b33052cfb2e1436c849fb9563608d6fefdc64/docs/experiments/TEACHER_PILOT_RUN_V04.md).
- **[GL-REPO]** GraphLab, pinned commit `eb298dc14454e67392193dc59b0a81c5170beeb4`: [`e1-representation-comparison.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/e1-representation-comparison.md), [`e1-stage2-shortfall.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/e1-stage2-shortfall.md), [`dp3-live-run-2.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/dp3-live-run-2.md), [`dp3-independent-review.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/dp3-independent-review.md), [`vs2-query-maintenance.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/vs2-query-maintenance.md), [`vs2-identity-reasoning.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/vs2-identity-reasoning.md), and [`vs2-real-reextraction.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/vs2-real-reextraction.md).
- **Qwen development record:** Ontony [PR #176](https://github.com/synanton/ontony/pull/176), commits `80e5225` and `062237c`, record the v0.8.0 prompt alignment, pinned Qwen runtime, preserved invalid generations, development robustness run, serialization-failure fixtures, and 433-test CI result. The development result is not an independent evaluation.
- **[RES-GHANEM-2025]** Hussam Ghanem and Christophe Cruz, “Fine-tuning or prompting on LLMs: evaluating knowledge graph construction task,” *Frontiers in Big Data* (2025), DOI [`10.3389/fdata.2025.1505877`](https://doi.org/10.3389/fdata.2025.1505877). Read from the supplied reader edition `synanton/evaluating-kg-construction.epub`, `ch004.xhtml`–`ch006.xhtml`; primary research for its own task, not for ontology interpretation or Ontony reproduction.
