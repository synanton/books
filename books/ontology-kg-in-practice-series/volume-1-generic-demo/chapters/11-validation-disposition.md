# Validation, Disposition, and Bounded Correction

> **Example status:** Conceptual validation cases anchored to companion [`contract.json`](../../../../examples/generic-insurance/contract.json), [`shapes.ttl`](../../../../examples/generic-insurance/shapes.ttl), [`candidate_graph.ttl`](../../../../examples/generic-insurance/candidate_graph.ttl), and [`tests/`](../../../../examples/generic-insurance/tests/). Correction records below are teaching examples, not claims of another artifact. [`verification.json`](../../../../examples/generic-insurance/verification.json) is authoritative for commands and results; this chapter claims none independently.

## Learning objectives and prerequisites

After this chapter, you should be able to:

- validate strict contracts and exact source evidence;
- explain the complementary boundaries of OWL and SHACL;
- separate graph checks from semantic review;
- assign typed dispositions without disguising uncertainty; and
- run bounded correction followed by complete revalidation.

Read Chapters 5, 8, 9, and 10. Familiarity with JSONL, RDF graphs, and basic SHACL shapes is helpful.

## Validation is not one boolean

A trustworthy pipeline asks several independent questions:

| Dimension | Question |
|---|---|
| Contract correctness | Does the artifact follow its pinned structural contract? |
| Evidence correctness | Do the cited revision, span, quote, and source context exist exactly as declared? |
| Semantic correctness | Does the evidence support the complete proposed meaning and ontology mapping? |
| Identity correctness | Are reference and merge decisions justified and reversible? |
| Projection correctness | Does the graph faithfully represent accepted assertions and provenance? |

Passing one dimension provides no automatic credit for another. A one-line JSON object can be valid but hallucinated; an exact quote can support a definition while the graph calls it a coverage grant; a SHACL-conformant graph can preserve the wrong subject perfectly [SYN-ENGINE-GUIDE].

**Engineering recommendation:** fail closed on broken integrity, but do not turn every unresolved semantic issue into `invalid`. Typed outcomes make safe behavior and remediation visible [SYN-DEVELOPER-GUIDE].

## Strict contracts come first

Validate before interpreting. **Engineering recommendation:** a strict JSONL contract should require one parseable object per non-empty line, no trailing content or duplicate object keys, valid types, required fields and references, and a recognized contract version. These are application rules, not guarantees supplied by JSONL itself. Preserve raw responses and line numbers. Declare whether one bad line invalidates its record or the whole chunk.

Do not silently repair malformed output or accept duplicate-key “last value wins” behavior. Any permitted correction creates a new artifact linked to the failure.

## Exact evidence is necessary but not sufficient

Evidence verification operates against the canonical text for the declared document revision. At minimum, check:

1. document, revision, and canonical-text identities agree;
2. the coordinate system is declared and offsets are within bounds;
3. the half-open source slice equals `exact_quote` character for character;
4. every evidence identifier resolves and belongs to the same declared scope;
5. subject, object, relation, and material qualifiers have the evidence required by policy; and
6. table cells retain row, column, header-path, and cell identity, with unit or currency normalization independently supported.

UTF-16 code-unit offsets, Unicode code-point indices, and UTF-8 byte offsets are not interchangeable. Companion `contract.json` explicitly uses zero-based Unicode code points; do not reinterpret its spans as UTF-16. Test non-ASCII and supplementary-plane characters rather than assuming native string slicing implements every coordinate system. Never normalize whitespace before comparison; a normalized search index needs a separate verifiable mapping to canonical evidence.

An exact quote proves location fidelity, not semantic support. The quote “Emergency repair means reasonable work needed to prevent further damage” exactly supports a definition. It does not, merely by being exact, support an operative grant. Evidence *existence* and evidence *adequacy* need separate check identifiers.

## OWL and SHACL have different jobs

**Normative standard:** OWL 2 supplies ontology constructs with formal logical semantics, including class and property axioms. Its reasoning is not a closed-world checklist that treats every absent statement as false [STD-OWL2]. RDFS domain and range declarations can also lead to type inferences; they should not casually be described as reject-on-write constraints [STD-RDFS].

**Normative standard:** SHACL validates RDF graphs against shapes and constraints, producing validation results according to SHACL semantics [STD-SHACL]. Shapes can express requirements such as cardinality, datatype, node kind, and class-related constraints. This is useful for checking the graph contract chosen by an application.

Neither mechanism answers all construction questions:

- OWL consistency, entailment, and SHACL conformance do not establish source support or mapping correctness.
- A missing qualifier need not be a logical inconsistency even when application policy rejects the incomplete record.
- An inferred type may reveal a modeling problem; deleting the inference does not repair the mapping.

Use OWL for justified ontology semantics, SHACL for explicit graph constraints, and application validators for source spans, identity policy, and provenance completeness. Avoid encoding every business rule as an OWL axiom merely to make a reasoner act like a validator.

## Graph checks and semantic review

Graph checks detect dangling evidence or interpretations, illegal candidate-to-trusted transitions, forbidden merges, orphan qualifiers, duplicate assertion IDs, missing provenance, and wrong versions. Run them against actual dataset boundaries, including named graphs, not just isolated triples.

Semantic review asks a different set of questions: Is this a definition or an operative grant? Is negation attached to the right provision? Does the source identify the obligated party? Is the monetary limit scoped per occurrence or aggregate? Does the candidate relation preserve direction? Are alternatives still plausible?

Review may use narrow rules, model-assisted prioritization, or required human adjudication. Record evidence, policy version, decision, decider, and rationale; confidence can route review but cannot replace it.

## Worked example: formally valid, semantically wrong

Suppose the exact source is:

> Emergency repair means reasonable work needed to prevent further damage.

A projected assertion could satisfy every declared shape while interpreting the sentence incorrectly:

```turtle
@prefix demo: <urn:demo:> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .

demo:assertion-017
    a demo:AcceptedAssertion ;
    demo:statementKind "coverage_grant" ;
    demo:subject demo:emergency-repair ;
    demo:relation demo:grantsCoverage ;
    demo:valueSurface "reasonable work" ;
    demo:fromInterpretation demo:interpretation-017 ;
    demo:supportedBy demo:occurrence-017 .

demo:occurrence-017
    demo:documentRevision "doc-17-r2" ;
    demo:startUtf16 120 ;
    demo:endUtf16 192 ;
    demo:exactQuote "Emergency repair means reasonable work needed to prevent further damage." .
```

A shape requiring these properties and datatypes may conform, and a real fixture can make the offsets exact. Yet “means” defines rather than grants, and “reasonable work” is no beneficiary. Reject or correct the interpretation; formal validity cannot accept it.

## Dispositions are workflow decisions

Use a small, documented vocabulary and keep stage-local reasons. A practical starting point is:

| Disposition | Meaning | Permitted next step |
|---|---|---|
| `accepted` | All applicable evidence, identity, formal, and semantic gates passed | Eligible for a trusted projection under the acceptance policy |
| `needs_review` | A plausible candidate requires adjudication | Route to an authorized reviewer |
| `ambiguous` | Multiple meanings or references remain viable | Preserve alternatives; seek evidence or review |
| `ontology_gap` | Clear supported meaning lacks adequate ontology representation | Create an ontology change proposal |
| `insufficient_evidence` | Source material does not support a reliable assertion | Abstain; do not project as trusted |
| `unsupported_mapping` | Source meaning and target term are not justified as equivalent | Revise interpretation or record a gap |
| `rejected` | Evidence contradicts the assertion or a hard semantic rule rejects it | Preserve reason; correction only if policy permits |
| `invalid` | Contract, digest, reference, or integrity failure | Fail closed and repair the artifact or upstream process |

Correct abstention is safe, false abstention is an extraction error, and an ontology gap is not automatically a model failure. Calling all three “invalid output” destroys actionable diagnostics [SYN-ENGINE-GUIDE].

## Bounded correction and revalidation

Correction is a controlled transformation, not “ask the model until validation passes.” A defensible loop is:

1. Preserve the original proposal, interpretation, raw output, evidence, and validation report.
2. Select only policy-correctable failures. Unknown contract versions, source-rights failures, and forbidden identity merges stop rather than enter creative repair.
3. Give the corrector the exact diagnostic, original evidence, and bounded slice. It cannot invent quotes, alter sources or offsets, or override constraints.
4. Limit attempts and scope—for example, one correction for a field category and two total attempts. The exact budget is policy, but it must be finite and recorded.
5. Mint new proposal or interpretation identifiers and link each attempt to its parent, corrector version, configuration, and diagnostic.
6. Revalidate **all** applicable gates. Changing a subject can invalidate evidence, formal compatibility, identity links, and assertion identity together.
7. Accept only through normal disposition policy. Budget exhaustion leaves the artifact unresolved or rejected, never promoted by default.

Human correction needs the same lineage and revalidation discipline as model correction.

## Practical verification

Build isolated fixtures: malformed JSONL with a correct quote, exact evidence with a wrong relation, a SHACL violation with plausible semantics, dangling identity, and ambiguous mapping. Author or adjudicate expected dispositions; never generate gold solely with the component under test.

For each correction, verify attempt count, immutable evidence, lineage, and full revalidation. Add cases where fixing one field breaks another; the loop must not stop when only the targeted check turns green. Pin ontology and shape versions in graph reports.

## Common mistakes and trade-offs

- **Using conformance as a semantic score.** Reassuring dashboards can hide wrong meanings; closed-world application completeness also needs the right validation mechanism rather than OWL alone.
- **Rejecting every uncertainty.** Simple queues lose valuable proposals and ontology gaps, while richer dispositions require reviewer training and queue management.
- **Unbounded or partial retries.** Retries can optimize against the validator, and checking only changed fields misses cross-field regressions. Finite budgets and full revalidation leave some artifacts unresolved by design.
- **Discarding rejected artifacts.** Clean stores are easier to browse, but deletion prevents audit and evaluation.

## Exercises and expected outcomes

1. **Exact but wrong:** Validate the definition-as-grant example. Expected outcome: evidence and shapes may pass; semantic review rejects statement kind and relation.
2. **Coordinate fault:** Shift a UTF-16 span across a supplementary-plane character. Expected outcome: `invalid`, not semantic retry.
3. **Cross-field correction:** Change the subject without updating evidence. Expected outcome: full revalidation catches the unsupported subject even after the original domain error is fixed.
4. **Gap routing:** Supply clear evidence for an absent policy-form concept. Expected outcome: `ontology_gap`, with no automatic edit or forced `Coverage` mapping.

## Summary

Strict parsing and exact spans protect integrity; OWL and SHACL answer different formal questions; graph checks protect dataset invariants; semantic review tests source support. Typed dispositions separate repair, abstention, ambiguity, and ontology evolution. Correction must be finite, evidence-bound, fully revalidated, and history-preserving. Formal validity never substitutes for semantic correctness.

## References

- [STD-RDFS] — W3C, *RDF Schema 1.1*, https://www.w3.org/TR/rdf-schema/. Normative standard; verify current status before release.
- [STD-OWL2] — W3C, *OWL 2 Web Ontology Language Document Overview*, second edition, https://www.w3.org/TR/owl2-overview/. Normative standard; verify current status before release.
- [STD-SHACL] — W3C, *Shapes Constraint Language (SHACL)*, https://www.w3.org/TR/shacl/. Normative standard; verify current status before release.
- [SYN-ENGINE-GUIDE] — Synanton, *Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-engine-guide.md`, especially Stages 6–7. Engineering recommendations; retrieved 2026-12-10.
- [SYN-DEVELOPER-GUIDE] — Synanton, *Developer Guide: Semantic Extraction and Ontology Interpretation Engine*, `synanton/semantic-extraction-ontology-interpretation-developer-guide.md`, especially Sections 6 and 8. Illustrative implementation guidance; retrieved 2026-12-10.
