# Semantic Extraction and Ontology Interpretation

> **Evidence and example status:** The target pipeline is **design-only**. Separate Ontony contracts, validators, a backend-neutral harness, and offline GraphLab adapters are **implemented/test-backed** at commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`, not an integrated pipeline. The semantic audit is a **recorded result** with human confirmation pending. Examples are **conceptual illustrations**, not schemas or executions [ON-REPO] [SYN-ENGINE-GUIDE].

## Learning objectives and prerequisites

After this chapter, you should be able to:

- separate source-level semantic proposals from ontology commitments;
- bound source-local resolution and ontology-slice retrieval;
- specify a versioned interpretation with rationale and alternatives;
- distinguish deterministic validation from semantic disposition; and
- label implemented components and design stages accurately.

Read Chapters 4 and 5. Familiarity with exact evidence, ontology identifiers, domain/range, and abstention is assumed.

## Why the stages must remain separate

Direct text-to-ontology generation couples discourse understanding, reference resolution, schema selection, and constraints. Valid output can hide wrong subjects, relations, statement kinds, or qualifiers. Source meaning must survive ontology failure.

The target sequence is:

![Figure 6.1 — Why extraction and interpretation stages stay separate](../../shared/diagrams/build/v2-stage-separation.svg)

*Figure 6.1. Source evidence, semantic proposal, local reference resolution, bounded ontology slice, interpretation, validation, disposition, and candidate handoff remain distinct. Dashed stages are design-only; implemented contracts do not constitute an integrated pipeline. Source: `shared/diagrams/v2-stage-separation.dot`.*

This separation resembles the Extract–Define–Canonicalize research pattern, but that paper is architectural precedent, not evidence that Ontony implements this pipeline or that a particular mapping is correct [RES-EDC-2024].

## Current implementation versus target design

The distinction is easiest to preserve as an explicit evidence ledger:

| Stage or capability | Status at the pinned baseline | Boundary |
|---|---|---|
| Strict extraction assertion and bundle contracts | **Implemented/test-backed** | Pydantic models reject unknown fields and pin the ontology and contract |
| Experimental v0.4 JSONL request/parser/validator | **Implemented/test-backed** | Separate experiment; direct ontology-conditioned output, not a separate proposal-plus-interpretation engine |
| Fixed insurance ontology slice | **Implemented/test-backed** contract input | Small `0.1.0` proposed slice, not a dynamic retriever |
| Source-local resolver as an independent stage | **Design-only** | Existing resolution-status fields do not implement the target resolver |
| Bounded ontology-slice retrieval | **Design-only** | Current code loads a fixed slice; ranking and dependency closure are target behavior |
| Versioned interpretation artifact with alternatives | **Design-only** | Do not confuse an asserted `predicate` with a preserved mapping-decision record |
| Structural, evidence, and ontology checks | **Implemented/test-backed** in current contracts | Coverage is contract-specific, not proof of complete semantic validation |
| Target governed disposition workflow | **Design-only** as an integrated sequence | Current review statuses and guide dispositions require an explicit mapping |
| Backend-neutral inference harness | **Implemented/test-backed** orchestration | Caller supplies the backend; the harness itself loads no model |
| Ontony–GraphLab sidecar adapters | **Implemented/test-backed** offline slices | No live SCEP handoff, canonical construction engine, or GraphLab storage mutation |
| Full source-proposal-to-accepted-assertion integration | **Design-only**; no integrated implementation established | The guides describe a roadmap, not a current runtime [ON-REPO] [GL-REPO] |

Cite executable modules for current behavior and guides for target behavior; never join them into an imaginary demonstration.

## Stage 1: preserve a source-level semantic proposal

A proposal records what the passage appears to express before selecting target ontology identifiers. **Engineering recommendation:** preserve exact subject and object surfaces, the source relation phrase, statement kind, polarity, modality, attribution, temporal and jurisdictional scope, conditions, exceptions, qualifiers, and exact evidence references. Use `null` or an explicit unresolved state rather than inventing a value [SYN-ENGINE-GUIDE].

Statement kind is not a predicate: a definition mentioning coverage is not a grant, and describing an endorsement does not automatically assert a modification. Keep the vocabulary small and versioned, with `unknown` available. Evidence must cover the complete claim and qualifiers; an exact but broad quote establishes location, not adequacy. Models cannot manufacture missing subjects, currency, attribution, or spans.

## Stage 2: resolve only source-local references

A resolver may link “this limit” to a nearby limit when context justifies it. Record candidate target, method, evidence, and status; multiple antecedents remain ambiguous. This is not cross-document identity or permission for a graph merge. Explicit identifiers outrank context; labels, embeddings, and confidence only generate candidates. GraphLab owns later canonical graph identity [SYN-ENGINE-GUIDE].

## Stage 3: retrieve a bounded ontology slice

A slice is the exact interpretation working set, not similar labels or an entire ontology prompt. Include selected IDs, definitions, synonyms, domain/range, relevant hierarchy, qualifier requirements, and necessary constraints; retain materially rejected candidates.

Bind it to ontology ID/version/digest, retriever version/configuration, selected IDs, and slice digest. Bound candidates plus required dependency closure. If necessary context exceeds the limit, return an incomplete-slice diagnostic. Similarity ranks candidates; it never authorizes equivalence [SYN-DEVELOPER-GUIDE].

At the current Ontony baseline, `insurance-ontology-slice-0.1.0.json` is a fixed proposed slice containing 14 concepts and ten relations. The executable contract validates against its pinned digest. That is useful deterministic conditioning, but it is not the guide’s dynamic, proposal-specific retrieval stage [ON-REPO].

## Stage 4: produce an interpretation, not a silent overwrite

An interpretation links an immutable proposal to an immutable ontology snapshot. Record target IDs, rationale, evidence, compatibility checks, alternatives, resolver/interpreter versions, and an outcome such as mapped candidate, ambiguous, unsupported mapping, or ontology gap.

Consider a **synthetic** example, not a quotation from the corpus:

| Target stage | Inspectable result |
|---|---|
| Proposal | Surface `HIP-WI`; relation surface `modifies`; source statement kind and exact evidence retained; no target class selected |
| Local resolution | `this endorsement` linked to the `HIP-WI` mention as a candidate, with both passages cited |
| Slice | `ontony:Endorsement`, `ontony:Coverage`, `ontony:InsurancePolicy`, and `ontony:endorsement_modifies_policy`, with definitions and domain/range |
| Interpretation | `Endorsement` is a candidate if its definition and participant roles fit; `Coverage` is retained as a rejected alternative with a reason |
| Validation/disposition | IDs and domain/range can pass while semantic review remains `needs_review`; no trusted promotion occurs |

If the source meaning is clear but no target concept fits, return `ontology_gap`. If several readings remain viable, preserve `ambiguous`. If a proposed target is unjustified, return `unsupported_mapping`. None of these outcomes rewrites the source proposal or automatically edits the ontology.

The recorded Task 21 audit shows why this matters. It reports 24/24 contract-valid chunks but only 2/8 assertions correct, with two partial and four incorrect. One error encoded HIP-WI as `Coverage` rather than an endorsement; other errors included a definition treated as modification and unsupported exclusion/eligibility mappings. These are **recorded agent-review findings with human confirmation pending**, not an independently reproduced benchmark. They falsify any inference from contract validity to semantic correctness [ON-REPO].

## Stage 5: validate, then assign a governed disposition

Validation should emit typed, stage-local checks rather than one boolean:

1. **Structural:** recognized versions, required fields, valid JSON/JSONL framing, no duplicate keys, and resolvable references.
2. **Evidence:** exact quote/span equality against the declared revision and coordinate unit, plus support for every material component.
3. **Ontology:** IDs exist in the pinned slice; relation direction, domain/range, typed values, qualifiers, and statement-kind compatibility are checked.
4. **Semantic review:** the complete meaning and mapping are adequate, alternatives are handled, and no unresolved reference is hidden.
5. **Disposition:** accept only under the applicable policy; otherwise route to review, abstention, rejection, or ontology evolution.

Current models enforce subsets: asserted assertions require a resolved subject, allowed predicate, compatible object, and evidence or a typed exception. Bundles bind evidence to manifest revisions and reject missing premises and cycles. These controls cannot decide whether source meaning was interpreted correctly [ON-REPO].

Keep the guide’s dispositions distinct: `invalid` is an integrity failure; `insufficient_evidence` blocks a reliable source claim; `ambiguous` preserves alternatives; `ontology_gap` identifies missing representational coverage; `unsupported_mapping` rejects a target commitment; `needs_review` requests adjudication. They are not interchangeable and are not all present as one current runtime enum.

## Worked verification and failure analysis

For a small offline fixture, verify without a model:

1. Load a rights-cleared fixture and its evidence identity.
2. Hand-author the proposal and local-reference candidates.
3. Generate the slice twice; compare selected IDs and digest.
4. Require definition-based rationales for alternative interpretations.
5. Run applicable checks, preserve typed failures, and confirm failed evidence cannot become accepted through mapping.
6. Preserve each proposal, slice, interpretation, diagnostic, and disposition separately.

The developer guide recommends precisely this kind of narrow vertical slice with hand-authored fixtures or a fake backend. It is a **design recommendation for future implementation**, not a command this chapter ran [SYN-DEVELOPER-GUIDE].

## Local proposals versus cross-document claim assembly

The stages in this chapter deliberately stop at local source meaning and bounded ontology interpretation. A separate contextual assembly stage resolves entities across regions/documents, connects clauses to schedules and endorsements, reconciles versions and temporal scope, surfaces contradictions, and assembles a policy or claim package. This mirrors a compiler pipeline: local parsing produces typed intermediate structures; later stages resolve references and validate global constraints. Do not ask a model to invent the entire enterprise graph in one generation.

For example, a policy paragraph may locally propose a coverage grant, insured subject, physical-loss condition, accidental-event qualifier, policy-period qualifier, and reference to terms/exclusions. Contextual assembly then connects it to the policy version, schedule, insured property, defined terms, exclusions/conditions, endorsement amendments, and candidate claim/loss event—while preserving unresolved references instead of silently choosing one. The two-stage separation applies to insurance claim assembly in Chapter 22 §6; model-side extraction/evaluation mechanics belong to Volume IV.

## Common mistakes and trade-offs

- **Calling the target pipeline current:** isolated implemented contracts become an imaginary integrated service. Maintain a capability ledger.
- **Retrieving only labels:** prompt size falls, but definitions and constraints needed to reject superficial matches disappear.
- **Unbounded closure:** semantic context improves while cost and irrelevant alternatives grow. Bound candidates and record required dependencies.
- **Resolving globally too early:** fewer unresolved mentions come at the cost of false merges. Keep local candidates and GraphLab authority separate.
- **Treating formal fit as semantic proof:** domain/range can validate the wrong relation perfectly. Keep semantic review and disposition explicit.
- **Repairing gaps during extraction:** immediate ontology edits contaminate evaluation and historical interpretations. Use governed change proposals.

## Exercises and expected outcomes

1. **Definition versus grant:** Hand-author a proposal for `Emergency repair means reasonable work needed to prevent further damage.` Expected outcome: statement kind `definition`; no coverage grant is manufactured even if a target grant relation exists.
2. **Ambiguous antecedent:** Present `This limit does not apply` after two plausible limits. Expected outcome: the reference remains ambiguous; no target limit edge or accepted assertion is created.
3. **Empty slice:** Retrieve no candidate for a clear source meaning. Expected outcome: first inspect seeds and dependency policy; if representation is genuinely absent, record `ontology_gap`, not a nearest-label mapping.
4. **Version change:** Change an ontology definition and digest without changing labels. Expected outcome: a new slice and interpretation cache namespace; the old proposal and old interpretation remain inspectable.

## Summary

The target architecture preserves source meaning before resolving local references, retrieving a bounded ontology slice, proposing versioned mappings, and applying validation and governed disposition. Ontony currently provides strict contracts, deterministic checks, a fixed slice, an inference harness, and offline adapters—not that complete pipeline. The recorded 24/24 contract-valid but 2/8 semantically correct audit is a warning to keep contract, evidence, interpretation, and acceptance decisions separate.

## References

- **[ON-REPO] — Implemented/test-backed and recorded result.** Ontony, commit `76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3`: [`ontony/extraction_contract.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/ontony/extraction_contract.py), [`ontony/jsonl_contract.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/ontony/jsonl_contract.py), [`ontony/inference_harness.py`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/ontony/inference_harness.py), and [`insurance-ontology-slice-0.1.0.json`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/contracts/insurance-ontology-slice-0.1.0.json). Recorded audit: [`TASK21_V04_SEMANTIC_AUDIT.md`](https://github.com/synanton/ontony/blob/76cfd993d0bd54dc2bc08e41c757c4ca89cd1af3/docs/experiments/TASK21_V04_SEMANTIC_AUDIT.md), human confirmation pending; not reproduced here.
- **[GL-REPO] — Implemented/test-backed offline boundary.** GraphLab, commit `eb298dc14454e67392193dc59b0a81c5170beeb4`: [`app/graphlab/ontony_adapter.py`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/app/graphlab/ontony_adapter.py) and [`canonical-construction-contracts.md`](https://github.com/synanton/graphlab/blob/eb298dc14454e67392193dc59b0a81c5170beeb4/docs/architecture/canonical-construction-contracts.md). The sidecar is offline; the construction document explicitly says no construction engine.
- **[RES-EDC-2024] — Primary research.** Zhang and Soh, [*Extract, Define, Canonicalize: An LLM-based Framework for Knowledge Graph Construction*](https://aclanthology.org/2024.emnlp-main.548/), EMNLP 2024, DOI `10.18653/v1/2024.emnlp-main.548`. Precedent for separating open extraction from later schema canonicalization, not validation of Ontony.
- **[SYN-ENGINE-GUIDE] — Engineering recommendation / design-only target.** [*Semantic Extraction and Ontology Interpretation Engine*](../../../../synanton/semantic-extraction-ontology-interpretation-engine-guide.md), especially Stages 2–7 and the implementation roadmap.
- **[SYN-DEVELOPER-GUIDE] — Illustrative implementation guidance / design-only vertical slice.** [*Developer Guide: Semantic Extraction and Ontology Interpretation Engine*](../../../../synanton/semantic-extraction-ontology-interpretation-developer-guide.md), especially bounded slices, deterministic checks, and the suggested first vertical slice.

Source IDs resolve in the [source catalog](../../../../knowledge-base/sources/source-catalog.jsonl).
