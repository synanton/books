#!/usr/bin/env python3
"""Run the offline synthetic document-to-RDF pipeline.

The only promotion path is run_pipeline(). It validates source evidence,
versioned references, candidate structure, dispositions, SHACL, and SPARQL
expectations before writing build/trusted_graph.ttl. Tests use the same entry
point with in-memory mutations; there is no alternate or privileged promoter.
"""

from __future__ import annotations

import hashlib
import json
import platform
import sys
from importlib.metadata import version as installed_version
from pathlib import Path
from typing import Any, Callable

from pyshacl import validate as shacl_validate
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import OWL, RDF

ROOT = Path(__file__).resolve().parent
INS = Namespace("https://example.org/insurance/ontology#")
DATA = Namespace("https://example.org/insurance/data#")
PROV = Namespace("http://www.w3.org/ns/prov#")
DCTERMS = Namespace("http://purl.org/dc/terms/")
DIRECT_PACKAGES = ("rdflib", "pyshacl")
ALL_PACKAGES = DIRECT_PACKAGES + (
    "html5rdf",
    "owlrl",
    "packaging",
    "prettytable",
    "pyparsing",
    "wcwidth",
)

Mutator = Callable[[Any], None]


class GateError(RuntimeError):
    """A deterministic validation or promotion failure."""

    def __init__(self, code: str, message: str):
        super().__init__(f"{code}: {message}")
        self.code = code


def fail(code: str, message: str) -> None:
    raise GateError(code, message)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail("json_input", f"{path.name}: {exc}")


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        fail("jsonl_input", str(exc))
    for line_number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            fail("jsonl_input", f"{path.name}:{line_number}: {exc}")
        if not isinstance(record, dict):
            fail("jsonl_input", f"{path.name}:{line_number} is not an object")
        records.append(record)
    return records


def load_turtle(path: Path) -> Graph:
    graph = Graph()
    try:
        graph.parse(source=str(path), format="turtle")
    except Exception as exc:  # rdflib exposes several parser exception types.
        fail("rdf_parse", f"{path.name}: {exc}")
    return graph


def copy_graph(source: Graph) -> Graph:
    result = Graph()
    for prefix, namespace in source.namespaces():
        result.bind(prefix, namespace)
    for triple in source:
        result.add(triple)
    return result


def merge_graphs(*graphs: Graph) -> Graph:
    result = Graph()
    for graph in graphs:
        for prefix, namespace in graph.namespaces():
            result.bind(prefix, namespace)
        for triple in graph:
            result.add(triple)
    return result


def only(graph: Graph, subject: URIRef, predicate: URIRef, code: str) -> Any:
    values = list(graph.objects(subject, predicate))
    if len(values) != 1:
        fail(code, f"expected exactly one {predicate} for {subject}; got {len(values)}")
    return values[0]


def check_versions() -> dict[str, str]:
    requirements: dict[str, str] = {}
    for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            name, separator, version = line.partition("==")
            if not separator:
                fail("requirements", f"unpinned requirement: {line}")
            requirements[name] = version
    actual = {name: installed_version(name) for name in ALL_PACKAGES}
    for name, version in actual.items():
        if requirements.get(name) != version:
            fail(
                "requirements",
                f"{name} {version} does not match requirements.txt ({requirements.get(name)})",
            )
    return actual


def validate_contract(
    contract: dict[str, Any], ontology: Graph, taxonomy: Graph
) -> tuple[str, dict[str, str]]:
    """Resolve and pin local bytes and OWL versionInfo values."""
    if contract.get("contract_iri") != "https://example.org/insurance/contract/document-to-rdf-1.0.0":
        fail("contract_reference", "unexpected contract IRI")
    if contract.get("version") != "1.0.0":
        fail("contract_reference", "unexpected contract version")

    digests: dict[str, str] = {}
    for section_name in ("source", "ontology", "taxonomy"):
        section = contract.get(section_name, {})
        relative = Path(section.get("path", ""))
        if relative.is_absolute() or ".." in relative.parts:
            fail("contract_reference", f"unsafe {section_name} path: {relative}")
        path = ROOT / relative
        actual_digest = sha256(path)
        if actual_digest != section.get("sha256"):
            fail(
                f"{section_name}_reference",
                f"{relative} digest {actual_digest} != pinned {section.get('sha256')}",
            )
        digests[section_name] = actual_digest

    for graph, section_name in ((ontology, "ontology"), (taxonomy, "taxonomy")):
        section = contract[section_name]
        subject = URIRef(section["iri"])
        if (subject, RDF.type, OWL.Ontology) not in graph:
            fail(f"{section_name}_reference", f"{subject} is not an owl:Ontology")
        version = only(graph, subject, OWL.versionInfo, f"{section_name}_reference")
        if str(version) != section["version"]:
            fail(f"{section_name}_reference", "OWL versionInfo does not match contract")

    contract_digest = sha256(ROOT / "contract.json")
    digests["contract"] = contract_digest
    source_path = ROOT / contract["source"]["path"]
    try:
        source_path.read_bytes().decode("utf-8")
    except UnicodeDecodeError as exc:
        fail("source_encoding", str(exc))
    return source_path.read_text(encoding="utf-8"), digests


def validate_evidence_record(
    evidence: Any,
    source_text: str,
    contract: dict[str, Any],
    label: str,
) -> None:
    if not isinstance(evidence, dict):
        fail("evidence_shape", f"{label} is not an object")
    if evidence.get("path") != contract["source"]["path"]:
        fail("evidence_path", f"{label} has the wrong source path")
    start, end = evidence.get("start"), evidence.get("end")
    if (
        type(start) is not int
        or type(end) is not int
        or start < 0
        or end <= start
        or end > len(source_text)
    ):
        fail("evidence_offsets", f"{label} has invalid half-open offsets {start}:{end}")
    exact = evidence.get("exact")
    if not isinstance(exact, str) or not exact:
        fail("evidence_shape", f"{label} has no exact text")
    if source_text[start:end] != exact:
        fail(
            "evidence_span",
            f"{label} source slice does not equal exact text at {start}:{end}",
        )


def validate_proposals(
    proposals: list[dict[str, Any]], source_text: str, contract: dict[str, Any]
) -> dict[str, list[dict[str, Any]]]:
    expected: dict[str, list[dict[str, Any]]] = {}
    statement_ids: set[str] = set()
    required = {"proposal_id", "statement_id", "statement_kind", "surface", "relation", "qualifiers", "evidence"}
    for proposal in proposals:
        missing = required - proposal.keys()
        if missing:
            fail("proposal_shape", f"missing keys: {sorted(missing)}")
        proposal_id = proposal["proposal_id"]
        if proposal_id in expected:
            fail("proposal_identity", f"duplicate {proposal_id}")
        if proposal["statement_id"] in statement_ids:
            fail("proposal_identity", f"duplicate statement {proposal['statement_id']}")
        statement_ids.add(proposal["statement_id"])
        if proposal.get("source_sha256") != contract["source"]["sha256"]:
            fail("source_reference", f"{proposal_id} has the wrong source digest")
        if not isinstance(proposal["qualifiers"], dict):
            fail("proposal_shape", f"{proposal_id} qualifiers must be an object")
        validate_evidence_record(proposal["evidence"], source_text, contract, f"{proposal_id}.evidence")
        if proposal["evidence"]["exact"] != proposal["surface"]:
            fail("evidence_surface", f"{proposal_id} surface differs from primary evidence")

        spans = [proposal["evidence"]]
        qualifier_evidence = proposal.get("qualifier_evidence", {})
        if not isinstance(qualifier_evidence, dict):
            fail("proposal_shape", f"{proposal_id} qualifier_evidence must be an object")
        for qualifier in sorted(qualifier_evidence):
            evidence = qualifier_evidence[qualifier]
            validate_evidence_record(evidence, source_text, contract, f"{proposal_id}.{qualifier}")
            spans.append(evidence)
        expected[proposal_id] = spans
    if not proposals:
        fail("proposal_shape", "no proposals supplied")
    return expected


def validate_interpretations(
    interpretations: list[dict[str, Any]],
    proposals: list[dict[str, Any]],
    expected_spans: dict[str, list[dict[str, Any]]],
    contract: dict[str, Any],
    contract_digest: str,
    ontology: Graph,
    taxonomy: Graph,
) -> list[str]:
    proposal_ids = {proposal["proposal_id"] for proposal in proposals}
    by_proposal: dict[str, dict[str, Any]] = {}
    known_terms = set(ontology.subjects()) | set(taxonomy.subjects())
    accepted: list[str] = []

    for interpretation in interpretations:
        proposal_id = interpretation.get("proposal_id")
        if proposal_id not in proposal_ids or proposal_id in by_proposal:
            fail("interpretation_identity", f"invalid or duplicate proposal reference {proposal_id}")
        by_proposal[proposal_id] = interpretation
        if not interpretation.get("interpretation_id") or not interpretation.get("mapping_rationale"):
            fail("interpretation_shape", f"{proposal_id} lacks an IRI mapping rationale record")

        expected_contract = {
            "iri": contract["contract_iri"],
            "version": contract["version"],
            "sha256": contract_digest,
        }
        if interpretation.get("contract") != expected_contract:
            fail("contract_reference", f"{proposal_id} does not pin the current contract")
        for section_name in ("ontology", "taxonomy"):
            section = contract[section_name]
            expected_reference = {
                "iri": section["iri"],
                "version": section["version"],
                "sha256": section["sha256"],
            }
            if interpretation.get(section_name) != expected_reference:
                fail(
                    f"{section_name}_reference",
                    f"{proposal_id} does not pin the current {section_name}",
                )
        for mapping in interpretation.get("mappings", []):
            term = URIRef(mapping.get("term", ""))
            if term not in known_terms:
                fail("ontology_term", f"{proposal_id} maps to unknown term {term}")
            if not mapping.get("surface") or not mapping.get("source_element"):
                fail("interpretation_shape", f"{proposal_id} has an incomplete mapping")

        evidence_iris = interpretation.get("evidence_iris")
        if not isinstance(evidence_iris, list) or len(evidence_iris) != len(expected_spans[proposal_id]):
            fail("candidate_evidence", f"{proposal_id} has the wrong evidence IRI list")
        outcome = interpretation.get("outcome")
        decision = interpretation.get("disposition", {}).get("decision")
        hold_outcomes = contract["permitted_hold_outcomes"]
        if outcome != "mapped" and outcome not in hold_outcomes:
            fail("disposition_gate", f"{proposal_id} has invalid outcome {outcome}")
        if decision not in {"accept", "hold"}:
            fail("disposition_gate", f"{proposal_id} has invalid decision {decision}")
        if decision == "accept" and (
            outcome != contract["promotion"]["required_outcome"]
            or decision != contract["promotion"]["required_decision"]
        ):
            fail("disposition_gate", f"{proposal_id} cannot be accepted with outcome {outcome}")
        if outcome != "mapped" and decision != "hold":
            fail("disposition_gate", f"{proposal_id} unresolved outcome must be held")

        resources = interpretation.get("candidate_resources")
        if outcome == "mapped":
            if not interpretation.get("assertion_iri") or not interpretation.get("primary_resource"):
                fail("interpretation_shape", f"{proposal_id} lacks candidate identity")
            if not isinstance(resources, list) or not resources or resources[0] != interpretation["primary_resource"]:
                fail("candidate_ownership", f"{proposal_id} primary resource must head candidate_resources")
            if interpretation.get("review_item_iri") is not None:
                fail("candidate_ownership", f"{proposal_id} unexpectedly has a review item")
        else:
            if resources or interpretation.get("assertion_iri") is not None:
                fail("disposition_gate", f"{proposal_id} held outcome cannot own promotable resources")
            if not interpretation.get("review_item_iri"):
                fail("interpretation_shape", f"{proposal_id} held outcome lacks a review item")
        if decision == "accept":
            accepted.append(proposal_id)

    if set(by_proposal) != proposal_ids:
        fail("interpretation_identity", "each proposal must have exactly one interpretation")
    return sorted(accepted)


def validate_candidate_graph(
    candidate: Graph,
    seed: Graph,
    interpretations: list[dict[str, Any]],
    expected_spans: dict[str, list[dict[str, Any]]],
    contract: dict[str, Any],
    digests: dict[str, str],
) -> None:
    """Check RDF evidence mirrors JSON and every resource has one owner."""
    if list(candidate.subjects(RDF.type, INS.TrustedAssertion)):
        fail("graph_separation", "candidate graph contains TrustedAssertion records")
    if list(seed.subjects(RDF.type, INS.CandidateAssertion)) or list(seed.subjects(RDF.type, INS.ReviewItem)):
        fail("graph_separation", "trusted seed contains quarantine records")

    contract_iri = URIRef(contract["contract_iri"])
    expected_contract_values = {
        INS.contractVersion: contract["version"],
        INS.contractDigest: digests["contract"],
        INS.ontologyVersion: contract["ontology"]["version"],
        INS.ontologyDigest: digests["ontology"],
        INS.sourcePath: contract["source"]["path"],
        INS.sourceSha256: digests["source"],
    }
    for predicate, expected in expected_contract_values.items():
        if str(only(candidate, contract_iri, predicate, "candidate_contract")) != expected:
            fail("candidate_contract", f"candidate {predicate} mismatch")

    expected_assertions = {
        URIRef(item["assertion_iri"]) for item in interpretations if item["outcome"] == "mapped"
    }
    actual_assertions = set(candidate.subjects(RDF.type, INS.CandidateAssertion))
    if actual_assertions != expected_assertions:
        fail("candidate_ownership", "candidate assertion set differs from mapped interpretations")
    expected_reviews = {
        URIRef(item["review_item_iri"]) for item in interpretations if item["outcome"] != "mapped"
    }
    if set(candidate.subjects(RDF.type, INS.ReviewItem)) != expected_reviews:
        fail("candidate_ownership", "review item set differs from held interpretations")

    all_evidence_iris: set[URIRef] = set()
    for item in interpretations:
        proposal_id = item["proposal_id"]
        evidence_iris = [URIRef(value) for value in item["evidence_iris"]]
        all_evidence_iris.update(evidence_iris)
        for evidence_iri, expected in zip(evidence_iris, expected_spans[proposal_id], strict=True):
            if (evidence_iri, RDF.type, INS.Evidence) not in candidate:
                fail("candidate_evidence", f"missing Evidence type for {evidence_iri}")
            expected_values = {
                INS.sourceDocument: URIRef(contract["source"]["document_iri"]),
                INS.sourcePath: expected["path"],
                INS.sourceSha256: digests["source"],
                INS.startOffset: expected["start"],
                INS.endOffset: expected["end"],
                INS.evidenceText: expected["exact"],
            }
            for predicate, expected_value in expected_values.items():
                actual = only(candidate, evidence_iri, predicate, "candidate_evidence")
                comparable: Any = actual.toPython() if isinstance(actual, Literal) else actual
                if comparable != expected_value:
                    fail(
                        "candidate_evidence",
                        f"{evidence_iri} {predicate} value {comparable!r} != {expected_value!r}",
                    )

        if item["outcome"] == "mapped":
            assertion = URIRef(item["assertion_iri"])
            primary = URIRef(item["primary_resource"])
            if str(only(candidate, assertion, INS.proposalId, "candidate_ownership")) != proposal_id:
                fail("candidate_ownership", f"wrong proposal ID on {assertion}")
            if str(only(candidate, assertion, INS.interpretationId, "candidate_ownership")) != item["interpretation_id"]:
                fail("candidate_ownership", f"wrong interpretation ID on {assertion}")
            if only(candidate, assertion, INS.assertedResource, "candidate_ownership") != primary:
                fail("candidate_ownership", f"wrong primary resource on {assertion}")
            if only(candidate, assertion, INS.mappedByContract, "candidate_contract") != contract_iri:
                fail("candidate_contract", f"wrong contract on {assertion}")
            if set(candidate.objects(assertion, PROV.wasDerivedFrom)) != set(evidence_iris):
                fail("candidate_evidence", f"assertion evidence links differ for {proposal_id}")
            for resource_string in item["candidate_resources"]:
                resource = URIRef(resource_string)
                if only(candidate, resource, INS.memberOfAssertion, "candidate_ownership") != assertion:
                    fail("candidate_ownership", f"{resource} is not owned only by {assertion}")
                if evidence_iris[0] not in set(candidate.objects(resource, PROV.wasDerivedFrom)):
                    fail("candidate_evidence", f"{resource} lacks primary evidence")
        else:
            review = URIRef(item["review_item_iri"])
            if str(only(candidate, review, INS.reviewProposalId, "candidate_ownership")) != proposal_id:
                fail("candidate_ownership", f"wrong proposal ID on {review}")
            if str(only(candidate, review, INS.reviewOutcome, "disposition_gate")) != item["outcome"]:
                fail("disposition_gate", f"wrong outcome on {review}")
            if set(candidate.objects(review, PROV.wasDerivedFrom)) != {evidence_iris[0]}:
                fail("candidate_evidence", f"wrong review evidence for {proposal_id}")

    if set(candidate.subjects(RDF.type, INS.Evidence)) != all_evidence_iris:
        fail("candidate_evidence", "unreferenced or missing Evidence individuals")


def check_shacl(data_graph: Graph, shapes: Graph, ont_graph: Graph, label: str) -> str:
    conforms, _, report_text = shacl_validate(
        data_graph=data_graph,
        shacl_graph=shapes,
        ont_graph=ont_graph,
        inference="none",
        advanced=True,
        abort_on_first=False,
        allow_infos=False,
        allow_warnings=False,
        debug=False,
    )
    if not conforms:
        fail(f"{label}_shacl", str(report_text))
    return str(report_text)


def promote(
    candidate: Graph,
    seed: Graph,
    interpretations: list[dict[str, Any]],
    accepted: list[str],
) -> Graph:
    """Copy only accepted owned resources and attach new trusted records."""
    accepted_set = set(accepted)
    trusted = copy_graph(seed)
    for prefix, namespace in candidate.namespaces():
        trusted.bind(prefix, namespace)
    by_id = {item["proposal_id"]: item for item in interpretations}

    # A link into another candidate assertion is a dependency: its owner must
    # also be accepted. This prevents dangling or selectively trusted claims.
    for proposal_id in accepted:
        for resource_string in by_id[proposal_id]["candidate_resources"]:
            resource = URIRef(resource_string)
            for _, _, obj in candidate.triples((resource, None, None)):
                owners = list(candidate.objects(obj, INS.memberOfAssertion))
                for owner in owners:
                    dependency = str(only(candidate, owner, INS.proposalId, "candidate_ownership"))
                    if dependency not in accepted_set:
                        fail(
                            "promotion_closure",
                            f"{proposal_id} depends on non-accepted assertion {dependency}",
                        )

    contract_iri = URIRef(by_id[accepted[0]]["contract"]["iri"]) if accepted else None
    if contract_iri is not None:
        for triple in candidate.triples((contract_iri, None, None)):
            trusted.add(triple)

    for proposal_id in accepted:
        item = by_id[proposal_id]
        evidence_iris = [URIRef(value) for value in item["evidence_iris"]]
        for resource_string in item["candidate_resources"]:
            resource = URIRef(resource_string)
            for _, predicate, obj in candidate.triples((resource, None, None)):
                if predicate != INS.memberOfAssertion:
                    trusted.add((resource, predicate, obj))
        for evidence in evidence_iris:
            for triple in candidate.triples((evidence, None, None)):
                trusted.add(triple)

        trusted_assertion = DATA[f"trusted-{proposal_id}"]
        trusted.add((trusted_assertion, RDF.type, INS.TrustedAssertion))
        trusted.add((trusted_assertion, INS.proposalId, Literal(proposal_id)))
        trusted.add((trusted_assertion, INS.interpretationId, Literal(item["interpretation_id"])))
        trusted.add((trusted_assertion, INS.assertedResource, URIRef(item["primary_resource"])))
        trusted.add((trusted_assertion, INS.mappedByContract, contract_iri))
        for evidence in evidence_iris:
            trusted.add((trusted_assertion, PROV.wasDerivedFrom, evidence))

    if list(trusted.subjects(RDF.type, INS.CandidateAssertion)) or list(trusted.subjects(RDF.type, INS.ReviewItem)):
        fail("graph_separation", "quarantine records leaked into trusted graph")
    return trusted


def run_queries(
    trusted: Graph,
    candidate_data: Graph,
    ont_graph: Graph,
    expectations: dict[str, Any],
) -> list[dict[str, Any]]:
    query_graphs = {
        "trusted": merge_graphs(trusted, ont_graph),
        "candidate": merge_graphs(candidate_data, ont_graph),
    }
    expected_queries = expectations.get("queries", {})
    query_paths = sorted((ROOT / "queries").glob("*.rq"))
    if {path.name for path in query_paths} != set(expected_queries):
        fail("query_expectation", "query files and expectation keys differ")

    output: list[dict[str, Any]] = []
    for path in query_paths:
        expected = expected_queries[path.name]
        graph_name = expected["graph"]
        try:
            result = query_graphs[graph_name].query(path.read_text(encoding="utf-8"))
            columns = [str(variable) for variable in result.vars]
            rows = [
                {str(variable): str(row[variable]) for variable in result.vars if row[variable] is not None}
                for row in result
            ]
        except Exception as exc:
            fail("query_execution", f"{path.name}: {exc}")
        actual = {"graph": graph_name, "columns": columns, "rows": rows}
        if actual != expected:
            fail(
                "query_expectation",
                f"{path.name} differs:\nactual={json.dumps(actual, sort_keys=True)}\n"
                f"expected={json.dumps(expected, sort_keys=True)}",
            )
        output.append({"file": path.name, **actual, "row_count": len(rows)})
    return output


def run_pipeline(
    output_dir: Path,
    *,
    proposal_mutator: Mutator | None = None,
    interpretation_mutator: Mutator | None = None,
    candidate_mutator: Mutator | None = None,
) -> dict[str, Any]:
    """Execute all gates, then atomically enough emit only successful outputs.

    Mutators exist solely for negative tests. They alter parsed in-memory inputs
    before the same production gates; no mutator is used by the CLI demo.
    """
    output_dir = Path(output_dir)
    try:
        output_dir.resolve().relative_to(ROOT.resolve())
    except ValueError:
        fail("output_path", "output directory must remain inside the example workspace")
    if output_dir.resolve() == ROOT.resolve():
        fail("output_path", "refusing to use the artifact root as a build directory")

    package_versions = check_versions()
    contract = load_json(ROOT / "contract.json")
    ontology = load_turtle(ROOT / "ontology.ttl")
    taxonomy = load_turtle(ROOT / "taxonomy.ttl")
    shapes = load_turtle(ROOT / "shapes.ttl")
    candidate = load_turtle(ROOT / "candidate_graph.ttl")
    seed = load_turtle(ROOT / "trusted_seed.ttl")
    source_text, digests = validate_contract(contract, ontology, taxonomy)

    proposals = load_jsonl(ROOT / "proposals.jsonl")
    interpretations = load_jsonl(ROOT / "interpretations.jsonl")
    if proposal_mutator:
        proposal_mutator(proposals)
    if interpretation_mutator:
        interpretation_mutator(interpretations)
    if candidate_mutator:
        candidate_mutator(candidate)

    expected_spans = validate_proposals(proposals, source_text, contract)
    accepted = validate_interpretations(
        interpretations,
        proposals,
        expected_spans,
        contract,
        digests["contract"],
        ontology,
        taxonomy,
    )
    validate_candidate_graph(candidate, seed, interpretations, expected_spans, contract, digests)

    ont_graph = merge_graphs(ontology, taxonomy)
    candidate_data = merge_graphs(seed, candidate)
    candidate_shacl_report = check_shacl(candidate_data, shapes, ont_graph, "candidate")
    trusted = promote(candidate, seed, interpretations, accepted)
    trusted_shacl_report = check_shacl(trusted, shapes, ont_graph, "trusted")
    query_results = run_queries(
        trusted,
        candidate_data,
        ont_graph,
        load_json(ROOT / "query_expectations.json"),
    )

    held = sorted(
        item["proposal_id"]
        for item in interpretations
        if item["disposition"]["decision"] != "accept"
    )
    report = {
        "status": "passed",
        "offline_runtime": True,
        "python": platform.python_version(),
        "packages": package_versions,
        "digests": digests,
        "checks": {
            "proposal_count": len(proposals),
            "evidence_spans_verified": sum(len(spans) for spans in expected_spans.values()),
            "contract_and_ontology_references": "passed",
            "candidate_structure": "passed",
            "candidate_shacl": {"conforms": True, "report": candidate_shacl_report},
            "trusted_shacl": {"conforms": True, "report": trusted_shacl_report},
            "promotion_gating": "passed",
            "query_expectations": "passed",
        },
        "promoted_proposals": accepted,
        "held_proposals": held,
        "candidate_triples": len(candidate),
        "trusted_triples": len(trusted),
        "queries": [
            {"file": result["file"], "graph": result["graph"], "row_count": result["row_count"]}
            for result in query_results
        ],
    }

    # No trusted or success artifact is written before every gate has passed.
    output_dir.mkdir(parents=True, exist_ok=True)
    trusted.serialize(destination=str(output_dir / "trusted_graph.ttl"), format="turtle")
    (output_dir / "query_results.json").write_text(
        json.dumps(query_results, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (output_dir / "report.json").write_text(
        json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return report


def main() -> int:
    try:
        report = run_pipeline(ROOT / "build")
    except GateError as exc:
        print(f"GATE FAILED [{exc.code}]\n{exc}", file=sys.stderr)
        return 1
    print(
        "PASS: "
        f"{report['checks']['evidence_spans_verified']} evidence spans; "
        f"{len(report['promoted_proposals'])} promoted, {len(report['held_proposals'])} held; "
        f"SHACL candidate+trusted; {len(report['queries'])} queries."
    )
    print(f"Trusted graph: build/trusted_graph.ttl ({report['trusted_triples']} triples)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
