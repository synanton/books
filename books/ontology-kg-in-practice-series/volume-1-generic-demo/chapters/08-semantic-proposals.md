# Source-Level Semantic Proposals

> **Example status:** Conceptual normalized teaching records—not accepted assertions or a second production schema. The compact companion artifact is [`proposals.jsonl`](../../../../examples/generic-insurance/proposals.jsonl), interpreted later against [`ontology.ttl`](../../../../examples/generic-insurance/ontology.ttl) using [`contract.json`](../../../../examples/generic-insurance/contract.json). Actual validation or execution results appear only in [`verification.json`](../../../../examples/generic-insurance/verification.json).

## Learning objectives and prerequisites

After this chapter, you should be able to:

- represent an insurance clause before selecting an ontology predicate;
- preserve source surfaces, statement kind, polarity, modality, attribution, scope, and qualifiers;
- attach exact evidence to a proposal and its material qualifiers;
- keep anaphoric references and unresolved values explicit; and
- use abstention and ontology gaps without forcing a target mapping.

This chapter uses the spans from [Chapter 7](07-chunking-table-evidence.md) and the ontology boundary from [Chapter 6](06-taxonomy-ontology-design.md). It does not perform global identity resolution, ontology interpretation, acceptance, or graph projection.

## Why extraction should precede ontology commitment

Direct text-to-ontology generation combines language understanding, reference resolution, schema selection, and constraint compliance. Valid JSON can then hide several errors: treating a definition as a grant, losing an exception, or selecting the nearest available property. OWL 2 defines target ontology semantics, not a source-extraction workflow [STD-OWL2].

![Figure 8.1 — Source proposals before ontology commitment](../../shared/diagrams/build/v1-proposal-ontology-boundary.svg)

*Figure 8.1. A canonical chunk yields a source-level proposal before any target ontology is chosen; abstention and ontology-gap branches preserve unresolved or unrepresentable meaning instead of forcing a target predicate. Source: `shared/diagrams/v1-proposal-ontology-boundary.dot`.*

The proposal answers “what does this passage appear to express?” Interpretation later asks which concepts in a pinned ontology can represent it. This separation follows Synanton engineering recommendations and is consistent with open extraction followed by schema canonicalization; neither source makes this teaching schema normative [SYN-ENGINE-GUIDE] [RES-EDC-2024].

## Anatomy of a source-level proposal

A useful contract contains the following fields. `null` means not established, not a guessed default.

| Field | Source-level responsibility |
|---|---|
| `statement_kind` | Classify discourse role, such as definition, declaration, grant, exclusion, eligibility, condition, modification, exception, procedure, or unknown |
| `subject` / `object` | Preserve mention IDs, exact surfaces, kinds, and roles without resolving global identity |
| `relation.surface` | Preserve the wording expressing the relation |
| `relation.candidate_meaning` | Name the source-level role in a versioned vocabulary, not a target predicate IRI |
| `polarity` | Attach positive or negative force at the correct point |
| `modality` | Distinguish assertion, commitment, permission, possibility, obligation, or uncertainty |
| `attribution` | Identify who says or undertakes something only with source support |
| `scope` | Preserve temporal, jurisdictional, and contextual limits, or leave them null |
| `qualifiers` | Retain purposes, amounts, conditions, exceptions, units, and evidence |
| `evidence_ids` | Resolve to exact canonical evidence for the statement and material components |
| `status` / `abstention` | Separate a proposed statement from explicit non-extraction |

Statement kind is not an ontology predicate. A definition can mention coverage without granting it; an exception can mention an excluded cause without representing the policy’s entire exclusion model. Version statement-kind and qualifier vocabularies so additions do not silently reinterpret old records. The compact companion specializes these roles as `coverage_grant` and `limit_exception`.

## Worked example: the emergency-repair grant

The first exact sentence is:

> The insurer will pay the reasonable cost of emergency repairs to prevent further damage, up to $2,500 for any one occurrence.

The companion contract uses zero-based Unicode code-point spans. Its clause evidence is `ev-r1-grant` at `[190, 315)`. The document also contains `Currency: USD` at `[158, 171)`, retained separately as `ev-r1-currency`. The following conceptual record is pretty-printed; JSONL stores one object per line.

```json
{
  "proposal_id": "P-001",
  "chunk_id": "chunk:ct-policy-r1:190:391:sentence-greedy-0.1.0",
  "document_id": "synthetic-policy-v1",
  "revision_id": "synthetic-policy-v1",
  "canonical_text_id": "ct-policy-r1",
  "statement_kind": "coverage_grant",
  "subject": {
    "mention_id": "m-r1-insurer",
    "surface": "The insurer",
    "role": "committed_party"
  },
  "relation": {
    "surface": "will pay",
    "candidate_meaning": "commits_to_pay"
  },
  "object": {
    "kind": "payment_basis",
    "surface": "the reasonable cost of emergency repairs",
    "role": "benefit_or_cost"
  },
  "polarity": "positive",
  "modality": "commitment",
  "attribution": {
    "surface": "The insurer",
    "role": "committed_party",
    "evidence_ids": ["ev-r1-grant"]
  },
  "scope": {"temporal": null, "jurisdiction": null},
  "qualifiers": [
    {
      "kind": "purpose",
      "surface": "to prevent further damage",
      "evidence_ids": ["ev-r1-grant"]
    },
    {
      "kind": "monetary_limit",
      "value_surface": "$2,500",
      "normalized_value": "2500.00",
      "currency": "USD",
      "currency_evidence_ids": ["ev-r1-currency"],
      "scope_surface": "for any one occurrence",
      "evidence_ids": ["ev-r1-grant"]
    }
  ],
  "evidence_ids": ["ev-r1-grant", "ev-r1-currency"],
  "status": "proposed",
  "abstention": null
}
```

There is deliberately no `target_predicate`, `ins:covers`, or `ins:hasLimit` here. Those are later interpretation candidates. `commits_to_pay` is a source-level meaning label, not a hidden ontology IRI. Source surfaces remain visible even though Chapter 6 defines `EmergencyCoverageProvision`.

`will pay` is a commitment in this synthetic operative clause; quotation or hypothetical context could change its modality. Attribution identifies the committed party, not necessarily the document author. `reasonable` remains in the object surface, and no date or jurisdiction is invented.

Numeric parsing produces decimal string `"2500.00"` without changing `$2,500` or using a binary float. USD is supported by separate currency evidence, not inferred from the dollar sign; without that context, `currency` would be null. Per-occurrence scope attaches to the monetary limit. Together, the evidence covers payer, relation, payment basis, purpose, amount, currency, and scope.

## Worked example: the exception

The adjacent sentence is:

> This limit does not apply where the damage results from an excluded cause.

Its evidence is `ev-r1-exception` at `[316, 390)`. It requires a separate proposal:

```json
{
  "proposal_id": "P-002",
  "chunk_id": "chunk:ct-policy-r1:190:391:sentence-greedy-0.1.0",
  "document_id": "synthetic-policy-v1",
  "revision_id": "synthetic-policy-v1",
  "canonical_text_id": "ct-policy-r1",
  "statement_kind": "limit_exception",
  "subject": {
    "mention_id": "m-r1-this-limit",
    "surface": "This limit",
    "role": "modified_provision_reference"
  },
  "relation": {
    "surface": "does not apply where",
    "candidate_meaning": "not_applicable_under_condition"
  },
  "object": {
    "kind": "condition",
    "surface": "the damage results from an excluded cause",
    "role": "applicability_condition"
  },
  "polarity": "negative",
  "modality": "asserted",
  "attribution": null,
  "scope": {
    "temporal": null,
    "jurisdiction": null,
    "condition_surface": "the damage results from an excluded cause"
  },
  "qualifiers": [],
  "reference_candidates": [
    {
      "mention_id": "m-r1-this-limit",
      "candidate_target": "qualifier:monetary_limit:in:P-001",
      "method": "adjacent_sentence_anaphora",
      "status": "candidate",
      "evidence_ids": ["ev-r1-grant", "ev-r1-exception"]
    }
  ],
  "evidence_ids": ["ev-r1-exception"],
  "status": "proposed",
  "abstention": null
}
```

Negative polarity attaches to applicability of **this limit**. It does not assert that emergency repairs are excluded or imply unlimited payment. Attribution remains null rather than copying “The insurer” into a new grammatical role.

The antecedent link to P-001’s limit is only a source-local candidate. Multiple plausible limits would leave it unresolved. This is neither global identity nor permission to merge graph nodes. The exception’s main claim uses `ev-r1-exception`; the candidate antecedent separately cites both clauses.

## Evidence and abstention rules

Evidence is exact, contiguous canonical text. Do not splice separate passages, normalize quotes, or cite a broad section when a material qualifier needs its own reference. Every proposal must resolve to its chunk’s document revision and canonical identity.

Deterministic checks should validate schema and JSONL framing, reject duplicate keys, resolve mention/evidence IDs, compare quotes and spans, and check declared surfaces. They must not repair a missing subject or currency. Models may propose candidate meanings; deterministic rules control integrity, while semantic review judges adequacy [SYN-DEVELOPER-GUIDE].

Abstention retains chunk and evidence context but replaces an unsupported statement with a typed reason:

- `insufficient_evidence`: required wording or context is missing;
- `ambiguous`: materially different source readings remain plausible; or
- `unknown`: statement kind or relation cannot be determined reliably.

`invalid` is a separate structural or integrity outcome, not an abstention reason. `ontology_gap` normally occurs later: source meaning is clear, but the pinned ontology lacks an adequate representation. `unsupported_mapping` means a proposed target relation is unjustified. Neither rewrites the source proposal. Correct abstention is not automatically an extraction failure; evaluate false abstentions and unsupported assertions separately.

## Engineering guidance and verification

Keep raw model responses, parsed proposals, failures, and contract/configuration versions separate. Check that every non-abstained proposal has required evidence, every qualifier reference resolves, and no target predicate leaks into the source-level contract. Later interpretation must pin ontology ID, version, and digest and retain mapping rationale and alternatives.

Build adjudicated fixtures for grant versus definition, exception versus exclusion, commitment versus possibility, missing attribution, unresolved anaphora, and explicit versus ambiguous currency. Score kind, subject/object, relation, polarity, modality, attribution, scope, qualifiers, evidence, and abstention separately. Contract validity alone does not demonstrate semantic correctness.

For the companion, expected verification includes exact reconstruction from `[190, 315)` and `[316, 390)`, resolution of the USD qualifier to `[158, 171)`, no forced target predicate in the source-level teaching model, a candidate-only antecedent, and no accepted-assertion or graph-write claim at this stage. Whether checks actually ran is stated only in [`verification.json`](../../../../examples/generic-insurance/verification.json).

## Common mistakes and trade-offs

- **Direct-to-triple extraction:** fewer artifacts, but source roles and qualifiers are easily distorted. Keep an inspectable proposal.
- **Composite assertions:** one triple cannot safely carry payment basis, purpose, limit, occurrence scope, and exception. Link source-level components.
- **Vocabulary expansion:** fine-grained kinds add nuance but reduce consistency. Start small, version changes, and retain `unknown`.
- **Required-looking fields:** demanding attribution or scope encourages guesses. Permit null and record unresolved reasons.
- **Broad evidence windows:** large quotes are easy but weaken evidence precision. Use focused spans for material qualifiers.
- **Suppressing abstention:** forced claims replace honest uncertainty. Evaluate safe and false abstention separately.

Rich proposals cost more storage and review than flat triples. Their benefit is reversible interpretation under new ontology versions without rewriting source evidence.

## Exercises

1. **Change modality.** Replace `will pay` with `may reimburse`.  
   **Expected outcome:** relation surface changes; candidate meaning and modality are reconsidered as possibility/permission rather than commitment. No old payment obligation survives without evidence.
2. **Remove the antecedent.** Present only the second sentence in a document containing several earlier limits.  
   **Expected outcome:** `This limit` remains unresolved or ambiguous; no `$2,500` antecedent is imported, and acceptance is blocked pending resolution.
3. **Request an unsupported mapping.** Interpret the clear exception against an ontology with no exception semantics.  
   **Expected outcome:** the source proposal remains intact while interpretation returns `ontology_gap`; no nearby target predicate is forced.
4. **Test attribution.** Prefix the clause with `The broker said that the insurer will pay ...`.  
   **Expected outcome:** the broker’s reporting attribution and insurer’s proposed payment role remain distinct and separately evidenced. The broker is not made the payer.

## Summary

A semantic proposal preserves source meaning before ontology commitment. Statement kind, exact surfaces and relations, polarity, modality, attribution, scope, and qualifiers remain attached to exact evidence. The emergency-repair grant and exception are separate statements with a candidate reference between them. Unsupported values and mappings stay unresolved; abstention and ontology gaps are informative outcomes, not defects to hide.

## References

- **[STD-OWL2] — Normative standard.** W3C, [*OWL 2 Web Ontology Language Document Overview*](https://www.w3.org/TR/owl2-overview/). Target ontology semantics at the later interpretation boundary.
- **[RES-EDC-2024] — Primary research.** Zhang and Soh, [*Extract, Define, Canonicalize: An LLM-based Framework for Knowledge Graph Construction*](https://aclanthology.org/2024.emnlp-main.548/), EMNLP 2024, DOI `10.18653/v1/2024.emnlp-main.548`; precedent for separating open extraction from later canonicalization.
- **[SYN-ENGINE-GUIDE] — Engineering recommendation.** [*Semantic Extraction and Ontology Interpretation Engine*](../../../../synanton/semantic-extraction-ontology-interpretation-engine-guide.md), especially source-level proposals, statement kinds, and abstention.
- **[SYN-DEVELOPER-GUIDE] — Illustrative implementation guidance.** [*Developer Guide: Semantic Extraction and Ontology Interpretation Engine*](../../../../synanton/semantic-extraction-ontology-interpretation-developer-guide.md), especially worked insurance proposals and deterministic evidence checks.

Source IDs resolve in [`knowledge-base/sources/source-catalog.jsonl`](../../../../knowledge-base/sources/source-catalog.jsonl).
