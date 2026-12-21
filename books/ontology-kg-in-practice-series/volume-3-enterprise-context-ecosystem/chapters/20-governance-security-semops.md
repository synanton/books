# Governance, Security, and Semantic Operations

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

![Figure 20.1 — Context change approval workflow](../../shared/diagrams/build/v3-context-change-approval.svg)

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
