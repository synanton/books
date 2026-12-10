# Ebook Agent Builder

## Project Plan: Ontology, Taxonomy and Knowledge Graph Engineering

**Document type:** Product and implementation plan
**Status:** Proposed
**Primary output:** A technically rigorous, practical ebook series
**Target audience:** Software developers, solution architects, ontology engineers, knowledge engineers, technical leads and researchers

# 1. Vision and objectives

Build a reusable Ebook Agent Builder that researches, analyzes and transforms open-source software projects, technical standards, specifications and engineering practices into high-quality technical learning materials.

The initial subject is:

**Ontology, Taxonomy and Knowledge Graph Engineering**

The system should teach readers not only what the technologies are, but how to use them together to build real systems.

It should cover:

- Concepts and terminology.
- Architecture and design principles.
- Open-source project analysis.
- Standards and specifications.
- Tutorials and implementation examples.
- Developer workflows and best practices.
- System architecture and technology selection.
- Testing, validation, governance and evolution.
- References to original projects, standards and research.

## 1.1 Main objectives

1. Produce technically accurate and well-referenced ebooks.
2. Explain relationships between standards and their implementations.
3. Translate existing projects into reusable engineering knowledge.
4. Provide progressive tutorials with practical examples.
5. Produce developer and architect guides from a shared research foundation.
6. Keep technical information traceable to original sources.
7. Make the content maintainable as projects and standards evolve.
8. Support future subjects beyond ontology and knowledge graphs.

## 1.2 Design philosophy

The agent should behave like a combination of:

- Technical researcher.
- Software architect.
- Ontology engineer.
- Developer advocate.
- Technical writer.
- Documentation reviewer.

It should not behave like an autonomous text generator.

Every important technical claim should have a source, every implementation recommendation should have a rationale, and every example should have a defined verification status.

# 2. Ebook product structure

The first publication should be organized as three complementary books or volumes.

## Volume I — Concepts and Tutorials

**Purpose:** Teach the subject progressively.

Audience: developers and technical professionals who are new to semantic technologies or want to consolidate their knowledge.

Suggested chapters:

1. Introduction to knowledge representation.
2. Taxonomies, controlled vocabularies and thesauri.
3. Ontology fundamentals.
4. RDF and the graph data model.
5. RDFS and OWL.
6. SKOS and taxonomy engineering.
7. Knowledge graph fundamentals.
8. Entities, relations, assertions and qualifiers.
9. Provenance and evidence.
10. SPARQL and graph querying.
11. SHACL and graph validation.
12. Ontology reasoning and inference.
13. Ontology alignment and mappings.
14. Knowledge graph construction from documents.
15. Practical end-to-end project.

Each chapter should include:

- Learning objectives.
- Concept explanation.
- Diagrams.
- Small examples.
- Practical exercises.
- Common mistakes.
- References and further reading.

## Volume II — Developer Guide

**Purpose:** Teach developers how to implement the technologies.

Suggested chapters:

1. Development environment and tooling.
2. RDF serialization: Turtle, RDF/XML and JSON-LD.
3. Building an ontology with OWL.
4. Building a taxonomy with SKOS.
5. Loading and querying RDF.
6. Writing SPARQL queries.
7. Implementing SHACL validation.
8. Ontology imports and modularization.
9. Ontology build automation using ROBOT and ODK.
10. Programmatic ontology access.
11. Graph database integration.
12. Knowledge graph ingestion pipelines.
13. Entity resolution and identity management.
14. Provenance and evidence implementation.
15. Graph versioning and schema evolution.
16. Testing and continuous integration.
17. Production deployment and operations.

Every implementation chapter should include:

- Prerequisites.
- Repository and tool references.
- Installation instructions.
- File structures.
- Complete examples.
- Expected output.
- Test commands.
- Troubleshooting.
- Security and operational considerations.

## Volume III — Architecture and Engineering Guide

**Purpose:** Help architects design production systems.

Suggested chapters:

1. Semantic architecture principles.
2. Taxonomy versus ontology versus knowledge graph.
3. Domain and enterprise ontology architecture.
4. Ontology modularization and boundaries.
5. Knowledge graph architecture patterns.
6. RDF graph versus property graph.
7. Graph identity and entity resolution.
8. Evidence, provenance and assertion modeling.
9. Ontology-driven document processing.
10. Semantic extraction and ontology interpretation.
11. Knowledge graph construction pipelines.
12. Graph query and retrieval architecture.
13. Validation and governance.
14. Ontology and graph versioning.
15. Distributed and federated knowledge graphs.
16. AI agents and ontology-driven actions.
17. Architecture decision records and trade-offs.
18. Reference architectures and case studies.

Each chapter should include:

- Architecture diagrams.
- Component responsibilities.
- Data contracts.
- Alternative designs.
- Trade-off analysis.
- Failure modes.
- Technology comparisons.
- Reference implementations.

# 3. Research scope

The agent should research four categories of material.

## 3.1 Standards and specifications

Standards are the normative foundation.

Initial standards catalog:

| Area          | Standard   | Purpose                          |
| ------------- | ---------- | -------------------------------- |
| Graph model   | RDF 1.1    | Graph data model                 |
| Schema        | RDFS       | Classes and properties           |
| Ontology      | OWL 2      | Formal ontology language         |
| Taxonomy      | SKOS       | Knowledge organization systems   |
| Validation    | SHACL      | Graph constraints and validation |
| Query         | SPARQL 1.1 | Graph querying                   |
| Provenance    | PROV-O     | Provenance representation        |
| Data catalogs | DCAT       | Data catalog metadata            |
| Terminology   | ISO 704    | Terminology principles           |
| Terminology   | ISO 1087   | Terminology vocabulary           |

For every standard, capture:

- Official specification.
- Status and version.
- Intended purpose.
- Main concepts.
- Normative requirements.
- Relevant examples.
- Related standards.
- Limitations and boundaries.
- Implementation projects.

Do not treat every specification as equally applicable. The agent should explain when a standard is useful and when it is unnecessary.

## 3.2 Open-source projects

The project catalog should include representative tools, frameworks, databases and complete domain ontologies.

Initial research targets:

| Project                  | Research subject                         |
| ------------------------ | ---------------------------------------- |
| Protégé                  | Ontology authoring                       |
| WebProtégé               | Collaborative ontology development       |
| FIBO                     | Enterprise and financial ontology        |
| OBO Foundry              | Ontology governance and interoperability |
| ROBOT                    | Ontology automation                      |
| Ontology Development Kit | Ontology project scaffolding             |
| Skosmos                  | Taxonomy and vocabulary publishing       |
| TemaTres                 | Controlled vocabulary management         |
| Wikibase                 | Assertion and reference modeling         |
| TerminusDB               | Versioned knowledge graphs               |
| Neo4j neosemantics       | RDF and property graph interoperability  |
| pySHACL                  | SHACL validation                         |
| RDFLib                   | RDF processing in Python                 |
| Apache Jena              | RDF, SPARQL and semantic applications    |
| Eclipse RDF4J            | RDF framework and repositories           |

The catalog must distinguish between:

- Libraries.
- Development tools.
- Databases.
- Complete applications.
- Ontology repositories.
- Reference ontologies.
- Standards implementations.

## 3.3 Research papers and books

Include research when it provides meaningful engineering insight.

Research themes:

- Ontology engineering methodologies.
- Knowledge graph construction.
- Information extraction.
- Entity resolution.
- Ontology alignment.
- Semantic search and retrieval.
- Graph embeddings.
- LLM-assisted knowledge graph construction.
- Fine-tuning versus prompting.
- Graph evaluation.
- Provenance and trust.
- Knowledge graph evolution.

Capture bibliographic metadata, DOI, publication date, research question, methodology, findings, limitations and practical implications.

## 3.4 Engineering case studies

Prefer examples that demonstrate a complete workflow rather than isolated technology demonstrations.

Candidate domains:

- Insurance.
- Banking and financial services.
- Healthcare.
- Scientific knowledge.
- Public administration.
- Product catalogs.
- Enterprise information systems.

Each case study should explain the domain problem, source data, ontology, taxonomy, graph model, processing pipeline, validation and resulting application.

# 4. Agent architecture

The Ebook Agent Builder should use specialized roles with a shared research repository and common evidence model.

## 4.1 Logical architecture

```
flowchart TD
    A[Topic and ebook brief] --> B[Research Planner]
    B --> C[Source Discovery]
    C --> D[Source Registry]
    D --> E[Standards Analyst]
    D --> F[Repository Analyst]
    D --> G[Research Analyst]
    E --> H[Knowledge and Evidence Base]
    F --> H
    G --> H
    H --> I[Concept Model and Chapter Planner]
    I --> J[Tutorial Author]
    I --> K[Developer Guide Author]
    I --> L[Architecture Guide Author]
    J --> M[Technical Reviewer]
    K --> M
    L --> M
    M --> N[Reference and Consistency Checker]
    N --> O[Editorial Review]
    O --> P[Publication Builder]
    P --> Q[Markdown / HTML / EPUB / PDF]
```

## 4.2 Agent roles

### A. Research Planner

Responsibilities:

- Interpret the publication brief.
- Define scope and target audience.
- Identify learning objectives.
- Create chapter plans.
- Identify research gaps.
- Prioritize sources and repositories.

Output: `research-plan.json`.

### B. Source Discovery Agent

Responsibilities:

- Discover standards and official documentation.
- Find GitHub repositories.
- Find research papers and books.
- Identify related implementations.
- Record licensing and access information.

Output: `source-catalog.jsonl`.

### C. Standards Analyst

Responsibilities:

- Read specifications.
- Extract normative concepts.
- Identify requirements and constraints.
- Compare related standards.
- Distinguish mandatory behavior from recommendations.

Output: `standards-analysis/`.

### D. Repository Analyst

Responsibilities:

- Analyze repository architecture.
- Inspect project documentation and source structure.
- Identify implementation patterns.
- Find representative examples and tests.
- Analyze release and maintenance practices.
- Record limitations and dependencies.

Output: `repository-analysis/`.

### E. Research Analyst

Responsibilities:

- Analyze academic papers and technical books.
- Extract methodologies and findings.
- Compare research results.
- Identify disagreements and open questions.

Output: `research-synthesis/`.

### F. Knowledge Curator

Responsibilities:

- Consolidate terminology.
- Resolve duplicate concepts.
- Maintain source relationships.
- Build a cross-reference knowledge graph.
- Identify conflicting claims and unsupported conclusions.

Output: `research-knowledge-base/`.

### G. Chapter Authors

Separate authoring roles for:

- Tutorial content.
- Developer content.
- Architecture content.

All authors use the same verified research base and terminology.

### H. Technical Reviewer

Responsibilities:

- Review code examples.
- Verify API usage.
- Verify architectural diagrams.
- Check commands and expected outputs.
- Identify technically misleading simplifications.

### I. Reference and Consistency Reviewer

Responsibilities:

- Verify citations.
- Check claim-to-source relationships.
- Identify broken links.
- Check terminology consistency.
- Detect contradictions between chapters.

### J. Editorial and Publication Agent

Responsibilities:

- Improve readability.
- Maintain consistent structure.
- Build navigation and cross-references.
- Generate EPUB, PDF, HTML and Markdown.
- Validate final publication artifacts.

# 5. Research knowledge base

This is the most important persistent component.

The agent should not rely on conversation history as its only memory. Research findings must be stored as structured, reusable artifacts.

## 5.1 Source registry

Each source should have a record:

```
{
  "source_id": "SRC-0001",
  "type": "github_repository",
  "name": "ROBOT",
  "url": "https://github.com/ontodev/robot",
  "publisher": "ontodev",
  "license": "verify-from-repository",
  "version": "pinned-release-or-commit",
  "retrieved_at": "YYYY-MM-DD",
  "source_status": "verified",
  "topics": [
    "ontology-engineering",
    "ontology-automation"
  ]
}
```

## 5.2 Claim registry

Every important statement should be independently traceable.

```
{
  "claim_id": "CLM-0001",
  "claim": "SKOS provides a model for representing taxonomies and thesauri.",
  "claim_type": "normative",
  "source_ids": ["SRC-SKOS"],
  "source_location": "official specification section",
  "confidence": "high",
  "verification_status": "verified"
}
```

Use claim categories:

- Normative: explicitly specified by a standard.
- Implementation: behavior observed in source code or documentation.
- Research: supported by published research.
- Recommendation: engineering judgment based on evidence.
- Hypothesis: an idea requiring further validation.

## 5.3 Concept registry

Store reusable explanations of concepts:

```
{
  "concept_id": "concept-ontology",
  "preferred_label": "Ontology",
  "definition": "A formal representation of concepts and relationships within a domain.",
  "related_concepts": [
    "taxonomy",
    "knowledge-graph",
    "rdfs",
    "owl"
  ],
  "references": ["SRC-OWL", "SRC-FIBO"]
}
```

Definitions should be reviewed and refined against authoritative sources. This example is illustrative, not a normative definition.

## 5.4 Architecture pattern registry

Capture patterns independently from chapters.

Examples:

- Modular ontology.
- Shared upper ontology.
- Taxonomy-to-ontology mapping.
- Evidence-backed assertion.
- Candidate versus trusted graph.
- Ontology validation pipeline.
- Graph versioning.
- Semantic extraction and ontology interpretation.
- Federated knowledge graph.

Each pattern should contain:

- Problem.
- Context.
- Forces and constraints.
- Solution.
- Alternatives.
- Trade-offs.
- Implementation examples.
- References.

# 6. Repository analysis workflow

The agent should analyze repositories systematically rather than summarize their README files.

## 6.1 Repository inspection checklist

1. Repository purpose and scope.
2. License and usage conditions.
3. Architecture and module organization.
4. Main data structures.
5. Public APIs and extension mechanisms.
6. Standards supported.
7. Serialization formats.
8. Validation and reasoning support.
9. Test organization.
10. CI/CD and release workflow.
11. Versioning and compatibility.
12. Documentation quality.
13. Active development and maintenance.
14. Known limitations.
15. Reusable implementation patterns.

## 6.2 Repository analysis output

Every analyzed project should have:

```
repository-analysis/
  project-overview.md
  architecture.md
  data-model.md
  standards-support.md
  implementation-examples.md
  testing-and-quality.md
  strengths-and-limitations.md
  lessons-for-engineers.md
  source-map.json
```

## 6.3 Compare projects by capability

For example:

| Capability         | Protégé | ROBOT         | Skosmos              | Wikibase              |
| ------------------ | ------- | ------------- | -------------------- | --------------------- |
| Ontology authoring | Strong  | CLI workflows | No                   | No                    |
| Taxonomy browsing  | Limited | No            | Strong               | Different purpose     |
| Automated builds   | Limited | Strong        | Deployment dependent | Application dependent |
| Assertion curation | No      | No            | No                   | Strong                |
| Primary role       | Editor  | Build tool    | Vocabulary browser   | Knowledge base        |

The agent should use `not applicable` rather than infer a missing capability from incomplete research.

# 7. Example-driven learning system

Examples are a core product feature, not optional illustrations.

The same example domain should appear across the three volumes so that the reader sees how concepts become code and then architecture.

## 7.1 Primary example domain: insurance

Use a small, synthetic insurance domain.

Core concepts:

- Policy.
- Insurer.
- Insured.
- Coverage.
- Exclusion.
- Premium.
- Deductible.
- Coverage limit.
- Claim.
- Endorsement.

### Example A: taxonomy

```
Insurance
├── Property Insurance
│   ├── Home Insurance
│   └── Commercial Property Insurance
└── Liability Insurance
    ├── General Liability
    └── Professional Liability
```

Teach:

- Concepts and labels.
- Broader and narrower terms.
- Alternative labels.
- Concept schemes.
- SKOS mapping properties.

### Example B: ontology

```
@prefix ins: <https://example.org/insurance#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

ins:Policy a owl:Class .
ins:Insurer a owl:Class .
ins:Coverage a owl:Class .

ins:hasInsurer a owl:ObjectProperty ;
    rdfs:domain ins:Policy ;
    rdfs:range ins:Insurer .
```

Teach:

- Classes.
- Object properties.
- Domain and range.
- Ontology definitions.
- Constraints and reasoning.

### Example C: knowledge graph

```
@prefix ex: <https://example.org/data#> .
@prefix ins: <https://example.org/insurance#> .

ex:policy-001 a ins:Policy ;
    ins:hasInsurer ex:insurer-001 .

ex:insurer-001 a ins:Insurer .
```

Teach:

- Individuals.
- Assertions.
- Relationships.
- Named graphs.
- Source evidence and provenance.

### Example D: evidence-backed assertion

A document states:

"The policy provides emergency repair coverage up to $2,500 per occurrence."

The tutorial should show:

1. Canonical document extraction.
2. Evidence identification.
3. Semantic proposal.
4. Ontology interpretation.
5. Validation.
6. Graph assertion creation.
7. Querying the resulting assertion.

The example must distinguish a source-level assertion from its ontology mapping and retain the original evidence.

## 7.2 Additional example domains

After the first insurance example, add:

- Healthcare: diagnosis, treatment, procedure and medication.
- Banking: account, transaction, instrument and obligation.
- Enterprise: customer, contract, subscription and service.

These should demonstrate how the same engineering principles transfer between domains.

# 8. Example engineering and verification

Every code example should be treated as a small software deliverable.

## 8.1 Example lifecycle

```
flowchart TD
    A[Example requirement] --> B[Select standard or project]
    B --> C[Design example]
    C --> D[Implement code]
    D --> E[Execute in isolated environment]
    E --> F{Expected output?}
    F -->|No| G[Repair or document limitation]
    G --> D
    F -->|Yes| H[Record versions and results]
    H --> I[Technical review]
    I --> J[Publish example]
```

## 8.2 Example metadata

```
{
  "example_id": "EX-SKOS-001",
  "chapter": "Taxonomy engineering",
  "language": "turtle",
  "standard": "SKOS",
  "standard_version": "W3C Recommendation",
  "dependencies": [],
  "execution_status": "syntax-checked",
  "expected_output": "A concept scheme with broader/narrower relationships",
  "source_references": ["SRC-SKOS"]
}
```

Possible verification statuses:

- Conceptual illustration.
- Syntax checked.
- Executed successfully.
- Integration tested.
- Reviewed against implementation version.

Never claim that an example was executed if it was only inspected.

## 8.3 Reproducible example repository

Maintain a companion GitHub repository:

```
ebook-examples/
  01-taxonomy-skos/
  02-ontology-owl/
  03-rdf-basics/
  04-sparql/
  05-shacl/
  06-ontology-build-robot/
  07-knowledge-graph/
  08-provenance/
  09-graph-versioning/
  10-document-to-knowledge-graph/
  environments/
  tests/
  README.md
```

Pin dependency versions and provide commands to reproduce the examples.

# 9. Chapter production workflow

Every chapter should follow a common editorial contract.

## 9.1 Chapter template

```
# Chapter title

## Learning objectives

## Why this matters

## Core concepts

## Architecture and terminology

## Standards and specifications

## Open-source implementations

## Step-by-step tutorial

## Code examples

## Practical engineering guidance

## Common mistakes

## Design trade-offs

## Exercises

## Summary

## References
```

Not every chapter needs every section. The template is a guide, not a rigid constraint.

## 9.2 Progressive learning

The tutorial should move through:

1. Understand the concept.
2. See a small example.
3. Run a practical example.
4. Modify the example.
5. Validate the result.
6. Apply it to a realistic use case.
7. Understand its architectural implications.

The developer guide should go deeper into implementation. The architecture guide should focus on decisions, trade-offs and operational consequences.

# 10. Quality assurance and publication gates

Quality assurance should be performed before publication, not left to a final proofreading pass.

## Gate 1 — Research completeness

- Every chapter has a research plan.
- Major concepts have authoritative references.
- Important projects have been inspected beyond their README.
- Source dates and versions are recorded.
- Conflicting sources are identified.

## Gate 2 — Technical accuracy

- Standards are represented correctly.
- Implementation behavior is not confused with normative requirements.
- Code examples are checked.
- Commands and dependencies are pinned.
- Architecture diagrams agree with the text.

## Gate 3 — Evidence and references

- Important claims have citations.
- References point to original sources where possible.
- Repository examples link to exact files or commits when appropriate.
- Bibliographic metadata is verified.
- Licensing and attribution are reviewed.

## Gate 4 — Learning quality

- The book follows a coherent learning progression.
- Prerequisites are clear.
- Examples increase in complexity.
- New terminology is defined.
- Exercises have expected outcomes.

## Gate 5 — Consistency

- Shared terminology is consistent.
- The same concept is not explained differently in different volumes without justification.
- Cross-references work.
- Example identifiers and versions are consistent.

## Gate 6 — Publication

- Markdown builds successfully.
- EPUB navigation and metadata are valid.
- PDF layout is readable.
- Code blocks and diagrams render.
- Links and references are checked.
- Final files are versioned.

A publication should be marked as a draft if a mandatory gate has not passed.

# 11. Technical implementation roadmap

The implementation should start with a small, useful research workflow and evolve toward autonomous publication.

## Phase 0 — Define the content model

Deliverables:

- Ebook project schema.
- Chapter schema.
- Source registry schema.
- Claim registry schema.
- Concept registry schema.
- Example registry schema.
- Citation and provenance rules.
- Quality gate definitions.

Acceptance criteria:

- The agent can represent a research source, a claim, a concept, an example and a chapter as distinct artifacts.
- Every claim can be traced to source material.
- Chapter drafts can be generated from structured research artifacts.

## Phase 1 — Research agent MVP

Implement:

- Source discovery.
- GitHub repository analysis.
- Standards research.
- Research-note generation.
- Source and claim registries.

Initial scope:

- SKOS.
- RDF.
- OWL 2.
- SHACL.
- Protégé.
- ROBOT.
- FIBO.
- Wikibase.

Acceptance criteria:

- Produce a verified research dossier for each selected source.
- Record versions, source locations and access dates.
- Distinguish standards from implementation details.
- Identify missing evidence.

## Phase 2 — Knowledge curation and chapter planning

Implement:

- Concept consolidation.
- Terminology management.
- Source relationship mapping.
- Claim conflict detection.
- Chapter dependency mapping.
- Learning-path planning.

Acceptance criteria:

- Generate a complete table of contents.
- Identify prerequisites and dependencies.
- Produce a source-to-chapter coverage matrix.
- Detect concepts with insufficient source coverage.

## Phase 3 — Tutorial and example builder

Implement:

- Example design.
- Code generation.
- Isolated example execution.
- Expected-output verification.
- Example repository generation.
- Diagram generation.

Acceptance criteria:

- At least ten working or explicitly conceptual examples.
- Every example has metadata and source references.
- Execution status is recorded truthfully.
- Examples can be reproduced independently of the ebook.

## Phase 4 — Developer and architecture authoring

Implement:

- Developer guide author.
- Architecture guide author.
- Shared terminology and diagram generation.
- Technology comparison.
- Architecture pattern library.
- Cross-volume consistency checks.

Acceptance criteria:

- All three volumes use a shared research base.
- Technical claims are traceable.
- Examples and diagrams are consistent.
- Recommendations distinguish evidence from engineering judgment.

## Phase 5 — Editorial and publication builder

Implement:

- Markdown assembly.
- Navigation and cross-references.
- EPUB generation.
- PDF generation.
- HTML generation.
- Link and citation validation.
- Publication versioning.

Acceptance criteria:

- All target formats build.
- Navigation works.
- No unresolved placeholders remain.
- Publication metadata and references are complete.

## Phase 6 — Continuous research and maintenance

Implement:

- Repository release monitoring.
- Standards revision monitoring.
- Broken-link detection.
- Source status updates.
- Chapter impact analysis.
- New research discovery.

Acceptance criteria:

- The agent identifies which chapters may be outdated.
- Existing published versions remain immutable.
- Updates produce a new reviewed edition.
- No source update silently rewrites a published book.

# 12. Suggested project structure

```
ebook-agent-builder/
├── README.md
├── docs/
│   ├── architecture/
│   ├── specifications/
│   ├── workflows/
│   └── quality/
├── schemas/
│   ├── ebook.schema.json
│   ├── chapter.schema.json
│   ├── source.schema.json
│   ├── claim.schema.json
│   ├── concept.schema.json
│   └── example.schema.json
├── agents/
│   ├── research-planner/
│   ├── source-discovery/
│   ├── standards-analyst/
│   ├── repository-analyst/
│   ├── research-analyst/
│   ├── knowledge-curator/
│   ├── tutorial-author/
│   ├── developer-author/
│   ├── architecture-author/
│   ├── technical-reviewer/
│   └── editorial-reviewer/
├── workflows/
│   ├── research/
│   ├── analysis/
│   ├── authoring/
│   ├── verification/
│   └── publishing/
├── knowledge-base/
│   ├── sources/
│   ├── claims/
│   ├── concepts/
│   ├── patterns/
│   ├── projects/
│   └── research/
├── examples/
├── books/
│   └── ontology-taxonomy-knowledge-graphs/
│       ├── tutorial/
│       ├── developer-guide/
│       └── architecture-guide/
├── publishers/
│   ├── markdown/
│   ├── html/
│   ├── epub/
│   └── pdf/
└── tests/
```

The structure is a logical starting point. The implementation should avoid building unnecessary infrastructure before the first publication proves the workflow.

# 13. Recommended technology approach

Keep the agent builder independent from any single ontology or graph platform.

Suggested capabilities:

| Capability             | Preferred approach                                   |
| ---------------------- | ---------------------------------------------------- |
| Research orchestration | Explicit workflow/state machine                      |
| Source retrieval       | Official documentation, GitHub and academic sources  |
| Repository analysis    | GitHub API and pinned source snapshots               |
| Knowledge storage      | Versioned structured artifacts                       |
| Concept relations      | RDF/JSON-LD or a lightweight internal model          |
| Validation             | JSON Schema, link checks, domain-specific validators |
| Code execution         | Isolated containers                                  |
| Diagram generation     | Mermaid and source-controlled diagram files          |
| Authoring              | Markdown                                             |
| Publication            | EPUB, PDF and HTML builders                          |
| Version control        | Git                                                  |
| Review                 | Human approval gates                                 |

The agent should use LLMs for research synthesis, explanation and drafting. Deterministic tooling should handle schemas, links, citations, code execution, formatting and reproducibility.

# 14. Operating principles and safeguards

1. Prefer original standards and official repositories over secondary summaries.
2. Pin repository versions or commits for implementation examples.
3. Check project licenses before reproducing code or assets.
4. Attribute copied or adapted examples correctly.
5. Do not invent references, quotations, API behavior or benchmark results.
6. Label illustrative code separately from executable code.
7. Preserve conflicting interpretations instead of hiding them.
8. Separate standards requirements from best practices.
9. Do not present one project's architecture as universally applicable.
10. Require human approval for final publication.
11. Preserve the research evidence used for each published edition.
12. Never silently update a published edition when a source changes.

# 15. First publication: minimum viable scope

Avoid trying to cover every graph technology in the first edition.

Recommended MVP:

**Title:** Practical Ontology, Taxonomy and Knowledge Graph Engineering

Scope:

- RDF and RDFS.
- OWL 2.
- SKOS.
- SHACL.
- SPARQL.
- PROV-O.
- Protégé.
- ROBOT and ODK.
- FIBO.
- Wikibase.
- TerminusDB.
- pySHACL.

Primary case study: synthetic insurance policy data.

Required practical deliverables:

- One SKOS taxonomy.
- One OWL ontology.
- One RDF knowledge graph.
- A collection of SPARQL queries.
- SHACL validation shapes.
- A provenance example.
- An ontology build workflow.
- A document-to-knowledge-graph pipeline.
- Architecture diagrams.
- A technology comparison matrix.

The first edition should demonstrate the complete engineering lifecycle, not attempt exhaustive coverage of every product.

# 16. Success criteria

The Ebook Agent Builder is successful when it can:

- Research a technical domain systematically.
- Discover and inspect relevant open-source projects.
- Explain standards accurately.
- Build a structured research knowledge base.
- Produce traceable and reusable technical explanations.
- Generate practical tutorials and developer examples.
- Produce architecture guidance with explicit trade-offs.
- Validate examples and references.
- Publish consistent Markdown, EPUB, PDF and HTML editions.
- Maintain and update books without losing historical versions.

## Final principle

The Ebook Agent Builder should create more than documents.

It should create a **maintainable engineering knowledge product**:

- Research sources form the evidence base.
- Concepts and standards form the semantic foundation.
- Repository analysis provides implementation knowledge.
- Examples demonstrate practical application.
- Tutorials teach the subject.
- Developer guides explain implementation.
- Architecture guides explain system design.
- Validation and editorial workflows establish trust.

The ebook is the published view of that knowledge system, not the knowledge system itself.