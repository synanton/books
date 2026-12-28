# Prompting, Fine-Tuning, and Generalization

## Learning objectives and prerequisites

By the end of this chapter, you should be able to:

- describe the conditions actually compared by Ghanem and Cruz;
- distinguish zero-shot, few-shot, fine-tuned, and fine-tuned-plus-shots runs;
- interpret in-domain WebNLG results together with KELM-sub transfer results;
- explain hallucination, omission, and postprocessing interactions; and
- design a fair adaptation study without assuming that fine-tuning must win.

Chapter 14’s evaluation harness is a prerequisite. This chapter reports **primary research** from the supplied article and separately identifies **engineering recommendations**. It does not report a new model run. Model-internals background (tokenization, Transformer blocks, attention, quantization, LoRA/QLoRA, and evaluation mechanics) is owned by the standalone companion [**LLMs as a Rail Yard — Explained Visually**](../../../companions/llm-explained-visually/book.md); this volume keeps the focus on semantic knowledge engineering and evidence-grounded construction.

## What the primary study tested

Ghanem and Cruz define text-to-knowledge-graph construction as turning text into factual `(subject, predicate, object)` triples. They compare Llama2 7B and 13B, Mistral-7B-v0.1, and Starling-7B. Their WebNLG+2020 data are the version curated by Han et al.; KELM-sub supports additional transfer experiments [RES-GHANEM-2025].

A crucial scope limit appears in Section 3.3: the main prompts contain task guidance and, for few-shot runs, demonstrations, **without a support ontology description**. Consequently, this is not an evaluation of ontology interpretation, ontology-gap detection, SHACL validation, identity governance, or evidence-backed RDF projection. Do not use its scores as evidence for those layers.

The source hierarchy also matters. EPUB ch001–ch008 contain the article front matter, article text, statements, and references. Ch009–ch016 are reader-added referenced-publication and developer-guide material. They are not eight more experiments by Ghanem and Cruz and cannot corroborate the article’s numerical findings.

## Four conditions, not three interchangeable labels

The naming convention encodes both parameter adaptation and inference-time demonstrations:

| Condition | Parameters | Demonstrations at inference |
|---|---|---|
| Base zero-shot (`model-0`) | Original base model | None |
| Base few-shot (`model-7` or `model-6`) | Original base model | Seven WebNLG examples, or six KELM-sub examples where stated |
| Fine-tuned zero-shot (`model-FT-0`) | WebNLG-trained adapter | None |
| Fine-tuned plus shots (`model-FT-7` or `FT-6`) | WebNLG-trained adapter | Examples from the named dataset |

Seven WebNLG shots were manually selected with graph sizes from one through seven triples; six KELM-sub shots corresponded to its maximum graph size. Fine-tuning used the WebNLG training data with 4-bit quantization and LoRA adapters through QLoRA/bitsandbytes/PEFT. Thus `FT-7` is not an alternative name for fine-tuning alone, and `FT-6` was not trained on KELM-sub. Shot provenance must accompany every comparison [RES-GHANEM-2025].

## In-domain results do not support a universal winner

The article reports substantial in-domain gains for some fine-tuned configurations, especially Mistral with added demonstrations. Selected values below are reported results, not reproductions. Higher G-F1 and T-F1 are better; lower GED is better.

| WebNLG+2020 condition | G-F1 | T-F1 | GED |
|---|---:|---:|---:|
| Mistral-7 | 18.72 | 28.44 | 10.13 |
| Mistral-FT-7 | 34.68 | 49.11 | 6.69 |
| Llama2-7b-7 | 11.80 | 20.88 | 12.66 |
| Llama2-7b-FT-0 | 3.82 | 15.41 | 15.78 |

The first pair supports fine-tuning plus shots for Mistral on these metrics. The second deliberately compares different shot conditions and shows why “fine-tuned” alone is not a sufficient conclusion: fine-tuned Llama2-7b with zero shots underperforms the original model with seven shots.

Even equal-shot comparisons require every metric. Starling-FT-0 improves G-F1 over Starling-0, but its reported G-BS falls from 86.29 to 72.86 and omissions rise from 33.24 to 42.78. Likewise, adding shots can improve structural metrics while worsening hallucination for a particular model. The defensible claim is conditional: an adaptation strategy improved a named model on a named dataset, metric, and configuration.

## Transfer is a separate acceptance test

On KELM-sub, WebNLG fine-tuning did not preserve the in-domain advantage. The following are again the article’s reported values:

| KELM-sub test condition | Shot source | G-F1 | T-F1 |
|---|---|---:|---:|
| Mistral-7 | WebNLG | 5.50 | 11.35 |
| Mistral-FT-0 | None | 2.17 | 8.55 |
| Mistral-FT-7 | WebNLG | 2.89 | 9.92 |
| Mistral-6 | KELM-sub | 12.00 | 31.08 |
| Mistral-FT-6 | KELM-sub | 4.00 | 17.66 |

Most diagnostic is the controlled last pair: with six KELM-sub demonstrations, the original Mistral outperforms the WebNLG-fine-tuned Mistral on both shown measures. The authors interpret the broader pattern as reduced generalizability after WebNLG specialization. This justifies testing transfer; it does not prove that every fine-tuning method causes forgetting, because the study is limited to its models, QLoRA setup, datasets, and prompts [RES-GHANEM-2025].

For an insurance system, analogous tests should include unseen document families, revised clause formulations, and a second domain or relation distribution. A model can learn benchmark-specific surface conventions rather than a reusable extraction policy.

## Hallucination, omission, and the empty-output trap

The paper uses **hallucination** for generated triples absent from the reference graph and **omission** for reference triples missing from the generation; redundancy is repeated generated information. These reference-relative counts are not identical to this book’s stronger source-support judgment. An incomplete gold graph can label a source-supported triple as a mismatch, while a reference-matching triple still needs its evidence checked.

Postprocessing complicates interpretation. The authors apply rules to remove corrupted text outside generated triple lists. When output lacks the desired structure, they substitute an empty-list sentinel so omissions remain measurable, explicitly noting that this underestimates hallucinations. Their discussion of Llama2 shows the practical consequence: very low hallucination can coincide with extremely high omission.

Therefore preserve and score two views:

1. **Raw-output view:** malformed output, contract failure, empty response, and recovery rate.
2. **Postprocessed-graph view:** graph metrics, hallucination, omission, and redundancy under a published deterministic transformation.

Never silently repair malformed output in the governed capstone. A repaired research graph may be useful for comparison, but it is not automatically an accepted assertion. Always inspect hallucination together with omission, empty-output rate, and raw parse failures [RES-GHANEM-2025].

Semantic similarity needs the same caution. The article introduces GM-GBS to treat sufficiently similar graph elements as synonyms and provides qualitative examples. That threshold is not a general ontology-equivalence rule, and the authors acknowledge the absence of a comprehensive error analysis. Use similarity to route cases for adjudication, not to authorize a mapping.

## A fair adaptation experiment

The following is an **engineering recommendation**, extending the study rather than claiming to reproduce it [SYN-ENGINE-GUIDE]. Establish reviewed labels and family-disjoint splits first. Then run four arms: base zero-shot, base few-shot, fine-tuned zero-shot, and fine-tuned with exactly the same demonstrations as the base few-shot arm. Repeat the comparison on a transfer dataset, labeling where every demonstration originated.

Keep canonical input text, extraction contract, decoding policy, raw parser, postprocessor, and evaluation implementation constant within each comparison. Pin base-model and tokenizer revisions, adapter digest, training/validation/test manifests, prompt bundle, shot IDs, and random seeds. Record training and inference cost, latency, failures, and raw responses separately from semantic scores.

Prompt demonstrations must come only from the training partition and should cover negation, modality, qualifiers, difficult references, and legitimate abstention—not merely easy positive triples. In this book’s architecture, prompts initially request source-level semantic proposals. Ontology interpretation follows against a bounded, versioned slice; forcing the target ontology into the extraction prompt would change the task being evaluated.

Fine-tune only when there is a reviewed reason to expect improvement over prompting, such as recurring source-language errors with adequate adjudicated examples. Do not train away ontology gaps or unresolved reviewer disagreement. Acceptance requires improvement in complete assertions and evidence support without unacceptable transfer, abstention, identity, or citation regressions. Lower training loss and higher JSON validity are insufficient.

## Practical verification

Before any separately authorized model execution, test the harness with stored synthetic responses. Verify that arm metadata cannot confuse base with adapter runs or WebNLG with KELM shots; that raw and postprocessed records remain linked; that empty outputs affect the intended denominators; and that the test partition is absent from prompts and training files.

For each reported comparison, produce a one-page evidence sheet: exact condition names, dataset and split digests, metric definitions, counts, postprocessing version, and execution status. Numerical values copied from the article must be labeled **recorded primary-research results**, while local outputs require their own verification record. The offline capstone does not require model downloads, GPU work, external APIs, or fine-tuning.

## Common mistakes and trade-offs

- **Comparing FT-0 with base few-shot and calling it a pure fine-tuning effect:** shot presence differs.
- **Borrowing shots from the test family:** leaks the target and invalidates transfer measurement.
- **Reporting only the best metric:** hides omission, hallucination, or cross-domain regressions.
- **Treating postprocessing as free:** it can convert malformed content into misleading empty graphs.
- **Adding ontology context midway through a comparison:** changes the task and prompt confound.
- **Fine-tuning too early:** spends compute and adds adapter/version maintenance before label quality justifies it.

Zero-shot minimizes preparation and supports rapid diagnosis. Few-shot adds prompt tokens and example-selection sensitivity but no training pipeline. Fine-tuning adds data, compute, deployment, and maintenance costs in exchange for possible specialization. Fine-tuned plus shots combines both cost profiles; none is universally preferable.

## Exercises and expected outcomes

1. **Decode the arms.** Explain `Mistral-FT-6` on KELM-sub. *Expected outcome:* WebNLG-fine-tuned Mistral evaluated with six KELM-sub demonstrations, not a model fine-tuned on KELM-sub.
2. **Reject an overclaim.** Assess “fine-tuning always improves extraction.” *Expected outcome:* rejected using Llama2-7b-FT-0 and the KELM-sub same-shot Mistral comparison, with conditions named.
3. **Diagnose suspicious hallucination.** A system emits almost no unsupported triples but has many empty outputs. *Expected outcome:* inspect raw parse failures, empty-output rate, omissions, and the empty-sentinel postprocessing rule before calling it precise.
4. **Protect ontology claims.** Propose citing the study to prove better ontology mapping. *Expected outcome:* rejected because its main prompts contain no support ontology and its task is flat triple construction.
5. **Design a controlled decision.** Choose between base few-shot and fine-tuned plus shots. *Expected outcome:* identical shots and evaluation inputs, family-disjoint holdout and transfer tests, layered metrics, and explicit cost/regression criteria.

## Summary

Ghanem and Cruz provide a nuanced comparison, not a universal fine-tuning endorsement. In-domain gains coexist with model- and metric-specific exceptions and weaker KELM-sub transfer. Faithful interpretation requires exact arm names, shot provenance, raw-versus-postprocessed accounting, and joint hallucination/omission analysis. For governed construction, adaptation is justified only by adjudicated, layered evidence.

## References

- **[RES-GHANEM-2025]** Ghanem H., and Cruz, C. (2025). “Fine-tuning or prompting on LLMs: evaluating knowledge graph construction task.” *Frontiers in Big Data*, 8, 1505877. DOI: [10.3389/fdata.2025.1505877](https://doi.org/10.3389/fdata.2025.1505877). Primary article in `synanton/evaluating-kg-construction.epub`: ch001–ch008; Sections 3.3–3.6 and 4.2–4.6 supply the prompts, postprocessing, tables, transfer analysis, and strategy guidance. Reader-added ch009–ch016 are secondary/reader material, not additional experiments.
- **[SYN-ENGINE-GUIDE]** *Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-engine-guide.md`, Sections 8–9 and 12. Engineering recommendations for adjudicated comparisons, family-disjoint data, version pinning, and training gates; not experimental evidence of a local improvement.
