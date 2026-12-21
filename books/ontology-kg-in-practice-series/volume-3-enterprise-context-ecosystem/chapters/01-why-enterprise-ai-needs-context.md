# Why Enterprise AI Needs Context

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

![Figure 1.1 — Common enterprise context failure modes](../../shared/diagrams/build/v3-failure-modes.svg)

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

All Northstar data is synthetic and lives in [`examples/enterprise-context-ecosystem/`](../../../../examples/enterprise-context-ecosystem/README.md). The scenario is intentionally small so a newcomer can trace one entity, one metric, one permission, and one action without learning a vendor product first.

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
