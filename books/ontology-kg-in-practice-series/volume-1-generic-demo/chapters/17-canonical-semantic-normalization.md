# Canonical Semantic Normalization for Efficient Information Extraction

> **Research review and design proposal.** This chapter synthesizes published work on semantic table interpretation, schema-driven extraction, and knowledge-graph construction. The proposed two-stage architecture and its expected sample-efficiency benefits are engineering hypotheses, not established experimental results.

## Learning objectives

After this chapter, you should be able to:

- distinguish source-format normalization from semantic relation extraction;
- explain how heterogeneous representations create avoidable variation in model inputs;
- design a canonical intermediate representation (CIR) that preserves source evidence and uncertainty;
- separate schema discovery from schema-guided extraction;
- construct a controlled benchmark for testing whether canonicalization improves sample efficiency; and
- identify where specialized models should stop and deterministic software should take over.

## 1. The problem: one meaning, many surface forms

Enterprise information appears in prose, tables, forms, spreadsheets, diagrams, and mixed-layout documents. Even within one format, the same semantic structure can be expressed through different header names, column orders, abbreviations, merged cells, footnotes, visual conventions, and implicit references.

A model asked to extract relationships directly from every source representation must solve several problems at once: identify the document or structure type; infer the purpose and semantic roles of its parts; recognize entities and values; resolve references across rows, cells, and passages; identify relationships and their direction; map those relationships to a target ontology; and produce a valid, evidence-bearing output.

These competencies are related, but they are not identical. Combining them in one generation step makes errors difficult to diagnose and can force a model to learn incidental formatting conventions alongside domain semantics.

The number of possible surface patterns grows combinatorially as independent dimensions vary. If a corpus varies in layout, header vocabulary, ordering, notation, missing-value conventions, and context, the number of possible combinations is the product of the alternatives in those dimensions. This is an explanatory model, not a claim that every combination occurs or that all combinations are equally difficult.

The engineering question is:

**Can structurally diverse source material be mapped into a smaller, explicit semantic representation before relationship extraction, without discarding evidence or uncertainty?**

## 2. What prior research already establishes


### 2.1 Semantic Table Interpretation

Semantic Table Interpretation (STI) studies how to interpret table cells, columns, rows, and topics relative to entities, properties, ontologies, and knowledge graphs. Liu et al. survey the task families and methods involved in moving from tabular data to knowledge graphs [RES-STI-SURVEY-2023].

**What the paper covers:** The survey organizes STI as a collection of related tasks rather than one generic “understand this table” operation. These include identifying a table's topic, matching column headers to properties or classes, linking cell values to entities, interpreting rows as records, and using the resulting mappings to populate a knowledge graph. It reviews representative approaches and explains how task definitions and available knowledge bases affect evaluation.

**Illustrative example (not a paper benchmark example):** Consider a table with columns City, Country, and Population. STI asks several different questions: is the table about cities; does City denote an entity of type City; does Country map to a country relation; is Population a numeric property; and can a cell such as Rotterdam be linked to a known entity? A correct answer to only one of these questions does not mean the whole table has been interpreted.

Cremaschi et al. provide a later survey of STI approaches, tools, gold standards, and evaluation dimensions [RES-STI-SURVEY-2024].

**What the survey adds:** It consolidates the landscape of semantic interpretation methods and resources, including the role of benchmarks and gold-standard annotations. It is useful for understanding that reported performance depends on which subtask is evaluated, which reference knowledge is available, and how the ground truth is constructed.

**Illustrative example:** A system may correctly identify a column as a city name but fail to link individual values to the correct city entities. Another may link entities correctly but map Population (2020) to a generic population property and lose the temporal qualifier. These are different error types and should be measured separately.

**Relevance to this chapter:** STI provides a foundation for the first stage. It helps decompose table understanding into topic recognition, column-role interpretation, cell/entity linking, property mapping, and row-to-instance interpretation.

**Limitation:** Traditional STI formulations often assume a target knowledge base, ontology, or annotation task is already known. They do not by themselves define a universal intermediate representation for mixed document types or prove that such a representation reduces the training data needed by a downstream relation extractor.

### 2.2 Schema-driven extraction from heterogeneous tables

Bai et al. introduce schema-driven information extraction from heterogeneous tables [RES-BAI-2024].

**What the paper does:** The task is to extract structured records from tables that differ in their surface representation, using a human-authored extraction schema as the target contract. Instead of asking for unrestricted prose or arbitrary triples, the model is guided to populate defined fields. The work studies extraction across heterogeneous table sources and also investigates whether the capability can be transferred to smaller models through distillation.

**Illustrative example (not a paper benchmark example):** Suppose the target schema is person, date_of_birth, and place_of_birth. One source table uses headers Name, Born, and Birthplace; another uses Individual, DOB, and Origin. The task is to return records with the same target fields despite the different source labels. The schema tells the extractor what output slots exist; the model still has to interpret which source columns fill them.

**Why it matters:** This is a direct precedent for mapping heterogeneous table representations into predictable structured records. It demonstrates the practical value of a stable output contract and provides a useful reference point for evaluating smaller models on structured extraction.

**Boundary:** The target schema is supplied by a human. This is schema-guided extraction, not open-ended discovery of a table's purpose and semantic roles. It also does not isolate a learned first-stage semantic normalizer from a second-stage relationship extractor.

### 2.3 Extract, Define, Canonicalize

Zhang and Soh propose Extract-Define-Canonicalize (EDC) for knowledge-graph construction from text [RES-EDC-2024].

**What the paper does:** EDC separates three operations. First, it extracts open relational triples from text without requiring every relation to have already been named in a fixed ontology. Second, it defines the meanings of the extracted relation labels, using contextual evidence. Third, it canonicalizes those relation meanings against a target or self-generated schema. The paper also describes retrieving relevant schema elements so that the full schema need not be placed in every prompt.

**Illustrative example (not a paper benchmark example):** From “Mira leads the Atlas team,” an open extractor might produce (Mira, leads, Atlas team). Another passage might use heads or is responsible for. The define/canonicalize stages examine what those labels mean in context and decide whether they map to one canonical relation such as leadsTeam, or must remain distinct. The key point is that relation meaning is normalized after candidate relations have been extracted.

**Why it matters:** EDC is a strong precedent for staged KG construction and for separating relation discovery from relation-schema alignment. It also illustrates how schema retrieval can bound the context supplied to a model.

**Important distinction:** EDC canonicalizes *relations after open relation extraction*. The architecture proposed here first canonicalizes the *source structure and its semantic roles*, then asks a downstream model to extract relations from that representation. These are different normalization boundaries and can potentially be composed, but they should not be described as the same method.

### 2.4 LLM-based table understanding

Wu, Ritter, and Xu survey table understanding with LLMs and multimodal LLMs [RES-TABULAR-LLM-2025].

**What the survey covers:** It reviews how language and multimodal models are applied to table-oriented tasks and discusses the different ways tables are presented to models—for example, as serialized text, structured markup, or visual input. It organizes task types and highlights challenges such as representation sensitivity and generalization to unfamiliar table formats.

**Illustrative example:** The same logical table can be supplied as CSV text, a Markdown table, HTML with header cells, or a screenshot. A model may perform differently across these forms even though the underlying records are unchanged. A useful experiment therefore holds the semantic content constant while varying only the representation, then checks whether the model preserves header-to-cell relationships and qualifiers.

**Why it matters:** The survey supports treating representation choice as an experimental variable rather than assuming that Markdown, CSV, HTML, JSON, or an image is universally optimal. It also motivates evaluating generalization across formats, not only performance on one serialization.

**Limitation:** A survey of table input representations does not establish that one canonical JSON format is optimal for every domain, nor that an intermediate model necessarily improves end-to-end accuracy or cost.

### 2.5 How to read these works together

The papers address complementary boundaries in the pipeline:

| Work | Main question | Input → output | What it does not establish |
|---|---|---|---|
| STI surveys | What semantic decisions make a table interpretable? | Table + knowledge context → topic, column/property mappings, entity links, row meaning | A universal pre-extraction representation or lower downstream training-data needs |
| Bai et al. | How can heterogeneous tables fill a known target schema? | Table + supplied extraction schema → structured records | Automatic discovery of the target schema or a separate relation-extraction stage |
| EDC | How can extracted relation labels be defined and aligned? | Text → open triples → defined/canonical relations | Canonicalization of source layout and table structure before extraction |
| Wu et al. | How do LLMs handle table tasks and representations? | Textual/visual table forms → task-specific model outputs | That one serialization or two-stage architecture is always superior |

Taken together, these works motivate decomposition, explicit output contracts, and representation-aware evaluation. They do not directly test the exact hypothesis advanced in this chapter: that a learned source-structure normalization stage, preserving evidence and uncertainty, reduces the examples or compute required by a separate domain-specific relation extractor. That remains an empirical question.

## 3. Proposed architecture: normalize structure, then extract relations

~~~text
Source document
  | text, table, form, diagram, mixed layout
  v
Stage 1 — Structural and semantic interpretation (SLM)
  | identify purpose, roles, structure, local context
  v
Canonical Semantic Representation (versioned contract)
  | source lineage, raw values, normalized roles, uncertainty
  v
Stage 2 — Entity and relationship extraction (SLM)
  | entities, attributes, relations, references, evidence
  v
Deterministic integration and validation
  | graph construction, constraints, exact calculations
  v
Governed knowledge graph / application output
~~~

### Stage 1: structural and semantic normalization

The first model does not merely serialize cells or rename columns. It interprets what the source structure is intended to express.

For a genealogy table, for example, it should determine that the table represents people and family roles; identify whether rows represent individuals or family units; interpret multi-level headers and symbols; and preserve which source elements provide evidence for each interpretation.

For an insurance schedule, it might identify that rows represent benefits, a column represents a monetary limit, and a footnote qualifies the scope of those limits.

The output is a canonical representation of interpreted source elements—not a completed knowledge graph. It must not silently decide relationships that the source does not establish.

### Stage 2: relationship extraction

The second model receives the canonical representation together with relevant domain context and a bounded ontology vocabulary. It identifies entities and proposes relationships, resolves references where the available context supports doing so, and attaches evidence to every claim.

The model must be allowed to abstain. A relationship that cannot be established from the source should remain unresolved or ambiguous rather than being inferred merely because it is common in the domain.

### Deterministic integration

Ordinary software should perform operations whose correctness can be specified exactly: schema validation, identifier and reference integrity, graph construction, cardinality checks, cycle detection where applicable, ontology constraints, deterministic calculations, and reproducible projections.

A language model can propose a semantic interpretation; it should not be the authority for exact graph algorithms or arithmetic when deterministic code can perform them.

## 4. The Canonical Semantic Representation

JSON is a practical candidate because it supports explicit fields, typed values, versioned schemas, and validation. It is not intrinsically more intelligent or more accurate than other serializations. The benefit comes from a stable semantic contract and preserved source lineage.

A useful representation has four layers:

| Layer | Contents | Why it matters |
|---|---|---|
| Source identity | Document/revision, page, table, row, column, cell, text span | Keeps every normalized element traceable |
| Structural interpretation | Document type, table purpose, orientation, header paths, row/column roles | Makes the source's organization explicit |
| Semantic interpretation | Element type, semantic role, candidate ontology concept, raw and normalized values | Separates source wording from normalized meaning |
| Epistemic status | Confirmed, candidate, ambiguous, unknown, missing, not applicable | Prevents unsupported certainty |

A conceptual element record might look like this:

~~~json
{
  "representation_version": "csr-0.1",
  "document": {
    "document_id": "doc-17",
    "revision_id": "rev-3",
    "page": 2
  },
  "structure": {
    "structure_id": "table-1",
    "kind": "genealogy_table",
    "purpose": {
      "value": "represent_family_relationships",
      "status": "candidate"
    },
    "row_role": "individual_record",
    "header_paths": [
      ["Person"],
      ["Family", "Parent reference"]
    ]
  },
  "elements": [
    {
      "element_id": "cell-r2-c1",
      "location": {
        "table": "table-1",
        "row": 2,
        "column": 1
      },
      "raw_value": "Ivan Petrov",
      "element_type": "text",
      "semantic_role": "person_name",
      "normalized_value": null,
      "interpretation_status": "candidate"
    }
  ],
  "uncertainties": []
}
~~~

This example is illustrative, not a normative schema. Production contracts should define required fields, controlled vocabularies, coordinate units, versioning, and validation rules.

### Preserve raw and normalized values

Normalization should be additive. Retain the source surface and record the proposed normalized value, mapping identifier, status, and rationale separately. For example, “Paternal parent”, “Father”, and a localized equivalent may map to the same semantic role when the surrounding structure supports that interpretation. The original wording must remain available for review and audit.

### Preserve the structure, not only the values

For tables, a flat list of cell values is insufficient. Retain table, row, column, cell, header-path, merged-header, caption, footnote, and continuation relationships. Where layout coordinates are available, preserve them alongside logical structure. This follows the lossless table-evidence principles in [Chapter 7](07-chunking-table-evidence.md).

### Distinguish missingness from uncertainty

Do not collapse these states into a single null:

- **unknown:** the source or context does not establish a value;
- **missing:** an expected value is absent from the source;
- **not applicable:** the field does not apply;
- **ambiguous:** multiple interpretations remain plausible;
- **explicit negative:** the source explicitly denies a proposition.

These states have different downstream consequences and should be represented explicitly.

## 5. Two modes that must not be conflated

A system may encounter a known schema or need to discover the schema from the source. These are separate tasks.

### Schema discovery

Input: source material and general domain context, without assuming that the target structure is already known.

Output: a proposed document/table purpose, structural roles, candidate semantic types, alternatives, and uncertainty.

Evaluation asks whether the model correctly discovers the purpose and roles of unfamiliar structures. It should include previously unseen header vocabularies, column orders, layout variants, and notation systems.

### Schema-guided normalization

Input: source material plus a known, versioned semantic schema or ontology slice.

Output: mappings from source elements to the supplied semantic roles and identifiers, with evidence and abstention where mapping is unsupported.

Evaluation asks whether the model can correctly map new surface forms to known concepts. It does not measure open schema discovery.

Combining these modes in one score would obscure whether a model learned to infer a schema or merely learned to follow one supplied in the prompt.

## 6. Training data: vary the surface, preserve the semantics

The key dataset design opportunity is to create families of examples. Each family represents one reviewed semantic structure through multiple source forms.

| Variation family | Controlled changes | Semantic invariant |
|---|---|---|
| Header vocabulary | Synonyms, abbreviations, localized labels | Same field roles |
| Layout | Column order, row orientation, merged headers | Same logical records |
| Notation | Symbols, codes, footnotes, visual markers | Same asserted meaning |
| Completeness | Missing, unknown, inapplicable values | Same epistemic distinction |
| Context | Captions, preceding/following passages | Same supported interpretation |
| References | Names, pronouns, role descriptions across sentences | Same entity identity where resolvable |
| Conflict | Contradictory records or revisions | Conflict must remain visible |

For Stage 1, training pairs are:

**source representation → canonical semantic representation**

For Stage 2, training pairs are:

**canonical representation + bounded context → entities and evidence-bearing relations**

The two datasets should share stable semantic case identifiers so that stage-level errors can be traced back to the same source case.

### Prevent leakage

Split data by semantic case and source-family lineage, not by randomly shuffling serialized variants. If one table and five transformations of that table are divided across training and test sets, the test score may measure recognition of a near-duplicate rather than generalization.

A useful test partition should contain unseen combinations of known variation dimensions and, separately, genuinely unseen structural families. Report both: compositional generalization and out-of-family generalization are different claims.

## 7. A benchmark to test the hypothesis

The central hypothesis is that canonicalization can reduce the burden on the relationship extractor and improve sample efficiency. It must be tested rather than assumed.

Compare at least three arms:

| Arm | Processing | What it tests |
|---|---|---|
| A — Direct | Source → one model → relations | Baseline |
| B — Two-stage | Source → normalization model → CIR → extraction model | Effect of the intermediate representation |
| C — Two-stage adapted | Same as B, with a domain-specialized extraction SLM | Additional effect of fine-tuning |

Keep source cases, semantic labels, evidence policy, and test partitions aligned. Compare both equal-training-example and equal-token/compute budgets. The two-stage architecture has an additional inference step, so report end-to-end latency and total cost rather than presenting a downstream accuracy gain alone.

Measure each stage independently:

- document/table purpose recognition;
- structural-role and header-path accuracy;
- canonicalization accuracy;
- entity precision and recall;
- relation precision and recall;
- reference-resolution accuracy, including indirect references across multiple sentences;
- evidence alignment and evidence coverage;
- ambiguity preservation and appropriate abstention;
- ontology compliance;
- unsupported relation rate;
- malformed-output and schema-validation failure rates;
- training tokens, inference tokens, latency, and compute cost.

**Sample efficiency** should be measured with learning curves: train each arm on progressively larger, semantically matched subsets and compare the number of reviewed examples needed to reach a predeclared quality threshold. A single train/test result cannot establish that one approach requires less data.

Ablations should test whether improvements come from semantic normalization itself, added ontology context, longer prompts, extra model calls, or more total tokens. A useful control is to provide the same normalized fields as deterministic preprocessing, where feasible, to distinguish the value of the representation from the value of the learned first-stage model.

## 8. Failure modes and design safeguards

| Failure mode | Consequence | Safeguard |
|---|---|---|
| Premature semantic commitment | Stage 2 inherits an incorrect interpretation as fact | Preserve alternatives, status, and raw evidence |
| Lossy table flattening | Header, row, footnote, or coordinate meaning disappears | Preserve structural lineage |
| Over-normalization | Distinct domain concepts collapse into one label | Version mappings; retain source terms and alternatives |
| Unknown treated as negative | Missing evidence becomes a false assertion | Use explicit epistemic states |
| Schema leakage | Test patterns or target answers enter training | Split by case lineage and source family |
| Double counting model confidence | Repeated model agreement is mistaken for evidence | Require source support; do not use majority vote as proof |
| Excessive ontology context | Prompt size and irrelevant concepts grow | Retrieve a bounded, relevant ontology slice |
| Hidden deterministic repair | Invalid model output appears successful | Record raw output and every repair separately |

The canonical representation is an intermediate contract, not a guarantee of semantic truth. It can make decisions inspectable and testable, but it can also propagate an early error if uncertainty and provenance are discarded.

## 9. Practical engineering guidance

A disciplined implementation sequence is:

1. Define a small versioned CIR for one domain and one source family.
2. Build reviewed source-to-CIR examples, including hard negatives and ambiguous cases.
3. Validate structural completeness and evidence lineage deterministically.
4. Train or prompt Stage 1 and measure schema discovery separately from schema-guided normalization.
5. Freeze the CIR version and prepare a separate relation-extraction dataset.
6. Compare direct and two-stage extraction on family-disjoint holdouts.
7. Add domain fine-tuning only after error analysis shows recurring, learnable failures.
8. Keep graph construction, exact calculations, identity constraints, and validation in deterministic code.

Start with a narrow vertical slice rather than a universal document schema. A genealogy table, an insurance schedule, and a scientific table have different structural conventions; the CIR should share a stable envelope while allowing versioned domain-specific semantic roles.

## 10. Summary

Prior work already covers semantic table interpretation, schema-guided extraction from heterogeneous tables, and staged relation/schema canonicalization for knowledge-graph construction. The proposed design is not the invention of multi-stage extraction. Its research question is more specific: **does a learned, evidence-preserving structural and semantic normalization stage reduce the data and compute required by a separate domain-specific relation extractor, especially when source formats vary?**

The most defensible approach is to preserve original evidence, make semantic interpretation explicit and versioned, separate schema discovery from schema-guided mapping, and test sample efficiency with leakage-resistant learning curves. A compact JSON representation is a practical candidate contract, not a universal optimum. The experiment—not the serialization format's popularity—must determine whether it helps.


## Common mistakes and how to avoid them

- **Treating JSON as the solution.** A JSON wrapper does not make an interpretation canonical or correct. Define and version the semantic contract, validate it, and compare it with alternative representations where appropriate.
- **Flattening a table before interpreting it.** A sequence of cell strings can erase header paths, merged cells, row identity, footnotes, and layout coordinates. Preserve these relationships in the CIR.
- **Confusing normalization with inference.** Mapping a source label to a known role is not permission to invent a relationship. Keep candidate mappings and inferred relations distinct, each with its own evidence and status.
- **Training and testing on sibling variants.** Near-duplicate layouts in different partitions can inflate generalization results. Split by semantic case and source-family lineage.
- **Evaluating only the final graph.** End-to-end scores conceal whether errors came from structure recognition, normalization, entity resolution, or relation extraction. Retain stage-level metrics and traceable examples.
- **Assuming fewer extraction examples means lower total cost.** A separate normalization model adds inference and maintenance overhead. Measure total tokens, compute, latency, and reviewed examples across the full pipeline.


## Exercises

1. **Separate the tasks.** Given a table with unfamiliar headers, identify which decisions belong to schema discovery and which belong to relation extraction.  
   **Expected outcome:** table purpose and structural roles are proposed before any domain relationship is asserted.
2. **Preserve ambiguity.** A header could mean either legal guardian or biological parent.  
   **Expected outcome:** the CIR retains both candidates and the supporting context; it does not force a single relation.
3. **Design a leakage-resistant split.** Create five layout variants from one reviewed table.  
   **Expected outcome:** all variants remain in one semantic case partition.
4. **Compare architectures fairly.** Propose a learning-curve experiment for direct and two-stage extraction.  
   **Expected outcome:** matched semantic cases, family-disjoint test data, equal-example and equal-compute comparisons, stage-level metrics, and end-to-end cost.
5. **Choose the deterministic boundary.** A model proposes parent relationships and a downstream application needs the number of ancestors.  
   **Expected outcome:** the model supplies evidence-bearing relationship proposals; validated graph traversal and counting are deterministic operations.

## References

- **[RES-STI-SURVEY-2023]** Liu, J., Chabot, Y., Troncy, R., Huynh, V.-P., Labbé, T., and Monnin, P. (2023). “From tabular data to knowledge graphs: A survey of semantic table interpretation tasks and methods.” *Journal of Web Semantics*. DOI: [10.1016/j.websem.2022.100761](https://doi.org/10.1016/j.websem.2022.100761).
- **[RES-STI-SURVEY-2024]** Cremaschi, M., Spahiu, B., Palmonari, M., and Jimenez-Ruiz, E. (2024). “Survey on Semantic Interpretation of Tabular Data: Challenges and Directions.” arXiv:2411.11891. [https://arxiv.org/abs/2411.11891](https://arxiv.org/abs/2411.11891). Preprint/survey; distinguish it from a peer-reviewed benchmark result.
- **[RES-BAI-2024]** Bai, F., Kang, J., Stanovsky, G., Freitag, D., Dredze, M., and Ritter, A. (2024). “Schema-Driven Information Extraction from Heterogeneous Tables.” *Findings of EMNLP 2024*, 10252–10273. DOI: [10.18653/v1/2024.findings-emnlp.600](https://doi.org/10.18653/v1/2024.findings-emnlp.600).
- **[RES-EDC-2024]** Zhang, B., and Soh, H. (2024). “Extract, Define, Canonicalize: An LLM-based Framework for Knowledge Graph Construction.” *Proceedings of EMNLP 2024*, 9820–9836. DOI: [10.18653/v1/2024.emnlp-main.548](https://doi.org/10.18653/v1/2024.emnlp-main.548).
- **[RES-TABULAR-LLM-2025]** Wu, X., Ritter, A., and Xu, W. (2025). “Tabular Data Understanding with LLMs: A Survey of Recent Advances and Challenges.” arXiv:2508.00217. [https://arxiv.org/abs/2508.00217](https://arxiv.org/abs/2508.00217). Survey/preprint.
