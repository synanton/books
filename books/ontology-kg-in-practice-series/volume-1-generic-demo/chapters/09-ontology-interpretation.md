# Ontology Slicing and Interpretation

> **Example status:** Conceptual illustrations anchored to the companion [`ontology.ttl`](../../../../examples/generic-insurance/ontology.ttl), [`taxonomy.ttl`](../../../../examples/generic-insurance/taxonomy.ttl), and [`interpretations.jsonl`](../../../../examples/generic-insurance/interpretations.jsonl). Slice records below are teaching examples, not extra companion artifacts. Availability, commands, and results must be taken from [`verification.json`](../../../../examples/generic-insurance/verification.json); this chapter makes no independent execution claim.

## Learning objectives and prerequisites

By the end of this chapter, you should be able to:

- construct a bounded ontology slice from a pinned ontology snapshot;
- distinguish a candidate mapping from an accepted interpretation;
- use definitions and constraints rather than labels alone;
- record mapping rationale and materially plausible alternatives; and
- distinguish ambiguity, unsupported mappings, and genuine ontology gaps.

Read Chapters 6 and 8 first. You should be comfortable with IRIs, RDF classes and properties, and source-level semantic proposals. RDF Schema and OWL give formal meaning to ontology constructs; they do not make a lexical match semantically true [STD-RDFS] [STD-OWL2].

## Why interpretation needs its own boundary

A source proposal preserves language such as “will pay,” “means,” or “does not apply where.” Ontology interpretation asks whether a particular ontology version can represent that meaning. Combining the two tasks hides useful failures: an extractor may understand a sentence correctly but choose the wrong target predicate, or the target ontology may lack the required concept altogether.

An undifferentiated large ontology adds irrelevant alternatives and encourages selection by familiar label. The Extract–Define–Canonicalize framework is primary research precedent for separating open extraction from schema canonicalization and retrieving relevant schema elements [RES-EDC-2024]. It does not validate these insurance mappings.

**Engineering recommendation:** treat interpretation as a versioned artifact linking an immutable proposal to an immutable ontology snapshot, not as an overwritten field on the proposal [SYN-ENGINE-GUIDE].

## A bounded, versioned ontology slice

An ontology slice is a reproducible working set, not a new ontology and not merely the top few labels returned by search. Its boundary should be explicit enough that another reviewer can tell what the interpreter saw and what it could not have seen.

![Figure 9.1 — Bounded slice to mapping disposition](../../shared/diagrams/build/v1-ontology-interpretation.svg)

*Figure 9.1. A proposal, pinned ontology, and retrieval configuration bound a candidate slice; mapping comparison then yields a mapped, ambiguous, unsupported, or ontology-gap disposition, because similarity retrieves candidates but never authorizes a mapping. Source: `shared/diagrams/v1-ontology-interpretation.dot`.*

A useful slice contains, as applicable:

1. **Selected elements:** stable class and property IRIs, labels with language tags, definitions, and documented synonyms.
2. **Local logical context:** relevant parents, children, domain and range declarations, restrictions, disjointness, inverses, and qualifier requirements.
3. **Dependency closure:** imported terms or ancestors needed to understand a selected definition. An arbitrary one-hop expansion is not automatically sufficient.
4. **Excluded-but-considered candidates:** identifiers and reasons for rejection, especially when two candidates have similar labels.
5. **Retrieval provenance:** ontology identifier, version and content digest; slice identifier and digest; retriever version; ranking configuration; seed terms; selected IRIs; and depth or element limits.

Bound the slice by a declared policy, such as maximum candidates plus required dependency closure. Do not silently truncate definitions to satisfy a token budget. If required logical context exceeds the budget, return an incomplete-slice diagnostic rather than presenting a partial view as authoritative.

Pin a content digest as well as a version number; mutable `latest` references cannot reproduce decisions. Changed ontology or retrieval inputs require a new interpretation cache namespace.

## Definitions and constraints do different work

A label helps a human locate a term. A definition states its intended scope; formal axioms state logical relationships. Neither a similar label nor an embedding score is evidence that two meanings are equivalent.

**Normative boundary:** RDFS domain and range declarations support type inference under RDF Schema semantics. They are not, by themselves, closed-world input-validation rules [STD-RDFS]. OWL axioms likewise contribute to formal ontology semantics and entailment; a missing fact is not automatically false merely because it is missing from the current data [STD-OWL2]. Chapter 11 shows how SHACL provides a different, graph-validation mechanism.

For interpretation, perform two checks and keep their results separate:

- **Meaning compatibility:** does the source relation have the same participants, direction, modality, polarity, and scope as the ontology definition?
- **Formal compatibility:** what do the ontology axioms entail or rule out for the candidate representation? Which additional constraints does the application impose?

A domain mismatch may reveal a bad mapping, but a domain-compatible mapping can still express the wrong meaning. Conversely, an unexpected inferred type may require ontology review rather than automatic deletion of source evidence.

## Worked example: a limit is not an exclusion

Use this synthetic source sentence:

> This limit does not apply where the damage results from an excluded cause.

The preceding sentence establishes a $2,500 emergency-repair limit, and Chapter 10’s source-local resolver links “This limit” to that monetary limit. The source-level proposal has exception semantics (`limit_exception` in companion terminology), negative applicability, and an excluded-cause condition.

Suppose the bounded slice from companion ontology version 1.0.0 contains these candidates:

| Candidate | Simplified definition | Assessment |
|---|---|---|
| `ins:LimitException` | A source-backed condition under which a particular monetary limit does not apply. | Plausible representation of the complete statement. |
| `ins:appliesToLimit` | Relates a `LimitException` to its `MonetaryLimit`. | Plausible only if the source-local antecedent is resolved to that limit. |
| `ins:covers` | Relates a coverage provision to a benefit concept. | Rejected for this statement: non-application of a limit is not a coverage grant. |

`ins:exceptionCause` can link the new exception to `tax:excluded-cause`, while `ins:exceptionEffect` preserves “limit does not apply.” This remains a **candidate** until the pinned definitions, source-local reference, and representation are reviewed. The rationale must mention direction, the resolved limit, negative scope, and why `ins:covers` fails. If the antecedent remains ambiguous, do not manufacture `ins:appliesToLimit`; preserve ambiguity rather than forcing a formally well-typed edge.

An illustrative teaching record—not the companion’s literal JSON schema—is:

```json
{
  "interpretation_id": "int-limit-017-a",
  "proposal_id": "prop-limit-017",
  "ontology": {
    "id": "generic-insurance",
    "version": "1.0.0",
    "digest": "sha256:recorded-ontology-digest"
  },
  "slice": {
    "id": "slice-limit-017",
    "digest": "sha256:recorded-slice-digest",
    "retriever_version": "bounded-slice-1"
  },
  "mapping": {
    "class_id": "ins:LimitException",
    "relation_ids": ["ins:appliesToLimit", "ins:exceptionCause"],
    "status": "candidate"
  },
  "rationale": "The sentence restricts applicability of the previously established limit when an excluded cause produces the damage.",
  "alternatives": [
    {"relation_id": "ins:covers", "decision": "rejected", "reason": "The source qualifies an existing limit; it does not grant a benefit."}
  ],
  "outcome": "needs_semantic_review"
}
```

The JSON is illustrative, not a new normative contract. Exact quote verification, ontology review, and acceptance remain separate gates.

## Similarity retrieves; it never authorizes

Lexical, vector, and structural similarity are useful candidate generators. They can rank `LimitException` above an unrelated class, but they cannot establish synonymy. “Coverage,” “eligibility,” and “exclusion” occur in similar insurance contexts while producing different operational claims. A model-generated synonym has the same limitation: it is another proposal requiring review.

Keep the ranking score as diagnostic metadata, not as the rationale. A reviewer needs a counterfactual test: what source evidence would make the chosen relation wrong, and what evidence would favor each alternative? Similarity alone cannot answer either question.

## Make ontology gaps precise

An **ontology gap** means that the source meaning is sufficiently clear and supported, but the pinned ontology cannot represent it without distortion. It does not mean “the retriever returned nothing,” “the model is uncertain,” or “the proposal failed JSON validation.”

Companion proposal `P-005` states: “Excluded causes in this synthetic policy: flood and intentional damage.” Its meaning is clear, but ontology 1.0.0 has no policy-level exclusion enumeration or membership pattern. The existing `ins:exceptionCause` belongs to `LimitException`; substituting it would turn a general policy statement into the wrong kind of exception. The justified outcome is therefore `ontology_gap`, as illustrated by `I-005`, not a forced mapping. If the source’s scope were unclear, ambiguity would be the better outcome.

A gap proposal should include the source definition, positive and negative examples, candidates considered, the missing class or relation, and migration impact. Activating a new ontology term is a governed ontology-evolution decision, not an extraction-time shortcut [SYN-ENGINE-GUIDE].

## Practical verification

For the compact companion, verify the contract, ontology, and taxonomy pins; mapping rationales; mapping-term existence; evidence IRIs; and dispositions. It has no ontology-slice or retrieval engine to rerun. For a slice-based implementation such as the teaching extension above, also verify the following before consulting any execution result:

- Recompute ontology and slice digests from the recorded inputs and confirm that every selected IRI exists in that snapshot.
- Repeat deterministic retrieval with identical inputs; selected identifiers and ranking should be stable. Record nondeterministic retrieval explicitly.
- Check that required definitions and logical dependencies survived bounding, and that no dangling references point outside the declared slice without an explicit external reference.
- Confirm that every chosen mapping has source evidence, a definition-based rationale, and reviewed alternatives where ambiguity is material.
- Add mutation tests: a near-synonym with opposite polarity must not inherit the original mapping; an empty candidate set must not become a forced choice.
- Evaluate correct mapping, false forced mapping, ambiguity detection, and ontology-gap precision and recall separately from extraction accuracy.

Only call these checks executed when `verification.json` records the corresponding command, artifact versions, and outcome.

## Common mistakes and trade-offs

- **Returning only labels.** Compact slices without definitions cannot reject superficial matches; unbounded closure instead recreates cost and ambiguity.
- **Treating retrieval emptiness as a gap.** First rule out bad seeds, aggressive filters, and incomplete dependency closure.
- **Collapsing alternatives or trusting formal fit.** Alternatives aid later review; constraints alone never prove source support.
- **Editing the ontology during extraction.** Immediate patches contaminate evaluation and old interpretations; use governed versions.

## Exercises and expected outcomes

1. **Slice audit:** Remove definitions from the “does not apply where” slice. Expected outcome: candidates may remain, but justified interpretation fails with a missing-context diagnostic.
2. **Negative alternative:** Compare `LimitException` with `CoverageProvision` plus `ins:covers`. Expected outcome: the coverage reading is rejected because no benefit is granted.
3. **Gap diagnosis:** Interpret `P-005` using only the 1.0.0 limit-exception pattern. Expected outcome: `ontology_gap` names the missing policy-level enumeration pattern; no `LimitException` is manufactured.
4. **Version sensitivity:** Change a definition and ontology digest but not labels. Expected outcome: caches invalidate and mappings are reassessed despite stable lexical rankings.

## Summary

Ontology interpretation is a reproducible decision about meaning, not nearest-label assignment. A bounded slice must contain enough definitions and logical context to justify a mapping while retaining its ontology and retrieval lineage. Similarity can propose candidates; rationale, alternatives, formal analysis, and review determine whether a mapping survives. Clear source meaning with no adequate target representation is an ontology gap, and leaving it explicit is safer than manufacturing a valid-looking assertion.

## References

- [STD-RDFS] — W3C, *RDF Schema 1.1*, https://www.w3.org/TR/rdf-schema/. Normative standard; verify current status before release.
- [STD-OWL2] — W3C, *OWL 2 Web Ontology Language Document Overview*, second edition, https://www.w3.org/TR/owl2-overview/. Normative standard; verify current status before release.
- [RES-EDC-2024] — Zhang, B., and Soh, H. (2024), “Extract, Define, Canonicalize: An LLM-based Framework for Knowledge Graph Construction,” *EMNLP 2024*, https://aclanthology.org/2024.emnlp-main.548/, DOI: 10.18653/v1/2024.emnlp-main.548. Primary research.
- [SYN-ENGINE-GUIDE] — Synanton, *Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-engine-guide.md`, especially Stages 4–5 and Section 7. Engineering recommendations; retrieved 2026-12-10.
