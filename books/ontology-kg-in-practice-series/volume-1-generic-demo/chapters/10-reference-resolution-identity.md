# Reference Resolution and Identity

> **Example status:** Conceptual and design-only identity records anchored to companion [`proposals.jsonl`](../../../../examples/generic-insurance/proposals.jsonl), [`candidate_graph.ttl`](../../../../examples/generic-insurance/candidate_graph.ttl), and [`trusted_seed.ttl`](../../../../examples/generic-insurance/trusted_seed.ttl). The reference- and identity-decision records below are teaching extensions, not claims that those companion files implement global merges. Consult [`verification.json`](../../../../examples/generic-insurance/verification.json) for actual execution; none is independently claimed here.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- distinguish source-local reference resolution from global entity identity;
- apply an identifier evidence hierarchy without turning it into an automatic merge rule;
- create inspectable candidate merges and reversible decisions;
- explain why similar names and embeddings cannot authorize identity; and
- use `owl:sameAs` only when strong individual equality is intended.

Read Chapters 5, 8, and 9. You should understand evidence coordinates, mention identifiers, and the difference between a proposal and an accepted assertion.

## Two questions that must not be conflated

Reference resolution and identity resolution answer different questions:

| Question | Typical scope | Result |
|---|---|---|
| What does “This limit” or “the insurer” refer to in this source? | One canonical document revision, sometimes a tightly related document family | Source-local reference candidate |
| Do these records or mentions denote the same real-world entity across sources? | Across documents, systems, and time | Global identity candidate or governed decision |

A pronoun’s antecedent can be clear without establishing any real-world identifier. Conversely, two documents can share a policy number while leaving a pronoun’s antecedent ambiguous. Keep separate artifact types, confidence values, reviewers, and failure metrics for these tasks.

A mention is an occurrence, not automatically the entity. Give it a stable ID tied to revision and span; resolution must preserve its original surface and evidence.

## Source-local resolution first

Consider two adjacent synthetic sentences:

> The insurer will pay the reasonable cost of emergency repairs, up to $2,500 for any one occurrence. This limit does not apply where the damage results from an excluded cause.

“This limit” plausibly refers to the $2,500 monetary limit, not to the insurer, the repair cost, or the occurrence. A conservative source-local resolver can create a candidate link using both evidence spans, same-revision identity, adjacency, grammatical number, and semantic type. It should preserve the unresolved mention even after the link is accepted.

Useful local evidence includes:

- explicit discourse markers such as “this limit” or “the aforementioned endorsement”;
- compatible semantic type and number;
- section, paragraph, table-row, and clause structure;
- a unique plausible antecedent under the declared search window; and
- cross-references resolved by the source’s own numbering scheme.

Adjacency is a ranking signal, not proof. If two limits occur nearby, or a heading changes the discourse scope, leave the reference unresolved. A candidate should record the resolver version, considered antecedents, evidence identifiers, and rejection reasons. Do not replace “This limit” with invented source text such as “the emergency-repair limit” inside the exact quote.

## An identifier evidence hierarchy

**Engineering recommendation:** use a staged hierarchy to decide what evidence may generate candidates and what may support a merge decision [SYN-ENGINE-GUIDE]. The hierarchy is contextual, not a universal numerical scoring formula.

| Tier | Evidence | Appropriate use | Important qualification |
|---|---|---|---|
| 1 | Stable identifier with verified scheme, issuer, namespace, and exact value | Strong merge evidence | Check reuse, reassignment, validity interval, and identifier transcription. |
| 2 | Strong source-defined reference, such as a policy number tied to its issuing organization and document revision | Source-local resolution; possible cross-document candidate | A bare policy number may collide across insurers or years. |
| 3 | Corroborated structural and contextual attributes, such as insurer plus effective date plus jurisdiction | Candidate strengthening or reviewer support | A composite match can still describe distinct records or versions. |
| 4 | Discourse and document structure | Source-local antecedent candidates | It says little about cross-document real-world identity. |
| 5 | Names, labels, aliases, fuzzy string scores, and embeddings | Candidate generation only | Similarity cannot establish equality or difference. |

The strongest available tier does not eliminate the need for scope. An email address may be shared, a tax identifier may be mistyped, and a policy number may identify a policy series rather than a revision. Record identifier scheme and issuer as first-class evidence, not as a footnote.

Negative evidence also needs scope. Different spellings are weak evidence of difference; incompatible verified identifiers may be stronger, although one record may simply be wrong. Two IRIs alone do not assert that their referents differ [STD-RDF] [STD-OWL2].

## From candidate to reversible merge

A candidate merge should be an inspectable artifact, not a mutated database row. A design-only identity-decision contract should represent at least:

- candidate identifier and left/right mention or entity references;
- local or global scope and the canonical namespace involved;
- positive and negative evidence, with exact source references;
- method, configuration, and resolver version;
- alternatives and unresolved conflicts;
- `candidate`, `accepted`, `rejected`, or `reversed` disposition;
- decision policy, decider, timestamp, and rationale; and
- references to the decision superseded or reversed.

Keep candidate generation separate from authorization. A model or embedding service may propose that “Acme Mutual” and “ACME Mutual Insurance Ltd.” are the same organization. A deterministic check can confirm that an explicitly recorded identifier scheme and value agree. Governance then decides whether that evidence is sufficient for canonical identity.

Reversibility is easiest when source occurrences and pre-merge identities remain intact. Avoid physically concatenating records and deleting the losers. Maintain versioned canonical assignments or alias mappings so a reversal can restore separate identities and rebuild affected projections. Preserve the original merge: reversal is a new decision, not deletion of inconvenient history.

A reversal must identify downstream effects. Accepted assertions may remain source-supported even when their entity assignment changes, but any trusted projection containing the merged identity requires invalidation or replacement. Revalidate affected identity, assertion, and graph invariants rather than merely flipping a status flag.

## Worked global-identity example

Document A names “Acme Mutual Insurance Ltd.” and gives registration identifier `XM-4821` in a declared company-register scheme. Document B names “Acme Mutual” and gives the same scheme and identifier, plus the same registered jurisdiction. These records justify a strong merge candidate, subject to scheme validation and policy. The shared name alone would only generate a weak candidate.

If Document C names “Acme Mutual” but provides no identifier, keep it separate even when its embedding is closest to A. A document-local mention link without a cross-document merge is a valid conservative outcome.

The local and global teaching records should look conceptually different:

```jsonl
{"reference_id":"ref-local-17","mention_id":"m-this-limit","candidate_target":"qualifier-limit-16","scope":"document-revision:doc-17-r2","method":"typed-anaphora","evidence_ids":["ev-16","ev-17"],"status":"candidate"}
{"identity_candidate_id":"id-cand-9","left":"entity:doc-a-acme","right":"entity:doc-b-acme","scope":"global","identifier_scheme":"example-company-register","identifier_value":"XM-4821","evidence_ids":["ev-a-4","ev-b-2"],"status":"candidate"}
```

These fields are illustrative, not a standard identity vocabulary. Neither record is itself a merge.

## `owl:sameAs` is a strong assertion

**Normative standard:** OWL’s `owl:sameAs` states that two names refer to the same individual. It is not a similarity score, a “possible duplicate” edge, or a generic cross-reference [STD-OWL2]. Under equality reasoning, assertions about one individual can license corresponding conclusions about the other. That is exactly why casual use is dangerous.

Do not publish `owl:sameAs` between candidate entities, between a source occurrence and a real-world entity, or between a policy and its revision merely because applications want one search result. Use a clearly named application-specific candidate relation outside the trusted equality closure, and publish `owl:sameAs` only when the equality policy and evidence justify its logical consequences. If different individuals are known, represent that explicitly where appropriate rather than relying on different IRIs to imply it.

Also inspect inferred equality, not only authored triples. A correct authored merge can combine with other ontology axioms or erroneous external links to produce unintended consequences. Keep the evidence and decision trail behind every published equality edge.

## Practical verification

Use companion `P-002` as a source-local antecedent example and the policy number in `trusted_seed.ttl` as a starting identifier fixture, without assuming global uniqueness. Add adjudicated positive pairs, known-different pairs, hard name variants, recycled identifiers, and unresolved cases; evaluate local links and global merges separately.

Verification should include:

1. **Evidence integrity:** every identifier and contextual attribute resolves to exact source evidence and a declared scheme where applicable.
2. **Decision separation:** candidate-generation code cannot write accepted merges or trusted `owl:sameAs` triples directly.
3. **False-merge measurement:** report false merges and merge precision alongside recall; aggressive merging can inflate recall while corrupting identity [SYN-ENGINE-GUIDE].
4. **Split measurement:** report supported pairs left unresolved, distinguishing prudent abstention from false negatives established by reviewers.
5. **Reversibility tests:** accept a fixture merge, create a projection, reverse the decision, and verify restored distinct identities, intact history, and replacement of affected projections.
6. **Equality audit:** enumerate direct and inferred `owl:sameAs` edges and trace each to its identity decision.

Treat any commands and outcomes as executed only when listed in `verification.json`.

## Common mistakes and trade-offs

- **Canonicalizing too early.** Replacing mention surfaces loses discourse context.
- **Using a universal threshold.** Per-scheme policies handle varying collision risk but require more governance.
- **Optimizing only recall.** Over-merging corrupts identity; excessive precision leaves duplicates.
- **Ignoring scope or time.** Issuer namespaces and validity intervals prevent collisions.
- **Destroying history or publishing candidates.** Deletion prevents reversal; candidate `owl:sameAs` turns speculation into fact.

## Exercises and expected outcomes

1. **Two antecedents:** Add another limit before “This limit.” Expected outcome: retain both candidates or abstain; adjacency cannot decide.
2. **Namespace collision:** Give two insurers’ policies the same number. Expected outcome: no merge without issuer scope and corroboration.
3. **Strong identifier:** Add matching verified registration IDs to name variants. Expected outcome: a strong candidate, with acceptance still governed by policy.
4. **Reverse a merge:** Record an identifier transcription error and reverse the fixture. Expected outcome: a new projection separates the entities, history remains auditable, and unreviewed `owl:sameAs` leaves trusted state.

## Summary

Source-local reference resolution connects language to discourse context; global identity decides whether records denote the same entity. Stable, correctly scoped identifiers outrank contextual clues, while names and embeddings only generate candidates. Preserve occurrences, candidate evidence, decisions, and reversals as separate artifacts. Most importantly, `owl:sameAs` publishes logical equality, not a cautious suggestion. Conservative unresolved identity is often safer than an irreversible or logically explosive merge.

## A controlled benchmark for implicit references

The distinction between source-local reference resolution and global identity suggests a focused SLM experiment. In a short narrative, a person may first be named and then referred to by a pronoun, a role description, or an unnamed relationship (“her daughter”, “the couple”, “their first child”). The task is to connect these mentions within the current narrative—not to decide whether two records from different sources identify the same real-world person.

A proposed Ontony benchmark uses synthetic genealogy narratives to isolate this capability. Its ontology is deliberately minimal: class `Person` and property `hasParent`, directed from child to parent. Marriage, siblinghood, gender, name history, and parent subtypes are not ontology predicates in this experiment. Mention spans, candidate antecedents, coreference clusters, and resolution statuses belong to the benchmark annotation contract, not to the ontology.

A graph-first dataset is appropriate because a hidden synthetic family graph provides exact person and parent ground truth. The generator selects a graph and discourse scenario; independent renderers express selected facts through names, pronouns, nominal descriptions, unnamed people, and multi-hop references. Renderer provenance maps each textual assertion to exact evidence offsets. The model sees only the narrative and task contract—not graph IDs, canonical person IDs, gold coreference links, scenario variables, or target labels.

For example:

> Laura Hoffmann married Peter Hartmann in 1978. She later gave birth to Leon. He was their only child.

The resolver should connect “She” to Laura and “He” to Leon, then extract only the parent edges supported by the narrative. By contrast:

> Maria visited her sister Elena with her daughter Sofia. Later, she married Thomas. Her son was born in 1985.

may leave the final antecedent ambiguous. The correct result is to preserve candidates or abstain, not to force an identity or invent a parent edge.

Evaluate mention detection, coreference links/clusters, antecedent selection, `hasParent` edges, evidence spans, ambiguity detection, false merges, unsupported edges, and false abstentions separately. Split by graph/scenario family before rendering and hold out an independently authored realization family; otherwise paraphrases of one underlying graph can leak across partitions. A sealed test set must remain unavailable to prompt and training decisions.

This is a **proposed controlled feasibility experiment**, not evidence that Qwen already resolves genealogical references. It is also not a global entity-resolution benchmark. See [Ontony issue #184](https://github.com/synanton/ontony/issues/184) and the [benchmark protocol](https://github.com/synanton/ontony/blob/main/docs/research/IMPLICIT_REFERENCE_RESOLUTION_BENCHMARK.md).

## References

- [STD-RDF] — W3C, *RDF 1.1 Concepts and Abstract Syntax*, https://www.w3.org/TR/rdf11-concepts/. Normative standard; verify current status before release.
- [STD-OWL2] — W3C, *OWL 2 Web Ontology Language Document Overview*, second edition, https://www.w3.org/TR/owl2-overview/. Normative standard; verify current status before release.
- [SYN-ENGINE-GUIDE] — Synanton, *Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-engine-guide.md`, especially Stage 3 and Section 8.4. Engineering recommendations; retrieved 2026-12-10.
