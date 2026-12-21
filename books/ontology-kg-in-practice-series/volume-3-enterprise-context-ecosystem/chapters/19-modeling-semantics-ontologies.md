# Modeling Semantics and Ontologies

## Learning objectives and prerequisites

After this chapter, you should be able to:

- define core modeling constructs: concepts, types, properties, relationships, cardinality, constraints, and rules;
- compare RDF/OWL, property graphs, SQL semantic models, and catalog glossaries;
- translate a small business scenario between representations without claiming lossless equivalence;
- apply a modeling workflow that stays reviewable and testable.

Prerequisites are Chapter 2 and basic data modeling. Formal logic background is not required; Volume I covers RDF/OWL tutorials in depth.

## Why modeling still matters in the product era

Every context product has a model, even if it calls it fields, pages, objects, semantic models, or context sets. The model determines what questions can be answered, what constraints are enforceable, and how portable the knowledge is. Modeling is the deliberate part of semantic engineering; vendor UI conventions are not a substitute.

## Core constructs

| Construct | Meaning | Example (Northstar) |
|---|---|---|
| Concept / class / entity type | Category of things | `Account`, `Invoice`, `Contract` |
| Instance / individual | One thing of that type | Account `ENT-500` |
| Property / attribute | Data field or relation | `account_id`, `region`, `is_active` |
| Relationship / link | Typed connection between types | `Invoice billed_to Account` |
| Cardinality | How many links are allowed | An invoice has exactly one billing account |
| Constraint | Invariant on data | Amount must be non-negative; contract end after start |
| Rule | Conditional inference or business rule | Enterprise account requires a contract |
| Taxonomy | Hierarchy of concepts | Product categories, risk levels |
| Vocabulary | Controlled terms and synonyms | Region codes, status labels |
| Identifier | Key or unique name | Tax ID, account number, canonical ID |
| Action | Governed state transition | `IssueGoodwillCredit` |
| Policy | Who may do what under which condition | Support may propose credit up to USD 250 |

Separate **schema/model** (types and rules) from **instance data** (specific accounts/invoices). Many products blur this; good modeling keeps them testable.

## Representation choices

### RDF/OWL and SKOS

RDF represents triples (subject–predicate–object); RDFS/OWL add classes, properties, domains/ranges, hierarchies, and logical constructs; SKOS models taxonomies and controlled vocabularies; SHACL validates shapes [STD-RDF] [STD-RDFS] [STD-OWL2] [STD-SKOS] [STD-SHACL]. Strengths: open standards, graph data, reasoning, expressiveness, vocabulary reuse. Costs: learning curve, tooling, and performance for some workloads; reasoning must be deliberate.

### Property graphs

Nodes and typed, directed, property-bearing edges queried with Cypher/GQL-style languages. Strengths: intuitive traversal, flexible attributes, strong database performance. Costs: fewer standard logical semantics; constraints often database-specific; formal ontology reuse limited.

### SQL semantic models

Entities, dimensions, measures/metrics, join rules expressed in SQL/dbt or platform semantic layers. Strengths: high familiarity, governed analytics, Query compilation and testing. Costs: focused on tabular analytical grain; entity relationships beyond analytics, constraints, and actions are not natural.

### Catalog glossaries and typed pages

Business definitions and structured pages attached to assets. Strengths: accessible to stewards, integration with data governance. Costs: not necessarily formal logic; validation and machine reasoning depend on product.

### Mapping between representations

Map explicitly and document losses. For example, an OWL class `Invoice` with property `billedTo` mapping to a property graph `(:Invoice)-[:BILLED_TO]->(:Account)` must decide how cardinality, inverse properties, datatypes, and reasoning are handled. Similarly, a dbt metric cannot express arbitrary multi-hop existence constraints.

## A modeling workflow for newcomers

1. **Collect competency questions.** Write 5–15 questions the model must answer, including one permission-sensitive and one relationship/path question.
2. **Identify terms and definitions.** Use domain interviews and source schemas; record synonyms and conflicting definitions.
3. **Choose types and identifiers.** Model only what the questions require; decide canonical IDs separately from source keys.
4. **Define relationships and cardinality.** Specify direction, multiplicity, and temporal validity.
5. **Add constraints and rules.** Start with structural constraints (required fields, allowed values, uniqueness) before complex inference.
6. **Map to sources and metrics.** Bind properties to tables/documents; map metrics to the semantic layer; record evidence.
7. **Validate with data and questions.** Run SHACL or platform validation, query tests, and negative tests.
8. **Version and review.** Publish with owner, version, change rationale, and rollback plan.

## The definition conflict example

Finance defines **active customer** as any customer with a posted invoice in the last 90 days. Sales defines it as any customer with an open opportunity or order in the last 180 days. A naive model creates one property `is_active` and loses the conflict. A better model:

- defines an observable property or rule for `has_recent_posted_invoice` (90 days) and `has_recent_sales_activity` (180 days);
- establishes a governed `AccountingActiveCustomer` and `SalesActiveCustomer` concept with owners and definitions;
- defines an enterprise default `ActiveCustomer` only after a policy decision, or keeps scope explicit in queries and agent answers;
- requires any agent answer to state which definition was used.

This illustrates why modeling is partly a governance decision: some concepts cannot be resolved by more semantics alone.

## Worked use case

For Northstar's order-to-cash flow, model `Account`, `Invoice`, `Payment`, `SupportTicket`, and relationships `billed_to`, `paid_by`, `concerns`. Add constraints: invoice amount ≥ 0, invoice references one account, payment references one invoice. Define metric `overdue_balance` in the semantic layer and link it to ontology concepts. An agent question about overdue accounts with open tickets traverses relationships; a metric question uses the semantic layer; an answer explains which layer produced each fact.

## Practical verification and review

Use the modeling checklist on the Northstar ontology fixture:

- every type has a definition and owner;
- every relationship has direction and cardinality checked by a test;
- every metric has a formula, grain, and source;
- every constraint has a positive and negative fixture;
- conflicting definitions are either resolved with rationale or kept explicitly scoped;
- every model has a version and change note.

Expected outcome: a reviewer can point from a question to the model element and to the evidence/definition that justifies it.

## Common mistakes and trade-offs

- **Modeling for completeness instead of questions.** Large unused ontologies decay.
- **Conflating identifiers with types.** An account ID is data, not a class.
- **Encoding policy only in prompts.** Constraints and permissions belong in models/tools.
- **Overusing reasoning.** Inference can surprise users; document and test it.
- **Assuming OWL constraints behave like database validations.** Use SHACL or application validation where appropriate.
- **Ignoring temporal semantics.** Relationships and attributes may be valid only for a period.

## Exercises with expected outcomes

1. Write five competency questions for Northstar and select one type/relationship/constraint needed for each. **Expected:** traceable mapping from question to model element.
2. Model the active-customer conflict with two scoped concepts and an optional default. **Expected:** queries/answers can state which definition they used.
3. Map one metric from the semantic layer to ontology concepts and explain why the metric is not itself an ontology class. **Expected:** distinguishes analytical calculation from entity semantics.

## Summary

Modeling semantics defines types, properties, relationships, constraints, and rules; different representations — RDF/OWL, property graphs, SQL semantic models, and catalog glossaries — trade expressiveness, standards, familiarity, and operational fit. A question-driven, source-bound, versioned workflow keeps models useful. The active-customer conflict shows that modeling must connect to ownership and governance, not just syntax.

## References

- **[STD-RDF]** W3C, *RDF 1.1 Concepts and Abstract Syntax*, https://www.w3.org/TR/rdf11-concepts/.
- **[STD-RDFS]** W3C, *RDF Schema 1.1*, https://www.w3.org/TR/rdf-schema/.
- **[STD-OWL2]** W3C, *OWL 2 Web Ontology Language Document Overview*, https://www.w3.org/TR/owl2-overview/.
- **[STD-SKOS]** W3C, *SKOS Simple Knowledge Organization System Reference*, https://www.w3.org/TR/skos-reference/.
- **[STD-SHACL]** W3C, *Shapes Constraint Language (SHACL)*, https://www.w3.org/TR/shacl/.
- **[STD-SPARQL]** W3C, *SPARQL 1.1 Query Language*, https://www.w3.org/TR/sparql11-query/.
- **[EXAMPLE-NORTHSTAR]** Book companion, `examples/enterprise-context-ecosystem/ontology/` and README.
