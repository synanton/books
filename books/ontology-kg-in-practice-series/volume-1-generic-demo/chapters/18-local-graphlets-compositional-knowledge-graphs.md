# From Local Graphlets to Compositional Knowledge Graphs

> **Research synthesis and engineering design proposal.** This chapter connects sentence-level semantic representation, document-level graph construction, graph alignment, and ontology-guided knowledge integration. The cited papers establish important components of the approach; they do not establish that the exact evidence-first, ontology-governed architecture proposed here is universally optimal. Treat its benefits as hypotheses to test.

## Learning objectives

After this chapter, you should be able to:

- explain why extracting one complete graph from a long document can be harder to control than extracting local semantic structures;
- describe AMR, DocAMR, UMR, CALAMR, and document-level relation extraction, and identify what each contributes;
- define a small, evidence-bearing graphlet contract for a sentence, table row, or document fragment;
- distinguish local mention identity from global entity identity;
- compose graphlets without losing contradictory claims, provenance, modality, or uncertainty;
- identify which integration operations should be deterministic; and
- design an experiment comparing direct graph generation with graphlet extraction followed by ontology-guided composition.

## 1. The central idea: process a stream of graphlets

A document is not a single indivisible semantic object. It is a sequence of sentences, table rows, captions, footnotes, and other fragments. Each fragment may express a small number of entities, attributes, events, and relationships. A model can interpret each fragment locally, producing a small graph with explicit links back to the source. A second process can then connect those local graphs into a document- or corpus-level knowledge graph.

This resembles a two-stage perception pipeline: local observations are produced first; a later integration stage relates observations, resolves identity, and builds a coherent global representation. The analogy is architectural, not a claim that language understanding is identical to computer vision or OCR.

The key shift is from treating the model's output as one large graph to treating it as a **stream of small, independently inspectable, evidence-bearing graphlets**.

### 1.1 Why not generate the whole graph at once?

Whole-document generation asks one model call (or one long generation) to perform several coupled tasks:

1. identify entities and events across the document;
2. interpret local statements and their qualifiers;
3. resolve names, pronouns, aliases, and repeated mentions;
4. connect evidence distributed across distant fragments;
5. map source relations to a domain ontology;
6. reconcile statements that disagree or refer to different times; and
7. emit a structurally valid graph with complete provenance.

A failure in one task can contaminate the final result. A model may merge two people because their names are similar, treat a reported claim as a fact, or silently choose one of two conflicting values. The final graph may look coherent while hiding those decisions.

Local graphlets narrow the extraction task. A fragment-level model needs to represent what that fragment says, not decide every global identity or ontology question. The integration stage receives explicit candidate structures and can apply consistent rules across the entire stream.

This does not make extraction errors disappear. A wrong local graphlet can still propagate. The benefit is that the error has a smaller scope, an identifiable source location, and a replaceable unit of processing.

### 1.2 What counts as a graphlet?

A graphlet is a bounded semantic graph extracted from one source fragment. The fragment may be:

- one sentence or a short passage;
- one table row, including its relevant headers and footnotes;
- one form section;
- one caption or diagram region; or
- a small group of fragments when their meaning depends on shared local context.

A graphlet is not necessarily a complete ontology instance. Its nodes may be local mentions rather than globally identified entities. Its edges are source-grounded claims, not automatically accepted domain facts.

A useful rule is: **keep the extraction unit small enough to inspect, but large enough to preserve the context needed to interpret it.**

## 2. What the research contributes

The idea of composing local semantic graphs is not new. Several research lines provide important precedents. They solve related but distinct problems; understanding those differences helps avoid overstating novelty.

### 2.1 AMR: a graph for the meaning of a sentence

Abstract Meaning Representation (AMR) represents a sentence as a rooted, labeled graph. Nodes represent concepts, predicates, or entities; labeled edges represent semantic roles and relations. AMR is useful because it represents meaning structurally rather than as a flat sequence of words.

For example, the sentence:

> “Mira approved the claim.”

can be represented schematically as:

~~~text
(approve-01
  :ARG0 (person :name "Mira")
  :ARG1 (claim))
~~~

The predicate is the event; its arguments identify the approver and the object approved. The notation above is a teaching simplification, not a complete AMR annotation.

**What AMR contributes:** a compact, sentence-level semantic graph that can serve as a local representation.

**What AMR does not solve by itself:** global identity across documents, domain-specific ontology acceptance, source governance, or the preservation of every application-specific evidence requirement. AMR is a semantic representation, not a complete enterprise knowledge-governance architecture.

### 2.2 DocAMR: composing sentence graphs at document level

Naseem et al. introduce DocAMR to represent the meaning of a multi-sentence document in a unified graph. Their work uses coreference annotations to connect mentions that refer to the same entity or event. A central design concern is avoiding two opposite mistakes:

- **Over-merging:** combining distinct concepts or mentions too aggressively, losing distinctions.
- **Under-merging:** leaving coreferent mentions disconnected, producing an incoherent document graph.

Their approach introduces explicit coreference-entity nodes and connects participating mentions to those nodes. The paper also addresses evaluation of document-level graphs and describes a pipeline combining sentence AMR parsing with coreference resolution [RES-DOCAMR-2022].

**Why it matters here:** DocAMR demonstrates that sentence graphs can be building blocks for a document-level representation, and that the merge policy is a semantic design decision rather than a trivial graph-union operation.

**Important boundary:** DocAMR's coreference mechanism is not equivalent to a general-purpose entity-resolution policy for enterprise data. It does not by itself decide whether two records satisfy a domain identity rule, whether an assertion is accepted under an ontology, or how contradictory evidence should be governed.

### 2.3 UMR: separate sentence meaning from document-level relations

Uniform Meaning Representation (UMR) extends the representational scope beyond individual sentences. It adds document-level phenomena such as coreference, modality, and temporal dependencies. Chun and Xue describe a pipelined approach that obtains sentence graphs and document-level structures through two tracks, then combines them using alignments [RES-UMR-PIPELINE-2024].

**Why it matters:** UMR makes clear that sentence meaning and cross-sentence relations are related but distinct structures. A system can construct local sentence graphs and separately represent dependencies that only become visible at document scope.

**Design lesson:** do not force every cross-fragment relation into the local graphlet. Represent local assertions locally, and maintain explicit integration links for identity, time, modality, attribution, and other document-level phenomena.

### 2.4 CALAMR: alignment is part of graph composition

Landes and Di Eugenio's CALAMR method uses sentence AMR graphs as building blocks and constructs larger graph structures through iterative alignment. It creates alignment graphs between components and uses a flow-based method to quantify correspondence between graph fragments [RES-CALAMR-2024].

**Why it matters:** composition needs more than placing two graphs next to each other. A system must determine which nodes or substructures correspond, which parts are shared, and which remain distinct. Alignment can be represented explicitly and inspected.

**Boundary:** CALAMR is designed around AMR graph alignment and summarization evaluation. It is not a complete ontology-guided knowledge integration or provenance-governance solution. Its alignment ideas are useful inspiration, not a drop-in enterprise entity-resolution engine.

### 2.5 Mention-level and entity-level graphs

Zeng et al.'s Graph Aggregation-and-Inference Network (GAIN) constructs two graph views for document-level relation extraction: a heterogeneous mention-level graph and an entity-level graph. The mention graph captures interactions among mentions; the entity graph aggregates mentions believed to refer to the same entities and supports path-based reasoning [RES-GAIN-2020].

**Why it matters:** the work gives a concrete precedent for preserving mention-level evidence while reasoning over a more consolidated entity-level structure.

**Design lesson:** keep the original mention and assertion nodes available after identity resolution. A canonical entity should link to its mentions; it should not erase them.

### 2.6 Comparing the research lines

| Work | Local representation | Cross-fragment operation | Useful lesson | Boundary |
|---|---|---|---|---|
| AMR | Sentence semantic graph | Not its primary scope | Represent sentence meaning as a graph | Does not provide enterprise governance |
| DocAMR | Sentence AMR graphs | Coreference-aware document graph | Avoid over-merging and under-merging | Coreference is narrower than domain identity |
| UMR | Sentence graphs plus document structures | Coreference, modality, temporal/document relations | Keep sentence and document layers distinct | Formalism and parsing task are specialized |
| CALAMR | Sentence AMR components | Explicit graph alignment and iterative composition | Make correspondences inspectable | Focuses on AMR alignment and summarization |
| GAIN | Mention-level and entity-level graphs | Mention aggregation and path reasoning | Preserve mentions while reasoning over entities | Task-specific relation extraction model |

Together, these papers support the feasibility and importance of local semantic graphs, cross-sentence links, graph alignment, and separate mention/entity representations. They do **not** prove that every domain should use AMR, that graphlet extraction is always more accurate, or that a deterministic ontology integrator will outperform all learned alternatives.

### 2.7 Semantic table understanding: classify before constructing

A table is not self-describing. Its headers and cell values provide important evidence, but the table's meaning may depend on the document title, section heading, caption, footnotes, and nearby prose. The same apparent schema can represent different real-world structures in different contexts. A robust document pipeline should therefore identify a table's semantic role before selecting a graph or extraction procedure.

This is a distinct task from extracting relationships once a table has already been identified as genealogical. It is also distinct from semantic table annotation: annotating a column as a person, date, or property is useful, but it does not necessarily determine whether the table should become a family graph, an organizational graph, a financial report, or no graph at all.

Several research lines support this separation:

- **Semantic Table Interpretation (STI) survey [RES-STI-SURVEY-2023].** Liu et al. survey the tasks involved in interpreting tables against semantic artifacts such as ontologies and knowledge graphs. Their taxonomy highlights the heterogeneity of table types and separates several annotation tasks. The practical lesson is that "understand this table" is not one operation: table type, column meaning, entity linking, and relation/property interpretation are related but distinct decisions.
- **TableMiner+ [RES-TABLEMINER-2017].** Zhang shows how context both inside and outside a table can improve semantic interpretation. Out-of-table context includes page titles, captions, and surrounding paragraphs. The paper's example of an ambiguous "Title" header illustrates why headers alone can be misleading: repeated mentions of a topic such as "film" in the surrounding page can reveal the intended meaning. TableMiner+ also uses incremental inference, refining preliminary annotations as more table evidence becomes available.
- **TURL [RES-TURL-2021].** Deng et al. apply pretraining and fine-tuning to relational tables using a structure-aware Transformer that models row/column organization and a masked-entity-recovery objective. Its evaluation across multiple table-understanding tasks supports the feasibility of adapting pretrained models to tabular semantics. Its scope is relational Web tables; it does not, by itself, solve document-level enterprise routing or choose an application's graph builder.
- **LinkingPark [RES-LINKINGPARK-2022].** Chen et al. present a modular table-to-knowledge-graph annotation system covering cell-to-entity annotation, column-type annotation, and column-property annotation. These are useful semantic signals for a downstream router, but annotation is not the same as deciding whether a table should be processed as genealogy or ignored.
- **DoTabler [RES-DOTABLER-2026].** Li, Dong, and Wong study table-centric semantic parsing of documents, explicitly linking tables with relevant contextual segments. This is especially relevant to PDF and enterprise-document settings where the meaning of a table may be distributed across surrounding paragraphs rather than contained in its cells.

Taken together, these works motivate a context bundle for each table:

1. document title and document type;
2. section heading and subsection labels;
3. table caption, title, and footnotes;
4. column headers and representative rows;
5. nearby paragraphs that describe, qualify, or introduce the table; and
6. stable source coordinates linking every item back to the document revision and page/table location.

The context window should be bounded and source-addressable. It should include enough surrounding material to disambiguate the table without turning the classifier into an unconstrained whole-document summarizer.

### 2.8 Example: identical-looking tables can require different structures

Consider tables with similar columns:

| Name | Related person | Relationship |
|---|---|---|
| Elena Petrov | Noah Petrov | Parent |

The row alone does not establish what kind of relationship is being recorded. Context changes the interpretation:

| Document / section context | Semantic interpretation | Routing decision |
|---|---|---|
| Family archive / "Lineage records" | Family relationship | Genealogy handler |
| Corporate history / "Executive succession" | Predecessor-successor relationship | Succession handler |
| Employee handbook / "Reporting relationships" | Manager-report relationship | Organization handler |
| Case study / "Example relationship schema" | Illustrative example, not source records | Ignore or reference handler |
| Missing title, section, and explanatory text | Insufficient context | Unknown / abstain |

A second example shows why not every table should produce a graph:

| Context | Table | Appropriate outcome |
|---|---|---|
| Annual financial report | Year, Revenue, Expenses | Financial structure or analytical handler |
| Asset register | Asset ID, Location, Value | Inventory/asset handler |
| Document appendix | Abbreviations and definitions | Reference; normally no graph |
| Unlabeled two-column list | Name, Value | Unknown until context is available |

The intended result is not "extract as many edges as possible." It is "select the right interpretation and processing contract, or decline to process the table."

### 2.9 Semantic routing before graphlet extraction

The proposed pipeline adds a routing decision before local graphlets are produced:

~~~text
Document revision
      |
      v
Table + bounded document context
      |
      v
Semantic table classifier
      |
      +---- genealogy ------> genealogy graphlet extractor
      |
      +---- organization ---> organization graphlet extractor
      |
      +---- ownership ------> ownership graphlet extractor
      |
      +---- events ---------> event graphlet extractor
      |
      +---- reference ------> no graph / reference index
      |
      +---- irrelevant -----> ignore
      |
      +---- unknown --------> abstain
      |
      +---- unsupported ----> report missing handler
                                  |
                                  v
                         evidence-bearing graphlets
                                  |
                                  v
                       ontology-guided composition
                                  |
                                  v
                       validated domain projection
~~~

The classifier should emit a typed routing proposal, not executable code or an arbitrary graph schema. A versioned Structure Registry maps supported semantic types to registered structure contracts and handlers. The registry validates the selected handler key; the model cannot invent a handler.

Keep three negative outcomes distinct:

- **Irrelevant:** the table is understood but does not warrant structural processing.
- **Unknown:** available evidence does not establish the table's meaning; abstain.
- **Unsupported:** the table has meaningful structure, but no registered handler exists.

A routing result should cite the evidence that supports its classification. Confidence may be logged for evaluation, but it is not evidence and must not override an unknown or unsupported outcome. Only after a table is routed to a supported handler should that handler emit local graphlets under the common evidence-bearing contract described in this chapter.

This design also creates a clean evaluation boundary: table classification and handler selection are measured separately from graphlet extraction, identity resolution, and graph composition. A genealogy extraction benchmark cannot, by itself, establish that a model can distinguish genealogy tables from corporate succession, organization charts, financial summaries, or irrelevant appendices.

## 3. Proposed architecture: a graphlet stream and an integration engine

The proposed architecture has two principal stages. The first converts source fragments into local semantic observations. The second composes those observations under a target ontology and an explicit identity/evidence policy.

![Graphlet stream and ontology-guided composition](../../shared/diagrams/build/graphlet-stream-composition.svg)

### Stage 1 — local graphlet extraction

For each fragment, an extractor produces:

- local nodes for entity, event, value, and concept mentions;
- typed edges describing what the fragment asserts;
- source coordinates and exact evidence spans;
- assertion polarity and modality;
- attribution, time, and context when present;
- candidate identity links, not unreviewed global merges; and
- uncertainty and abstention reasons.

The extractor may be a general LLM, a fine-tuned SLM, a specialized model, or a deterministic parser for a known format. The architecture does not require one model family. Different fragment types can use different extractors as long as they emit the same graphlet contract.

### Stage 2 — ontology-guided graph composition

The integration engine consumes graphlets and performs controlled operations:

1. validate graphlet structure and evidence coordinates;
2. create or update mention and observation records;
3. generate candidate identity links;
4. accept, reject, or defer identity decisions under a policy;
5. map local relation labels to ontology properties;
6. preserve assertion context, time, modality, and attribution;
7. detect incompatible claims without deleting either one;
8. apply ontology constraints and deterministic graph rules; and
9. publish a versioned projection of accepted assertions.

The ontology guides relation interpretation and validation. It must not be used to manufacture missing evidence. If a source says “Alex is listed as a parent” but does not establish whether the relation is biological, adoptive, or legal, the integrator should preserve that distinction as unresolved rather than select the most common relation.

## 4. A graphlet contract

A shared graphlet envelope makes outputs from different extractors composable. The contract should be small and stable; domain-specific node and relation vocabularies can be versioned separately.

A graphlet should contain at least:

| Field | Meaning |
|---|---|
| `graphlet_id` | Stable identifier for this extraction result |
| `source_ref` | Document revision and fragment coordinates |
| `contract_version` | Version of the graphlet schema |
| `nodes` | Local entity, event, value, and concept mentions |
| `edges` | Local source-grounded claims |
| `evidence` | Exact spans, cells, or source locations supporting claims |
| `context` | Time, speaker, attribution, scope, and other qualifiers |
| `epistemic_status` | Asserted, denied, uncertain, reported, hypothetical, or unknown |
| `identity_candidates` | Possible cross-fragment correspondences, with rationale |
| `extraction_status` | Complete, partial, ambiguous, or abstained |

### 4.1 Sample graphlet

Consider this synthetic sentence:

> “On 12 March, Elena said that Noah is her father.”

A local graphlet could be:

~~~json
{
  "contract_version": "graphlet-0.1",
  "graphlet_id": "doc-42:s17",
  "source_ref": {
    "document_id": "doc-42",
    "revision_id": "rev-3",
    "fragment_id": "sentence-17",
    "char_start": 418,
    "char_end": 472
  },
  "nodes": [
    {"id": "m1", "kind": "person_mention", "surface": "Elena"},
    {"id": "m2", "kind": "person_mention", "surface": "Noah"},
    {"id": "e1", "kind": "speech_event", "surface": "said"},
    {"id": "t1", "kind": "date", "value": "2026-03-12"}
  ],
  "edges": [
    {"id": "r1", "source": "e1", "relation": "speaker", "target": "m1"},
    {"id": "r2", "source": "m1", "relation": "reported_parent_of", "target": "m2"}
  ],
  "claims": [
    {
      "claim_id": "c1",
      "subject": "m1",
      "predicate": "reported_parent_of",
      "object": "m2",
      "polarity": "positive",
      "modality": "reported",
      "attribution": "e1",
      "valid_time": "2026-03-12",
      "evidence": [
        {"source_ref": "doc-42:rev-3:sentence-17", "quote": "Noah is her father"}
      ],
      "status": "observation"
    }
  ],
  "identity_candidates": [],
  "extraction_status": "complete"
}
~~~

This is a conceptual example, not a production schema or a claim that the source proves biological parentage. The predicate is deliberately reported and provisional. The graphlet records what the speaker said; the domain integration policy decides how that reported assertion may be interpreted.

### 4.2 Keep mention identity local

The identifiers `m1` and `m2` identify mentions in this graphlet. They are not global person IDs. A later sentence might mention “E. Petrov,” “Elena,” or “the applicant.” Whether those mentions refer to the same person is an integration decision supported by evidence and policy.

This separation prevents a local extractor from accidentally making a global identity commitment based on a single fragment.

## 5. Composition: from observations to a coherent graph

Graph composition should be explicit, incremental, and reversible. A robust design keeps three connected layers rather than collapsing everything into one graph.

![Observation, identity, and canonical domain graph layers](../../shared/diagrams/build/graphlet-three-layers.svg)

### 5.1 Observation graph: what the sources say

The observation graph stores graphlets, mentions, and claims as extracted. It is append-oriented: a corrected extraction creates a new version or superseding record rather than silently overwriting the original observation.

This layer answers: **Which fragment asserted what, and under what context?**

### 5.2 Identity graph: which mentions may refer to the same thing?

The identity graph represents candidate and accepted correspondences between mentions. Useful statuses include:

- `confirmed_same`;
- `possible_same`;
- `confirmed_different`; and
- `unresolved`.

An identity decision should record the evidence, policy, and version that produced it. Similar names, shared addresses, or model agreement can generate candidates, but they are not automatically proof of identity.

This layer answers: **Which mentions are believed to denote the same entity, and why?**

### 5.3 Canonical domain graph: which claims are accepted?

The canonical domain graph contains ontology-aligned assertions accepted under a defined policy. It refers back to observation and identity records so that each accepted edge can be traced to its evidence.

This layer answers: **Which domain assertions are currently accepted, under which ontology and policy version?**

The layers should be connected, not confused. A reported statement can exist in the observation graph without being accepted as a fact in the canonical graph. A possible identity link can exist without merging the corresponding people.

## 6. Worked example: composing evidence across fragments

Consider three synthetic fragments from an insurance policy. They are deliberately short so that the integration decisions are visible.

**Fragment A**

> “The policyholder is Elena Petrov.”

**Fragment B**

> “Elena’s emergency repair benefit is limited to €5,000 per occurrence.”

**Fragment C**

> “The €5,000 limit applies to each covered incident, not to each invoice.”

Each fragment produces a local graphlet. The first establishes a policyholder mention. The second links a named person mention to a benefit and a monetary limit. The third qualifies the scope of that limit.

### 6.1 Local graphlets

A compact view of the extracted claims:

| Graphlet | Local nodes | Local claim | Evidence |
|---|---|---|---|
| A | `mA1: Elena Petrov`, `mA2: policyholder` | `mA1 hasRole mA2` | “policyholder is Elena Petrov” |
| B | `mB1: Elena`, `b1: emergency repair benefit`, `v1: EUR 5000` | `mB1 hasBenefit b1`; `b1 hasLimit v1` | “Elena’s emergency repair benefit is limited to €5,000” |
| C | `v2: EUR 5000`, `s1: per covered incident` | `v2 hasScope s1` | “applies to each covered incident” |

Notice that the local identifiers are different. The integrator must not assume `mA1` and `mB1` are the same entity merely because one is a shortened name. It creates an identity candidate, evaluates the evidence and applicable policy, then records the decision.

### 6.2 Candidate alignment and integration

~~~text
Graphlet A             Graphlet B              Graphlet C
Elena Petrov           Elena                   EUR 5,000
policyholder           emergency benefit       per incident
     |                       |                       |
     +---- identity? --------+                       |
                             +---- same limit? ------+
                                      |
                                      v
                         Ontology-guided integration
                                      |
                                      v
                         Accepted policy assertions
~~~

Two alignments are needed:

1. `Elena Petrov` and `Elena` may be the same person. The policy's local context and additional source evidence can support that decision.
2. The amount in Fragment C is likely the limit introduced in Fragment B. The matching value alone is not always enough; document structure and scope must also support the link.

After alignment, the canonical graph can represent:

- Elena Petrov has role Policyholder;
- Policyholder has EmergencyRepairBenefit;
- EmergencyRepairBenefit has monetary limit EUR 5,000;
- the limit has scope CoveredIncident.

The accepted assertions retain links to all three fragments. If a later endorsement changes the limit to €6,000, the system adds a temporally qualified assertion and applies the policy's versioning rules; it does not erase the earlier evidence.

### 6.3 What happens when evidence conflicts?

Suppose a fourth fragment says:

> “The emergency repair benefit is limited to €4,000 per occurrence.”

The system should not silently overwrite €5,000 with €4,000 or average the values. It should retain both claims with their source references and determine whether they apply to different policy revisions, jurisdictions, dates, or benefit variants. If the context does not resolve the disagreement, the conflict remains explicit.

This is the difference between graph union and governed graph composition. Union combines nodes and edges. Governed composition also evaluates identity, scope, time, evidence, and acceptance policy.

## 7. Deterministic integration and ontology alignment

A language model can propose graphlets, candidate correspondences, and relation mappings. A deterministic engine should own operations whose rules can be specified and tested exactly.

| Operation | Suggested owner | Reason |
|---|---|---|
| Fragment extraction and local semantic interpretation | Model or specialized parser | Contextual language understanding |
| Candidate entity matching | Model/ranker plus deterministic features | Candidate generation is uncertain |
| Identity acceptance | Policy engine or reviewed workflow | Requires explicit thresholds and evidence |
| Relation mapping proposal | Model with retrieved ontology context | Semantic mapping can require context |
| Mapping validation | Deterministic validator | Vocabulary and domain/range rules are exact |
| Graph merge and ID integrity | Deterministic engine | Must be reproducible |
| Conflict detection | Deterministic rules plus semantic review where needed | Exact contradictions and contextual conflicts differ |
| Provenance attachment | Deterministic engine | Every accepted edge needs traceable evidence |
| Graph traversal, counts, and projections | Deterministic engine | Exact algorithms should not be delegated to free-form generation |

Ontology alignment should map a local relation such as `reported_parent_of` to an ontology property only when the relation's meaning and evidence support that mapping. A reported or uncertain claim may map to an observation predicate, not directly to an accepted `hasParent` edge.

### 7.1 Incremental processing and replay

A graphlet stream can be processed incrementally:

~~~text
source fragments
      |
      v
graphlet extraction ---> immutable graphlet store
                                |
                                v
                     integration event stream
                                |
                 +--------------+--------------+
                 |              |              |
                 v              v              v
             identity       ontology        conflict
             decisions      mappings        checks
                 |              |              |
                 +--------------+--------------+
                                |
                                v
                     versioned canonical graph
                                |
                                v
                     query / projection / API
~~~

Each graphlet should be independently validated and stored with its source revision and contract version. The integration process should be replayable: given the same graphlets, ontology version, identity policy, and integration software version, it should produce the same result or a documented, versioned change.

This supports several useful operations:

- **Reprocessing:** replace one failed graphlet without re-extracting the entire document.
- **Ontology migration:** replay graphlets against a new ontology mapping while preserving original observations.
- **Audit:** explain which fragments support an accepted edge.
- **Conflict repair:** reconsider a conflict after new evidence arrives.
- **Comparison:** run two integration policies against the same immutable graphlet stream.

A replay must record its inputs and software/policy versions. Determinism is a property of the specified integration contract, not a promise that every upstream model extraction will be deterministic.

## 8. Evaluation: does the graphlet stream actually help?

The architecture should be evaluated against direct graph generation rather than assumed to be superior.

| Arm | Architecture | Question |
|---|---|---|
| A — Direct | Whole document → model → final graph | Baseline end-to-end performance |
| B — Local graphs | Fragments → graphlets → deterministic composition | Does decomposition improve inspectability and integration quality? |
| C — Ontology-aware graphlets | Fragments + bounded ontology context → graphlets → deterministic composition | Does ontology context improve local relation typing? |
| D — Fine-tuned graphlet extractor | Fine-tuned SLM → graphlets → same integration engine | Does specialization improve graphlet quality or cost? |

Keep the source documents, ontology, evidence rules, and evaluation split identical. Compare both equal-example and equal-compute budgets because graphlet extraction may require more model calls.

Measure:

- local node and edge precision/recall;
- exact evidence-span and source-coordinate accuracy;
- mention-to-entity resolution precision/recall;
- relation mapping accuracy;
- conflict detection and preservation;
- modality, polarity, and temporal qualifier accuracy;
- ontology constraint violations;
- accepted-edge precision and recall;
- provenance completeness;
- replay consistency;
- latency, token usage, and total cost; and
- the ability to replace or reprocess one graphlet without corrupting unrelated graph state.

Use document- or case-family-disjoint splits. Do not let graphlets from the same underlying case leak across train and test partitions. Report performance separately for local extraction and global composition; otherwise an integration improvement can conceal a weak extractor, or vice versa.

Useful ablations include removing source evidence, removing identity status, merging mentions eagerly, omitting ontology context, and replacing deterministic composition with a model-generated final graph. These reveal which safeguards actually contribute to quality.

## 9. Practical implementation sequence

A small prototype is enough to test the architecture:

1. Choose one bounded domain and one source type.
2. Define a versioned graphlet contract with local mention IDs and evidence coordinates.
3. Extract graphlets independently from fragments; retain raw model outputs.
4. Validate graphlet structure and evidence references deterministically.
5. Implement an observation store before implementing global entity merging.
6. Add candidate identity links with explicit statuses and evidence.
7. Add ontology relation mapping and constraint validation.
8. Preserve contradictory claims and qualifiers rather than overwriting them.
9. Build a deterministic graph projection and replay the same stream under a second policy version.
10. Compare against direct whole-document graph generation on held-out cases.

For a genealogy prototype, each sentence or table row can produce a graphlet containing person mentions and candidate family relationships. A deterministic integration function then resolves supported identities, applies the genealogy ontology, preserves ambiguous parent roles, and constructs the final family graph. The model should not be asked to invent missing ancestors or to decide unresolved identity solely from plausibility.

## 10. Common mistakes and trade-offs

- **Calling graph union composition.** A union operation does not resolve identity, scope, time, or conflicting claims. Make those decisions explicit.
- **Treating local IDs as global entity IDs.** A mention identifier belongs to its source fragment until an identity decision links it to a canonical entity.
- **Merging on name similarity alone.** Similarity is candidate evidence, not proof. Preserve unresolved and confirmed-different outcomes.
- **Discarding evidence after extraction.** Every graphlet edge should retain source coordinates and the exact supporting fragment.
- **Treating reported claims as accepted facts.** Preserve attribution, polarity, modality, and uncertainty.
- **Letting ontology constraints manufacture facts.** Constraints validate or reject proposals; they do not supply missing source evidence.
- **Assuming more graphlets always help.** Very small fragments may lose context; very large fragments recreate the original long-document problem. Choose boundaries empirically.
- **Assuming deterministic integration guarantees semantic correctness.** Determinism guarantees repeatability under a contract, not that the contract or upstream interpretation is true.

## 11. Summary

Sentence-level semantic graphs, document-level coreference, graph alignment, and mention/entity graph reasoning all have substantial research precedents. AMR provides a local semantic graph; DocAMR and UMR address cross-sentence composition; CALAMR makes graph alignment explicit; and GAIN demonstrates separate mention- and entity-level reasoning.

The proposed architecture combines these lessons into an evidence-first engineering pattern: **extract small local graphlets, preserve them immutably, resolve identity separately, and compose ontology-aligned assertions through deterministic, replayable integration.**

The potentially distinctive contribution is not the basic idea of building a document graph from sentence graphs. It is the explicit reusable graphlet-stream contract, the separation of observation, identity, and accepted domain knowledge, and the use of ontology-governed integration with evidence and conflict preservation. Whether this architecture improves accuracy, sample efficiency, cost, or maintainability must be established by controlled experiments.

## Exercises

1. **Draw a graphlet.** Convert “The insurer approved the repair on 4 May” into a local graphlet.  
   **Expected outcome:** an approval event, insurer and repair mentions, a date, and source evidence; no unsupported claim about payment.
2. **Separate mention from entity.** Two fragments mention “Elena Petrov” and “Elena.”  
   **Expected outcome:** distinct local mention IDs plus a candidate identity link, not an immediate destructive merge.
3. **Preserve modality.** One sentence reports “Noah may be Elena's father”; another states “Noah is Elena's legal guardian.”  
   **Expected outcome:** two claims with different modality and relation semantics; no automatic equivalence.
4. **Compose a conflict.** Two policy fragments assign different limits to the same benefit.  
   **Expected outcome:** both evidence-backed claims remain available until revision, scope, or temporal context resolves the difference.
5. **Design a fair experiment.** Compare direct extraction with graphlet extraction and deterministic composition.  
   **Expected outcome:** identical case-family splits, stage-level metrics, equal-example and equal-compute comparisons, and explicit cost accounting.

## References

- **[RES-AMR-2013]** Banarescu, L., et al. (2013). “Abstract Meaning Representation for Sembanking.” *Linguistic Annotation Workshop*, 178–186. [ACL Anthology](https://aclanthology.org/W13-2322/). Foundational description of AMR; the representation was introduced in the 2013 paper.
- **[RES-DOCAMR-2022]** Naseem, T., Blodgett, A., Kumaravel, S., O’Gorman, T., Lee, Y.-S., Flanigan, J., Astudillo, R., Florian, R., Roukos, S., and Schneider, N. (2022). “DocAMR: Multi-Sentence AMR Representation and Evaluation.” *NAACL-HLT 2022*, 3496–3505. [https://aclanthology.org/2022.naacl-main.256/](https://aclanthology.org/2022.naacl-main.256/).
- **[RES-UMR-PIPELINE-2024]** Chun, J. and Xue, N. (2024). “Uniform Meaning Representation Parsing as a Pipelined Approach.” *TextGraphs-17*, 40–52. [https://aclanthology.org/2024.textgraphs-1.3/](https://aclanthology.org/2024.textgraphs-1.3/).
- **[RES-CALAMR-2024]** Landes, P. and Di Eugenio, B. (2024). “CALAMR: Component ALignment for Abstract Meaning Representation.” *LREC-COLING 2024*, 2622–2637. [https://aclanthology.org/2024.lrec-main.236/](https://aclanthology.org/2024.lrec-main.236/).
- **[RES-GAIN-2020]** Zeng, S., Xu, R., Chang, B., and Li, L. (2020). “Double Graph Based Reasoning for Document-level Relation Extraction.” *EMNLP 2020*, 1630–1640. [https://aclanthology.org/2020.emnlp-main.127/](https://aclanthology.org/2020.emnlp-main.127/).
- **[RES-STI-SURVEY-2023]** Liu, J., Chabot, Y., Troncy, R., Huynh, V.-P., Labbé, T., and Monnin, P. (2023). “From tabular data to knowledge graphs: A survey of semantic table interpretation tasks and methods.” *Journal of Web Semantics*, article 100761. [https://doi.org/10.1016/j.websem.2022.100761](https://doi.org/10.1016/j.websem.2022.100761).
- **[RES-TABLEMINER-2017]** Zhang, Z. (2017). “Effective and efficient Semantic Table Interpretation using TableMiner+.” *Semantic Web*, 8(6), 921–957. [https://doi.org/10.3233/SW-160242](https://doi.org/10.3233/SW-160242).
- **[RES-TURL-2021]** Deng, X., Sun, H., Lees, A., Wu, Y., and Yu, C. (2021). “TURL: Table Understanding through Representation Learning.” *Proceedings of the VLDB Endowment*, 14(3), 307–319. [https://doi.org/10.14778/3430915.3430921](https://doi.org/10.14778/3430915.3430921).
- **[RES-LINKINGPARK-2022]** Chen, S., Karaoglu, A., Negreanu, C., Ma, T., Yao, J.-G., Williams, J., Jiang, F., Gordon, A., and Lin, C.-Y. (2022). “LinkingPark: An automatic semantic table interpretation system.” *Journal of Web Semantics*, 74, article 100733. [https://doi.org/10.1016/j.websem.2022.100733](https://doi.org/10.1016/j.websem.2022.100733).
- **[RES-DOTABLER-2026]** Li, X., Dong, J., and Wong, R. (2025). “From Surface to Semantics: Semantic Structure Parsing for Table-Centric Document Analysis.” *Proceedings of the 28th European Conference on Artificial Intelligence (ECAI 2025)*, 3234–3241; proceedings published 2026. [https://doi.org/10.3233/FAIA251190](https://doi.org/10.3233/FAIA251190).
