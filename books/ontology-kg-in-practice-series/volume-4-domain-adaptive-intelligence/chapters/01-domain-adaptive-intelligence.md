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
  "model": {"name": "policy-slm-4.2.0", "taskVersion": "2.1.0", "ontologyRelease": "insurance-core:2026-04"}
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
  "versions": {"task": "2.1.0", "ontology": "insurance-core:2026-04", "model": "policy-slm-4.2.0"}
}
```

For the same packet, the system produces a compact outcome summary rather than a single accuracy number:

```text
Document doc-00421: 4 requested fields
- FOUND + accepted: policyNumber, insuredName, effectivePeriod, coverageLimit (4)
- AMBIGUOUS/CONFLICT routed to review: waterDamageCoverage (1)
- evidence spans resolved against page 1-3: 5/5
- model version: policy-slm-4.2.0; parser: pdf-layout 1.4.2
- downstream writes: accepted assertions only; review item queued
```

![Figure 1.1 — The domain-adaptive intelligence lifecycle](../../shared/diagrams/build/v4-adaptive-lifecycle.svg)

*Figure 1.1. Source evidence, parsing, contracts, inference, review, dataset engineering, training, registry, production routing, and drift form one governed lifecycle. Source: `shared/diagrams/v4-adaptive-lifecycle.dot`.*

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
