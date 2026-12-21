# Evaluation, Observability, and Context Quality

## Learning objectives and prerequisites

After this chapter, you should be able to:

- define what to evaluate in a context system: semantic accuracy, retrieval, evidence, security, freshness, action safety, and cost;
- build a golden question set with expected evidence and permissions;
- design observability and incident analysis for context failures;
- evaluate a vendor or prototype with repeatable, honest evidence.

Prerequisites are Chapters 1–22 and basic testing/measurement concepts.

## Why context evaluation is multi-dimensional

A single "answer accuracy" score hides important failures. An answer can be correct by luck despite wrong evidence; a permission leak can occur only for one role; freshness can pass in a demo and fail in production. Evaluate dimensions separately so trade-offs are visible.

![Figure 23.1 — Context evaluation and feedback loop](../../shared/diagrams/build/v3-evaluation-loop.svg)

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
