# End-to-End Capstone: An Adaptive Insurance Document Service

## Learning objectives and prerequisites

After this chapter, you should be able to:

- assemble the previous chapters into a coherent, evidence-backed document-intelligence service;
- trace one synthetic insurance packet through parsing, candidate extraction, escalation, review, dataset update, training, evaluation, registry, and production routing;
- identify where each stage records evidence, versions, decisions, and failure routes;
- explain the acceptance criteria and limitations of the synthetic capstone without claiming a deployed production system.

Prerequisites are Chapters 1–19; Chapter 19 provides the deterministic dispatch and corpus-scale pipeline complement to this model-adaptation lifecycle. The capstone uses the synthetic packet `doc-00421`, policy `PL-2048`, and model identifiers introduced earlier; no real insurer or customer data is involved.


## Background and source context

**Why it matters.** Individual chapters show pieces of the puzzle: parsing, contracts, extraction, teacher supervision, human review, datasets, fine-tuning, evaluation, registry, routing, drift, and security. The capstone brings them together on one synthetic insurance packet so a reader can see how the pieces hand evidence and versions to one another—and where an implementation must stop rather than guess.

**Where the ideas come from.** The capstone is an engineering reference for Synanton's domain-adaptive document-intelligence capability, bounded by the Synanton component responsibilities recorded in Volume II [CE-REPO] [ON-REPO] [GL-REPO] [SYN-MATURITY]. It is also informed by vendor-reported small-model and distillation practice from DocuSign and Snorkel [RES-DOCUSIGN-SLM], model-registry concepts from MLflow [DOC-MLFLOW-REGISTRY], and risk-management guidance from NIST AI 600-1 [STD-NIST-GENAI]. It intentionally remains a synthetic design and verification exercise, not a claim of deployed production behavior.

## Service scope and boundary

The capstone is an **adaptive commercial-insurance document service** that processes synthetic policy packets and endorsements. It has four business outputs:

1. accepted, evidence-backed policy fields;
2. review tasks for ambiguous or conflicting fields;
3. versioned gold/silver datasets and candidate model releases;
4. a governed production routing policy with rollback.

It explicitly does **not** claim to have executed a production Synanton pipeline, prove legal compliance, or generalize benchmark numbers to real insurers. It is an engineering design and verification trace. The overall lifecycle and evidence-first design draw on the same principles discussed earlier, including vendor-reported small-model practice and risk-management guidance [RES-DOCUSIGN-SLM] [STD-NIST-GENAI].

## Data trace: one complete service cycle

### Input

A policy packet and request enter the service with an immutable source digest:

```json
{
  "requestId": "cap-2026-12-25-00421",
  "document": {
    "documentId": "doc-00421",
    "filename": "policy_packet.pdf",
    "mime": "application/pdf",
    "sha256": "9b1e...c72a",
    "pages": 3,
    "receivedAt": "2026-12-25T09:00:00Z"
  },
  "task": {
    "name": "policy-field-extraction",
    "version": "2.1.0",
    "ontologyRelease": "insurance-core:2026-04",
    "fields": ["policyNumber", "insuredName", "effectivePeriod", "coverageLimit", "floodExclusion"],
    "evidenceRequired": true,
    "highImpactFields": ["coverageLimit", "floodExclusion"]
  },
  "caller": {"tenant": "northstar-demo", "role": "document-intake-service", "purpose": "policy-onboarding"}
}
```

### Intermediate: parse and evidence

The parser produces page/segment/table evidence and explicit warnings for the scanned page 3:

```json
{
  "stage": "PARSE",
  "documentId": "doc-00421",
  "parser": "pdf-layout-1.4.2",
  "sourceSha256": "9b1e...c72a",
  "status": "PARSED_WITH_WARNINGS",
  "segments": [
    {"segmentId": "seg-p1", "page": 1, "text": "POLICY SCHEDULE ... Policy Number: PL-2048 ... Policy Period: 2026-01-01 to 2026-12-31 ... Commercial General Liability | USD 2,500,000"},
    {"segmentId": "seg-p2", "page": 2, "text": "ENDORSEMENTS ... Endorsement END-7: Flood damage is excluded for locations outside Zone X."},
    {"segmentId": "seg-p3", "page": 3, "text": "EXCLUSIONS ... Water damage caused by seepage is excluded unless caused by a sudden pipe burst."}
  ],
  "tableEvidence": {"tableId": "p1-t1", "header": ["Coverage", "Limit"], "rows": [{"coverage": "Commercial General Liability", "limit": "USD 2,500,000"}]},
  "warnings": [{"code": "OCR_LOW_CONFIDENCE_TOKEN", "page": 3, "token": "Seepage", "confidence": 0.62}]
}
```

### Intermediate: candidate extraction and validation

The specialized model extracts candidates with evidence and status. The coverage limit is correctly bound to the table row; the high-impact flood exclusion cannot be resolved automatically:

```json
{
  "stage": "CANDIDATE_EXTRACTION",
  "model": "policy-slm@4.2.0",
  "taskVersion": "2.1.0",
  "candidates": [
    {"field": "policyNumber", "value": "PL-2048", "status": "FOUND", "evidence": [{"page": 1, "segment": "seg-p1", "quote": "Policy Number: PL-2048"}]},
    {"field": "insuredName", "value": "Northstar Manufacturing GmbH", "status": "FOUND", "evidence": [{"page": 1, "segment": "seg-p1", "quote": "Insured: Northstar Manufacturing GmbH"}]},
    {"field": "effectivePeriod", "value": {"start": "2026-01-01", "end": "2026-12-31"}, "status": "FOUND", "evidence": [{"page": 1, "segment": "seg-p1", "quote": "Policy Period: 2026-01-01 to 2026-12-31"}]},
    {"field": "coverageLimit", "value": {"amount": 2500000, "currency": "USD"}, "status": "FOUND", "evidence": [{"page": 1, "tableId": "p1-t1", "row": 0, "quote": "Commercial General Liability | USD 2,500,000"}]},
    {"field": "floodExclusion", "value": null, "status": "CONFLICT", "evidence": [{"page": 2, "segment": "seg-p2", "quote": "Endorsement END-7: Flood damage is excluded for locations outside Zone X."}, {"page": 3, "segment": "seg-p3", "quote": "Water damage caused by seepage is excluded unless caused by a sudden pipe burst."}], "reason": "missing insured location zone; endorsements and seepage exception both relevant"}
  ],
  "validation": [
    {"validator": "schema", "result": "pass"},
    {"validator": "evidenceSpans", "result": "pass", "resolved": 5, "attempted": 5},
    {"validator": "semanticDateOrder", "result": "pass"},
    {"validator": "policyScope", "result": "review", "field": "floodExclusion", "route": "HUMAN_REVIEW"}
  ]
}
```

### Intermediate: teacher escalation and human review

The teacher is called only for the conflict field with a minimized evidence payload. It returns a scoped conflict, not a guessed value:

```json
{
  "stage": "TEACHER_ESCALATION",
  "teacher": {"model": "large-model-x@2026-01-01", "promptVersion": "extract-with-ontology@3.2"},
  "request": {"field": "floodExclusion", "evidenceSegments": ["seg-p2", "seg-p3"], "ontologySubset": ["Endorsement", "Exclusion", "Coverage"]},
  "response": {"status": "AMBIGUOUS", "value": null, "evidence": [{"page": 2, "quote": "Flood damage is excluded for locations outside Zone X."}], "reason": "location zone missing"},
  "validation": {"schema": "pass", "evidence": "pass", "scope": "pass", "disposition": "SILVER_REVIEW"}
}
```

Expert review produces a gold event and clarifies that the packet retains a scope qualifier:

```json
{
  "stage": "HUMAN_REVIEW",
  "reviewEventId": "rev-00421-008",
  "reviewer": {"id": "expert-07", "role": "insurance-expert", "authority": "high-impact-scope"},
  "task": "rt-00421-001",
  "decision": "GOLD_EDIT",
  "value": {"floodExclusion": "EXCLUDED_OUTSIDE_ZONE_X", "locationZone": null},
  "reasonCodes": ["MISSING_LOCATION_ZONE"],
  "evidenceUsed": ["seg-p2#end-7", "seg-p3#seepage"],
  "requiresSecondReview": true,
  "reviewBatch": "review-batch-2026-01-10"
}
```

### Intermediate: dataset update and model learning cycle

The reviewed event enters a candidate dataset version with split/leakage checks; the old frozen test set remains intact, and a new-template holdout is added:

```json
{
  "stage": "DATASET_UPDATE",
  "baseDataset": "ds-2026-12-22",
  "newDataset": "ds-2027-01-15",
  "newGoldEvents": 56,
  "newSilverEvents": 18,
  "split": {"train": 82, "dev": 19, "test": 24, "newTemplateHoldout": 6},
  "leakageChecks": {"policyCluster": "pass", "templateFamily": "pass", "goldTestInTraining": "pass"},
  "frozenOldTest": "ds-2026-12-22/test/gold",
  "trainingRun": {
    "experimentId": "learn-2027-01-15",
    "baseModel": "small-instruct-2@abc123",
    "method": "LoRA",
    "config": {"rank": 16, "alpha": 32, "dropout": 0.05, "seed": 17, "epochs": 3},
    "datasetDigest": "sha256:7e10..."
  }
}
```

### Intermediate: evaluation return and release gate

The evaluation report shows improvement on the targeted slices while retaining a regression check on high-risk false positives:

```json
{
  "stage": "EVALUATION",
  "candidate": "policy-slm@4.3.0-rc1",
  "baseline": "policy-slm@4.2.0",
  "testSet": "ds-2026-12-22/test/gold",
  "results": [
    {"metric": "fieldF1", "baseline": 0.90, "candidate": 0.915},
    {"metric": "evidenceSupport", "baseline": 0.92, "candidate": 0.93},
    {"metric": "highRiskFalsePositiveRate", "baseline": 0.03, "candidate": 0.015},
    {"metric": "newTemplateFieldF1", "baseline": 0.73, "candidate": 0.89},
    {"metric": "evidenceSupportOnFloodExclusion", "baseline": 0.80, "candidate": 0.91}
  ],
  "gateResults": [
    {"gate": "overallF1>=baseline", "result": "pass"},
    {"gate": "highRiskFalsePositiveRate<=0.02", "result": "pass"},
    {"gate": "newTemplate>=0.85", "result": "pass"},
    {"gate": "evidenceSupport>=0.90", "result": "pass"}
  ],
  "decision": "ELIGIBLE_FOR_CANARY"
}
```

Registry promotion records artifact digests, data/model lineage, approvals, canary routing, and rollback:

```json
{
  "stage": "REGISTRY_RELEASE",
  "releaseId": "rel-2027-01-20-policy-slm-4.3.0",
  "model": "policy-slm@4.3.0",
  "artifactDigest": "sha256:...",
  "dataset": "ds-2027-01-15",
  "evaluationReport": "eval-report-2027-01-20-01",
  "approvals": {"model-risk": "approved", "privacy": "approved", "domain-steward": "approved"},
  "routing": {"canaryPercent": 5, "fastPath": "policy-slm@4.3.0", "escalation": ["teacher", "human-review"]},
  "rollback": {"to": "policy-slm@4.2.0", "tested": true}
}
```

### Output

The service returns a response for `doc-00421` plus a routing/review plan:

```json
{
  "responseId": "resp-cap-2026-12-25-00421",
  "documentId": "doc-00421",
  "sourceSha256": "9b1e...c72a",
  "acceptedAssertions": [
    {"field": "policyNumber", "value": "PL-2048", "evidence": ["seg-p1#policy-number"], "validators": ["schema:pass", "evidence:pass"]},
    {"field": "insuredName", "value": "Northstar Manufacturing GmbH", "evidence": ["seg-p1#insured-name"], "validators": ["schema:pass", "evidence:pass"]},
    {"field": "effectivePeriod", "value": {"start": "2026-01-01", "end": "2026-12-31"}, "evidence": ["seg-p1#policy-period"], "validators": ["schema:pass", "evidence:pass", "dateOrder:pass"]},
    {"field": "coverageLimit", "value": {"amount": 2500000, "currency": "USD"}, "evidence": ["p1-t1#row-0"], "validators": ["schema:pass", "evidence:pass", "tableBinding:pass"]}
  ],
  "reviewItems": [
    {"field": "floodExclusion", "status": "CONFLICT", "route": "HUMAN_REVIEW", "reason": "missing location zone", "evidence": ["seg-p2#end-7", "seg-p3#seepage"]}
  ],
  "versions": {"task": "2.1.0", "ontology": "insurance-core:2026-04", "parser": "pdf-layout-1.4.2", "model": "policy-slm@4.2.0", "router": "router-2.1.0"},
  "nextActions": ["queue floodExclusion for expert review", "do not publish floodExclusion assertion until adjudicated"]
}
```

Readable summary for the service operator:

```text
Document doc-00421: 4 accepted fields (policyNumber, insuredName, effectivePeriod, coverageLimit);
all have verified direct evidence. 1 high-impact field (floodExclusion) is CONFLICT due to
missing location zone and queued for expert review. No flood assertion is published.
Model policy-slm@4.2.0; parser pdf-layout-1.4.2; source version 9b1e...c72a.
Evaluation/release loop: synchronized candidate 4.3.0-rc1 canary pending; rollback 4.2.0 ready.
```

![Figure 19.1 — End-to-end adaptive insurance document service](../../shared/diagrams/build/v4-capstone-service.svg)

*Figure 19.1. The capstone connects parse, SLM, teacher escalation, review, dataset, training, registry, production routing, and drift. Source: `shared/diagrams/v4-capstone-service.dot`.*

## Acceptance checklist and limitations

**Acceptance checklist for the synthetic capstone:**

- [ ] Every accepted assertion has source version, evidence span, and validator results.
- [ ] High-impact conflict is routed to review; no assertion is accepted from an unresolved conflict.
- [ ] Candidate and teacher outputs preserve raw evidence and model/prompt versions.
- [ ] Dataset update has version, split/leakage checks, and old frozen test retained.
- [ ] Release uses registry lineage, approvals, canary route, and tested rollback.
- [ ] Security review covers tenant boundary, external teacher, retention, and access controls.
- [ ] Evaluation reports slices, evidence support, abstention/conflict behavior, latency, cost.

**Limitations:** all data and metrics are synthetic; no production deployment or real insurer compliance is claimed; OCR/layout parser versions and model/provider licenses must be verified; the synthetic packet omits location zone, so the capstone's correct behavior is conflict routing, not a guessed flood assertion.

## Implementation notes: replay and release checklist

A capstone replay script should run the flow over fixtures without calling production systems:

1. load `doc-00421` bytes and verify `sha256`;
2. run parser fixture and assert page/table/warning outputs;
3. run candidate extraction fixture and assert field/evidence/status values;
4. run validators and assert `floodExclusion` routes to human review;
5. apply teacher fixture and assert it remains silver/review, not accepted gold;
6. apply reviewer fixture and assert gold event has authority, evidence, reason code;
7. build dataset split fixture and assert leakage checks pass;
8. run evaluation fixture and assert high-risk and new-template gate checks pass;
9. verify registry record includes artifact digest, lineage, approvals, canary/rollback;
10. write a final audit bundle containing only synthetic records and version pins.

Expected replay output should include:

```text
PASS: parsed 3 pages, 1 table, 2 warnings
PASS: 4 accepted fields with resolved evidence; 1 conflict routed to review
PASS: teacher candidate remains silver; no gold assertion without review event
PASS: dataset ds-2027-01-15 split/leakage checks passed
PASS: candidate policy-slm@4.3.0-rc1 gates passed; rollback policy-slm@4.2.0 tested
```

Keep this replay deterministic and independent of external model providers; provider-dependent paths use recorded fixtures with explicit `recorded`/`not rerun` labels. Production deployment still requires real data review, security/privacy approval, and provider/license verification.

## Synanton boundary mapping for the capstone

The capstone trace is a contract-level engineering reference for Synanton's domain-adaptive capability, not evidence that an integrated Synanton deployment exists. Each stage maps to a bounded responsibility:

| Capstone stage | Synanton boundary | Required handoff evidence |
|---|---|---|
| Parse and evidence | SCEP / Content Extractor | Source digest, page/bbox/table evidence, parser version/profile [CE-REPO] |
| Semantic candidate extraction | Ontony extraction/interpretation contracts | Task/ontology version pins, candidate status/evidence, model revision [ON-REPO] |
| Teacher escalation | Ontony teacher/review artifacts; external teacher contract | Prompt/model/prompt version, raw response, validation disposition, silver boundary [RES-DOCUSIGN-SLM] |
| Human adjudication | Domain authority workflow around Ontony artifacts | Reviewer role/authority, reason codes, evidence used, append-only event; no auto-gold |
| Versioned dataset | Experiment Factory / dataset governance | Source/annotation digests, split policy, gold/silver/synthetic eligibility, leakage checks |
| Fine-tune/distill/evaluate | Volume IV engineering contracts; Platform model-execution meaning; GPU Runtime physical execution | Base revision, adapter/config/seed, frozen test set, slice/evidence metrics, gate decisions |
| Registry and promotion | Volume IV registry contract; Experiment Factory reproducibility | Artifact digest, dataset/eval links, approvals, canary config, tested rollback [DOC-MLFLOW-REGISTRY] |
| Graph/projection consumption | GraphLab / Relix boundary | Only accepted assertions with source/revision/interpretation provenance; no automatic promotion of silver or teacher output [GL-REPO] |
| Change/drift learning | Resolutor/Equalix impact and execution boundaries plus Volume IV drift cycle | Drift report, reviewed new examples, dataset version, re-evaluation before promotion |

This mapping deliberately leaves the status of each Synanton component at the evidence level established in Volume II: SCEP/GraphLab offline slices and Ontony utilities have implemented/test-backed pieces, while full integration, canonical construction, production adaptive training, and platform-wide temporal/security conformance are not claimed [SYN-MATURITY]. A real implementation should fail closed at each missing handoff rather than presenting the synthetic trace as deployed behavior.

## Combining deterministic dispatch with the adaptive lifecycle

The capstone can run in two complementary modes that share evidence and version pins. In the **deterministic dispatch mode** (Chapter 19), a question/task is parsed into typed filters, a curated corpus index narrows candidates, tables/TOC/keywords retrieve evidence, and controlled extraction returns typed fields with citations; a count/aggregation question may be answered by SQL over the index, while content questions use cited passages. In the **adaptive lifecycle mode** (Chapters 1–18), reviewed field examples update a versioned dataset, a specialized model is trained/evaluated against frozen gold, and registry/canary/routing controls decide when it serves production traffic. The two modes meet at the accepted-assertion boundary: deterministic parsing and custom-field retrieval can improve coverage and evidence without a new training run, while the learned model handles residual recognition/normalization that survives good parsing and retrieval [RES-TDS-DOC-INTEL] [RES-DOCUSIGN-CUSTOM-EXTRACTIONS]. Vendor architecture examples show how the operational layers can be orchestrated at scale [RES-DOCUSIGN-SCALE-ARCH] [RES-OCTUS-DOC-PIPELINE], and the parsing survey provides the broader method context [RES-DOCPARSING-SURVEY-2026].

## Common mistakes and trade-offs

- Publishing the flood-exclusion assertion despite the missing location zone; the capstone's correct output is a review item, not a guess.
- Letting teacher responses bypass schema/evidence validation or entry into the silver layer.
- Reusing the old frozen test set after adding a new template without a separate holdout and leakage check.
- Promoting a candidate model without registry lineage, approvals, canary routing, and tested rollback [DOC-MLFLOW-REGISTRY].
- Treating synthetic improvement as evidence of real-world production accuracy.

## Exercises with expected outcomes

1. Add a missing location-zone page to the synthetic packet and rerun the trace. **Expected:** the flood exclusion evidence now supports a scope-qualified value or a narrower review item; neither unstructured guessing nor silent acceptance occurs.
2. Introduce a stale-source test by changing the pinned `sourceSha256` after candidate extraction. **Expected:** evidence validation fails, the candidate is quarantined, and no assertion is published.
3. Add a second reviewer to `floodExclusion` with a different decision. **Expected:** disagreement is stored as a review event requiring adjudication; neither label silently overwrites the other.

## Summary

The capstone ties together immutable evidence, multimodal parsing, versioned ontology/task contracts, evidence-bearing extraction, teacher escalation, structured expert review, leakage-safe datasets, measured fine-tuning/distillation, registry release, routing, drift, and security controls. Its purpose is to show how each intermediate artifact makes the next decision inspectable—not to present an unverified production system.

## References

- **[RES-DOCUSIGN-SLM]** DocuSign, "How a Small Model Learned to Do a Large Model's Job at DocuSign's Scale," vendor engineering case study, https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale (retrieved 2026-12-24; vendor-reported).
- **[STD-NIST-GENAI]** NIST, "Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile (AI 600-1)," https://doi.org/10.6028/NIST.AI.600-1 (government framework).
- **[DOC-MLFLOW-REGISTRY]** MLflow, "MLflow Model Registry," https://mlflow.org/docs/latest/ml/model-registry (project documentation; verify current APIs).
- **[CE-REPO]** Synanton Content Extractor / SCEP, pinned repository baseline recorded in `knowledge-base/repository-status/status.json`.
- **[ON-REPO]** Synanton Ontony, pinned repository baseline recorded in `knowledge-base/repository-status/status.json`.
- **[GL-REPO]** Synanton GraphLab, pinned repository baseline recorded in `knowledge-base/repository-status/status.json`.
- **[SYN-MATURITY]** Synanton, "Uniqueness, Strengths, and Comparison," local architecture review document, `synanton/` collection.
- **[RES-TDS-DOC-INTEL]** Angela Shi and Kezhan Shi, "Enterprise Document Intelligence: A Series on Building RAG Brick by Brick, from Minimal to Corpus scale," Towards Data Science, May 2026, https://towardsdatascience.com/document-intelligence-a-series-on-building-rag-brick-by-brick-from-minimal-to-corpus-scale/ (practitioner series; local snapshot reviewed).
- **[RES-DOCUSIGN-CUSTOM-EXTRACTIONS]** DocuSign AI Team, "Turning a Loose Field Definition Into a Reliable Contract Extraction," vendor engineering blog, 2026, https://www.docusign.com/blog/how-docusign-enables-custom-extractions (vendor-reported).
- **[RES-DOCUSIGN-SCALE-ARCH]** DocuSign AI Team, "Architecting for Millions: How Docusign Processes Contracts at Scale," vendor engineering blog, 2026, https://www.docusign.com/blog/architecting-for-millions-how-docusign-processes-agreements-at-scale (vendor-reported).
- **[RES-OCTUS-DOC-PIPELINE]** Yihnew Eshetu and Jhonatan Acelas, "Inside the document extraction pipeline behind CreditAI," Octus engineering blog, Aug 2026, https://octus.com/resources/blog/inside-the-document-extraction-pipeline-behind-credit-ai/ (vendor-reported).
- **[RES-DOCPARSING-SURVEY-2026]** Qintong Zhang et al., "Document Parsing Unveiled: Techniques, Challenges, and Prospects for Structured Data Extraction," arXiv:2410.21169v5, 2026, https://arxiv.org/html/2410.21169v5 (research survey/preprint).
