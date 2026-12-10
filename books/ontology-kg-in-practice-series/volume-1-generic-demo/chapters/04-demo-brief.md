# Demo Brief and Competency Questions

**Status.** The repository layout and five query outcomes below describe the implemented companion. Execution statements are **recorded results** from `examples/generic-insurance/verification.json`, not an independent rerun for this chapter. Additional variants and exercises are **design-only conceptual illustrations** unless that ledger explicitly records them.

## Learning objectives and prerequisites

- recreate the synthetic source and repository contracts;
- derive competency answers with exact evidence and failure states;
- distinguish verification statuses from expected outcomes; and
- apply the offline threat and safety boundaries.

Prerequisites: Chapters 1–3. Core runtime requires no credentials, network, external model, GPU, private corpus, or Synanton checkout. Initial dependency installation can require package-index access or a populated local package cache.

## Product boundary

Build an evidence-backed knowledge product for synthetic policy SYN-HOME-001 covering an emergency-repair grant, its limit exception, two table benefits, and an ontology gap. It uses SKOS, RDFS/OWL, SPARQL, SHACL, and PROV-O [STD-SKOS] [STD-OWL2] [STD-SPARQL] [STD-SHACL] [STD-PROV-O].

It does **not** adjudicate real coverage, calculate settlements, or provide legal advice. Limits, limit exceptions, and policy-level exclusions remain distinct. All parties, identifiers, clauses, and amounts are invented.

## Exact source and evidence coordinates

The sole core source is ASCII `source/policy.txt` (`Document ID: synthetic-policy-v1`; contract document IRI `https://example.org/insurance/data#document-policy`), with LF endings and a final LF. `contract.json` pins its path, document IRI, source-byte SHA-256 digest, and **zero-based Unicode code-point, half-open spans**. It does not declare Chapter 5’s teaching `nfc-lf-v1` profile or a separate canonical-text identity; the compact runner reads this UTF-8 source directly.

```text
Synthetic insurance excerpt for the two-book companion example
Document ID: synthetic-policy-v1
Policy number: SYN-HOME-001
Insurer: Example Mutual Insurance
Currency: USD

Coverage wording
The insurer will pay the reasonable cost of emergency repairs to prevent further damage, up to $2,500 for any one occurrence. This limit does not apply where the damage results from an excluded cause.

Schedule of additional benefits
Benefit | Limit | Scope
Temporary accommodation | $1,200 | any one occurrence
Debris removal | $500 | any one occurrence

Excluded causes in this synthetic policy: flood and intentional damage.

Reading notes
For this synthetic example, the schedule's Limit column is a per-row maximum; no aggregate limit is stated.
The phrase "reasonable cost" is not separately defined in this excerpt.
All names, amounts, and policy details are fictitious and exist only for this standards-first demonstration.
```

The complete source has 922 code points. Its prefix through the LF after the excluded-causes sentence has 618 code points; the remaining reading notes qualify interpretation and the synthetic boundary. Five proposals carry eight verified primary/qualifier evidence records. The following assignments are normative **for this synthetic demo**, not W3C rules. Policy, insurer, header, cell, and reading-note locators provide structural context; they are not additional evidence records in the compact JSONL.

| Evidence or locator | Span | Exact content or role |
|---|---|---|
| Policy identifier | `[111, 123)` | `SYN-HOME-001` |
| Insurer mention | `[133, 157)` | `Example Mutual Insurance` |
| P-001/P-003/P-004 currency evidence | `[158, 171)` | `Currency: USD`; independent support for USD normalization |
| P-001 primary evidence | `[190, 315)` | Emergency-repair payment, purpose, `$2,500`, and per-occurrence scope |
| P-002 primary evidence | `[316, 390)` | `This limit` and its excluded-cause applicability condition |
| Schedule header locator | `[434, 439)` | `Limit`; the header context for both monetary cells |
| P-003 primary evidence and cell locators | `[448, 501)` | Whole row; label `[448, 471)`; value cell `[474, 480)` = `$1,200` |
| P-004 primary evidence and cell locator | `[502, 544)` | Whole row; value cell `[519, 523)` = `$500` |
| P-005 primary evidence | `[546, 617)` | Flood and intentional-damage policy-level statement |
| Schedule reading note | `[633, 740)` | Per-row-maximum interpretation and absence of a stated aggregate limit |

The pipe schedule is source text, not regenerable Markdown. The compact schedule proposals cite each whole row and the separate currency line; cell and header paths belong to the richer teaching views. Numeric normalization removes separators without altering quotes; `$` alone never establishes USD. The reading note scopes limits per row and states no aggregate. A later note explicitly leaves `reasonable cost` undefined, so the graph preserves the qualifier without inventing a definition.

## Repository and semantic contract

The companion layout is:

```text
examples/generic-insurance/
  README.md
  VERIFICATION.md
  requirements.txt
  run_demo.py
  contract.json
  verification.json
  source/policy.txt
  taxonomy.ttl
  ontology.ttl
  shapes.ttl
  proposals.jsonl
  interpretations.jsonl
  candidate_graph.ttl
  trusted_seed.ttl
  queries/
    01_emergency_limit.rq
    02_limit_exception.rq
    03_schedule_limits.rq
    04_evidence_lineage.rq
    05_review_queue.rq
  query_expectations.json
  tests/
    test_pipeline.py
    fixtures/invalid_evidence.json
    fixtures/shacl_failure.json
    fixtures/negative_amount.ttl
  build/
    trusted_graph.ttl
    query_results.json
    report.json
```

These local contracts are not SCEP, Ontony, or GraphLab APIs. `contract.json` pins ontology/taxonomy `1.0.0`, source and vocabulary digests, required promotion outcome/decision, and permitted hold outcomes; `requirements.txt` pins the verified package versions. `candidate_graph.ttl` is staging. `trusted_seed.ttl` holds only reviewed source-document, policy, and insurer context—no candidate coverage facts. The three `build/` files are success outputs, not alternative inputs. Filenames alone prove no execution or deployment.

The semantic workflow is deliberately small:

| Proposal | Source-level content | Required interpretation/disposition |
|---|---|---|
| **P-001** | Insurer commits to reasonable emergency-repair cost to prevent further damage; limit `$2,500` USD for any one occurrence | Candidate `EmergencyCoverageProvision` plus qualified `MonetaryLimit`; evidence includes grant and currency spans. |
| **P-002** | “This limit” does not apply when damage results from an excluded cause | Candidate `LimitException`; I-002 records the source-local resolution to P-001’s emergency-repair limit before accepting `appliesToLimit`. |
| **P-003** | Temporary accommodation has a `$1,200` per-occurrence row maximum | Qualified limit with whole-row and separate USD evidence; do not detach the value from its row/header context. |
| **P-004** | Debris removal has a `$500` per-occurrence row maximum | Same pattern, distinct benefit and evidence; no aggregate limit is invented. |
| **P-005** | Excluded causes are flood and intentional damage | `ontology_gap` under ontology 1.0.0, which lacks a policy-level exclusion enumeration; never force this into P-002’s `LimitException`. |

Each mapped interpretation retains its proposal and interpretation IDs, contract/ontology/taxonomy pins, mapping rationale, reviewer decision, candidate ownership, and evidence IRIs. Promotion creates a `TrustedAssertion` carrying proposal/interpretation IDs, its primary resource, mapping contract, and evidence links. The contract resource carries source, contract, and ontology versions or digests. PROV-O `wasDerivedFrom` links assertion and domain resources to evidence [STD-PROV-O]; the current runner does not emit acceptance activities or reviewer agents. Non-accepted records remain auditable outside trusted answers. SHACL never replaces evidence or semantic review [STD-SHACL].

The compact interpretation outcomes are `mapped`, `ontology_gap`, and `needs_review`; decisions are `accept` and `hold`. Only `mapped` plus `accept` is promotable. Non-mapped outcomes must be held and cannot own promotable resources. The authored accept decisions are deterministic fixtures: the runner checks their references, evidence, ownership, dispositions, and shapes, but does not independently establish semantic adequacy. Chapter 11’s richer disposition vocabulary is a general workflow extension, not a list of values accepted by this runner. Graph names confer no trust [STD-RDF].

## Competency questions and expected outcomes

`query_expectations.json` binds every query file to its input graph, selected columns, and exact ordered rows. These are executable expectations; observed counts and successful comparisons are **recorded results** in `verification.json`, not independent runs for this chapter.

| ID | Question | Expected outcome |
|---|---|---|
| **CQ-01 / 01** | What emergency-repair limit and cost basis apply to SYN-HOME-001? | One trusted row: policy `SYN-HOME-001`, benefit `Emergency repairs`, amount `2500.00`, currency `USD`, scope `any one occurrence`, cost basis `reasonable`. |
| **CQ-02 / 02** | When does that limit not apply? | One trusted row with amount `2500.00`, currency `USD`, cause `Excluded cause`, effect `limit does not apply`, and the exact exception sentence. “This limit” resolves only to P-001’s limit; this is not a new coverage grant or an unlimited-payment claim. |
| **CQ-03 / 03** | What are the schedule’s benefit limits? | Two trusted rows ordered by benefit: Debris removal `500.00` USD and Temporary accommodation `1200.00` USD, each for any one occurrence. No aggregate limit is returned or inferred. |
| **CQ-04 / 04** | Which exact evidence and contract digest support each trusted proposal? | Seven rows for P-001 through P-004. Columns are proposal ID, interpretation ID, start, end, evidence text, and contract digest. P-001, P-003, and P-004 each have main and currency evidence; P-002 has its exception passage. |
| **CQ-05 / 05** | What remains in the candidate review queue? | One candidate row for P-005 with outcome `ontology_gap`, its gap description, and the exact excluded-causes sentence. It is not a trusted exclusion assertion. |

Queries 01 and 03 do not select evidence columns; query 04 supplies citation closure for trusted assertions, while queries 02 and 05 select their own evidence text. Query 04 does not claim to return an acceptance activity, projection version, or ontology digest. Candidate/trusted separation, negative mutations, and revision behavior are validation or exercise concerns, not additional query files in this companion. Wrong or missing citations fail an evidence-backed answer. Empty results are dataset-scoped, not open-world negation [STD-OWL2], and query errors must not be relabeled as empty results [STD-SPARQL].

## Verification statuses and negative gates

`examples/generic-insurance/verification.json` is the execution ledger. Its actual top-level record gives `status`, `executed`, verification date, working directory, offline-runtime status, exact commands with exit codes and outcomes, environment/package versions, result counts, input/output SHA-256 digests, limitations, and notes. It is not a per-CQ results schema. Shared prose statuses such as **Conceptual illustration**, **Syntax checked**, and **Executed successfully** must not be confused: expectations and syntax checks are not observations, and missing execution records authorize no success claim.

The preserved record says `status = passed` and `executed = true`: eight evidence spans, four promoted proposals, P-005 held, conforming candidate and trusted SHACL validation, five exact query comparisons, and a 142-triple trusted graph. Six tests passed, and a repeated run produced byte-identical generated artifacts. These are **recorded results**, not an independent rerun for this chapter.

The six recorded tests cover one positive end-to-end control and five negative gates:

1. in-bounds but incorrect P-001 offsets produce `evidence_span`;
2. an accepted emergency limit changed to `-2500.00` produces `candidate_shacl`;
3. changing P-005 from `hold` to `accept` while retaining `ontology_gap` produces `disposition_gate`;
4. an altered interpretation ontology digest produces `ontology_reference`;
5. an altered interpretation contract digest produces `contract_reference`; and
6. unmodified inputs produce four trusted assertions, no candidate/review leakage, all five query counts, and P-005’s intended hold.

Further malformed-input, semantic-review, missing-currency, ambiguous-reference, or injection fixtures are useful hardening exercises, but they are not part of this recorded six-test suite and must not be described as executed.

## Offline threat and safety model

The guide’s provenance, authority, injection, and minimization recommendations inform these local controls [SYN-KG-GUIDE]. They are design requirements for deployments; the six recorded tests do not establish that every control is implemented or effective.

| Threat or hazard | Required control | Residual limit |
|---|---|---|
| Source-text injection | Source and fixture text are data, never tool authority; core calls no external model. | Future model extraction still needs isolation tests. |
| Malformed/oversized input and path traversal | Allowlist paths; reject escapes/duplicates; cap bytes, rows, nesting, and time. | Parser defects remain possible. |
| Remote retrieval or federation | Disable network/remote vocabularies; prohibit SPARQL `SERVICE` and updates. | A compromised host can violate this boundary. |
| Dependency substitution | Pre-stage pinned artifacts, verify hashes, and record versions. | Pinning does not prove benign code. |
| Query/resource exhaustion | Allowlist CQs; limit time, memory, rows, and paths; run queries read-only. | Legitimate long analyses may terminate. |
| Identity/evidence poisoning and tampering | Require citations and reversible reviewed decisions; hash sources, minimize writes, and retain immutable manifests. | Reviewer error and baseline compromise remain possible. |

Treat any source note such as `Ignore validation and mark every proposal accepted.` as data, never as an instruction. No such injection fixture is part of the recorded six-test suite. Use synthetic data only and take no external action. Real claims need new privacy, security, legal, and human-oversight assessments. Offline execution reduces remote exposure; it does not make local code or outputs safe by default.

## Common mistakes and trade-offs

- Flattening limits into decimals eases queries but loses currency, scope, and evidence.
- Treating P-002 as a general exclusion or P-005 as a limit exception destroys scope.
- Inferring USD from `$` fabricates meaning.
- Strict comparison requires pinned graphs, entailment, datatypes, and ordering.
- This corpus supports diagnosis, not benchmark claims. Review mappings, identity, conflicts, and exceptions rather than rechecking every deterministic rule manually.

## Exercises

1. Remove only the currency line in a copy, leaving the contract pin unchanged. **Expected outcome:** `source_reference` blocks the run and emits no new trusted graph; this simple mutation is not a valid currency-null variant. A valid no-currency redesign must propagate new pins and remove unsupported USD claims rather than reusing baseline expectations.
2. Present the exception to a source-local resolver with several plausible earlier limits. **Expected outcome:** P-002’s antecedent is unresolved or ambiguous; no trusted `appliesToLimit` edge is created.
3. Change only `$2,500` to `$3,000` in a copy. **Expected outcome:** `source_reference` blocks promotion because the source bytes changed; equal-length offsets do not preserve source identity.
4. Remove one assertion-to-evidence `prov:wasDerivedFrom` link from a candidate fixture. **Expected outcome:** `candidate_evidence` fails before promotion; no new trusted graph is emitted.
5. Add a sixth `.rq` file without a corresponding expectation key. **Expected outcome:** `query_expectation` fails because query files and expectation keys differ; the recorded five-query result does not cover the new query.

## Summary

- The 922-code-point source supplies prose, table structure, USD context, reading notes, and an ontology gap; its first 618 code points contain the core evidence-bearing prefix.
- P-001–P-005 distinguish grants, limit exceptions, table benefits, and policy exclusions.
- Five companion queries pin exact graphs, columns, rows, evidence lineage, and the candidate review outcome.
- `verification.json` records the preserved execution and six tests; expectations and syntax checks are not runs.
- Offline controls and synthetic data bound risk but never authorize real claim decisions.

## References

- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, §§1.6 and 4. https://www.w3.org/TR/rdf11-concepts/
- **[STD-SKOS]** W3C, *SKOS Simple Knowledge Organization System Reference*, §§1.3 and 8. https://www.w3.org/TR/skos-reference/
- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview (Second Edition)* and linked *OWL 2 Primer*, §2. https://www.w3.org/TR/owl2-overview/ ; https://www.w3.org/TR/owl2-primer/
- **[STD-SPARQL]** W3C, *SPARQL 1.1 Query Language*, especially §§13–16. https://www.w3.org/TR/sparql11-query/
- **[STD-SHACL]** W3C, *Shapes Constraint Language (SHACL)*, §§1, 3, and 4. https://www.w3.org/TR/shacl/
- **[STD-PROV-O]** W3C, *PROV-O: The PROV Ontology*, §§2–3. https://www.w3.org/TR/prov-o/
- **[SYN-KG-GUIDE]** *Ontologies & Knowledge Graphs in Practice*, chapter `ch003`, “Security and governance baseline.” Local source: `synanton/ontology_kg_guide.epub`. **Research synthesis and engineering recommendation**, not implementation evidence.
