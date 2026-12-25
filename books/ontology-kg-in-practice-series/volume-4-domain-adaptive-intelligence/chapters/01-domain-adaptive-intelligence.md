# Domain Adaptive Intelligence: A Systems View

## Learning objectives and prerequisites

After this chapter, you should be able to:

- describe domain-adaptive document intelligence as a governed lifecycle rather than a single fine-tuning job;
- distinguish source evidence, parsed observations, model candidates, validated assertions, silver labels, and gold labels;
- trace one synthetic insurance document from immutable input through candidate generation and human review to an accepted result;
- decide which artifacts must be versioned and which evidence must accompany every output.

Prerequisites are basic software engineering, JSON, APIs, and introductory machine-learning concepts. The examples use the synthetic commercial-insurance packet `doc-00421` reused throughout this volume; none of its data is real.


## Background and source context

**Why it matters.** Most organizations do not start with a research agenda; they start with a backlog of policies, forms, and reports that people read one at a time. A domain-adaptive system tries to make that reading repeatable without pretending a model's guess is automatically correct. The goal is practical: extract the right fields, preserve the page evidence behind them, route uncertain cases to experts, and learn only from reviewed outcomes.

**Where the ideas come from.** The lifecycle combines three traditions. Document-AI engineering focuses on reliably locating information in layouts and forms. Weak supervision and distillation research focuses on turning imperfect signals and larger models into usable training data for smaller models. Risk-management frameworks such as NIST AI 600-1 focus on documented oversight, evaluation, and controlled deployment. Vendor reports from DocuSign and Snorkel describe real-world examples of smaller-model extraction and programmatic data development, but they are vendor-reported cases rather than independent benchmarks [RES-DOCUSIGN-SLM] [RES-SNORKEL-DISTILL] [STD-NIST-GENAI]. The section that follows turns these ideas into a concrete packet trace so the rest of the chapter has a shared reference point.

## Why a lifecycle view matters

A team that equates domain adaptation with "fine-tune a model on our documents" usually discovers too late that it has no stable evidence, no review record, no leakage-safe test set, and no way to compare a new model with the old one. The hard part of document intelligence is not the training command. It is keeping the path from an immutable source page to an accepted business assertion observable and reversible.

Consider a synthetic commercial-insurance request. The input is a three-page policy packet; the desired output is a small set of typed fields with source evidence, explicit uncertainty, and an audit trail. The pipeline has at least six distinct responsibilities:

1. preserve the original bytes and their version;
2. parse pages, tables, checkboxes, and layout without discarding coordinates;
3. define what the requested fields mean with an ontology and task contract;
4. produce candidates with evidence rather than free prose;
5. validate schema, evidence, domain invariants, and policy separately;
6. route accepted, ambiguous, conflicting, and high-impact results to different actions.

The same separation prepares the learning loop: unreviewed predictions are not training truth, teacher outputs are not gold labels, and a deployed model change is an experiment that must beat a frozen baseline on evidence-backed metrics.

## Data trace: one packet from input to accepted result

### Input

`doc-00421` is a three-page synthetic policy packet for Northstar Manufacturing GmbH. A reduced version of the source packet is:

```text
doc-00421 / policy_packet.pdf / sha256: 9b1e...c72a / version: 2026-01-08T10:00:00Z
Page 1 — POLICY SCHEDULE
  Policy Number: PL-2048
  Insured: Northstar Manufacturing GmbH
  Policy Period: 2026-01-01 to 2026-12-31
  Commercial General Liability Limit: USD 2,500,000
Page 2 — ENDORSEMENTS
  Endorsement END-7: Flood damage is excluded for locations outside Zone X.
Page 3 — EXCLUSIONS AND CONDITIONS
  Water damage caused by seepage is excluded unless caused by a sudden pipe burst.
```

The task request is a small contract, not a prompt alone:

```json
{
  "requestId": "req-2026-01-08-001",
  "documentId": "doc-00421",
  "task": "policy-field-extraction",
  "taskVersion": "2.1.0",
  "ontologyRelease": "insurance-core:2026-04",
  "fields": ["policyNumber", "insuredName", "effectivePeriod", "coverageLimit"],
  "evidenceRequired": true,
  "abstentionAllowed": true
}
```

### Intermediate

A parser produces page-level evidence before any model runs. A reduced intermediate record shows page, offsets, bounding box, and text; the exact coordinate convention must be stored with the parser version:

```json
{
  "documentId": "doc-00421",
  "sourceSha256": "9b1e...c72a",
  "parser": {"name": "pdf-layout", "version": "1.4.2"},
  "pages": [
    {
      "page": 1,
      "blocks": [
        {"kind": "heading", "text": "POLICY SCHEDULE", "bbox": [72, 80, 540, 112]},
        {"kind": "field", "label": "Policy Number", "text": "PL-2048", "bbox": [72, 160, 300, 184]},
        {"kind": "field", "label": "Policy Period", "text": "2026-01-01 to 2026-12-31", "bbox": [72, 232, 420, 256]}
      ]
    }
  ]
}
```

The extraction stage turns evidence into typed candidates. It must preserve the original predicted value, span, and status even when later validation changes the disposition:

```json
{
  "candidateId": "cand-00421-policyNumber",
  "documentId": "doc-00421",
  "field": "policyNumber",
  "value": "PL-2048",
  "status": "FOUND",
  "evidence": [{"page": 1, "quote": "Policy Number: PL-2048", "bbox": [72, 160, 300, 184]}],
  "model": {"name": "policy-slm@4.2.0", "taskVersion": "2.1.0", "ontologyRelease": "insurance-core:2026-04"}
}
```

An ambiguous field is a success of the system, not a failure to hide:

```json
{
  "candidateId": "cand-00421-waterDamage",
  "field": "waterDamageCoverage",
  "value": null,
  "status": "CONFLICT",
  "evidence": [
    {"page": 2, "quote": "Endorsement END-7: Flood damage is excluded for locations outside Zone X."},
    {"page": 3, "quote": "Water damage caused by seepage is excluded unless caused by a sudden pipe burst."}
  ],
  "reason": "Endorsement scope depends on location zone not present in the packet",
  "route": "HUMAN_REVIEW"
}
```

### Output

A validated assertion is the only artifact that should flow to a downstream business system:

```json
{
  "assertionId": "as-00421-001",
  "documentId": "doc-00421",
  "sourceSha256": "9b1e...c72a",
  "subject": "policy:PL-2048",
  "predicate": "insurance:effectivePeriod",
  "value": {"start": "2026-01-01", "end": "2026-12-31"},
  "status": "ACCEPTED",
  "evidence": [{"page": 1, "quote": "Policy Period: 2026-01-01 to 2026-12-31"}],
  "validators": {
    "schema": "pass",
    "evidenceSpan": "pass",
    "dateOrder": "pass",
    "policyAuthority": "pass"
  },
  "versions": {"task": "2.1.0", "ontology": "insurance-core:2026-04", "model": "policy-slm@4.2.0"}
}
```

For the same packet, the system produces a compact outcome summary rather than a single accuracy number:

```text
Document doc-00421: 4 requested fields
- FOUND + accepted: policyNumber, insuredName, effectivePeriod, coverageLimit (4)
- AMBIGUOUS/CONFLICT routed to review: waterDamageCoverage (1)
- evidence spans resolved against page 1-3: 5/5
- model version: policy-slm@4.2.0; parser: pdf-layout 1.4.2
- downstream writes: accepted assertions only; review item queued
```

![Figure 1.1 — The domain-adaptive intelligence lifecycle](../../shared/diagrams/build/v4-adaptive-lifecycle.svg)

*Figure 1.1. Source evidence, parsing, contracts, inference, review, dataset engineering, training, registry, production routing, and drift form one governed lifecycle. Source: `shared/diagrams/v4-adaptive-lifecycle.dot`.*

![Figure 1.2 — Chapter-by-chapter artifact hand-offs across Volume IV](../../shared/diagrams/build/v4-artifact-handoffs.svg)

*Figure 1.2. Each artifact is introduced in a named chapter and consumed by later chapters; this map is audited for cross-chapter consistency. Source: `shared/diagrams/v4-artifact-handoffs.dot`.*

## Domain adaptation is not one training run

The lifecycle has four feedback loops that are often confused:

- **Prompt/task loop:** improve instructions or task contracts from review and error analysis.
- **Data loop:** convert reviewed examples into versioned gold or governed silver datasets.
- **Model loop:** fine-tune or distill a smaller model against a frozen baseline, evaluate on held-out gold data, and register the result.
- **Operations loop:** route production traffic, detect drift, escalate uncertain cases, and feed new reviewed examples back into the data loop.

A small model may be the right final serving component, but the system around it is what makes its behavior trustworthy. DocuSign's vendor-reported case and Snorkel's programmatic-labeling material are useful examples of that systems view; they are not universal evidence that fine-tuning works for every document mixture [RES-DOCUSIGN-SLM] [RES-SNORKEL-DISTILL]. NIST AI 600-1 supplies a risk-management vocabulary for deciding which controls, documentation, and human oversight obligations belong around the system [STD-NIST-GENAI].

## Synanton engineering reference model

This volume is the engineering reference for Synanton's domain-adaptive document-intelligence capability: it specifies the contracts, evidence gates, artifact lineage, and human authority required to move from source documents to a promoted specialized model without claiming that a fully integrated production pipeline already exists. The responsibility map below extends Volume II's authority boundaries to the adaptive-learning lifecycle; evidence statuses follow the series labels.

| Reference stage | Synanton responsibility and boundary | Evidence status and non-claims |
|---|---|---|
| Source evidence and parsing | SCEP / Content Extractor: immutable source reference, extraction admission, structural document payloads, canonical text and source coordinates, parser/profile boundaries [CE-REPO] | Implemented/test-backed contracts and Markdown profile at pinned revisions; adapter coverage is uneven and does not establish universal parsing or production service |
| Semantic proposals and contracts | Ontony: strict extraction/ontology interpretation contracts, evidence pins, qualifiers, polarity/modality, abstention, teacher/HITL artifacts, evaluation utilities, offline adapters [ON-REPO] | Implemented/test-backed research utilities; no production extraction service or validated fine-tuning gain; Ontony proposes, it does not auto-promote teacher output to gold |
| Ontology identity and releases | Syntology boundary described in Volume II: canonical ontology identity and release lifecycle; deterministic binding verifies the pinned release used by task contracts | Responsibility/architecture boundary; exact implementation status must be checked against the selected repository revision before making an operational claim |
| Reproducible experiments and datasets | Experiment Factory method: pinned inputs, stage implementations, preserved artifacts, independent gold evaluation, reproducibility reports | Reproducible ingestion/experiment slices exist; the full adaptive insurance lifecycle in this volume remains a synthetic engineering reference until pinned end-to-end evidence exists |
| Model adaptation and promotion | Volume IV contracts: SLM/teacher/review/silver-gold dataset/fine-tune/distill/eval/registry gates; Platform owns model-execution meaning and lineage expectations; GPU Runtime handles physical execution when applicable [SYN-MATURITY] | Reference contracts and synthetic fixtures here; no claim of a deployed Synanton adaptive-model registry or production promotion service |
| Graph, projection, and retrieval | GraphLab G0/G1/V1 and offline Ontony consumer for evidence-bearing research projections [GL-REPO] | G0/G1/V1 and offline adapter implemented/test-backed; canonical construction and full integration are contract/design boundaries; only accepted assertions may cross into graph/projection layers |
| Change impact and operations | Resolutor/Equalix boundaries for impact planning and controlled execution; Volume IV drift/learning-cycle artifacts identify what to retrain or route | Partial/architecture-scoped evidence in Volume II; no automatic retraining from drift signals and no claim of platform-wide temporal/security conformance |

The non-negotiable authority rules for a Synanton implementation are:

1. **SCEP owns evidence, not truth.** Parsed text, coordinates, and extraction runs are evidence inputs; they do not certify a business assertion.
2. **Ontony proposes; acceptance stays separate.** Teacher outputs are silver candidates. They must pass schema/evidence/semantic validation and, for high-impact fields, human authority before becoming gold assertions.
3. **Syntology owns ontology releases.** A task contract pins an ontology release; changing meaning creates a new release and triggers dataset/evaluation impact analysis.
4. **Experiment evidence is pinned.** A model comparison cites dataset version/digest, test-set version, configuration, seed, and environment; a promising demo is not a recorded result.
5. **Accepted assertions only reach graph/retrieval.** GraphLab/Relix/Synquest boundaries must not silently reinterpret or promote unreviewed model outputs.
6. **Promotion is a governance event.** Registry lineage, slice evaluation, approvals, canary, monitoring, and tested rollback are required before production traffic.

The Volume IV contribution is the domain-adaptive learning loop inside that boundary: evidence-preserving parsing, schema-guided extraction, teacher supervision, structured human adjudication, leakage-safe datasets, evaluated specialization, registry promotion, routing, and drift review. The companion `examples/domain-adaptive-insurance/` fixtures make that loop executable at contract level while keeping implemented, proposed, and synthetic evidence distinct.

## Evidence and authority boundaries

Record your evidence class beside claims in a design review:

| Claim or artifact | Example evidence label | What it does not prove |
|---|---|---|
| Public research method | Primary research | Your document distribution or accuracy |
| Vendor case study | Vendor-reported | Reproducibility on your corpus |
| Internal experiment | Recorded or tested result | Generalization beyond its frozen split |
| Proposed task contract | Design-only | Implemented extraction behavior |
| Accepted business assertion | Needs validator + reviewer trace | That every field in the packet is correct |

## Verification and review

Before moving a packet pipeline beyond a prototype, inspect one complete packet and answer:

- Does every non-null field resolve to a quote on the exact source page and bbox?
- Are parser, task, ontology, model, and policy versions recorded together?
- Are `FOUND`, `NOT_FOUND`, `AMBIGUOUS`, `CONFLICT`, and `ABSTAIN` distinct outcomes with distinct routing?
- Is a reviewer correction stored as a new event instead of overwriting the original candidate?
- Are gold evaluation packets excluded from training and prompt tuning?

Expected outcome: a reviewer can reconstruct why each field was accepted, rejected, or sent to review without rerunning the model.

## Implementation notes and failure drill

A minimal repository layout for the lifecycle is small enough to build before choosing a model:

```text
domain-adaptive-insurance/
  data/source/doc-00421.pdf
  data/parsed/doc-00421.json
  contracts/ontology/insurance-core.ttl
  contracts/tasks/policy-field-extraction@2.1.0.yaml
  candidates/doc-00421.jsonl
  reviews/rev-00421-008.json
  datasets/ds-2026-12-22/dataset-card.json
  models/policy-slm/4.2.0/model-card.json
  tests/golden-questions.json
```

Run this failure drill on the first vertical slice:

1. Replace `coverageLimit` evidence with the Property Damage row. Expected: `evidence_does_not_match_requested_coverage_type`, review route, original candidate retained.
2. Change page 3 `Seepage` token confidence to 0.40. Expected: the exclusion candidate becomes `AMBIGUOUS` or enters review, not `FOUND`.
3. Delete the ontology/task version from a candidate. Expected: validator rejects `missingVersionPin`; candidate never reaches production routing.
4. Submit a reviewer correction without evidence. Expected: event rejected because review events must point to evidence used.
5. Change task version from `2.1.0` to `2.2.0` without re-evaluating. Expected: deployment/routing rejects the stale candidate as version-mismatched.

Record the result of each drill in a small test report: input fixture, expected status, actual status, artifact path. The report is the evidence that the lifecycle is implemented rather than described.

## Production and corpus context

The lifecycle is not only a training loop; it runs inside a document system with parsing, retrieval, dispatch and storage. Vendor-engineered pipelines show why separation of concerns matters at millions of documents per day: DocuSign describes CPU/GPU separation, a preprocessing cache, context compression and separate live/bulk queues, while reporting large cost improvements for a tiered pipeline [RES-DOCUSIGN-SCALE-ARCH]. Octus reports per-document fan-out jobs and notes that retrieval quality is capped by ingestion quality [RES-OCTUS-DOC-PIPELINE]. A practitioner series on enterprise document intelligence frames the same problem as four bricks—document parsing, question parsing, retrieval and controlled generation—with deterministic dispatch and typed relational artifacts [RES-TDS-DOC-INTEL]. The 2026 document-parsing survey places these engineering choices in a wider research landscape of modular pipelines versus vision-language models and open robustness/efficiency challenges [RES-DOCPARSING-SURVEY-2026]. Chapter 19 develops the deterministic corpus-scale view; the remaining chapters develop the adaptive model lifecycle. The two are complementary: fix parsing and retrieval first where they are the bottleneck, and train models when evidence shows the residual error is learned rather than structural.

## Engineering decision guide: choosing the intervention

The most expensive mistake in a document-intelligence programme is treating every quality problem as a model-training problem. Before selecting a technique, classify the failure: is the source evidence missing, misparsed, semantically undefined, retrievable but ignored, or genuinely a pattern the model has not learned? The answer determines the cheapest intervention that can work.

| Intervention | What it changes | Best starting point | Typical failure mode | Evidence required |
|---|---|---|---|---|
| Parser or preprocessing repair | Quality and completeness of evidence | Wrong text, missing table header, bad OCR, wrong reading order | Improving average text while still losing high-value fields | Per-page parser traces, table fixtures, coordinate-level review |
| Schema and contract repair | Definition of the task and legal outputs | Ambiguous field meaning, inconsistent nulls, unchecked units | Schema-compliant but semantically wrong answers | Versioned task contracts, negative fixtures, validator results |
| Prompt and instruction design | How a model interprets a bounded task | A capable base model already solves most cases | Prompt drift, brittle examples, overfitting to demonstrations | Frozen prompt version, prompt-only baseline, per-slice scores |
| Retrieval or deterministic dispatch | Which evidence reaches the model | Long packets, many documents, counts, filters, TOC questions | Retrieving plausible but irrelevant pages; hidden keyword failures | Candidate-set recall, citation precision, route audit logs |
| Teacher supervision and distillation | Scale and consistency of training labels | Scarce expert labels; a stronger model performs well on gold samples | Teacher errors copied into silver data; cost runs out of control | Teacher–gold agreement, adjudication sample, teacher version pins |
| Fine-tuning or PEFT | Model behaviour on a stable, well-represented task | Residual errors are learnable and labelled data covers the distribution | Overfitting, catastrophic forgetting, leakage, regression on rare slices | Frozen splits, baseline comparison, slice and calibration results |
| Human review and active learning | Authority for high-impact or ambiguous cases | Risk asymmetry, conflicts, new document types | Reviewer fatigue, inconsistent rubric, feedback loops that launder errors | Review queue metrics, inter-annotator agreement, adjudication log |
| Deterministic rules and constraints | Values that must be exact or auditable | Dates, identifiers, monetary bounds, required fields | Rules proliferate without ownership; stale logic | Rule tests, precedence policy, change history |

A useful ordering principle is **upstream before downstream, evidence before optimization**. If a table header is dropped in parsing, a larger teacher or a better fine-tune cannot reliably recover the relationship between `Commercial General Liability` and `USD 2,500,000`. If the task contract never says which coverage row is requested, the model is being asked to guess a business decision. Repair parsing, contract, and evidence resolution first; then establish a prompt-only or off-the-shelf baseline; then decide whether retrieval, teacher supervision, or training addresses the remaining error distribution.

### Worked lifecycle for `doc-00421`

The continuous insurance example makes the stages and their hand-offs concrete. The same synthetic packet appears in the companion fixtures, so each stage can be inspected without a live model.

| Stage | Input | Implementation activity | Artifact and gate |
|---|---|---|---|
| 1. Intake | `policy_packet.pdf`, declared document family, tenant and request context | Hash bytes, record MIME and page count, register immutable source version, classify packet family | `source.json` with digest and lineage; reject unsupported or corrupt input |
| 2. Parse | Immutable source and parser profile | Route text-layer vs scan per page, run OCR/layout/table reconstruction, normalize text without losing coordinates | `parsed/doc-00421.json` with stage trace; fail or flag pages with missing coverage |
| 3. Define | Policy family, ontology release, business questions | Resolve `coverageLimit` to the intended concept/row, set evidence and status rules, pin task and schema versions | `policy-field-extraction@2.1.0` contract; compatibility tests must pass |
| 4. Baseline | Parsed evidence plus task contract | Run the current specialized SLM and a deterministic baseline; measure field accuracy, evidence support, abstention and latency by slice | Baseline report tied to parser, model and dataset versions; establish the gap before buying complexity |
| 5. Teacher escalation | Baseline candidates below route thresholds | Send only uncertain or conflicting candidates to a teacher with retrieved evidence and the strict output schema | Teacher candidate JSON plus proposal; validator records what is supported and what is still unresolved |
| 6. Human review | Conflicts, high-impact fields, low-confidence spans, sampled accepts | Reviewer sees source page crop, quote, candidate, contract definition and alternate proposals; correction is appended as an event | Adjudication event with reviewer authority, rationale and evidence; high-impact field becomes gold only here |
| 7. Dataset assembly | Reviewed gold, governed silver, rejected candidates and negatives | Group by packet, deduplicate, split by document/entity/time, pin provenance, freeze a manifest | `ds-2027-01-15` manifest and dataset card; leakage and label-eligibility gates must pass |
| 8. Adaptation | Frozen training split and candidate training plan | Start with prompt/contract improvements when they suffice; otherwise run PEFT or distillation with an explicit baseline and budget | Training run record with configuration, seeds, checkpoints and cost; no evaluation data in training |
| 9. Evaluation | Candidate model, frozen gold set and slice policy | Evaluate field metrics, evidence fidelity, calibration, abstention, latency, cost and regressions against the incumbent | Evaluation report with pass/fail gates; failed slices block promotion rather than being averaged away |
| 10. Registry and release | Passing candidate and approvals | Record model card, dataset lineage, code/environment digest, thresholds, canary plan and rollback target | Immutable model version and promotion decision; only approved versions receive production traffic |
| 11. Operate | Live requests, routing policy, review queue and monitors | Route by risk and confidence, cache parse artifacts, escalate uncertain cases, monitor drift and queue health | Service telemetry and audit events; alerts trigger review or rollback, not automatic retraining |
| 12. Learn again | Production errors, new document variants, drift signals and reviewer feedback | Sample and adjudicate a controlled batch, compare new gold against the frozen holdout, propose the next dataset version | Learning-cycle record; retraining is a deliberate release, never an uncontrolled loop |

The table is deliberately explicit about hand-offs. A field does not become gold because a teacher proposed it, a candidate does not become production traffic because its average score improved, and a drift signal does not start training by itself. Each transition has an artifact, a responsible role, and a gate.

### Component responsibilities and interfaces

A practical implementation can begin as one service, but its internal boundaries should already match the lifecycle:

- **Ingestion service:** validates file type, size, malware policy and source permissions; computes the immutable digest; assigns `documentId`; never mutates stored bytes.
- **Parsing service:** turns one source version into a versioned parse manifest, page/block geometry and table objects. It exposes text, confidence and warnings separately; it does not decide semantic correctness.
- **Contract resolver:** loads the pinned ontology release, task contract and output schema; verifies that requested fields, selection rules and evidence requirements agree before inference starts.
- **Inference router:** chooses deterministic lookup, specialized model, teacher escalation or abstention using explicit policies. It records candidate model, parser and policy versions on every decision.
- **Validation service:** runs schema, evidence, semantic and policy validators independently and returns reason codes. It keeps invalid candidates for diagnosis rather than deleting them.
- **Review service:** presents evidence and competing interpretations, captures append-only adjudications, enforces reviewer authority and preserves source version references.
- **Dataset and experiment services:** turn eligible events into immutable datasets and reproducible training/evaluation runs; reject splits that cross packet, entity or time boundaries.
- **Registry and operations:** own model promotion, canary traffic, routing thresholds, rollback and drift monitoring. Operations can reduce exposure immediately without editing the model or dataset.

A minimal configuration file can make the policy explicit and reviewable:

```yaml
# lifecycle-policy.yaml (illustrative)
version: "1.4.0"
document_family: commercial-policy-packet
contracts:
  task: policy-field-extraction@2.1.0
  ontology: insurance-core:2026-04
  output_schema: extraction-result@2.0.0
routes:
  auto_accept:
    allowed_statuses: [FOUND]
    required_validators: [schema, evidenceSpan, dateOrder, domainRange]
    disallow_fields: [waterDamageCoverage]
  review:
    states: [AMBIGUOUS, CONFLICT]
    low_ocr_confidence_below: 0.80
  teacher:
    when: [evidenceSpanFail, low_confidence, unsupported_field]
    max_attempts: 1
  abstain:
    when_no_candidate: true
    require_searched_scope: true
safety:
  gold_requires_human: true
  allow_auto_retrain_from_feedback: false
  production_traffic_requires_registry_stage: production
```

The exact syntax is illustrative; the important property is that routing and authority are configuration with versions, not hidden conditionals scattered through prompt strings.

### Sizing the programme

Before committing to fine-tuning, calculate the evidence and cost budget for each stage. A rough first-pass model is enough to expose unrealistic plans:

- **Label yield:** how many packets per week reach review, what fraction are high-impact, how many reviewer minutes each takes, and what percentage of queue items produce gold labels?
- **Teacher cost:** token or page cost per escalation, fraction of candidates escalated, retry rate, and how many teacher proposals survive evidence validation?
- **Training readiness:** number of independent documents (not just fields), coverage of each slice/field/doctype, and whether labels come from current contract versions.
- **Operational budget:** parse/render cache cost, model latency, escalation rate, review cost per accepted field, and cost of a wrong auto-accept versus a false review.

If a stable prompt and parser solve 85% of fields and review handles the remainder, a fine-tune may still be worthwhile for the remaining 15% only if the residual errors are learnable and repeat at volume. Conversely, if errors cluster in one document family with a broken table parser, training a model on the distorted representation will teach it to reproduce parser artifacts.

### Decision checklist

Use these questions in an architecture review before expanding the system:

1. Which stage owns the failure, and what artifact proves it? Name the page/table/validator trace, not only the final accuracy number.
2. What is the cheapest intervention that can address that failure, and what would its success metric be?
3. Is there a frozen baseline with evidence support and slice metrics, or are decisions being made from a demo?
4. Which outputs require human authority, and how is that authority recorded?
5. Which versions are pinned together on every candidate, dataset and evaluation row?
6. What is the abstention path when the system cannot ground an answer?
7. What is the rollback and monitoring plan if production traffic changes?

The answers form the engineering charter for the rest of the volume. A lifecycle diagram is useful only when each arrow has an interface, an owner and an acceptance gate.

## Common mistakes and trade-offs

- Treating valid JSON as semantic truth: a schema-passing field can still cite the wrong page or wrong definition.
- Training on raw model outputs: unreviewed predictions amplify existing errors and make evaluation meaningless.
- Hiding uncertainty in a single confidence score: `CONFLICT` and `AMBIGUOUS` need different reviewer actions.
- Mixing versions: a late ontology change can invalidate both the dataset and the evaluation history.
- Confusing cost per inference with cost per accepted assertion: review, retries, and downstream correction belong in the calculation.

## Exercises with expected outcomes

1. Write a one-page task charter for `doc-00421` covering fields, evidence rules, status codes, reviewer authority, and acceptance gates. **Expected:** each field has an owner, evidence requirement, and route for failure.
2. Convert the three-page synthetic packet into a candidate table with one intentionally `CONFLICT` field. **Expected:** conflict evidence points to both conflicting spans and never overwrites the first candidate.
3. Draw the four feedback loops on the lifecycle figure and state which artifacts each loop changes. **Expected:** prompt/task, dataset, model, and operational loops are visibly distinct.

## Summary

Domain-adaptive document intelligence is a closed, governed lifecycle: immutable source evidence, structured parsing, explicit ontology and task contracts, evidence-bearing candidates, separate validators, human authority, versioned datasets, measured adaptation, and controlled production routing. The next chapters make each stage concrete while using the same synthetic insurance packet and identifier scheme.

## References

- **[RES-DOCUSIGN-SLM]** DocuSign, "How a Small Model Learned to Do a Large Model's Job at DocuSign's Scale," vendor engineering case study, https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale (retrieved 2026-12-24; vendor-reported).
- **[RES-SNORKEL-DISTILL]** Snorkel AI, "Two approaches to distill LLMs for better enterprise value," vendor research case study, https://snorkel.ai/blog/two-approaches-to-distilling-llms-for-better-enterprise-value/ (retrieved 2026-12-24; vendor-reported).
- **[STD-NIST-GENAI]** NIST, "Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile (AI 600-1)," https://doi.org/10.6028/NIST.AI.600-1 (government framework).
- **[CE-REPO]** Synanton Content Extractor / SCEP, pinned repository baseline recorded in `knowledge-base/repository-status/status.json` (implementation and contract evidence; verify current upstream revision).
- **[ON-REPO]** Synanton Ontony, pinned repository baseline recorded in `knowledge-base/repository-status/status.json` (research utilities and contracts; verify current upstream revision).
- **[GL-REPO]** Synanton GraphLab, pinned repository baseline recorded in `knowledge-base/repository-status/status.json` (G0/G1/V1 and offline adapter evidence; verify current upstream revision).
- **[SYN-MATURITY]** Synanton, "Uniqueness, Strengths, and Comparison," local architecture review document, `synanton/` collection (maturity assessment and research agenda; not deployment evidence).
- **[RES-DOCUSIGN-SCALE-ARCH]** DocuSign AI Team, "Architecting for Millions: How Docusign Processes Contracts at Scale," vendor engineering blog, 2026, https://www.docusign.com/blog/architecting-for-millions-how-docusign-processes-agreements-at-scale (vendor-reported).
- **[RES-OCTUS-DOC-PIPELINE]** Yihnew Eshetu and Jhonatan Acelas, "Inside the document extraction pipeline behind CreditAI," Octus engineering blog, Aug 2026, https://octus.com/resources/blog/inside-the-document-extraction-pipeline-behind-credit-ai/ (vendor-reported).
- **[RES-TDS-DOC-INTEL]** Angela Shi and Kezhan Shi, "Enterprise Document Intelligence: A Series on Building RAG Brick by Brick, from Minimal to Corpus scale," Towards Data Science, May 2026, https://towardsdatascience.com/document-intelligence-a-series-on-building-rag-brick-by-brick-from-minimal-to-corpus-scale/ (practitioner series; local snapshot reviewed).
- **[RES-DOCPARSING-SURVEY-2026]** Qintong Zhang et al., "Document Parsing Unveiled: Techniques, Challenges, and Prospects for Structured Data Extraction," arXiv:2410.21169v5, 2026, https://arxiv.org/html/2410.21169v5 (research survey/preprint).
