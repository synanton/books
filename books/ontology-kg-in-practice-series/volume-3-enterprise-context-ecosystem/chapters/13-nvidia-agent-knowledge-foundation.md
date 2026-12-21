# NVIDIA Agent Knowledge Foundation and Auto-Ontology

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain what NVIDIA Agent Knowledge Foundation and Auto-Ontology contribute as composable components;
- distinguish a toolkit/library approach from a managed context platform;
- describe ontology generation, retrieval/reranking, graph/data processing, and structured prediction;
- identify what an engineering team must still build around the components.

Prerequisites are Chapters 1–5 and basic Python/data engineering experience.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | NVIDIA Agent Knowledge Foundation (AKF) and Auto-Ontology components (NVIDIA) |
| Category | Open/composable agent knowledge toolkit, ontology construction, retrieval and reranking, graph/data processing |
| Target users | AI engineers, data engineers, researchers assembling custom context pipelines |
| Primary use cases | Generate or enrich ontologies from sources, build retrieval and reranking flows, process graph/data artifacts, produce structured predictions |
| Deployment | Library/toolkit and reference implementations; GPU acceleration where required; self-managed or cloud-hosted by the team |
| Maturity | Components may be research-oriented, experimental, or early access; verify repository license, release status, and maintenance in official sources |
| Official links | NVIDIA developer portal: https://developer.nvidia.com/ ; GitHub organization: https://github.com/NVIDIA ; NVIDIA docs: https://docs.nvidia.com/ |
| Checked | 2026-12-21; revalidate repositories, licenses, and component status before publication |

**Newbie translation:** NVIDIA provides building blocks rather than a finished enterprise context product. Auto-Ontology style components help propose an ontology from documents/data; retrieval components help find relevant pieces with embeddings and rerankers; graph/data processing components help transform results; structured prediction produces typed outputs. You still assemble ingestion, governance, evaluation, identity, and deployment yourself.

## The problem it solves

Teams building custom knowledge pipelines repeatedly implement ontology generation, document chunking, embedding/retrieval, reranking, and graph extraction. NVIDIA's components aim to accelerate those steps with optimized libraries and reference workflows, especially where GPU acceleration or high-performance retrieval matters.

They complement a graph database, warehouse, semantic layer, and agent platform. They are not a managed catalog, not an enterprise security boundary, and not a complete curation/approval workflow. The absence of those features is not a defect in a component library; it is a scope boundary the team must plan for.

## Conceptual model

![Figure 13.1 — NVIDIA component composition for agent knowledge](../../shared/diagrams/build/v3-nvidia-component-composition.svg)

*Figure 13.1. Composable components for ontology generation, retrieval, reranking, graph/data processing, and structured prediction. Source: `shared/diagrams/v3-nvidia-component-composition.dot`.*

| Component | Newbie explanation | What the team still owns |
|---|---|---|
| Auto-Ontology / ontology generation | Extract candidate concepts, types, and relationships from sources | Approval, conflict resolution, versioning, identity |
| Chunking/ingestion utilities | Prepare documents and data for embedding/extraction | Source evidence, offsets, permissions, freshness |
| Embedding and retrieval | Vector/keyword retrieval for relevant content | Index operations, access control, evaluation |
| Reranker | Reorder candidates for relevance | Latency/cost budget, model choice, monitoring |
| Graph/data processing | Transform entities and relationships | Graph schema, identity resolution, storage, policy |
| Structured prediction | Return typed outputs for downstream use | Validation, fallback, human review |

Verbs: extract, embed, retrieve, rerank, generate, transform, predict, validate. Identity and permissions are generally application responsibilities, not supplied by the component; provenance must be added by the pipeline.

## Architecture and components

- **Control plane:** the team builds it — ontology approvals, model/version registry, prompt/config management, evaluation dashboards, and deployment orchestration.
- **Data plane:** ingestion pipeline, chunk/evidence store, embedding/reranking services, ontology-generation jobs, graph processing, and structured prediction endpoints.
- **Ingestion:** source adapters built by the team or supplied examples; documents and tabular data require preprocessing.
- **Interfaces:** Python libraries, APIs, model endpoints, possibly MCP/agent tool wrappers built by the team.
- **Dependencies:** Python environment, GPU/driver stack if using accelerated models, model downloads/endpoints, vector/graph stores, and license compliance.

This is the clearest "build versus buy" contrast in the volume: lower licensing lock-in and high customization, but higher engineering and operations burden.

## Feature walkthrough

A documented component-level workflow (conceptual; verify actual repository APIs):

1. Take a small synthetic Northstar corpus: three policy documents and a schema table.
2. Chunk documents with preserved source offsets and metadata.
3. Run an ontology-generation component to propose concepts such as `Account`, `Invoice`, `Policy`, and relationships such as `governs` or `has_invoice`.
4. Inspect candidate output; reject a spurious concept and record why.
5. Embed/rerank chunks for a question, retrieve top candidates with source IDs.
6. Transform extracted entities into a graph representation and predict a structured answer (entity type, relationship, evidence references).
7. Validate output against a simple schema/constraint set.
8. Evaluate: compare to a golden set, measure unsupported assertions, and record model/version/hardware.

## Quick start: first useful result

**Status:** Documentation and repository review only; no NVIDIA component was executed for this draft. Requires a Python environment and possibly GPU/model access. Repositories and licenses must be checked before use; do not assume a stable API.

**Prerequisites:** a workstation with Python, optional GPU if using accelerated models, internet/package index or local mirror for dependencies, synthetic data, and a sandbox directory.

1. Read the current official NVIDIA documentation and the specific component repository README; record commit/tag and license.
2. Create an isolated Python environment using the repository's pinned requirements where available.
3. Run the smallest official example with a synthetic document (not production data) and record the exact commands and output.
4. Feed the Northstar synthetic documents into the documented ontology-generation or retrieval step, if available; otherwise implement a thin wrapper around the documented API.
5. Save the candidate ontology and retrieval output to files with source IDs and timestamps.
6. Validate the structured output against a JSON schema or SHACL shape from the Northstar ontology.
7. **Cleanup:** deactivate the environment, delete downloaded models if required, remove temporary indexes, and respect model/license terms.

**Expected result:** a small candidate ontology plus retrieval results with evidence references and a validation report. If an official example requires unavailable GPU access, document that prerequisite instead of pretending the workflow was tested.

## Worked use case

Northstar wants to bootstrap an ontology from policy documents without hiring a formal ontology team initially. Auto-Ontology proposes concepts for customer, account, invoice, policy, and approval; engineers review proposals against the Northstar ontology and reject relations such as `invoice_owns_customer`. A retrieval/reranking component returns the three most relevant policy paragraphs for a question, with source offsets. Structured prediction extracts an approval threshold as a typed value with evidence. The team still implements the review queue, canonical IDs, permission filters, and deployment operations.

**Newbie lesson:** composable acceleration reduces model plumbing, not context governance. Budget effort for the surrounding system.

## Newcomer deep dive

NVIDIA's contribution in this landscape is best understood as an **acceleration and component toolkit**, not a turnkey catalog or governance suite. Exact repository names, licenses, APIs, and release maturity change; verify each component selected.

| Component family | What it can help with | Typical inputs/outputs | What the team must still supply |
|---|---|---|---|
| Auto-Ontology / ontology generation | Proposing concepts, types, and relationships from source material | Documents/schemas → candidate ontology, evidence | Review workflow, conflict resolution, versioning, identity |
| Retrieval and embedding pipeline | Finding relevant passages/entities for a question | Query + corpus → ranked candidates with metadata | Index operations, permission filters, freshness, evaluation |
| Reranking models | Improving relevance ordering of candidates | Query + candidates → reranked list | Latency/cost budget, model serving, fallback behavior |
| Graph and data processing | Extracting/transforming entities and links, preparing graph structures | Candidate records → graph-ready entities/edges | Schema constraints, canonical IDs, provenance, storage |
| Structured prediction | Producing typed outputs for downstream use | Prompt/features → structured fields | Validation, schema checks, confidence, human review |
| Reference workflows/examples | Demonstrating component composition | Example notebooks/scripts | Production integration, security, deployment, monitoring |

### What a realistic build looks like

A small Northstar pipeline might look like this:

1. **Ingest** synthetic policy documents and table schemas; chunk with source offsets and metadata.
2. **Propose ontology**: run an ontology-generation component to suggest concepts (`Account`, `Invoice`, `ApprovalPolicy`) and relations (`governs`, `requires_approval`).
3. **Review**: compare proposals against the Northstar ontology; reject spurious relations; record rationale. Generation is a proposal engine, not an authority.
4. **Index/retrieve**: embed or index chunks and entities; run retrieval plus reranking for a question; return evidence IDs and scores.
5. **Transform**: convert accepted extracted items into the canonical graph schema with provenance properties.
6. **Predict/validate**: use structured prediction for fields such as approval threshold or effective date, then validate against JSON Schema/SHACL or application rules.
7. **Evaluate**: run a golden set measuring unsupported assertions, evidence precision, concept precision/recall, and latency/cost.

At least half of this work is integration, governance, and evaluation — the parts a component library intentionally leaves to the team.

### Licensing, hardware, and operational realities

- **Repository/license checks:** record the exact repository, commit/tag, license, release date, and whether the project is experimental or maintained. Do not assume a single license or support policy across NVIDIA repositories.
- **Hardware:** some components may benefit from GPU acceleration or model serving; others can run on CPU. Benchmark on your realistic document volume before committing to GPU infrastructure. Check driver/CUDA compatibility and model GPU memory requirements.
- **Model access:** embedding, reranking, and LLM components may require model weights, local inference, or an external API; plan for model version pinning and reprocessing when models change.
- **Security:** document text may contain sensitive data; define whether documents leave the environment for model calls, how secrets are managed, and how generated artifacts are access-controlled.
- **Cost signals:** GPU/compute hours, model hosting or API usage, storage/vector index costs, engineering time to build the surrounding platform, and maintenance of custom glue code.
- **Roles:** ML/platform engineer, data engineer, knowledge/ontology engineer, security reviewer, and domain steward.

### Evaluation criteria for generated ontologies

Do not evaluate by visual plausibility. Use a synthetic golden ontology for Northstar and measure:

- concept precision/recall versus approved concepts;
- relationship precision/recall and evidence support;
- unsupported assertions (relations with no source span);
- duplicate or overlapping concepts requiring merge review;
- stability across reruns/model versions;
- reviewer time per accepted concept.

Track these metrics per component version so an upgrade does not silently degrade ontology quality.

### How it compares

- **Versus managed context platforms:** NVIDIA components offer customization and potentially better cost/control at scale, but you own connectors, identity, governance, and operations. Managed platforms trade those for subscription and lock-in.
- **Versus open-source graph/catalog stack alone:** NVIDIA components add retrieval/reranking and ontology-generation acceleration; they do not replace Jena/RDF4J/Neo4j/OpenMetadata or a governance process.
- **Versus Palantir AIP:** Palantir provides an integrated operational ontology and action platform; NVIDIA offers lower-level building blocks. They address different levels of the stack and can be complementary (for example, accelerated retrieval feeding a governed context store).

### Newcomer first-week path

Day 1: read the official docs and repository README/license; identify one component you can run without a GPU. Day 2: run the smallest official example on synthetic data and save the exact command/version/output. Day 3: run retrieval or ontology generation on three Northstar policy snippets. Day 4: validate one structured output with a schema and measure evidence coverage. Day 5: write a one-page build assessment listing which components saved time and what governance/operations remain.

## Data trace: candidate ontology from a small corpus

This trace illustrates component outputs for evaluation; it was not executed against a specific NVIDIA repository for this draft. Component names, APIs, model versions and licenses must be checked at evaluation time.

### Input

Three small synthetic source snippets with stable IDs:

```json
[
  {
    "source_id": "doc-policy-credit#p3",
    "text": "A support agent may propose a goodwill credit up to USD 100; above that Finance Manager approval is required."
  },
  {
    "source_id": "doc-collections#p1",
    "text": "An open invoice whose due date precedes the as-of date contributes to overdue balance."
  },
  {
    "source_id": "doc-accounts#p2",
    "text": "Blue Harbor Ltd (account A-200) is billed in EMEA and has canonical entity ENT-600."
  }
]
```

### Intermediate

A candidate ontology step produces proposed concepts and relationships with evidence. Nothing in this output is yet approved knowledge:

```jsonl
{"candidate_id":"C-01","kind":"class","name":"GoodwillCredit","definition":"Goodwill credit proposal on an open invoice","evidence":"doc-policy-credit#p3"}
{"candidate_id":"C-02","kind":"class","name":"Invoice","definition":"Billing document issued to an account","evidence":"doc-collections#p1"}
{"candidate_id":"C-03","kind":"relationship","from":"GoodwillCredit","predicate":"requires_approval_above","to":"ApprovalThreshold","evidence":"doc-policy-credit#p3"}
{"candidate_id":"C-04","kind":"relationship","from":"Account","predicate":"billed_in","to":"Region","evidence":"doc-accounts#p2"}
```

A retrieval/reranking step returns candidate evidence with scores and offsets; offsets must be usable for review:

```json
{
  "query": "Who must approve a goodwill credit above USD 100?",
  "candidates": [
    {"source_id": "doc-policy-credit#p3", "chunk_id": "chunk-3", "start": 0, "end": 128, "score": 0.91, "text": "A support agent may propose a goodwill credit up to USD 100; above that Finance Manager approval is required."},
    {"source_id": "doc-collections#p1", "chunk_id": "chunk-1", "start": 0, "end": 94, "score": 0.34, "text": "An open invoice whose due date precedes the as-of date contributes to overdue balance."}
  ]
}
```

A structured prediction step should return typed fields with evidence and a validator result:

```json
{
  "prediction_id": "P-01",
  "type": "ApprovalPolicy",
  "fields": {
    "action": "IssueGoodwillCredit",
    "proposer_role": "SupportAgent",
    "approval_threshold": {"amount": 100, "currency": "USD"},
    "approver_role": "FinanceManager"
  },
  "evidence": ["doc-policy-credit#p3"],
  "validation": {"schema": "pass", "evidence_span_check": "pass", "confidence": 0.89}
}
```

### Output

After human review, the proposed ontology is either accepted, edited or rejected. The intermediate review record is the important artifact:

```json
{
  "reviewed_at": "2026-12-21",
  "reviewer": "finance-steward",
  "accepted": ["C-01", "C-02", "C-03"],
  "edited": [{"candidate": "C-03", "accepted_as": "requiresApprovalAbove", "domain": "Action", "range": "Threshold"}],
  "rejected": ["C-04"],
  "rejection_reason": "Account-to-Region is an attribute, not a separate relationship class in the target ontology",
  "output_ontology_version": "northstar-ontology-1.0.0"
}
```

Readable output for the user:

```text
Question: Who must approve a goodwill credit above USD 100?
Grounded answer: A Finance Manager must approve a goodwill credit above USD 100.
Evidence: doc-policy-credit#p3 (score 0.91). The proposed ontology relation
requiresApprovalAbove was reviewed and accepted on 2026-12-21.
```

Measure component quality with a small golden ontology and golden questions: candidate precision/recall, unsupported relationships, evidence-span accuracy, duplicate concepts and reviewer edits per accepted concept. Report model, hardware and repository commit alongside the scores so a later run is comparable.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Flexible, customizable, vendor-neutral building blocks | Team must build ingestion, governance, identity, security, evaluation, and operations |
| Optimized retrieval/reranking and possible GPU acceleration | Hardware and model dependencies add operational complexity |
| Useful for ontology bootstrapping and experiments | Experimental/research status and API churn; no SLA implied |
| Can integrate with open graph/RDF or custom stores | No built-in approval workflow or enterprise catalog |
| Avoids committing to one managed context product | Integration and maintenance cost can exceed license savings |

**Best at:** engineering teams with ML/platform skills building a custom context pipeline or experimenting with ontology generation. **Poor fit:** organizations wanting a turnkey governed context platform or lacking ML operations capacity.

## Limitations and risks

- **Maturity:** verify repository activity, release tags, licenses, and whether components are supported products or research samples.
- **Evaluation:** automatic ontology generation can produce plausible but wrong concepts; human review is mandatory.
- **Security:** model endpoints and document processing may expose sensitive data; plan data handling and access control.
- **Operations:** GPU capacity, model serving, version pinning, and reproducibility are substantial work.
- **Portability:** less vendor lock-in than a managed platform, but model/dependency choices and custom glue code still create lock-in.
- **Action safety:** components produce predictions/proposals; they are not an action governance layer.

## Interoperability

- **Export:** candidate ontologies can be mapped to RDF/OWL/SHACL or a property-graph schema; retrieval outputs can include JSON with source IDs.
- **Standards:** standard Python packaging, model APIs, JSON, optional RDF/OWL; MCP wrappers can expose retrieval tools.
- **Portability test:** run the same Northstar golden questions through this pipeline and through the local companion retrieval; compare evidence coverage and unsupported claims.
- **Exit path:** because components are libraries, switching model providers or graph stores is feasible if interfaces are wrapped cleanly.

## When to choose it

**Best fit:** teams building custom knowledge/retrieval pipelines, wanting to experiment with ontology generation and high-performance retrieval, with engineering capacity for integration and governance.

**Poor fit:** business teams seeking quick managed outcomes, strict enterprise compliance without dedicated platform engineering, or cases requiring built-in curation and action security.

**Procurement questions:** Is the component maintained and licensed for commercial use? What GPU/model requirements exist? What evaluation evidence is published? How do we upgrade safely? What is the support boundary?

**Acceptance checklist:** run official example; process synthetic Northstar documents; produce candidate ontology with source evidence; validate typed output; document manual steps and limitations.

## Practical verification and review

Do not evaluate ontology generation by visual plausibility. Evaluate with a golden set of concepts/relations and evidence spans: precision, recall, unsupported relations, and evidence coverage. For retrieval/reranking, measure whether relevant evidence appears in top-k and whether reranking improves or simply hides failures. Record model/hardware versions for reproducibility.

## Common mistakes and trade-offs

- **Treating generated ontology as approved knowledge.** It is a proposal until reviewed.
- **Skipping source evidence.** Without offsets/IDs, review is impossible.
- **Ignoring GPU/model ops cost.** Benchmark before adopting acceleration.
- **Building everything from scratch.** Use the components where they genuinely save time.
- **Forgetting evaluation.** A custom pipeline can drift silently.

## Exercises with expected outcomes

1. Run a documented retrieval or ontology example on synthetic data and save output with source references. **Expected:** output is reproducible and every extracted item has evidence.
2. Validate a structured prediction against a schema. **Expected:** invalid types are rejected with a clear error.
3. Write a build-versus-buy note for Northstar. **Expected:** names which functions NVIDIA components accelerate and which (governance, identity, approval, ops) the team must implement.

## Summary

NVIDIA Agent Knowledge Foundation and Auto-Ontology style components offer flexible building blocks for ontology generation, retrieval, reranking, graph/data processing, and structured prediction. They are attractive to engineering teams wanting customization and potentially accelerated inference, but they are not a complete enterprise context platform. The real cost lies in the governance, identity, curation, evaluation, and operations the team must assemble.

## References

- **[PROD-NVIDIA-AKF]** NVIDIA, *Developer portal, documentation, and GitHub organization*, https://developer.nvidia.com/ , https://docs.nvidia.com/ , https://github.com/NVIDIA.
- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview*, https://www.w3.org/TR/owl2-overview/.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[STD-SHACL]** W3C, *Shapes Constraint Language (SHACL)*, https://www.w3.org/TR/shacl/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.
