# Shared Terminology and Evidence Contract

**Status:** frozen for migration (contract version 1.0.0)  
**Companion documents:** [`chapter-contract.md`](chapter-contract.md), [`evidence-status.md`](evidence-status.md), [`identity-registry.md`](identity-registry.md), [`schemas/README.md`](schemas/README.md)

This contract is the shared vocabulary for all four volumes and the companion books. Volume-specific schemas and coordinate profiles remain authoritative for their own wire formats; this contract fixes their meanings and prevents one volume from treating another volume's status, IDs, or coordinates as equivalent.

## 1. Core terms

| Term | Canonical meaning | Must not be confused with |
|---|---|---|
| **Scenario** | A bounded synthetic or real-world case with a registry identity (`scn-...`), policies, documents, and optional claims. | A document, policy number, dataset split, or corpus name. |
| **Policy** | The insurance contract identified by a policy number scoped to a scenario. | A document file, policy PDF, or dataset group key. |
| **Document** | An immutable source object with a local document ID, revision, media type, digest, and provenance. | Display filename, RDF local name, or policy number. |
| **Claim / loss event** | A reported insurance claim or loss event scoped to a scenario; distinct from a claim document and from an assertion. | A document ID, candidate field, or accepted assertion. |
| **Source evidence** | A specific source passage, cell, table, or structural element in an identified document revision that can support or refute a proposal. | A model's confidence, a citation display string, or a generated summary. |
| **Evidence reference (`EvidenceRef`)** | A structured pointer to source evidence: document ID, source digest/revision, page/region or span coordinates, quote, and extractor/parser provenance. | A complete assertion, a claim, or an opaque URL. |
| **Evidence span** | An explicit half-open `[start,end)` range in a declared coordinate space and text representation, with normalization and boundary semantics stated. | An unstated substring, a page number alone, or a coordinates-only match. |
| **Quote** | The exact source text at the declared span under the declared normalization and revision. | A paraphrased or similarity-matched passage. |
| **Semantic proposal** | Source-level meaning proposed before target-ontology commitment; may be ambiguous or unsupported. | An ontology interpretation or accepted assertion. |
| **Ontology interpretation** | A versioned mapping of a proposal to target ontology concepts, with rationale, evidence, alternatives, and outcome. | A transformation that silently overwrites the proposal or declares equivalence by similarity. |
| **Candidate assertion** | A proposed structured claim produced by extraction/teacher/model or rule, with evidence and provenance; status is not accepted knowledge. | Accepted fact, ground truth, gold label, or canonical graph claim. |
| **Accepted assertion / accepted fact** | A versioned claim that passed the applicable schema/evidence/ontology/semantic-support and governance gates under a named acceptance policy. | "Contract-valid", "evidence-valid", or a model's own `FOUND` status. |
| **Projection** | A derived representation (graph, index, embedding, summary, table) built from accepted state for a workload; provenance and consistency are explicit. | The authoritative source or canonical identity itself. |
| **Provenance** | The immutable lineage of source bytes, transformations, models, prompts, parser/runtime versions, reviewers, approvals, and derived artifacts. | Proof that the semantic content is correct. |
| **Validation status** | The layered outcome of validation gates (syntax/schema, source integrity, span integrity, ontology compatibility, semantic support, qualifiers, policy/governance). | A single aggregate truth score or model confidence. |

## 2. Identity and evidence linkage

- Use the qualified form `<scenario_id>:<entity_type>:<local_id>` when a reference crosses volumes or ambiguity is possible; see [`identity-registry.md`](identity-registry.md).
- A source evidence reference must identify a document revision and content digest, not only a filename or display label.
- A candidate or accepted assertion must carry the contract/ontology version, source evidence, and provenance identifiers appropriate to its volume; acceptance must carry the accept policy/decision and reviewer/authority provenance where applicable.
- A policy number, document ID, claim ID, assertion ID, dataset ID, model version, and release ID are different identity classes. One never substitutes for another.

## 3. Evidence span and source coordinate contract

The series uses more than one coordinate space deliberately. A coordinate is not valid without its declared unit, text representation, and normalization.

| Context | Canonical text / source | Span or geometry convention | Authority |
|---|---|---|---|
| SCEP Markdown original-source profile | Immutable source bytes | Half-open **UTF-8 byte** offsets; explicit source digest and text-layer identity | Volume II Ch3 |
| SCEP canonical Markdown projection | NFC/LF canonical text (`canonical-text`, `contract_id=synanton.canonical-text`) | Half-open **UTF-16 code-unit** offsets | Volume II Ch3 |
| Ontony extraction assertions (`EvidenceRef`) | Canonical text `utf8-nfc-lf-v1` | Half-open **Unicode code-point** offsets (`unicode_code_points`), with normalization declared | Volume II Ch4–5 |
| Ontony chunk/table extraction | Canonical text | Half-open **UTF-16 code-unit** offsets (`utf16_code_units`), plus table/cell IDs and bbox where present | Volume II Ch5 |
| GraphLab G0 evidence | Canonicalized text (NFC, LF, whitespace rules) | Half-open Unicode code-point indices into canonical text | Volume II Ch8 |
| Volume I teaching profile (`nfc-lf-v1`) | NFC/LF canonical text; companion `contract.json` explicitly declares zero-based Unicode code-point spans | Half-open Unicode code-point offsets (not UTF-8 bytes or UTF-16 units) | Volume I Ch4–5 |
| Volume IV illustrative evidence refs | Source page plus quote; optional bbox/table/row/column and offsets | Page is 1-based; bbox and offsets must state coordinate system/unit; schema examples use page + quote + optional bbox/table fields | Volume IV shared schemas |

Rules:

1. Never relabel offsets from one unit to another; convert against the exact identified text or reject.
2. Normalization labels (`utf8-nfc-lf-v1`, `nfc-lf-v1`, `canonical-text`) identify normalization/profile identity, not a shared offset unit across SCEP, Ontony extraction, Volume I teaching records, and table extraction. Each contract must state its coordinate unit and test non-ASCII/supplementary characters.
3. A quote that looks similar after whitespace normalization is not an exact source span unless the contract explicitly permits a unique normalized match and retains the exact canonical substring.
4. Geometry (`bbox`, page) does not prove a text range, and a text range does not prove a PDF geometry match.
5. **Exact evidence equality** means the cited quote/span equals the target span under the declared normalization and coordinate space. **Evidence containment** means the target span is contained inside a wider cited quote/passage. They are separate metrics and must be reported separately (see the Qwen case study in Volume IV Ch14).
6. Mixed coordinate units fail closed. An adapter must expose its conversion profile and test supplementary Unicode/emoji, combining characters, CRLF, and repeated text.

## 4. Candidate assertion, validation, and acceptance status

Validation is layered; a pass at one layer never promotes a candidate past another.

| Layer | Question | Evidence / gate |
|---|---|---|
| 1. Syntax / schema | Does the payload parse and comply with the versioned task contract? | Schema/validator version and result |
| 2. Source integrity | Do document ID, revision, and digest match the frozen source? | Identity registry + source manifest/digest |
| 3. Span integrity | Does the evidence resolve to the exact declared quote/text under the declared coordinate contract? | Parser/extractor profile and span check |
| 4. Ontology compatibility | Are classes/relations/predicates allowed by the pinned ontology release? | Ontology release/digest and mapping checks |
| 5. Semantic support / qualifiers | Does the evidence entail the complete subject-predicate-object/value assertion including polarity, modality, attribution, time, jurisdiction, and conditions? | Semantic review/adjudication; not proven by schema/span validation alone |
| 6. Governance / authority | Is this assertion allowed to be accepted, published, exported, or acted on for this principal/tenant/time? | Acceptance policy, reviewer authority, ACL/policy epoch, audit record |

### Status vocabularies

**Volume IV extraction candidate statuses** (shared JSON schema): `FOUND`, `NOT_FOUND`, `AMBIGUOUS`, `CONFLICT`, `ABSTAIN`, `REJECTED`.

| Status | Meaning |
|---|---|
| `FOUND` | A candidate value and evidence were produced; it is not yet an accepted fact. |
| `NOT_FOUND` | No candidate was located by the extractor; this is not proof that the real-world fact is false. |
| `AMBIGUOUS` | Multiple plausible interpretations/values remain; do not choose silently. |
| `CONFLICT` | Evidence or candidates disagree or scope is missing; preserve conflict and route it. |
| `ABSTAIN` | The system explicitly declines to assert because evidence/context is insufficient. |
| `REJECTED` | The candidate failed schema/evidence/semantic/admission validation. |

**Routes** (`ACCEPT`, `RETRY_SCHEMA`, `ESCALATE`, `HUMAN_REVIEW`, `REJECT`) describe the next workflow action, not truth. `ACCEPT` means "ready for the declared next gate/acceptance policy", not "true" or "admitted to a canonical graph".

**Label status** (`GOLD`, `SILVER`, `SYNTHETIC`, teacher/rule/reviewer labels) describes label origin/review status, not model confidence or truth. Keep label origin separate from validation status and from accepted assertion status.

**Volume II semantic states** (`source evidence`, `semantic proposal`, `ontology interpretation`, `accepted assertion`, `projection`) are lifecycle distinctions. Candidate assertions and accepted assertions are not synonyms; only an explicit acceptance disposition under the applicable policy can create an accepted assertion.

### Domain epistemic qualifiers (meaning, not lifecycle)

`epistemic_status` describes what kind of statement an assertion is about its source/evidence; it is orthogonal to candidate-versus-accepted lifecycle and to validation status. Use it as a qualifier on the assertion payload, never as a replacement for acceptance or review state.

| Epistemic status | Meaning | Example |
|---|---|---|
| `alleged` | Reported by a party but not independently established | Insured reports a pipe burst |
| `observed` | Directly recorded observation | Adjuster photographs water on floor |
| `asserted` | Statement made by a source | Broker says a location was added |
| `expert_opinion` | Assessment by a qualified specialist | Engineer considers gradual ingress likely |
| `contractual_text` | Text appearing in a contract source | Policy wording states a grant or limit |
| `derived` | Deterministic or rule-based conclusion | Event date falls within stated policy period |
| `reviewed` | Human reviewer has assessed the assertion | Specialist confirms location identity |
| `accepted_for_workflow` | Authorized actor accepts a proposition for a defined purpose | Claim handler records verified loss date |
| `disputed` | Conflicting sources or reviewers remain unresolved | Two reports give different dates |
| `unknown` | Evidence is insufficient | Effective date not established |

Qualifier rules (used by Volume II insurance examples and consistent with Volume IV qualifier guidance):

1. Polarity (`positive`/`negative`), modality (`actual`/`possible`/`conditional`/`required`), attribution, temporal scope, jurisdiction, and conditions are content qualifiers; dropping any that changes meaning invalidates semantic support even if schema and span checks pass.
2. A source statement is not automatically accepted knowledge; `contractual_text`, `alleged`, `asserted`, `expert_opinion`, `observed`, and `derived` are not synonyms for `accepted_for_workflow`.
3. `unknown` is not equivalent to false or `NOT_FOUND`; absence of a source assertion does not establish negation.
4. Domain vocabularies may add narrower source-type values only through a versioned extension that maps to these shared semantics.

## 5. Provenance and recorded versus reproduced claims

- Provenance records the actual path used to produce a claim: source identity/revision/digest, parser/extractor/model/prompt/runtime versions, execution/run IDs, transformations, reviewer identity/role/decision, timestamps, and derived artifact digests.
- Provenance completeness is not semantic correctness; evidence integrity is not entailment; contract validity is not truth; graph identity is owned by GraphLab in the target Synanton boundary and must not be invented by an extractor.
- Follow the labels in [`evidence-status.md`](evidence-status.md):
  - **Implemented/test-backed** requires source and tests at the pinned revision.
  - **Recorded result** is a preserved historical report; reproduction on the current checkout is separately stated.
  - **Reproduced result** requires the book team to rerun the documented command in the recorded environment and state observed output.
  - **Contract-only** and **design-only** never become "implemented" by appearing in a diagram or JSON example.
- The Qwen field-guide case study is a **recorded result**; related publication text must link its pinned Ontony report, frozen identity, data manifest, and evaluation artifacts rather than restating results as generic model performance.

## 6. Cross-volume ownership

| Layer | Primary explanation | Relationship to this contract |
|---|---|---|
| How models work (tokenization, attention, KV cache, optimization, fine-tuning, evaluation) | [**LLMs as a Rail Yard — Explained Visually**](../../companions/llm-explained-visually/book.md) companion ([editorial contract](../../companions/llm-explained-visually/editorial-contract.md)) | Explains model-level mechanisms; does not define semantic acceptance or graph identity. Companion experiments are recorded/deterministic results, not current reproductions. |
| How trustworthy knowledge is modeled and validated | **Volume I** | Defines normative standards, ontology interpretation, evidence/provenance, and validation patterns. |
| How a domain knowledge system is built and operated | **Volume II** | Defines Synanton authority boundaries, SCEP/Ontony contracts, GraphLab projections, retrieval, security, and operator workflows. |
| How enterprise context products and agent actions fit | **Volume III** | Defines context products, authorization, and governed actions; references this contract for evidence/assertion boundaries. |
| How models are adapted for domain tasks | **Volume IV** | Defines extraction candidate contracts, model/teacher/data lifecycle, evaluation, registry, routing, and operations; references Volume II for acceptance authority. |

## 7. Change control

Changes to identity patterns, core terms, status meanings, coordinate rules, or provenance requirements require:

1. updating this shared contract and, when applicable, `identity-registry.json` and schemas;
2. recording compatibility impact and preserving old snapshots/historical references;
3. running publisher schema validation, publisher unit tests, Volume IV consistency/integration audits, and the full book build;
4. adding targeted checks to `publishers/tests/` for new invariants rather than relying on prose alone.
