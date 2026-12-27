# Teacher Pipelines, Human Review, and Source Rights

> **Evidence and example status:** The InsRel teacher-set and HITL workflows described here are **implemented/test-backed** at Ontony commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`; tests were inspected, not run for this chapter. Archived teacher reports are historical evidence, not fresh execution. Document-extraction cache fields recommended by the guides are **design recommendations**, not claims about a current v0.4 runner. Examples are **conceptual illustrations** using no credentials or private data [ON-REPO].

## Learning objectives and prerequisites

After this chapter, you should be able to:

- preserve raw teacher requests, responses, failures, usage, and normalized pseudo-labels;
- derive and audit exact teacher cache and request identities;
- enforce digest-bound request approval, correction, reapproval, and response review;
- reconcile unknown submission outcomes without duplicate provider calls; and
- separate source rights, private artifacts, and public reporting.

Read Chapters 5 and 6. This chapter concerns operational governance, not model quality or authorization to invoke a provider.

## Two tracks must not be confused

The pinned repository implements an **InsRel concept-pair** teacher pipeline and event-sourced HITL wizard. It also contains extraction contracts and archived extraction-teacher reports. The pair workflow does not prove that every historical extraction runner exists at this baseline; use the editorial baseline and each report’s scope before claiming reproducibility [ON-REPO].

The governance invariant is:

![Figure 7.1 — Teacher and HITL governance across two separate tracks](../../shared/diagrams/build/v2-teacher-hitl-lifecycle.svg)

*Figure 7.1. Rights-cleared frozen input yields a non-gold teacher candidate; exact-digest human decisions gate acceptance and corrections require reapproval. The InsRel and extraction tracks share governance invariants but not evidence status. Source: `shared/diagrams/v2-teacher-hitl-lifecycle.dot`.*

A dry run can construct requests without a key or provider callback. A real provider path additionally requires budget confirmation, a ready preflight, an approved request-review workflow, and approval of every exact request digest before the first callback [ON-REPO].

## Raw teacher artifacts are the audit unit

An InsRel **teacher set** binds one dataset snapshot and teacher configuration. Its identity includes the dataset digest, annotation generation, prompt digest, and dry-run/live mode. The annotation generation includes prompt version, provider, model, endpoint, temperature, and maximum output tokens. A change to those identity inputs creates a new teacher set rather than rewriting history.

The implemented layout is:

| Artifact | What it preserves |
|---|---|
| `manifest.json` | Teacher-set ID, dataset ID/version/digest, generation, prompt identity, mode |
| `model.json` | Provider, model, optional revision, sanitized endpoint, non-secret metadata, generation parameters |
| `prompt/` | Exact system prompt, user template, versions and digests |
| `requests/` | Exact rendered messages and request identity, written before invocation |
| `responses/` | Raw response text/digest, provider payload, finish reason, usage/source, attempts, accepted attempt, error |
| `annotations/` | Normalized relation, explanation, teacher-cited evidence, validation/error state, request/response links |
| `executions/` and `report.json` | Run status, counts, stale/resume information, and report data |

Malformed output and provider failures are preserved, not converted into empty success. Requests persist before calls. Raw text remains separate from annotations so parsing can improve without another provider request [ON-REPO].

Teacher output has `label_origin: teacher`, `review_status: pending_review`, and `gold: false`. Applying annotations creates a silver pilot dataset; it does not create gold. Agreement with those labels later measures student-to-teacher agreement unless independent human adjudication establishes a reference set.

## Cache identity and resume semantics

For the implemented pair workflow, `_input_digest` hashes canonical JSON containing:

```text
messages + prompt_version + provider + model + base_url
+ temperature + max_tokens
```

The request ID derives from pair ID and input digest. `request_sha256` hashes the complete request record except that digest field itself, thereby covering the request’s additional identity and direction fields. Resume reuses an annotation only when its `input_sha256` exactly matches the current messages and configuration. A stale annotation is archived under its old generation before replacement; historical generations remain available [ON-REPO].

Do not generalize this pair key to document extraction. **Engineering recommendation:** a semantic-extraction cache should also bind chunk/source identity, semantic and interpretation contracts, ontology/slice, model revision, prompt bundle, decoding, retriever, interpreter, and validator versions. Changed inputs create a new namespace [SYN-DEVELOPER-GUIDE]. This does not imply those fields exist in the pair runner or that a current v0.4 runner is available.

## Costs, limits, and usage evidence

Live pair annotation requires `--confirm-budget` and a positive `--max-calls`. The preflight manifest can additionally bind a hard spend cap, accepted-call cap, attempted-request cap, and accepted/attempted token caps. With `max_retries = r`, attempted requests can reach `max_calls × (r + 1)`, so retries belong in the budget calculation [ON-REPO].

Responses record token `usage` as either `provider_reported` or `missing`. Missing usage is unknown, not zero. The basic teacher workflow does not calculate or enforce provider pricing; use approved caps, conservative batches, and provider-side spend controls. A remaining budget is not execution approval.

## Exact-digest HITL approval

The HITL workflow is an append-only event state machine. It never calls a provider and never edits raw responses, normalized annotations, pilot data, or source manifests. A reviewer sees the exact request and chooses `approve`, `needs_correction`, `reject`, or `cannot_decide` [ON-REPO].

Approval binds the payload, not just a pair ID:

1. Build the request from the frozen dataset and configuration.
2. Recompute its effective request digest for review.
3. Record reviewer, timestamp, choice, artifact digests, and exact request digest in `events.jsonl`.
4. At execution, recompute the digest from the actual request and reject any mismatch.
5. Before the first provider callback, verify preflight, dataset/provider identities, limits, workflow coverage, and approval for every request.
6. Append `submission_started` before invoking the provider callback.

Reviewer identity is attribution, not authentication. Keep the local wizard bound to `127.0.0.1` until an authentication decision exists.

## Correction, reapproval, and response review

A `needs_correction` decision requires one of the finite correction choices, such as `wrong_direction` or `insufficient_or_incorrect_evidence`. Applying the structured correction deterministically creates a revised request and a new digest. The prior decision is no longer active; approval of the old digest cannot execute either payload. The revised request must be reviewed and approved again [ON-REPO].

Direction correction preserves canonical pair identity. If the request is reversed, response review maps the teacher relation back to canonical A→B direction while retaining the original teacher relation for audit.

Response review is a separate workflow built from the immutable teacher set. Every decision requires both the exact request digest and raw-response digest; annotation and artifact digests are also retained. Relation correctness and evidence sufficiency are independent choices: a relation can be correct while evidence is insufficient. Ambiguous, malformed, unsupported, and cannot-decide outcomes do not force a label or promote gold.

## Unknown submission outcomes

A callback exception does **not** prove non-delivery: the provider may have accepted the request before the error. Likewise, a process can stop after `submission_started`. Both cases yield `outcome_unknown`, not `not_sent` [ON-REPO].

Unknown or unresolved submissions block reopening and resubmission for the pair, even if a newer request has another digest. Reservations never expire merely with age. An authorized reviewer must inspect provider evidence and append a reconciliation:

| Outcome | Meaning | Effect |
|---|---|---|
| `accepted` | Provider evidence confirms acceptance | Resubmission blocked |
| `rejected` | Provider evidence confirms rejection | Resubmission blocked |
| `not_sent` | Evidence confirms no request arrived | Reopen/reapproval and resubmission allowed |
| `unresolved` | Outcome cannot be established | Blocks remain |

Each reconciliation records reviewer, timestamp, request digest, and an evidence reference. This is duplicate-spend and duplicate-label protection, not a guarantee that provider APIs are idempotent.

## Source rights and private artifacts

Public accessibility is not permission for every downstream use. Record separate decisions for:

- local acquisition and retention;
- text extraction and canonicalization;
- external teacher-provider processing, including processing location;
- ML training and evaluation;
- redistribution of sources, derived text, annotations, and reports.

Pin source revision, terms URL, decision scope, approver, digest, and restrictions. Local-processing approval does not imply teacher processing, training, publication rights, or semantic support for a relation [ON-REPO].

Canonical text, chunks, prompts, raw responses, caches, corrections, review exports, and audits can also contain private source content. Keep them in access-controlled ignored storage; publish only authorized aggregates and digests. Private-candidate tests skip when fixtures are absent; a skip proves neither presence nor readiness.

Never place API keys in configuration, requests, responses, workflow directories, or reports. The teacher endpoint validator rejects embedded credentials, query strings, and fragments. Do not read or print `.env`; use the designated environment variable and provider controls.

## Risk-tiered review, corrections, and agent authority

Teacher and HITL mechanics from earlier in this chapter sit inside a broader application-governance boundary. Review effort should be tiered by consequence, ambiguity, evidence quality, model performance, and reversibility; confidence thresholds alone are insufficient:

| Tier | Example | Default handling |
|---|---|---|
| Low | Extracting a policy number from a clear heading | Automated validation plus sample audit |
| Moderate | Linking a schedule row to a known location | Automated candidate with deterministic checks; review exceptions |
| High | Interpreting an exclusion or resolving an endorsement's effect | Specialist review before operational reliance |
| Critical | Final coverage decision, denial, payment, fraud referral, or binding action | Existing authorized business process; explicit accountable approval |

A reviewer correction is **governed knowledge**, not an overwrite. Preserve the original candidate, correction, reviewer identity/role, timestamp, reason/category, source evidence, ontology/task versions, and whether the change is case-local or reusable. Curate/privacy-review corrections before training or reuse; keep them separate from evaluation holdouts. Model-review/active-learning mechanics belong to Volume IV Chapter 9; this volume owns the evidence, provenance, and authority boundary.

Authorization must be enforced at the platform/application layers, not by prompt wording: tenant isolation; role- and attribute-based access; policy/claim/document-level permissions; purpose limitation; field-level restrictions where needed; auditable reads/writes; retention/deletion; and restrictions on agent retrieval/actions. Retrieval must enforce permissions before content reaches a model or context window (Chapter 16).

An agent may retrieve authorized context, summarize evidence with citations, identify missing records, prepare a draft review memo, or create an authorized task/request. It must not gain implicit authority to bind cover, amend a policy, accept/deny a claim, approve payment, change a reserve, or make a regulated/legally consequential decision without explicit permission, validated inputs, policy checks, actor identity, and audit. Enterprise-wide context products, authorization, and governed agent actions are covered in [Volume III](../../volume-3-enterprise-context-ecosystem/index.md); this chapter holds the insurance/HITL evidence boundary that those actions must cite.

## Practical verification

At the pinned Ontony checkout, focused offline checks are:

```bash
python3 -m pytest -q tests/test_teacher.py tests/test_hitl.py tests/test_private_candidate_data.py
```

Expected outcomes from test design: dry runs make no call, live gates block unapproved callbacks, stale inputs cannot resume, raw artifacts remain immutable, corrected digests require reapproval, response digests are mandatory, and unknown submissions block duplicates. Private-data tests may skip when fixtures are absent. **Execution status for this chapter: not run** [ON-REPO].

For a new run, verify all digests, accepted retry, usage source, approved limits, rights scope, and absence of secrets or private text from public artifacts.

## Common mistakes and trade-offs

| Mistake | Risk | Required response |
|---|---|---|
| Keeping only parsed labels | Failures and provider evidence disappear | Preserve raw requests/responses and attempts |
| Caching by pair or chunk ID alone | Changed prompts or models contaminate results | Use exact interpretation-bearing identity |
| Approving “the item” | Edited payload inherits approval | Approve and recompute the exact digest |
| Treating failure as `not_sent` | Duplicate provider calls and spend | Reconcile with evidence first |
| Treating teacher output as gold | Pseudo-label errors become benchmarks | Separate human adjudication |
| Equating local use with all rights | Unauthorized external processing or publication | Record each right separately |

## Exercises and expected outcomes

1. **Digest tampering:** Approve a request, then alter one message character without changing pair ID. Expected outcome: recomputed digest differs and the provider callback is not invoked.
2. **Correction cycle:** Record `needs_correction: wrong_direction`, regenerate, and try the old approval. Expected outcome: old and new payloads are unapproved until the revised digest receives its own approval.
3. **Crash after reservation:** Stop after `submission_started`. Expected outcome: `outcome_unknown`; reopening and all resubmission remain blocked until evidence-based reconciliation.
4. **Malformed response:** Return invalid JSON with provider usage present. Expected outcome: raw response, digest, usage, and error persist; annotation remains non-gold and pending review.

## Summary

Trustworthy teacher pipelines preserve immutable raw artifacts, exact cache identities, usage and cost evidence, and non-gold pseudo-labels. HITL approval binds decisions to request and response digests; corrections invalidate old approvals; unknown submissions require reconciliation rather than retry. Rights are use-specific, and private sources as well as their derived chunks, prompts, responses, caches, and reviews must remain outside unauthorized public artifacts.

## References

- **[ON-REPO] — Implemented/test-backed.** Ontony, commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: [`ontony/teacher.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/ontony/teacher.py), [`ontony/hitl.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/ontony/hitl.py), [`tests/test_teacher.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/tests/test_teacher.py), [`tests/test_hitl.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/tests/test_hitl.py), and [`tests/test_private_candidate_data.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/tests/test_private_candidate_data.py). Operational contracts: [`TEACHER_SETS.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/operations/TEACHER_SETS.md), [`TEACHER_SET_PREFLIGHT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/operations/TEACHER_SET_PREFLIGHT.md), and [`HITL_REVIEW.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/operations/HITL_REVIEW.md).
- **[SYN-DEVELOPER-GUIDE] — Engineering recommendation.** [*Developer Guide: Semantic Extraction and Ontology Interpretation Engine*](../../../../synanton/semantic-extraction-ontology-interpretation-developer-guide.md), especially persistence, cache identity, and private-artifact handling. Its broader semantic-extraction cache is illustrative guidance, not the literal InsRel pair-cache schema.
- **Editorial repository baseline.** [*Evidence and Verification Status*](../../shared/evidence-status.md) records the current Ontony baseline and warns that v0.4 teacher-run material belongs to sibling commit `324b330`; do not assume its runner exists at the current baseline.

Source IDs resolve in the [source catalog](../../../../knowledge-base/sources/source-catalog.jsonl).
