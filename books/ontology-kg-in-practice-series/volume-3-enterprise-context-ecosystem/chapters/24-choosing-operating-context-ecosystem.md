# Choosing, Combining, and Operating an Enterprise Context Ecosystem

## Learning objectives and prerequisites

After this chapter, you should be able to:

- select products based on workload, constraints, maturity, and exit path rather than category hype;
- design a small proof of concept and scorecard with explicit criteria;
- combine products across warehouse, graph, catalog, semantic, and agent layers;
- operate the ecosystem with owners, contracts, security, and lifecycle management;
- explain the ecosystem to a newcomer in plain language.

Prerequisites are Chapters 1–23. This chapter is an engineering and procurement synthesis, not vendor advice.

## Start from the workload, not the product category

The most common procurement mistake is starting with "we need an ontology platform" or "we need a context engine" and comparing feature lists. Start instead with the workload:

1. **Which decisions or actions** must be supported?
2. **Which questions** must be answerable, with what evidence and accuracy?
3. **Which identities and permissions** must be enforced?
4. **Which sources** are authoritative, how fresh, and how heterogeneous?
5. **Which writes**, if any, must be governed?
6. **What constraints** apply: cloud, data residency, budget, skills, standards, lock-in, region, timeline?

These answers define a workload profile. Products are then evaluated against that profile.

![Figure 24.1 — Vendor-neutral composable context architecture](../../shared/diagrams/build/v3-vendor-neutral-composable.svg)

*Figure 24.1. A vendor-neutral architecture separates sources and evidence, semantic/metric definitions, ontology/graph, identity and policy, retrieval/tools, actions, and evaluation, allowing products to implement layers without becoming the architecture. Source: `shared/diagrams/v3-vendor-neutral-composable.dot`.*

## Workload profiles and product fit

| Workload profile | Strong candidate components | Why |
|---|---|---|
| Governed analytics Q&A on one warehouse | dbt Semantic Layer + warehouse semantic views/catalog (Snowflake Horizon or Databricks Unity Catalog; Google Knowledge Catalog for BigQuery; Fabric semantic models for Power BI) | Metrics/joins defined near data; policies native; lower data movement |
| Lakehouse context attached to assets | Databricks Unity Ontology/Catalog; Fabric IQ/Ontology; Google Knowledge Catalog | Context near governed data, steward workflows, native agent integration |
| Operational entities, links, and governed actions | Palantir Foundry Ontology/AIP; custom operational ontology on graph + action service | Objects, links, actions, security, audit are first-class |
| Multi-hop relationship reasoning | Neo4j Context Engine/graph database; RDF store (Jena/RDF4J/GraphDB/Stardog) | Traversal and paths; explainable graph context |
| Custom/portable knowledge pipeline | NVIDIA components + open-source stack + MCP wrappers | Maximum control and standards portability; requires platform engineering |
| Work/collaboration context | Atlassian Teamwork Graph/Rovo linked to enterprise ontology | Work status and decisions complement master data |
| Cloud-managed identity-aware retrieval | AWS Context or other cloud-managed context services | Reduced connector/ops burden; identity integration (verify maturity) |

No product is the default winner. A good architecture often combines, for example, dbt/Snowflake semantic metrics, a graph projection of customer/product relationships, an ontology layer, and MCP tools with an agent runtime.

## Decision framework: buy, build, combine

![Figure 24.2 — Workload-based selection decision tree](../../shared/diagrams/build/v3-selection-decision-tree.svg)

*Figure 24.2. Start with the question and action class, constraints, and required maturity; evaluate buy, compose, or build paths and validate with a proof of concept. Source: `shared/diagrams/v3-selection-decision-tree.dot`.*

Ask in order:

1. **Is the need analytical metrics, entity relationships, documents, work context, or governed actions?** Different layers solve different needs.
2. **Which deployment and data-residency constraints apply?** On-prem/self-hosted needs narrow the field.
3. **How mature must the capability be?** Production-critical needs GA and vendor support; previews require a fallback plan.
4. **How important is portability?** Strict exit requirements favor open standards or vendor export guarantees; managed convenience may justify lock-in for a bounded workload.
5. **Do we have platform engineering capacity?** Composable and open-source options trade license cost for operations.
6. **What is the identity and security architecture?** Prefer tools that propagate caller identity and source policy.
7. **What is the total cost of ownership?** Include connectors, integration, governance/stewardship, training, operations, and egress/compute.
8. **What is the exit path?** Export formats, data access, queries, models, and contracts; record lost semantics.

## Proof-of-concept design

A fair PoC is small, synthetic or safely anonymized, and comparable across candidates:

- **Scope:** one business domain, two sources, 5–10 golden questions plus negative cases, one optional action proposal.
- **Duration:** time-boxed (for example, 2–4 weeks) with clear stop/go criteria.
- **Evaluation:** use the same Northstar-like questions for each candidate; measure dimensions from Chapter 23; record setup effort, cost estimate, and limitations.
- **Security:** test allowed and denied identities, revocation, and field/row filters. Do not evaluate with admin credentials only.
- **Portability:** export the model and context and test import into the companion format or another tool.
- **Evidence:** record environment, product version/status date, commands/UI steps, outputs, and who ran them. Do not present vendor demo recordings as independent tests.

### Example scorecard (weights depend on workload)

| Criterion | Example evidence | Weight guidance |
|---|---|---|
| Semantic fit (metrics/entities/relations) | Golden questions pass; definitions correct | High for all |
| Identity/security | Negative permission tests; revocation | Non-negotiable threshold |
| Provenance/evidence | Answers cite source/version/spans/paths | High |
| Governance | Draft/review/publish/version/rollback | Medium–high |
| Action safety (if applicable) | Precondition/approval/idempotency tests | Threshold if writes |
| Integration/interoperability | Export, APIs/MCP, second client | Medium–high |
| Maturity/support | GA regions, SLAs, roadmap | Threshold for production |
| TCO and skills | Setup estimates, licenses, ops, training | High |
| Time to first value | Days to meaningful question | Medium for pilot, lower for scale |

Use thresholds for must-have criteria (for example, no permission leakage, export path, regulatory region) rather than averaging them away.

## Combining products without duplicating truth

If combining, define an authority matrix:

| Concern | Single authority | Consumers | Sync/projection |
|---|---|---|---|
| Metric definitions | dbt semantic model / warehouse semantic layer | BI, agents | Query/service API; cache |
| Entity types/relationships | Ontology repository / operational platform | Graph, agents, catalog | Versioned projection with provenance |
| Canonical identity | Identity resolution service/reference | Graph, semantic layer, actions | Crosswalk API/table; reproject on change |
| Access policies | Identity/policy system + source systems | Retrieval, tools, actions | Policy-aware retrieval; revocation tests |
| Document evidence | Source repositories + evidence index | Search/agents | Versioned snapshots; citations |
| Actions | Action services/workflow platform | Agents | Typed tools, approvals, audit |
| Evaluation | Golden set/test service | All layers | Regression tests, telemetry |

Never let two systems silently own the same definition. If duplication is unavoidable, document the mapping and reconciliation process.

## Operating model

- **Ownership:** domain owners for definitions, platform team for services, security for policies, AI product owners for agents/tools.
- **Change management:** versioned models/prompts/tools, automated tests, staged rollout, rollback, and post-incident review.
- **Runbooks:** connector failures, stale content, wrong merge/split, permission incident, action failure/reconciliation, model/tool outage.
- **Cost management:** query/cache policy, embedding/index refresh, warehouse compute, model tokens, log retention.
- **Exit/migration:** periodic export tests; maintained mappings to vendor-neutral formats; avoid relying on undocumented product features for critical semantics.

## Newcomer's 30-day plan

A newcomer can learn the ecosystem with this sequence:

1. **Week 1:** read Chapters 1–5; complete the local Northstar example and tests; understand vocabulary and reference architecture.
2. **Week 2:** study two product chapters aligned with the organization's platform (for example, one warehouse semantic/catalog product and one graph/ontology product); catalog their scope and limitations using the template.
3. **Week 3:** build a golden question set (5–10 questions) and run a sandbox trial of one product with synthetic data; test negative permissions and evidence.
4. **Week 4:** write an evaluation note with pros, cons, costs, maturity status, export path, and recommendation for a narrow workload; share with a steward and security reviewer.

Expected outcome: the newcomer can explain which product solves which layer, what it does not solve, how a user/agent consumes it, and how to verify a claim rather than repeat marketing.

## Worked use case

Northstar's leadership asks for an "enterprise AI knowledge platform." The team maps workloads: Finance needs governed metrics; Sales/Support need customer/account relationships and policy answers; Operations needs a governed credit action; Product teams need work context from Atlassian. The proposed ecosystem:

- dbt or Snowflake semantic layer for metrics;
- Neo4j or operational ontology for account/invoice/ticket relationships and paths;
- evidence catalog/search for policies with versioning;
- Atlassian Teamwork Graph for work context, linked by product/account IDs;
- MCP tools with user-delegated identity and evidence envelopes;
- action service for credit proposals with approval/idempotency/audit;
- golden set and telemetry for evaluation.

They do not buy one product to replace all layers. They assign a single authority per concern and test identity, evidence, action, and export. A newcomer can trace a question through each layer.

## Practical verification and review

Before finalizing a selection, run a red-team review of the proposal:

- What happens if a source is stale or a connector fails silently?
- What happens if a user's access is revoked?
- Can an agent bypass the approved tool and query raw data?
- What happens on duplicate action retry or partial failure?
- What can be exported if the vendor changes pricing or exits?
- Which preview features are in the critical path?
- Who owns each definition and incident?

Document answers and owners. Review with security, legal/compliance as applicable, and domain stewards.

## Common mistakes and trade-offs

- **Buying one platform to rule all layers.** Products have boundaries; architecture spans them.
- **Unweighted scoring.** Important thresholds get diluted.
- **Demo-driven selection.** Test negative cases and export yourself.
- **Ignoring stewardship capacity.** Context systems require ongoing curation.
- **Overbuilding.** Start with the narrow workload and expand based on measured value.
- **No exit plan.** Revisit export tests and contract terms periodically.
- **Treating preview as production.** Previews need fallback plans and explicit risk acceptance.

## Exercises with expected outcomes

1. Create a workload profile and a weighted scorecard for two Northstar workloads. **Expected:** criteria, thresholds, and evidence sources are explicit; no single unweighted total.
2. Design an authority matrix for a combined stack. **Expected:** each concern has one authority and defined consumers/sync.
3. Run the red-team review questions and assign owners. **Expected:** at least one architectural or contractual change from the review.

## Summary

Selecting and operating an enterprise context ecosystem starts from workloads, constraints, and evidence requirements, not product labels. Use a common template, golden questions, permission/action negative tests, TCO, and portability checks. Combine products with one authority per concern and explicit contracts. Newcomers can contribute quickly by learning the vocabulary, running the vendor-neutral example, testing one product honestly, and producing a scoped evaluation note with pros, cons, limitations, and exit path.

## References

- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/` labs, golden questions, and verification record.
- **[PROD-DATABRICKS-ONTOLOGY]** Databricks, *official documentation*, https://docs.databricks.com/.
- **[PROD-SNOWFLAKE-HORIZON]** Snowflake, *Horizon documentation*, https://docs.snowflake.com/en/user-guide/snowflake-horizon.
- **[PROD-PALANTIR-FOUNDRY]** Palantir, *Foundry Ontology documentation*, https://www.palantir.com/docs/foundry/ontology/overview/.
- **[PROD-AWS-CONTEXT]** AWS, *product and documentation portal*, https://aws.amazon.com/ and https://docs.aws.amazon.com/.
- **[PROD-GCP-KNOWLEDGE-CATALOG]** Google Cloud, *Knowledge Catalog documentation*, https://cloud.google.com/knowledge-catalog.
- **[PROD-MS-FABRIC-IQ]** Microsoft, *Fabric documentation*, https://learn.microsoft.com/en-us/fabric/.
- **[PROD-NEO4J-CONTEXT]** Neo4j, *documentation*, https://neo4j.com/docs/.
- **[PROD-NVIDIA-AKF]** NVIDIA, *developer documentation*, https://developer.nvidia.com/.
- **[PROD-DBT-SEMANTIC]** dbt Labs, *Semantic Layer documentation*, https://docs.getdbt.com/docs/build/semantic-models.
- **[PROD-ATLASSIAN-TWG]** Atlassian, *developer and product documentation*, https://developer.atlassian.com/ and https://www.atlassian.com/.
- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
