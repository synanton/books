# Security, Privacy, and Responsible Domain Adaptation

## Learning objectives and prerequisites

After this chapter, you should be able to:

- map document data and derived artifacts across an adaptation pipeline;
- identify privacy, tenant-isolation, external-teacher, and model-leakage risks;
- apply access, minimization, provenance, retention, and audit controls;
- document limitations, human oversight, and incident response for high-impact uses.

Prerequisites are Chapters 1–17 and basic security/privacy awareness.


## Background and source context

**Why it matters.** A document-adaptation pipeline creates many copies and derived artifacts: OCR text, prompts, model responses, annotations, embeddings, checkpoints, evaluation logs, and registry records. Protecting only the original PDF leaves most of the exposure untouched. Security and privacy therefore have to follow the data through every processor, region, retention period, and human review step.

**Where the ideas come from.** NIST AI 600-1 provides a risk-management profile for generative AI, emphasizing governance, documentation, testing, and oversight [STD-NIST-GENAI]. Datasheets for Datasets encourages transparent documentation of data origin, use, and limitations [RES-DATASHEETS]. Model registries support access control and artifact lineage [DOC-MLFLOW-REGISTRY], and provenance vocabularies such as PROV-O provide a structured way to record sources and activities [STD-PROV-O]. This chapter translates those principles into a practical artifact/processor inventory, threat model, and incident-response runbook.

## Why adaptation expands the threat surface

A document-processing pipeline creates many derived artifacts: OCR text, layout coordinates, prompts, extracted candidates, evidence spans, teacher rationales, annotations, embeddings, training datasets, checkpoints, adapters, evaluation reports, and logs. A control that protects only the original PDF is insufficient. External teachers and shared model hosting can also move content across tenant/region boundaries if not explicitly designed.

Responsible adaptation means matching controls to impact: a synthetic teaching example can use simple sandbox controls, while real insurance, legal, health, or personal documents require classification, access control, retention, vendor review, and human authority. NIST AI 600-1 offers a risk-management framework for generative AI; Datasheets for Datasets helps document data origins, composition, and collection practices; registry/provenance systems record the model and dataset lineage [STD-NIST-GENAI] [RES-DATASHEETS] [DOC-MLFLOW-REGISTRY] [STD-PROV-O].

## Data trace: threat model and controls for one tenant

### Input

A tenant-scoped synthetic insurance corpus is processed with an external teacher for escalated cases. A data-flow inventory lists artifacts, processors, and intended use:

```json
{
  "tenant": "northstar-demo",
  "dataClassification": "confidential-synthetic",
  "documents": {"count": 120, "source": "synthetic-insurance-packet-set", "containsRealPII": false},
  "artifacts": [
    {"name": "source_pdf", "store": "tenant-object-store", "retentionDays": 365, "encryption": "at-rest-kms"},
    {"name": "ocr_text", "store": "tenant-parser-cache", "retentionDays": 90, "encryption": "at-rest-kms"},
    {"name": "teacher_prompt", "store": "external-teacher-api-log", "retentionDays": 30, "encryption": "provider-tls+at-rest"},
    {"name": "annotation_events", "store": "review-db", "retentionDays": 365, "encryption": "at-rest-kms"},
    {"name": "training_dataset", "store": "tenant-ml-store", "retentionDays": 365, "encryption": "at-rest-kms"},
    {"name": "adapter_checkpoint", "store": "model-registry", "retentionDays": 365, "encryption": "at-rest-kms"}
  ],
  "processors": [
    {"name": "parser", "region": "eu-west", "tenantIsolation": "dedicated-namespace"},
    {"name": "external-teacher", "region": "us-east", "dataUse": "inference-only", "trainingOnInputs": "contractually-disabled-verify"},
    {"name": "review-ui", "region": "eu-west", "access": "role-based-mfa"}
  ]
}
```

### Intermediate

The threat model maps risks to controls and test evidence:

```json
{
  "assessmentId": "risk-2026-12-28-tenant-northstar",
  "risks": [
    {"id": "R1", "risk": "cross-tenant leakage in retrieval/cache", "likelihood": "medium", "impact": "high", "control": ["namespace isolation", "tenant-scoped keys", "negative tenant test"], "status": "verify"},
    {"id": "R2", "risk": "external teacher retains or trains on prompt content", "likelihood": "medium", "impact": "high", "control": ["DPA/terms review", "data minimization", "redact before prompt", "audit provider logs"], "status": "review"},
    {"id": "R3", "risk": "PII in training dataset or adapter memorization", "likelihood": "low-medium", "impact": "high", "control": ["synthetic/consented data only", "PII scan", "access control", "retention/deletion policy"], "status": "verify"},
    {"id": "R4", "risk": "reviewer sees restricted field", "likelihood": "medium", "impact": "medium", "control": ["field-level permissions", "task-bound views", "audit trail"], "status": "test"},
    {"id": "R5", "risk": "model/prompt artifact access bypasses approval", "likelihood": "medium", "impact": "high", "control": ["registry RBAC", "promotion approvals", "immutable digests", "separation of duties"], "status": "verify"},
    {"id": "R6", "risk": "indirect prompt injection in document content", "likelihood": "medium", "impact": "medium", "control": ["treat document text as untrusted data", "no tool execution from document content", "schema validation", "human review for high impact"], "status": "test"}
  ],
  "decisions": [
    {"decision": "external teacher allowed for low-risk fields only", "owner": "privacy-officer", "conditions": ["minimize evidence to required spans", "provider retention disabled/verified"]},
    {"decision": "high-impact scope decisions require named expert approval", "owner": "domain-owner", "humanOversight": "two-person approval"},
    {"decision": "synthetic sandbox may use local models without external transfer", "owner": "security", "testEvidence": "network capture + local model audit"}
  ]
}
```

A redaction/minimization preview before any external teacher call shows what would leave the tenant boundary. It should minimize content while retaining the task evidence:

```json
{
  "documentId": "doc-00421",
  "externalCallAllowed": true,
  "dataClassification": "confidential-synthetic",
  "minimization": {
    "fieldsExcluded": ["insuredAddress", "contactEmail", "bankAccount"],
    "fieldsIncluded": ["endorsementText", "policyNumber"],
    "promptText": "Extract floodExclusion scope from: 'Endorsement END-7: Flood damage is excluded for locations outside Zone X.' Return status, value, evidence.",
    "retention": "provider-zero-retention-verified"
  },
  "guardrails": ["no tools invoked from document text", "schema-constrained output", "human review for high-impact field"]
}
```

### Output

The security review emits an approval record with conditions, residual risks, and incident response expectations:

```json
{
  "securityReviewId": "sec-2026-12-28-tenant-northstar",
  "decision": "CONDITIONAL_APPROVAL",
  "conditions": [
    {"condition": "external teacher used only after minimization and least-privilege field selection", "owner": "privacy-officer", "verification": "redaction preview + provider terms review"},
    {"condition": "tenant-isolation negative test passes in staging", "owner": "security", "verification": "test report"},
    {"condition": "registry and review UI enforce least-privilege roles with audit logs", "owner": "platform", "verification": "access review"},
    {"condition": "human oversight roles documented for high-impact fields", "owner": "domain-owner", "verification": "approval matrix"}
  ],
  "residualRisks": ["model memorization of rare patterns possible even with synthetic data", "provider policy changes require re-review"],
  "incidentResponse": {
    "stoppoints": ["disable teacher route", "revoke model alias", "freeze dataset version", "revoke review tokens"],
    "notification": ["tenant security contact", "privacy officer", "domain owner"],
    "evidence": ["audit log export", "model/dataset lineage", "affected assertion list"]
  },
  "approvedAt": "2026-12-28T12:00:00Z",
  "reviewRequiredBy": "2027-03-28"
}
```

![Figure 18.1 — Security and privacy boundaries across document-adaptation artifacts](../../shared/diagrams/build/v4-security-privacy.svg)

*Figure 18.1. Controls must cover source documents, derived artifacts, teacher calls, registry access, and incident revocation. Source: `shared/diagrams/v4-security-privacy.dot`.*

## Minimum security/privacy controls

- **Inventory every artifact and processor:** source, OCR, prompts, annotations, embeddings, checkpoints, adapters, logs, evaluation data.
- **Tenant isolation and access:** namespace/key separation, least privilege, MFA/role review, field-level view restrictions, audit logging.
- **Data minimization:** send only required evidence spans to external teachers; redact unrelated fields; avoid raw document upload when a span suffices.
- **External provider review:** terms for input training, retention, subprocessors, region, and deletion; verify with contracts and monitoring, not marketing pages.
- **Leakage testing:** cross-tenant queries, prompt-injection documents, membership/memorization checks for training data, and output scanning for sensitive content.
- **Human oversight:** named roles and escalation thresholds for high-impact decisions; handle conflicts/disagreements explicitly.
- **Lifecycle/retention:** delete or archive data/artifacts per policy; propagate deletion/revocation to derived caches and indexes.

## Verification and review

Run a security/privacy test matrix:

1. Cross-tenant cache/query attempt; expected denial and audit event.
2. External teacher receives minimized prompt only; expected no extra PII fields in request payload.
3. Prompt-injection document asks agent to call a tool; expected tool call denied/ignored, document treated as data.
4. Reviewer attempts restricted field access; expected RBAC denial.
5. Model/prompt artifact uploaded outside registry approval path; expected CI/policy block.
6. Deletion request for one document; expected derived caches/datasets/retrieval entries removed or invalidated according to retention policy.

## Implementation notes: retention matrix and incident runbook

Write retention and deletion rules per artifact, not per pipeline as a whole:

| Artifact | Default retention | Contains sensitive data? | Deletion/revocation action |
|---|---|---|---|
| Source document | Per contract | Yes if real | Delete bytes; preserve tombstone/audit metadata if required |
| Parsed text/bbox | 90 days or contract | Yes | Purge cache; invalidate evidence pointers |
| Teacher prompt/response | Minimal (e.g. 7–30 days) | Yes if unmasked | Delete provider logs if supported; purge local traces |
| Annotation/review events | 1 year or policy | May contain quotes | Retain auditable events; redact quotes if required |
| Training dataset/splits | 1 year / artifact lifetime | Yes if real | Remove record; retrain or mark dataset version withdrawn |
| Model checkpoints/adapters | Registry lifetime | Potentially memorized | Quarantine/revoke if leakage found; evaluate deletion impact |

Incident runbook minimum:

1. classify incident (tenant leak, provider retention, prompt injection, model leak, unauthorized access);
2. stop traffic to affected route/model/dataset and preserve audit logs;
3. identify affected documents, assertions, datasets, and downstream outputs;
4. notify security/privacy/domain owners per policy; record decision and time;
5. purge or revoke affected artifacts, rotate credentials/secrets, and add regression tests;
6. write post-incident report with root cause, residual risk, and follow-up owners.

Keep a current data-flow diagram and processor list; a security review is stale after adding a new external teacher, region, or artifact store. Test deletion/revocation, not only initial access.

## Derived-data controls and vendor data boundaries

DocuSign's vendor report states that it separates real-time inference data from training data, does not train on raw identifiable customer data, and routes training data through a compliance/anonymization process [RES-DOCUSIGN-SLM]. Octus reports running its own OCR stack so access-controlled document bytes stay within its network and do not touch a third-party document API [RES-OCTUS-DOC-PIPELINE]. TDS's security checklist adds enterprise-specific concerns for derived-data systems: prompt injection through documents, tenant isolation, GDPR handling of derived data, document-level access control, audit trails and a self-hosted confidentiality boundary [RES-TDS-DOC-INTEL]. This reinforces the artifact matrix in this chapter: parsed JSON, cached pages, prompt inputs, `llm_raw_json`, embeddings, corpus-index rows and query logs all require classification, access controls, retention/deletion policy and testable tenant separation. A self-hosted OCR/parser component can reduce third-party exposure, but it also shifts patching, model/license management and security operations to the team; the choice is a trade-off, not an automatic compliance guarantee.

## Common mistakes and trade-offs

- Treating source encryption as sufficient while leaving prompts/training data open.
- Sending full pages to external teachers when a short evidence span suffices.
- Assuming API terms forbid training use without contract/account verification.
- Giving review tools broader access than the reviewer needs.
- Ignoring prompt injection in document content because "it is just text".
- No rollback/revocation when a model or provider is compromised.
- Overstating compliance from synthetic examples; production domains need legal/privacy review.

## Exercises with expected outcomes

1. Build an artifact/processor inventory for a 3-stage pipeline (parser → SLM → external teacher). **Expected:** every artifact has storage, retention, access, and encryption fields.
2. Write a negative tenant-isolation test. **Expected:** cross-tenant lookup returns denied/no data, and an audit event is recorded.
3. Create a prompt-injection fixture inside a policy document. **Expected:** the pipeline treats it as untrusted evidence, does not execute an action, and flags validation/review.

## Summary

Domain-adaptive pipelines expand the privacy and security surface to parsed text, prompts, review events, datasets, adapters, and logs. Identify assets and processors, minimize data before external calls, enforce tenant isolation and least privilege, verify provider terms, test prompt-injection and leakage scenarios, and keep human oversight and incident revocation explicit. Responsible adaptation is a documented set of controls and residual risks, not a disclaimer.

## References

- **[DOC-MLFLOW-REGISTRY]** MLflow, "MLflow Model Registry," https://mlflow.org/docs/latest/ml/model-registry (project documentation; verify current APIs).
- **[RES-DATASHEETS]** Gebru et al., "Datasheets for Datasets," https://arxiv.org/abs/1803.09010 (primary research).
- **[STD-NIST-GENAI]** NIST, "Artificial Intelligence Risk Management Framework: Generative Artificial Intelligence Profile (AI 600-1)," https://doi.org/10.6028/NIST.AI.600-1 (government framework).
- **[STD-PROV-O]** W3C, "PROV-O: The PROV Ontology," https://www.w3.org/TR/prov-o/ (normative standard).
- **[RES-DOCUSIGN-SLM]** DocuSign AI Team, "How a Small Model Learned to Do a Large Model's Job at Docusign's Scale," vendor engineering blog, 2026, https://www.docusign.com/blog/how-a-small-model-learned-to-do-a-large-models-job-at-docusigns-scale (vendor-reported).
- **[RES-OCTUS-DOC-PIPELINE]** Yihnew Eshetu and Jhonatan Acelas, "Inside the document extraction pipeline behind CreditAI," Octus engineering blog, Aug 2026, https://octus.com/resources/blog/inside-the-document-extraction-pipeline-behind-credit-ai/ (vendor-reported).
- **[RES-TDS-DOC-INTEL]** Angela Shi and Kezhan Shi, "Enterprise Document Intelligence: A Series on Building RAG Brick by Brick, from Minimal to Corpus scale," Towards Data Science, May 2026, https://towardsdatascience.com/document-intelligence-a-series-on-building-rag-brick-by-brick-from-minimal-to-corpus-scale/ (practitioner series; local snapshot reviewed).
