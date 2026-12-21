# Atlassian Teamwork Graph and Domain-Specific Context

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

![Figure 15.1 — Atlassian Teamwork Graph as a domain context source](../../shared/diagrams/build/v3-atlassian-teamwork-graph.svg)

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

## Data trace: work object to enterprise entity

This synthetic trace shows the shape of a collaboration-context query and a cross-domain mapping. Atlassian APIs and Rovo behavior vary by plan and admin settings; verify current interfaces.

### Input

Synthetic work objects and a governed external mapping:

```json
{
  "work_objects": [
    {
      "id": "issue:NS-142",
      "type": "JiraIssue",
      "fields": {"project": "NS", "status": "Blocked", "summary": "Fix portal approval workflow", "labels": ["portal", "release-3"]},
      "links": [
        {"type": "relates_to", "target": "page:portal-approval-decision"},
        {"type": "blocks", "target": "issue:NS-150"}
      ]
    },
    {
      "id": "page:portal-approval-decision",
      "type": "ConfluencePage",
      "fields": {"space": "PRODUCT", "title": "Portal approval decision", "restricted": true}
    },
    {
      "id": "issue:NS-150",
      "type": "JiraIssue",
      "fields": {"project": "NS", "status": "In Progress", "summary": "Enterprise billing integration"}
    }
  ],
  "external_mappings": [
    {"work_object": "issue:NS-150", "field": "account_id", "value": "ENT-500", "owner": "Product Operations", "validated": true},
    {"work_object": "issue:NS-142", "field": "product_id", "value": "PROD-PORTAL", "owner": "Product Operations", "validated": true}
  ],
  "permissions": {
    "user:support-agent-17": {"jira": ["NS"], "confluence": ["PRODUCT"]},
    "user:restricted-contractor": {"jira": ["NS"], "confluence": []}
  }
}
```

### Intermediate

A Teamwork Graph-style retrieval for the authorized user returns linked work objects and the external mapping step; the restricted page is filtered before the model sees it:

```json
{
  "caller": "user:support-agent-17",
  "question": "What blocks the portal release for enterprise accounts?",
  "work_paths": [
    {"from": "issue:NS-142", "edge": "blocks", "to": "issue:NS-150", "permission": "allowed"},
    {"from": "issue:NS-142", "edge": "relates_to", "to": "page:portal-approval-decision", "permission": "allowed"}
  ],
  "external_join": [
    {"from": "issue:NS-150", "mapping": "account_id = ENT-500", "to": "EnterpriseAccount", "source": "Product Operations crosswalk", "validated": true},
    {"from": "issue:NS-142", "mapping": "product_id = PROD-PORTAL", "to": "Product", "source": "Product Operations crosswalk", "validated": true}
  ],
  "evidence": [
    {"object": "issue:NS-142", "url": "https://example.atlassian.net/browse/NS-142", "version": "rev-12"},
    {"object": "page:portal-approval-decision", "url": "https://example.atlassian.net/wiki/spaces/PRODUCT/pages/12345", "version": "v7"}
  ],
  "redacted_or_filtered": ["page:hr-restricted-1"]
}
```

For `user:restricted-contractor`, the intermediate result removes the restricted Confluence page and any derived citation:

```json
{
  "caller": "user:restricted-contractor",
  "work_paths": [
    {"from": "issue:NS-142", "edge": "blocks", "to": "issue:NS-150", "permission": "allowed"}
  ],
  "filtered_objects": [{"object": "page:portal-approval-decision", "reason": "source permission denied"}],
  "content_leak": false
}
```

### Output

```text
Authorized answer (support-agent-17):
Issue NS-142 ("Fix portal approval workflow", Blocked) blocks NS-150 ("Enterprise billing
integration", In Progress). NS-142 also relates to "Portal approval decision" (v7).
NS-150 is mapped to enterprise account ENT-500 via the Product Operations crosswalk.
The account's contract and invoice facts come from the enterprise context service, not
from Atlassian.

Restricted-user answer:
NS-142 blocks NS-150. The linked Confluence decision page is not available to this user.
No page title, content or citation is returned for the restricted object.
```

Do not accept a mapping simply because it appears in a custom field: validate ownership, format and permission, and record whether the external entity lookup succeeded. If an issue references an account only in free text, keep that as unverified context rather than silently treating it as the canonical customer ID.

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
