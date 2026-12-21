# AWS Context

## Learning objectives and prerequisites

After this chapter, you should be able to:

- describe the managed context capabilities AWS offers and how they fit the reference architecture;
- explain context graphs, connectors, identity-aware retrieval, curation, evidence, and MCP/API access;
- assess region, account, and maturity prerequisites for a first trial;
- identify what remains the customer's responsibility in an AWS-native context design.

Prerequisites are Chapters 1–5 and basic familiarity with AWS accounts, IAM, and one data service such as S3, Glue, or Redshift.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | AWS Context (managed enterprise context service; verify official product name and scope) |
| Category | Cloud-managed context graph and identity-aware retrieval |
| Target users | Cloud architects, data platform teams, AI engineers building agents on AWS |
| Primary use cases | Connecting enterprise sources into a managed context graph; permission-aware retrieval for agents; preserving evidence and curation |
| Deployment | AWS managed service; account, region, feature, and SKU availability varies |
| Maturity | Verify GA/preview status, supported regions, and connector list in official AWS documentation before adoption; planning briefs may outpace GA |
| Official links | AWS: https://aws.amazon.com/ ; Documentation: https://docs.aws.amazon.com/ ; Marketplace/feature pages via official console |
| Checked | 2026-12-21; revalidate before publication |

**Newbie translation:** AWS Context is intended to give an agent a governed view of enterprise information — entities, relationships, and source evidence — while reusing AWS identity and permissions. Instead of every agent team building connectors and a custom retrieval graph, a managed service connects sources and serves curated context. The customer still decides which sources are authoritative and how conflicts are resolved.

## The problem it solves

AWS customers have data spread across S3, databases, data warehouses, SaaS connectors, and documents. Building agent context separately for each application creates duplicated connectors, inconsistent identity handling, and untraceable answers. A managed context service aims to centralize source connection, context modeling, curation, and retrieval under AWS identity and policy.

It complements Bedrock/agent runtimes and data services; it does not replace authoritative source systems, business ownership, or a full ontology discipline. Whether it offers deeper ontology modeling versus a context graph must be checked against current documentation.

## Conceptual model

![Figure 9.1 — AWS Context ingestion, curation, graph, and retrieval flow](../../shared/diagrams/build/v3-aws-context-flow.svg)

*Figure 9.1. Source connectors, evidence capture, context graph, curation, identity-aware retrieval, and agent access in an AWS-native pattern. Source: `shared/diagrams/v3-aws-context-flow.dot`.*

| Concept | Newbie explanation |
|---|---|
| Context store / graph | Managed representation of entities, relationships, and derived context |
| Source connector | Integration that reads data/documents from a supported source |
| Evidence | Traceable source reference supporting a context item |
| Curation | Human/automated review that approves, corrects, or rejects context |
| Identity-aware retrieval | Query results filtered according to the calling principal's permissions |
| Agent access | MCP or API tools connecting an agent client to the managed context |
| Evaluation hooks | Metrics/observability for retrieval quality and usage (verify availability) |

Main verbs are connect, ingest, extract, curate, retrieve, explain, and govern. Identity is expected to integrate with AWS IAM and source permissions; provenance quality depends on connector metadata and retention. Confirm whether source ACLs propagate or must be mirrored.

## Architecture and components

- **Control plane:** account/region enablement, IAM roles and policies, source connections, context configuration, curation approvals, and audit settings.
- **Data plane:** connector runs, context graph storage, indexing, identity-aware query, and agent-facing APIs/MCP.
- **Ingestion:** batch and incremental connectors for supported AWS and SaaS sources; document ingestion where available.
- **Interfaces:** AWS console/CLI/APIs, SDKs, MCP tools/resources, and integration with agent runtimes.
- **Dependencies:** AWS account, region, VPC/network rules, KMS encryption, CloudWatch/observability, identity provider, and commercial terms.

The architecture should be tested for three boundaries: source-to-evidence fidelity, identity propagation during retrieval, and export of curated context.

## Feature walkthrough

A documented evaluation sequence (verify labels and availability in the current console):

1. Choose a synthetic source such as an S3 bucket of documents or a small relational table of accounts and invoices.
2. Connect the source using the documented connector; grant least-privilege read access with a dedicated role.
3. Inspect what evidence the connector captures: source URI/key, version/etag, timestamp, and permissions.
4. Review or curate extracted entities and relationships; reject one deliberately incorrect item.
5. Ask a question through the agent/MCP interface and inspect the returned evidence and graph path.
6. Test with two principals having different source permissions; verify the restricted principal cannot retrieve protected snippets.
7. Update the source and observe refresh latency and whether stale evidence is visibly marked.
8. Export equivalent context into the Northstar example and record missing semantics.

## Quick start: first useful result

**Status:** Documented walkthrough; not independently executed for this draft. Requires an AWS account, enabled service/region, and likely usage charges. Some capabilities may be preview or invitation-only; do not assume availability.

**Prerequisites:** sandbox AWS account, synthetic data only, permission to create IAM roles and service resources, an agent client that supports MCP or the documented API.

1. Verify official docs for current region availability, supported connectors, and pricing; record the doc date.
2. Create an S3 prefix with two synthetic Northstar policy documents and a small CSV of accounts.
3. Use a dedicated connection role with read-only access to that prefix; enable encryption and logging.
4. Follow the documented workflow to create a context store and connect the source.
5. Ask a factual question about a policy and inspect the cited evidence back to the S3 object/version.
6. Create a second role without access to one prefix or field and repeat the query; verify denial or redaction.
7. **Cleanup:** delete the context store and connector, remove synthetic data and roles, delete logs according to policy, and disable trial features to avoid charges.

**Expected result:** answers include source evidence; restricted retrieval does not leak; refresh after source change is observable. If identity filtering cannot be demonstrated, treat the capability as unverified for your use case.

**Common errors:** missing region enablement; role lacks KMS or S3 permissions; connector indexes a broader prefix than intended; cached results bypass updated policy; misconfigured MCP auth.

## Worked use case

Northstar's Finance team wants an agent to answer: *"Which accounts have overdue invoices and what does the current collections policy say?"* AWS Context connects the warehouse table and policy documents. The agent retrieves account entities and invoice facts with row-level filters for the Finance Analyst role, plus the current policy document with evidence. A Support Agent asks the same question and receives no contract pricing fields. The evidence panel shows the table key and document version; the agent does not execute any write action.

**Newbie lesson:** managed context can cover both structured facts and document evidence, but success depends on connector fidelity and permission propagation. Verify negative access cases; do not assume managed means automatically secure.

## Newcomer deep dive

Because AWS context capabilities evolve quickly and product naming can differ from planning briefs, use this section as an evaluation lens rather than a promise that every feature exists in your account.

| Capability to verify | Why it matters | Evidence to request in a trial |
|---|---|---|
| Managed context graph | Contains entities, relationships, and extracted context rather than only documents | API/schema for nodes and links; query interface; export format |
| Source connectors | Reduce custom ingestion work | Supported source list, sync mode (batch/incremental/stream), identity mapping, rate limits |
| Evidence preservation | Lets an answer point back to source | Source key, version/etag, timestamp, offsets/path; retention behavior |
| Identity-aware retrieval | Prevents cross-user data leakage | Caller principal propagation, IAM/source ACL mapping, negative tests, audit logs |
| Curation workflow | Separates proposed/extracted context from approved context | Approve/reject/edit actions, version history, reviewer identity |
| Context packaging | Gives agents bounded, cited results | Result schema, freshness fields, limits, error codes, MCP/API docs |
| MCP / agent integration | Connects to AWS and third-party agent clients | Supported protocol version, auth method, tool inventory, client compatibility |
| Evaluation/observability | Measures quality and detects failures | Telemetry metrics, query logs, staleness indicators, cost reporting |
| Region and edition availability | Determines whether the design can run where data lives | Official region list and feature matrix checked on evaluation date |

### Distinguish managed context from document RAG

AWS offers multiple retrieval and agent building blocks, including document-oriented retrieval and managed agent services. When evaluating **AWS Context**, ask whether the product is doing document RAG, entity/relationship context, or both:

- **Document RAG** retrieves passages for a prompt. It is sufficient for policy Q&A if citations and permissions are handled.
- **Entity-aware context** resolves accounts, invoices, tickets, and relationships, and can answer multi-hop questions with graph paths.
- **Operational context** additionally supports governed state changes and audit; do not assume a context retrieval service provides this.

A quick discriminator is the Northstar question "which accounts have overdue invoices and an open ticket?" If the product can only return passages that mention overdue invoices, it is not yet doing relationship-aware context for that question. If it can return linked entity IDs and paths with policy filtering, it is.

### AWS integration and operating model

- **Identity and access:** plan IAM roles, identity-provider federation, least-privilege policies, KMS encryption, and Secrets Manager/credential rotation for connector and agent access. Test that retrieval uses the caller's identity rather than a broad ingestion role.
- **Network and data residency:** check region availability, VPC endpoints/PrivateLink support, cross-account access, and where indexes and logs are stored.
- **Observability:** CloudWatch logs/metrics and CloudTrail audit events should be integrated with the organization's logging and retention policy; avoid logging restricted snippets.
- **Cost signals:** connector/sync volume, context graph storage and indexing, retrieval/query calls, model/agent token usage, and log storage. Confirm pricing on the official pricing page and set budgets/alarms before a pilot.
- **Roles:** cloud platform engineer, IAM/security reviewer, data owner, steward/curator, and AI/agent owner.

### How it compares

- **Versus Amazon Bedrock Knowledge Bases or custom RAG:** If you only need citation-backed document Q&A, a document retrieval stack may be simpler and cheaper. Choose AWS Context when managed entity/relationship context, curation, and source evidence materially reduce engineering for your workload, and verify that the feature is available.
- **Versus Databricks/Snowflake/Google/Fabric native context:** Each cloud-native option benefits from co-location with that cloud's data and identity. Multi-cloud organizations should explicitly decide whether context is centralized in one vendor-neutral layer or federated by cloud, and test cross-cloud identity and export.
- **Versus Neo4j/open-source graph:** A managed service trades control and portability for lower operations. If multi-hop reasoning and graph modeling are core, compare path query expressiveness, provenance properties, and exportability rather than marketing category.

### Newcomer first-week path

Day 1: confirm official product name, GA/preview status, region support, and supported connectors from official documentation; record the checked date. Day 2: prepare two small synthetic sources (a policy document and an accounts table). Day 3: connect them with a least-privilege role and inspect captured evidence. Day 4: query through an authorized and an unauthorized principal; verify evidence and denial. Day 5: update one source, observe refresh/freshness, and export sample context. If any step is unavailable, write it down as an acceptance gap rather than filling it with assumptions.

## Data trace: S3 source to identity-aware context

This synthetic trace illustrates the expected evaluation shape for an AWS-managed context service. Because service names and schemas vary by account and release status, verify actual fields and availability in official documentation before treating this as an API contract.

### Input

Synthetic source material:

```text
s3://northstar-demo/policies/policy_credit.txt   (version 2026-11-01)
s3://northstar-demo/accounts/accounts.csv        (snapshot 2026-12-21T06:00Z)
s3://northstar-demo/invoices/invoices.csv        (snapshot 2026-12-21T06:00Z)
```

Excerpt:

```csv
account_id,name,region,segment,credit_limit,contract_value
A-100,Northwind GmbH,EMEA,Enterprise,50000,240000
A-200,Blue Harbor Ltd,EMEA,Midmarket,20000,90000
```

IAM context: `FinanceAnalyst` can read the accounts/invoices prefixes and policy; `RestrictedSupport` can read the policy but not the credit-limit field. Source connection uses a dedicated read-only role and KMS-encrypted storage.

### Intermediate

After connector ingestion and curation, the managed context graph should expose editable nodes/edges with evidence rather than opaque chunks:

```json
{
  "nodes": [
    {"id": "A-200", "type": "Account", "label": "Blue Harbor Ltd", "region": "EMEA", "evidence": {"source": "s3://northstar-demo/accounts/accounts.csv", "snapshot": "2026-12-21T06:00Z"}},
    {"id": "INV-1003", "type": "Invoice", "status": "OPEN", "amount": 7000.00, "evidence": {"source": "s3://northstar-demo/invoices/invoices.csv", "key": "INV-1003"}},
    {"id": "POL-credit", "type": "Policy", "label": "Credit approval policy", "evidence": {"source": "s3://northstar-demo/policies/policy_credit.txt", "version": "2026-11-01"}}
  ],
  "edges": [
    {"from": "INV-1003", "type": "billed_to", "to": "A-200", "status": "approved", "evidence": "invoices.csv row INV-1003"},
    {"from": "POL-credit", "type": "governs", "to": "INV-1003", "status": "approved", "evidence": "policy_credit.txt paragraph 3"}
  ],
  "curation": {"reviewed_by": "finance-steward", "reviewed_at": "2026-12-21T08:30:00Z", "rejected_items": ["unsupported-vendor-edge"]}
}
```

A retrieval call for `SupportAgent` must apply identity at query time and return a policy decision with the evidence envelope:

```json
{
  "caller": {"principal": "support-user-17", "role": "SupportAgent", "allowed_prefixes": ["s3://northstar-demo/policies/"]},
  "question": "What is the goodwill credit approval limit and which account does INV-1003 belong to?",
  "policy_decision": {"allowed": true, "redactions": ["credit_limit", "contract_value"], "source_acl_check": "passed"},
  "context": [
    {"fact": "INV-1003 is billed to A-200", "path": "INV-1003 -> A-200", "evidence": "invoices.csv row INV-1003"},
    {"fact": "A support agent may propose a goodwill credit up to USD 100; above that requires Finance Manager approval", "evidence": "policy_credit.txt version 2026-11-01"}
  ],
  "freshness": {"policy_version": "2026-11-01", "snapshot": "2026-12-21T06:00Z"}
}
```

### Output

```text
Context-grounded answer (SupportAgent):
INV-1003 (USD 7,000.00, open) is billed to account A-200, Blue Harbor Ltd (EMEA).
Credit limit and contract value are not available to your role.
A support agent may propose a goodwill credit up to USD 100; above that, Finance
Manager approval is required (policy version 2026-11-01).

Denied test (principal without policy prefix access):
The policy text is not available to this principal; no content or metadata is returned.
```

Operational checks for this trace: update `policy_credit.txt` to a new version and confirm the answer cites the new version and shows freshness; revoke the test role's policy access and confirm cache invalidation; attempt to query an unapproved/proposed graph edge and verify it is excluded from trusted context. If the service cannot return source version and permission decision, treat that as an acceptance gap rather than filling it in with prompt wording.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Managed connectors and retrieval reduce undifferentiated engineering | Product naming/features may be new or preview; verify GA and regions |
| Natural fit for AWS IAM, encryption, logging, and agent services | Strong AWS-centric dependency; cross-cloud and on-prem integration needs work |
| Evidence linking can reduce hallucinated answers | Identity/source ACL propagation must be verified per connector |
| Scales operationally without running your own graph stack | Ontology depth, constraints, and action governance may be limited |
| MCP/API access fits agent clients | Export and portability of managed context may be lossy or feature-specific |

**Best at:** AWS-native enterprises wanting faster, managed, identity-aware context for agents. **Poor fit:** multi-cloud/on-prem portability-first strategies or deep operational ontology/action requirements not yet supported.

## Limitations and risks

- **Maturity and regions:** service availability and feature set can differ by region and account; verify current status.
- **Connector coverage:** unsupported sources require custom ingestion.
- **Permission fidelity:** source ACLs may not map perfectly to IAM/principal-based policies.
- **Provenance:** connector-level evidence may skip sentence-level provenance or transformation derivations.
- **Lock-in:** managed context graph structures, tool definitions, and policies may not export cleanly.
- **Cost:** indexing, storage, queries, and agent calls contribute to variable cost.
- **Action safety:** treat context retrieval as read-only unless a documented action capability with authorization and audit is used.

## Interoperability

- **Export:** APIs/SDKs for context items and evidence; check formats (JSON, graph exports) and permissions.
- **Standards:** MCP for agent tooling, AWS APIs, IAM policies, JSON; formal RDF/OWL support is not assumed unless documented.
- **Portability test:** retrieve a small set of entities/links with evidence via API, convert to the Northstar JSON graph, and document lost metadata (ACLs, connector state, scores).
- **Second agent client:** connect a different MCP-capable client if supported to verify tool portability rather than semantic portability.

## When to choose it

**Best fit:** AWS-first organizations with clear identity integration, a moderate set of supported sources, and a need for managed permission-aware retrieval.

**Poor fit:** enterprises needing strict standards-based ontology export, deep constraints/reasoning, or operational actions across non-AWS systems.

**Procurement questions:** Which features are GA in our regions? Which connectors are supported and how are ACLs mapped? What evidence and version are returned? What is exported? How is pricing metered?

**Acceptance checklist:** connect two sources; retrieve with evidence; test allowed/denied principals; observe source update; export sample context; document costs.

## Practical verification and review

Run a permission leakage test as the primary acceptance gate. Create a sensitive synthetic field, confirm an authorized role can retrieve it, and confirm an unauthorized role cannot see it in answers, citations, tool traces, or error messages. Also test stale context: update a source and query immediately, recording latency and freshness indicators. A managed service should make these checks explicit.

## Common mistakes and trade-offs

- **Onboarding a broad data source for a small pilot.** Scope prefixes and tables tightly.
- **Assuming connector metadata is complete provenance.** Check source identity and version capture.
- **Ignoring refresh latency.** State freshness expectations in the agent response.
- **Using administrator roles in the demo.** Test least privilege and deny cases.
- **Treating a managed context graph as a complete ontology.** Map ontology concepts and constraints explicitly.

## Exercises with expected outcomes

1. Connect a synthetic source and retrieve one fact with evidence. **Expected:** answer cites source key, version, and timestamp.
2. Run a two-role access test. **Expected:** the unauthorized role receives no protected content and no metadata leakage.
3. Map retrieved context to Northstar entities and links. **Expected:** identify which concepts are product-native, mapped, or missing.

## Summary

AWS Context is a cloud-managed option for connecting sources and serving identity-aware context to agents in the AWS ecosystem. Its appeal is reduced connector/operations work and integration with AWS identity and agent tooling. Newcomers should verify current GA status and regions, prove permission propagation and evidence fidelity, and plan for portability limits and action boundaries.

## References

- **[PROD-AWS-CONTEXT]** Amazon Web Services, *AWS product and documentation portal*, https://aws.amazon.com/ and https://docs.aws.amazon.com/.
- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.
