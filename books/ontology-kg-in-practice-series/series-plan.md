# Ontology and Knowledge Graph Engineering in Practice

A standalone two-book series produced from the research collection in `synanton/` and the pinned Synanton project checkouts.

This series is separate from the three-volume publication proposed in `ebook_plan.md`; that earlier plan is unchanged.

## Volume I

**From Documents to Trustworthy Knowledge Graphs: A Standards-Based Engineering Demo**

A progressive, offline, standards-first book. Its synthetic insurance capstone uses RDF/RDFS, SKOS, OWL 2, SPARQL, SHACL, and PROV-O. Optional sidebars compare the generic patterns with public GraphLab and Ontony research fixtures.

## Volume II

**From Documents to Trusted Knowledge: Building, Testing, and Improving Domain-Specific AI Knowledge Systems**

An accessible but technically deep engineering book. It starts with familiar business problems, explains concepts in plain language, and then shows how Synanton addresses them. Its continuous worked example is a synthetic insurance knowledge application, from source-document ingestion through semantic interpretation, validation, graph construction, search, evidence-backed answers, and policy revision.

A companion [Insurance Developer Guide](volume-2-synanton/chapters/22-insurance-developer-guide.md) provides the practical implementation path. It must distinguish verified examples, adapted integrations, and proposed capabilities. The guide is not evidence that the full insurance pipeline already exists.

Insurance is the deep case study. Geography, Genealogy, and technical documentation are portability examples showing how shared source/evidence, execution, provenance, and evaluation capabilities can support different domain-specific vocabularies and validation rules.

The Experiment Factory is taught as a practical method: define a complete experiment, pin its inputs and stage implementations, preserve artifacts, compare replaceable components, and evaluate against independent expected results. The book does not claim an already deployed end-to-end SCEP → Ontony → Syntology → GraphLab → Platform insurance pipeline.

## Reading order

Volume I introduces semantic standards and the basic knowledge-graph concepts. Volume II assumes familiarity with software development but explains domain and knowledge-engineering concepts as they arise. Readers already comfortable with semantic standards may read Volume II independently.

## Publication status

Both volumes are **technical drafts** until their source, example, consistency, and publication gates pass. Example execution claims are centralized in `examples/generic-insurance/verification.json` and the relevant project-side verification records. The Volume II insurance developer walkthrough requires its own pinned, executable end-to-end evidence before any step is labelled Verified.
