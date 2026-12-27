# Volume II Migration Log: Insurance Knowledge Intelligence (IKI)

**Source:** `synanton/ontony`, `docs/books/insurance-knowledge-intelligence/book.md`  
**Source revision:** `fefd14f39fb23385ab80c0dddba63e01ab15c3c9`  
**Source blob SHA-256:** `12a281e6abfd48d5a615a1fb839c8739219d6c20`  
**Target:** `synanton/books`, `books/ontology-kg-in-practice-series/volume-2-synanton/`  
**Inventory basis:** [`source-inventory.md`](source-inventory.md)  
**Scope:** Volume II IKI consolidation only; companion integration (PR #39) and series-wide validation (PR #40) remain separate.

IKI remains an internal product blueprint in Ontony. This migration extracts the neutral insurance application narrative, domain model, evidence/governance boundary, lifecycle/workbench material, worked scenario, and staged implementation guidance into Volume II; it does **not** publish the internal product statement, commercial positioning, expansion roadmap, internal status, or private blueprint details verbatim.

## Disposition legend

| Code | Meaning |
|---|---|
| **MIGRATED** | Unique material was moved into Volume II, usually rewritten to the target's voice, shared contracts, and evidence labels. |
| **CONSOLIDATED** | Source material was merged into an existing Volume II section without copying duplicate prose. |
| **REWRITTEN** | The idea was retained but adapted to the target's contracts/evidence rules/canonical case identity. |
| **REFERENCED** | Only a cross-reference or boundary note remains; source text is not copied into Volume II. |
| **EXCLUDED** | Duplicate, internal-only, stale, or unapproved material is not migrated; retained in Ontony/Git history. |

## Source-section dispositions

### Front matter and Part I — application narrative

| Source section | Disposition | Destination / note |
|---|---|---|
| Title/subtitle/internal status/preface | **EXCLUDED / REFERENCED** | Internal product blueprint retained in Ontony; no IKI preface or internal status published. Volume II Ch22 uses neutral developer-guide framing. |
| Part I intro; §1 The insurance problem | **MIGRATED / REWRITTEN** | Ch22 §1.1–1.3 — business context, reviewable-work-product promise, authority boundary; marketing/product strategy omitted. |
| §1.1 Why insurance is a knowledge-intensive domain | **MIGRATED / REWRITTEN** | Ch22 §1.1 concise business-context questions and cross-document reasoning framing. |
| §1.2 The central failure modes | **MIGRATED** | Ch22 §1.2 failure-mode/required-behavior table. |
| §1.3 The product proposition | **REWRITTEN / RETAINED** | Neutral scope/outcome framing in Ch22 §1.1/§1.3; full internal product proposition retained in Ontony. |
| §2 Initial beachhead: policy and claims intelligence | **MIGRATED / REWRITTEN** | Ch22 §1.1/§1.3 — bounded policy-and-claims first application and workflow boundary. |
| §2.1 Why start here | **CONSOLIDATED** | Ch22 §1.1 rationale; no separate marketing section. |
| §2.2 Primary users | **CONSOLIDATED / RETAINED** | Ch22 §1.3 concise user-role list; full persona/product detail retained in Ontony. |
| §2.3 Initial workflow boundary | **MIGRATED** | Ch22 §1.3 explicit non-goals and authority boundary; cross-ref Volume III for enterprise governance/actions. |
| §3 A representative case: commercial property water damage | **MIGRATED / REWRITTEN** | Ch22 §1.4 + §6 cross-document assembly + §8 answer package; labelled **design-only business-scenario variant** under `scn-v2-iki-warehouse-v1`, not a competing core identity. |
| §3.1 Scenario | **REWRITTEN** | Ch22 §1.4 commercial warehouse scenario with canonical registry IDs `P-100`, `S-100`, `E-17`, `FNOL-900`, `ENG-44`, `EMAIL-31`, `C-900`; distinct from canonical `POL-001` tutorial fixture. |
| §3.2 Questions to resolve | **CONSOLIDATED** | Ch22 §1.4 question list tied to the business-scenario variant. |
| §3.3 Expected result | **MIGRATED / REWRITTEN** | Ch22 §1.4 expected-result table (candidate finding / evidence state / human action) and §8 unresolved location-amendment fragment. |

### Part II — ontology and evidence

| Source section | Disposition | Destination / note |
|---|---|---|
| §4 Insurance ontology: the concepts that matter | **CONSOLIDATED / REWRITTEN** | Ch22 §6 concept families + existing ontology-slice tables; formal standards linked to Volume I, shared terminology reused. |
| §4.1 Model the business, not the document layout | **CONSOLIDATED** | Ch22 §6 (business concepts vs layout/evidence); existing Volume I/II boundaries. |
| §4.1 Contract and product | **MIGRATED / CONSOLIDATED** | Ch22 §6 concept-family table; terms aligned with existing tutorial concepts and registry IDs. |
| §4.1 Risk and exposure | **MIGRATED / CONSOLIDATED** | Ch22 §6 concept-family table; scope-limited to workflow needs. |
| §4.1 Claim and loss | **MIGRATED / CONSOLIDATED** | Ch22 §6 concept-family table + §1.4 claim/loss scenario states. |
| §4.1 Evidence and governance | **CONSOLIDATED** | Ch22 §6 + shared identity/evidence contracts + Ch2/Ch3/Ch16; no duplicate glossary. |
| §4.2 Relationships are first-class | **CONSOLIDATED** | Ch22 §6 existing relationship table/text + cross-document assembly; evidence/provenance required for edges. |
| §4.3 Contractual validity and temporal context | **CONSOLIDATED** | Ch15 temporal authority + Ch22 §1.4/§9 effective-date and observation/valid-time distinction; no duplicate temporal model. |
| §4.4 Epistemic status: what kind of statement is this? | **MIGRATED / CONSOLIDATED** | Added shared domain epistemic qualifiers in `shared/terminology-and-evidence-contract.md`; Ch22 §6 references/maps them instead of creating a parallel definition. |
| §5 Evidence as a first-class object | **CONSOLIDATED** | Ch3/Ch5/Ch6/Ch22 + shared evidence contract; insurance examples only retained. |
| §5.1 The evidence chain | **CONSOLIDATED** | Ch17 evidence-chain lineage + Ch22 §5/§8; no duplicate evidence chain model. |
| §5.2 Assertion envelope | **REWRITTEN / REFERENCED** | Ch22 §4 existing candidate example + shared terminology contract; no second competing assertion schema published. |
| §5.3 Evidence quality dimensions | **CONSOLIDATED** | Ch17 evaluation/evidence checks + shared terminology contract; Ch22 §10 evidence coverage; no duplicate metric definitions. |
| §5.4 Tables and structured schedules | **CONSOLIDATED** | Ch5 table evidence + Ch22 §3 structural record; schedule/limits/deductible examples retained in context only. |

### Part III — processing lifecycle, retrieval, claims workbench

| Source section | Disposition | Destination / note |
|---|---|---|
| §6 The Synanton processing lifecycle | **CONSOLIDATED / REWRITTEN** | Ch2 authoritative authority map + Ch6 stages + Ch22 §1.4/§6/§11; no claim of integrated pipeline. |
| §6.1 Architectural responsibilities | **CONSOLIDATED** | Ch2/Ch22 §11 component responsibility map; cross-ref Volume III/IV boundaries. |
| §6.2 Processing flow | **CONSOLIDATED / REWRITTEN** | Ch22 §11 intended data flow text replaces Mermaid flow with target terminology; Ch6/Ch17 retain stage boundaries. |
| §6.3 Two-stage semantic processing | **MIGRATED / CONSOLIDATED** | Ch6 “Local proposals versus cross-document claim assembly” + Ch22 §6 cross-document assembly. |
| §6.3 Example | **REWRITTEN** | Ch6 abstract policy paragraph example; Ch22 §6 commercial variant assembly labels candidate links and statement types. |
| §7 Retrieval, reasoning and the claims workbench | **CONSOLIDATED** | Ch17 retrieval architecture + Ch22 §7/§8 workbench package; no duplicate retrieval engine design. |
| §7.1 Retrieval must be hybrid | **CONSOLIDATED** | Ch17 hybrid retrieval/eligibility/ranking; added claims-workbench query-pattern table aligned to canonical scenarios. |
| §7.2 Answer structure | **MIGRATED / CONSOLIDATED** | Ch22 §8 “Claims-workbench answer package” eight-part structure; Ch17 evidence chains. |
| §7.3 Example answer fragment | **MIGRATED / REWRITTEN** | Ch22 §8 unresolved location-amendment example using canonical `EMAIL-31`/`S-100` IDs. |

### Part IV — human governance and operational controls

| Source section | Disposition | Destination / note |
|---|---|---|
| §8 Human review, authority and safety | **CONSOLIDATED / REWRITTEN** | Ch7 “Risk-tiered review, corrections, and agent authority” + Ch16 “Application authorization and agent boundaries”; cross-ref Volume III and Volume IV Ch9. |
| §8.1 Risk-tiered workflow | **MIGRATED** | Ch7 risk-tier table (low/moderate/high/critical) with consequence/ambiguity/evidence/reversibility basis. |
| §8.2 Corrections are governed knowledge | **MIGRATED / CONSOLIDATED** | Ch7 append-only correction provenance/curation rules; links to V4 Ch9 review mechanics. |
| §8.3 Authorization and tenant boundaries | **CONSOLIDATED** | Ch16 pre-ranking authorization/lifecycle security + Ch7 application-level controls; Volume III cross-ref. |
| §8.4 Agent boundaries | **MIGRATED / CONSOLIDATED** | Ch7/Ch16 agent may/must-not action list; Volume III owns enterprise governed-action model. |

### Part V — Ontony research program

| Source section | Disposition | Destination / note |
|---|---|---|
| §9 What Ontony contributes | **REFERENCED / REWRITTEN** | Ch19 research-boundary section; Volume IV owns model adaptation/migration detail; Ontony owns full research program. |
| §9.1 The research role | **REFERENCED / REWRITTEN** | Ch19 boundary note; Volume IV Ch1/Ch14 for model lifecycle. |
| §9.2 Existing demonstrated baseline | **CONSOLIDATED / REFERENCED** | Ch19 evidence ledger + Volume IV Ch14 recorded Qwen3-4B case study; no duplicate detailed metrics or generic model-performance claim. |
| §9.3 Task decomposition for IKI | **MIGRATED / CONSOLIDATED** | Ch22 §10 task-portfolio table (document/table/clause/entity/attribute/relation/reference/evidence/conflict/obligation/abstention tasks). |
| §9.4 Evaluation design | **CONSOLIDATED / REWRITTEN** | Ch22 §10 product-oriented measures + Volume IV Ch14 model metrics; shared metric/evidence vocabulary; no duplicate model-evaluation chapter. |
| §9.4 Extraction / Evidence / Ontology and graph / Workflow / Operations subheadings | **CONSOLIDATED** | Ch22 §10 task/product measures; Ch19 evidence ledger; Volume IV Ch14 metrics; shared terminology contract. |
| §9.5 Research sequence | **REFERENCED / RETAINED** | Full research roadmap remains in Ontony; Ch19 boundary summary; Volume IV Ch14 future cycle for model line. |

### Part VI — staged implementation and KPIs

| Source section | Disposition | Destination / note |
|---|---|---|
| §10 A staged implementation plan | **MIGRATED / REWRITTEN** | Ch22 §12 “Staged implementation and exit gates” neutral design-only staging; internal product roadmap retained in Ontony. |
| Stage 0 — Define the demonstrator | **MIGRATED** | Ch22 staged table Stage 0 and exit gate. |
| Stage 1 — Evidence and document foundation | **CONSOLIDATED / MIGRATED** | Ch22 staged table Stage 1 + Ch3/Ch5 contracts. |
| Stage 2 — Policy and claim ontology slice | **CONSOLIDATED / MIGRATED** | Ch22 staged table Stage 2 + §6 concept families; shared contracts. |
| Stage 3 — Semantic extraction and graph assembly | **CONSOLIDATED / MIGRATED** | Ch22 staged table Stage 3 + §6 cross-document assembly; V4 boundary ref. |
| Stage 4 — Claims specialist experience | **MIGRATED / CONSOLIDATED** | Ch22 staged table Stage 4 + §8 workbench answer package; detailed product UX retained in Ontony. |
| Stage 5 — Controlled production integration | **CONSOLIDATED / REWRITTEN** | Ch22 staged table Stage 5 + Ch16/Ch18/Volume III/IV boundaries; no production-readiness claim. |
| §10.1 Product KPIs | **MIGRATED / REWRITTEN** | Ch22 §10 product/workflow measures table with explicit “targets require pilot baseline” caveat. |

### Part VII — worked artifacts, design rules, positioning

| Source section | Disposition | Destination / note |
|---|---|---|
| §11 Example: from documents to a reviewable claim graph | **CONSOLIDATED / REWRITTEN** | Ch22 §1.4/§6/§8 business-scenario variant using registered `scn-v2-iki-warehouse-v1` IDs; no third competing core case identity. |
| §11.1 Source set | **MIGRATED / REWRITTEN** | Ch22 §1.4 registry table + §2 manifest note; added missing canonical `P-100` policy-wording v3 and `EMAIL-31` broker-email records to `identity-registry.json`. |
| §11.2 Local assertions | **CONSOLIDATED** | Ch22 §4/§6 candidate/epistemic examples; shared terminology contract; no duplicate schema. |
| §11.3 Cross-document assembly | **MIGRATED / CONSOLIDATED** | Ch22 §6 cross-document claim assembly list + labelled text graph; GraphLab/ontology-projection chapters referenced. |
| §11.4 Illustrative graph | **REWRITTEN** | Ch22 §6 text graph replaces Mermaid; labels candidate links and assertion types (request/allegation/expert opinion) instead of asserting facts. |
| §12 Design rules and anti-patterns | **CONSOLIDATED** | Ch22 §13 common mistakes + Ch16/Ch17/Ch7 governance/retrieval cautions; unique insurance rules retained where additive. |
| §12.1 Rules | **CONSOLIDATED** | Ch22/Ch7/Ch16 existing rules plus shared contracts; no duplicate checklist. |
| §12.2 Anti-patterns | **CONSOLIDATED** | Ch22 §13 existing anti-patterns + Ch7/Ch16 authority/security cautions; internal phrasing not copied. |
| §13 Positioning and expansion | **RETAINED / EXCLUDED** | Internal product positioning, differentiation claims, expansion roadmap retained in Ontony; not published in Volume II. |
| §13.1 Internal product statement | **EXCLUDED / RETAINED** | Explicitly retained in Ontony internal product blueprint; no marketing statement published. |
| §13.2 What makes the approach distinctive | **REFERENCED / RETAINED** | Architectural distinctions already covered in Ch1/Ch2/Ch16/Ch22; commercial positioning not published. |
| §13.3 Expansion path | **EXCLUDED / RETAINED** | Expansion roadmap retained in Ontony; no cross-volume expansion promises published. |
| Conclusion — The right first promise | **EXCLUDED / RETAINED** | Internal product narrative retained in Ontony; neutral first-workflow promise appears in Ch22 §1.1/§1.3. |
| Appendix A — Glossary | **CONSOLIDATED** | Shared terminology/evidence contract (including domain epistemic qualifiers) + existing Volume II terms; no duplicate IKI glossary. |
| Appendix B — Research and implementation references | **EXCLUDED / RETAINED** | Internal repository/path references retained in Ontony; public references use pinned sources/catalogue only. |

## Migration and regression checks

- **Identity consistency:** IKI examples use registered `scn-v2-iki-warehouse-v1` IDs (`P-100`, `S-100`, `E-17`, `FNOL-900`, `ENG-44`, `EMAIL-31`, `C-900`); qualified references are used where local labels collide (`E-17`). `publishers/tests/test_volume2_iki_migration.py` verifies registry coverage and Chapter 22 usage.
- **Evidence consistency:** shared terminology contract now defines domain epistemic qualifiers (`alleged`, `observed`, `asserted`, `expert_opinion`, `contractual_text`, `derived`, `reviewed`, `accepted_for_workflow`, `disputed`, `unknown`) as qualifiers distinct from candidate/accepted lifecycle and validation; Volume II references the shared contract rather than defining a parallel taxonomy.
- **Chapter ownership:** Ch22 owns application/developer-case narrative and workbench package; Ch7 owns HITL/authority governance; Ch16 owns derived-knowledge/application security; Ch17 owns retrieval/fusion mechanics; Ch19 owns experimental evidence ledger; Ch6 owns proposal/interpretation separation; Volume IV owns model adaptation/SLM experiments; Volume III owns enterprise context and governed agent actions.
- **Cross-volume references:** Ch22 links shared identity/terminology contracts and Volume III; Ch7/Ch16 link Volume III; Ch19 links Volume IV ownership boundary; new relative targets exist in the repository.
- **Publication boundary:** internal IKI product statement, positioning/differentiation claims, expansion path, internal status/preface, detailed roadmap, and repository path list are retained in Ontony; the migration log records them as `EXCLUDED`/`RETAINED`.
- **Traceability:** the source revision/blob hash above, this section table, and `source-inventory.md` preserve the source-section mapping after the IKI entry point is deprecated.
