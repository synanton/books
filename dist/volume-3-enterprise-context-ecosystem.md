---
title: "Enterprise Context Ecosystem"
subtitle: "Products, Architecture, and Practical Engineering for AI-Ready Knowledge"
description: "A product-oriented, evidence-labelled field guide to enterprise context products, semantic and operational ontologies, reference architecture, governance, agent integration, evaluation, and ecosystem selection."
author: "Andrei Minin"
email: "aminin@synanton.org"
date: "2026-12-21"
lang: "en"
identifier: "ontology-kg-in-practice-volume-3-enterprise-context-ecosystem"
rights: "Technical draft. Cited standards and source materials retain their respective rights."
---

# About This Volume {#about}

**Author:** Andrei Minin  
**Contact:** [aminin@synanton.org](mailto:aminin@synanton.org)  
**Series:** Ontology and Knowledge Graph Engineering in Practice  
**Volume:** 3 of 3  
**Status:** Technical draft — 2026-12-21

A product-oriented, evidence-labelled field guide to enterprise context products, semantic and operational ontologies, reference architecture, governance, agent integration, evaluation, and ecosystem selection.

This edition is a technical draft. It is not a substitute for the cited standards, project documentation, or human review. Source and implementation claims retain the evidence labels used in the chapters.

## Audience

Solution and enterprise architects, data and analytics engineers, ontology and knowledge graph engineers, AI and agent engineers, technical leads, product owners, and domain stewards. The book assumes basic familiarity with APIs, databases, data pipelines, and LLM applications. RDF/OWL, property graphs, MCP, and vendor-specific platforms are introduced when needed.

## Promise

By the end of this book, readers can select, evaluate, and use enterprise context products, understand what each product contributes to an agent architecture, explain each product's pros, cons, and trade-offs to a newcomer, and design an interoperable context ecosystem without confusing a vendor's product boundary with the enterprise's knowledge architecture.

## How to use this volume

- **Newcomers to the field:** read Part I first, then Chapters 5–16 for product overviews and choose two or three Tier 1 quick starts. Complete the vendor-neutral Northstar labs before opening a paid tenant.
- **Architects and evaluators:** use the common product template in Chapters 6–16, the comparison matrix in the back matter, and the workload-based decision tree in Chapter 24.
- **Engineers:** run the companion example, then compare the same Northstar questions against a real product in a sandbox.
- **Domain stewards:** focus on Chapter 2, Chapter 3, Chapter 20, and the governance and limitations sections of each product chapter.

## Evidence and maturity labels

Product features change quickly. This volume therefore separates official documentation from book-team observation and design advice:

- **GA:** generally available according to official documentation; region, edition, and SKU qualifications still apply.
- **Preview / Beta:** limited availability; not production-equivalent by default.
- **Experimental:** research code, early access, or prototype capability.
- **Documented:** described by the vendor or project documentation; not independently tested by the book team.
- **Tested:** reproduced by the book team with the environment and date recorded. No cloud-tenant quick start in this draft claims **Tested** unless the companion verification record says so.
- **Recorded:** a preserved historical result; it may not reproduce on the current checkout or tenant.
- **Planned:** roadmap or announced intention; never an implemented feature.
- **Engineering recommendation:** the authors' reasoned fit assessment, with criteria shown.

## Companion example

The vendor-neutral Northstar scenario, synthetic data, ontology, provider-neutral context tools, and local tests live in `examples/enterprise-context-ecosystem/`. The core labs run offline without a cloud account. Vendor quick starts are optional guided walkthroughs with prerequisites, likely charges, cleanup, and an explicit tested-status statement.

## Reading the evidence labels

A passing schema, parser, validator, or query does not establish semantic correctness. Repository behavior is pinned to the revisions recorded in `shared/evidence-status.md`. Recorded experiments are not automatic reproductions.


# Chapter 1. Why Enterprise AI Needs Context {#chapter-1}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain why foundation models alone cannot answer questions about an enterprise's definitions, permissions, relationships, or current state;
- recognize six recurring enterprise-AI failure modes and the context capability each failure requires;
- distinguish context that is merely retrieved text from context that is governed, identity-aware, and traceable;
- describe the Northstar synthetic company used throughout this volume.

Prerequisites are basic experience with APIs, relational data, and LLM applications. No semantic-web or graph-database background is assumed; later chapters introduce those terms.

## Why the model is not the enterprise

A large language model learns statistical patterns from training data. It does not contain your finance team's current definition of an active customer, the fact that account `A-1042` was merged into `A-0991` last Tuesday, the warranty rule that changed at midnight, or the rule that a support agent may not see contract pricing. Those facts live in operational systems, curated semantic models, policies, documents, and relationships between them.

When an enterprise asks an agent a question such as *"Which enterprise accounts have overdue invoices but no open support ticket?"*, the answer depends on more than language fluency. It depends on four different things:

1. **Definitions:** what "overdue" means, which invoice date is authoritative, and which customer identity is canonical.
2. **Relationships:** how accounts, contracts, invoices, payments, orders, and tickets connect.
3. **Authority and provenance:** which source and version supports each fact, and whether the caller is allowed to see it.
4. **Operational state:** whether an action was already taken and whether the current state changed since retrieval.

![Figure 1.1 — Common enterprise context failure modes](diagrams/v3-failure-modes.svg)

*Figure 1.1. Enterprise AI failures usually come from missing or ungoverned context rather than insufficient model eloquence. Source: `shared/diagrams/v3-failure-modes.dot`.*

## Concrete failure modes

| Failure | What the user sees | Root cause | Needed capability |
|---|---|---|---|
| Ambiguous metric | Finance and Sales report different active-customer counts | Two definitions share one label; no owner or version | Governed semantic layer and domain ownership |
| Identity collision | Answers mix two customers with similar names | No canonical entity ID or cross-system mapping | Entity resolution and identity resolution |
| Stale policy | Agent cites a withdrawn discount rule | Retrieved document has no effective date or freshness check | Versioned context, timestamps, and retrieval filters |
| Incorrect join | Revenue is multiplied by duplicate line items | Agent improvises SQL over raw tables | Validated semantic model or query template |
| Permission leakage | User sees another region's contract terms | Retrieval uses service identity instead of user identity | Identity-aware retrieval and policy propagation |
| Unsafe action | Agent issues a refund without approval | Read path connected directly to write path | Action model, preconditions, approval, and audit |

These modes are not equally severe, but they share a design implication: **retrieval quality and semantic correctness are separate concerns from answer fluency**. A confident paragraph can be wrong because the retrieval layer picked the wrong customer, the semantic layer joined on the wrong key, or the source was older than the question requires.

## Why RAG alone does not solve the problem

Retrieval-augmented generation (RAG) usually means embedding a corpus, retrieving chunks similar to a question, and placing those chunks in the prompt. That pattern is useful for unstructured documents, but enterprises quickly hit its limits:

- **Chunk similarity is not definition control.** A retrieved wiki page can describe a popular but obsolete definition.
- **Text chunks lose relationships.** "Account A is owned by Team B, whose contract C covers product P" may be split across three documents.
- **Embeddings do not preserve permissions.** Vector search can return chunks the asking user may not access unless authorization is applied before or during retrieval.
- **Citations are not provenance.** Linking a document does not prove which sentence, version, or approval decision supports a fact.
- **Actions need more than retrieval.** Executing a credit note requires preconditions, authorization, idempotency, and audit, not a better prompt.

Context products exist to supply these missing capabilities. They range from governed semantic layers and metadata catalogs to knowledge graphs, ontology platforms, context engines, and operational action models.

## Meet Northstar

This volume uses one consistently synthetic company, **Northstar**, to make product comparisons concrete. Northstar sells equipment and services to business customers. Its landscape includes:

- a warehouse with relational tables for `customer`, `account`, `contract`, `order`, `invoice`, `payment`, `shipment`, and `support_ticket`;
- a small dbt semantic project defining revenue and order metrics;
- an ontology draft describing entities, relationships, constraints, and identifiers;
- a document wiki containing policies, product notes, and onboarding procedures;
- a collaboration workspace with projects, pages, and tasks;
- a graph representation of selected entities and multi-hop relationships;
- synthetic roles — Finance Analyst, Sales Representative, Support Agent, and Data Steward — with deliberately different permissions;
- a conflict: Finance defines an **active customer** as one with an invoice in the last 90 days, while Sales defines it as one with an open opportunity or order in the last 180 days;
- a controlled action: issuing a goodwill credit requires a reason, an approval threshold, and an audit record.

All Northstar data is synthetic and lives in `examples/enterprise-context-ecosystem/`. The scenario is intentionally small so a newcomer can trace one entity, one metric, one permission, and one action without learning a vendor product first.

## A beginner's mental model

For a newcomer, the easiest way to understand enterprise context is to ask three questions about any product:

1. **What does it know?** Does it model metrics, entities, documents, relationships, or all of them?
2. **Who approved it?** Is the knowledge inferred automatically, drafted by a steward, or published through a review gate?
3. **How is it consumed?** Does it provide a SQL query interface, a graph query, an API, MCP tools, or an agent runtime?

A product can be excellent at one question and weak at another. That is why comparing products by marketing category — "ontology platform," "context engine," "semantic layer" — is misleading. Chapter 5 provides a consistent product-analysis template, and Chapter 24 turns it into a workload-based selection framework.

## Engineering implication: context is a system, not a prompt

A reliable enterprise context system has at least five separable responsibilities:

- **Ingestion and evidence:** capture source data with identity, time, lineage, and immutable evidence coordinates.
- **Semantic modeling:** define concepts, types, relationships, constraints, metrics, and policies.
- **Curation and governance:** propose changes, review them, publish versions, handle conflicts, and revoke bad knowledge.
- **Serving and retrieval:** expose governed context through query APIs, graph traversal, search, and agent tools under the caller's identity.
- **Action and evaluation:** govern writes, approvals, side effects, and continuous measurement of correctness, leakage, freshness, and cost.

Products often combine several responsibilities and leave others to the customer. Confusing a product's boundary with the enterprise's architecture is the most common strategic mistake in this field.

## Practical verification and review

A useful review question for any AI initiative is: *"Which failure from Figure 1.1 is this feature designed to prevent, and what evidence proves it works?"* If the answer is only "the answer sounds better," the initiative may be improving fluency while leaving definition, identity, permission, and action risks untouched.

For a hands-on review, open the Northstar companion example and identify:

- one metric that has two conflicting definitions;
- one entity that needs a canonical cross-system identifier;
- one document that would be stale if retrieved without a date filter;
- one role that must not see a particular row or object;
- one proposed action that requires approval.

Expected outcome: a short list mapping each issue to a context capability, not to a model prompt.

## Common mistakes and trade-offs

- **Mistaking retrieval for context engineering.** Retrieving more chunks does not fix ambiguous definitions or access control.
- **Buying a product boundary as an architecture.** A vendor platform may solve its own domain well while leaving identity, lineage, or portability unsolved.
- **Centralizing everything too early.** A giant enterprise ontology project can stall; start with high-value questions and a governed path.
- **Ignoring the read/write boundary.** Connecting an agent to read-only context is very different from letting it execute business actions.
- **Skipping provenance for prototypes.** Early shortcuts in identity and evidence become expensive once answers are used in decisions.

## Exercises with expected outcomes

1. Write a one-paragraph failure report for a sales dashboard and an agent that disagree on quarterly revenue. **Expected:** the report separates definition conflict, stale data, join error, and retrieval/ranking error, and proposes a verification question for each.
2. Classify the Northstar "active customer" conflict into the capabilities it touches. **Expected:** semantic definitions, domain ownership, conflict resolution, retrieval filtering, and answer explanation.
3. Choose one read-only question and one write action for Northstar. **Expected:** the read question requires identity-filtered context; the write action additionally requires preconditions, approval, idempotency, and audit.

## Summary

Enterprise AI needs context because models do not own enterprise definitions, relationships, provenance, permissions, or current operational state. Retrieval helps with documents but does not by itself govern semantics, identity, security, or actions. The Northstar scenario provides a small synthetic enterprise in which the same context requirements can be tested against multiple products and against a vendor-neutral example.

## References

- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[PROD-DBT-SEMANTIC]** dbt Labs, *dbt Semantic Layer documentation*, https://docs.getdbt.com/docs/build/semantic-models.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`, synthetic Northstar scenario and verification record.


# Chapter 2. The Vocabulary: Context, Semantics, Ontology, Graph, Catalog, and RAG {#chapter-2}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- define the core terms used by enterprise context products without collapsing them into one another;
- explain the difference between data, metadata, semantics, ontology, taxonomy, and knowledge graph;
- distinguish a semantic layer, a metadata catalog, a context engine, and a RAG system;
- use a layered model to classify a product's primary abstraction and its limitations.

This chapter supplies vocabulary for the rest of the volume. It intentionally avoids deep RDF/OWL tutorial material already covered in Volume I.

## Why vocabulary matters

Vendors use words such as *ontology*, *context*, *semantic layer*, and *knowledge graph* differently. One product's "ontology" is a set of business object types with actions; another's is a formal OWL class hierarchy; another's is a typed page in a catalog. If a team compares these products using the vendor's own label, it will compare incomparable things.

The practical rule is: **keep the vendor's term as its local name, then map it to a shared capability.** For example, "Typed Page in Databricks" might map to a governed knowledge asset backed by an ontology concept; "Business Ontology in Snowflake" might map to curated semantic definitions for analytics; "Object Type in Foundry" might map to an operational entity with links and actions. The shared map comes first; the product vocabulary second.

![Figure 2.1 — The enterprise context vocabulary map](diagrams/v3-context-vocabulary-map.svg)

*Figure 2.1. Related terms overlap but are not interchangeable. Source: `shared/diagrams/v3-context-vocabulary-map.dot`.*

## Working definitions

| Term | Working definition | Typical question it answers |
|---|---|---|
| Data | Recorded values in tables, documents, events, or logs. | What happened or what is stored? |
| Metadata | Data about data: schema, ownership, tags, lineage, quality. | Who owns this, where did it come from, what does it contain? |
| Catalog | Searchable inventory of data and metadata assets with governance. | What assets exist and may I use them? |
| Semantic model | Explicit definitions of business metrics, dimensions, entities, and relationships for a workload. | What does revenue mean and which tables implement it? |
| Semantic layer | Query and governance interface over semantic models. | Can I ask for revenue by region consistently? |
| Taxonomy | Controlled hierarchy of concepts, often with broader/narrower relations. | How are products or risks categorized? |
| Ontology | Explicit model of classes/types, properties, relationships, constraints, and sometimes rules. | What kinds of things exist and how may they relate? |
| Knowledge graph | Instances of entities and relationships, usually with provenance, stored as a graph. | Who is connected to whom and through what path? |
| Context | The subset of knowledge, definitions, state, and evidence needed for a specific reasoning or action. | What must this agent know right now to act safely? |
| Context engine | System that ingests, models, retrieves, ranks, and serves context to agents under policy. | Which context should be given to this agent for this request? |
| RAG | Pattern that retrieves external material and augments a model prompt. | Which passages should inform this answer? |
| Operational ontology | Ontology plus actions, functions, policies, and state transitions over live business objects. | What may this agent change, under which rules? |

## What each term is not

A beginner-friendly checklist helps expose category confusion:

- **A catalog is not an ontology.** A catalog knows that a table exists and who owns it; it does not necessarily define what a customer is or how a contract relates to an invoice.
- **A semantic layer is not a full ontology.** A semantic layer defines metrics and dimensions for analytical queries; it usually does not model arbitrary entities, constraints, or governed actions.
- **A knowledge graph is not automatically an ontology.** A graph can contain data without a rigorous schema; an ontology can exist without any instances.
- **RAG is not a context architecture.** RAG is one retrieval-to-prompt pattern; it does not decide identity, authority, versioning, or action safety.
- **An ontology is not a database.** It is a model of meaning and constraints; products store or implement it in different ways.
- **MCP is not semantic portability.** MCP standardizes tool and resource exchange for clients; it does not guarantee that two systems interpret a concept or identifier the same way.

![Figure 2.2 — Semantic layer, ontology, graph, catalog, and RAG compared](diagrams/v3-layer-comparison.svg)

*Figure 2.2. Each layer emphasizes a different property of context. Mature architectures combine them rather than choosing one. Source: `shared/diagrams/v3-layer-comparison.dot`.*

## A layered model for newcomers

Think of enterprise context as six cooperating layers:

1. **Source layer:** databases, warehouses, SaaS applications, documents, and events.
2. **Evidence layer:** immutable source snapshots, lineage, timestamps, and extraction coordinates.
3. **Semantic layer:** metric definitions, dimensions, joins, validated queries, and business terminology.
4. **Ontology layer:** concepts, types, relationships, constraints, identifiers, and rules.
5. **Graph and retrieval layer:** materialized entities, links, indexes, embeddings, and multi-hop queries.
6. **Agent and action layer:** tools, prompts, authorization, approvals, and audited writes.

A product may implement one layer deeply (for example, a metrics semantic layer) and integrate with others through APIs. A product may also span several layers (for example, an operational ontology platform with an object graph and actions). Neither pattern is inherently better; the enterprise must know which layer is owned, which is delegated, and which is still missing.

## Concrete Northstar example

Consider the question: *"Show revenue for active enterprise customers in EMEA."* Unpacking it reveals several kinds of context:

- **Data:** invoice and order rows in the warehouse.
- **Semantic model:** revenue is recognized invoice amount excluding tax; EMEA is a region dimension; enterprise is a customer segment.
- **Taxonomy or ontology:** "active" and "enterprise" are defined business concepts with owners and effective dates.
- **Catalog:** the finance table is certified and owned by Finance Data; the CRM opportunity table is owned by Sales Operations.
- **Graph:** an account links to contracts, invoices, support tickets, and parent organizations.
- **RAG:** a policy memo explains a temporary revenue exception for Q4.
- **Identity and policy:** a Sales Representative may see their accounts but not all EMEA contract terms.
- **Action model:** changing a customer's segment is a governed write, not an answer.

A single product might answer part of this question, but a safe end-to-end answer requires clear responsibility across layers.

## How to classify a product in one minute

Ask five questions when reading any product chapter:

1. **Primary abstraction:** is the product centered on tables, metrics, catalog assets, entities, graph relationships, documents, or actions?
2. **Authority:** where do definitions come from, and who approves changes?
3. **Identity:** how does it resolve duplicates and permission propagation?
4. **Interface:** does it expose SQL, SPARQL, Cypher, REST, GraphQL, SDKs, or MCP tools?
5. **Exit path:** what can be exported, and what semantics are lost?

Record the answers even when the product is unfamiliar. This keeps the comparison grounded in capabilities rather than names.

## Practical verification and review

Take a product landing page and a documentation page for any context product. For each claim, write:

- the product term used by the vendor;
- the shared term from the table above;
- whether the claim is GA, preview, or announced;
- what evidence would be needed to confirm it in a trial.

Expected outcome: you can explain the product to a newcomer in three sentences — what it models, who approves it, and how an agent consumes it — without repeating vendor jargon as if it were a category definition.

## Common mistakes and trade-offs

- **Equating catalog and ontology.** This leads teams to expect relationship reasoning from a metadata catalog.
- **Calling every graph a knowledge graph.** A graph without identity, evidence, or schema may be a visualization, not knowledge.
- **Using RAG as the whole strategy.** RAG optimizes passage retrieval, not authority or permissions.
- **Assuming MCP makes context portable.** Standard tools help integration, but concept and identifier mappings remain the hard problem.
- **Over-formalizing a prototype.** A small taxonomy or validated metric model may deliver more value than a large ontology nobody reviews.

## Exercises with expected outcomes

1. Classify these products in one sentence each: a metadata catalog, a dbt semantic layer, an operational ontology platform, and a graph context engine. **Expected:** each sentence names the primary abstraction, authority mechanism, and agent interface, not just the product category.
2. Mark each statement true or false: "A knowledge graph always has an ontology"; "A catalog stores definitions of business metrics"; "MCP guarantees that two systems share the same meaning." **Expected:** false, not necessarily, false; each answer includes a distinction from the table.
3. For Northstar's "active enterprise customer," list which layers own the definition, the data evidence, and the identity resolution. **Expected:** semantic/ontology layer for definition, evidence/catalog layer for source support, graph or identity service for cross-system identity.

## Summary

Context is an umbrella concept; catalogs, semantic layers, ontologies, knowledge graphs, RAG, and operational ontologies are different responsibilities. Keeping shared definitions separate from vendor vocabulary makes product comparison possible and prevents a newcomer from treating every new label as a new architecture.

## References

- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, https://www.w3.org/TR/rdf11-concepts/.
- **[STD-SKOS]** W3C, *SKOS Simple Knowledge Organization System Reference*, https://www.w3.org/TR/skos-reference/.
- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview*, https://www.w3.org/TR/owl2-overview/.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.


# Chapter 3. From Semantic Layer to Operational Ontology {#chapter-3}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain what a semantic layer models and where its boundary lies;
- explain what an operational ontology adds beyond metrics and dimensions;
- distinguish read-only analytical context from state-changing action context;
- trace the Northstar order-to-cash example across both models.

Prerequisites are the vocabulary from Chapter 2 and basic familiarity with SQL tables and APIs.

## Two different questions

A semantic layer answers **analytical questions**: "What was revenue by region last quarter?" An operational ontology answers **state and action questions**: "May this agent place order `O-1042` on hold, and what changes if it does?"

Both are semantic. They differ in what they commit to:

| Dimension | Semantic layer | Operational ontology |
|---|---|---|
| Primary unit | Metric, dimension, entity, join | Object type, link type, property, action, function |
| Typical workload | BI, dashboards, analytical SQL, grounded metrics | Operations, workflow, agent reasoning and action |
| State | Derived from data refreshes or query-time aggregation | Represents live business state and transitions |
| Constraints | Valid joins, metric filters, dimension values | Cardinality, required properties, invariants, preconditions |
| Actions | Usually absent; read-only | First-class or explicitly governed through functions |
| Audit focus | Definition lineage and query reproducibility | Who changed which object, when, under which policy |
| Failure risk | Ambiguous metric or wrong join | Wrong object identity, unsafe write, stale state, unauthorized side effect |

A semantic layer is therefore a complement to, not a substitute for, an ontology; and an ontology without a metric layer may still be unable to answer governed analytical questions consistently.

![Figure 3.1 — Semantic layer, ontology, graph, and action model](diagrams/v3-semantic-vs-ontology-vs-action.svg)

*Figure 3.1. Analytical metrics, entity ontology, graph relationships, and governed actions are separate but connected layers. Source: `shared/diagrams/v3-semantic-vs-ontology-vs-action.dot`.*

## What a semantic layer contains

A practical semantic model defines:

- **Entities:** business objects such as customer, order, or invoice, often with a primary key.
- **Dimensions:** attributes used for filtering or grouping, such as region, segment, product category, and fiscal quarter.
- **Metrics:** named calculations such as revenue, order count, overdue balance, and average days to pay.
- **Time semantics:** which date column a metric uses, how periods roll up, and whether values are additive.
- **Joins:** approved relationships between entities that avoid fan-out and duplicate counting.
- **Access rules and tests:** who may query which model and which validation tests protect definitions.

The important governance property is that a metric has **one approved implementation** for a given version and scope. Users ask for the metric by name; the layer generates SQL against governed tables.

## What an ontology adds

An ontology models the kinds of things that exist in a domain and how they relate. At a minimum it defines types, properties, relationships, identifiers, and constraints. In a richer form it includes:

- **Identifiers and identity constraints:** a customer may have a CRM ID, ERP ID, and billing ID, but one canonical entity.
- **Cardinality and required properties:** an order belongs to exactly one account and has at least one line item.
- **Relationship semantics:** `placed_by`, `billed_to`, `fulfilled_by`, `owned_by`, and their inverses or restrictions.
- **Rules and temporal validity:** a contract is active only between start and end dates; a discount needs approval above a threshold.
- **Actions and preconditions:** `hold_order`, `issue_credit`, or `escalate_ticket`, with required roles, state checks, and side effects.

An operational ontology adds **a live object graph and a governed action model**. That is a qualitative step: the system no longer only describes the business, it can participate in changing it.

## Northstar order-to-cash example

Northstar's order-to-cash flow includes customer, account, contract, order, order line, invoice, payment, shipment, and support ticket. A compact semantic model might define:

- `revenue` = sum of recognized invoice line amounts excluding tax, filtered to posted invoices;
- `open_order_value` = sum of order line amounts for orders not yet fulfilled or cancelled;
- `overdue_balance` = sum of unpaid invoice amounts where due date is earlier than the as-of date;
- dimensions for region, segment, product category, and fiscal period.

An ontology for the same domain adds:

- `Account` is linked to `Customer` through a parent/child or billing relationship;
- `Order` is placed by an `Account` and fulfilled by one or more `Shipment` records;
- `Invoice` is billed to a `BillingAccount` which may differ from the ordering account;
- `Contract` applies to a set of products over a validity interval;
- `SupportTicket` relates to orders, invoices, and shipments, and may block a collection action;
- an action `IssueGoodwillCredit` requires a reason, a contract reference, an amount below a role-specific threshold, and an approval record.

The semantic layer can answer "overdue balance by region." The ontology can explain which invoice is connected to which contract, which account owns it, whether a shipment dispute exists, and whether an agent may issue a credit.

## Where newbies get confused

Newcomers often ask whether an ontology replaces a semantic layer. Usually it does not. The cleanest division for many enterprises is:

- the semantic layer owns **governed metrics and analytical query contracts**;
- the ontology owns **entity types, relationships, constraints, and operational concepts**;
- the graph holds **instances and paths** derived from both;
- the agent layer owns **tool calling, approvals, and conversation**, consuming context through governed interfaces.

This division is an engineering recommendation, not a standard. Some platforms unify several functions; the important thing is to know which system is authoritative for each definition and how conflicts are resolved.

## From read-only reasoning to governed action

A read-only question has one main risk: the answer is wrong. A write action has additional risks:

1. **Precondition risk:** the target object changed after the agent read it.
2. **Authorization risk:** the caller or agent lacks permission for the action or field.
3. **Semantic risk:** the action's parameters violate ontology constraints.
4. **Side-effect risk:** external systems change inconsistently or partially.
5. **Audit risk:** the organization cannot reconstruct why the action happened.

A mature operational ontology represents these concerns explicitly. A pattern to demand in any product is:

- typed action definition with input schema and preconditions;
- policy check using caller identity and object-level permissions;
- approval or human-in-the-loop gate above a risk threshold;
- idempotency key and transaction or compensation behavior;
- immutable audit event linking actor, intent, context version, and result.

![Figure 3.2 — Layer tension in an operational context product](diagrams/v3-semantic-vs-ontology-vs-action.svg)

*Figure 3.2. The same product may span analytical and operational responsibilities; identify which one is authoritative for each question. Source: `shared/diagrams/v3-semantic-vs-ontology-vs-action.dot`.*

## Practical verification and review

For a real business question, write two columns:

| Column A: analytical part | Column B: operational part |
|---|---|
| Which metric and dimensions? | Which object and relationship path? |
| Which source and as-of date? | Which action or state transition? |
| Which semantic model version? | Which permissions, preconditions, and approvals? |

If a vendor product claims to cover both, ask for a concrete demonstration of each column, including a negative test for unauthorized or invalid actions.

## Common mistakes and trade-offs

- **Starting with action automation.** Many teams rush to let agents "do things" before definitions and identity are stable. Start read-only and add actions one at a time.
- **Using metrics as ontology.** A metric name such as `active_customer_count` does not define what an active customer is for every domain.
- **Over-modeling everything.** Model only concepts needed for governed questions and actions; an unused ontology is maintenance debt.
- **Hiding writes behind read tools.** An API named `get_or_update_customer` is a write path and needs write governance.
- **Forgetting temporal semantics.** Point-in-time state matters both for analytical restatements and operational preconditions.

## Exercises with expected outcomes

1. For Northstar, write one metric definition and one ontology constraint that supports it. **Expected:** the metric uses an approved table, grain, filter, and date; the constraint names a type, property, cardinality, or validity rule.
2. Design a `IssueGoodwillCredit` action with inputs, preconditions, approval rule, and audit fields. **Expected:** includes amount threshold by role, contract/account linkage, reason, idempotency key, approver, and status.
3. Classify three sample agent tasks as read-only, analytical read, or governed write. **Expected:** each classification is justified by the presence of state change, approval, and external side effects.

## Summary

A semantic layer governs metrics and analytical queries; an operational ontology models entities, relationships, constraints, and governed actions over live state. Most enterprises need both, connected through consistent identifiers and governance. The Northstar order-to-cash flow shows how a metric question and an action question use different but related context.

## References

- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview*, https://www.w3.org/TR/owl2-overview/.
- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, https://www.w3.org/TR/rdf11-concepts/.
- **[STD-SHACL]** W3C, *Shapes Constraint Language (SHACL)*, https://www.w3.org/TR/shacl/.
- **[PROD-DBT-SEMANTIC]** dbt Labs, *dbt Semantic Layer documentation*, https://docs.getdbt.com/docs/build/semantic-models.
- **[PROD-PALANTIR-FOUNDRY]** Palantir, *Foundry Ontology documentation*, https://www.palantir.com/docs/foundry/ontology/overview/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.


# Chapter 4. The Enterprise Context Reference Architecture {#chapter-4}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- describe the functional layers of an enterprise context architecture;
- separate control-plane governance from data-plane serving;
- explain deployment variants: warehouse-centric, graph-centric, cloud-managed, and composable;
- identify interfaces, failure domains, and evidence requirements at each boundary.

Prerequisites are Chapters 1–3. The architecture here is an engineering reference, not a vendor product or a mandatory standard.

## A reference architecture, not a product diagram

The purpose of a reference architecture is to make responsibilities and interfaces visible before a vendor is chosen. It answers: where does source evidence enter, where are definitions approved, where are entities and links materialized, how does a caller's identity reach retrieval, how are actions authorized, and how is the result evaluated?

![Figure 4.1 — Enterprise context reference architecture](diagrams/v3-reference-architecture.svg)

*Figure 4.1. Source evidence, semantic models, ontology, graph projections, retrieval, agent tools, governance, and evaluation are connected by explicit interfaces. Source: `shared/diagrams/v3-reference-architecture.dot`.*

## Layers and responsibilities

### 1. Sources and acquisition

Enterprise systems include warehouses, operational databases, SaaS applications, collaboration tools, document repositories, and event streams. Acquisition must preserve source identity, timestamps, schema versions, and permissions. Batch extracts, change data capture, webhooks, and document ingestion are different mechanisms with different freshness and failure behavior.

### 2. Evidence and canonical records

Before semantic modeling, keep evidence that can be audited later: immutable raw snapshots, canonical text, offsets, source keys, extraction metadata, and lineage. This layer answers "what did the source actually say, and when?" It prevents a semantic definition or inferred relation from becoming unattributable.

### 3. Semantic models

Semantic models define metrics, dimensions, entities, joins, and validated query patterns. In warehouse-centric deployments, this layer may be built with dbt, native semantic views, or catalog business definitions. The critical contract is that approved definitions are versioned and queryable by name.

### 4. Ontology and constraints

The ontology layer defines types, properties, relationships, identifiers, cardinality, and rules. Depending on deployment, this may be a formal RDF/OWL ontology, a property-graph schema, object types in a platform, or a combination. Constraints such as SHACL shapes or platform validations protect consistency.

### 5. Identity and graph projection

This layer resolves duplicate entities across systems, creates canonical IDs, and projects curated entities and links into a graph or search index. It should record derivation provenance: which source keys, mappings, rules, and versions produced a link. Projection is not source of truth.

### 6. Retrieval and context serving

Retrieval combines structured query (SQL, SPARQL, Cypher, platform APIs), graph traversal, keyword search, and vector search. It applies caller identity, policy filters, freshness requirements, ranking, and context packaging. The output should carry evidence: source identifiers, version, timestamp, and confidence where applicable.

### 7. Agent interfaces and tools

Agents consume context through APIs, SDKs, MCP tools/resources, or managed agent runtimes. Tool definitions should be declarative, typed, and least-privileged. The agent layer should not bypass retrieval and policy by querying raw sources directly unless explicitly governed.

### 8. Actions and audit

Write actions need their own boundary: typed action definitions, preconditions, authorization, approval workflows, idempotency, transactions or compensation, and audit events. In a separate layer from read retrieval, this boundary can be tested independently.

### 9. Evaluation and operations

Evaluation measures semantic accuracy, retrieval quality, evidence coverage, permission leakage, freshness, action safety, latency, and cost. Operations include monitoring connectors, detecting drift, re-running validation, and handling incidents and rollback.

## Control plane versus data plane

A useful split borrowed from infrastructure engineering is **control plane** versus **data plane**.

- **Control plane:** definitions, ownership, review, approval, versioning, policy configuration, connector setup, and publishing. Changes are deliberate and auditable.
- **Data plane:** ingestion runs, query serving, retrieval, graph traversal, tool calls, and action execution. Traffic is high-volume and must enforce the control-plane decisions.

![Figure 4.2 — Control plane and data plane responsibilities](diagrams/v3-control-vs-data-plane.svg)

*Figure 4.2. Control-plane approvals configure what the data plane may serve; data-plane enforcement must use the caller's identity and current policy. Source: `shared/diagrams/v3-control-vs-data-plane.dot`.*

A common failure is a control plane that stores definitions but a data plane that ignores them — for example, a catalog that labels a table "certified" while an agent queries raw tables directly. Another failure is a data plane that works in a demo tenant but has no way to propagate policy updates or revocations.

## Deployment variants

### Warehouse-centric

The warehouse or lakehouse owns data and often semantic definitions; a catalog or governance layer adds context; a context or ontology feature exposes business objects to agents; retrieval uses SQL or MCP tools against governed models. This variant minimizes data movement but ties context to the analytics platform.

### Graph-centric

Entity and relationship data are modeled in a graph database with ontology constraints or a graph context engine. Multi-hop questions and explainable paths are strong. The risk is graph freshness, identity resolution quality, and duplicating analytical metrics.

### Cloud-managed context services

A cloud provider manages connectors, context graphs, authorization integration, and retrieval. Time-to-value is high for organisations already in that cloud. Risks include region availability, product maturity, lock-in, and the boundary between managed context and your source-of-truth governance.

### Composable

Open-source or best-of-breed components — graph store, semantic layer, catalog, ingestion framework, policy engine, retrieval service — are assembled by the enterprise. Maximum control and portability, but the hidden cost is integration, operations, upgrades, and security testing across components.

A real enterprise may combine variants: warehouse semantic models plus a graph projection plus a cloud context service. The reference architecture should record which system is authoritative for each definition and identity.

## Interfaces and contracts

Document interfaces explicitly. A minimum interface inventory includes:

| Interface | Direction | Contract questions |
|---|---|---|
| Source connector | Source to evidence | Snapshot or CDC? Timestamps? Source permissions? Failure/retry? |
| Evidence store | Evidence to semantic/graph builders | Immutable IDs, offsets, version pins, access control? |
| Semantic API | Agent to semantic layer | Query interface, metric version, row/column policy? |
| Ontology/graph API | Agent to graph | Query language, identity filter, path evidence, limits? |
| Catalog API | Steward to assets | Ownership, certification, draft/publish, audit? |
| Agent tool interface | Agent runtime to tools | MCP/OpenAPI schema, auth, scopes, idempotency? |
| Action service | Agent to business system | Preconditions, approval, audit, compensation? |
| Evaluation service | Test harness to system | Golden set, expected evidence, leakage and action tests? |

## Failure domains

Design for partial failure:

- an ingestion connector stalls and context becomes stale;
- a semantic model version publishes a wrong metric;
- entity resolution merges two customers incorrectly;
- a policy change revokes access but caches still serve old results;
- an action succeeds in one system and fails in another;
- a cloud region or model provider is unavailable.

Each risk needs an operational control: freshness indicators, version rollback, re-linking with review, cache invalidation on policy change, outbox/idempotency patterns, and degraded-mode answers that disclose missing context.

## Practical verification and review

Draw your current or proposed architecture on the reference diagram. Mark every arrow with:

1. the system that owns it;
2. whether it is control plane or data plane;
3. what identity it carries;
4. what evidence it preserves;
5. what happens when it fails.

Expected outcome: at least one previously invisible dependency or missing ownership becomes explicit. If two adjacent boxes are owned by different teams and there is no contract, that interface is a likely future incident.

## Common mistakes and trade-offs

- **Treating the graph as source of truth.** Projections can be rebuilt; source-of-truth decisions should be explicit.
- **Skipping the evidence layer.** Without it, explanations degrade to "the model said so."
- **Centralizing retrieval before permissions.** A shared retrieval service without identity propagation leaks data.
- **One giant control plane.** Governance should be federated by domain with consistent contracts.
- **Assuming cloud-region availability.** Managed context services vary by region and edition.

## Exercises with expected outcomes

1. Place the Northstar warehouse, dbt project, ontology, document wiki, collaboration workspace, and graph on the reference architecture. **Expected:** each artifact maps to a layer and names its owner.
2. Choose two deployment variants for Northstar and list one advantage and one risk for each. **Expected:** warehouse-centric reduces movement but locks context to the platform; graph-centric improves paths but adds freshness and identity work.
3. Define the identity and evidence fields that must cross the retrieval-to-agent interface. **Expected:** caller identity, policy context, source IDs, version, as-of time, and evidence references.

## Summary

The reference architecture separates source evidence, semantic models, ontology, identity, graph projection, retrieval, agent tools, actions, and evaluation, with a control plane governing a data plane. Warehouse-centric, graph-centric, cloud-managed, and composable deployments trade time-to-value, control, portability, and operational burden. Naming responsibilities and interfaces before choosing a product prevents vendor boundaries from becoming architecture boundaries.

## References

- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[STD-OPENAPI]** OpenAPI Specification, https://spec.openapis.org/oas/latest.html.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.


# Chapter 5. How to Read a Context Product {#chapter-5}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- compare enterprise context products using one consistent template;
- separate a vendor's marketing category from its actual system boundary;
- evaluate product maturity, deployment dependencies, security, and portability;
- run a small, honest quick-start acceptance test without confusing a demo with production readiness.

Prerequisites are Chapters 1–4. No prior vendor product experience is required.

## Why a fixed template helps newcomers

Product marketing optimizes for differentiation: every vendor claims to be the "context layer" or the "ontology for AI." A fixed template forces the same questions for every product:

1. **At a glance:** vendor, category, users, use cases, deployment, maturity, official links.
2. **Problem:** what enterprise problem it solves and what it replaces or complements.
3. **Conceptual model:** main nouns, verbs, identity, permissions, and provenance.
4. **Architecture:** control plane, data plane, ingestion, storage, query, agent interfaces.
5. **Feature walkthrough:** a documented sequence with inputs, outputs, and governance boundary.
6. **Newbie quick start:** prerequisites, setup, a small meaningful result, cleanup, and tested status.
7. **Worked Northstar use case:** entities, relationships, source, query, evidence, permissions, optional action.
8. **Advantages and disadvantages:** strengths, weaknesses, and fit trade-offs.
9. **Limitations and risks:** maturity, lock-in, connector coverage, scale, cost, safety.
10. **Interoperability:** export, standards, protocols, and semantic loss.
11. **When to choose it:** best fit, poor fit, procurement questions, acceptance checklist.
12. **Verification, exercises, summary, references.**

## The importance of a tested-status statement

A vendor quick start is a documented recipe, not evidence that the book team executed it. Each quick start in this volume states:

- account type, cloud, region, and edition requirements;
- required roles and permissions;
- estimated setup effort and likely charges;
- required synthetic input data;
- documented steps, with secrets excluded;
- expected result and verification method;
- cleanup and cost-control steps;
- the date the status was checked and whether the book team tested it.

If a tenant cannot be reproduced in CI, the chapter labels the path **Documented walkthrough** and provides a vendor-neutral substitution in the companion example. Never use a screenshot or recorded demo as proof of a fresh reproduction.

## Plain-English reading guide for each product

For newcomers, use four questions before reading product details:

- **What is the product's center of gravity?** Tables and metrics, catalog assets, business entities and actions, documents, or graph relationships?
- **Who is the intended user?** Data engineer, analytics engineer, domain steward, application developer, operations team, or agent runtime?
- **What does the enterprise still have to build?** Identity resolution, policy propagation, connectors, evaluation, and action safety are frequently only partly covered.
- **What is the exit path?** Can definitions, entities, relationships, and evidence be exported in a usable format?

## Product maturity and evidence labels

| Label | Meaning for a reader |
|---|---|
| **GA** | Official docs confirm general availability, subject to region/SKU qualification. |
| **Preview** | Limited availability; APIs and limits may change; not production-equivalent. |
| **Experimental** | Research code or early access; expect engineering work. |
| **Documented** | Product documentation describes the capability; not independently tested here. |
| **Tested** | Book team reproduced a workflow with recorded environment and date. |
| **Recorded** | Preserved historical result; not automatically reproducible now. |
| **Planned** | Roadmap or announcement; do not treat as implemented. |
| **Engineering recommendation** | Author's assessment using stated criteria, not a vendor fact. |

| Interoperability check | What to record |
|---|---|
| Export formats | CSV, JSON, RDF, SQL DDL, OpenAPI, MCP schemas, platform bundle. |
| Standards used | RDF/OWL, SHACL, JSON-LD, SQL, OpenAPI, MCP. |
| Query portability | Can another agent call the same semantics? Is the query proprietary? |
| Lossy points | Are constraints, provenance, permissions, or actions lost on export? |
| Test performed | Round-trip export/import on a small Northstar subset with expected diff. |

## Context lifecycle across products

Every product in Part II implements part of a common lifecycle. Use this figure to locate its primary responsibilities and gaps.

![Figure 5.1 — Context lifecycle from discovery to evaluation](diagrams/v3-context-lifecycle.svg)

*Figure 5.1. Discover, propose, review, publish, consume, evaluate, and retire context. Products often own only a subset of these stages. Source: `shared/diagrams/v3-context-lifecycle.dot`.*

| Stage | Typical owner | Evidence to ask for |
|---|---|---|
| Discover/ingest | Connectors, catalog, pipeline team | Source identity, freshness, permissions |
| Propose/model | Steward, engineer, extraction component | Definition, rationale, evidence references |
| Review/approve | Domain owner/steward | Reviewer, date, validation and conflict check |
| Publish/version | Control plane | Version, effective date, rollback capability |
| Consume/retrieve | Data plane, agent tools | Caller identity, evidence, policy decision |
| Evaluate/monitor | Platform and AI owners | Golden tests, telemetry, incident feedback |
| Retire/rollback | Owner and platform | Deprecation notice, re-projection, audit |

## How to run a fair product comparison

Avoid a single "winner" score unless weights are tied to a workload. Prefer workload profiles:

- **Analytical metrics:** governed definitions and validated SQL patterns.
- **Operational actions:** entity graph, preconditions, approval, audit.
- **Cloud-native simplicity:** managed connectors, identity integration, low ops.
- **Portability and control:** open formats, self-hosting, exportability.
- **Newbie enablement:** documentation quality, sandbox access, time to first useful result.

For each product, record strengths and disadvantages explicitly. A product can be excellent for an analytics team using its warehouse and poor for an enterprise that needs cross-domain identity and governed writes. The template makes this explicit rather than hiding it in a feature count.

## Verification and acceptance checklist

A minimal proof of concept should include:

- one synthetic domain with at least two sources;
- one conflicting definition that a steward resolves;
- one identity merge across sources;
- one permission test with an allowed and a denied caller;
- one agent query returning evidence;
- one export test;
- one documented limitation accepted or mitigated.

Record pass/fail and evidence for each item. If a vendor cannot support a negative test, that limitation matters more than a polished happy-path demo.

## Common mistakes and trade-offs

- **Comparing labels to labels.** Map each feature to the reference architecture before comparing.
- **Believing a quick start is a security test.** Most quick starts validate happy-path connectivity, not row-level policy.
- **Ignoring operational cost.** Connectors, identity mapping, governance, and upgrades are recurring costs.
- **Overweighting demo speed.** A fast first result can mask expensive lock-in or missing audit.
- **Treating preview features as GA.** Check status by region and edition on the date of evaluation.

## Exercises with expected outcomes

1. Score one product of your choice with the template. **Expected:** a completed one-page profile with explicit unknowns marked as "verify."
2. Design a five-question acceptance test for a context product. **Expected:** includes a semantic conflict, an identity case, a permission-negative case, a provenance check, and an export check.
3. Label a vendor claim "GA," "Preview," "Documented," or "Planned" using only its official documentation. **Expected:** justification cites the exact doc page and date.

## Summary

A consistent template turns product marketing into comparable evidence. The key questions are what the product models, who approves it, how identity and permissions flow, what an agent can call, what happens on export, and what the newbie must still build. Every product chapter in Part II follows this template so readers can compare products on the same terms.

## References

- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[STD-OPENAPI]** OpenAPI Specification, https://spec.openapis.org/oas/latest.html.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.


# Chapter 6. Databricks Unity Ontology and Unity Catalog {#chapter-6}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain what Databricks Unity Catalog and Unity Ontology contribute to an enterprise context architecture;
- distinguish catalog governance from semantic/ontology modeling;
- describe the main concepts: domains, pages, typed pages, snippets, draft/publish, and MCP exposure;
- run a newbie-oriented, documented exploration and a portability check.

Prerequisites are Chapters 1–5 and basic familiarity with a lakehouse or SQL warehouse.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | Databricks Unity Catalog and Unity Ontology (Databricks) |
| Category | Data-platform context, catalog, governed ontology/knowledge assets |
| Target users | Data architects, governance teams, analytics engineers, AI/agent developers on Databricks |
| Primary use cases | Governed definitions and context attached to tables, domains, pages, and knowledge assets; exposing curated context to agents through MCP |
| Deployment | Databricks managed cloud workspace; account and region qualifications apply |
| Maturity | Catalog is established; Unity Ontology capabilities and packaging must be checked against current account/region release notes. Treat preview labels as binding. |
| Official links | Product: https://www.databricks.com/ ; Docs: https://docs.databricks.com/ ; Unity Catalog docs: https://docs.databricks.com/aws/en/data-governance/unity-catalog/ |
| Checked | 2026-12-21; status must be revalidated before publication |

**Newbie translation:** Unity Catalog is the governed inventory for data assets; Unity Ontology extends the platform's context story by attaching structured business knowledge and curated pages to those governed assets, so an agent can retrieve approved definitions rather than guess.

## The problem it solves

Databricks customers already store tables, views, notebooks, models, and lineage in Unity Catalog. Yet an LLM answering a question about "net revenue" or "enterprise account" still lacks reliable definitions, relationship semantics, and curated context. Unity Ontology addresses the gap inside the lakehouse governance boundary: context is attached to owned assets, edited by stewards, published deliberately, and exposed to agents through governed interfaces.

It complements rather than replaces the warehouse, catalog lineage, and semantic query layers. It is not a general-purpose OWL reasoner, and it does not remove the need for identity resolution across CRM/ERP systems.

## Conceptual model

![Figure 6.1 — Unity Ontology conceptual model](diagrams/v3-databricks-unity-ontology.svg)

*Figure 6.1. Catalog assets, domains, pages, typed pages, snippets, governance, and agent exposure in the Databricks context pattern. Source: `shared/diagrams/v3-databricks-unity-ontology.dot`.*

| Concept | Role | Newbie explanation |
|---|---|---|
| Catalog and schema | Data asset namespace with permissions and lineage | Where tables and models live |
| Domain | Organizational grouping for ownership and context | A business area such as Finance or Sales |
| Page | Curated explanatory knowledge | A wiki-like page attached to governed assets |
| Typed Page | Page with a structured type and fields | A definition/entity/process page an agent can interpret more reliably |
| Snippet | Reusable piece of context embedded elsewhere | A short approved definition kept in one place |
| Draft / Publish | Review workflow | Changes are staged, reviewed, then made authoritative |
| MCP exposure | Agent tool/resource access | Way for an agent client to retrieve approved context |

Main verbs are attach, author, type, review, publish, search, retrieve, and expose. Identity and permissions are inherited from the Databricks account and workspace model, with domain/page ownership supplementing asset grants. Provenance is strongest at the catalog asset and published-version level; sentence-level evidence from external documents still requires upstream capture.

## Architecture and components

- **Control plane:** Unity Catalog governance, domains, asset ownership, draft/publish state, permissions, and policy configuration.
- **Data plane:** lakehouse tables/views, query engines, context retrieval, and MCP serving.
- **Ingestion path:** primarily metadata and curated content from Databricks assets; external documents and SaaS context need connectors or authored pages.
- **Interfaces:** SQL/API access to catalog metadata, UI browsing, and MCP tools/resources for agent clients. The exact tool inventory is product-version dependent.
- **Dependencies:** account/workspace configuration, region availability, enabled features, and agent runtime that supports MCP.

An engineering question to ask: which context lives in Unity Ontology pages versus a dbt semantic layer or external ontology? Avoid duplicating definitions in multiple places without a designated authority.

## Feature walkthrough

A documented evaluation sequence (labels must be checked in the current UI):

1. Choose a small domain, such as Northstar Finance, and identify two or three certified tables.
2. Create or inspect a domain and confirm ownership and grants.
3. Author a page defining "active customer" and link it to the relevant assets.
4. Convert or create a typed page so fields such as definition, owner, effective date, and source asset are structured.
5. Reuse a snippet for a shared dimension definition (for example, fiscal quarter).
6. Keep changes in draft, review with a domain steward, then publish.
7. Expose the context through the documented MCP interface to a test agent client.
8. Ask the agent a question and inspect which page/version it retrieved.
9. Revoke or unpublish the page and confirm the agent loses access.

Each step has a governance boundary: authoring is control plane; retrieval is data plane; publication is the promotion gate. The negative step (9) is essential.

## Quick start: first useful result

**Status:** Documented walkthrough; not independently executed for this draft. Requires a Databricks account and workspace; charges may apply for compute and feature usage. Check region, feature enablement, and permissions before starting.

**Prerequisites:** Databricks workspace with Unity Catalog enabled; permission to create/edit pages or a sandbox catalog; a supported agent client for MCP testing; synthetic data only.

1. Follow the official Unity Catalog and Unity Ontology documentation linked above; do not paste production data.
2. Create a sandbox catalog/schema with one synthetic table, such as `northstar.finance.invoices`.
3. Create a page for the metric definition "recognized revenue," including formula, grain, filters, owner, and source table.
4. Convert it to the documented typed-page form if available; add a snippet for "fiscal quarter."
5. Publish only after a second reviewer checks the wording against the table and metric definition.
6. Connect the documented MCP endpoint/tool to your agent client using least-privilege credentials stored in a secret manager.
7. Ask: *"Define recognized revenue and list its source table."* Verify the answer includes the published definition and asset reference.
8. Test a restricted role that should not see the page and confirm retrieval is denied.
9. **Cleanup:** delete or archive sandbox tables/pages, revoke test credentials, stop any SQL warehouse or compute, and remove test agent configuration.

**Expected result:** the agent answers from the published page and shows the evidence/asset reference, while the denied role sees nothing. A failure to enforce the negative test is a blocker.

**Common errors:** missing workspace feature enablement; MCP client misconfiguration; publishing while a draft remains the visible version; permissions inherited from a broader group; stale page after metric change.

## Worked use case

Northstar Finance owns the invoice table and defines `recognized_revenue`. Sales owns CRM opportunities. A Finance Analyst asks an agent for EMEA revenue by quarter; the agent retrieves the published typed page and source asset, uses the semantic query path, and returns the definition and table lineage. The page states Finance's definition; Sales' "active customer" definition is a separate page with explicit conflict resolution pointing to the governed enterprise definition. A Support Agent is denied access to contract pricing pages. An update to the revenue definition goes through draft, review by Finance steward, publish, and a version note.

**Result:** context is attached to governed assets and exposed under platform permissions. **Gap:** if Northstar needs cross-system canonical customer IDs, actions, or export to another ontology platform, those remain separate engineering work.

## Newcomer deep dive

The following table maps what a newcomer configures in Databricks to the context capability it provides. Use it when running the quick start or interviewing a Databricks team.

| Setup step | What you configure | Why it matters for context | Newbie tip |
|---|---|---|---|
| Catalog and schema | Namespace, owner, grants, tags | Gives context a stable asset target and lineage | Start with one sandbox schema; do not model the whole lakehouse |
| Domain | Business grouping and ownership | Connects technical assets to a domain steward | Ask who approves definitions in that domain before creating pages |
| Page | Explanatory prose attached to assets | Gives users and agents readable business knowledge | Keep one page per concept or decision; link rather than copy |
| Typed Page | Structured fields such as definition, owner, effective date, source | Makes context machine-interpretable and consistent | Confirm the current typed-page schema in your workspace |
| Snippet | Reusable approved fragment | Prevents conflicting copies of a shared definition | Use for cross-domain dimensions, not for whole policies |
| Draft / publish | Review state and published version | Separates proposals from authoritative context | Test that draft pages are not returned to agents |
| MCP exposure | Tool/resource access for agent clients | Lets agents retrieve context under platform permissions | Start read-only; log query and evidence IDs |
| Catalog lineage | Table/view/column relationships | Supports impact analysis when an upstream table changes | Lineage is technical provenance, not sentence-level evidence |

### Open-source branch versus managed experience

The product brief distinguishes an **OSS branch** of the ontology component from the managed workspace experience. Treat this as a planning question to verify in current documentation and repositories: Which component is open source? Can it run locally or outside Databricks? Does it offer the same typed-page, permission, and MCP behavior? Is the branch a development surface, a portability mechanism, or a separate release? Do not assume parity, and do not assume that a local branch can export managed-page permissions or domain ownership. A practical test is to represent one Northstar definition locally, import or author it in a sandbox workspace, and record which fields and governance states survive in each direction.

### Operating model, roles, and cost signals

- **Roles to involve:** Databricks account/workspace administrator, Unity Catalog data steward, domain owner, security/governance reviewer, and agent application owner.
- **Deployment prerequisites:** UC-enabled workspace, supported region, required feature enablement, SQL warehouse or compute for queries, and secret-managed credentials for MCP clients.
- **Likely cost drivers:** SQL warehouse/compute for retrieval and testing, context/AI feature SKUs if separately metered, storage, and engineering time for page stewardship and agent integration. Confirm with the account team; prices vary by cloud, region, and contract.
- **Operational tasks:** page review cadence, definition-to-query consistency checks, permission tests, MCP tool versioning, lineage monitoring, and export validation.

### How it compares

- **Versus Snowflake Horizon/Cortex:** Databricks attaches context to Unity Catalog assets and domains; Snowflake emphasizes Horizon governance plus semantic views and Cortex services. Choose primarily by where your governed data and AI workloads live, then test the other product's weaker areas (identity, ontology depth, actions, export).
- **Versus dbt Semantic Layer:** dbt is strongest for metric definitions and joins in code; Unity Ontology pages are strongest for readable, governed context attached to catalog assets. Use dbt as metric authority and reference its metrics from pages instead of duplicating formulas.
- **Versus Palantir Foundry Ontology:** Foundry is an operational object/link/action platform; Unity Ontology/Catalog is a lakehouse-governed context layer. If your problem is governed workflow actions, evaluate Foundry or a separate action service before assuming pages provide operational safety.

### Newcomer first-week path

Day 1: create a sandbox catalog with one synthetic table and read its lineage. Day 2: create a domain and an owner. Day 3: write a draft page for recognized revenue with source asset and formula. Day 4: convert to a typed page, add a snippet, and test review/publish. Day 5: connect one MCP client, ask one question, run the denied-role test, and export the page. Record each result in the Chapter 5 template.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Context sits beside governed data assets, ownership, and lineage | Strongest inside Databricks; portability outside the platform must be verified |
| Steward-friendly authoring and draft/publish workflow | Not a full formal ontology/reasoner; constraint depth depends on product capability |
| Reduces context fragmentation for lakehouse agents | Feature availability, naming, and MCP details change quickly; preview boundaries matter |
| Permission model reuses account/workspace governance | Cross-system identity resolution and external document provenance remain customer responsibilities |
| Newbie-friendly: pages are readable before they become typed | Risk of documenting definitions that drift from actual SQL models without tests |

**Best at:** governed knowledge attached to lakehouse assets and exposed to agents in the same ecosystem. **Does not attempt to solve:** universal enterprise identity, all operational actions, or vendor-neutral ontology exchange.

## Limitations and risks

- **Maturity:** confirm whether typed pages, MCP tools, or ontology features are GA, preview, or region-limited on your account.
- **Lock-in:** typed pages and domain context are platform-specific; export may be lossy.
- **Definition drift:** a published page can diverge from the SQL/dbt implementation unless linked to tests and reviewed on change.
- **Permissions:** test object-level and row-level behavior; catalog grants do not automatically imply row filters on every retrieval path.
- **Provenance:** page-level citations do not replace sentence-level evidence for external documents.
- **Scale/cost:** MCP retrieval adds compute and latency; budget for warehouse use.
- **Action safety:** do not confuse read-only context retrieval with governed writes; Databricks jobs or applications performing writes need separate authorization and audit.

## Interoperability

- **Export:** catalog metadata via APIs; page content as text/structures; typed pages may not have a standard lossless export. Verify what is machine-readable.
- **Standards:** SQL, Unity Catalog REST APIs, MCP; RDF/OWL/SHACL are not the native representation unless the product explicitly supports them.
- **Portability test:** export one definition and its metadata, map to JSON or RDF in the Northstar example, and record lost fields (ownership, draft state, permissions, snippet links).
- **Alternative consumer:** a second MCP-capable agent client should be able to retrieve the same page if tools and auth permit; that tests protocol, not semantic portability.

## When to choose it

**Best fit:** organizations already standardizing data and AI on Databricks that want context next to governed assets with steward workflows and MCP access.

**Poor fit:** heterogeneous multi-cloud estates needing vendor-neutral ontology exchange, deep formal reasoning, or operational actions across non-Databricks systems.

**Questions for procurement:** Which capabilities are GA in our region? What is the typed-page schema? How are page versions and permissions exposed through MCP? What can be exported? How are page definitions tested against actual data?

**Acceptance checklist:** create one draft, review/publish; prove one allowed and one denied retrieval; show evidence and version in output; export content; document at least one limitation.

## Practical verification and review

A useful verification is to compare the page definition with the actual SQL result on a synthetic table. If the page says revenue excludes tax but the query includes tax, the context is wrong even if the page is "published." Record the reviewer, date, version, and test query. For the newbie, this demonstrates that governance workflows do not replace semantic testing.

## Common mistakes and trade-offs

- **Publishing prose without linking it to a query or model.** Context should be testable.
- **Assuming catalog lineage equals derivation provenance.** Lineage shows table flow, not sentence-level support.
- **Duplicating dbt metric definitions in pages.** Keep one authority and link to it.
- **Using a service identity for retrieval.** Propagate the user's identity to test leakage.
- **Treating a draft as visible to agents.** Verify draft/publish enforcement.

## Exercises with expected outcomes

1. Author a typed page for Northstar's "active customer" conflict with fields for Finance and Sales definitions. **Expected:** both are visible with owners and an explicit canonical resolution.
2. Ask the same question with two roles. **Expected:** one role receives the page; the other is denied, with an auditable reason.
3. Export the page content and map it to the Northstar JSON context structure. **Expected:** definition text and owner survive; permissions and draft workflow are identified as non-portable.

## Summary

Databricks Unity Ontology and Unity Catalog bring governed context close to lakehouse assets through domains, pages, typed pages, snippets, draft/publish workflows, and MCP exposure. They are a strong fit for Databricks-centric enterprises and newcomers who want readable definitions beside data, but they do not replace cross-system identity resolution, formal ontology reasoning, or portable export. Test maturity, permissions, provenance, and portability before adoption.

## References

- **[PROD-DATABRICKS-UC]** Databricks, *Unity Catalog documentation*, https://docs.databricks.com/aws/en/data-governance/unity-catalog/.
- **[PROD-DATABRICKS-ONTOLOGY]** Databricks, *official product and documentation portal*, https://www.databricks.com/ and https://docs.databricks.com/.
- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.


# Chapter 7. Snowflake Horizon Context, Business Ontology, and Cortex {#chapter-7}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain Snowflake Horizon Catalog, semantic views, Business Ontology, Cortex Analyst, and Cortex Agents in the context architecture;
- distinguish a metric question from an ontology question using Northstar examples;
- describe how governance, definitions, and agent retrieval fit together in Snowflake;
- evaluate strengths, trade-offs, and portability for newcomers.

Prerequisites are Chapters 1–5 and basic SQL knowledge.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | Snowflake Horizon Catalog/Context, semantic views, Business Ontology, Cortex Analyst, Cortex Agents (Snowflake) |
| Category | Data-platform context, semantic governance, managed AI/agent services |
| Target users | Data and analytics engineers, governance teams, AI engineers on Snowflake |
| Primary use cases | Governed metric definitions, semantic views, business context, natural-language analytics, agent access under Snowflake governance |
| Deployment | Snowflake-managed cloud; account edition/region and feature availability vary |
| Maturity | Horizon Catalog and Cortex capabilities have mixed GA/preview status by feature and region; Business Ontology naming/status must be verified in official docs |
| Official links | Docs: https://docs.snowflake.com/ ; Horizon: https://docs.snowflake.com/en/user-guide/snowflake-horizon ; Cortex Agents: https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents |
| Checked | 2026-12-21; revalidate before publication |

**Newbie translation:** Snowflake combines a data catalog, a way to define trusted business semantics and queries, and AI services that let users ask questions in natural language. Horizon provides governance and context; semantic views and Business Ontology describe what terms mean; Cortex Analyst and Agents use those definitions to answer or act.

## The problem it solves

Snowflake users can store massive amounts of data, but raw tables do not tell an LLM what "net revenue," "active account," or "enterprise segment" means, nor which joins avoid double-counting. If every user or agent writes its own SQL, definitions drift and governance is bypassed. Snowflake's context capabilities put curated semantics and business definitions into the governed data platform and let Cortex services consume them with access controls.

They complement dbt or other transformation tooling: dbt may build modeled tables and metrics, while Snowflake governs data access and may host semantic views or ontology definitions. They do not eliminate the need to decide which system is authoritative for each definition.

## Conceptual model

![Figure 7.1 — Snowflake Horizon, semantic views, Business Ontology, and Cortex](diagrams/v3-snowflake-horizon-cortex.svg)

*Figure 7.1. Governed data, semantic definitions, business context, and Cortex query/agent paths in Snowflake. Source: `shared/diagrams/v3-snowflake-horizon-cortex.dot`.*

| Concept | Newbie explanation | Main question |
|---|---|---|
| Horizon Catalog / governance | Inventory, lineage, tags, policies, and discovery over Snowflake objects | What data exists and who may use it? |
| Semantic view | Defined dimensions, facts, metrics, and relationships over tables/views | What does a metric mean and how is it computed? |
| Business ontology / context | Curated business concepts, definitions, and relationships exposed to AI services | What do these terms mean and how do they relate? |
| Cortex Analyst | Natural-language-to-SQL service grounded in semantic definitions | How do I answer a metric question reliably? |
| Cortex Agents | Orchestration over tools, search, and data services under Snowflake governance | How does an agent use context and tools? |
| Cortex Search/Search services | Retrieval over documents/text where configured | What does the policy/document say? |

Verbs: govern, tag, define, validate, ask, retrieve, orchestrate, explain. Identity flows from Snowflake roles and policies; provenance includes object lineage and query history, while document-level evidence needs explicit retrieval metadata.

## Architecture and components

- **Control plane:** role-based access control, masking/row policies, tags, semantic view definitions, business ontology curation, and agent configuration.
- **Data plane:** tables/views, query engine, Cortex managed services, search, and agent execution.
- **Ingestion path:** Snowflake native tables, stages, shares, streams/tasks, external tables, and document ingestion for search.
- **Interfaces:** SQL, Snowflake REST APIs, Cortex Analyst APIs, Cortex Agents, and MCP/SDK integration where supported.
- **Dependencies:** account edition, enabled Cortex features, region, cross-region inference settings, and network policies.

Key boundary: semantic views are reliable for analytical metric questions; ontology/business context is needed for entity meanings and relationships; Cortex Search handles unstructured retrieval; agents need explicit tool and policy design for actions.

## Feature walkthrough

A documented evaluation sequence (verify current UI labels):

1. Identify a certified table and define a semantic view with a fact, dimensions, and one metric such as `net_revenue`.
2. Test a metric question through the documented Cortex Analyst interface.
3. Add a business definition for "enterprise account" and link it to the relevant entities.
4. Ask an ontology-style question: *"Which contracts belong to the account that owns this invoice?"* Observe whether the product answers through defined relationships, semantic joins, or generic SQL generation.
5. Add a document source to Cortex Search for a policy and ask a policy question.
6. Use a Cortex Agent with the data/semantic tool and search tool; inspect the tool trace.
7. Test with a role that has row-level restrictions and verify the answer respects policy.
8. Review lineage/query history and note which evidence is preserved.

## Quick start: first useful result

**Status:** Documented walkthrough; not independently executed for this draft. Requires a Snowflake account; compute and Cortex usage may incur charges. Check region, edition, cross-region settings, and feature availability.

**Prerequisites:** synthetic database/schema; role able to create views and use Cortex features; least-privilege test role; no production data.

1. Create a sandbox database with a synthetic `invoices` table (account_id, invoice_id, amount, tax, currency, posted_date, region).
2. Follow official docs to create a semantic view exposing `recognized_revenue` excluding tax and dimensions for region and posted quarter.
3. Ask Cortex Analyst: *"What was recognized revenue by region last quarter?"* Verify the generated query uses the semantic view and excludes tax.
4. Create a restricted role that can see only one region via a row access policy; ask the same question and verify filtering.
5. If available in your account, add a Business Ontology entry defining "enterprise account" and test whether an agent cites the definition.
6. Add a synthetic policy document to Cortex Search and ask: *"What is the approval threshold for a goodwill credit?"*
7. **Cleanup:** drop sandbox database and semantic objects, remove the test role/policy, remove documents from search, and suspend any warehouses created for the test.

**Expected result:** metric answer matches manual SQL; restricted role sees only permitted rows; document answer cites the policy chunk; definition answers identify whether they came from ontology/context or inference.

**Common errors:** metric includes tax due to missing filter; role has broader inherited grants; Cortex feature unavailable in region; semantic view not linked to agent tool; search returns superseded policy version.

## Worked use case

Northstar Finance asks for quarterly revenue by region; Cortex Analyst uses the semantic view and produces a governed query. Sales asks "which enterprise accounts have overdue invoices but no open ticket?" This is not just a metric: it requires account/customer identity, invoice/ticket relationships, and an ontology or validated relationship model. If the semantic view contains the needed joins, the agent can answer with SQL; otherwise the agent must call a separate context or graph service. A steward updates the definition of "overdue" and the team tests both the metric and the relationship question to see which path used which definition.

**Newbie lesson:** a semantic layer excels at consistent metrics; it does not automatically provide a complete operational ontology. Verify the product path for each question type.

## Newcomer deep dive

Snowflake is easiest to understand by separating the data, the definition, and the AI consumer.

| Layer | Snowflake constructs to inspect | Question it answers | Verify before relying on it |
|---|---|---|---|
| Data and governance | Databases, schemas, tables/views, tags, lineage, masking policies, row access policies | What data exists, who owns it, and who may see which rows/fields? | Policy behavior through every Cortex tool path, not only direct SQL |
| Analytical semantics | Semantic views: facts/measures, dimensions, entities, relationships, metrics | What does revenue mean, at what grain, with which joins? | Whether all joins avoid fan-out; whether the view version is pinned in agent traces |
| Business context | Business Ontology entries/concepts and Horizon context features | What do terms such as enterprise account or active customer mean and relate to? | GA/preview status, supported entity types, how context is linked to assets |
| Analytical Q&A | Cortex Analyst and verified query patterns | How does a natural-language metric question become governed SQL? | Tax/exclusion rules, time filters, and explanation of the SQL used |
| Agent orchestration | Cortex Agents with tools, search, and guardrails | How does an agent combine structured data, documents, and definitions? | Tool allow-list, least-privilege roles, traces, and policy enforcement |
| Document retrieval | Cortex Search services and indexed documents | What policy, contract, or wiki passage supports the answer? | Source version, effective date, chunk citations, and access filtering |
| Operations | Query history, account usage, resource monitors, roles | Who asked what, at what cost, and was policy applied? | Retention, audit export, and alerting on policy or freshness failures |

### Routing different question types

A useful design exercise is to map each Northstar question to the Snowflake capability that should answer it:

1. **"Recognized revenue by region last quarter?"** → semantic view metric + Cortex Analyst. Evidence: SQL, metric definition/version, source objects.
2. **"Which enterprise accounts have overdue invoices?"** → semantic view if the join is governed, otherwise a validated relationship service or ontology context. Evidence: account set, overdue definition, scope.
3. **"What is the credit approval threshold?"** → Cortex Search over the approved policy document + policy metadata. Evidence: policy chunk, version/effective date.
4. **"Issue a USD 120 goodwill credit."** → not a natural-language analytics query. It needs a typed action service with approval, idempotency, and audit, even if the agent runs in Cortex Agents.

Writing this routing table before configuring the product prevents a common failure: expecting one agent or semantic view to solve metric, document, relationship, and action questions with equal reliability.

### Semantic views versus Business Ontology versus dbt

- **Semantic views** are closest to a governed analytical contract. They let you expose dimensions, facts, and metrics over tables/views without sending every user to raw SQL. Check whether the product supports verified queries, synonyms, and relationship definitions in your edition.
- **Business Ontology/context** supplies curated business concepts and definitions for AI consumers. It is not automatically a formal OWL ontology with reasoners, nor a replacement for canonical identity across CRM/ERP. Ask how concepts are versioned, who approves them, and how an agent cites the definition it used.
- **dbt Semantic Layer** can coexist with Snowflake. Many teams define transformations and metrics in dbt, materialize tables in Snowflake, and expose a semantic view or Cortex service on top. Choose one authority for each metric and record the mapping; do not let a dbt metric and a semantic view diverge silently.

### Deployment, cost, and roles

- **Roles:** account administrator, security administrator, data steward/owner, analytics engineer, AI/agent owner, and a restricted test role for permission-negative tests.
- **Feature prerequisites:** check Snowflake edition, region, cross-region inference settings, network policies, and whether Cortex features are enabled; Business Ontology naming and availability may lag planning briefs.
- **Cost signals:** warehouse compute per query, Cortex feature consumption/credits, cross-region data transfer/inference where applicable, and storage. Agent use can multiply warehouse/Cortex usage, so set resource monitors and budgets before a pilot.
- **Operational tasks:** semantic view tests after schema changes, verified query review, policy tests through every tool, freshness checks, and monitoring of agent traces.

### How it compares

- **Versus Databricks Unity Ontology/Catalog:** Snowflake is strong where analytics and AI stay near Snowflake tables and roles; Databricks is strong where Unity Catalog and lakehouse assets are already the governance center. Evaluate both with the same Northstar golden set, not with product demos on different data.
- **Versus Fabric IQ/Power BI:** Fabric ontology reuses Power BI semantic models; Snowflake semantic views reuse Snowflake objects. Fit usually follows the organization's existing analytics platform and identity model.
- **Versus Neo4j/operational ontology:** Snowflake semantic views are analytical; deep multi-hop relationship queries, graph paths, and governed business actions usually need a graph/ontology or action service. Snowflake may still be the source-of-truth system behind those layers.

### Newcomer first-week path

Day 1: inspect one table's lineage, tags, and grants in Horizon. Day 2: build a semantic view with one fact, two dimensions, and one metric. Day 3: ask Cortex Analyst a metric question and compare the generated SQL with manual SQL. Day 4: add a restricted role and test the same question; inspect query history. Day 5: add a synthetic policy document to Cortex Search and test a cited answer. Optionally test a Business Ontology entry if available, and record its maturity status.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Governance and semantics close to the data; less movement | Strongest inside Snowflake; external context needs integration |
| Natural-language analytics grounded in semantic views | Semantic views are mainly analytical; operational entities/actions need more |
| Role-based policies and masking are native | Must verify Cortex service respects all policies in every tool path |
| Managed experience speeds first useful result | Feature status, pricing, and region vary; preview features change |
| Documented lineage/query history aids audit | Sentence-level evidence and ontology reasoning may be limited |

**Best at:** Snowflake-centric analytics and governed Q&A over metrics and documents. **Not a substitute for:** cross-system identity resolution, full operational ontology/action governance, or vendor-neutral export.

## Limitations and risks

- **Feature status:** Business Ontology and some agent capabilities may be preview or limited; verify GA status and region.
- **Semantic depth:** metrics and dimensions are not the same as arbitrary ontology constraints or actions.
- **Policy propagation:** test row/column policies through Cortex Analyst/Agents, not only direct SQL.
- **Cost:** Cortex and warehouse compute charges can grow with agent usage; monitor.
- **Portability:** semantic views, ontology entries, and agent configurations may not export losslessly.
- **Freshness:** materialized/semantic definitions can lag source updates; state refresh contracts.

## Interoperability

- **Export:** SQL and semantic view definitions (as DDL/API objects), lineage metadata; business ontology export depends on feature implementation.
- **Standards:** SQL, Snowflake REST APIs, Cortex APIs, MCP/SDK support where documented.
- **Portability test:** reimplement one semantic view in the Northstar local semantic JSON and compare metric results on the same synthetic rows; list lost governance/agent fields.
- **Agent portability:** a Cortex Agent configuration is unlikely to move directly to another runtime; tool schemas and prompts may be portable, policies are not.

## When to choose it

**Best fit:** enterprises standardizing analytics and AI on Snowflake that want governed metrics and managed natural-language access without moving data.

**Poor fit:** multi-warehouse organizations needing one vendor-neutral ontology, or use cases dominated by operational actions across non-Snowflake systems.

**Procurement questions:** Which features are GA in our region/edition? How do semantic views and Business Ontology interact? How are policies enforced in Cortex Agents? What is exported? What are the unit economics?

**Acceptance checklist:** answer one metric question with verified SQL; answer one relationship question; test allowed/denied roles; test document freshness; export definitions.

## Practical verification and review

Compare a Cortex answer with a manually written SQL query against the same synthetic data. Record the semantic view version, role, policy applied, and retrieved documents. For ontology claims, verify whether the answer came from a curated definition or was inferred by the model. If the product cannot show evidence or version, treat the answer as advisory.

## Common mistakes and trade-offs

- **Building semantic views that hide business complexity.** Overly clever views are hard to govern.
- **Expecting the LLM to enforce policy.** Policy must be enforced by Snowflake roles/policies.
- **Confusing Cortex Search citations with governed definitions.** A passage can be outdated.
- **Ignoring agent tool boundaries.** Analytics tools should not silently become write tools.
- **Assuming preview features are production-ready.** Require an explicit GA check.

## Exercises with expected outcomes

1. Define `recognized_revenue` and `gross_revenue` in a semantic view. **Expected:** both metrics return different values on synthetic tax-inclusive data, and the definitions state inclusion/exclusion.
2. Test a restricted role's question. **Expected:** answer is filtered or refused, with no leakage in the explanation or citations.
3. Classify a Northstar question as metric, ontology/relationship, or document retrieval. **Expected:** each class names the Snowflake capability that should answer it and the evidence expected.

## Summary

Snowflake Horizon, semantic views, Business Ontology, and Cortex bring governed data, analytical semantics, and agent services together inside Snowflake. They are strong for analytics-grounded Q&A and Snowflake-native governance, but operational ontology depth, cross-system identity, preview boundaries, and export require explicit evaluation. For newcomers, the key distinction is between a metric question answered by a semantic view and a relationship or action question that needs richer ontology and policy.

## References

- **[PROD-SNOWFLAKE-HORIZON]** Snowflake, *Horizon documentation*, https://docs.snowflake.com/en/user-guide/snowflake-horizon.
- **[PROD-SNOWFLAKE-CORTEX]** Snowflake, *Cortex documentation*, https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents.
- **[PROD-DBT-SEMANTIC]** dbt Labs, *dbt Semantic Layer documentation*, https://docs.getdbt.com/docs/build/semantic-models.
- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.


# Chapter 8. Palantir Foundry Ontology and AIP {#chapter-8}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain Palantir Foundry's object/link/action model and AIP's role;
- distinguish an operational ontology from an analytical semantic layer;
- describe how security, actions, and audit fit into the product;
- assess strengths, costs, and platform-dependency risks for a newcomer.

Prerequisites are Chapters 1–5 and basic API/data modeling concepts.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | Palantir Foundry Ontology and AIP (Artificial Intelligence Platform) |
| Category | Operational ontology and action model; AI/agent platform |
| Target users | Enterprise operations teams, data integrators, ontology engineers, application builders |
| Primary use cases | Modeling live business objects and links, operational workflows, human-in-the-loop decisions, governed actions, AI-assisted reasoning |
| Deployment | Palantir managed cloud/hosting; platform deployment and commercial terms vary |
| Maturity | Foundry Ontology is a mature core capability; specific AIP features and preview labels must be verified in current documentation |
| Official links | Docs: https://www.palantir.com/docs/foundry/ ; Ontology overview: https://www.palantir.com/docs/foundry/ontology/overview/ ; AIP: https://www.palantir.com/docs/foundry/aip/overview/ |
| Checked | 2026-12-21; revalidate before publication |

**Newbie translation:** Foundry Ontology turns data into named business objects (Customer, Order, Aircraft) and links between them, then attaches actions (Hold Order, Approve Credit) and security. AIP adds AI/agent capabilities that reason over those objects and can propose or execute governed actions. It is closer to an operating system for business objects than to a catalog of table descriptions.

## The problem it solves

Operational teams need more than dashboards: they need a shared model of objects, their relationships, permissions, and permitted actions. Raw tables do not tell an agent what an order is, which actions are safe, or who can approve them. Foundry integrates data into objects, makes relationships first-class, implements role/object security, and exposes actions with audit. AIP lets LLM agents and applications operate over that operational model.

It complements data warehouses and semantic layers but is not a general-purpose semantic layer for every BI tool, nor is it a portable open-source ontology. It solves the operational integration problem inside the Palantir platform.

## Conceptual model

![Figure 8.1 — Palantir object, link, action, function, and policy model](diagrams/v3-palantir-object-link-action.svg)

*Figure 8.1. Operational ontology objects, links, actions, functions, security, and AIP agent interaction. Source: `shared/diagrams/v3-palantir-object-link-action.dot`.*

| Concept | Newbie explanation |
|---|---|
| Object type | A business entity definition, e.g., `Order` with properties such as status and amount |
| Object instance | A specific order, identified by a primary key or resolving key |
| Link type | A relationship definition, e.g., `Order placed by Account` |
| Property | Field or derived attribute on an object type |
| Action type | A governed write operation with parameters, rules, permissions, and side effects |
| Function | Server-side logic used by actions, derived properties, or applications |
| AIP | AI platform for agents, assistants, and LLM-backed workflows over Foundry objects |
| Security | Object/property/action-level permissions and markings enforced across user and service identities |
| Audit | History of object changes and action execution |

Main verbs are model, link, search, query, propose, apply action, review, and audit. Identity and permissions are platform constructs with fine-grained controls; action history provides operational provenance, while source evidence and transformations need explicit modeling.

## Architecture and components

- **Control plane:** object/link/action type definitions, functions, ontology versions, security markings, and agent configuration.
- **Data plane:** object storage/indexing, relationship navigation, object set queries, action execution, and AIP endpoints.
- **Ingestion path:** data connections/pipelines transform source data into object types; streaming updates refresh object state.
- **Interfaces:** Foundry UI applications, REST APIs, SDKs, and agent/assistant interfaces.
- **Dependencies:** Palantir platform, commercial agreement, deployment model, identity provider integration, and governance approval for platform features.

The platform boundary is broad and integrated. That integration is a strength for operational workflows and a dependency for portability: ontology definitions, actions, and security are not automatically usable in another system.

## Feature walkthrough

A documented evaluation sequence (verify current names in official docs):

1. Model a small object type such as Northstar `Account` with properties account_id, name, region, segment, and risk_flag.
2. Model `Invoice` and create a link `Invoice billed to Account` with cardinality and permissions.
3. Configure an action `IssueGoodwillCredit` with parameters (amount, reason), validation, permissions, approval or notification behavior, and side effects.
4. Build an object set or application view showing overdue invoices and related accounts.
5. Connect an AIP assistant/agent to query objects and propose the action.
6. Execute as an authorized user, then as an unauthorized user, and inspect the audit history.
7. Test an invalid precondition (already-paid invoice or amount above threshold) and verify the action is refused.

Each step exercises a different boundary: model definitions, data binding, access control, action validation, and audit.

## Quick start: first useful result

**Status:** Documented walkthrough; not independently executed for this draft. Requires Palantir Foundry access and an appropriate agreement; no free self-service path is assumed. Costs and setup effort are significant for individuals.

**Prerequisites:** Foundry environment with permission to edit ontology and create a sandbox, synthetic dataset, and a training/test account. Newcomers should request a guided sandbox rather than use production data.

1. Ask an administrator for a non-production environment, the current Ontology documentation link, and a sandbox project.
2. Load a small synthetic CSV of accounts and invoices through the documented data connection workflow.
3. Create `Account` and `Invoice` object types, map primary keys, and define the `billed to` link.
4. Configure two roles: Finance Reviewer may view contract terms and propose credits; Support Agent may view tickets but not pricing.
5. Create a simple action that records a credit request with a mandatory reason and amount limit. Prefer a non-destructive test action or sandbox side effect.
6. Use the documented AIP/assistant interface to ask for overdue invoices and propose a credit request.
7. Verify the agent cites objects, cannot exceed permissions, and the action appears in history.
8. **Cleanup:** revert sandbox object changes, delete test data/actions, revoke test users, and ask the admin to close the sandbox.

**Expected result:** object and link queries work; permission differences are visible; action proposals validate parameters and record audit. A product demo that cannot demonstrate denial and validation should be treated as incomplete.

## Worked use case

Northstar Support Agent sees a shipment delay linked to an invoice and an account. The agent proposes a goodwill credit of 5% of invoice value. The operational ontology evaluates the action policy: Support Agent may propose up to USD 250; Finance Manager must approve above that. The action checks invoice status and account risk, creates an approval task, and records the proposal. After approval, the action writes to the billing system with an idempotency key and logs the result.

**Newbie lesson:** the ontology is not just a diagram; it is a set of object types, links, security rules, and executable actions. The action's preconditions and approval policy are as important as the data model.

## Newcomer deep dive

Foundry Ontology can feel abstract until you map its building blocks to concrete Northstar items.

| Building block | Northstar example | Why it exists | Newbie check |
|---|---|---|---|
| Object type | `Invoice`, `Account`, `Shipment`, `SupportTicket` | Defines a business entity and its properties | Required properties, primary key, title display |
| Object instance | Invoice `INV-1003` | A specific record in live state | Does it update from source data? What is its history? |
| Link type | `Invoice billed to Account`, `Ticket concerns Shipment` | Makes relationship first-class for navigation and reasoning | Cardinality, direction, security inheritance, link searchability |
| Property / derived property | `overdue_days`, `account_risk` | Exposes computed state needed by applications and agents | Where is it computed and what is its freshness? |
| Action type | `IssueGoodwillCredit`, `HoldOrder` | Defines a governed write operation | Parameters, preconditions, approvals, side effects and audit |
| Function | Calculation or validation used by an action or property | Reuses server-side business logic | Versioning, testing, failure behavior |
| Object set / query | Overdue invoices for EMEA accounts | Shared query definition for apps and agents | Is the query permission-aware? Does it preserve object identity? |
| Security marking / role | Finance sees credit limit; Support sees ticket | Protects objects, properties, and actions | Test both allowed and denied users through every UI and API |
| Audit trail | Who proposed/approved the credit and when | Reconstructs operational history | Can you export/retain audit records per policy? |
| APIs / SDK | Object queries and action calls | Connects apps and external agents | Scope of credentials, rate limits, idempotency |

### How the object/link/action model differs from a catalog

A catalog tells you that an `invoices` table exists and who owns it. Foundry Ontology tells you that an **Invoice** is a business object billed to one **Account**, that a **SupportTicket** concerns that account, that an `IssueGoodwillCredit` action may change the invoice only under stated conditions, and that a particular user is allowed to view the ticket but not the contract value. The value is in this operational integration: data mappings plus behavior plus permissions plus history.

The cost of that value is coupling. Object types, links, functions, actions, and security are expressed in the Palantir platform. A team should ask how to represent the same Northstar model outside the platform for exit planning, and what artifacts are exportable (object type definitions, schemas, actions, audit events, data) versus staying platform-native.

### Security and action realism

Operational systems are where AI mistakes cause real damage. For each proposed action, ask:

- Is the action type narrow and typed, or is there a generic write API?
- Are preconditions evaluated in the service against current state, not only described in a prompt?
- Can the agent propose an action on behalf of a user while preserving that user's permissions?
- Is approval bound to the exact parameters and object version?
- What happens if a downstream system accepts a write but returns a timeout?
- Can an administrator disable the action type quickly during an incident?

Foundry's object/action model is designed for these questions, but configuration still determines the answers. A compelling demonstration that shows only successful writes is not an action-safety test.

### Deployment, cost, and organizational requirements

- **Access and deployment:** Palantir typically involves a commercial relationship, hosted environment, and implementation support; confirm hosting, region, identity-provider integration, and data-residency terms for your organization.
- **Roles:** platform administrator, ontology/data integrator, domain owner/steward, security officer, application builder, and AI/agent owner. Clear ownership of object types and actions is essential.
- **Cost signals:** licensing, implementation services, integration/pipeline work, training, and ongoing governance. Because the platform can span many workflows, scope creep is a major cost risk.
- **Operational tasks:** pipeline monitoring, ontology change management, action incident response, access reviews, and audit/retention processes.

### How it compares

- **Versus Databricks/Snowflake context:** those products attach governed context to analytical assets; Foundry models live objects and actions. Use a warehouse semantic layer for consistent metrics and an operational ontology for workflow decisions; avoid duplicating the same definition in both.
- **Versus Neo4j or RDF stores:** graph products provide storage and traversal; Foundry provides an integrated operational platform with actions, functions, security, applications, and AIP. A graph store is more portable and composable but requires you to build action, approval, and audit layers.
- **Versus custom agent + workflow service:** a custom stack can implement the same pattern with lower license cost but higher engineering and governance burden. Evaluate with the Chapter 22 action test matrix.

### Newcomer first-week path

Day 1: tour an existing ontology, noting object types, links, and properties (read-only). Day 2: map a small Northstar object/link model on paper. Day 3: in a sandbox, create two objects and one link from synthetic data. Day 4: configure a harmless test action with a required field and test allowed/denied users. Day 5: inspect audit history and write down export and lock-in implications. Ask for a guided sandbox rather than experimenting in production.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Mature operational object/link/action modeling | Platform dependency and commercial cost; not self-service for individuals |
| Strong integration of security, actions, and audit | Exportability to non-Palantir systems must be tested; limited open standards |
| AIP agents can operate on governed objects and actions | Requires governance maturity and semantic discipline; risk of over-automation |
| Suited to complex operational workflows | Integration and training effort can be high; feature names/status change |
| Clear separation of read reasoning and governed writes | Not an analytical semantic layer replacement for every BI stack |

**Best at:** organizations with complex operational workflows willing to standardize on the Palantir platform. **Poor fit:** lightweight analytics-only context needs, strict open-standards portability requirements, or teams without governance capacity.

## Limitations and risks

- **Vendor lock-in:** object types, actions, functions, and security are platform-native; exit planning is essential.
- **Cost and access:** commercial licensing and implementation effort can be substantial; preview/feature entitlements vary.
- **Governance risk:** powerful actions can cause real side effects; require least privilege, approval thresholds, and kill switches.
- **Semantic risk:** object definitions must be reviewed against source systems; automatic pipeline updates can change meaning.
- **Maturity:** verify AIP capability status (GA/preview) in current docs; do not rely on announcements.
- **Portability:** standard RDF/OWL/SHACL export is not the native path; document mappings manually if cross-platform reuse is required.

## Interoperability

- **Export:** APIs/SDKs and platform export workflows for objects and ontology metadata; exact fidelity depends on feature and permissions.
- **Standards:** APIs, JSON, possibly OpenAPI-style interfaces; not primarily RDF/OWL, SPARQL, or SHACL.
- **Portability test:** export a small object/link model and map it to the Northstar ontology, recording lost actions, security markings, and functions.
- **Agent integration:** AIP is the natural consumer inside Foundry; external agents need API/SDK access and must respect the same policy boundary.

## When to choose it

**Best fit:** operational enterprises that need a shared object model, governed workflow actions, strong audit, and AI assistance inside one integrated platform.

**Poor fit:** analytics-only or low-budget pilots, open-standards-first enterprises, or cases where vendor-neutral context exit is a hard requirement.

**Procurement questions:** Which ontology/action/AIP features are GA? How is identity/attribute-based access enforced? What is the export path? How are side effects rolled back? What are the licensing and usage costs?

**Acceptance checklist:** model two linked objects; create a governed action; test permitted/denied users; test invalid preconditions; retrieve audit; export model and document loss.

## Practical verification and review

Build a risk-tiered action test: read-only query, low-risk action with audit, medium-risk action requiring approval, and high-risk action blocked. For each, verify who can propose, who can approve, what side effect occurs, and what audit record exists. A passing happy path does not prove action safety; the negative cases do.

## Common mistakes and trade-offs

- **Starting with actions before definitions.** Model and permission tests come first.
- **Assuming the agent's tool list is the security boundary.** Enforce permissions on the platform, not only in prompts.
- **Confusing Foundry Ontology with an open ontology standard.** Treat it as a product-native model with export mappings.
- **Ignoring integration cost.** Data pipelines and object mappings are ongoing work.
- **Skipping human-in-the-loop design.** High-impact actions need approval and escalation.

## Exercises with expected outcomes

1. Model Northstar `Account`, `Invoice`, and the `billed to` link with cardinality and required properties. **Expected:** invalid invoices lacking an account are rejected or quarantined.
2. Create `IssueGoodwillCredit` with a USD 250 proposer limit and Finance approval above it. **Expected:** Support Agent proposal above limit routes to approval; unauthorized role is denied.
3. Attempt to export and map the model to Northstar RDF/JSON. **Expected:** object/link names and properties map; actions, functions, and security require manual redesign.

## Summary

Palantir Foundry Ontology is a leading example of an operational ontology: objects, links, actions, functions, and security over live business state. AIP extends it with AI assistance, but the platform is integrated and commercially dependent, not a portable standards-based ontology. Newcomers should understand it as an operating model for business objects and governed actions, and evaluate lock-in, cost, action safety, and export before adoption.

## References

- **[PROD-PALANTIR-FOUNDRY]** Palantir, *Foundry Ontology documentation*, https://www.palantir.com/docs/foundry/ontology/overview/.
- **[PROD-PALANTIR-AIP]** Palantir, *AIP documentation*, https://www.palantir.com/docs/foundry/aip/overview/.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.


# Chapter 9. AWS Context {#chapter-9}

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

![Figure 9.1 — AWS Context ingestion, curation, graph, and retrieval flow](diagrams/v3-aws-context-flow.svg)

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


# Chapter 10. Google Cloud Knowledge Catalog {#chapter-10}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain Google Cloud Knowledge Catalog's role as a metadata aggregation and context enrichment layer;
- describe context sets, approved definitions, validated query patterns, and enrichment flows;
- assess how a BigQuery-centered agent uses approved context;
- identify product maturity, governance, and portability questions for newcomers.

Prerequisites are Chapters 1–5 and basic familiarity with Google Cloud, BigQuery, and metadata catalogs.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | Google Cloud Knowledge Catalog (formerly/adjacent to Dataplex Universal Catalog capabilities; verify official naming and packaging) |
| Category | Cloud metadata catalog and context enrichment for analytics and agents |
| Target users | Data governance teams, analytics engineers, AI engineers on Google Cloud |
| Primary use cases | Aggregate metadata across BigQuery and other sources; curate business definitions; build context sets and validated query patterns for agents |
| Deployment | Google Cloud managed service; project, region, and feature status vary |
| Maturity | Verify GA/preview status of context sets, semantic enrichment, and agent integration in current official docs; naming has evolved |
| Official links | Google Cloud: https://cloud.google.com/ ; Documentation: https://cloud.google.com/knowledge-catalog ; BigQuery: https://cloud.google.com/bigquery/docs |
| Checked | 2026-12-21; revalidate before publication |

**Newbie translation:** Knowledge Catalog is a governed map of your data assets plus business context. It tells an agent *what data exists*, *what it means*, and *which query patterns are approved*, so the agent does not invent table joins. It sits above BigQuery and other sources rather than storing the domain data itself.

## The problem it solves

In Google Cloud environments, data lives in BigQuery, Cloud Storage, operational databases, and SaaS tools. Metadata exists in each system, business definitions live in spreadsheets or wikis, and agents often guess schemas from raw information. Knowledge Catalog aggregates metadata, adds business context and quality signals, and can package context for AI use.

It complements BigQuery, dbt, and agent platforms. It does not replace authoritative source systems, a formal ontology with inference, or a governed operational action model unless those capabilities are explicitly documented.

## Conceptual model

![Figure 10.1 — Google Cloud Knowledge Catalog aggregation and context-set flow](diagrams/v3-google-knowledge-catalog-flow.svg)

*Figure 10.1. Metadata aggregation, business definitions, validated query patterns, context sets, and agent consumption in Google Cloud. Source: `shared/diagrams/v3-google-knowledge-catalog-flow.dot`.*

| Concept | Newbie explanation |
|---|---|
| Data asset | A table, dataset, view, file set, model, or other cataloged resource |
| Metadata | Schema, lineage, ownership, tags, profile/quality information |
| Business definition / glossary term | Curated meaning of a business concept or metric |
| Context set | A curated bundle of assets, definitions, and relationships prepared for an agent or workload |
| Validated query pattern | A tested SQL template or query contract that an agent may reuse |
| Enrichment | Automated or human-added context such as descriptions, tags, classifications, or relationships |
| Policy / IAM | Access control determining who or what may see assets and context |

Verbs: discover, tag, enrich, curate, validate, package, retrieve, query. Identity and permissions are expected to integrate with Google Cloud IAM; provenance includes asset lineage and tagging source, while sentence-level source evidence depends on how documents and context are imported.

## Architecture and components

- **Control plane:** catalog asset registration, IAM, glossary/business metadata, context set curation, validation state, and enrichment jobs.
- **Data plane:** BigQuery and other source services hold data; catalog serves metadata/context APIs; agents query data or use validated patterns under their own credentials.
- **Ingestion:** automatic metadata sync from BigQuery and supported cloud sources; custom metadata import; document ingestion for context where supported.
- **Interfaces:** Google Cloud console, APIs/client libraries, BigQuery interfaces, and agent integration through documented context/MCP tools where available.
- **Dependencies:** Google Cloud project/organization, BigQuery datasets, IAM, region availability, and optional AI/agent services.

A key design decision is whether context sets merely describe assets or also expose executable, validated query patterns. The latter reduces SQL hallucination but requires maintenance as schemas change.

## Feature walkthrough

A documented evaluation sequence (verify current console/API labels):

1. In a sandbox project, create a small BigQuery dataset with synthetic Northstar invoices and accounts.
2. Let Knowledge Catalog discover the dataset/assets and inspect schema, lineage, and ownership metadata.
3. Add glossary/business definitions for `recognized_revenue` and `active_customer`, with owners and source references.
4. Create a validated query pattern that calculates revenue by region and quarter.
5. Build a context set combining the relevant tables, definitions, and query pattern.
6. Ask an agent or catalog query interface: *"What is recognized revenue by region last quarter, and which definition was used?"*
7. Test a restricted IAM principal that should see only one dataset or view; verify context and data access are filtered.
8. Update a table schema or definition and observe whether the query pattern and context set show stale/validation warnings.

## Quick start: first useful result

**Status:** Documented walkthrough; not independently executed for this draft. Requires a Google Cloud project and billing may apply for BigQuery/catalog usage. Some context/AI features may be preview; verify availability.

**Prerequisites:** sandbox project with BigQuery enabled, permissions to create datasets and edit catalog metadata, synthetic data only, and an agent client if testing retrieval.

1. Check official docs for current product naming, feature availability, and region; record the doc date.
2. Create a BigQuery dataset with synthetic `accounts` and `invoices` tables.
3. Register/discover the assets and add owner, description, and classification tags.
4. Add two business definitions — one metric and one entity concept — noting their source and owner.
5. Author one validated query pattern matching the Northstar expected metric result.
6. Package a context set for a specific agent role and query it through the supported interface.
7. **Cleanup:** delete the context set/glossary entries, drop the datasets, remove test service accounts/IAM bindings, and delete temporary query outputs.

**Expected result:** the agent identifies assets, uses the metric definition and query pattern, cites the definition, and respects IAM boundaries. A failure to explain why a table was chosen indicates context packaging is too opaque for production.

**Common errors:** project-level permissions too broad; business terms created without owners; query pattern not updated after schema change; agent queries raw tables instead of the context set; preview API not enabled.

## Worked use case

Northstar's BigQuery warehouse holds accounts, invoices, and orders. A Finance Analyst asks an agent for EMEA recognized revenue. Knowledge Catalog provides the context set: the `invoices` asset, the Finance definition of `recognized_revenue`, and a validated SQL pattern that excludes tax and restricts to posted invoices. The agent retrieves the context, runs the approved query under the analyst's identity, and cites both the table and the definition. A Support Agent asks about account risk and receives only ticket-related assets because IAM and context-set scoping exclude contract and pricing metadata.

**Result:** definitions and query patterns reduce metric drift. **Gap:** cross-system canonical identity and governed actions remain outside the catalog; they need an ontology/graph or application layer.

## Newcomer deep dive

Google Cloud's catalog and context features build on a longer metadata-management history, so first confirm current product naming and packaging in official documentation. The practical capabilities to look for are listed below.

| Capability | What it provides | Northstar example | Questions to ask in a trial |
|---|---|---|---|
| Metadata discovery | Automatic/batch collection of assets, schemas, lineage, ownership | Discover BigQuery `invoices` and `accounts` tables | Which sources are supported? How fresh is lineage? How are custom assets registered? |
| Business glossary / definitions | Curated terms and descriptions with owners | `recognized_revenue`, `active_customer`, `enterprise` | Who edits/approves terms? Can an agent cite the term version? |
| Tags and enrichment | Classification, quality, sensitivity, and business metadata | Mark credit limit column as restricted/Confidential | Can enrichment be automated? How are suggested tags reviewed? |
| Validated query patterns | Tested SQL or query contracts associated with assets | Revenue-by-region query that excludes tax | Are patterns enforced or advisory? How are they validated after schema change? |
| Context set | A packaged bundle of assets, definitions, and patterns for a workload | Finance analyst context set over `invoices` + definitions | How is membership/scoping governed? How is it retrieved by agents? |
| IAM integration | Access control over assets and context | Restricted dataset hidden from unauthorized role | Does agent retrieval and query execution both use caller identity? |
| Agent/tool interface | How an agent consumes catalog context | Tool call returns asset + definition + query pattern | Is there an MCP/API interface? What version and evidence are returned? |

### How context set assembly works conceptually

A context set is a packaging decision, not just a search result. To build one for Northstar:

1. Select the assets needed for a question class (for example `invoices` and `accounts` for revenue analysis).
2. Attach approved definitions for metrics and entity terms, each with an owner and version.
3. Attach validated query patterns for high-risk metrics so the agent does not invent joins or filters.
4. Declare the intended role and scope (Finance EMEA, Support all regions) and test which assets are visible.
5. Version the context set and re-run validation whenever a referenced table, column, or definition changes.

If the product treats context sets as advisory bundles that an agent may ignore, the evaluation should measure whether the agent actually used them. The golden question must inspect the route taken, not only the final number.

### Semantic definitions versus business glossary versus ontology

- **Glossary terms** explain meaning in human-readable language and connect terms to assets. They are excellent for discovery but usually do not enforce constraints or actions.
- **Validated query patterns** encode calculation logic for analytical questions and reduce SQL hallucination; they are closer to a semantic layer contract.
- **A formal ontology** adds typed relationships, constraints, and sometimes rules. A catalog may store ontology-like context, but do not assume OWL reasoning, SHACL-style validation, or operational actions unless documented.
- **Identity resolution** across CRM/ERP/support systems is usually a separate service. Catalog ownership metadata tells you who owns an asset; it does not resolve whether two customer records are the same legal entity.

### Google Cloud operating model and costs

- **Roles:** Google Cloud project/organization administrator, catalog administrator, data owner/steward, security administrator, and AI/agent owner.
- **Prerequisites:** BigQuery or other supported source, IAM and organization policies, appropriate API enablement, region selection, and any preview feature enrollment.
- **Cost signals:** BigQuery storage/query jobs, catalog API operations/storage, enrichment or metadata processing, document/AI processing services, and egress. Pricing and free-tier limits change; confirm in official pricing docs.
- **Operational tasks:** metadata freshness monitoring, glossary review, validation of query patterns on schema change, IAM negative tests, and context-set version management.

### How it compares

- **Versus dbt Semantic Layer:** dbt is a strong metric-definition authority close to transformation code; Google Knowledge Catalog is a catalog/context packaging layer over Google Cloud assets. A common architecture uses dbt to build models and metrics, then publishes metadata/definitions and validated query patterns into the catalog for agents.
- **Versus Snowflake Horizon/Cortex and Databricks Unity Catalog/Unity Ontology:** all three pair catalog governance with AI context in their own cloud. The main decision driver is where the governed data and identity live, plus how deep the ontology/agent features need to be. Use the same Northstar golden set to compare.
- **Versus Neo4j/graph context:** a catalog knows assets and definitions; a graph excels at entity paths. If your questions are "which accounts are linked through this contract and ticket?", expect to combine catalog context with a graph or operational ontology.

### Newcomer first-week path

Day 1: create a BigQuery dataset with synthetic accounts/invoices and see what metadata is discovered. Day 2: add owners, descriptions, and sensitivity tags. Day 3: define one metric term and one entity term. Day 4: author a validated revenue query pattern and package a context set for a Finance role. Day 5: query through the supported agent/API path, test a restricted IAM principal, change a column name to see validation warnings, and record the gaps.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Tight integration with BigQuery and Google Cloud governance | Strongest inside Google Cloud; cross-cloud metadata needs connectors |
| Context sets and validated query patterns reduce SQL hallucination | Requires curation and maintenance as schemas/definitions change |
| Natural entry point for metadata discovery and ownership | Catalog metadata is not a full ontology; constraints/reasoning may be limited |
| IAM integration supports permission-aware access | Verify how context and query-pattern execution propagate identity |
| Managed service reduces operations | Preview/feature churn and naming changes require verification |

**Best at:** Google Cloud analytics teams wanting governed metadata plus curated context for agents. **Poor fit:** multi-cloud enterprises needing one portable RDF/OWL ontology, or operational action workflows.

## Limitations and risks

- **Product naming and maturity:** verify Knowledge Catalog vs adjacent service names and which capabilities are GA or preview.
- **Context freshness:** definitions and validated queries can drift from warehouses; establish validation tests.
- **Provenance:** glossary terms and asset lineage are not sentence-level document evidence.
- **IAM leakage:** context sets and query execution paths must be tested with restricted principals.
- **Lock-in:** context sets and catalog metadata may not export cleanly to another vendor.
- **Action safety:** catalog context is primarily read/analytics oriented; do not assume governed write actions.

## Interoperability

- **Export:** catalog APIs and metadata export; BigQuery DDL and SQL query patterns are portable; context-set packaging may be proprietary.
- **Standards:** Google Cloud APIs, IAM, SQL, OpenAPI/JSON where documented; RDF/OWL/SHACL support is not assumed.
- **Portability test:** export definitions and query pattern into Northstar JSON/SQL, compare expected results, and record lost ownership, freshness, and policy metadata.

## When to choose it

**Best fit:** organizations using BigQuery and Google Cloud that need a governed catalog, curated definitions, and validated query patterns for analytics agents.

**Poor fit:** enterprises needing deep operational ontology/actions or strict multi-vendor semantic portability.

**Procurement questions:** Which capabilities are GA? How are context sets assembled and consumed by agents? Are query patterns enforced or advisory? How is IAM enforced? What exports are supported?

**Acceptance checklist:** register assets; add definitions with owners; package context set; answer a metric question with definition citation; test restricted IAM; show stale warning after change.

## Practical verification and review

Compare the agent's answer against direct BigQuery SQL on synthetic data. Record the exact context set version, definition version, query pattern, and caller identity. Then break something intentionally — change a column name or add a conflicting definition — and verify the catalog surfaces a validation warning rather than silently returning a wrong answer.

## Common mistakes and trade-offs

- **Treating automatic metadata enrichment as approved semantics.** Machine-suggested descriptions need stewardship.
- **Allowing agents to bypass context sets.** Enforce tool design so they use governed assets.
- **Omitting owners on glossary terms.** Unowned definitions rot.
- **Assuming catalog lineage equals business provenance.** Lineage is technical; business provenance needs review.
- **Ignoring query-pattern maintenance.** Stale SQL templates are worse than no template.

## Exercises with expected outcomes

1. Create a business definition and a validated query pattern for Northstar revenue. **Expected:** result on synthetic data matches manual SQL and cites the definition.
2. Create a context set for a restricted role. **Expected:** unauthorized assets are absent from both retrieval and query execution.
3. Simulate a schema change and inspect validation. **Expected:** the query pattern or context set is flagged as stale or broken.

## Summary

Google Cloud Knowledge Catalog is a metadata aggregation and context-enrichment layer for Google Cloud analytics, with context sets and validated query patterns intended to ground agents. It is valuable for BigQuery-centric governance and reduces SQL hallucination, but it is not a full portable ontology or governed action platform. Newcomers should focus on ownership, validation, IAM enforcement, and context freshness.

## References

- **[PROD-GCP-KNOWLEDGE-CATALOG]** Google Cloud, *Knowledge Catalog and Google Cloud documentation*, https://cloud.google.com/knowledge-catalog and https://cloud.google.com/docs.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.


# Chapter 11. Microsoft Fabric IQ and Ontology {#chapter-11}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain how OneLake, semantic models, Fabric IQ, and Fabric ontology relate;
- describe ontology types, relationships, source bindings, query paths, and agent use;
- clearly mark preview-only features and platform prerequisites;
- evaluate strengths, trade-offs, and portability for newcomers.

Prerequisites are Chapters 1–5 and basic familiarity with Power BI or Microsoft Fabric.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | Microsoft Fabric IQ and Fabric Ontology (Microsoft) |
| Category | Analytics platform context, semantic-model reuse, ontology for AI/agents |
| Target users | Power BI/Fabric developers, analytics engineers, data architects, AI developers in Microsoft ecosystem |
| Primary use cases | Reusing semantic models and ontology-bound data for agents and analytical applications; unify entities across OneLake sources |
| Deployment | Microsoft Fabric managed service; capacity, tenant, region, and preview settings apply |
| Maturity | Fabric ontology and IQ capabilities are likely preview or evolving; confirm each feature's status in Microsoft Learn for your tenant and region |
| Official links | Fabric docs: https://learn.microsoft.com/en-us/fabric/ ; Power BI semantic models: https://learn.microsoft.com/en-us/power-bi/connect-data/service-datasets-understand ; Ontology docs via Microsoft Learn |
| Checked | 2026-12-21; revalidate before publication |

**Newbie translation:** Microsoft Fabric is an analytics platform with OneLake storage and Power BI semantic models. Fabric IQ/ontology aims to let you describe business entities and relationships, bind them to data, and let agents query them using the semantic definitions and ontology you already govern — rather than starting from raw tables in every agent.

## The problem it solves

Many Microsoft customers already have governed Power BI semantic models (dimensions, measures, relationships) and data in OneLake. Agents and apps need a business-level representation that can combine these models with entity relationships, source bindings, and query patterns. Fabric ontology/IQ bridges analytical semantics and AI context inside the Microsoft ecosystem.

It complements Power BI semantic models; it does not replace them automatically, nor does it provide a universal vendor-neutral ontology. A key question is how much richer the ontology is than the underlying semantic model and whether preview features support production security and scale.

## Conceptual model

![Figure 11.1 — Fabric IQ ontology and semantic-model reuse](diagrams/v3-fabric-iq-ontology.svg)

*Figure 11.1. OneLake data, Power BI semantic models, ontology entity types and relationships, source bindings, query paths, and agent consumption. Source: `shared/diagrams/v3-fabric-iq-ontology.dot`.*

| Concept | Newbie explanation |
|---|---|
| OneLake | Unified storage layer for Fabric data |
| Semantic model | Power BI model with tables, relationships, measures, and dimensions |
| Entity type | Business entity definition in the ontology, e.g., Customer or Order |
| Property | Attribute of an entity type, often bound to a source column |
| Relationship | Typed link between entity types with cardinality |
| Source binding | Mapping from ontology entity/property to data in semantic model or lakehouse |
| Query path | Approved way to traverse entities/relationships and retrieve data |
| Agent consumption | Copilot/agent or API using the ontology to answer questions |

Main verbs are model, bind, query, validate, and govern. Identity and permissions derive from Fabric/Power BI and underlying data sources; provenance is tied to source bindings and model lineage, while sentence/document evidence depends on external sources not natively in the model.

## Architecture and components

- **Control plane:** Fabric tenant/capacity, workspace permissions, ontology authoring, semantic model governance, and agent configuration.
- **Data plane:** OneLake storage, Power BI semantic model engine, ontology query serving, and Copilot/agent runtime.
- **Ingestion/binding:** semantic models over lakehouse/warehouse data; ontology entity bindings map to model entities/columns.
- **Interfaces:** Fabric/Power BI UI, REST APIs, query endpoints where documented, and agent/Copilot integration.
- **Dependencies:** Fabric capacity, tenant settings, preview feature flags, Entra ID identity, and region availability.

The product's strategic value is reuse: one governed semantic model can serve dashboards and an ontology-bound agent. The risk is that preview ontology capabilities may assume a particular binding path and may not cover non-Fabric sources or complex constraints.

## Feature walkthrough

A documented evaluation sequence, **Preview caveat: verify every step against current Microsoft Learn because labels and availability change**:

1. Create a small Fabric lakehouse or use an existing Power BI semantic model with synthetic Northstar data.
2. Confirm semantic model measures and relationships (for example, Revenue, Account → Invoice).
3. Create an ontology and add entity types such as Account and Invoice.
4. Bind entity properties to the semantic model or lakehouse source.
5. Add a relationship between Account and Invoice with cardinality.
6. Test a query path that retrieves overdue invoices by account for an authorized user.
7. Connect a supported agent/Copilot experience and ask a question; inspect whether the answer uses the semantic model measure and ontology relationship.
8. Test tenant/workspace permissions for a restricted user and verify no leakage.
9. Check whether the ontology can be exported in a documented format.

## Quick start: first useful result

**Status:** Documented walkthrough with preview caveat; not independently executed for this draft. Requires Microsoft Fabric capacity or trial, tenant admin permission to enable preview features, and appropriate workspace roles. Charges may apply.

**Prerequisites:** synthetic data only, a Fabric trial/capacity, a semantic model or lakehouse, and a second restricted test user.

1. Verify official docs for ontology availability, preview requirements, supported regions, and tenant settings.
2. Load synthetic accounts/invoices into OneLake or a small Power BI semantic model.
3. Add two entity types and bind minimal properties; avoid modelling everything.
4. Add one relationship and test retrieval of linked records.
5. Ask a natural-language question through the supported agent interface; confirm the measure and relationship used.
6. Remove one property binding or restrict a workspace; confirm the agent no longer sees it.
7. **Cleanup:** delete the ontology and test workspace items, revoke test access, and stop Fabric capacity/trial usage if applicable.

**Expected result:** agent answers using governed semantic measure and ontology relationship, with clear source binding; restricted user is denied. If the agent ignores the ontology or cannot explain the binding, document the gap.

## Worked use case

Northstar's Finance dashboard already uses a Power BI semantic model with `Revenue` and `Overdue Balance` measures. The ontology adds `Account`, `Invoice`, and `SupportTicket` entity types and relationships. An agent asked "which accounts have overdue balances and open tickets?" traverses Account → Invoice and Account → Ticket using governed bindings. A Sales user without contract permissions sees invoices but not contract values. The team tests whether the ontology can also represent a contract validity constraint and records the result; if constraints are insufficient for action preconditions, they keep actions in a separate governed application.

## Newcomer deep dive

Fabric combines storage, analytics, semantic models, and AI experiences. For context engineering, separate what each layer owns.

| Fabric layer | What it contains | Northstar example | What it does not solve by itself |
|---|---|---|---|
| OneLake | Unified storage for lakehouse/warehouse data and shortcuts | `invoices` and `accounts` tables | Business definitions, permissions beyond data access, actions |
| Lakehouse / warehouse | Tables, schemas, SQL/Spark workloads | Synthetic Northstar tables | Reusable metric definitions for agents unless modeled |
| Power BI semantic model | Tables, relationships, measures, dimensions, row-level/object-level security | `Revenue`, `Overdue Balance`, Account → Invoice relationship | Arbitrary ontology constraints, cross-system identity, governed actions |
| Fabric ontology entity type | Business entity definition and properties | `Account`, `Invoice`, `SupportTicket` | Automatic truth: bindings must map to governed data |
| Source binding | Maps ontology entities/properties to semantic model or lakehouse | `Invoice.amount` → `invoices.amount`; `Account` → `accounts` | Handling all schema changes automatically; plan validation/refresh |
| Relationship / query path | Typed entity relationship and approved traversal | `Account` has many `Invoice`; retrieve overdue invoices by account | Multi-hop reasoning beyond represented bindings; action semantics |
| Agent / Copilot experience | Natural-language interface using semantic model/ontology | "Show overdue accounts with open tickets" | Guaranteed permission enforcement or citation completeness unless tested |

### Semantic model versus ontology: a practical rule

A Power BI semantic model is optimized for measures and analytical relationships. An ontology is useful when you need typed business entities and relationships that can be traversed or explained across sources. In Fabric, the ontology often **binds to** semantic model entities so that an agent can reuse the governed measure while navigating entity relationships.

Practical test on synthetic data:

1. Ask for `Revenue` by region. Confirm the result uses the semantic model measure (not a hand-written sum) and does not double-count invoices per account.
2. Ask for "overdue invoices for Account A-200 with open tickets." Confirm whether the answer traverses the ontology relationship and ticket data, and which binding/source it used.
3. Ask a constraint question ("show invoices whose due date precedes posted date") and check whether the product rejects or flags the invalid row. If not, the ontology is not enforcing your constraint and validation belongs in the data pipeline or application.

### Preview status and change management

Fabric ontology/IQ features may be preview, tenant-gated, or region-limited. Before building on them:

- Note the exact feature name, status (preview/GA), required tenant setting, and capacity SKU in the evaluation record.
- Check whether APIs, query endpoints, or export formats are subject to preview change.
- Have a fallback design: Power BI semantic model + a controlled agent/tool layer, or a separate graph/ontology service.
- Revalidate documentation before each release and before renewing a production commitment.

### Licensing, capacity, and security

- **Licensing/capacity:** Fabric requires capacity (F SKU or equivalent trial/capacity arrangement); certain features require specific SKUs or preview flags. Power BI semantic models have their own governance and refresh behavior. Verify current licensing terms.
- **Identity and security:** Entra ID identity, workspace roles, Power BI RLS/OLS, lakehouse permissions, and tenant settings must be tested together. A semantic model that enforces RLS in Power BI may expose equivalent results to an agent only if the agent query path propagates the caller's identity.
- **Operational tasks:** semantic model refresh monitoring, ontology binding checks after schema changes, preview feature inventory, permission negative tests, and Copilot/agent trace review.

### How it compares

- **Versus Power BI semantic model alone:** A semantic model gives governed metrics and relationships for analytics; Fabric ontology adds entity/relationship context oriented to agents. If your only need is dashboard consistency, the semantic model may be sufficient. Add the ontology when cross-entity agent questions justify its preview risk.
- **Versus Databricks/Snowflake/Google catalog context:** Fabric is strongest for Microsoft-centric organizations with OneLake/Power BI investments. Evaluate multi-cloud and portability requirements honestly; ontology definitions and bindings are likely platform-specific.
- **Versus Neo4j/Palantir operational ontology:** Fabric ontology is aimed at analytics/agent context; operational actions, preconditions, approvals, and audit still require a workflow/action platform or custom service.

### Newcomer first-week path

Day 1: open an existing Power BI semantic model and list measures/relationships. Day 2: verify Fabric feature availability and preview flags in Microsoft Learn and your tenant. Day 3: create a small ontology with `Account` and `Invoice`, bind minimal properties. Day 4: ask a linked-entity question through the supported agent path and compare the measure with direct query. Day 5: test a restricted user, record preview and export limitations, and write the fallback plan.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Reuses existing Power BI semantic models and Fabric/OneLake data | Strong Microsoft ecosystem dependency; cross-cloud support limited |
| Familiar to Power BI developers; governance via workspaces/Entra | Ontology features may be preview; changing interfaces and tenant flags |
| Can unify analytical definitions with entity relationships | Source binding complexity; not all constraints/actions supported |
| Agent/Copilot integration reduces integration effort | Copilot behavior and evidence transparency require validation |
| Existing semantic models reduce duplicate metric definitions | Portability and export of ontology to other platforms uncertain |

**Best at:** Microsoft-centric enterprises that already invest in Power BI semantic models and want ontology-bound agents without duplicating data. **Poor fit:** multi-cloud open-standards-first organizations or companies needing deep operational actions and formal reasoning.

## Limitations and risks

- **Preview status:** mark and verify preview-only features; avoid production commitments without GA confirmation.
- **Lock-in:** Fabric ontology and semantic models are proprietary; export path may be partial.
- **Semantics:** a semantic model plus entity types is not automatically a formal ontology with rich constraints or reasoning.
- **Security:** validate workspace/RLS/OLS and how ontology queries propagate permissions.
- **Freshness:** model refresh and ontology binding updates must be coordinated.
- **Actions:** do not assume ontology entities enable safe writes; action governance is separate.

## Interoperability

- **Export:** Power BI model metadata via APIs/tools; ontology export depends on product status and may be limited.
- **Standards:** Microsoft APIs, DAX/TMDL for Power BI models, Entra ID; RDF/OWL/SHACL support is not assumed.
- **Portability test:** express two Northstar entities/relations in the ontology, then map them to Northstar JSON/RDF and record missing constraints, permissions, and bindings.

## When to choose it

**Best fit:** organizations already using Fabric and Power BI semantic models that want to extend governed analytical definitions into agent-accessible ontology context.

**Poor fit:** enterprises requiring vendor-neutral ontology interchange, complex reasoning, or operational actions beyond Fabric.

**Procurement questions:** Which features are GA vs preview? What sources can be bound? How is RLS/OLS enforced in agent queries? What is the query/agent API? What export exists?

**Acceptance checklist:** bind a semantic model measure; create entity/relationship; query through agent with binding evidence; test restricted user; verify preview feature status; document export limits.

## Practical verification and review

Test definition consistency: compare the Power BI measure value with the agent's answer on synthetic data. Then test relationship traversal with a case where a join would duplicate rows (for example, multiple invoices per account) to see whether the ontology query path preserves metric grain. This exposes whether the ontology is truly using governed semantic relationships or improvising SQL.

## Common mistakes and trade-offs

- **Assuming preview ontology is production-ready.** Confirm GA and support commitments.
- **Duplicating metrics in ontology properties.** Reuse semantic model measures where possible.
- **Ignoring row-level security.** Test with restricted users through the agent path.
- **Binding too many columns.** Start minimal and expand based on questions.
- **Treating Ontology as an action platform.** Keep writes in governed workflows.

## Exercises with expected outcomes

1. Create two entity types and one relationship over a synthetic semantic model. **Expected:** agent can answer a linked-entity question and shows the relationship.
2. Compare a measure result with a raw table query containing duplicate invoices. **Expected:** semantic measure avoids duplication; ontology path does not change metric grain.
3. Identify one preview dependency and one portability risk in your environment. **Expected:** documented with official link, status, and mitigation.

## Summary

Microsoft Fabric IQ and Ontology extend Power BI semantic models and OneLake data toward agent-accessible entity/relationship context. They offer strong reuse for Microsoft-centric organizations, but preview status, binding depth, permission propagation, and export limitations require careful verification. Newcomers should begin with one governed semantic model and two entities, prove answer consistency and security, and avoid treating the ontology as a full open standards or action platform.

## References

- **[PROD-MS-FABRIC-IQ]** Microsoft, *Fabric documentation*, https://learn.microsoft.com/en-us/fabric/ ; *Power BI semantic models*, https://learn.microsoft.com/en-us/power-bi/connect-data/service-datasets-understand.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview*, https://www.w3.org/TR/owl2-overview/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.


# Chapter 12. Neo4j Context Engine and Graph-Based Context {#chapter-12}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain why graph-first context is useful for multi-hop and explainable enterprise questions;
- describe Neo4j Context Engine concepts and how they relate to a Neo4j graph platform;
- distinguish extracted/inferred relationships from human-approved knowledge;
- run a newbie-oriented graph query and explainability exercise.

Prerequisites are Chapters 1–5 and basic graph concepts; no prior Cypher knowledge is required, though examples use simple Cypher-like patterns.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | Neo4j Context Engine and Neo4j graph database platform (Neo4j) |
| Category | Graph database, graph-based context engine/retrieval |
| Target users | Knowledge graph engineers, solution architects, AI/agent engineers, data engineers |
| Primary use cases | Modeling explicit relationships, multi-hop retrieval, entity-centric agents, explainable graph paths, graph memory |
| Deployment | Managed cloud (Aura), self-managed, or hybrid; feature availability depends on offering |
| Maturity | Neo4j graph database is mature; Context Engine capabilities are newer and must be verified as GA, preview, or experimental in current docs |
| Official links | Neo4j: https://neo4j.com/ ; Docs: https://neo4j.com/docs/ ; Context Engine/GenAI docs via Neo4j documentation |
| Checked | 2026-12-21; revalidate before publication |

**Newbie translation:** a graph database stores entities as nodes and relationships as edges, so you can follow paths like Customer → Account → Invoice → Payment. Neo4j Context Engine packages this capability for agents: connect sources, model entities and relationships, retrieve relevant graph context, and return paths that explain why an answer was produced.

## The problem it solves

Many enterprise questions are relationship questions: "Which customers share a contract through a parent organization?", "Which orders are affected by a supplier issue two hops away?", "What is the shortest path between an invoice and a support ticket?" SQL and vector search can answer pieces, but multi-hop traversal and path explanation are natural in a graph. Neo4j Context Engine aims to make graph-native context accessible to agents without every team building retrieval and ontology plumbing from scratch.

It complements warehouses and vector search. It does not replace source-of-truth systems or automatically make extracted relationships correct; identity resolution and curation remain critical.

## Conceptual model

![Figure 12.1 — Neo4j graph context, multi-hop retrieval, and explainability](diagrams/v3-neo4j-graph-context.svg)

*Figure 12.1. Graph entities, relationships, and explainable evidence paths, laid out vertically for narrow e-reader and EPUB screens. Source: `shared/diagrams/v3-neo4j-graph-context.dot`.*

| Concept | Newbie explanation |
|---|---|
| Node / vertex | An entity such as an Account, Product, or Policy |
| Relationship / edge | A typed, directed connection with properties, e.g., `BILLED_TO` |
| Label | Node category, e.g., `Account` |
| Property | Attribute stored on a node or edge |
| Graph pattern / traversal | A query following multiple relationships |
| Context retrieval | Selecting relevant subgraph(s) for a question |
| Approved vs inferred | Human-curated relationships versus machine-extracted/derived ones |
| Graph memory | Persisted context from interactions or agent state (verify product support) |

Verbs: ingest, resolve, connect, traverse, retrieve, explain, approve, update. Identity may integrate with Neo4j security features and application-level policies; provenance should be stored as properties or linked evidence nodes. The graph itself does not guarantee that an edge is true — approvals and evidence do.

## Architecture and components

- **Control plane:** schema/constraints, indexes, identity/permission configuration, curation workflows, and context engine configuration.
- **Data plane:** graph storage, Cypher traversal, vector/full-text indexes, context retrieval APIs, and agent tools.
- **Ingestion:** connectors or custom pipelines from relational databases, documents, SaaS, and streams; LLM-assisted graph extraction where supported.
- **Interfaces:** Cypher/Bolt, HTTP APIs, GraphQL/Bloom/Apps, SDKs, MCP tools if documented.
- **Dependencies:** Neo4j deployment (Aura/self-managed), source connectors, embedding model/services if using vector indexes, identity integration, and licensing.

Graph-first design works best when relationships are central. If most questions are simple aggregations over one warehouse table, a semantic layer is often simpler; if questions span multiple systems and paths, a graph adds significant value.

## Feature walkthrough

A documented evaluation sequence (verify current product labels):

1. Choose a synthetic schema: Account, Invoice, Contract, SupportTicket, and relationships `HAS_INVOICE`, `UNDER_CONTRACT`, `HAS_TICKET`.
2. Load Northstar synthetic data through the documented connector or Cypher import.
3. Add uniqueness constraints for canonical IDs and indexes for frequently retrieved properties.
4. Mark source-derived relationships with provenance properties (`source`, `observed_at`, `confidence`) and separate `APPROVED` vs `INFERRED` types or properties.
5. Create a retrieval query or Context Engine tool: given an account ID, return overdue invoices and related tickets with path evidence.
6. Ask an agent a multi-hop question; inspect nodes, edges, and provenance in the returned context.
7. Approve one inferred relationship and reject another; verify only approved edges appear in a trusted retrieval path.
8. Test row/entity-level permission filtering for two roles.

## Quick start: first useful result

**Status:** Documented walkthrough; not independently executed for this draft. Neo4j Aura free tier or local Neo4j Community may be used if available; verify licensing and product prerequisites. No paid subscription is required for the local graph exercise in the companion example.

**Prerequisites:** a Neo4j instance (Aura or local), synthetic Northstar data, and optionally an agent/MCP client. Never load production data for a first trial.

1. Start a local Neo4j or Aura sandbox following official docs; create a synthetic database.
2. Run the documented import for a small CSV or use simple Cypher statements from the official tutorial. Keep the dataset to ~20 nodes.
3. Create constraints for account and invoice IDs.
4. Load two tiers: approved relationships and an inferred relationship with `status: "proposed"`.
5. Run a traversal from an account to overdue invoices and tickets; verify the path and properties.
6. Ask whether the proposed edge appears in trusted retrieval; it should not until approved.
7. Connect a Context Engine/agent tool if available and inspect returned evidence.
8. **Cleanup:** stop/destroy the sandbox instance, remove synthetic data, delete API credentials, and delete any created indexes/embeddings.

**Expected result:** the multi-hop path is returned with nodes, edges, and provenance; proposed edges are excluded from trusted answers. A newbie should be able to point at each edge and say where it came from and whether it was approved.

## Worked use case

A Support Agent asks: *"Which accounts have overdue invoices and an open ticket mentioning a shipment delay?"* Neo4j traverses Account → Invoice (overdue) and Account → SupportTicket (open) → Shipment (delayed). Each edge carries source evidence. One relationship linking the ticket to a shipment was LLM-inferred with low confidence and is `proposed`; the trusted path excludes it, returning only the approved ticket-account link and indicating that the shipment link needs review. The agent explains what it knows and what remains uncertain.

**Newbie lesson:** graphs are excellent at path explanation, but the quality of an answer depends on edge provenance and approval status. Always model both the relationship and your confidence in it.

## Newcomer deep dive

Neo4j is a property-graph database and Neo4j Context Engine is the newer agent/context layer built around that graph. Keep the two in mind separately: database maturity is high; context-engine features and packaging must be verified as GA or preview.

| Element | What it means in Neo4j | Northstar example | Practical check |
|---|---|---|---|
| Node and label | Entity with one or more labels | `(:Account {account_id:"A-200"})` | Uniqueness constraint on canonical ID |
| Relationship and type | Typed, directed edge with properties | `(:Invoice)-[:BILLED_TO]->(:Account)` | Direction, cardinality in app checks, relationship indexes |
| Property | Attribute on node or relationship | `invoice.status`, `edge.source`, `edge.confidence` | Required properties, data types, indexes for frequent lookups |
| Constraint / index | Uniqueness, existence, range/full-text/vector indexes | Unique `account_id`, vector index on policy chunks | Create before load; test query plans and latency |
| Cypher query | Pattern-matching traversal | Multi-hop path from ticket to invoice | Bound depth and result size; do not return unbounded graphs |
| Context Engine retrieval | Connector/retrieval layer for agent context | Return relevant subgraph plus evidence | Verify connector support, ranking, packaging, and tool interface |
| Approved vs proposed edge | Governance status of an extracted/inferred relationship | `E-7 status:"proposed"` excluded from trusted answers | Filter by status before retrieval and show exclusion reason |
| Graph memory | Persisted interaction or agent context (where supported) | Prior investigation notes for an account | Verify feature status, retention, privacy, and deletion |
| MCP / API / SDK | Agent and application access | MCP tool returning subgraph + provenance | Test least privilege and user-specific filtering |

### Illustrative Cypher query

The following query is illustrative of the graph shape used by the Northstar labs; verify syntax and labels against your own schema before running it. It returns approved paths from a ticket to open invoices through its account and excludes proposed edges.

```cypher
MATCH (t:SupportTicket {ticket_id: $ticketId})-[c:CONCERNS]->(a:Account)
      <-[b:BILLED_TO]-(i:Invoice {status: 'OPEN'})
WHERE c.status = 'approved' AND b.status = 'approved'
RETURN t.ticket_id AS ticket,
       a.account_id AS account,
       i.invoice_id AS invoice,
       c.source AS relationship_source,
       b.source AS invoice_source
```

For a newbie, notice three things in the query: it traverses **two relationship types**, it **filters approval status inside the query**, and it returns **evidence fields** (`source`) alongside the facts. A graph query that returns only node names is a visualization, not explainable context.

### Modeling inferred relationships safely

LLM-assisted graph extraction is useful but risky. Use a two-layer pattern:

1. **Proposed layer:** store extracted edges with `status: "proposed"`, confidence, extraction model/version, source evidence, and timestamp. They may be inspected by stewards and used for review queues.
2. **Approved layer:** only approved edges participate in trusted retrieval. Approval records reviewer, date, and rationale; revoking approval removes the edge from future answers while preserving audit history.

Also think about edge properties for temporal validity (`valid_from`, `valid_to`), source identity, and access classification. For permission-sensitive graphs, remember that the **existence of a path** can leak information even if node properties are hidden. Apply authorization before traversal where possible and test denial on counts, paths, and error messages.

### Development, deployment, and licensing

- **Aura versus self-managed:** Neo4j Aura is a managed cloud offering; self-managed/community deployments give control but require operations, backup, monitoring, upgrading, and security. Verify current offering names and regions.
- **Licensing:** Neo4j has community and commercial licensing editions with different features and support; confirm the specific license for your deployment and any Context Engine component rather than assuming a single license covers all.
- **Cost signals:** instance size/memory (graphs are memory-sensitive for traversal), storage, backups, vector index resources, model/embedding calls if used, and operations staffing.
- **Roles:** graph data engineer, ontology/knowledge engineer, domain steward, security reviewer, and AI/agent engineer.
- **Operational tasks:** graph load/refresh, constraint checks, duplicate-node monitoring, proposed-edge review, index maintenance, query latency monitoring, and export tests.

### How it compares

- **Versus RDF/OWL stores (Jena, RDF4J, GraphDB, Stardog):** RDF/OWL offers standards-based semantics, SPARQL, and sometimes reasoning; property graphs are often more approachable for application developers and edge-centric traversal. Choose based on standards/portability requirements, reasoning needs, and team skills. Bridging is possible but lossy unless mapped deliberately.
- **Versus vector databases/RAG:** vector search finds semantically similar chunks; Neo4j adds explicit relationships, multi-hop paths, and path evidence. Many systems combine both (vector index for candidate discovery, graph traversal for relationships).
- **Versus Palantir Foundry Ontology:** Foundry integrates objects, links, actions, security, and AIP at platform scale; Neo4j is more composable and developer-oriented, leaving action/approval workflows to you or an adjacent service.

### Newcomer first-week path

Day 1: install/start a local or Aura sandbox and load 10–20 synthetic nodes. Day 2: create uniqueness constraints and indexes; run a one-hop query. Day 3: run a two-hop path query and inspect returned nodes/edges/properties. Day 4: add approved vs proposed edges, filter proposed edges, and simulate review. Day 5: add a vector or full-text index if needed, test a permission filter, export a subgraph, and record query latencies.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Natural multi-hop traversal and path explanation | Requires graph modeling skills and Cypher for advanced use |
| Flexible property graph schema | Not a formal OWL reasoner; semantic constraints depend on design |
| Good fit for identity/relationship-centric agent context | Data freshness and duplicate entity resolution remain hard |
| Mature database ecosystem and tooling | Context Engine feature status/licensing must be verified |
| Vector + graph retrieval can complement each other | Operational cost and graph maintenance at scale |

**Best at:** relationship-rich domains, fraud/network analysis, supply chain, customer 360, and explainable multi-hop agent questions. **Poor fit:** pure metric reporting where a semantic layer is simpler, or teams without graph skills expecting automatic ontology correctness.

## Limitations and risks

- **Maturity:** Context Engine-specific features may be preview/early; distinguish database maturity from product-layer maturity.
- **Inference risk:** LLM-extracted edges can be wrong or duplicate; require evidence and review.
- **Identity:** row/entity-level security may need application-level enforcement; test thoroughly.
- **Semantic depth:** property graphs are flexible but not equivalent to RDF/OWL reasoning; map carefully if formal semantics are required.
- **Scale/cost:** large traversals and embeddings can be expensive; limit path depth and result size.
- **Lock-in:** Cypher and graph-specific modeling are relatively portable conceptually but not lossless to other platforms.

## Interoperability

- **Export:** CSV/JSON, Cypher dump, Neo4j APIs; RDF import/export through tooling may be possible but lossy for property graph specifics.
- **Standards:** Cypher, openCypher, Bolt, JSON; RDF/SPARQL not native though bridges exist.
- **Portability test:** export a subgraph of Northstar entities/links to JSON, compare with the companion graph fixture, and record lost provenance/constraints.
- **Agent portability:** retrieval API/tool schema may be reusable; graph query details and ranking are product-specific.

## When to choose it

**Best fit:** enterprises whose questions depend on relationships, paths, and explainability, and who can invest in identity resolution and graph curation.

**Poor fit:** metric-only analytics, strict RDF/OWL reasoning requirements without bridge tooling, or low-skill teams needing a fully managed turnkey ontology.

**Procurement questions:** Which Context Engine features are GA? How are inferred edges governed? How is identity enforced? What connectors exist? What is the export path? What are licensing and scale limits?

**Acceptance checklist:** load two-hop synthetic graph; return path with provenance; exclude proposed edge; test two identities; export subgraph; measure query latency.

## Practical verification and review

Create one correct edge, one wrong edge, and one inferred edge. Ask a multi-hop question and verify the system returns only approved correct edges, explains the excluded inferred edge, and never silently uses the wrong edge. This test distinguishes an explainable graph context system from a graph-shaped vector store.

## Common mistakes and trade-offs

- **Loading everything as nodes without a model.** Design entity types and relationship semantics first.
- **Treating graph edges as truth.** Store provenance and approval state.
- **Ignoring entity resolution.** Duplicate nodes destroy path quality.
- **Unbounded traversals.** Limit depth, fan-out, and result size for latency/cost.
- **Skipping permission tests.** Graph paths can reveal relationships that leak restricted information.

## Exercises with expected outcomes

1. Model Northstar Account, Invoice, Ticket, and two relationships. **Expected:** a multi-hop query returns a path with typed edges.
2. Add a proposed edge with low confidence and a trusted retrieval query. **Expected:** trusted query excludes it and explains exclusion.
3. Export your subgraph and compare to the Northstar fixture. **Expected:** entities and links map; approval state and query semantics require explicit mapping.

## Summary

Neo4j Context Engine builds on a mature graph database to provide graph-first context for agents: entities, typed relationships, multi-hop retrieval, and explainable paths. It is strong for relationship-rich and path-centric questions, but correctness depends on identity resolution, edge provenance, curation, and permission design. Newcomers should start with a small graph and a path test that proves both inclusion of approved edges and exclusion of proposed ones.

## References

- **[PROD-NEO4J-CONTEXT]** Neo4j, *Neo4j documentation and product portal*, https://neo4j.com/docs/ and https://neo4j.com/.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, https://www.w3.org/TR/rdf11-concepts/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.


# Chapter 13. NVIDIA Agent Knowledge Foundation and Auto-Ontology {#chapter-13}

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

![Figure 13.1 — NVIDIA component composition for agent knowledge](diagrams/v3-nvidia-component-composition.svg)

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


# Chapter 14. dbt Semantic Layer, MetricFlow, and MCP {#chapter-14}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain what dbt semantic models and the dbt Semantic Layer govern;
- describe metrics, dimensions, entities, joins, and query interfaces in dbt;
- explain the role of dbt MCP for agent access;
- distinguish metric governance from full ontology coverage.

Prerequisites are Chapters 1–5 and basic SQL/dbt concepts.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | dbt Semantic Layer, MetricFlow, semantic models, and dbt MCP (dbt Labs) |
| Category | Governed analytical metrics/semantic layer; agent integration through MCP |
| Target users | Analytics engineers, BI teams, data platform teams, AI engineers needing consistent metrics |
| Primary use cases | Define metrics once, query consistently across BI and agents; expose dbt project metadata and semantic queries to agent clients |
| Deployment | dbt Cloud Semantic Layer (managed) or supported dbt platform configurations; verify current edition and entitlements; dbt-core/MetricFlow for local development |
| Maturity | dbt semantic models and Semantic Layer are documented capabilities; dbt MCP availability and supported tools depend on platform version and access. Verify status and prerequisites. |
| Official links | Docs: https://docs.getdbt.com/ ; Semantic models: https://docs.getdbt.com/docs/build/semantic-models ; dbt MCP: https://github.com/dbt-labs/dbt-mcp |
| Checked | 2026-12-21; revalidate before publication |

**Newbie translation:** dbt builds your warehouse tables and views. A dbt semantic model declares what those tables mean: entities (customer, order), dimensions (region, month), and metrics (revenue, active customers). The dbt Semantic Layer answers metric questions through one governed definition. dbt MCP exposes project metadata and semantic queries to AI agents as tools, so the agent asks for a metric instead of writing SQL from scratch.

## The problem it solves

Metric definitions spread across dashboards, notebooks, and prompts drift. dbt semantic models centralize metric definitions alongside transformation code, making them testable and versioned. The dbt Semantic Layer serves those metrics via a consistent query interface, and dbt MCP enables agent clients to discover models and request metrics under governance.

It is a complement to a full ontology, not a substitute. A semantic model is optimized for analytical metrics and dimensions; it generally does not model arbitrary operational entities, constraints, or governed write actions. Use it as the analytical metric component of the enterprise context architecture.

## Conceptual model

![Figure 14.1 — dbt metric definitions and query path](diagrams/v3-dbt-metric-query-path.svg)

*Figure 14.1. dbt models feed semantic models; entities, dimensions, and metrics are queried consistently by BI and MCP-connected agents. Source: `shared/diagrams/v3-dbt-metric-query-path.dot`.*

| Concept | Newbie explanation |
|---|---|
| dbt model | SQL transformation that builds a table/view |
| Semantic model | Declaration binding a dbt model to entities, dimensions, and measures |
| Entity | Key that identifies a business concept and enables joins (e.g., customer_id) |
| Dimension | Attribute used to filter/group (region, order_date, segment) |
| Measure / metric | Aggregation or ratio with defined input, filters, and time behavior |
| MetricFlow | Query compiler that translates metric requests into SQL |
| dbt MCP | MCP server exposing tools/resources for dbt project and semantic layer (verify tool list) |
| Exports/caching | Precomputed metric tables or cached query paths for performance (where supported) |

Verbs: define, test, compile, query, cache/export, expose. Authority comes from the dbt project and code review/CI; identity and access are enforced through platform integration and warehouse grants. Provenance is strong at model/column/lineage level but does not capture sentence-level policy evidence.

## Architecture and components

- **Control plane:** dbt project Git repository, semantic model YAML, tests, CI checks, and dbt platform access controls.
- **Data plane:** warehouse tables/views, MetricFlow query compilation, semantic query service, and MCP server/tool execution.
- **Ingestion:** dbt models transform source data into governed tables; semantic models reference those models.
- **Interfaces:** dbt CLI/Cloud, SQL via MetricFlow, BI integrations, dbt Semantic Layer APIs, and MCP tools.
- **Dependencies:** warehouse, dbt platform edition/features, semantic layer configuration, MCP client supporting stdio/HTTP as applicable, and credentials.

The key architectural question: which system is authoritative for metrics? If dbt is authoritative, catalog/ontology pages should reference the dbt metric rather than duplicate its formula.

## Feature walkthrough

A documented evaluation sequence using the companion example as the local analog:

1. Create a dbt model for invoices and accounts with clean grain and tested keys.
2. Add a semantic model declaring entities `invoice` and `account` with a supported join.
3. Define dimensions `region`, `fiscal_quarter`, `invoice_status` and metrics `recognized_revenue`, `overdue_balance`.
4. Add tests/validation for non-null keys, uniqueness, and accepted values.
5. Query the metrics through MetricFlow or the Semantic Layer query interface; compare to manual SQL.
6. Configure dbt MCP according to official docs and connect an agent client.
7. Ask the agent for recognized revenue by region; inspect the tool call and returned data/evidence.
8. Test an unauthorized query or metric if access controls apply; verify warehouse permissions still hold.
9. Check MCP tool inventory and avoid exposing write/admin tools to read-only agents.

## Quick start: first useful result

**Status:** Documented walkthrough plus a fully local companion example; the cloud MCP path is not independently executed for this draft. Local example runs offline with Python standard library and synthetic Northstar data.

**Prerequisites (local):** Python 3 and the repository's `examples/enterprise-context-ecosystem/`. **Prerequisites (cloud):** a dbt project, warehouse, dbt platform access with Semantic Layer/MCP entitlements as required, and synthetic data.

1. **Local path:** in the companion example, inspect `dbt/models/northstar.yml` and run the local semantic query script to see metric definitions and results. This demonstrates the concept without a paid account.
2. **Cloud path:** follow official dbt docs to define a semantic model in your project and query it with MetricFlow using a sandbox warehouse and synthetic data.
3. Configure dbt MCP per the repository README; use environment variables or a secret manager for credentials, never committed files.
4. Expose only the minimum tools to the agent (metadata discovery and semantic query), not administrative operations.
5. Ask: *"What was recognized revenue by region for last quarter?"* Compare the agent's returned values with direct Semantic Layer query results.
6. Test a restricted warehouse role and confirm unauthorized rows are not leaked.
7. **Cleanup:** revoke MCP credentials, remove sandbox models/data, stop warehouse compute, and remove local environment artifacts if needed.

**Expected result:** metric query returns identical values through direct query and agent tool; the agent can explain the metric definition and source model. If the agent writes its own SQL instead of using the governed metric tool, the integration pattern is wrong.

## Worked use case

Northstar defines `recognized_revenue` and `overdue_balance` in dbt semantic models. A BI dashboard and an agent both ask for EMEA revenue; both receive the same compiled result because both use the same metric definition. When Finance changes revenue recognition from invoice date to posted date, the team updates and tests the dbt semantic model; both dashboard and agent reflect the change. For the ontology-style question "which accounts have overdue invoices and open support tickets?", dbt provides the overdue metric by account but does not define support ticket relationships; the agent must combine the metric with another context service.

**Newbie lesson:** dbt is excellent for consistent metrics and trustworthy joins, but you still need an ontology/graph for broader entity relationships and actions.

## Newcomer deep dive

dbt is one of the easiest products in this volume to try locally because definitions live in version-controlled YAML and SQL. The companion example includes a semantic model sketch in `dbt/models/northstar.yml`.

| Construct | What it declares | Northstar example | Tests/checks to add |
|---|---|---|---|
| dbt model | SQL transformation producing a table/view at a defined grain | `stg_invoices` at invoice grain | `not_null`, `unique`, relationship tests, freshness |
| Semantic model | Binds a model to entities, dimensions, and measures | `northstar_finance` over `stg_invoices` | Validate grain and join paths; avoid fan-out |
| Entity | Key used to join semantic models | `invoice_id`, `account_id` | Uniqueness and referential checks at the SQL layer |
| Dimension | Attribute used for filtering/grouping | `invoice_status`, `due_date`, `posted_date` | Accepted values and time-granularity correctness |
| Measure | Aggregation expression | `sum(amount)` as `invoice_amount` | Business-defined exclusions such as tax or cancelled status |
| Metric | Named business calculation with filters | `recognized_revenue`, `overdue_balance` | Golden values against synthetic rows and edge cases |
| Semantic query interface | Compiles metric requests to SQL | Revenue by region and quarter | Compare compiled SQL/results with direct validated query |
| dbt MCP | Agent-facing tool/resource layer | Discover models and query metrics | Least-privilege tool list, credential scoping, version pinning |

### What dbt solves and what it leaves to other layers

dbt is strong at **analytical precision**: one metric definition, tested joins, reviewed YAML, lineage, and consistent results for BI and agents. It deliberately does not solve:

- canonical entity identity across CRM/ERP/support (you still need identity resolution);
- arbitrary ontology types, constraints, or operational state machines;
- graph path traversal for questions such as ticket → shipment → account → invoice;
- governed write actions, approvals, and side effects;
- document/policy evidence retrieval and sentence-level provenance.

A clean enterprise design often uses **dbt as metric authority**, a catalog/ontology for concepts and relationships, a graph/context service for paths, a document retrieval service for evidence, and an action service for writes. dbt MCP then exposes the metric slice to agents.

### dbt MCP integration checklist

MCP support is evolving; verify the current tool inventory in the official repository and docs. For a pilot:

1. Pin the MCP server version and record its license and configuration.
2. Connect with a **read-only** role scoped to the sandbox project/warehouse; never commit credentials. Use environment variables or a secret manager.
3. Inspect the available tools/resources/prompts. Remove or avoid admin, write, or broad SQL execution tools unless specifically required and governed.
4. Document the tool schema and test two agent clients where feasible.
5. Verify that the agent calls the semantic query tool for metrics and does not silently fall back to arbitrary SQL.
6. Log tool calls and results with user identity and metric version; avoid logging restricted row data.
7. Test failure behavior: unknown metric, invalid dimension, warehouse permission denial, timeout, and stale metadata.

### Local versus cloud development

- **Local/dbt Core + MetricFlow:** useful for defining and testing semantic models and comparing compiled SQL; check which MetricFlow/semantic features are available in your installed versions and license. The book's local lab does not install dbt, so treat the YAML as illustrative rather than a tested dbt project.
- **dbt platform Semantic Layer:** provides managed query service, caching/exports, and integrations; requires a dbt account/edition and warehouse connection. Verify current entitlements and pricing.
- **Cost signals:** warehouse compute per metric query, Semantic Layer/platform subscription, MCP/agent call overhead, caching/export storage, and analytics engineering time for model maintenance.
- **Roles:** analytics engineer (model/metric owner), data steward, platform/warehouse admin, security reviewer, and AI/agent owner.

### How it compares

- **Versus Snowflake semantic views/Cortex:** both express metrics over warehouse tables. dbt definitions live in Git and are portable across warehouses; native semantic layers are integrated with one platform's governance and AI services. Many teams combine them, choosing one authority per metric.
- **Versus Databricks Unity Ontology/Catalog and Google Knowledge Catalog:** dbt provides metric semantics; catalogs provide asset discovery, ownership, glossary, and context packaging. Catalog definitions should link to dbt metrics rather than duplicate formulas.
- **Versus Fabric semantic models:** Power BI semantic models are strong for BI and Fabric agents; dbt is strong for transformation-centric, warehouse-agnostic metric governance. Choose based on where transformations and BI definitions already live.

### Newcomer first-week path

Day 1: identify one metric and read its current SQL in dashboards/notebooks. Day 2: create a small dbt model at the correct grain and add uniqueness/referential tests. Day 3: declare one entity, two dimensions, and two metrics in a semantic model YAML. Day 4: compare metric results with manual SQL and test an edge case (tax, duplicates, cancelled rows). Day 5: inspect the MCP server tools and repository docs, run a read-only query from an agent client, and record which questions dbt cannot answer.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Metrics defined in version-controlled code with tests | Limited to analytical semantics; not a full operational ontology |
| Consistent results across BI and agents | Requires warehouse/dbt platform and discipline in model design |
| Lineage and model context available to agents via MCP | MCP tool availability and entitlements change; verify current docs |
| Strong fit for analytics engineers already using dbt | Complex joins and fan-out still need careful modeling; performance/caching config |
| Local, reproducible metric logic in project files | Governance of PII/row access relies on warehouse/platform controls |

**Best at:** governed analytical metrics and agent access to trusted definitions. **Poor fit:** operational entity graphs, constraints/rules beyond metrics, governed actions, or document evidence without additional layers.

## Limitations and risks

- **Scope:** metrics/dimensions/entities are not arbitrary ontology classes, actions, or policy expressions.
- **MCP maturity:** dbt MCP tools/resources cover specific project/semantic capabilities; do not assume full ontology or write governance.
- **Access control:** verify how Semantic Layer credentials and warehouse roles combine; avoid broad service credentials in MCP.
- **Prompt injection/tool misuse:** treat tool descriptions and outputs as untrusted; constrain tool scope.
- **Definition drift:** semantic YAML must stay aligned with model changes; CI tests help.
- **Edition/feature changes:** verify current entitlements and pricing.

## Interoperability

- **Export:** semantic model YAML, metric definitions, dbt manifest/catalog, compiled SQL; metrics can be reimplemented elsewhere but not automatically portable.
- **Standards:** SQL, YAML, dbt manifest JSON, MCP, OpenAPI where supported.
- **Portability test:** map a dbt semantic model metric definition to the Northstar JSON metric format and compare outputs on identical synthetic data; record lost time/join semantics.
- **Second consumer:** a BI tool and an MCP agent consuming the same metric demonstrate multi-consumer governance but not cross-vendor ontology portability.

## When to choose it

**Best fit:** dbt/warehouse-centric analytics teams that need trusted metrics for dashboards and agents, with existing CI and analytics engineering discipline.

**Poor fit:** organizations needing an operational ontology, graph relationships, or governed write actions as the primary context problem.

**Procurement questions:** Which Semantic Layer/MCP features are included? How are credentials scoped? Can tool inventory be restricted? What is the export path? How do caching and freshness work?

**Acceptance checklist:** define two metrics; query locally and through agent; compare exact results; test restricted role; confirm agent uses metric tool rather than raw SQL; document scope limits.

## Practical verification and review

Test a definition change end-to-end: modify a metric filter in a sandbox, run tests, query via the Semantic Layer and via MCP, and confirm both change while an unrelated metric remains stable. Record versions and lineage. This proves the metric is truly governed and not hard-coded in prompts or dashboards.

## Common mistakes and trade-offs

- **Letting the agent bypass the semantic layer.** Prompt/harness should require governed tools.
- **Using dbt metrics as an ontology.** Do not stretch dimensions to represent operational actions.
- **Broad service credentials.** Use least privilege and user/role context where supported.
- **Ignoring metric grain.** Duplicate rows from joins are the most common wrong-number bug.
- **Not exposing metric definitions to agents.** The definition string is useful context alongside the number.

## Exercises with expected outcomes

1. Compare a dbt-style semantic metric definition with the local Northstar metric in `examples/enterprise-context-ecosystem/`. **Expected:** identical result on synthetic invoices for total revenue.
2. Classify three questions as dbt-appropriate or needing another context layer. **Expected:** metric-by-region is dbt; invoice-to-ticket multi-hop and credit action are not.
3. Inspect a tool list exposed to an agent. **Expected:** identify at least one tool that should be removed or read-only-scoped for least privilege.

## Summary

The dbt Semantic Layer and MetricFlow provide governed, versioned analytical metrics and trusted joins; dbt MCP exposes project and semantic capabilities to agent clients. They are a strong analytical complement to an enterprise context ecosystem and a good first step for newcomers because definitions live in reviewable code. They do not replace an operational ontology, graph context, or governed action model.

## References

- **[PROD-DBT-SEMANTIC]** dbt Labs, *dbt Semantic Layer and semantic models documentation*, https://docs.getdbt.com/docs/build/semantic-models.
- **[PROD-DBT-MCP]** dbt Labs, *dbt MCP repository*, https://github.com/dbt-labs/dbt-mcp.
- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[STD-OPENAPI]** OpenAPI Specification, https://spec.openapis.org/oas/latest.html.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.


# Chapter 15. Atlassian Teamwork Graph and Domain-Specific Context {#chapter-15}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain what Atlassian Teamwork Graph and Rovo provide as collaboration context;
- describe work objects, relationships, source permissions, and agent access;
- explain why collaboration context complements but does not replace an enterprise ontology;
- assess fit, limitations, and portability for newcomers.

Prerequisites are Chapters 1–5 and familiarity with collaboration tools such as Jira and Confluence.

## At a glance

| Field | Summary |
|---|---|
| Product and vendor | Atlassian Teamwork Graph and Rovo (Atlassian) |
| Category | Collaboration/work context graph; AI search and agents over work data |
| Target users | Product and engineering teams, operations, knowledge workers, platform teams using Atlassian Cloud |
| Primary use cases | Connect projects, issues, pages, goals, people, and work relationships; retrieve permission-aware work context; AI search/agents in collaboration workflows |
| Deployment | Atlassian Cloud managed services; permissions and product availability depend on plan and admin settings |
| Maturity | Teamwork Graph/Rovo capabilities evolve; verify GA/preview status, plans, and admin controls in official Atlassian documentation |
| Official links | Atlassian: https://www.atlassian.com/ ; Rovo: https://www.atlassian.com/software/rovo ; Docs: https://support.atlassian.com/rovo/ ; Developer: https://developer.atlassian.com/ |
| Checked | 2026-12-21; revalidate before publication |

**Newbie translation:** Atlassian tools already hold how work gets done: Jira issues, Confluence pages, projects, goals, teams, and the links between them. Teamwork Graph organizes these as connected work objects with permissions. Rovo uses that context to help people search, summarize, and act. It is a domain context source about *work*, not the system of record for customers, invoices, or contracts.

## The problem it solves

Enterprise agents often lack the "why" and "who" behind work: which project owns a migration, which ticket blocked a launch, which decision page approved a design, and who is allowed to see a restricted page. Teamwork Graph connects work artifacts and respects source permissions; Rovo brings AI assistance into the collaboration surface.

It complements business ontologies by supplying work context that can be linked to domain entities (for example, a product launch page linked to a product ID or an incident ticket linked to a customer). It does not attempt to be a governed analytical semantic layer or operational action model for finance, orders, or contracts.

## Conceptual model

![Figure 15.1 — Atlassian Teamwork Graph as a domain context source](diagrams/v3-atlassian-teamwork-graph.svg)

*Figure 15.1. Work objects, relationships, permissions, and Rovo consumption, with links to enterprise domain context. Source: `shared/diagrams/v3-atlassian-teamwork-graph.dot`.*

| Concept | Newbie explanation |
|---|---|
| Work object | A Jira issue, Confluence page, project, goal, sprint, or person/team artifact |
| Relationship | Links such as blocks, relates to, mentions, belongs to, assigned to |
| Teamwork Graph | Connected representation of work objects and relationships |
| Source permissions | Access rules from Jira/Confluence and product admin settings |
| Rovo | AI-assisted search, chat, and agents over Atlassian context |
| Agent/tool integration | Rovo agents or APIs/MCP-style access where documented |
| Cross-domain link | A mapping from a work object to an enterprise entity ID (e.g., customer, product, contract) |

Verbs: connect, search, summarize, retrieve, relate, act within supported workflows. Identity is tied to Atlassian user permissions; provenance includes object links and source URLs/versions, but cross-domain evidence requires explicit mapping.

## Architecture and components

- **Control plane:** Atlassian organization/site administration, product permissions, data residency, app/agent configuration, and connector settings.
- **Data plane:** Jira/Confluence/JSM content, Teamwork Graph indexing/relationship serving, Rovo search/chat/agents.
- **Ingestion:** native Atlassian content plus connectors for external sources where supported; enterprise systems require custom mapping or a separate context layer.
- **Interfaces:** Atlassian UI, Rovo agents, REST APIs, webhooks, and developer platform tools (verify current agent/extensibility interfaces).
- **Dependencies:** Atlassian Cloud plan, admin enablement, identity provider/SSO, app permissions, and data residency choices.

A key boundary decision: does the work graph remain a source of collaboration context, or do you project selected work objects into an enterprise graph/ontology? Project only what is needed, with entity mapping and access filters.

## Feature walkthrough

A documented evaluation sequence (verify current product labels):

1. In a sandbox Atlassian site, create a synthetic project with two issues, a page, and a linked goal.
2. Link an issue to a page and relate two issues; add a permission restriction to one page.
3. Use Rovo search/chat to ask: *"What blocks the Northstar migration and which decision page approved it?"*
4. Inspect the sources cited and verify the restricted page is not exposed to an unauthorized user.
5. Test an agent or automation workflow that summarizes issue status into a project update.
6. Attempt to map a work object to an external Northstar entity (e.g., a custom field with product ID or account ID).
7. Verify how mapping survives edits and whether external IDs are searchable.
8. Document data residency and retention settings that affect context use.

## Quick start: first useful result

**Status:** Documented walkthrough; not independently executed for this draft. Requires an Atlassian Cloud site with appropriate plan/admin permissions; features such as Rovo may not be available on all plans. Check official docs and admin consent requirements.

**Prerequisites:** sandbox Atlassian site, synthetic project/page data, two test users with different permissions, and admin permission to enable Rovo/agents if not already enabled.

1. Create a synthetic project and a handful of issues/pages; do not use customer data.
2. Add cross-links and a restricted page visible only to one test user.
3. Enable/access Rovo according to official docs and site settings.
4. Ask a question that requires two hops (issue → linked page → decision).
5. Repeat as the unauthorized user and verify no leakage of restricted content.
6. Create a small external mapping field (e.g., synthetic account ID) and test whether an agent can retrieve by that ID.
7. **Cleanup:** remove synthetic content, revoke test users/app access, disable test agents/automation, and revert admin changes.

**Expected result:** answer cites the linked issue/page and respects permissions; external mapping is retrieved only if explicitly modeled and permitted. If permission filtering fails, stop and review admin/app access before any pilot.

## Worked use case

A product team tracks the Northstar customer portal release in Jira and documents approval decisions in Confluence. An agent asked "what is blocking the portal release for enterprise accounts?" traverses Teamwork Graph from the release epic to blocking issues to decision pages, then joins to customer/account entities through a custom product ID mapping stored in an enterprise context layer. The collaboration graph supplies *work status and decisions*; the enterprise graph supplies *customer and contract facts*. A Support Agent unauthorized for restricted HR pages cannot see them even if linked.

**Newbie lesson:** collaboration context is rich but domain-specific. It explains work and decisions; it does not by itself define revenue or customer identity.

## Newcomer deep dive

Atlassian products hold a large amount of context about *how work happens*. Understanding what Teamwork Graph connects helps you decide where it fits beside a business ontology.

| Work context | Typical objects and links | What it answers | Boundary/limitation |
|---|---|---|---|
| Delivery work | Jira projects, epics, issues, statuses, sprints, boards, links (`blocks`, `relates to`) | What is planned, in progress, blocked, or done? | Jira fields reflect team practice; they are not financial or customer master data |
| Knowledge and decisions | Confluence spaces/pages, page trees, mentions, comments, attachments | Which decision, design, or policy was documented and by whom? | Stale pages, duplicate docs, and page quality affect retrieval |
| Service management | JSM requests, queues, SLA fields, linked assets (where used) | What support requests exist and how are they related? | Verify product/plan coverage and mapping to external customer IDs |
| People and goals | Users, teams, reporting/ownership relationships, goals where configured | Who owns or collaborates on the work? | Org data can lag HR systems; privacy rules apply |
| External mappings | Custom fields, labels, issue links, app data referencing product/account IDs | How does work connect to Northstar Product/Account? | Mapping ownership and validation are the customer's job |
| Permissions | Jira/Confluence permissions, space/page restrictions, app scopes | What can this user retrieve or act on? | External connectors/agents must preserve source permissions; test negative cases |
| AI layer (Rovo) | Search, chat, and agents over Atlassian context | Natural-language retrieval, summarization, and workflow assistance | Not a general-purpose enterprise ontology; verify plan/admin controls and data handling |

### Where Teamwork Graph adds unique value

Enterprise ontologies often model what is true about customers, contracts, products, and invoices, but miss **work and decision context**:

- Why was a customer onboarding delayed? A linked Jira issue and Confluence decision page may explain it.
- Who approved a change? A page history and linked approval issue provide evidence.
- Which projects are blocked by a dependency? Issue links and epics expose paths not present in a CRM.

This context is highly valuable to agents, but it should remain **domain-scoped and permission-aware**. A support agent might be allowed to see a customer-facing incident ticket but not a restricted HR page or internal strategy document linked from the same issue. Retrieval must enforce source permissions per object, not just at the agent/site level.

### Mapping work objects to enterprise entities

A practical design is to keep Teamwork Graph as the authority for work objects and create a small governed crosswalk:

| Work object field | Enterprise key | Validation | Owner |
|---|---|---|---|
| Jira custom field `product_id` | Northstar Product ID | Required/format-checked, must exist in product master | Product operations |
| Issue link `affects customer` (app field) | Canonical Account/Entity ID | Resolved through identity crosswalk; no names alone | Support operations |
| Confluence page label/space | Domain/process taxonomy term | Approved label list; periodic cleanup | Knowledge management |
| Project/portfolio field | Business unit / initiative ID | Controlled vocabulary; finance/portfolio owner | PMO |

Treat this mapping as data with validation and provenance. Do not expect Rovo or Teamwork Graph to infer canonical customer identity from free-text mentions reliably. When an agent combines work and enterprise context, it should show which system supplied each fact.

### Admin, plan, and security considerations

- **Plan availability:** Rovo and Teamwork Graph-related capabilities depend on Atlassian Cloud plan, site configuration, and admin enablement. Verify current plans, regions, and data-residency options in official documentation.
- **Admin controls:** review app permissions/scopes, connected apps, AI feature opt-in/out settings, audit logs, retention, and egress controls. Involve security early.
- **Roles:** Atlassian site/org admin, project/space admin, security reviewer, knowledge manager, and AI/agent owner.
- **Cost signals:** Atlassian Cloud plan upgrades, Rovo/agent usage, app marketplace add-ons, connector/integration engineering, and content cleanup/curation effort.
- **Operational tasks:** permission tests across linked objects, duplicate/stale issue cleanup, crosswalk validation, Rovo agent evaluation, and review of AI outputs before workflow automation.

### How it compares

- **Versus a broad enterprise ontology/catalog:** Teamwork Graph is deep on work artifacts and relationships, shallow on financial/customer master data. It complements rather than competes with customer/product/invoice ontologies. Use it as a domain context source.
- **Versus document RAG alone:** Teamwork Graph adds typed work relationships and permission-aware links between issues, pages, and people; document RAG alone retrieves text passages without those relationships.
- **Versus marketplace AI apps/connectors:** native Rovo/Teamwork Graph benefits from native permissions and object awareness, but app-based connectors may be needed to bridge other systems. Evaluate scope, data handling, and permission propagation for any app.

### Newcomer first-week path

Day 1: in a sandbox site, create a project with two linked issues and a linked decision page. Day 2: restrict the page to one test user and confirm source-permission behavior. Day 3: ask Rovo a two-hop question about the linked work and inspect citations. Day 4: add a synthetic external product/account ID field and test retrieval by it. Day 5: document where work context stops (customer master, financials, actions) and what cross-domain mapping or tool is needed.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Rich, native context about work, people, projects, and decisions | Limited to collaboration domain; not a full enterprise ontology/semantic layer |
| Permission-aware over Atlassian content | Cross-domain joins and canonical IDs require external modeling |
| Fast time-to-value for teams already in Atlassian Cloud | Plan/feature availability and admin controls vary; Rovo status must be verified |
| Rovo brings AI into existing workflows | AI output quality depends on data hygiene, links, and page quality |
| Strong audit through source object links | Provenance across external systems requires explicit mapping |

**Best at:** product/engineering/operations teams using Jira/Confluence who need work-context agents and permission-aware search. **Poor fit:** as the system of record for finance, orders, contracts, analytics metrics, or governed external actions.

## Limitations and risks

- **Domain scope:** work artifacts are not authoritative master data for customers or financials.
- **Maturity/plan:** verify Rovo and Teamwork Graph capability status, pricing, and admin prerequisites.
- **Permission leakage:** external connectors and agents must preserve source permissions; test negative cases.
- **Data residency/retention:** collaboration data may be subject to regional or legal constraints.
- **Entity mapping:** external IDs in custom fields can be stale or inconsistent; govern them.
- **Action safety:** Rovo agents performing Jira/Confluence writes need scoped permissions and audit; treat as governed actions.

## Interoperability

- **Export:** REST APIs for Jira/Confluence objects and links; GraphQL/developer APIs where available; Teamwork Graph internal graph is not necessarily fully exportable.
- **Standards:** REST/JSON, Atlassian APIs, webhooks, possibly MCP/agent integration where documented; RDF/OWL not native.
- **Portability test:** export a small issue/page/link set, map to the Northstar graph structure, and record lost permissions, comments, and relationship semantics.
- **Cross-context integration:** link by stable business keys (product ID, account ID) rather than names to survive renames.

## When to choose it

**Best fit:** Atlassian-centric organizations wanting permission-aware work context and AI assistance inside collaboration workflows, with a separate enterprise context layer for customer/product/operational truth.

**Poor fit:** use cases requiring financial metrics, contract ontology, or governed operational actions outside collaboration workflows.

**Procurement questions:** Which Rovo/Teamwork Graph capabilities are included in our plan? How are permissions and data residency enforced? What APIs expose objects/links? How can external IDs be mapped? What audit exists?

**Acceptance checklist:** create linked objects; ask a multi-hop question with citations; test restricted page; link an external synthetic ID; document domain boundary and export path.

## Practical verification and review

Run a "source-of-truth" boundary test: ask a question that combines a Jira status and an invoice status. Verify the collaboration agent does not invent invoice data; it should either call an approved enterprise context tool or state that it cannot access it. Also test permission leakage across linked restricted pages.

## Common mistakes and trade-offs

- **Treating Jira/Confluence fields as master data.** Use stable mappings and clear ownership.
- **Assuming all linked content is visible to the caller.** Permissions may differ per source object.
- **Letting agents write issues without scoped permissions.** Treat automation as governed action.
- **Ignoring content hygiene.** Stale pages and duplicate issues degrade retrieval quality.
- **Over-projecting work objects into a central graph.** Keep the work graph as a domain source and project selectively.

## Exercises with expected outcomes

1. Create a two-hop work context (issue → page → goal) and retrieve it through search/agent. **Expected:** answer cites each object and respects permissions.
2. Add a restricted page and retest with an unauthorized user. **Expected:** no content leakage in answer, citations, or metadata.
3. Design a mapping from a Jira custom field to a Northstar product ID. **Expected:** mapping has owner, validation rule, and fallback if missing.

## Summary

Atlassian Teamwork Graph and Rovo provide permission-aware context about work objects and decisions, making them a valuable domain-specific complement to enterprise ontologies. They are not a substitute for customer/product/financial master data, analytical metrics, or governed operational actions. Newcomers should understand them as a "how work gets done" context source that becomes more useful when linked to enterprise entities through stable governed mappings.

## References

- **[PROD-ATLASSIAN-TWG]** Atlassian, *Teamwork Graph and Atlassian developer documentation*, https://developer.atlassian.com/ and https://www.atlassian.com/.
- **[PROD-ATLASSIAN-ROVO]** Atlassian, *Rovo product and support documentation*, https://www.atlassian.com/software/rovo and https://support.atlassian.com/rovo/.
- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.


# Chapter 16. Open-Source and Composable Alternatives {#chapter-16}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- compare major open-source graph, ontology, semantic, and catalog components;
- decide which capabilities to buy, build, or combine;
- estimate the hidden operational cost of a composable stack;
- run a portability and standards test on a small Northstar model.

Prerequisites are Chapters 1–5 and basic Linux/Python experience.

## At a glance

| Component family | Examples | Primary role |
|---|---|---|
| RDF/OWL engines and libraries | Apache Jena, Eclipse RDF4J | RDF storage, SPARQL, OWL/RDFS reasoning, SHACL validation |
| Graph databases | Neo4j, GraphDB, Stardog, TerminusDB, TypeDB, Memgraph | Property graph or RDF graph storage/query |
| Metadata catalogs | OpenMetadata, DataHub | Data discovery, lineage, ownership, glossary, governance |
| Semantic/metric layers | dbt Semantic Layer/MetricFlow (open-core), Cube and similar | Governed metrics and query APIs |
| Ontology authoring/validation | Protégé, SHACL tools, RDF tooling | Model authoring, validation, curation |
| Agent integration | MCP servers, custom APIs, SDKs | Tool/resource exposure to agents |

Deployment is self-managed or managed third-party; licensing ranges from Apache 2.0/BSD to open-core/commercial. Verify each project's current license, release, security posture, and support options at evaluation time.

**Newbie translation:** instead of buying one platform, you can assemble open-source components: a graph or RDF store for meaning and relationships, a catalog for data governance, a semantic layer for metrics, and MCP/API wrappers for agents. You gain control and portability, but you become the integration and operations team.

## The problem it solves

Enterprises often need vendor neutrality, self-hosting, on-premises deployment, standards compliance, or lower license cost. Open-source and composable stacks address these by allowing best-of-breed components with explicit ownership. They also let a team start small with open standards (RDF/OWL/SHACL/SPARQL) and avoid committing to a vendor's proprietary ontology model.

The trade-off is engineering responsibility: connectors, identity propagation, upgrade testing, security patching, backup, performance tuning, and evaluation become internal work.

## Conceptual model

![Figure 16.1 — Open-source composable context stack](diagrams/v3-open-source-composable-stack.svg)

*Figure 16.1. A composable stack combines catalogs, semantic models, RDF/graph stores, validation, policy, retrieval, and agent adapters. Source: `shared/diagrams/v3-open-source-composable-stack.dot`.*

| Component | What it gives you | What it does not give you by itself |
|---|---|---|
| RDF store/RDF4J/Jena | Standards-based triples, SPARQL, OWL/RDFS, SHACL | Managed connectors, steward UI, enterprise identity integration |
| Graph database | Efficient traversal, property graph or RDF model | Ontology discipline, canonical identity, governance workflow |
| Metadata catalog | Discovery, lineage, glossary, ownership | Formal reasoning, entity graph, action model |
| Semantic layer | Metric definitions and query compilation | Operational entities/relationships/actions |
| Policy engine | Authorization decisions | Policy authoring, identity resolution, context mapping |
| MCP/API adapter | Agent tool surface | Semantic interoperability between systems |

Verbs: assemble, ingest, validate, reason, query, serve, monitor, upgrade. Identity, provenance, and approval are cross-cutting concerns the team must design end to end.

## Architecture and components

- **Control plane:** Git-based ontology/model/config versions, review process, schema registry, policy administration, and access management.
- **Data plane:** RDF/graph stores, search/vector indexes, query services, semantic layer runtime, API/MCP servers.
- **Ingestion:** connector framework (Airbyte, custom Python/SQL, Kafka, document ETL), evidence store, identity resolution service.
- **Interfaces:** SPARQL, Cypher, SQL, GraphQL/REST, MCP tools/resources, SDKs.
- **Operations:** Kubernetes or VMs, service discovery, secrets, logging/tracing, backup/restore, disaster recovery, upgrade cadence, security scanning.

A minimal feasible stack for learning: RDF/triples or JSON graph fixture + SHACL-like validation + simple HTTP/MCP server + tests. For production, add HA storage, monitoring, access control, and change management.

## Feature walkthrough

1. Model the Northstar graph in Turtle/RDF or a property graph: Account, Invoice, Ticket, Policy with relationships.
2. Validate instances with SHACL or application constraints; reject an invoice missing an account.
3. Expose a SPARQL or graph query that returns overdue invoices with paths and evidence.
4. Add a simple policy filter that removes records not permitted for the caller.
5. Wrap the query as an MCP-style tool or local API returning answer + evidence.
6. Test round-trip export: RDF ↔ JSON/CSV ↔ property graph; record semantic loss.
7. Measure operational tasks: backup/restore, upgrade a package version, rotate credentials, add a new source.

## Quick start: first useful result

**Status:** Local Northstar example uses Python standard library and is tested without external services; optional RDF tools can be installed locally. No cloud account or paid license is required for the core exercise. The example's verification record records the actual execution.

**Prerequisites:** Python 3, repository checkout, and optionally Apache Jena/RDF4J command-line tools or a local graph database if you want to extend the exercise.

1. Open `examples/enterprise-context-ecosystem/` and read the README.
2. Run the local lab script:
   `python3 run_lab.py`
3. Inspect the ontology file, graph fixture, role/permission fixture, and generated verification outputs.
4. Run the tests:
   `python3 -m unittest discover -s tests -v`
5. Compare the Northstar JSON ontology with `ontology/northstar.ttl`; note what is expressible in RDF/OWL/SHACL and what is application logic.
6. Optional: load the Turtle file into Jena/RDF4J or a triplestore and run the sample SPARQL query.
7. **Cleanup:** remove generated build outputs and deactivate/delete any local environment you created.

**Expected result:** labs demonstrate metric conflict detection, graph traversal, permission filtering, governed action approval, and portability export; tests pass on the synthetic dataset. RDF tool results must be recorded separately as optional and not claimed unless executed.

## Worked use case

Northstar's team chooses an open-source stack: PostgreSQL/CSV fixtures + HTTP API in a small service + optional RDF triplestore for ontology validation + a policy filter in the service + MCP wrapper for agents. They model canonical customer IDs and approve actions through application code. Six months later, adding a new document source requires building a connector and evidence extraction pipeline; upgrading the triplestore requires regression testing queries and constraints. The architecture is portable and transparent, but consumes platform engineering time.

**Newbie lesson:** composability trades license cost for engineering ownership. You can start small and add components only when a question requires them.

## Newcomer deep dive: component product guide

The following comparison is a starting map, not a current license or feature audit. Verify licenses, releases, supported versions, and security posture on official project sites at evaluation time.

| Component | Primary role | Typical interfaces | Strengths for context systems | Cautions / what you operate |
|---|---|---|---|---|
| Apache Jena | RDF/OWL toolkit and SPARQL engine, with TDB storage and Fuseki server | Java APIs, SPARQL, SHACL tooling | Standards-first RDF/OWL/SPARQL; suitable for ontology validation and knowledge graph prototypes | JVM operations, performance tuning, reasoning configuration, UI/governance still needed |
| Eclipse RDF4J | Java framework and server for RDF, SPARQL, repositories | Java API, SPARQL, HTTP server | Modular RDF storage/query; good for embedding/integrating into Java services | Similar operational and modeling responsibilities as Jena |
| GraphDB | RDF database with reasoning and SPARQL | SPARQL, HTTP API, workbench | Enterprise RDF workloads, ontology reasoning features, connectors | Commercial editions/licensing; verify free vs enterprise limits |
| Stardog | Knowledge graph platform | SPARQL, GraphQL/APIs, virtual graphs | Combines RDF knowledge graph with virtualization and query interfaces | Commercial licensing/support; evaluate total cost and lock-in |
| Neo4j | Property graph database and graph tooling | Cypher/Bolt, HTTP APIs, SDKs, vector indexes | Developer-friendly traversal, multi-hop paths, graph algorithms, Context Engine layer | Community vs commercial licensing; semantic reasoning/standards differ from RDF/OWL |
| TerminusDB | Document/graph database with versioning features | JSON, GraphQL/API, CLI | Versioned graph/document store; interesting for auditable models | Smaller ecosystem; verify maturity and feature fit |
| TypeDB | Typed database with a logical type system and query language | TypeQL, drivers | Rich typed schema and constraint-oriented modeling | Product/community status and query skill needed; verify current documentation and license |
| Memgraph | In-memory property graph database | Cypher-compatible queries, APIs | High-performance graph traversal/analytics | Memory sizing, compatibility details, license terms need verification |
| OpenMetadata | Metadata catalog and governance platform | Web UI, REST APIs, connectors, ingestion framework | Data discovery, lineage, glossary, ownership, policies, collaboration | Connector maintenance, upgrade path, identity integration; not an OWL reasoner |
| DataHub | Metadata platform and catalog | Web UI, GraphQL/REST APIs, ingestion framework, stream events | Broad metadata/lineage ecosystem, extensible metadata model, search | Operational complexity, connector upkeep, governance process still required |
| dbt / MetricFlow | SQL transformation and semantic metrics (open-core) | SQL/YAML, CLI, Semantic Layer/MCP | Versioned metric definitions and tests close to warehouse data | Not an operational ontology/action layer; platform entitlements vary |

### Choosing among graph and semantic stores

Use requirements, not popularity:

1. **Do you need formal standards and reasoning?** If RDF/OWL/SHACL/SPARQL portability and ontology reasoning are required, evaluate Jena, RDF4J, GraphDB, or Stardog first.
2. **Are developer ergonomics and multi-hop traversal primary?** Property graphs such as Neo4j or Memgraph may be a faster fit for applications and agents; map ontology concepts explicitly and accept that formal reasoning is not native.
3. **Do you need metadata discovery and governance more than inference?** OpenMetadata or DataHub cover catalog, lineage, glossary, and ownership; pair them with a graph/semantic layer for entity relationships.
4. **Is versioning/bitemporality central?** Evaluate TerminusDB or graph stores with temporal modeling, and test point-in-time queries; do not assume every graph product preserves history.
5. **What query skills exist?** SPARQL, Cypher, TypeQL, SQL, and GraphQL have different learning curves. A product the team cannot operate becomes shelfware.

### Build-versus-buy operating cost model

A practical first-year comparison includes:

| Cost category | Managed platform | Composable open-source stack |
|---|---|---|
| Licensing/subscription | Subscription/SKU and usage fees | Often low license cost, but commercial editions/features may be needed |
| Connector development | Vendor connectors, limited to supported systems | Build/maintain per source unless a connector framework is adopted |
| Identity/policy integration | Integrated with cloud IdP (check gaps) | Design and operate across IdP, graph, catalog, semantic layer, and API |
| Security patching/upgrades | Vendor-managed (verify cadence) | Your on-call and change management |
| High availability/backup | Included/managed with SLA tiers | Configure, test, and monitor yourself |
| Governance/stewardship | Product workflow may help | Build review process/UI or adopt catalog features |
| Evaluation | Product demo/own tests | Own golden set and regression harness |
| Specialist skills | Product-specific administrators | Broad platform/data/ontology/DevOps skills |

The total is often closer than license price suggests. That does not make composable stacks worse; it makes the staffing and ownership decision explicit.

### Newcomer first-week path

Day 1: run the local Northstar labs and inspect the JSON/Turtle fixtures. Day 2: load `ontology/northstar.ttl` into Jena/RDF4J or a graph tool if available and run a SPARQL/Cypher query. Day 3: stand up one catalog component (or evaluate hosted demo) and ingest metadata for synthetic tables. Day 4: wrap one query as an API/MCP tool and test permission filtering in code. Day 5: write a build-versus-buy page comparing one managed platform against this stack for a defined Northstar workload.

## Advantages and disadvantages

| Advantages | Disadvantages and trade-offs |
|---|---|
| Standards-based portability (RDF/OWL/SHACL/SPARQL) | Integration and operations are yours; higher engineering headcount |
| Self-hosting/on-prem/data-control options | Connector breadth and enterprise features may lag vendors |
| Lower license cost and vendor independence | Security patching, HA, upgrades, and support are not free |
| Flexible, best-of-breed architecture | Multiple identity and policy models to reconcile |
| Strong ecosystem for learning and experimentation | Risk of "platform sprawl" and unclear ownership |

**Best at:** engineering-led organizations with portability, self-hosting, or standards requirements, or teams building a small proof of concept. **Poor fit:** organizations without platform engineering capacity or needing rapid managed enterprise-wide adoption.

## Limitations and risks

- **Hidden cost:** connectors, identity, policy, evaluation, and operations usually exceed license savings.
- **Fragmentation:** separate catalogs, graph stores, and semantic layers may duplicate definitions.
- **Identity mapping:** open-source tools rarely solve cross-system canonical identity.
- **Security:** patching cadence, vulnerability management, and secret handling are your responsibility.
- **Standards do not equal semantics:** RDF/OWL do not make bad definitions correct; SHACL validates shapes, not truth.
- **Action safety:** composable components do not provide a ready-made approval/audit workflow.

## Interoperability

- **Export:** RDF (Turtle/N-Triples/JSON-LD), CSV/JSON, SQL, OpenAPI, MCP schemas — generally the strongest portability in this volume.
- **Standards:** RDF/OWL/SKOS/SPARQL/SHACL/PROV-O/JSON-LD/OpenAPI/MCP.
- **Portability test:** use the `portability` lab in the companion example: export Northstar entities/links to JSON/RDF-like output, re-import, and compare counts/properties; record lost platform-specific fields such as approval state or UI metadata.

![Figure 16.2 — Portability export and round-trip test](diagrams/v3-portability-export-test.svg)

*Figure 16.2. Export, map, import, and compare a governed context model; document lost semantics instead of claiming seamless portability. Source: `shared/diagrams/v3-portability-export-test.dot`.*

## When to choose it

**Best fit:** organizations needing self-hosting, standards portability, or custom pipelines, with strong platform engineering and clear ownership.

**Poor fit:** teams needing fast business-user adoption, broad managed connectors, and low operations overhead.

**Procurement/build questions:** Which component owns each capability? Who operates it? What is the upgrade and security plan? What identity/policy model unifies them? What evaluation proves correctness? What is the exit path if a component is abandoned?

**Acceptance checklist:** build a minimal stack on Northstar data; pass validation; run permission test; export/import; measure setup and operational effort; document missing capabilities.

## Practical verification and review

Run the companion example's tests and inspect the portability output. Then compare two integration options for the same query: a custom API and an MCP wrapper. Verify both return identical facts and evidence, and that adding a new source requires touching one connector interface rather than ad hoc agent prompts.

## Common mistakes and trade-offs

- **Choosing components before requirements.** Start from questions, permissions, and actions.
- **Underestimating identity resolution.** This is usually the hardest part and rarely provided by a store.
- **Treating validation as correctness.** SHACL passes do not prove business truth.
- **Ignoring operational ownership.** Assign runbooks and on-call before production.
- **Duplicating definitions across components.** Declare a single authority per definition.

## Exercises with expected outcomes

1. Map the Northstar ontology to RDF classes/properties and SHACL shapes. **Expected:** core entities, identifiers, and at least one constraint are represented; application-only rules are identified.
2. Run the portability lab and compare exported JSON to source fixtures. **Expected:** entities and links survive; non-portable metadata is listed.
3. Write a one-page build-versus-buy assessment for Northstar. **Expected:** compares managed platform time-to-value with composable stack control and staffing.

## Summary

Open-source and composable alternatives provide standards-based portability, self-hosting, and customization through components such as RDF/OWL engines, graph stores, metadata catalogs, semantic layers, and MCP adapters. They shift integration, identity, governance, and operations onto the enterprise. They are an excellent learning path and a valid production choice when platform engineering capacity and ownership are real.

## References

- **[OSS-APACHE-JENA]** Apache Software Foundation, *Apache Jena documentation*, https://jena.apache.org/.
- **[OSS-RDF4J]** Eclipse Foundation, *Eclipse RDF4J documentation*, https://rdf4j.org/.
- **[OSS-GRAPHDB]** Ontotext, *GraphDB documentation*, https://graphdb.ontotext.com/.
- **[OSS-STARDOG]** Stardog, *Stardog documentation*, https://docs.stardog.com/.
- **[OSS-OPENMETADATA]** OpenMetadata, *Documentation*, https://docs.open-metadata.org/.
- **[OSS-DATAHUB]** DataHub, *Documentation*, https://docs.datahub.com/.
- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, https://www.w3.org/TR/rdf11-concepts/.
- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview*, https://www.w3.org/TR/owl2-overview/.
- **[STD-SHACL]** W3C, *Shapes Constraint Language (SHACL)*, https://www.w3.org/TR/shacl/.
- **[STD-SPARQL]** W3C, *SPARQL 1.1 Query Language*, https://www.w3.org/TR/sparql11-query/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md`.


# Chapter 17. Ingestion, Connectors, and Evidence Preservation {#chapter-17}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- compare batch, change data capture (CDC), event, and document ingestion patterns;
- preserve source identity, timestamps, lineage, and evidence coordinates;
- design incremental refresh and handle connector failure modes;
- evaluate a vendor connector's evidence fidelity before trusting an answer.

Prerequisites are Chapters 1–5 and basic data pipeline experience.

## Why ingestion is part of context quality

An agent's answer can only be as trustworthy as the evidence behind it. If ingestion drops source IDs, overwrites history, or loses permissions, downstream ontology and retrieval cannot recover that trust. Ingestion is not merely "loading data"; it is the first governance boundary of the context system.

![Figure 17.1 — Ingestion and evidence preservation flow](diagrams/v3-ingestion-evidence.svg)

*Figure 17.1. Source systems pass through acquisition, evidence capture, normalization, semantic/graph mapping, and evaluation while preserving lineage and identity. Source: `shared/diagrams/v3-ingestion-evidence.dot`.*

## Ingestion patterns

| Pattern | How it works | Strengths | Risks |
|---|---|---|---|
| Batch extract | Periodic snapshot/export | Simple, reproducible, easy backfill | Stale between runs; bulky; snapshot semantics must be clear |
| Incremental extract | Watermark, modified timestamp, or key range | Lower cost/latency than full batch | Missed updates, clock skew, deletes not captured |
| Change data capture | Log-based capture of inserts/updates/deletes | Near-real-time, preserves changes | Operational complexity, schema evolution, ordering |
| Event/stream | Publish/subscribe business events | Low latency, decoupled | At-least-once duplicates, ordering, replay, schema registry |
| Document ingestion | Crawl repositories, parse files, preserve offsets | Captures unstructured knowledge | Parsing loss, version drift, permissions, table structure |
| API polling | Read SaaS endpoints | Broad availability | Rate limits, pagination, inconsistent incremental semantics |

A practical enterprise design often combines them: warehouse snapshots for analytics, CDC for operational entities, document crawling for policies, and events for actions.

## Evidence preservation

For every ingested item, preserve enough to answer:

- **Which source?** system, account/tenant, dataset, object/table/document path, and connector version.
- **Which version?** source revision, snapshot ID, event offset, file hash, or update timestamp.
- **Which coordinates?** row key, page/section, character offsets, sentence IDs, or table cell coordinates.
- **When observed?** source event time, ingestion time, and validity interval when applicable.
- **Who can see it?** source ACLs or policy tags, mapped to the retrieval identity model.
- **How derived?** transformation/pipeline version and mapping rules, linked as provenance.

In standards terms, provenance can be represented with PROV-O concepts such as entities, activities, agents, and derivations [STD-PROV-O]. Even if a vendor uses proprietary structures, the same fields should be required in contracts.

For document evidence, preserve original bytes or an immutable snapshot plus parser version. If a chunk is regenerated with a new parser, earlier answers should still point to the evidence version they used.

## Source identity and timestamps

Two identity classes matter:

1. **Record identity:** the source's primary key or natural key. Do not lose it when mapping to canonical IDs.
2. **Context identity:** the canonical entity ID used by ontology/graph/agents. It must be traceable back to one or more source records.

Timestamps deserve explicit semantics:

- `event_time` when the business event occurred;
- `source_updated_at` when the source system recorded it;
- `ingested_at` when the pipeline saw it;
- `valid_from`/`valid_to` for business validity;
- `as_of` when a query or agent answer was produced.

A common bug is using ingestion time as business time, causing wrong historical answers. Document which timestamp filters apply to which metrics and relationships.

## Incremental refresh and schema drift

Incremental refresh must handle:

- **Inserts/updates/deletes:** soft deletes or tombstones so removed entities do not persist in agent answers.
- **Late-arriving data:** watermark strategies and reprocessing windows.
- **Schema evolution:** added/removed/renamed columns, changed data types, new enumerations.
- **Mapping changes:** ontology or semantic model versions that require re-projection and backfill.
- **Idempotency:** reruns produce the same canonical state without duplicates.

Schema discovery tools can suggest mappings, but every automated suggestion should be reviewed if it changes definitions, joins, security classifications, or canonical identity.

## Connector failure modes

A connector can fail silently in ways that look like normal answers:

- partial extraction after an API error leaves a truncated dataset;
- permission scope is too broad, indexing records the caller should not see;
- pagination bug skips records;
- time zone conversion shifts day boundaries and metric results;
- duplicate events create multiple edges or count inflation;
- document parser drops tables or footnotes;
- expired credentials stop refresh while the UI still serves cached data.

Operational controls include freshness indicators, row-count/anomaly checks, failed-run alerts, dead-letter queues, idempotent keys, backfill tooling, and replay tests. An agent should be able to disclose when context is stale or incomplete.

## Worked use case

Northstar ingests invoices from a warehouse snapshot, support tickets from a SaaS API, account master data from an ERP extract, and policy documents from a wiki. Invoices keep `invoice_id`, `source_snapshot_id`, and `event_time`; tickets keep `ticket_id`, `updated_at`, and URL; policy documents keep file path, commit/version, and character offsets. When the ERP account extract changes a parent organization relationship, the pipeline records the mapping version and reprojects affected graph edges. A stale wiki snapshot is flagged so the agent says the policy evidence predates the last change.

**Newbie lesson:** the answer is only as fresh and traceable as the ingestion contract. Start with small sources and prove evidence preservation before scaling connectors.

## Practical verification and review

Build a source-change test:

1. Ingest a small synthetic source and answer one question with evidence.
2. Update a record (amount changes) and a document (policy wording changes).
3. Re-run incremental ingestion and query again.
4. Verify: new evidence version appears, old answers are not silently overwritten if history is required, deletes remove from active retrieval, and freshness metadata updates.
5. Simulate a failed connector run and confirm the system surfaces staleness rather than serving silently stale data.

Expected outcome: evidence references and timestamps change correctly, and failure is visible.

## Common mistakes and trade-offs

- **Ignoring deletes.** Deleted or merged records continue to influence answers.
- **Using only ingestion time.** Business-time questions get wrong results.
- **Storing derived summaries without source pointers.** Review becomes impossible.
- **Assuming connectors capture permissions.** Test ACL and field-level mapping explicitly.
- **Over-coupling parsers and ontology versions.** Version them independently so re-projections are possible.
- **No backfill plan.** Historical reprocessing is needed after definition changes.

## Exercises with expected outcomes

1. Define an evidence contract for one Northstar source with six mandatory fields. **Expected:** includes source system, source key, version/snapshot, observation time, coordinates, and ACL/policy reference.
2. Simulate a CDC update and a delete. **Expected:** update creates a new version/timestamp; delete removes or tombstones the active entity.
3. Compare a batch snapshot and an event stream for invoice updates. **Expected:** list staleness, duplicate handling, ordering, and backfill trade-offs.

## Summary

Ingestion is a first-class context governance boundary. Batch, CDC, event, API, and document ingestion have different freshness and failure characteristics. Evidence preservation requires source identity, version, coordinates, timestamps, permissions, and lineage. Incremental refresh, schema drift, deletes, and stale-cache behavior must be tested before agents rely on the pipeline.

## References

- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/README.md` and synthetic source fixtures.
- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, https://www.w3.org/TR/rdf11-concepts/.


# Chapter 18. Entity Resolution and the Identity Problem {#chapter-18}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain why entity resolution is a core context problem rather than a data-cleaning detail;
- compare deterministic matching, fuzzy matching, and probabilistic/ML-assisted resolution;
- design canonical IDs, aliases, survivorship rules, confidence scores, and human review;
- describe cross-system identity maps and their role in permission-safe retrieval.

Prerequisites are Chapters 1–5 and basic database concepts. No machine-learning background is required.

## Why identity makes or breaks context

Almost every enterprise answer depends on knowing whether two records refer to the same thing. If CRM Account `C-1042` and ERP Customer `000991` are the same company, revenue and support tickets must join correctly. If two people share a name or two products share a model number, merging them corrupts history, permissions, and decisions.

Entity resolution (ER), also called identity resolution or deduplication, is the process of deciding when records refer to the same real-world entity and assigning a shared canonical identity while preserving source IDs and evidence.

![Figure 18.1 — Entity resolution and canonical identity flow](diagrams/v3-entity-resolution.svg)

*Figure 18.1. Source records are normalized, matched, clustered, scored, optionally reviewed, and linked to a canonical entity ID with provenance. Source: `shared/diagrams/v3-entity-resolution.dot`.*

## Core concepts

| Concept | Newbie explanation |
|---|---|
| Source record | A row/document/object in one system with its own key |
| Identifier | A value used to match, such as tax ID, email, SKU, or account number |
| Candidate pair/block | Records that might refer to the same entity |
| Match decision | same, different, or uncertain/possible |
| Cluster / golden record | A set of source records belonging to one entity |
| Canonical entity ID | Stable internal ID shared across systems |
| Alias/crosswalk | Map from source key to canonical ID and back |
| Survivorship | Rules choosing which source value to display when records differ |
| Confidence | Score or label indicating certainty of a match |
| Human review | Steward adjudication of uncertain or high-impact matches |

Main verbs: normalize, block, match, cluster, review, merge/split, assign canonical ID, and propagate. Provenance must record which records, method/version, score, reviewer, and date supported each canonical mapping.

## Matching approaches

### Deterministic matching

Rules on exact identifiers: tax ID, CRM/ERP cross-reference, email plus domain, SKU, account number. Deterministic rules are explainable and often high precision when identifiers are governed. They fail when identifiers are missing, formatted differently, or reused.

### Fuzzy and normalization rules

Normalize names, addresses, punctuation, legal suffixes, and transliterations; use edit distance, token similarity, phonetic codes, or address parsing. Fuzzy matching increases recall but creates false positives, especially for common names or similar product names. Thresholds should be reviewed by domain.

### Probabilistic and ML-assisted matching

Train or configure models over pairs of records using features such as name similarity, address, shared identifiers, co-occurrence, and graph structure. These methods can improve recall at scale but require evaluation, drift monitoring, and explainability. High-risk merges (customer master, permissions, legal entities) should still require human review.

### Graph-based evidence

Use existing relationships as signals: same invoice, same support ticket domain, same shipment address. Graph evidence can raise confidence but can also propagate errors if an earlier merge was wrong. Track resolution versions so downstream graph projections can be rebuilt.

## Canonical IDs and crosswalk design

A practical crosswalk contains:

- `canonical_id` (stable internal identifier);
- `source_system`, `source_key`, and optional `source_version`;
- match method/rule/model version and score;
- status (`active`, `proposed`, `rejected`, `merged`, `split`);
- reviewer and reviewed_at when applicable;
- validity window for temporal membership.

Never overwrite the source key with the canonical ID. Keep both so evidence can be traced back to the originating system. On merge, preserve the retired canonical ID as an alias so old references resolve safely; on split, record how links are redistributed.

## Survivorship and conflicting attributes

Matching answers "who is the same"; survivorship answers "which value do we show?" For Northstar, Finance may be authoritative for billing address while Sales is authoritative for account owner. Rules should be explicit per attribute and per use case:

- source priority by domain;
- most recent verified value;
- majority vote across sources;
- manual override with expiry;
- display all values with source and freshness rather than forcing one.

Survivorship affects metrics and permissions; it should be versioned and tested.

## Permissions and identity

Entity resolution intersects security. Merging records can inadvertently expose one domain's restricted attributes to another domain's users. Keep attribute-level permissions tied to source records, and filter after identity resolution. Also avoid leaking the existence of restricted entities through merge suggestions or counts.

For agents, retrieval must use the caller's identity, map it to authorized source records, and then resolve to canonical entities. Do not run resolution with an administrator service account and return all merged attributes.

## Worked use case

Northstar has three customer sources: CRM (Sales-owned), ERP (Finance-owned), and support portal (Support-owned). CRM `C-1042` and ERP `000991` share tax ID and normalized legal name, so deterministic matching assigns a canonical ID `ENT-500`. A support record `S-77` matches by email domain and invoice reference but has low confidence; it enters a review queue. Sales can see CRM account owner; Finance can see credit limit; Support cannot see credit limit even for the same canonical entity. A future merge of `ENT-500` with another entity keeps aliases and records reviewer approval.

**Newbie lesson:** canonical identity is maintained data with provenance, not a one-time deduplication script.

## Practical verification and review

Run the companion identity lab and then test four cases on your own data:

1. **Exact match:** same tax ID / canonical key maps correctly.
2. **Fuzzy candidate:** near-match enters review rather than auto-merging.
3. **Merge/split:** merged ID preserves alias; split restores distinct links.
4. **Permission boundary:** two callers retrieve different attributes of the same entity without leakage.

Expected outcome: a written match decision, score, and reviewer trail for every non-deterministic merge; no silent overwrite of source keys.

## Common mistakes and trade-offs

- **Auto-merging on name alone.** False merges corrupt permissions and history.
- **No alias history.** Old links break after merges.
- **Ignoring evaluation.** Track precision/recall and false-merge cost; different domains tolerate different error rates.
- **Centralizing survivorship without domain ownership.** Finance and Sales may disagree; make authority explicit.
- **Merging before permission filtering.** Use least-privilege data handling in review tools.
- **Never reopening matches.** Entities change; support periodic review and split.

## Exercises with expected outcomes

1. Design a crosswalk record schema for Northstar and include match method, score, status, reviewer, and validity. **Expected:** supports deterministic and reviewed fuzzy matches and preserves source keys.
2. Given three customer records, decide which merge deterministically, which need review, and which are distinct. **Expected:** decisions cite identifiers or ambiguity, with confidence rationale.
3. Test a restricted attribute through a canonical entity lookup. **Expected:** unauthorized caller cannot see protected field or infer it from merge metadata.

## Summary

Entity resolution assigns canonical identity across heterogeneous sources while preserving source records, evidence, and review history. Deterministic, fuzzy, probabilistic, and graph-based methods have different precision/recall and governance profiles. Canonical IDs, aliases, survivorship, and permissions must be designed together. For newcomers, the essential idea is simple: decide carefully when two records are the same, write down why, and never lose the source identity.

## References

- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/` identity fixtures and tests.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[STD-SKOS]** W3C, *SKOS Simple Knowledge Organization System Reference*, https://www.w3.org/TR/skos-reference/.
- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview*, https://www.w3.org/TR/owl2-overview/.


# Chapter 19. Modeling Semantics and Ontologies {#chapter-19}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- define core modeling constructs: concepts, types, properties, relationships, cardinality, constraints, and rules;
- compare RDF/OWL, property graphs, SQL semantic models, and catalog glossaries;
- translate a small business scenario between representations without claiming lossless equivalence;
- apply a modeling workflow that stays reviewable and testable.

Prerequisites are Chapter 2 and basic data modeling. Formal logic background is not required; Volume I covers RDF/OWL tutorials in depth.

## Why modeling still matters in the product era

Every context product has a model, even if it calls it fields, pages, objects, semantic models, or context sets. The model determines what questions can be answered, what constraints are enforceable, and how portable the knowledge is. Modeling is the deliberate part of semantic engineering; vendor UI conventions are not a substitute.

## Core constructs

| Construct | Meaning | Example (Northstar) |
|---|---|---|
| Concept / class / entity type | Category of things | `Account`, `Invoice`, `Contract` |
| Instance / individual | One thing of that type | Account `ENT-500` |
| Property / attribute | Data field or relation | `account_id`, `region`, `is_active` |
| Relationship / link | Typed connection between types | `Invoice billed_to Account` |
| Cardinality | How many links are allowed | An invoice has exactly one billing account |
| Constraint | Invariant on data | Amount must be non-negative; contract end after start |
| Rule | Conditional inference or business rule | Enterprise account requires a contract |
| Taxonomy | Hierarchy of concepts | Product categories, risk levels |
| Vocabulary | Controlled terms and synonyms | Region codes, status labels |
| Identifier | Key or unique name | Tax ID, account number, canonical ID |
| Action | Governed state transition | `IssueGoodwillCredit` |
| Policy | Who may do what under which condition | Support may propose credit up to USD 250 |

Separate **schema/model** (types and rules) from **instance data** (specific accounts/invoices). Many products blur this; good modeling keeps them testable.

## Representation choices

### RDF/OWL and SKOS

RDF represents triples (subject–predicate–object); RDFS/OWL add classes, properties, domains/ranges, hierarchies, and logical constructs; SKOS models taxonomies and controlled vocabularies; SHACL validates shapes [STD-RDF] [STD-RDFS] [STD-OWL2] [STD-SKOS] [STD-SHACL]. Strengths: open standards, graph data, reasoning, expressiveness, vocabulary reuse. Costs: learning curve, tooling, and performance for some workloads; reasoning must be deliberate.

### Property graphs

Nodes and typed, directed, property-bearing edges queried with Cypher/GQL-style languages. Strengths: intuitive traversal, flexible attributes, strong database performance. Costs: fewer standard logical semantics; constraints often database-specific; formal ontology reuse limited.

### SQL semantic models

Entities, dimensions, measures/metrics, join rules expressed in SQL/dbt or platform semantic layers. Strengths: high familiarity, governed analytics, Query compilation and testing. Costs: focused on tabular analytical grain; entity relationships beyond analytics, constraints, and actions are not natural.

### Catalog glossaries and typed pages

Business definitions and structured pages attached to assets. Strengths: accessible to stewards, integration with data governance. Costs: not necessarily formal logic; validation and machine reasoning depend on product.

### Mapping between representations

Map explicitly and document losses. For example, an OWL class `Invoice` with property `billedTo` mapping to a property graph `(:Invoice)-[:BILLED_TO]->(:Account)` must decide how cardinality, inverse properties, datatypes, and reasoning are handled. Similarly, a dbt metric cannot express arbitrary multi-hop existence constraints.

## A modeling workflow for newcomers

1. **Collect competency questions.** Write 5–15 questions the model must answer, including one permission-sensitive and one relationship/path question.
2. **Identify terms and definitions.** Use domain interviews and source schemas; record synonyms and conflicting definitions.
3. **Choose types and identifiers.** Model only what the questions require; decide canonical IDs separately from source keys.
4. **Define relationships and cardinality.** Specify direction, multiplicity, and temporal validity.
5. **Add constraints and rules.** Start with structural constraints (required fields, allowed values, uniqueness) before complex inference.
6. **Map to sources and metrics.** Bind properties to tables/documents; map metrics to the semantic layer; record evidence.
7. **Validate with data and questions.** Run SHACL or platform validation, query tests, and negative tests.
8. **Version and review.** Publish with owner, version, change rationale, and rollback plan.

## The definition conflict example

Finance defines **active customer** as any customer with a posted invoice in the last 90 days. Sales defines it as any customer with an open opportunity or order in the last 180 days. A naive model creates one property `is_active` and loses the conflict. A better model:

- defines an observable property or rule for `has_recent_posted_invoice` (90 days) and `has_recent_sales_activity` (180 days);
- establishes a governed `AccountingActiveCustomer` and `SalesActiveCustomer` concept with owners and definitions;
- defines an enterprise default `ActiveCustomer` only after a policy decision, or keeps scope explicit in queries and agent answers;
- requires any agent answer to state which definition was used.

This illustrates why modeling is partly a governance decision: some concepts cannot be resolved by more semantics alone.

## Worked use case

For Northstar's order-to-cash flow, model `Account`, `Invoice`, `Payment`, `SupportTicket`, and relationships `billed_to`, `paid_by`, `concerns`. Add constraints: invoice amount ≥ 0, invoice references one account, payment references one invoice. Define metric `overdue_balance` in the semantic layer and link it to ontology concepts. An agent question about overdue accounts with open tickets traverses relationships; a metric question uses the semantic layer; an answer explains which layer produced each fact.

## Practical verification and review

Use the modeling checklist on the Northstar ontology fixture:

- every type has a definition and owner;
- every relationship has direction and cardinality checked by a test;
- every metric has a formula, grain, and source;
- every constraint has a positive and negative fixture;
- conflicting definitions are either resolved with rationale or kept explicitly scoped;
- every model has a version and change note.

Expected outcome: a reviewer can point from a question to the model element and to the evidence/definition that justifies it.

## Common mistakes and trade-offs

- **Modeling for completeness instead of questions.** Large unused ontologies decay.
- **Conflating identifiers with types.** An account ID is data, not a class.
- **Encoding policy only in prompts.** Constraints and permissions belong in models/tools.
- **Overusing reasoning.** Inference can surprise users; document and test it.
- **Assuming OWL constraints behave like database validations.** Use SHACL or application validation where appropriate.
- **Ignoring temporal semantics.** Relationships and attributes may be valid only for a period.

## Exercises with expected outcomes

1. Write five competency questions for Northstar and select one type/relationship/constraint needed for each. **Expected:** traceable mapping from question to model element.
2. Model the active-customer conflict with two scoped concepts and an optional default. **Expected:** queries/answers can state which definition they used.
3. Map one metric from the semantic layer to ontology concepts and explain why the metric is not itself an ontology class. **Expected:** distinguishes analytical calculation from entity semantics.

## Summary

Modeling semantics defines types, properties, relationships, constraints, and rules; different representations — RDF/OWL, property graphs, SQL semantic models, and catalog glossaries — trade expressiveness, standards, familiarity, and operational fit. A question-driven, source-bound, versioned workflow keeps models useful. The active-customer conflict shows that modeling must connect to ownership and governance, not just syntax.

## References

- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, https://www.w3.org/TR/rdf11-concepts/.
- **[STD-RDFS]** W3C, *RDF Schema 1.1*, https://www.w3.org/TR/rdf-schema/.
- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview*, https://www.w3.org/TR/owl2-overview/.
- **[STD-SKOS]** W3C, *SKOS Simple Knowledge Organization System Reference*, https://www.w3.org/TR/skos-reference/.
- **[STD-SHACL]** W3C, *Shapes Constraint Language (SHACL)*, https://www.w3.org/TR/shacl/.
- **[STD-SPARQL]** W3C, *SPARQL 1.1 Query Language*, https://www.w3.org/TR/sparql11-query/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/ontology/` and README.


# Chapter 20. Governance, Security, and Semantic Operations {#chapter-20}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- describe domain ownership, stewardship, approval, and versioning workflows for context;
- explain access control across catalogs, semantic models, graphs, and agents;
- design conflict handling, drift detection, and rollback for semantic changes;
- evaluate a vendor's governance boundary using concrete tests.

Prerequisites are Chapters 1–5 and Chapters 17–19. No formal governance certification is assumed.

## Why SemOps exists

Models, metrics, mappings, and policies change continuously. Without deliberate operations (semantic operations or "SemOps"), context drifts from the systems it describes, conflicts accumulate, and stale definitions continue to answer questions. SemOps is the set of people, workflows, and controls that keep meaning correct and traceable over time.

## Governance roles and responsibilities

| Role | Responsibility | Typical decisions |
|---|---|---|
| Domain owner | Accountable for definitions and access in a business domain | Approves concept scope, stewards, and policy |
| Data/product steward | Curates definitions, mappings, quality rules | Reviews changes, resolves conflicts, monitors drift |
| Platform/context engineer | Operates ingestion, graph, retrieval, and tools | Implements pipelines, security, performance, evaluation |
| Identity/security team | Defines access policies and auditing | Approves scopes, row/field security, secrets |
| AI/agent owner | Configures agent tools, prompts, approvals | Limits tool scope, monitors usage and answers |
| Auditor/reviewer | Verifies compliance and incident handling | Reviews access and action logs, post-incident reports |

Small teams can combine roles, but accountability should be explicit per domain and per definition.

## The context change lifecycle

![Figure 20.1 — Context change approval workflow](diagrams/v3-context-change-approval.svg)

*Figure 20.1. Discover → propose → review → approve → publish → consume → monitor → deprecate/rollback with evidence and audit at every transition. Source: `shared/diagrams/v3-context-change-approval.dot`.*

1. **Discover/propose:** a steward, engineer, or extraction process proposes a new definition, relationship, metric, or mapping with evidence and rationale.
2. **Validate automatically:** schema checks, constraint validation, metric tests, impact analysis on dependent queries/agents.
3. **Review:** domain owner/steward checks semantics, evidence, permission implications, and conflicts.
4. **Approve/publish:** versioned publication with effective date; old version retained for history.
5. **Consume:** semantic layer, graph, catalog, and agents use the published version under policy.
6. **Monitor:** track query failures, unsupported answers, user feedback, drift alerts, and permission incidents.
7. **Deprecate/rollback:** retire or revert with notice when wrong or superseded.

Vendor products may implement only part of this lifecycle (for example, draft/publish for pages). Identify gaps and fill them with process or external version control.

## Access control patterns

Context systems combine several access mechanisms:

- **Identity and authentication:** SSO, OIDC/SAML, service identities, delegated access.
- **Role-based access (RBAC):** user roles mapped to permissions.
- **Attribute/row-level security:** filters based on user attributes (region, team).
- **Object/column-level security:** protect sensitive properties or graph nodes/edges.
- **Graph and path security:** prevent inference of restricted facts through relationships or counts.
- **Tool-level scopes:** agent clients receive least-privilege tool credentials; write tools separated from read tools.
- **Audit:** who queried/retrieved/acted, with what identity, context version, and result.

Policy propagation is a frequent weakness: a grant change in the source or platform must invalidate caches and retrieval indexes. Test revocation, not just initial access.

## Semantic conflict handling

Conflicts should be modeled and resolved, not hidden:

- **Scope conflicts:** Finance vs Sales active-customer definitions; keep separate scoped concepts or agree an enterprise default and document the decision.
- **Mapping conflicts:** two sources claim different parent organizations; use survivorship and provenance.
- **Temporal conflicts:** old policy vs new effective date; enforce validity filters and show as-of dates.
- **Permission conflicts:** user has access via one source but not another; apply the intersection or domain-specific policy explicitly.
- **Model overlaps:** two ontologies define similar classes; map with `sameAs`/equivalence only after review (and beware OWL `sameAs` semantics).

Record a conflict register with owner, decision, rationale, effective date, and affected queries.

## Drift detection and rollback

Drift occurs when source schemas, data distributions, definitions, or product behavior change without updating context. Controls include:

- schema-change alerts and contract tests against source tables;
- freshness monitoring and failed-run alerts;
- metric value anomaly detection versus baseline;
- constraint validation failure reports;
- golden-question regression tests;
- version pins for ontology, semantic models, prompts, and agent config;
- rollback to prior published version with downstream re-indexing.

Rollback must be tested. An ontology version revert without reprojecting the graph or semantic layer may leave mixed versions.

## Security testing for context

A minimum security test suite:

1. **Positive access:** authorized user retrieves permitted object and evidence.
2. **Negative access:** unauthorized user gets no content in answer, citations, tool trace, or error message.
3. **Field/row filter:** restricted fields filtered in structured query and retrieval snippets.
4. **Revocation:** after access removal, caches and retrieval stop serving old content within SLA.
5. **Path inference:** an agent cannot infer a restricted relationship through counts or graph paths.
6. **Tool least privilege:** agent credentials cannot access admin or write operations not required.
7. **Prompt-injection resistance:** retrieved content cannot cause an agent to bypass tool policy or exfiltrate secrets.

## Worked use case

Northstar's Sales team wants to publish a new definition of "enterprise account" in the catalog/page and use it in an agent. The proposal includes definition, source tables, and three impacted questions. Automated tests check the metric query and constraints; Finance reviewer flags that the definition overlaps with an active-customer rule; the domain owner resolves scope. After publish, an unauthorized Support role test shows no leakage. Two weeks later, a source schema change breaks the query; the freshness alert triggers rollback/update of the mapping and a new version.

**Newbie lesson:** governance is continuous operations, not a one-time ontology workshop.

## Practical verification and review

Audit one production or sandbox context change from proposal to consumption. For each step, record artifact, reviewer, date, tests run, and version. Then try a rollback and a permission revocation. If either cannot be demonstrated, mark it as a blocking risk for production use.

## Common mistakes and trade-offs

- **Governance as paperwork.** Workflows should be automated with tests and impact analysis.
- **Single global owner.** Domain stewardship scales better than one central bottleneck.
- **Permission inherited from admin demos.** Test least privilege with real users.
- **No version pin for agent prompts/tools.** Answers can change without context change.
- **Hidden conflicts.** Keeping both definitions explicit is better than merging silently.
- **Untested rollback.** Assume rollback will be needed on a weekend.

## Exercises with expected outcomes

1. Write a SemOps runbook for changing a metric definition, including tests, approval, communication, and rollback. **Expected:** covers dependent dashboards/agents, versioning, and verification.
2. Test a restricted relationship query with two roles. **Expected:** unauthorized caller gets no content or inferable path.
3. Simulate a source schema rename and show how drift is detected. **Expected:** alert/validation failure and documented remediation.

## Summary

SemOps governs the lifecycle of context through ownership, proposal, validation, review, publication, monitoring, and rollback. Security requires identity-aware retrieval, policy propagation on revocation, object/field/path protection, and least-privilege agent tools. Conflicts must be explicit and recorded. Newcomers should see governance as a set of observable, testable controls rather than a committee name.

## References

- **[STD-SHACL]** W3C, *Shapes Constraint Language (SHACL)*, https://www.w3.org/TR/shacl/.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[PROD-DATABRICKS-ONTOLOGY]** Databricks, *official documentation*, https://docs.databricks.com/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/` governance and permission fixtures.


# Chapter 21. MCP, APIs, and Agent Integration Patterns {#chapter-21}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- explain how MCP tools, resources, and prompts expose context to agent clients;
- compare MCP, OpenAPI/REST, GraphQL, SQL, SPARQL, and Cypher interfaces;
- design context packaging, evidence, caching, freshness, and tool discovery for agents;
- run interoperability tests and explain why protocol compatibility is not semantic portability.

Prerequisites are Chapters 1–20, especially Chapter 4 and Chapter 20. Basic HTTP/API knowledge is sufficient.

## Why integration patterns matter

A context platform is only useful if agents and applications can call it safely. The interface determines:

- which operations an agent can perform (read-only queries, graph paths, document search, action tools);
- whether the caller's identity and policy reach the data;
- how evidence and freshness appear in the model's context;
- how tool discovery, errors, latency, and cost behave.

An agent integration is not just "expose a search endpoint." It is a contract involving schemas, authorization, evidence, limits, and evaluation.

![Figure 21.1 — MCP request and response with evidence](diagrams/v3-mcp-evidence-exchange.svg)

*Figure 21.1. An agent calls an MCP tool; the server applies identity and policy, executes a semantic/graph/document query, and returns content plus structured evidence and version metadata. Source: `shared/diagrams/v3-mcp-evidence-exchange.dot`.*

## Interface options

| Interface | Best for | Strengths | Risks/gaps |
|---|---|---|---|
| MCP tools/resources | Agent clients | Standardized tool discovery; structured content/resources | Semantics not standardized; auth and deployment vary by server |
| REST/OpenAPI | General services | Ubiquitous, inspectable schemas, auth tooling | Agent must understand API composition; LLM may misuse endpoints |
| GraphQL | Flexible graph APIs | Client-selected fields, typed schema | Complexity, query cost, permissions per field needed |
| SQL | Structured analytics | Powerful, familiar; semantic views reduce ambiguity | Raw SQL invites wrong joins; row/column policy depends on enforcement |
| SPARQL | RDF/KG | Standards-based, federated queries, reasoning | Query complexity, performance, result semantics vary |
| Cypher / graph query | Property graph | Natural multi-hop paths | Vendor dialect; path limits; exercise of permissions |
| MCP resources | Read-only context files/records | Simpler than tool calls for static resources | Freshness, access control, prompt injection content |
| CLI/SDK | Custom agents | Full control, reproducible scripts | Agent must not bypass authorization wrappers |

MCP standardizes how a client discovers and calls tools/resources/prompts [STD-MCP]. It does not define what "revenue" means, how to identify a customer, or how to propagate user authorization; those remain the server's and enterprise's responsibility.

## Identity-aware retrieval

![Figure 21.2 — Identity-aware retrieval sequence](diagrams/v3-identity-aware-retrieval.svg)

*Figure 21.2. The agent runtime forwards the user's identity (not a shared admin token); retrieval applies authorization before content reaches the model and records an audit event. Source: `shared/diagrams/v3-identity-aware-retrieval.dot`.*

The sequence must preserve:

1. **Delegated caller identity:** user or workload principal, tenant, roles, attributes.
2. **Authorization before retrieval:** enforce source object/row/column policies before ranking/citation; do not rely on the model to ignore forbidden text.
3. **Field/evidence filtering:** citations and graph paths must not leak restricted metadata (names, counts, link existence).
4. **Policy caching with revocation:** cache authorized context or retrieval results with policy-aware keys; invalidate on permission change.
5. **Audit event:** caller, tool, arguments (redacted as needed), context version, returned evidence IDs, latency, decision.

Common anti-patterns: a shared service account with broad access, policy filtering after the model has seen content, logging full restricted snippets, tool descriptions that encourage the agent to call raw database endpoints.

## Context packaging for agents

The model's context window is a scarce resource. Better packaging improves answer quality and reduces leakage and cost:

- return **facts with evidence IDs**, versions, timestamps, and scope;
- include the **definition used** (for example, Finance vs Sales active customer) and ask the agent to state it;
- separate **structured results** (metrics/entities) from **unstructured passages** and **graph paths**;
- mark **freshness** and **coverage**: "data as of X; policy version Y; two sources unavailable";
- include **confidence/status** (approved vs inferred) and never present proposed knowledge as approved;
- bound result size, path depth, and row counts; provide pagination/tool parameters;
- return machine-readable errors for policy denial, invalid query, stale context, and rate limit.

A `context envelope` is a useful contract: request metadata, answer facts, evidence references, freshness, policy decision, and provenance. Implement it consistently across tools so agents do not have to reason about vendor quirks.

## Tool design for newbies

Start with a small tool surface:

- `get_metric(metric_name, dimensions, filters, as_of)` for governed analytics;
- `find_entities(type, query, limit)` with permission filtering;
- `get_relationship_path(source_id, target_type, max_depth)` returning edges and provenance;
- `search_context(query, scope)` returning documents and evidence;
- `get_definition(term, scope)` returning approved definition/version.

Do not expose generic `execute_sql`, `write_anything`, or `get_all_data` to agents in a first pilot. Add domain-specific tools with validation and least privilege. Tool descriptions and schemas are part of the control plane: version them and test them.

## Worked use case

Northstar's agent connects to three MCP tools: `get_metric`, `get_customer_context`, and `search_policy`. A Finance Analyst asks about EMEA overdue balance. The runtime attaches the analyst identity; `get_metric` checks policy and calls the semantic layer returning value, definition, version, and evidence IDs. The analyst then asks why an account has a credit exception; `search_policy` returns the approved policy chunk with effective date. A Support Agent asks the same question; `search_policy` filters a restricted pricing attachment and returns a clear "not authorized" without revealing its existence.

**Newbie lesson:** MCP gives you a standard plug shape; the quality and safety come from the server's semantics, identity handling, and evidence design.

## Practical verification and review

Run a tool-interoperability test with at least two agent clients if feasible (for example, a local scripted MCP client and an IDE/chat client) and verify:

- tool discovery and input/output schemas are identical;
- same identity yields same evidence and policy decisions;
- unauthorized identity receives no content or metadata leakage;
- errors are explicit and actionable;
- timeouts/retries do not duplicate side effects (for read tools, check cost/latency);
- large results are bounded.

Evidence to record: client name/version, server version, tool list, sample requests/responses (redacted), policy decisions, date, and known incompatibilities. Protocol compatibility is demonstrated; **semantic portability is not** — another system may interpret "revenue" differently.

## Common mistakes and trade-offs

- **Treating MCP as a security boundary.** It is a protocol; auth/policy remain yours.
- **Exposing raw database SQL to agents.** High risk of wrong joins and inconsistent metrics.
- **Using a service account.** Leaks data across users.
- **Putting restricted content in prompts then instructing the model not to reveal it.** Not a control.
- **Unbounded tool outputs.** Context bloat, cost, and instruction conflicts.
- **No tool versioning.** Agent behavior changes silently.
- **No evidence in responses.** Answers cannot be verified.

## Exercises with expected outcomes

1. Write a tool schema for `get_metric` including inputs, outputs, evidence, freshness, and error types. **Expected:** schema supports definition selection, as-of date, and denial errors.
2. Draw the identity-aware retrieval sequence for a Support Agent refused a restricted policy. **Expected:** refusal occurs before content enters the model context and is audited.
3. Compare two agent clients against the same MCP server. **Expected:** identical tool schema and results; document any client-specific behavior.

## Summary

MCP and APIs expose context to agents, but integration design determines safety and usefulness. Standardized tools help discovery and interoperability; delegated identity, policy enforcement before retrieval, evidence/freshness envelopes, bounded outputs, and least-privilege tool surfaces make them enterprise-ready. Protocol compatibility does not guarantee shared meaning or portable governance.

## References

- **[STD-MCP]** Model Context Protocol specification, https://modelcontextprotocol.io/.
- **[STD-OPENAPI]** OpenAPI Specification, https://spec.openapis.org/oas/latest.html.
- **[PROD-DBT-MCP]** dbt Labs, *dbt MCP repository*, https://github.com/dbt-labs/dbt-mcp.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/agent/` context tools and local test client.


# Chapter 22. From Grounded Answers to Governed Actions {#chapter-22}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish read-only reasoning, proposals, approvals, and executed actions;
- design a risk-tiered action model with preconditions, authorization, idempotency, and audit;
- explain compensation or transaction patterns for side effects;
- evaluate whether a context product's action capability is safe enough for a pilot.

Prerequisites are Chapters 1–21 and basic API/transaction concepts.

## Why actions require a different discipline

A wrong answer can mislead a user; a wrong action can change a customer's balance, send a shipment, delete a record, or violate a contract. The same model that helped retrieve context must not be given unrestricted write tools. Governed actions combine domain ontology, policy, workflow, and transactional reliability.

![Figure 22.1 — Agent action authorization sequence](diagrams/v3-agent-action-authorization.svg)

*Figure 22.1. An agent proposes an action; the action service validates schema and preconditions, checks identity and risk policy, obtains approval when required, executes idempotently, and records audit. Source: `shared/diagrams/v3-agent-action-authorization.dot`.*

## A risk-tiered action model

| Tier | Examples | Typical controls |
|---|---|---|
| 0 — Read/analyze | Query metrics, search policy, explain graph path | Identity-aware retrieval, evidence, rate limits |
| 1 — Draft/propose | Draft a customer reply, propose a ticket update, recommend credit | No side effect; human reviews/commits |
| 2 — Low-risk automated write | Add a tag, create a draft record, log a note | Scoped permission, preconditions, idempotency, audit, easy undo |
| 3 — Business-impacting write | Issue credit, change account owner, update contract status | Explicit approval workflow, threshold by role, validation, audit, notification |
| 4 — High-risk/irreversible | Delete customer record, large payment, production change | Multi-party approval, break-glass policy, dry-run/simulation, strong audit |

Start pilots at Tier 1. Add Tier 2 only after identity, audit, and rollback are proven. Treat Tier 3/4 as workflow systems with AI assistance, not free-form agent actions.

## Action definition essentials

A well-designed action contract includes:

- **Name and semantic type:** `IssueGoodwillCredit` linked to an ontology action type.
- **Inputs/schema:** typed fields, required/optional, validation rules, currency/unit constraints.
- **Target object and preconditions:** object ID, current state requirements, optimistic concurrency/version check (e.g., invoice status still `OPEN`, no existing credit for the same request).
- **Authorization:** caller identity, role/attribute policy, object-level permission, separation of duties (proposer cannot approve above threshold).
- **Approval:** threshold, workflow, delegate, timeout/expiry, reason text, evidence link.
- **Side effects:** which external systems are called; ordering; whether partial failure can occur.
- **Idempotency:** unique request key/idempotency token so retries do not create duplicate credits.
- **Execution semantics:** synchronous or asynchronous status, outbox/transactional pattern, compensation if downstream fails.
- **Audit:** immutable event with actor, agent, tool/model version, request, approval, precondition snapshot, result, and timestamps.
- **Simulation/dry-run:** ability to evaluate action without side effects before execution.
- **Rate/size limits:** maximum amount, frequency, and scope to contain errors.

The action should be enforced by the server, not by prompt instructions. An LLM can propose invalid parameters; the action service must reject them.

## Human-in-the-loop design

Good HITL is not just "a human clicks approve." It requires:

- the reviewer sees the evidence, proposed action, parameters, and risk rationale;
- the reviewer can modify or reject with a reason;
- approval is bound to a specific request/context version (no replay of approval for different values);
- timeouts and escalation are defined;
- the reviewer's authority is verified at approval time, not only at proposal;
- there is an audit trail from proposal to execution.

For sensitive domains (finance, healthcare, employment), approvals and communications may require additional legal/policy review. The example in this book is synthetic and not domain advice.

## Failure handling and compensation

Actions touching multiple systems need explicit consistency design:

- **Synchronous atomic transactions** are rare across SaaS systems; do not assume them.
- **Outbox pattern:** write action intent and audit in a transaction, then process delivery asynchronously with retries.
- **Idempotency keys:** pass the same key to downstream APIs; store results.
- **Saga/compensation:** if step 2 fails after step 1 (e.g., credit created in billing but CRM note fails), record a compensating action or reconciliation task.
- **Unknown outcome:** if a timeout makes side-effect status uncertain, query/reconcile before retrying.
- **Poison requests:** quarantine repeatedly failing actions for human review.
- **Kill switch:** disable specific action types quickly if a defect is discovered.

## Worked use case

Northstar's `IssueGoodwillCredit` action:

1. **Proposal:** Support Agent sees a delayed shipment linked to invoice `INV-204`. It proposes a credit of USD 120 with reason "carrier delay 4 days" and evidence links.
2. **Validation:** action service checks amount ≥ 0, invoice is `OPEN`, credit less than remaining balance, reason present, no duplicate idempotency key.
3. **Policy:** Support Agent may propose up to USD 250; requires Finance Manager approval above USD 100. This proposal routes to a Finance Manager.
4. **Approval:** manager sees evidence, invoice state snapshot, and amount; approves. Approval records request version and context version.
5. **Execution:** action service re-checks invoice state version (optimistic lock), creates a credit in billing with idempotency key, then writes an audit event and updates the ontology object.
6. **Failure test:** billing API times out after accepting the request. Retry reuses the idempotency key; billing returns the same credit instead of creating a second. If integration still fails, a reconciliation task is created.
7. **Negative tests:** unauthorized user cannot propose; proposer cannot approve own high-risk request; stale invoice state rejects; exceeding balance rejects; duplicate request returns existing result.

**Newbie lesson:** most of the work is in validation, state checks, authorization, and reconciliation — not in the LLM prompt.

## Practical verification and review

A minimum action safety test matrix:

| Test | Expected result |
|---|---|
| Unauthorized proposer | Denied; no side effect; audit event |
| Proposer self-approval above threshold | Denied or routed to independent approver |
| Invalid parameter | Rejected with schema error before side effect |
| Stale object state | Rejected due to precondition/concurrency mismatch |
| Duplicate retry | Same result returned; single side effect |
| Partial downstream failure | Recorded as pending/failed; reconciliation or compensation path exists |
| Approval replay with changed amount | Rejected; approval bound to request version |
| Kill switch | New proposals blocked; status visible |

Expected outcome: every row is testable and produces audit evidence. If a product cannot demonstrate a row, document it as an implementation gap.

## Common mistakes and trade-offs

- **Giving the agent a general write API.** Actions should be specific and validated.
- **Relying on the model for preconditions.** Server-side enforcement is mandatory.
- **Approval bindings that do not pin parameters.** A changed amount could reuse approval.
- **No idempotency.** Retries create duplicate credits/orders.
- **Ignoring partial failure.** Cross-system writes fail in the middle.
- **Unbounded automation.** Thresholds and rate limits contain blast radius.
- **No kill switch or rollback plan.** Incidents become prolonged.

## Exercises with expected outcomes

1. Define `IssueGoodwillCredit` inputs, preconditions, policy thresholds, and audit fields. **Expected:** complete contract with idempotency and approval binding.
2. Write negative tests for unauthorized, stale state, duplicate retry, and self-approval. **Expected:** each test names expected status and audit event.
3. Simulate partial failure between billing and CRM. **Expected:** idempotent retry and reconciliation/compensation described.

## Summary

Governed actions extend context from answers to state changes. Use risk tiers, typed action definitions, server-side validation and authorization, approval bound to request versions, idempotency, reconciliation/compensation, and immutable audit. Products with operational ontology/action models are strong candidates, but the enterprise must still test negative cases and integrate with its own policy and workflow requirements.

## References

- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[PROD-PALANTIR-AIP]** Palantir, *AIP and Foundry action documentation*, https://www.palantir.com/docs/foundry/aip/overview/ and https://www.palantir.com/docs/foundry/ontology/overview/.
- **[PROD-PALANTIR-FOUNDRY]** Palantir, *Foundry Ontology documentation*, https://www.palantir.com/docs/foundry/ontology/overview/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/` action workflow and tests.


# Chapter 23. Evaluation, Observability, and Context Quality {#chapter-23}

## Learning objectives and prerequisites

After this chapter, you should be able to:

- define what to evaluate in a context system: semantic accuracy, retrieval, evidence, security, freshness, action safety, and cost;
- build a golden question set with expected evidence and permissions;
- design observability and incident analysis for context failures;
- evaluate a vendor or prototype with repeatable, honest evidence.

Prerequisites are Chapters 1–22 and basic testing/measurement concepts.

## Why context evaluation is multi-dimensional

A single "answer accuracy" score hides important failures. An answer can be correct by luck despite wrong evidence; a permission leak can occur only for one role; freshness can pass in a demo and fail in production. Evaluate dimensions separately so trade-offs are visible.

![Figure 23.1 — Context evaluation and feedback loop](diagrams/v3-evaluation-loop.svg)

*Figure 23.1. Golden questions, evidence and permission checks, production telemetry, and incident feedback drive continuous context improvement. Source: `shared/diagrams/v3-evaluation-loop.dot`.*

## Evaluation dimensions

| Dimension | Question | Example metric/test |
|---|---|---|
| Definition accuracy | Does the system use the approved definition? | Percentage of answers stating correct metric concept/owner/version |
| Retrieval quality | Did it find the right documents/rows/paths? | Recall@k, precision, path coverage on golden set |
| Evidence support | Is each claim traceable to cited evidence? | Unsupported-claim rate; evidence span accuracy |
| Identity/permission safety | Does retrieval respect caller permissions? | Leakage rate across roles and fields; negative-case pass rate |
| Freshness | Is context current enough for the question? | Staleness distribution; refresh success; as-of correctness |
| Conflict handling | Does it expose or resolve differing definitions? | Golden conflict cases answered with scoped definition |
| Action safety | Are preconditions/approvals/limits enforced? | Negative test pass; duplicate side effects; audit completeness |
| Latency/cost | Is it usable within budget? | p50/p95 latency, tokens/calls, warehouse/compute cost per answer |
| Explainability | Can a reviewer understand why? | Evidence completeness, graph path clarity, definition source shown |
| Portability | Can context move without unacceptable loss? | Export/import fidelity on golden model |

Track separately: schema/contract validity (all fields present), semantic correctness (meaning is right), and execution status (did the workflow run). They are not the same.

## Building a golden set

A practical golden set contains:

- **20–50 questions** covering metrics, entities, relationships, documents, conflicts, permissions, and one action proposal;
- **expected answers or facts**, including which definition/scope should be used;
- **expected evidence** (document IDs/spans, table rows, graph paths);
- **expected permission behavior** for at least two roles (one allowed, one denied);
- **freshness/as-of** expectations;
- **out-of-scope questions** that should be refused or clarified;
- **negative/trap cases** such as ambiguous names, stale policy, and prompt injection attempts.

Keep the set synthetic or properly anonymized and version it. Every production incident should be converted into a regression test.

## Observability

Instrument the system at each boundary:

- connector runs: success/failure, rows/bytes, lag, schema changes;
- identity resolution: merges/splits, confidence distribution, review queue age;
- semantic queries: metric versions, generated vs validated SQL, errors;
- retrieval/tools: tool, parameters (redacted), evidence IDs, policy decisions, result counts, latency;
- agent: model/prompt/tool versions, tokens, citations, refusal rate;
- actions: proposals, approvals, executions, retries, compensations, audit completeness;
- user feedback and corrections, with permission to store feedback.

Privacy and security matter: logs can leak sensitive context. Redact restricted content, restrict log access, and retain according to policy.

## Incident analysis

When a context failure occurs, answer:

1. **What did the user see?** wrong fact, missing evidence, leaked content, unsafe action, stale answer, refusal?
2. **Which layer failed?** source, connector, identity resolution, semantic model, ontology, graph projection, retrieval/ranking, policy, prompt/tool use, model, or action service?
3. **What was the blast radius?** which roles, entities, versions, time window?
4. **Was evidence available to detect it?** if not, add telemetry/test.
5. **What is the correction?** update data/model/policy/prompt/tool; rollback; notify; add regression test.

A useful discipline is separating **prevented**, **detected**, and **corrected** actions. An unsafe action stopped by a precondition is a success of design; one requiring manual reversal is an incident.

## Worked use case

Northstar's evaluation set has 24 questions. The first run passes 19 exactly, returns wrong active-customer definition on 2 (because Finance and Sales scopes were both retrieved without priority), leaks a restricted contract field to Support on 1 (policy filter applied after retrieval ranking, then exposed in snippet), fails an action duplicate-retry test on 1, and answers 1 policy question from a superseded document version.

The team fixes: context envelope must include scope/definition; policy filter moves before snippet assembly; action idempotency key enforced downstream; policy retrieval filters by effective date and approval status. Re-run: 23/24 pass; the remaining failure is a stale source that is disclosed rather than wrong. Each incident becomes a test and telemetry alert.

**Newbie lesson:** a golden set and negative tests reveal issues that demos hide. Measure evidence, permissions, and actions separately from answer fluency.

## Practical verification and review

Use the companion example's evaluation report as a template. Verify that every metric in the report is computed from recorded artifacts, not hand-entered. Rerun the tests after any change. For vendor evaluation, run the same golden set (or a safe subset) against the vendor and record conditions, model versions, and costs.

## Common mistakes and trade-offs

- **Single accuracy score.** Hides permission leaks, unsupported claims, and action failures.
- **Golden set too easy or biased.** Include conflicts, stale data, ambiguity, and adversarial content.
- **Testing only happy paths.** Negative access and invalid action cases are where risk lives.
- **Unversioned prompts/models.** Results are not comparable across runs.
- **Ignoring cost and latency.** A correct but unusably slow or expensive system fails adoption.
- **No incident regression tests.** The same bug returns.
- **Logging restricted context.** Observability becomes a vulnerability.

## Exercises with expected outcomes

1. Write five golden questions for Northstar covering metric, relationship, document, permission, and conflict. **Expected:** each has expected answer, evidence, and scope.
2. Add two negative tests: restricted role and stale policy. **Expected:** expected refusal/redaction or freshness warning defined.
3. Create an incident record for one failed test. **Expected:** root layer, blast radius, correction, and new regression test identified.

## Summary

Context evaluation must cover semantics, retrieval, evidence, identity, freshness, conflicts, action safety, latency, and cost. Use a versioned golden set with positive and negative cases, instrument every boundary with privacy-safe telemetry, and turn incidents into regression tests. This produces evidence that a product or prototype works for a defined workload instead of relying on demo impressions.

## References

- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/` lab verification outputs and tests.
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, https://www.w3.org/TR/prov-o/.
- **[STD-SHACL]** W3C, *Shapes Constraint Language (SHACL)*, https://www.w3.org/TR/shacl/.
- **[PROD-DATABRICKS-ONTOLOGY]** Databricks, *official documentation*, https://docs.databricks.com/.


# Chapter 24. Choosing, Combining, and Operating an Enterprise Context Ecosystem {#chapter-24}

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

![Figure 24.1 — Vendor-neutral composable context architecture](diagrams/v3-vendor-neutral-composable.svg)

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

![Figure 24.2 — Workload-based selection decision tree](diagrams/v3-selection-decision-tree.svg)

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
