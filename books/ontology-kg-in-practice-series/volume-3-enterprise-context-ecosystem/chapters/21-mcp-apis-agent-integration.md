# MCP, APIs, and Agent Integration Patterns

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

![Figure 21.1 — MCP request and response with evidence](../../shared/diagrams/build/v3-mcp-evidence-exchange.svg)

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

![Figure 21.2 — Identity-aware retrieval sequence](../../shared/diagrams/build/v3-identity-aware-retrieval.svg)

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
