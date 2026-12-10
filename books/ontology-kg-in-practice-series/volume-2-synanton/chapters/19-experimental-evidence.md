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

## Common mistakes and trade-offs

| Mistake | Better reading |
|---|---|
| “24/24 valid, so extraction is solved” | 2/8 assertions were judged correct; human confirmation is pending |
| “108 accepted cells means table coverage is good” | Accepted evidence is narrow; coverage is 8.8% and unit detection failed |
| “Loss decreased, so fine-tuning worked” | Contract validity regressed and exact assertion F1 stayed zero |
| “Perfect E1 scores prove graphs win” | Tiny aligned corpus validates the harness, not general superiority |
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

The recorded evidence is most useful when read narrowly. The recorded Ontony v0.4 run achieved 24/24 contract-valid chunks without demonstrating semantic quality. Table extraction accepts a small, well-grounded subset while rejecting most numeric cells. Historical QLoRA completed a pipeline without extraction improvement, and the current runner has a blocking unresolved-name path. GraphLab demonstrates comparison, composition, and maintenance mechanisms, but E1, DP3, and VS2 retain corpus, adjudication, provenance, identity, and control limitations. None of these reports has been reproduced here.

## References

- **[ON-REPO]** Ontony baseline `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: [`TASK21_V04_SEMANTIC_AUDIT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK21_V04_SEMANTIC_AUDIT.md), [`TASK20_V04_OFFLINE_EXPERIMENT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK20_V04_OFFLINE_EXPERIMENT.md), [`TASK77_TABLE_HEADER_RECONSTRUCTION.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK77_TABLE_HEADER_RECONSTRUCTION.md), [`TASK14_QLORA_PILOT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK14_QLORA_PILOT.md), and [`run_qlora.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/deployments/homelab/training/run_qlora.py). Teacher-run report: [`TEACHER_PILOT_RUN_V04.md` at sibling commit `324b330`](https://github.com/synanton/ontony/blob/324b33052cfb2e1436c849fb9563608d6fefdc64/docs/experiments/TEACHER_PILOT_RUN_V04.md).
- **[GL-REPO]** GraphLab, pinned commit `eb298dc14454e67392193dc59b0a81c5170beeb4`: [`e1-representation-comparison.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/e1-representation-comparison.md), [`e1-stage2-shortfall.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/e1-stage2-shortfall.md), [`dp3-live-run-2.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/dp3-live-run-2.md), [`dp3-independent-review.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/dp3-independent-review.md), [`vs2-query-maintenance.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/vs2-query-maintenance.md), [`vs2-identity-reasoning.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/vs2-identity-reasoning.md), and [`vs2-real-reextraction.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/research/vs2-real-reextraction.md).
- **[RES-GHANEM-2025]** Hussam Ghanem and Christophe Cruz, “Fine-tuning or prompting on LLMs: evaluating knowledge graph construction task,” *Frontiers in Big Data* (2025), DOI [`10.3389/fdata.2025.1505877`](https://doi.org/10.3389/fdata.2025.1505877). Read from the supplied reader edition `synanton/evaluating-kg-construction.epub`, `ch004.xhtml`–`ch006.xhtml`; primary research for its own task, not for ontology interpretation or Ontony reproduction.
