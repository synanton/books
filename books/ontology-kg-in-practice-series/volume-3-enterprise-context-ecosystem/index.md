# Enterprise Context Ecosystem

## Products, Architecture, and Practical Engineering for AI-Ready Knowledge

**Volume III of Ontology and Knowledge Graph Engineering in Practice**  
**Status:** Technical draft — product status and quick starts require revalidation before release

### Audience

Solution and enterprise architects, data and analytics engineers, ontology and knowledge graph engineers, AI and agent engineers, technical leads, product owners, and domain stewards. The book assumes basic familiarity with APIs, databases, data pipelines, and LLM applications. RDF/OWL, property graphs, MCP, and vendor-specific platforms are introduced when needed.

### Promise

By the end of this book, readers can select, evaluate, and use enterprise context products, understand what each product contributes to an agent architecture, explain each product's pros, cons, and trade-offs to a newcomer, and design an interoperable context ecosystem without confusing a vendor's product boundary with the enterprise's knowledge architecture.

### How to use this volume

- **Newcomers to the field:** read Part I first, then Chapters 5–16 for product overviews and choose two or three Tier 1 quick starts. Complete the vendor-neutral Northstar labs before opening a paid tenant.
- **Architects and evaluators:** use the common product template in Chapters 6–16, the comparison matrix in the back matter, and the workload-based decision tree in Chapter 24.
- **Engineers:** run the companion example, then compare the same Northstar questions against a real product in a sandbox.
- **Data samples:** Chapters 1–5 and the product chapters include synthetic input → intermediate → output traces that can be reused as acceptance-test fixtures.
- **Domain stewards:** focus on Chapter 2, Chapter 3, Chapter 20, and the governance and limitations sections of each product chapter.

### Evidence and maturity labels

Product features change quickly. This volume therefore separates official documentation from book-team observation and design advice:

- **GA:** generally available according to official documentation; region, edition, and SKU qualifications still apply.
- **Preview / Beta:** limited availability; not production-equivalent by default.
- **Experimental:** research code, early access, or prototype capability.
- **Documented:** described by the vendor or project documentation; not independently tested by the book team.
- **Tested:** reproduced by the book team with the environment and date recorded. No cloud-tenant quick start in this draft claims **Tested** unless the companion verification record says so.
- **Recorded:** a preserved historical result; it may not reproduce on the current checkout or tenant.
- **Planned:** roadmap or announced intention; never an implemented feature.
- **Engineering recommendation:** the authors' reasoned fit assessment, with criteria shown.

### Companion example

The vendor-neutral Northstar scenario, synthetic data, ontology, provider-neutral context tools, and local tests live in [`examples/enterprise-context-ecosystem/`](../../../examples/enterprise-context-ecosystem/README.md). The core labs run offline without a cloud account. Vendor quick starts are optional guided walkthroughs with prerequisites, likely charges, cleanup, and an explicit tested-status statement.

### Model-internals companion

For the technical background behind enterprise AI and agent architectures—tokenization, Transformer blocks, attention/KV cache, quantization/pruning, distillation, LoRA/QLoRA, and specialized-model evaluation—see the standalone companion [**LLMs as a Rail Yard — Explained Visually**](../../companions/llm-explained-visually/book.md) ([editorial contract](../../companions/llm-explained-visually/editorial-contract.md)). Volume III keeps ownership of context products, context architecture, authorization, and governed actions rather than repeating model-internals explanations.

## Contents

### Part I — The Context Problem

1. [Why Enterprise AI Needs Context](chapters/01-why-enterprise-ai-needs-context.md)
2. [The Vocabulary: Context, Semantics, Ontology, Graph, Catalog, and RAG](chapters/02-context-vocabulary.md)
3. [From Semantic Layer to Operational Ontology](chapters/03-semantic-layer-to-operational-ontology.md)
4. [The Enterprise Context Reference Architecture](chapters/04-enterprise-context-reference-architecture.md)

### Part II — Product Landscape and Platform Strategies

5. [How to Read a Context Product](chapters/05-how-to-read-a-context-product.md)
6. [Databricks Unity Ontology and Unity Catalog](chapters/06-databricks-unity-ontology.md)
7. [Snowflake Horizon Context, Business Ontology, and Cortex](chapters/07-snowflake-horizon-context.md)
8. [Palantir Foundry Ontology and AIP](chapters/08-palantir-foundry-ontology.md)
9. [AWS Context](chapters/09-aws-context.md)
10. [Google Cloud Knowledge Catalog](chapters/10-google-cloud-knowledge-catalog.md)
11. [Microsoft Fabric IQ and Ontology](chapters/11-microsoft-fabric-iq.md)
12. [Neo4j Context Engine and Graph-Based Context](chapters/12-neo4j-context-engine.md)
13. [NVIDIA Agent Knowledge Foundation and Auto-Ontology](chapters/13-nvidia-agent-knowledge-foundation.md)
14. [dbt Semantic Layer, MetricFlow, and MCP](chapters/14-dbt-semantic-layer.md)
15. [Atlassian Teamwork Graph and Domain-Specific Context](chapters/15-atlassian-teamwork-graph.md)
16. [Open-Source and Composable Alternatives](chapters/16-open-source-composable-alternatives.md)

### Part III — Engineering the Context Layer

17. [Ingestion, Connectors, and Evidence Preservation](chapters/17-ingestion-connectors-evidence.md)
18. [Entity Resolution and the Identity Problem](chapters/18-entity-resolution-identity.md)
19. [Modeling Semantics and Ontologies](chapters/19-modeling-semantics-ontologies.md)
20. [Governance, Security, and Semantic Operations](chapters/20-governance-security-semops.md)

### Part IV — Agents, Tools, and Actions

21. [MCP, APIs, and Agent Integration Patterns](chapters/21-mcp-apis-agent-integration.md)
22. [From Grounded Answers to Governed Actions](chapters/22-grounded-answers-governed-actions.md)

### Part V — Evaluation, Operations, and Selection

23. [Evaluation, Observability, and Context Quality](chapters/23-evaluation-observability-context-quality.md)
24. [Choosing, Combining, and Operating an Enterprise Context Ecosystem](chapters/24-choosing-operating-context-ecosystem.md)

## Product comparison and evidence convention

Every product chapter uses the same template: at a glance, problem, conceptual model, architecture, feature walkthrough, newbie quick start, worked use case, advantages and disadvantages, limitations, interoperability, fit criteria, verification, exercises, summary, and references. Source IDs resolve in each chapter's References and in `knowledge-base/sources/source-catalog.jsonl`. Product status snapshots live in `knowledge-base/products/product-status.json`.

**Important:** a passing build validates structure, links, diagram assets, and citation resolution. It does not prove that a vendor feature is GA, that a tenant walkthrough was executed, or that a model is semantically correct.
