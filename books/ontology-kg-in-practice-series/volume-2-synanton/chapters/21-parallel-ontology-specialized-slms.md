# Parallel Ontology-Specialized SLMs and Evidence-Gated Semantic Fusion

## Learning objectives

After this chapter, you should be able to:

- distinguish prompt ensembles, multi-agent LLM systems, and parallel domain-specialized small language models (SLMs);
- explain what recent ontology-aware and evidence-first multi-model research establishes—and what it does not;
- design specialist extraction passes that share a versioned ontology but retain independent provenance;
- specify an evidence-gated integration layer that aligns candidates without treating agreement as proof;
- preserve implicit references, contradictions, and unresolved ambiguity; and
- evaluate the architecture against a single-SLM baseline under an explicit compute budget.

**Prerequisites:** Chapters 4–7 and 19. This chapter is a **design-only research proposal**. The cited publications report their own systems and results; the parallel SLM architecture and benchmark below have not been implemented or evaluated in this book.

## 1. The problem: one interpretation is not enough

A single domain-tuned SLM is a useful first step. It can learn a domain vocabulary, the ontology's preferred concepts, and the output contract. Routing an application request to that model is an application-level specialization strategy. It does not, by itself, address the fact that a document can require several different kinds of semantic work.

Consider this short synthetic passage:

> Northstar Mutual issued policy P-204 to Alder Farms in March. The schedule lists frost protection for the east orchard, subject to a 10% deductible. It does not extend to the west parcel. That restriction was added by Endorsement E-9, which took effect on 1 April.

A useful interpretation requires more than detecting named entities. The system must identify the policy, insurer, policyholder, properties, coverage, deductible, exclusion, and endorsement; connect the right relations; resolve “That restriction” to the west-parcel exclusion; and distinguish the policy's March issue date from the endorsement's April effective date. The relevant evidence is distributed across sentences. A local extraction pass can miss a cross-sentence dependency or attach a relation to the wrong entity.

A single model can be prompted repeatedly for entities, relations, context, and references. That creates prompt diversity, but the passes still share the same model parameters and may share systematic errors. A multi-agent framework can distribute roles across agents, but “agent” does not necessarily mean a separately trained or independently behaving model. Neither approach automatically yields independent evidence.

The research question is therefore narrower than “do multiple models perform better?”:

> Can several ontology-specialized SLMs produce complementary, independently traceable semantic proposals that a deterministic, evidence-gated integration layer can combine more precisely than a single SLM, at a comparable total inference-compute budget?

The word *independent* must be treated as an empirical property. Separate prompts, processes, or model names do not prove independent errors. Measure overlap and error correlation on a shared adjudicated set.

## 2. Related research: what is already established

The literature has explored important parts of this design. It would be inaccurate to present multi-prompt extraction, ontology-guided multi-agent construction, or evidence-first multi-model fusion as new in themselves. The proposed research contribution is the particular combination of small domain-specialized models, task-specific parallel passes, explicit evidence gating, and compute-controlled evaluation.

### 2.1 Ontology-Aware Prompting for Knowledge Graph Construction from Text

Tiwari et al. describe an ontology-aware multi-prompt framework for RDF triple extraction [RES-OAKG-2026]. It produces candidates through complementary prompting strategies and applies a hierarchical validator. Its filters use prompt agreement with textual anchoring, explicit evidence spans with weighted evidence scoring, and a surface-grounding fallback. The target ontology supplies canonical predicates and domain/range descriptions.

This work is especially relevant to the principle that agreement is not enough: agreement is paired with textual anchoring, while other candidates can be assessed through evidence spans. The paper reports results on Text2KGBench across DBpedia-WebNLG and Wikidata-TekGen, spanning 29 ontologies.

**Boundary:** this is a multi-prompt framework, not evidence that four independently fine-tuned SLMs outperform one specialist. The paper itself notes that its validator does not perform exhaustive OWL reasoning or full logical consistency checking. Its results should not be described as proof of the architecture proposed here.

### 2.2 MOIE-KG: ontology-guided multi-agent construction

Liu et al. introduce MOIE-KG for knowledge-graph construction from long documents [RES-MOIE-KG-2026]. Six agents coordinate through shared document-level state: coordinator and memory, global information, ontology control, entity extraction, relation extraction, and verification and repair. The ontology acts as a semantic intermediate representation, with document-level type projection and controlled type promotion in the open-ontology setting.

The paper reports fixed- and open-ontology experiments across four datasets. In its open-ontology setting, it reports semantic containment rate (SCR) of 86.95%, entity fidelity (EF) of 94.32%, and relation fidelity (RF) of 90.37%. These are the paper's task-specific metrics and must not be relabelled as Ontony precision or as results for small specialist models.

**Boundary:** MOIE-KG strongly motivates shared document context, ontology control, and feedback between extraction and verification. Its six agents are functional roles; the paper does not establish that each role is an independently fine-tuned SLM with an explicit equal-compute comparison.

### 2.3 SEER: multi-agent claim extraction and attribution

Fadda et al. present SEER, a framework for extracting attributed claims from news articles and constructing a knowledge graph grounded in an extension of the News Classification Ontology [RES-SEER-2026]. Its Multi-Agent Ensemble targets the challenges of claim identification and attribution in journalistic text. On manually annotated data from four news domains, the authors report 78.22% Macro F1 and outperform ten alternative single-model LLM-based agents on their claim-extraction task.

SEER is relevant because attribution is a semantic relation, not merely a named-entity label. It also demonstrates the value of evaluating multi-agent extraction against single-model alternatives on annotated data.

**Boundary:** the reported result is specific to SEER's data, ontology, task, and comparison. It is not a result for SLMs, general ontology extraction, or the architecture proposed here.

### 2.4 Evidence-first multi-LLM dependency modeling

Nurjahan et al. describe an evidence-first multi-LLM framework for auditable critical-infrastructure dependency modeling [RES-EVIDENCE-FIRST-2026]. Multiple open-weight models independently propose entities and dependencies; subsequent stages separate evidence verification, ontology grounding, entity resolution, dependency alignment, validation, fusion, and human review. Unresolved states and provenance are preserved rather than collapsed into one confidence score.

A particularly useful finding is that cross-model overlap is lower for dependencies than for entities. This warns against assuming that a majority vote will reliably recover relations. Models may produce complementary candidate relations, and the absence of agreement does not imply that a well-supported relation is false.

**Boundary:** this is a recent arXiv preprint, not a peer-reviewed benchmark result. Its infrastructure domain and evaluation should be considered on their own terms. It supports the design pattern, not a claim that the proposed Ontony SLM experiment has already succeeded.

### 2.5 Synthesis

| Research direction | Contribution relevant here | What it does not establish |
|---|---|---|
| Ontology-aware multi-prompt extraction | Prompt diversity plus staged grounding and validation | Independent specialist SLM benefits |
| MOIE-KG | Shared document state, ontology control, specialized agent roles, verification feedback | Equal-budget SLM ensemble superiority |
| SEER | Multi-agent claim extraction and attribution evaluated against single-model agents | General ontology extraction or SLM performance |
| Evidence-first multi-LLM modeling | Separate evidence, ontology, identity, validation, fusion, and review states | A complete Ontony-compatible SLM architecture |

Taken together, these works motivate a controlled experiment. They do not remove the need for one.

## 3. Proposed architecture

### 3.1 Shared ontology, separate semantic responsibilities

The proposed system sends the same source document, document context, ontology version, and task contract to several specialized SLM passes. Each pass has a bounded responsibility:

| Specialist | Primary task | Expected output |
|---|---|---|
| Entity specialist | Detect entity mentions, types, aliases, and candidate identities | Mention and entity proposals with evidence |
| Relation specialist | Propose ontology predicates between grounded mentions | Subject–predicate–object proposals with relation evidence |
| Context specialist | Capture qualifiers, polarity, modality, attribution, time, conditions, and exceptions | Context frames and scoped qualifiers |
| Reference specialist | Resolve pronouns, nominal anaphora, ellipsis, and cross-sentence references | Candidate antecedents, links, and unresolved alternatives |

The specialists share the *same ontology release*, but they do not share one mutable answer. Their proposals remain separately attributable to model revision, adapter or fine-tuning revision, prompt, decoding configuration, task contract, and source spans.

The four roles are an initial decomposition, not a claim that four models are optimal. The reference-resolution pass is important because entity mentions are not always explicit in the sentence containing a relation. For example, “That restriction” in the sample passage refers back to the exclusion of the west parcel. A benchmark that contains only sentence-local names would fail to test this capability.

### 3.2 Processing flow

```text
                         Source document
                               |
             Shared context + ontology + task contract
                               |
          +--------------------+--------------------+
          |                    |                    |
     Entity SLM           Relation SLM         Context SLM
          |                    |                    |
          +--------------------+--------------------+
                               |
                        Reference SLM
                               |
                 Independent proposal JSONL
                               |
                 Deterministic integration layer
                               |
       +-----------------------+-----------------------+
       |                       |                       |
  Evidence gate          Ontology checks         Identity alignment
       |                       |                       |
       +-----------------------+-----------------------+
                               |
                Contradiction and scope analysis
                               |
          +--------------------+--------------------+
          |                    |                    |
       Accepted            Ambiguous             Rejected
       proposals            proposals             proposals
          |                    |
          +----------+---------+
                     |
             Human review queue
                     |
        Versioned accepted assertions and provenance
```

The flow is a proposal architecture, not a description of a currently deployed Synanton pipeline. The integration layer is deliberately not another free-form model that rewrites all outputs into a fluent answer. It is a structured processor with explicit acceptance rules. A model may assist with a bounded review task, but it cannot silently override evidence, ontology, or policy checks.

### 3.3 Proposal contract

A candidate should be represented as a structured record, for example JSONL. The following is a conceptual contract, not a claim about an existing Ontony schema:

```json
{
  "proposal_id": "p-rel-0007",
  "document_id": "doc-204",
  "ontology_version": "insurance-ontology@v1",
  "task": "relation",
  "model": {
    "family": "small-instruct-model",    "revision": "immutable-model-revision",
    "adapter_revision": "immutable-adapter-revision",
    "prompt_version": "relation-v3"
  },
  "subject_mention_id": "m-policy-1",
  "predicate_iri": "ontony:policy_has_exclusion",
  "object_mention_id": "m-exclusion-1",
  "polarity": "positive",
  "modality": "actual",
  "evidence": [
    {
      "start": 0,
      "end": 61,
      "quote": "Northstar Mutual issued policy P-204 to Alder Farms in March."
    },
    {
      "start": 62,
      "end": 148,
      "quote": "The schedule lists frost protection for the east orchard, subject to a 10% deductible."
    },
    {
      "start": 149,
      "end": 187,
      "quote": "It does not extend to the west parcel."
    },
    {
      "start": 188,
      "end": 233,
      "quote": "That restriction was added by Endorsement E-9"
    }
  ],
  "reference_basis": {
    "antecedent_mention_id": "m-west-parcel-exclusion",
    "resolution_status": "candidate"
  },
  "status": "proposed"
}
```

The example illustrates the information that needs to travel with a proposal. Offsets in this conceptual example are zero-based, end-exclusive code-point offsets into the canonical text. A production contract must define exact offset semantics, text normalization, span encoding, stable mention identifiers, and whether multiple evidence spans are permitted. Offsets must be checked against the canonical source text; a quote that merely looks similar after normalization is not an exact source span. The model revision, adapter, prompt, ontology, and source digest are part of reproducibility, not optional logging.

The record should also preserve alternatives where the model cannot resolve a reference uniquely. A specialist must not turn a candidate antecedent into a fact merely to satisfy a schema.

### 3.4 Evidence-gated semantic fusion

The integration layer processes proposals in stages:

1. **Contract validation.** Parse JSONL; validate required fields, types, identifiers, span bounds, and ontology-version compatibility. Reject malformed records without silent repair.
2. **Mention alignment.** Align mention proposals to canonical source offsets and candidate identities. Preserve multiple candidates when identity evidence is insufficient.
3. **Evidence verification.** Confirm every span exists in the canonical source and supports the particular proposition, including its arguments, predicate, polarity, and relevant qualifiers. Mere co-occurrence of two entity names is not relation evidence.
4. **Ontology validation.** Check class and predicate identifiers, domain/range, permitted relation direction, datatype and cardinality rules where applicable, and relevant constraints. Syntax or SHACL conformance does not prove that the text entails the assertion.
5. **Cross-proposal alignment.** Group proposals that refer to the same candidate assertion, keeping model provenance and evidence spans distinct. Similar surface strings are not sufficient for identity equivalence.
6. **Contradiction and scope analysis.** Detect incompatible polarity, time, attribution, modality, jurisdiction, or entity identity. Two apparently conflicting statements may both be valid under different scopes.
7. **Decision and review.** Accept only proposals that meet the evidence and ontology policy; retain unresolved or conflicting proposals as ambiguous; reject unsupported or structurally invalid proposals with reasons.

A simple acceptance rule is:

```text
ACCEPT only if:
  contract_valid
  AND evidence_span_valid
  AND evidence_entails_this_candidate
  AND ontology_compatible
  AND identity_basis_sufficient
  AND no_unresolved_scope_conflict
```

Agreement between specialists can increase review priority or provide a useful diagnostic. It cannot replace any term in the acceptance rule. A single proposal with strong, direct evidence may be accepted even when other specialists abstain, if the policy permits it. Several agreeing proposals with no adequate evidence must be rejected or held for review.

Evidence is proposition-specific. For a relation, the supporting text must justify the subject, predicate, object, polarity, and scope. If an assertion depends on an antecedent in an earlier sentence, the evidence package should include the relation-bearing span and the antecedent-bearing span, linked through a recorded reference-resolution decision. Evidence spans need not be one contiguous quote, but every span and the reasoning link between them must be auditable.

### 3.5 Preserve uncertainty instead of manufacturing consensus

Use explicit decision states rather than a single confidence threshold:

| State | Meaning | Downstream behavior |
|---|---|---|
| Accepted | Evidence and ontology policy passed | Eligible for governed assertion workflow |
| Rejected | Invalid contract, unsupported proposition, or incompatible ontology use | Retain rejection reason for audit and evaluation |
| Ambiguous | Multiple plausible identities, antecedents, scopes, or interpretations remain | Preserve alternatives; do not write a canonical fact |
| Contradicted | Evidence supports incompatible proposals under apparently matching scope | Keep both evidence paths and route for adjudication |
| Abstained | Specialist did not make a proposal or explicitly declined | Do not interpret absence as a negative fact |
| Review-required | Automated checks cannot settle a material issue | Human adjudication with source evidence |

“Not extracted” is not equivalent to “false.” “Unknown” is not equivalent to “negative.” A contradiction is not resolved by counting models. Where two evidence spans concern different effective periods, sources, or attributed speakers, the integration layer should first test whether the apparent contradiction is only a scope mismatch.

## 4. Relationship to Ontony and the Synanton lifecycle

The proposed architecture fits the semantic-proposal boundary described in this volume. Specialist outputs are candidates, not accepted graph assertions. They should not write directly to canonical graph identity or mutate governed projections.

A target integration should preserve the following separation:

- **Source and evidence layer:** canonical document identity, immutable source text, digests, exact spans, and document-level context.
- **Specialist extraction layer:** independent task proposals with model and prompt provenance.
- **Semantic integration layer:** deterministic alignment, evidence checks, ontology validation, contradiction handling, and explicit acceptance states.
- **Ontology interpretation and review:** versioned mappings, alternatives, rationale, human adjudication, and policy-controlled acceptance.
- **Graph construction and projections:** only accepted, versioned assertions enter the applicable downstream construction and projection workflows.

This boundary is consistent with the distinction between semantic proposals and accepted assertions in the shared editorial contract. It does not imply that the complete end-to-end processing pipeline is already implemented. The current book's repository baselines and experimental status remain those recorded in the evidence ledger; a new research proposal must not silently update implementation status.

### 4.1 Fine-tuning and maintenance

The specialists can initially share a base SLM while using different prompts and adapters. This is a practical way to isolate task specialization from base-model differences. Later experiments can compare separate base models or domain-specialized checkpoints.

Fine-tuning should be treated as a controlled maintenance operation, not as an automatic consequence of every new document. Candidate training records must pass source-rights, evidence, ontology-version, split-isolation, and human-review gates. Accepted outputs are not automatically gold labels. Negative examples require explicit evidence of negation or exclusion; absence of a relation is not a safe negative pair.

The maintenance process should pin the teacher/model revision, training corpus digest, ontology version, adapter, tokenizer, hyperparameters, evaluation set, and resulting artifact. A specialist update can alter the error profile of the whole ensemble, so it requires regression testing against the same frozen benchmark and a check for correlated errors.

## 5. Experimental design

### 5.1 Research questions

- **RQ1 — Precision:** Does evidence-gated fusion improve entity and relation precision over a single specialist SLM?
- **RQ2 — Unsupported claims:** Does it reduce assertions whose evidence is absent, invalid, or insufficient for the exact proposition?
- **RQ3 — Complementarity:** Do specialist passes recover distinct, independently supported information, especially cross-sentence relations and implicit references?
- **RQ4 — Ontology compliance:** Does the integration layer reduce invalid class, predicate, domain/range, and identity assignments?
- **RQ5 — Contradictions and ambiguity:** Does it detect conflicts and preserve unresolved cases instead of forcing a majority decision?
- **RQ6 — Cost:** Are quality gains worth the additional tokens, model execution, energy, memory, and latency?

### 5.2 Experimental arms

| Arm | System | Purpose |
|---|---|---|
| A — Single general SLM | One instruction SLM, one extraction contract | General single-model baseline |
| B — Single specialized SLM | One domain-tuned SLM with the same ontology and evidence contract | Measures the value of domain specialization |
| C — Multi-prompt single SLM | One SLM, multiple extraction prompts, deterministic fusion | Separates prompt diversity from model diversity |
| D — Parallel specialists | Entity, relation, context, and reference SLM passes plus evidence-gated fusion | Tests the proposed architecture |

For the first controlled experiment, use the same base checkpoint for B and D where feasible, with separately trained or prompted task specialists. This isolates task specialization before adding architecture diversity. A later ablation can vary base model families.

### 5.3 Compute-budget fairness

Parallelism can reduce wall-clock latency when resources are available, but it does not make inference compute free. Four SLM calls can consume substantially more total compute than one call, even when they run concurrently. A comparison that reports only elapsed time would reward parallel hardware while hiding the resource cost.

Run two complementary comparisons:

1. **Equal total inference budget:** cap aggregate generated and input tokens, model FLOPs where estimable, accelerator time, and energy. Report all measures rather than pretending tokens are a universal compute unit.
2. **Quality–cost frontier:** measure precision, recall, unsupported assertion rate, and latency at several fixed compute budgets. Report the extra cost required to reach a chosen quality target.

Keep hardware, batch policy, quantization, context limits, decoding settings, document order, and concurrency policy explicit. Report both aggregate resource use and wall-clock latency. If specialist calls use different model sizes or quantization, report those differences rather than treating one token from every model as equal cost.

### 5.4 Dataset and split design

Use a rights-cleared, domain-specific corpus with document-family-disjoint train, development, and sealed test partitions. Avoid splitting adjacent pages, editions, or near-duplicate documents across partitions. Freeze source digests, canonical text, ontology version, expected mention/relation labels, evidence spans, and adjudication guidelines before evaluation.

The benchmark should include:

- direct entity and relation mentions;
- implicit references across two or three sentences, including pronouns and nominal anaphora;
- repeated names and aliases that must not be conflated;- relations whose arguments are separated across paragraphs;
- explicit negative and exclusion statements;
- unknown cases where the text does not resolve a candidate;
- temporal, jurisdictional, attribution, and modality qualifiers;
- genuine contradictions and apparent contradictions caused by scope differences; and
- ontology gaps or near-miss classes that should trigger ambiguity or abstention.

Annotators should record exact evidence spans and explain why those spans entail the candidate proposition. A separate reviewer should adjudicate disagreements without seeing system predictions. The test set remains sealed from prompt tuning and training.

### 5.5 Metrics

| Metric | Definition / reporting requirement |
|---|---|
| Entity precision, recall, F1 | Report mention detection separately from canonical identity resolution |
| Relation precision, recall, F1 | Score the complete subject–predicate–object proposition |
| Unsupported assertion rate | Unsupported accepted assertions divided by all accepted assertions; also report count and evidence failure categories |
| Evidence-span validity | Exact source-span validity, separately from semantic entailment |
| Evidence sufficiency | Propositions with evidence supporting all arguments and qualifiers divided by evaluated propositions |
| Ontology compliance | Valid class, predicate, domain/range, and applicable constraint decisions |
| Contradiction detection | Precision/recall against adjudicated conflict labels; report false conflict rate |
| Ambiguity preservation | Ambiguous cases correctly retained as unresolved, plus forced-resolution error rate |
| Reference resolution | Accuracy by pronoun, nominal anaphora, multi-hop, and ambiguous antecedent category |
| Error correlation | Pairwise overlap and conditional error rates among specialists on the same gold items |
| Cost and latency | Input/output tokens, estimated FLOPs, accelerator time, energy if available, peak memory, p50/p95 latency, and throughput |

Precision must be reported at comparable recall or alongside a precision–recall curve. Otherwise, a system can improve apparent precision by abstaining on nearly every difficult example. Report selective risk against coverage: as the system accepts fewer proposals, how does the error rate change?

For unsupported claims, distinguish at least four failure classes: no source span; span not found in canonical text; span exists but does not entail the proposition; and span supports the core relation but not its polarity, time, attribution, or other qualifier. This decomposition identifies whether improvements come from better extraction, evidence retrieval, or stricter acceptance.

### 5.6 Ablations

Ablate one architectural contribution at a time:

- remove the reference specialist to measure cross-sentence and implicit-reference impact;
- remove the context specialist to measure polarity, modality, attribution, and temporal-scope errors;
- replace specialist models with multiple prompts to measure the value of separate tuning;
- disable evidence gating while retaining ontology checks to measure the contribution of evidence policy;
- disable ontology validation while retaining evidence checks to measure schema-related errors;
- replace evidence-aware fusion with majority voting as a negative control, not as the target architecture; and
- compare same-base specialists with heterogeneous model families to measure model-diversity effects.

The ablations should retain the same source corpus and gold annotations. If removing a specialist also changes the compute budget, report both the raw ablation and a compute-matched comparison.

## 6. Common mistakes, trade-offs, and failure modes

| Risk | Why it matters | Control |
|---|---|---|
| Correlated errors | Specialists may repeat the same unsupported interpretation | Measure conditional error correlation; vary tasks and, later, model families |
| Evidence laundering | One model cites a span that another model treats as proof without checking entailment | Verify every candidate independently against canonical source text |
| False consensus | Several models agree on an interpretation unsupported by the document | Agreement never bypasses evidence gate |
| Entity conflation | Similar labels or aliases are merged without identity evidence | Preserve mention identity separately from canonical entity identity |
| Reference cascade | An incorrect antecedent contaminates several downstream relations | Store candidate antecedents and dependency links; propagate uncertainty |
| Scope collapse | Different dates, speakers, jurisdictions, or modalities look contradictory | Normalize and compare scope before conflict classification |
| Ontology overconstraint | Valid source meaning is forced into the nearest available class | Preserve unmapped proposals and record ontology gaps |
| Ontology drift | Specialists use different ontology or mapping releases | Pin one version per run; reject incompatible proposals |
| Compute inflation | Quality improves only because the system spends more inference | Equal-budget and quality–cost frontier comparisons |
| Hidden abstention | Ambiguous cases disappear from the reported denominator | Report coverage, abstention, and selective risk |
| Training contamination | Test documents or teacher outputs leak into tuning | Family-disjoint splits, immutable manifests, sealed evaluation |

The architecture also introduces operational complexity: multiple model artifacts, prompts, adapters, runtime dependencies, and failure modes must be versioned. A simpler single SLM remains preferable if it meets the target quality at materially lower cost. The experiment is intended to establish that decision, not to justify parallelism in advance.

## 7. Implementation sequence and stop conditions

A staged implementation reduces the risk of building an ensemble before the baseline is trustworthy.

1. **Freeze the single-SLM baseline.** Pin the source corpus, ontology, model, prompt, contract, adapter, and scorer. Establish human-reviewed entity, relation, evidence, and reference-resolution labels.
2. **Create specialist task contracts.** Define JSONL records, exact span semantics, allowed ontology terms, abstention states, and regression fixtures for each role.
3. **Run specialists independently.** Preserve raw outputs and failures. Do not allow one specialist to inspect another specialist's proposed answer during the independence measurement.
4. **Implement deterministic integration.** Add contract checks, span validation, ontology checks, candidate alignment, scope comparison, contradiction detection, and review queues.
5. **Run the compute-controlled benchmark.** Execute all arms against the same frozen test set and publish complete denominators and resource measurements.
6. **Review and reproduce.** Human-adjudicate accepted, rejected, ambiguous, and contradicted samples; rerun from immutable artifacts.

Stop before training or promotion if the evaluation corpus lacks rights approval, family-disjoint splits, exact evidence labels, or a functioning single-SLM baseline. Stop before graph acceptance if any proposal cannot be traced to canonical source evidence or a pinned ontology version. A malformed record must fail closed; no parser repair should convert an invalid generation into a valid model result without recording the transformation.

### 7.1 Verification and acceptance criteria

The following checks define a minimum review gate for a future implementation. They are acceptance criteria for the experiment, not claims that the proposed pipeline is already running:

- **Contract and provenance:** every proposal parses against the versioned task schema and records its source digest, ontology release, model and adapter revisions, prompt version, and specialist role. Invalid or incomplete records fail closed.
- **Evidence integrity:** every cited offset resolves to the exact canonical source text. Reviewers verify that the evidence entails the complete proposition—including subject, predicate, object, polarity, and qualifiers—not merely that the terms co-occur.
- **Implicit-reference coverage:** the evaluation set includes multi-sentence references such as “That restriction,” with the relation-bearing span, antecedent span, and resolution decision independently reviewable. Ambiguous antecedents remain unresolved.
- **Ontology and scope checks:** class and predicate identifiers, domain/range, relation direction, and applicable constraints are checked against the pinned ontology. Time, attribution, modality, and jurisdiction are retained when assessing apparent contradictions.
- **Decision-state accounting:** accepted, rejected, ambiguous, contradicted, abstained, and review-required cases are all counted. Report coverage and selective risk so that abstention cannot make precision appear better by hiding difficult examples.
- **Controlled comparison:** all experimental arms use the same frozen corpus, ontology, gold annotations, and sealed test split. Report aggregate inference cost as well as latency; compare quality at matched budgets.
- **Human review and reproducibility:** reviewers adjudicate a sample from every decision state against the original evidence. A run is reproducible from immutable model, adapter, prompt, data, ontology, and configuration identifiers.

The experiment is ready for a result review only when these checks pass and the single-specialist baseline is reproducible. Any failure affecting source traceability, evidence entailment, ontology compatibility, or split isolation blocks acceptance regardless of model agreement.
 
## 8. Exercises and expected outcomes

1. **Annotate the sample passage.** Identify the entities, relations, qualifiers, and antecedent of “That restriction.”  
   **Expected outcome:** the west-parcel exclusion is linked to the preceding sentence, and the endorsement is represented separately with its effective date.

2. **Design a relation evidence policy.** Explain why a quote containing both entity names may still fail to support a relation.  
   **Expected outcome:** evidence must entail the predicate, direction, polarity, and applicable qualifiers, not merely co-mention the arguments.

3. **Construct a contradiction case.** Write two statements that appear inconsistent but refer to different effective periods or attributed sources.  
   **Expected outcome:** the integration layer preserves both scoped assertions rather than treating them as a direct conflict.

4. **Compare model agreement and evidence support.** Create one case where four specialists agree without support and one where a single specialist provides valid direct evidence.  
   **Expected outcome:** the first case is not accepted; the second can pass if all acceptance checks succeed.

5. **Design a compute-matched comparison.** Specify how the single-SLM and four-specialist arms will be constrained and measured.  
   **Expected outcome:** aggregate inference budget, hardware, tokens, latency, throughput, and quality are reported separately.

## Summary

Parallel ontology-specialized SLMs are a plausible extension of single-model domain routing, but their value is an empirical question. Existing research already demonstrates ontology-aware prompt ensembles, multi-agent ontology-guided extraction, multi-agent claim attribution, and evidence-first multi-model dependency modeling. Those publications motivate the architecture; none should be misrepresented as a completed evaluation of this exact SLM design.

The proposed system assigns entity, relation, context, and reference-resolution responsibilities to parallel specialists that share a pinned ontology and source context. A deterministic integration layer validates contracts, checks exact evidence, verifies ontology compatibility, aligns identities, detects scope-aware contradictions, and preserves ambiguity. Model agreement is a diagnostic signal—not a substitute for textual support.

The decisive experiment compares a single general SLM, a single specialized SLM, a multi-prompt single SLM, and parallel specialists. It measures precision, recall, unsupported assertions, evidence sufficiency, ontology compliance, contradictions, ambiguity preservation, reference resolution, error correlation, latency, and aggregate compute. The multi-SLM architecture is justified only if its quality–cost frontier improves on the single-SLM baseline.

## References

- [RES-OAKG-2026] Tiwari, B., Lopes Oliveira, I., et al. (2026). “Ontology-Aware Prompting for Knowledge Graph Construction from Text.” *Semantic Web*, special issue “Bridging the Gap Between Curated and Induced Semantics.” https://doi.org/10.3233/SSW260009. First published online 15 September 2026.
- [RES-MOIE-KG-2026] Liu, X., Liu, Y., Zhuang, Y., and Hou, W. (2026). “MOIE-KG: A multi-agent framework for ontology-guided open information extraction and knowledge graph construction.” *Knowledge-Based Systems*, 352, article 117109. https://doi.org/10.1016/j.knosys.2026.117109.
- [RES-SEER-2026] Fadda, M., Motta, E., Osborne, F., Reforgiato Recupero, D., and Salatino, A. (2026). “Generating knowledge graphs from news articles via multi-agent claim extraction and attribution.” *Knowledge-Based Systems*, 352, article 116890. https://doi.org/10.1016/j.knosys.2026.116890. Open-access article, CC BY 4.0.
- [RES-EVIDENCE-FIRST-2026] Nurjahan, Mst Eshita Khatun, L. Noureddine, and A. Ali-Gombe (2026). “An Evidence-First Multi-LLM Framework for Auditable Critical-Infrastructure Dependency Modeling.” arXiv:2609.12360. https://arxiv.org/abs/2609.12360. Preprint.
- [ON-REPO] Synanton Ontony repository and the pinned experimental evidence summarized in Chapters 4, 7, and 19. See the repository baseline and evidence-status record in this volume; the proposed architecture in this chapter is not implemented evidence.