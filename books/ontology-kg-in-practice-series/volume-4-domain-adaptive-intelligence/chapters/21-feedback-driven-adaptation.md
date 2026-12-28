# Feedback-Driven Adaptation: Learning from Human and Automated Review

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish review, active-learning selection, pseudo-labeling, critique generation, preference construction, and model updating;
- choose an adaptation method that matches the feedback signal and the reliability of its verifier;
- design review loops that preserve source evidence, reviewer authority, and label lineage;
- turn corrections, critiques, rankings, and verifier scores into suitable SFT, preference-optimization, or distillation datasets;
- prevent noisy feedback, correlated judges, leakage, reward hacking, and continual-learning regressions;
- evaluate whether feedback improves a domain-specific SLM on independent document data.
- describe the Client Domain Fine-Tuning (CDF) model-CI/CD lifecycle while separating existing building blocks from proposed stages.

Prerequisites: Chapters 3, 5, and 7–14. Chapter 9 explains review-task design and active-learning selection; Chapter 10 explains dataset versioning and lineage; Chapters 12–14 explain adaptation and evaluation. This chapter connects those components into a complete feedback-driven learning system.

## Background and source context

**Why it matters.** Chapters 8–10 explain how labels, review events, and dataset lineage are produced; Chapters 12–14 explain how a compact model is adapted and evaluated; Chapter 17 explains periodic relearning. This chapter closes the gap between those pieces: how a reviewer's correction, a verifier's critique, or a preferred ranking becomes a versioned training example that changes a model only after independent evaluation.

**Where the ideas come from.** The chapter synthesizes one production engineering case and several research methods, each labelled by type and scoped to its task. DocuSign reports a teacher–student extraction pipeline whose sampling is shaped by user feedback and known error patterns, with legal subject-matter experts writing the extraction guidelines [RES-DOCUSIGN-SLM]. Iterative human correction of model pre-annotations is studied for scientific-information extraction [RES-STRUCTURED-IE-2024]. Verifier-guided critique and correction comes from SCORE [RES-SCORE-2024]; multi-agent critique and preference training from MultiCritique [RES-MULTICRITIQUE-2025]; self-iterative process feedback with ORPO from SIPF [RES-SIPF-2025]; iterative refinement and preference chains from Refine-n-Judge [RES-REFINE-JUDGE-2025]; verifier-selected pseudo-labels with LoRA test-time training from VDS-TTT [RES-VDS-TTT-2025]; and multi-agent document processing with selective human review from the MADP preprint [RES-MADP-2026]. A data-centric SLM study provides adjacent evidence on building high-quality extraction data [RES-DATA-CENTRIC-SLM-2025]. None of these sources, individually, validates the combined architecture described here.

## Why feedback is a model-lifecycle capability

A document model does not become better merely because a person corrected one of its outputs. Improvement requires a controlled chain:

1. a model makes a prediction;
2. a reviewer or verifier identifies a defect or preference;
3. the system records the feedback with the source, task definition, and authority context;
4. the feedback is checked and transformed into a training-eligible example;
5. a candidate model is adapted;
6. an independent evaluation decides whether the candidate is better;
7. only an approved candidate is promoted.

A correction can fix one document without being suitable training data. A high-confidence model output can be wrong. Two reviewers can disagree because the policy language is ambiguous, not because one made an annotation mistake. A judge can prefer a fluent answer that is unsupported by the source. A model trained on its own unverified pseudo-labels can amplify its existing errors.

The engineering problem is therefore not “collect more feedback.” It is **convert feedback into trustworthy supervision without allowing the model to certify its own correctness**.

### The feedback loop and its boundaries

Figure 21.1 shows the lifecycle boundary. The inference service and review service may operate continuously, but model updates happen in controlled, versioned batches.

![Figure 21.1 — Feedback-driven adaptation loop: operational routing and review feed a controlled, versioned learning path](../../shared/diagrams/build/v4-feedback-loop.svg)

*Figure 21.1. The inference and review services operate continuously, but model updates happen in controlled, versioned batches. Source: `shared/diagrams/v4-feedback-loop.dot`.*


The loop has two different clocks:

- **Operational clock:** seconds or minutes. It routes documents, requests review, and records decisions. A reviewer’s correction may immediately change the disposition of that one document.
- **Learning clock:** days or weeks. It curates a dataset, trains a candidate, evaluates it, and considers promotion. It must not silently change the production model after each correction.

A human-approved correction may be authoritative for the current case while remaining ineligible for training until it passes data-rights, consistency, and split checks.

### Six things that are often confused

| Term | What it means | What it does not mean |
|---|---|---|
| Review | A person or system inspects a candidate | Automatic creation of a training label |
| Active learning | Selects which examples are worth reviewing | A training algorithm |
| Pseudo-labeling | Uses model-generated labels as provisional supervision | Ground truth |
| Critique | Explains why an output may be wrong | A verified correction |
| Preference | Ranks two or more candidates under a defined criterion | A gold target value |
| Adaptation | Updates model parameters using an eligible signal | Proof that the new model is better |

Keep these objects separate in storage and reporting. A single record should not be labelled “human feedback” if it actually contains an automated verifier score, a teacher-generated pseudo-label, and an expert correction.

## A taxonomy of feedback-driven adaptation

The literature and production cases reviewed here fall into six practical families. They can be combined, but their supervision signals and failure modes differ.

### Human correction and iterative pre-annotation

The model first proposes a structured result. A domain expert edits it, accepts it, rejects it, or marks it unresolved. The corrected result becomes a candidate gold annotation. A later model version pre-annotates more documents, reducing the amount of work required from the reviewer.

```text
Small labelled seed
       |
       v
Initial SLM -> pre-annotations -> expert correction
       ^                              |
       |                              v
       +------- fine-tuning <- adjudicated gold
                                      |
                                new review batch
```

This is the most direct route when the correct answer is recoverable from a source document and domain experts can apply a stable task definition.

**Research example — structured information extraction from scientific text.** Dagdelen et al. fine-tuned GPT-3 and Llama-2 for structured materials-science extraction, including entity and relation extraction. They also tested a human-in-the-loop annotation process: an intermediate model pre-populated schemas and a human corrected the suggestions. In the reported experiment, the intermediate model trained on 300 examples reduced average annotation time per abstract by 57% relative to the model trained on one example. The paper also describes the lower bound of simply verifying a perfect model output. This supports the value of progressively better pre-annotation; it does not establish a universal 57% productivity gain, nor does it test an insurance extraction pipeline [RES-STRUCTURED-IE-2024].

**Engineering interpretation.** The model is an annotation assistant, not the authority. The loop is useful when the target is explicit, the source is available, and corrections can be tied to source spans. It is less suitable when the source itself is ambiguous or the decision depends on external policy interpretation.

### Human feedback-guided sampling plus teacher–student training

A production system can use user corrections to decide which documents should be sampled, while a stronger teacher generates provisional labels and a smaller student learns to reproduce them.

```text
Production feedback ----+
Known error patterns ---+--> sampling and coverage policy
Document diversity -----+              |
                                       v
                               selected corpus
                                       |
                               expert guidelines
                                       |
                                large-model teacher
                                       |
                                 pseudo-labels
                                       |
                             filtering / spot review
                                       |
                                  SLM student
                                       |
                             independent evaluation
```

**Production example — DocuSign.** DocuSign describes a production teacher–student pipeline for contract extraction. Its sampling process uses document diversity, user-feedback signals, and known error patterns; documents whose AI extraction needs correction are more likely to be selected. Legal subject-matter experts define extraction guidelines, the evaluation set is independently triple-annotated and adjudicated, and human annotations are cross-checked against model predictions. A frontier model generates pseudo-labels, which train a smaller model. DocuSign reports that its current production models are the seventh generation and reports substantial cost, latency, throughput, and accuracy improvements against its previous production system [RES-DOCUSIGN-SLM].

Two distinctions are essential:

1. The public case study says user feedback influences sampling. It does **not** say every user correction is directly used as a gold training label.
2. Teacher outputs are pseudo-labels, not ground truth. The quality of the teacher prompts and expert guidelines constrains the quality of the student.

This is a strong operational pattern for high-volume document extraction. It is a vendor-reported case, not an independently reproduced benchmark. Its numerical results should be treated as reported in that particular production setting.

### Verifier-guided critique and correction

Instead of asking a model to produce only a corrected answer, ask it to identify the defect, explain the reason, and then produce a revision. A verifier decides whether the original answer is wrong and whether the critique is valid.

```text
Input + source evidence
        |
        v
     SLM answer
        |
        v
 Independent verifier -----> correct: retain / no correction
        |
      incorrect
        |
        v
 Critique + error category
        |
        v
 Corrected answer with evidence
        |
        v
 Validate critique and correction
        |
        v
 Critique-correction training pair
        |
        v
 SFT: teach the model to detect and repair this error
```

**Research example — SCORE.** “Small Language Models Need Strong Verifiers to Self-Correct Reasoning” studies models up to 13B parameters. It uses correct solutions as hints for generating critiques of incorrect responses, filters the critiques for correctness, well-formedness, and clarity, and then fine-tunes the smaller model on critique-and-refinement examples. The experiments cover reasoning benchmarks rather than document extraction. A central finding is that stronger external verification helps; a weak self-verifier can fail to identify when correction is needed [RES-SCORE-2024].

**Engineering interpretation.** A critique is a training target only after its factual claims are checked. For extraction, a useful critique should name the field, error class, violated rule, and evidence location. “The answer is wrong” is too weak. “The amount was read from the Property Damage row, but the requested field is the General Liability limit on page 2” is actionable.

### Multi-agent critique and preference feedback

One model may generate a plausible but incorrect critique. A panel of diverse reviewers can produce candidate critiques; a meta-reviewer then checks each claim and assembles a supported critique. Preference feedback can be used to train the critic or rank revisions.

```text
Candidate output
      |
      +---- critic A ----+
      +---- critic B ----+--> critique units
      +---- critic C ----+         |
                                  meta-judge
                                      |
                           supported / unsupported units
                                      |
                            consolidated critique
                                      |
                       correction + evidence validation
                                      |
                          SFT examples / preferences
```

**Research example — MultiCritique.** Lan et al. propose multi-agent feedback for training critique models. Their pipeline collects detailed critiques from multiple models, decomposes them into critique units, uses a meta-critique mechanism to classify quality, and aggregates accepted units. A second stage constructs preference feedback for reinforcement learning. The paper reports results on critique benchmarks, including a 7B model, rather than domain document extraction [RES-MULTICRITIQUE-2025].

**Engineering interpretation.** Multiple reviewers help only when their errors are not perfectly correlated and the aggregation step checks evidence. Three instances of the same model with the same prompt are not three independent experts. For document work, diversity can mean different model families, deterministic validators, retrieval-based evidence checks, and human domain expertise.

### Preference optimization from positive and negative feedback

A preference dataset stores a pair of outputs and a reasoned judgment about which is better under a specific criterion. It does not necessarily identify a single exact correct answer.

```text
Input + evidence
      |
  candidate A --------+
                      +--> reviewer / judge --> preferred / rejected
  candidate B --------+                            |
                                                   v
                                         preference dataset
                                                   |
                                           DPO / ORPO / RL
                                                   |
                                            adapted SLM
```

Preference methods are appropriate when several outputs can be valid but differ in evidence quality, completeness, scope preservation, or reviewer usefulness. They are not a substitute for exact labels when the task requires a specific value.

**Research examples.**

- **Self-iterative process feedback (SIPF).** Chen et al. train SLMs with positive and negative signals generated through iterative sampling and process-reward-model feedback, then apply ORPO. The reported experiments use small models, including Gemma-2B, on mathematical reasoning and code-generation benchmarks. This is evidence for a self-generated preference pipeline in those tasks, not proof of document-extraction gains [RES-SIPF-2025].
- **MultiCritique** also uses preference signals in its reinforcement-learning stage to improve critique quality [RES-MULTICRITIQUE-2025].
- **Refine-n-Judge** iteratively refines a response and uses a judge to decide whether the revision is better. The accepted sequence creates preference-labelled examples. The paper reports experiments on general coding, mathematics, and conversational datasets; it is a preprint and its reported gains should not be transferred directly to regulated document extraction [RES-REFINE-JUDGE-2025].

A preference must identify the criterion. A judge might prefer a concise answer while an evidence policy requires a complete answer with all qualifying exceptions. Store criterion-specific preferences, not a vague “A is better than B.”

### Verifier-driven pseudo-labeling and test-time adaptation

A verifier can score several candidate outputs and select only those that pass a reliability threshold. Selected examples can be used for offline SFT or, in more experimental designs, for test-time updates to a low-rank adapter.

```text
Unlabelled input
      |
   SLM samples N candidates
      |
   verifier scores candidates
      |
  threshold + diversity checks
      |
  accepted pseudo-labels
      |
  offline dataset build ------> batch SFT / LoRA
      |
  (experimental alternative)
  isolated test-time adapter update
```

**Research example — VDS-TTT.** Moradi et al. describe verifier-driven sample selection for test-time training. The model generates multiple answers, a learned verifier selects a high-confidence response above a threshold, and LoRA parameters are updated. The reported experiments are on reasoning benchmarks and the work is a research submission/preprint, not an established production recipe for document extraction [RES-VDS-TTT-2025].

**Engineering interpretation.** For enterprise document systems, prefer offline batch adaptation first. Updating a live adapter on incoming production documents creates risks of feedback contamination, drift, forgetting, and difficult rollback. If test-time adaptation is explored, isolate it from the canonical production model and never allow it to alter accepted knowledge or authorization policy.

## What the evidence does and does not show

The studies are complementary, not directly comparable. They use different model sizes, tasks, datasets, reviewers, and evaluation protocols.

| Work / system | Feedback source | Training signal | Model / task setting | Evidence status and transfer limit |
|---|---|---|---|---|
| Dagdelen et al., 2024 [RES-STRUCTURED-IE-2024] | Human correction of pre-annotations | Corrected structured examples; iterative fine-tuning | GPT-3 and Llama-2; materials-science extraction | Primary research; annotation-efficiency experiment, not insurance deployment |
| DocuSign [RES-DOCUSIGN-SLM] | User correction signals, legal SMEs, teacher outputs | Sampling feedback + pseudo-label SFT | Contract extraction at production scale | Vendor-reported production case; public description does not expose all training data or audit details |
| SCORE [RES-SCORE-2024] | Correct solutions and external verifier | Critique-correction SFT | Up to 13B; math and commonsense reasoning | ACL Findings research; verifier lesson transfers, task results do not |
| MultiCritique [RES-MULTICRITIQUE-2025] | Multiple model critics and meta-critique | Critique SFT + preference/RL | Critique benchmarks; 7B model | EMNLP Findings research; not a document extraction evaluation |
| SIPF [RES-SIPF-2025] | Model-generated process feedback and PRM | Positive/negative preferences with ORPO | SLM reasoning; math and code | COLING research; no domain-document evidence |
| Refine-n-Judge [RES-REFINE-JUDGE-2025] | Same model refines and judges | Iterative preference chains | General text, code, math | Preprint; judge/refiner correlation is a key limitation |
| VDS-TTT [RES-VDS-TTT-2025] | Learned verifier | High-confidence pseudo-labels + LoRA updates | Test-time reasoning adaptation | Research submission/preprint; not a production document-learning recipe |
| MADP [RES-MADP-2026] | Validator agent and selective human review | Prompt fine-tuning with feedback inheritance | Multi-agent invoice processing | 2026 preprint; reported production subset and ablation are not independent replication |
| Data-centric SLM extraction [RES-DATA-CENTRIC-SLM-2025] | Prompt-engineered data construction and expert assessment | Data augmentation + SLM fine-tuning | Technical-requirement extraction | IEEE Access paper; useful adjacent evidence, not a demonstrated repeated feedback loop |

The MADP preprint is particularly close to document operations: it describes five agents for classification, splitting, parsing, extraction, and validation, with selective human review and a proposed Prompt Fine Tuning with Feedback Inheritance (PFTFI) method. It reports 955 processed documents through January 2026 and a 100-document stratified ablation. These are author-reported results in a preprint; the small ablation and operational scenario should be considered when interpreting its reported accuracy and efficiency [RES-MADP-2026].

The data-centric SLM study is also useful, but for a different reason. It evaluates a data-enhancement method for extracting technical requirements from full documents and includes quantitative metrics and expert assessment. It supports the importance of high-quality task-specific data; it should not be described as a closed human-correction-to-retraining loop unless a later version of the study demonstrates that [RES-DATA-CENTRIC-SLM-2025].

### A practical evidence hierarchy

When using these approaches in a production design, distinguish:

1. **Production engineering case:** useful evidence that a workflow has been operated at scale, but vendor-reported metrics and implementation details require independent qualification.
2. **Peer-reviewed task research:** useful evidence for a defined method on a defined dataset; not automatic proof of transfer to another domain.
3. **Preprint or submission:** promising method or early evidence; reproduce and validate before relying on it.
4. **Engineering synthesis:** a design recommendation assembled from multiple sources; not a result claimed by any one paper.

The chapter's architecture below is an engineering synthesis. It is not a claim that one paper has validated the entire combined system.

## The unified feedback architecture for document intelligence

For insurance and other regulated document tasks, the most reliable architecture combines human review, deterministic checks, independent model review, and a controlled training-data gate.

### Separate the review roles

| Reviewer | Can reliably check | Cannot independently establish |
|---|---|---|
| Schema validator | Types, required keys, enumerations, units, serialization | Whether the value is true in the source |
| Evidence validator | Quote containment, page/span identity, coordinate consistency | Whether the evidence supports the intended business meaning |
| Ontology/rule validator | Domain constraints, allowed relations, mutually exclusive statuses | Whether the source was interpreted correctly |
| Teacher model | Alternative interpretation, candidate extraction, critique | Ground truth without verification |
| Independent model judge | Consistency, omissions, disagreement, candidate ranking | Authority or factual truth merely by voting |
| Domain reviewer | Meaning under approved guidelines, ambiguity, exception handling | Facts absent from the source or outside their delegated authority |
| Adjudicator / domain steward | Resolve defined disagreements and clarify policy | Unilateral changes to model release policy |

A “reviewer” is therefore a role with a bounded responsibility, not just another LLM prompt.

### Review decision flow

![Figure 21.2 — Review decision flow from candidate assertion to training eligibility](../../shared/diagrams/build/v4-review-decision-flow.svg)

*Figure 21.2. A candidate assertion is routed to automatic disposition, bounded repair, independent review, domain adjudication, or rejection; every path produces an append-only validation event. Source: `shared/diagrams/v4-review-decision-flow.dot`.*


Automatic disposition is a workflow policy. It must not silently convert a candidate assertion into an accepted business fact when the applicable acceptance policy requires human approval.

### A worked insurance example

A synthetic commercial policy packet contains:

- Page 2: “Flood damage is excluded for locations outside Zone X.”
- Page 3: “Water damage caused by seepage is excluded unless caused by a sudden pipe burst.”
- The insured-location schedule is absent from the packet.

The SLM predicts:

```json
{
  "field": "floodExclusion",
  "value": "EXCLUDED",
  "evidence": ["doc-00421:p2:seg-17"],
  "confidence": 0.94
}
```

The value is not sufficiently scoped. The cited text contains the qualifier “outside Zone X,” and the packet does not establish the insured location's zone. A schema validator will pass the JSON. An evidence-containment validator may also pass because the quote exists. The semantic validator should flag that the candidate dropped a material qualifier.

A useful review record is:

```json
{
  "reviewEventId": "rev-00421-021",
  "documentId": "doc-00421",
  "sourceVersion": "sha256:source-packet-digest",
  "taskVersion": "policy-extraction@2.1.0",
  "ontologyVersion": "insurance-core:2026-04",
  "field": "floodExclusion",
  "candidate": {
    "value": "EXCLUDED",
    "evidence": ["doc-00421:p2:seg-17"],
    "modelVersion": "policy-slm@4.2.0"
  },
  "decision": "GOLD_EDIT",
  "correctedValue": {
    "status": "EXCLUDED",
    "scope": "OUTSIDE_ZONE_X",
    "insuredLocationZone": "UNKNOWN"
  },
  "reasonCodes": [
    "SCOPE_QUALIFIER_DROPPED",
    "MISSING_LOCATION_CONTEXT"
  ],
  "evidenceUsed": [
    "doc-00421:p2:seg-17",
    "doc-00421:p3:seg-22"
  ],
  "reviewerRole": "insurance-domain-expert",
  "authority": "field-adjudication",
  "trainingEligibility": "PENDING_ADJUDICATION"
}
```

The corrected value preserves the source's scope. It does not invent the insured's zone. The reviewer may approve the current document disposition while requesting clarification for the missing location context.

### From one correction to several training signals

The same reviewed case can produce different training artifacts, but only after its eligibility is established.

**A. Supervised correction example**

```json
{
  "input": {
    "task": "extract_flood_exclusion",
    "documentEvidence": [
      "Flood damage is excluded for locations outside Zone X.",
      "Water damage caused by seepage is excluded unless caused by a sudden pipe burst."
    ]
  },
  "target": {
    "status": "FOUND",
    "scope": "OUTSIDE_ZONE_X",
    "insuredLocationZone": "UNKNOWN",
    "evidence": ["doc-00421:p2:seg-17"]
  },
  "labelStatus": "GOLD",
  "reviewEvent": "rev-00421-021"
}
```

This is a standard SFT target: the model learns the expected structured output.

**B. Critique-and-correction example**

```json
{
  "input": "Extract the flood exclusion and preserve its scope.",
  "candidate": {"status": "FOUND", "value": "EXCLUDED"},
  "critique": {
    "error": "SCOPE_QUALIFIER_DROPPED",
    "explanation": "The source limits the exclusion to locations outside Zone X.",
    "evidence": ["doc-00421:p2:seg-17"]
  },
  "correction": {
    "status": "FOUND",
    "scope": "OUTSIDE_ZONE_X",
    "insuredLocationZone": "UNKNOWN"
  },
  "labelStatus": "GOLD"
}
```

This teaches the model to identify and repair a specific failure mode. It is only valid if the critique itself is checked against the source.

**C. Preference example**

```json
{
  "input": "Extract the flood exclusion.",
  "chosen": {
    "scope": "OUTSIDE_ZONE_X",
    "insuredLocationZone": "UNKNOWN"
  },
  "rejected": {
    "scope": "ALL_LOCATIONS",
    "insuredLocationZone": "UNKNOWN"
  },
  "criterion": "source_scope_fidelity",
  "reviewEvent": "rev-00421-021"
}
```

This is a preference pair. It can train a preference objective, but it does not replace the exact gold target above.

**D. Verifier training example**

```json
{
  "candidate": {"scope": "ALL_LOCATIONS"},
  "reference": {"scope": "OUTSIDE_ZONE_X"},
  "verifierLabel": "UNSUPPORTED_SCOPE",
  "evidence": ["doc-00421:p2:seg-17"],
  "source": "rev-00421-021"
}
```

This teaches a verifier to detect a scope error. The verifier should be evaluated separately from the extraction model.

One review event can therefore generate SFT, critique, preference, and verifier examples. Do not count these as four independent annotations: they share one source decision and must remain linked to the same lineage event.

## Turning feedback into a controlled dataset

### Feedback event is not the same as a training row

Use an append-only event record as the source of truth. Derive task-specific training views from it.

Recommended minimum fields:

| Field | Purpose |
|---|---|
| event ID and timestamp | Stable identity and ordering |
| source document ID, version, digest | Reconstruct the exact source |
| task contract and ontology versions | Reconstruct the intended meaning |
| candidate output and model version | Identify what was reviewed |
| reviewer type, role, and authority | Establish who or what made the decision |
| decision and reason codes | Make the feedback machine-readable |
| corrected value / critique / preference | Capture the supervision signal |
| evidence references | Support source-grounded verification |
| adjudication state | Distinguish provisional from final decisions |
| training eligibility and exclusion reason | Prevent accidental training on invalid data |
| privacy and rights policy | Enforce permitted use |
| derived dataset and split references | Preserve training lineage |

The event should be immutable. If a reviewer changes a decision, append a superseding event; do not overwrite the old one. This preserves the history needed to investigate label drift and reviewer disagreement.

### Training eligibility states

The eligibility state machine in Figure 21.3 is:

![Figure 21.3 — Training eligibility state machine from proposal to dataset version](../../shared/diagrams/build/v4-training-eligibility.svg)

*Figure 21.3. An event moves from proposal to a versioned dataset only after review, rights/privacy, and consistency/evidence checks; rejected, blocked, and failed events are excluded. Source: `shared/diagrams/v4-training-eligibility.dot`.*


Suggested labels:

- **Gold:** final, authorized, source-supported, and eligible for the stated task.
- **Silver:** teacher- or model-generated; may be eligible only under an explicit confidence and audit policy.
- **Preference:** a pairwise or ranked comparison with a named criterion.
- **Critique:** a reasoned error description; requires validation before use.
- **Synthetic:** generated for controlled coverage; training-only unless separately validated.
- **Rejected/quarantined:** excluded from training and retained only as permitted for audit or analysis.

Do not silently promote silver to gold because multiple models agree. Agreement is useful evidence, not proof.

### Label aggregation and disagreement

When reviewers disagree, preserve the individual decisions. Do not collapse disagreement into a majority vote unless the task definition explicitly makes majority voting valid.

A useful adjudication sequence:

1. Check whether reviewers saw the same source revision and evidence coordinates.
2. Check whether they used the same task and ontology version.
3. Compare reason codes, not only final values.
4. Determine whether the conflict is an annotation error, missing evidence, ambiguous source language, or an underspecified business definition.
5. Escalate definition gaps to the domain steward.
6. Version the revised guideline and decide whether earlier examples require relabelling.

The most valuable feedback may be a policy-definition change rather than another training example.

### Split and leakage controls

The dataset split must be made before training and remain independent of the feedback-selection process.

- Group by policy, claim, document packet, template family, and near-duplicate cluster.
- Keep all pages and endorsements from one policy cluster in one split.
- Keep the frozen test set inaccessible to model training, prompt selection, verifier tuning, and reviewer-guideline iteration.
- Add a new temporal or template holdout for newly observed document families.
- Do not let a feedback event derived from a test example enter a training dataset.
- Preserve the relationship between original events and derived SFT/preference/verifier rows.

These controls extend Chapter 10; they are not a substitute for its dataset card and split procedure.

## Choosing the adaptation objective

The feedback type determines the appropriate training objective. Do not choose DPO or RL because a system has collected “feedback”; choose the objective that matches the information actually recorded.

| Available feedback | Recommended first method | When to consider another method |
|---|---|---|
| Correct value and evidence span | SFT / LoRA / QLoRA | Distillation if a teacher generates additional reviewed examples |
| Corrected structured output plus error category | SFT on correction examples | Critique SFT when learning error detection is itself a task |
| Valid critique and corrected answer | Critique-correction SFT | Preference optimization if multiple valid repairs are ranked |
| Chosen/rejected outputs with explicit criterion | DPO or ORPO | Reward modeling / RL when preference data and infrastructure justify added complexity |
| Teacher-generated labels with quality controls | Distillation / SFT | Add expert review for uncertain or high-impact slices |
| Verifier score with independently measured calibration | Filtered pseudo-label SFT | Test-time adaptation only in isolated, experimental environments |
| Rule or ontology violation | Correct task data and deterministic constraints first | Train a verifier or critic only if the error is not already deterministically decidable |

### Why SFT is the default starting point

For structured extraction, a corrected value with source evidence gives a direct target. SFT is simple to audit: each input has a target output, and the loss encourages the model to reproduce that target. LoRA or QLoRA can reduce adaptation cost, as covered in Chapter 12.

Start with SFT when:

- the task has a clear schema;
- a reviewer can provide a correct target;
- the number of high-quality examples is limited;
- you need to trace a prediction back to a source and annotation event.

Do not train the model to imitate the reviewer’s free-text comment unless the task is explicitly to generate explanations. Train the extraction target and, separately, the critique target.

### When preference optimization adds value

Preference optimization is useful when the target is comparative rather than absolute. For example, two outputs may contain the same value but differ in whether they preserve qualifiers, include valid evidence, or abstain when context is missing.

The preference record should contain:

- input and source context;
- chosen and rejected outputs;
- named evaluation criterion;
- reviewer/judge identity and authority;
- evidence and rationale;
- adjudication and training eligibility.

A preference objective can teach ranking behavior, but it cannot guarantee that the chosen output is factually correct. Use evidence validators and an independent gold evaluation set.

### Critique training is a separate capability

A model that can extract correctly is not necessarily good at explaining why an extraction is wrong. If critique is required for triage or assisted review, evaluate it as a separate task:

- Does it identify the right field?
- Does it identify the actual defect?
- Does it cite the relevant source evidence?
- Does it avoid inventing a rule?
- Does the proposed correction resolve the defect without changing unrelated fields?

The SCORE and MultiCritique results motivate this family of methods, but their reasoning/critique benchmarks do not establish that a domain SLM will critique insurance extractions correctly. Build a domain-specific critique benchmark.

## Automated review: useful checks and dangerous shortcuts

### Build the verifier from independent signals

For document extraction, the most useful verifier is often an ensemble of heterogeneous checks rather than one general-purpose judge.

![Figure 21.4 — Independent verifier ensemble: deterministic validators, a model judge, and calibrated disposition](../../shared/diagrams/build/v4-verifier-ensemble.svg)

*Figure 21.4. Deterministic schema, evidence, and ontology checks own objectively decidable rules; a model judge handles semantic comparison and returns structured reasons with evidence references. Source: `shared/diagrams/v4-verifier-ensemble.dot`.*


Deterministic validators should own checks that are objectively decidable:

- JSON schema and data types;
- allowed enum values and unit formats;
- evidence span existence and quote containment;
- date ordering and arithmetic constraints;
- ontology domain/range and cardinality rules;
- explicit conflict and missing-context conditions.

Model judges are more appropriate for semantic comparisons that cannot be fully expressed as deterministic rules. They should return structured reasons and evidence references, not an ungrounded scalar score.

### Avoid correlated judging

A model judging its own output is not independent verification. Repeating the same model with a different prompt may expose inconsistencies but does not create independent evidence.

Reduce correlated errors by using:

- different model families or architectures where practical;
- deterministic source and schema checks;
- retrieval restricted to the source document;
- a reviewer with domain authority for high-impact ambiguity;
- a fixed gold benchmark to measure judge precision and recall.

A jury is only as good as its diversity and adjudication. Majority vote can make a shared bias look like consensus.

### Calibrate thresholds against the cost of errors

A verifier score of 0.95 is not a 95% probability of correctness unless calibration has been measured on a representative, independently labelled set. Thresholds should be chosen using false-accept and false-reject costs by field and risk tier.

For example, the threshold for an insured-name formatting suggestion may be different from the threshold for a coverage exclusion or policy limit. Report calibration by field and document slice; do not use a single global threshold without evidence.

### Use bounded repair, not endless self-revision

A repair loop should have a maximum number of attempts, a stable task contract, and an explicit escalation route.

```text
Candidate -> validator -> defect codes
    ^                       |
    |                       v
    +---- bounded repair <- repair prompt
                            |
                       still invalid?
                            |
                    yes -> human review
                    no  -> revalidate
```

Every repair must be checked again against the original source. A later model response does not inherit the validity of an earlier evidence citation.

## An end-to-end implementation recipe

The following is an engineering recommendation for a first controlled deployment. It deliberately avoids live test-time learning.

### Phase A — Establish the baseline

1. Freeze the current model, prompt, parser, ontology, and task-contract versions.
2. Freeze a gold evaluation set with source hashes and leakage-safe grouping.
3. Record field-level, evidence, abstention, high-risk, latency, and cost metrics.
4. Classify errors using the taxonomy from Chapter 14.
5. Select a bounded set of high-value review slices.

**Exit condition:** every reported metric has a denominator, dataset version, and reproducible prediction artifact.

### Phase B — Instrument review

1. Record each model candidate and its evidence.
2. Route by uncertainty, impact, disagreement, novelty, and coverage—not confidence alone.
3. Capture reviewer role, authority, decision, reason code, correction, and evidence.
4. Preserve disagreements and policy clarification requests.
5. Separate the immediate document disposition from training eligibility.

**Exit condition:** review events can be reconstructed and audited without relying on mutable spreadsheets or overwritten labels.

### Phase C — Build training views

1. Adjudicate gold corrections.
2. Filter teacher pseudo-labels and model-generated critiques.
3. Create SFT rows from exact corrections.
4. Create preference pairs only when a named criterion and a defensible ranking exist.
5. Create verifier examples from independently confirmed errors.
6. Apply rights, privacy, deduplication, and leakage checks.
7. Freeze a new dataset version and manifest.

**Exit condition:** every training row points to its source event, source version, task contract, and eligibility decision.

### Phase D — Train controlled candidates

Start with one baseline and one intervention. For example:

- baseline: existing SLM;
- candidate A: SFT on newly adjudicated gold corrections;
- candidate B: SFT plus filtered teacher examples;
- candidate C: critique-correction SFT, only if critique behavior is a measured product requirement.

Do not change the base model, parser, prompt, dataset, and objective simultaneously. Otherwise, a measured gain cannot be attributed to a specific intervention.

### Phase E — Evaluate and release

Evaluate all candidates against:

- the frozen original gold test;
- a new-template or temporal holdout;
- high-impact field slices;
- evidence support and exact-span metrics;
- conflict/abstention behavior;
- reviewer correction rate;
- operational latency, memory, and cost.

Promote only if the candidate meets all hard gates. If it improves overall F1 but worsens high-risk false positives or evidence support, it is not an improvement for this task.

### Minimal orchestration pseudocode

The following pseudocode illustrates the control flow; it is not a runnable implementation or an existing Synanton API.

```python
def process_feedback_batch(events, policy, frozen_test_manifest):
    eligible = []

    for event in events:
        assert event.source_digest
        assert event.task_version
        assert event.ontology_version

        if not policy.rights_check(event):
            event.training_status = "BLOCKED_RIGHTS"
            continue

        if event.decision in {"REJECT", "NEEDS_ADJUDICATION"}:
            event.training_status = "EXCLUDED"
            continue

        if not policy.authority_check(event):
            event.training_status = "QUARANTINED_AUTHORITY"
            continue

        if not policy.evidence_check(event):
            event.training_status = "QUARANTINED_EVIDENCE"
            continue

        if event.source_group in frozen_test_manifest.groups:
            event.training_status = "EXCLUDED_TEST_LEAKAGE"
            continue

        event.training_status = "TRAINING_ELIGIBLE"
        eligible.append(event)

    dataset = build_versioned_dataset(eligible)
    assert dataset.split_manifest != frozen_test_manifest
    assert dataset.lineage_complete

    candidate = train_candidate(
        base_model=policy.base_model,
        dataset=dataset,
        method=policy.adaptation_method,
        config=policy.training_config,
    )

    report = evaluate_candidate(
        candidate,
        frozen_test_manifest,
        policy.new_template_holdout,
        policy.release_gates,
    )

    if report.all_hard_gates_pass:
        return register_for_canary(candidate, dataset, report)

    return reject_candidate(candidate, dataset, report)
```

The key feature is not the training call. It is the set of gates before and after it.

## Client Domain Fine-Tuning as model CI/CD

**Status: target architecture and engineering synthesis.** This section connects the mechanisms in Chapters 7–17 into **Client Domain Fine-Tuning (CDF)**, the model-delivery pattern developed in the companion Ontony/Model Lab engineering work. It is a design target, not a claim that the complete lifecycle is implemented or validated end to end. In the reference engineering workspace, deterministic task/ontology contracts, an inference-harness boundary, split/freeze tooling, evaluation metrics, and a recorded controlled QLoRA PoC exist as building blocks. The first planned CDF implementation increment is limited to **dual-inference and semantic-diff recording**; per-example qualification, immutable CDF dataset snapshots, training orchestration, registry/canary/rollback, and continuous production feedback are subsequent, proposed stages. The book explains the complete target so teams can design and review it without mistaking it for a demonstrated system.

CDF treats a client-specific small model as a versioned software dependency rather than a one-time experiment. It separates two loops that are easy to conflate:

- **Continuous data feedback:** production documents, paired model outputs, semantic differences, corrections, and audit samples accumulate continuously as versioned records.
- **Controlled model lifecycle:** model weights change only through an immutable dataset snapshot, a reproducible training build, independent evaluation, deliberate promotion, and rollback-capable release assignment.

Collecting feedback is therefore not the same as training. A production error can become an observation immediately; it changes a model only after it has been qualified, versioned, built, and evaluated. Agreement between models is not proof of correctness either: agreement cases are retained only as coverage or audit samples, not as gold labels, and disagreement is an investigation signal rather than an automatic training example.

![Figure 21.5 — Client Domain Fine-Tuning (CDF) lifecycle from paired inference to controlled release and continuous feedback](../../shared/diagrams/build/v4-cdf-lifecycle.svg)

*Figure 21.5. The target CDF lifecycle: continuous feedback informs records and candidate datasets, while model changes remain controlled builds with independent evaluation, release gates, and rollback. Source: `shared/diagrams/v4-cdf-lifecycle.dot`.*

### The eight CDF stages and their status

| Stage | Required artifact and control | Cross-reference and status in this edition |
|---|---|---|
| 1. Dual inference | Run candidate SLM and frontier teacher on the **same normalized input and versioned task/ontology contract**. Persist model/revision pins, prompt and decoding configuration, raw and parsed outputs, evidence, validation, timings, cost, and a correlation ID. | The first planned implementation increment. Use the backend boundary in [Chapter 7](07-large-models-as-teachers.md) and the routing vocabulary in [Chapter 16](16-inference-routing-fallback-economics.md); end-to-end CDF execution is not claimed here. |
| 2. Semantic diff | Compare outputs by field and path against the task contract, not by raw JSON string equality. Record difference class, severity, evidence pointers, and deterministic checks. The diff is descriptive and provider/model-neutral. Agreement is not ground truth; disagreement is a selection signal, not an automatic training example. | First planned implementation increment, jointly with stage 1. Do not treat difference magnitude as a correctness score; error classes connect to [Chapter 14](14-evaluation-and-error-analysis.md). |
| 3. Qualification | Convert paired records into per-example states such as `VERIFIED`, `SUPPORTED`, `UNRESOLVED`, or `REJECTED`, with append-only decisions and rights/authority checks. Teacher output remains a proposal. | Proposed next increment. Review and adjudication patterns come from [Chapter 9](09-human-review-active-learning.md); routine machine-verifiable cases can qualify automatically under policy, unresolved cases are quarantined. |
| 4. Dataset snapshot | Freeze an immutable, digest-verifiable dataset with source lineage, deduplication, group/time splits, leakage controls, coverage profile, and permitted-use policy. Group splits by source document and document/template family; sealed evaluation sets never enter training, prompt tuning, or qualification. | Proposed CDF snapshot contract; deterministic split and freeze building blocks exist in the reference workspace. See [Chapter 10](10-dataset-engineering-lineage.md). |
| 5. Training build | Build a candidate from pinned base model, tokenizer, dataset digest, task/ontology versions, code/environment, configuration, and seed. Treat fine-tuning as a reproducible build, not an online update. | Proposed CDF orchestration around existing training tooling. See [Chapter 12](12-fine-tuning-methods.md) and [Chapter 13](13-knowledge-distillation.md); the recorded QLoRA PoC in this series is a controlled experiment, not a client CDF loop. |
| 6. Independent evaluation | Evaluate candidate, baseline, and current production model on the same protected benchmark plus a rolling/new-template holdout, with field, evidence, abstention, regression, and operational gates. Keep the sealed evaluation set isolated from training and feedback; exclude any feedback derived from evaluation items. | Proposed CDF candidate evaluation; evaluate against the frozen gold set plus a holdout, not training documents. See [Chapter 14](14-evaluation-and-error-analysis.md). |
| 7. Promotion and rollback | Register an immutable release manifest, then promote through shadow/canary and application release assignment. Rollback reassigns the prior release; it does not edit weights in place. | Proposed model registry, canary, and application-assignment layer. See [Chapter 15](15-model-registry-release-management.md). |
| 8. Continuous feedback | After bootstrap, run SLM-first; call the frontier teacher only on errors, uncertainty, novel or high-risk cases, and sampled shadow/audit traffic. Cluster repeated failures; use scheduled, dataset-driven, or operator-triggered builds. | Proposed future production-feedback stage. See [Chapter 16](16-inference-routing-fallback-economics.md) and [Chapter 17](17-drift-and-periodic-learning.md). |

### A worked insurance candidate-matching disagreement

The continuous-record stages can be illustrated with the synthetic packet `doc-00421`, page 1 table `p1-t1`. The task contract selects the **Commercial General Liability** row for `coverageLimit`. The candidate SLM and the teacher receive the same normalized evidence and task version, but return different rows:

```json
{
  "recordId": "dual-00421-coverageLimit-001",
  "documentId": "doc-00421",
  "sourceSha256": "9b1e...c72a",
  "task": "policy-field-extraction@2.1.0",
  "ontologyRelease": "insurance-core:2026-04",
  "input": {
    "page": 1,
    "tableId": "p1-t1",
    "normalizedEvidence": "COVERAGE LIMITS: Commercial General Liability | USD 2,500,000; Property Damage | USD 500,000"
  },
  "candidate": {
    "model": "policy-slm@4.2.0",
    "promptVersion": "extract-policy-fields@3.1.0",
    "status": "FOUND",
    "value": {"amount": 500000, "currency": "USD"},
    "evidence": [{"tableId": "p1-t1", "row": 1, "quote": "Property Damage | USD 500,000"}]
  },
  "teacher": {
    "model": "teacher-large@2026-01-01",
    "promptVersion": "extract-with-ontology@3.2",
    "status": "FOUND",
    "value": {"amount": 2500000, "currency": "USD"},
    "evidence": [{"tableId": "p1-t1", "row": 0, "quote": "Commercial General Liability | USD 2,500,000"}]
  }
}
```

The semantic-diff record describes the disagreement without declaring a winner:

```json
{
  "diffId": "diff-00421-coverageLimit-001",
  "pairedRecordId": "dual-00421-coverageLimit-001",
  "field": "coverageLimit",
  "differenceClasses": ["value", "evidence_row"],
  "severity": "high",
  "summary": "Candidate cites the Property Damage row; teacher cites the Commercial General Liability row.",
  "selectionSignal": "high",
  "correctnessDecision": "not_determined_by_diff",
  "requiredChecks": ["source_span", "table_row_header_binding", "task_selection_rule"]
}
```

The diff says what differs; it does not prove who is right. A later qualification stage would resolve the evidence against the table header and task selection rule. Here the source supports the Commercial General Liability row and the contract selects that row, so a deterministic qualification policy could mark the teacher proposal `VERIFIED` and route the candidate error to rejection or correction, without mandatory human review for this routine case. If the header were missing from the parsed table, the same pair would be `UNRESOLVED` and quarantined rather than guessed. The teacher is not ground truth merely because it is larger: the source evidence and contract do the certifying. If both models happened to agree on the Property Damage row, that agreement would still not make the value correct; the same source, table, and task-contract checks could reject a shared error.

Only after qualification would the record be eligible for an immutable dataset snapshot (a new version, not a rewrite of an existing snapshot), a reproducible training build, independent evaluation against the frozen gold set plus a rolling holdout, and, if gates pass, a registered release with canary assignment and rollback. Those downstream actions are illustrative target behavior, not claims about the first implementation increment.

Key design rules for the diff and qualification components:

- **Provider- and model-neutral diff.** The semantic-diff engine compares outputs against versioned task contracts, evidence references, and typed values; it must not encode assumptions about a particular teacher vendor, model family, or prompt style.
- **One input, two paths.** Both models receive the same normalized input, contract version, and evidence; changing one path's input invalidates the comparison.
- **Failure isolation and idempotency.** A provider failure or timeout must not create a misleading comparison record; retries reuse an idempotency key and do not create duplicate logical records.
- **Continuous data, bounded weight changes.** Feedback and paired records accrue continuously; model weights change only through a reproducible build with an independent evaluation and rollback path.

The chapter's existing research evidence and recorded examples remain the evidence for the individual mechanisms. CDF is the integration architecture that shows how they compose; its implementation status should be reported stage by stage rather than inferred from the presence of the design. Automated qualification and promotion remain proposed future stages until independently demonstrated; the first implementation increment remains dual inference and semantic-diff recording.

## Measuring whether feedback actually helps

Measure the review system, the data, the verifier, and the model separately.

| Layer | Metric | What it tells you |
|---|---|---|
| Review operations | Review rate, median review time, escalation rate | Human workload and routing quality |
| Annotation quality | Inter-reviewer agreement, adjudication rate, correction reversal rate | Stability of the label process |
| Data quality | Gold share, silver acceptance precision, duplicate rate, leakage checks | Reliability of training inputs |
| Verifier | Precision/recall by error class, calibration, false-accept rate | Whether automation safely filters candidates |
| Extraction model | Exact/normalized field F1, evidence support, scope preservation | Whether the task improved |
| Decision behavior | Abstention recall, conflict handling, high-risk false positives | Whether the system routes uncertain cases correctly |
| Operations | Cost/document, p95 latency, throughput, memory | Whether the adaptation is deployable |

Useful derived measures include:

```text
Correction yield =
  adjudicated training-eligible corrections / reviewed candidates

Verifier precision =
  truly valid accepted candidates / all verifier-accepted candidates

Review burden =
  total reviewer minutes / 1,000 processed documents

Error recurrence =
  previously corrected error patterns reappearing / evaluated opportunities
```

These metrics need precise denominators and sampling policies. For example, correction yield can appear to improve merely because the system routes only easy documents to review. Always report review-rate and slice coverage alongside it.

### A release gate example

The thresholds below are illustrative policy values, not reported research results.

| Gate | Example requirement |
|---|---:|
| Overall field F1 | No regression against baseline |
| Evidence support | At least 0.95 |
| High-risk false-positive rate | At most 0.01 |
| Ambiguous-case abstention recall | At least 0.90 |
| Schema-valid output rate | At least 0.999 |
| New-template holdout | No material regression |
| Training lineage | 100% of rows trace to eligible events |

The test set remains frozen. If a test error motivates a new training example, create a new development example from an independent source or wait for a future holdout. Never train on the same evaluation item and then report the unchanged test score as independent evidence.

## Verification and review

Treat the loop as verified only when each link is testable:

1. A reviewer correction can be replayed from the exact source version, task contract, ontology release, and evidence references; changing the source digest invalidates the event.
2. A feedback event never enters training before rights, authority, consistency, and split checks record a pass; a `REJECT` or `NEEDS_ADJUDICATION` event is excluded.
3. Derived SFT, critique, preference, and verifier rows all resolve to one source review event and one dataset version; they are not counted as independent annotations.
4. The verifier's precision, recall, and calibration are measured by error class on a frozen, independent sample; a model that judges its own output is not treated as independent.
5. A candidate model is compared with the baseline on the frozen gold test plus a new-template or temporal holdout; hard gates on evidence support and high-risk false positives block promotion even when overall F1 improves.
6. Rollback to the previous bundle is tested before any feedback-derived candidate receives production traffic.

**Expected outcome:** an auditor can reconstruct why a specific correction became a training example and why the resulting candidate was promoted, without re-reading the whole experiment log.

## Common mistakes and trade-offs

| Failure mode | Why it happens | Control |
|---|---|---|
| Reviewer correction becomes an unqualified gold label | Reviewer lacks authority or source is ambiguous | Role-bound decisions, adjudication, evidence requirement |
| Teacher errors propagate to the student | Pseudo-labels are treated as truth | Gold audit sample, verifier precision measurement, uncertainty filtering |
| Model judges reward fluent but unsupported answers | Judge criterion is underspecified | Evidence-first rubric, deterministic checks, human audit |
| Multiple agents agree for the same wrong reason | Correlated model families/prompts | Diversity, external evidence, gold calibration |
| Preference data teaches the wrong trade-off | Criterion is vague or conflicts with task policy | Criterion-specific preferences and hard constraints |
| Training data leaks from evaluation | Review queues include test failures | Grouped split manifests and event-level exclusion |
| Self-training reinforces model blind spots | Model generates and validates its own labels | Independent verifier and conservative threshold |
| Online updates cause forgetting | Adapter updates are applied without regression tests | Offline batches, replay data, frozen regression suite |
| Review guidelines change silently | Domain definitions evolve without versioning | Versioned guidelines and relabelling policy |
| More feedback increases cost without improving quality | Low-value or duplicate cases are reviewed | Active-learning coverage and correction-yield analysis |

## Recommended adoption path for domain-specific SLMs

For a document-processing team, use the following order:

1. **Human correction with active-learning selection.** Establish trustworthy labels and learn which errors matter.
2. **Teacher–student pseudo-labeling.** Expand coverage after guidelines and evaluation are stable.
3. **Deterministic and ontology-based automatic review.** Filter errors that can be checked reliably without another model.
4. **Verifier-guided critique and correction.** Train on confirmed error explanations when repeated error patterns justify it.
5. **Preference optimization.** Add only when the team can collect defensible chosen/rejected comparisons and has a measurable ranking objective.
6. **Multi-agent critique or test-time adaptation.** Treat as advanced research until domain-specific verifier quality and operational safety are demonstrated.

This ordering minimizes the chance of automating a poorly defined task. It also makes the economics measurable: first learn the error distribution, then decide which feedback mechanism is worth the additional complexity.

## Exercises with expected outcomes

1. **Turn a correction into an eligible training record.** Use the flood-exclusion example in the worked insurance example above. Create a review event with the source digest, task version, ontology version, reviewer role, correction, and evidence references; mark it provisional; add an adjudication decision and a rights check; produce one SFT row and one critique-correction row; and explain why the two derived rows are not independent annotations. **Expected outcome:** both rows resolve to one immutable review event and one source revision; neither enters training before adjudication.

2. **Design an independent verifier.** For the `coverageLimit` field, define a schema check, an evidence-containment check, a table-row binding check, an ontology or business-rule check, and a model-judge rubric for ambiguous table layouts. Create at least five positive and five negative examples, and measure verifier precision and recall by error class. **Expected outcome:** the report identifies which checks are deterministic and which require semantic judgment; no single confidence score is presented as proof of correctness.

3. **Compare adaptation objectives.** Construct a small dataset with 20 adjudicated corrected extractions, 20 critique-correction examples, and 20 preference pairs with a named criterion. Train or simulate the data preparation for SFT and preference optimization while keeping the same base model, split, and evaluation suite. **Expected outcome:** a comparison report that identifies the supervision signal, training-data count, lineage, evaluation metrics, and limitations for each objective. If training is not run, label the result design-only rather than executed.

4. **Audit a self-training proposal.** A team proposes to generate 10,000 predictions, ask the same model to score them, and fine-tune on the highest-scoring 20%. List the failure modes and redesign the proposal with independent evidence, a calibrated verifier, a human audit sample, a frozen holdout, and rollback criteria. **Expected outcome:** a documented decision on whether the proposal is safe enough for an offline experiment. It must not update the production model directly.

## Summary

Feedback-driven adaptation is not one algorithm. It is a family of controlled learning loops:

- human correction supplies direct supervision;
- active learning selects the most valuable cases;
- teacher–student distillation expands labels at scale;
- verifier-guided critique teaches error detection and repair;
- multi-agent review can improve critique quality when reviewers are genuinely diverse;
- preference optimization learns comparative quality judgments;
- verifier-driven pseudo-labeling supports selective adaptation but carries self-training risks.

The reliable unit of learning is not a user click or a model score. It is a **versioned, evidence-linked, authority-qualified feedback event** that has passed eligibility checks and is traceable into a dataset, training run, evaluation report, and release decision.

For domain-specific document SLMs, the recommended baseline is human correction plus deterministic evidence and ontology validation, followed by offline SFT and independent evaluation. More automated methods should be introduced only when their verifier quality, data lineage, and regression controls are measurable. Client Domain Fine-Tuning (CDF) turns that loop into model CI/CD: dual inference and semantic diff continuously capture disagreement, while qualification, immutable snapshots, reproducible builds, independent evaluation, promotion/rollback, and production feedback remain controlled stages; only the first paired-record increment is planned, not claimed as implemented here.

## References

- [RES-STRUCTURED-IE-2024] Dagdelen, J. et al. “Structured information extraction from scientific text with large language models.” *Nature Communications* 15, 1418 (2024). https://doi.org/10.1038/s41467-024-45563-x
- [RES-DOCUSIGN-SLM] Docusign AI Team. “How a Small Model Learned to Do a Large Model’s Job at Docusign’s Scale.” Vendor engineering case study. https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale
- [RES-SCORE-2024] Zhang, Y. et al. “Small Language Models Need Strong Verifiers to Self-Correct Reasoning.” *Findings of ACL 2024*, 15637–15653. https://aclanthology.org/2024.findings-acl.924/
- [RES-MULTICRITIQUE-2025] Lan, T. et al. “Training Language Models to Critique With Multi-agent Feedback.” *Findings of EMNLP 2025*, 1474–1501. https://aclanthology.org/2025.findings-emnlp.78/
- [RES-SIPF-2025] Chen, K., Wang, J., and Zhang, X. “Learning to Reason via Self-Iterative Process Feedback for Small Language Models.” *Proceedings of COLING 2025*, 3027–3042. https://aclanthology.org/2025.coling-main.203/
- [RES-REFINE-JUDGE-2025] Cayir, D. et al. “Refine-n-Judge: Curating High-Quality Preference Chains for LLM-Fine-Tuning.” arXiv:2508.01543 (preprint). https://arxiv.org/abs/2508.01543
- [RES-VDS-TTT-2025] Moradi, M. M. et al. “Continuous Self-Improvement of Large Language Models by Test-time Training with Verifier-Driven Sample Selection.” arXiv:2505.19475 (preprint/submission). https://arxiv.org/abs/2505.19475
- [RES-MADP-2026] Gosmar, D. and Zenezini, G. “MADP: A Multi-Agent Pipeline for Sustainable Document Processing with Human-in-the-Loop.” arXiv:2605.17159 (preprint). https://arxiv.org/abs/2605.17159
- [RES-DATA-CENTRIC-SLM-2025] “Data-Centric Fine-Tuning of Small Language Models for Automatic Extraction of Technical Requirements.” *IEEE Access* 13 (2025), 135301–135315. https://doi.org/10.1109/ACCESS.2025.3591739

