#!/usr/bin/env python3
"""Assemble, validate, and publish the four-book series.

The script uses only the Python standard library for discovery and validation,
then invokes locally installed Pandoc and XeLaTeX.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
BOOKS = ROOT / "books" / "ontology-kg-in-practice-series"
DIST = ROOT / "dist"
CSS = ROOT / "publishers" / "book.css"
DIAGRAMS = BOOKS / "shared" / "diagrams"
DIAGRAM_BUILD = DIAGRAMS / "build"
DIAGRAM_FILTER = ROOT / "publishers" / "diagram-filter.lua"
PDF_FIGURE_HEADER = ROOT / "publishers" / "pdf-figures.tex"
DIAGRAM_SCRIPT = ROOT / "publishers" / "build_diagrams.py"
DIAGRAM_DIST = DIST / "diagrams"
SOURCE_CATALOG = ROOT / "knowledge-base" / "sources" / "source-catalog.jsonl"
CLAIM_REGISTER = ROOT / "knowledge-base" / "claims" / "claim-register.jsonl"
REPOSITORY_STATUS = ROOT / "knowledge-base" / "repository-status" / "status.json"
PRODUCT_CATALOG = ROOT / "knowledge-base" / "products" / "product-catalog.json"
PRODUCT_STATUS = ROOT / "knowledge-base" / "products" / "product-status.json"
TODAY = date.today().isoformat()
RELEASE_VERSION = (
    os.environ.get("BOOK_RELEASE_VERSION")
    or os.environ.get("RELEASE_VERSION")
    or os.environ.get("RELEASE_TAG")
    or ""
).strip()
DISPLAY_DATE = f"Release {RELEASE_VERSION} · {TODAY}" if RELEASE_VERSION else TODAY
MIN_DIAGRAMS = {1: 10, 2: 15, 3: 25, 4: 15}

REQUIRED_SECTIONS = (
    "learning objectives",
    "mistake",
    "exercise",
    "summary",
    "references",
)
PRACTICAL_SECTIONS = (
    "verification",
    "review",
    "evaluation",
    "acceptance",
    "test",
    "readiness",
)
PRODUCT_CHAPTER_SECTIONS = (
    "at a glance",
    "the problem it solves",
    "conceptual model",
    "architecture and components",
    "feature walkthrough",
    "quick start",
    "worked use case",
    "advantages and disadvantages",
    "limitations and risks",
    "interoperability",
    "when to choose it",
    "practical verification and review",
)

LINK_RE = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
IMAGE_SVG_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+\.svg)(?:\s+\"[^\"]*\")?\)")
CITATION_RE = re.compile(r"\[([A-Z][A-Z0-9]+(?:-[A-Z0-9]+)+)\]")
H1_RE = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)


@dataclass(frozen=True)
class Volume:
    volume_id: str
    number: int
    title: str
    subtitle: str
    description: str
    expected_chapters: int
    stem: str

    @property
    def directory(self) -> Path:
        return BOOKS / self.volume_id

    @property
    def index(self) -> Path:
        return self.directory / "index.md"


VOLUMES = (
    Volume(
        volume_id="volume-1-generic-demo",
        number=1,
        title="From Documents to Trustworthy Knowledge Graphs",
        subtitle="A Standards-Based Engineering Demo",
        description=(
            "An offline, standards-first book that builds and evaluates an "
            "evidence-bearing insurance knowledge graph with RDF, SKOS, OWL, "
            "SPARQL, SHACL, and PROV-O."
        ),
        expected_chapters=18,
        stem="volume-1-from-documents-to-trustworthy-knowledge-graphs",
    ),
    Volume(
        volume_id="volume-2-synanton",
        number=2,
        title="From Documents to Trusted Knowledge",
        subtitle="Building, Testing, and Improving Domain-Specific AI Knowledge Systems",
        description=(
            "An accessible, technically deep guide to building domain-specific "
            "knowledge systems from business documents, with insurance as the "
            "continuous example and explicit evidence boundaries for Synanton "
            "components, integrations, governance, and evaluation."
        ),
        expected_chapters=22,
        stem="volume-2-from-documents-to-trusted-knowledge",
    ),
    Volume(
        volume_id="volume-3-enterprise-context-ecosystem",
        number=3,
        title="Enterprise Context Ecosystem",
        subtitle="Products, Architecture, and Practical Engineering for AI-Ready Knowledge",
        description=(
            "A product-oriented, evidence-labelled field guide to enterprise "
            "context products, semantic and operational ontologies, reference "
            "architecture, governance, agent integration, evaluation, and "
            "ecosystem selection."
        ),
        expected_chapters=24,
        stem="volume-3-enterprise-context-ecosystem",
    ),
    Volume(
        volume_id="volume-4-domain-adaptive-intelligence",
        number=4,
        title="Domain Adaptive Intelligence",
        subtitle="Engineering Domain-Specific Document Intelligence with Specialized Models, Expert Feedback, and Controlled Learning",
        description=(
            "A practical engineering guide to domain-adaptive document intelligence: "
            "multimodal parsing, ontology- and schema-guided extraction, specialized "
            "small models, large-model teacher supervision, human review, dataset "
            "engineering, fine-tuning, distillation, evaluation, model governance, "
            "and continuous improvement."
        ),
        expected_chapters=21,
        stem="volume-4-domain-adaptive-intelligence",
    ),
)


COMPANION_DIR = ROOT / "books" / "companions" / "llm-explained-visually"
COMPANION_ID = "llm-explained-visually"
COMPANION_TITLE = "LLMs as a Rail Yard — Explained Visually"
COMPANION_SUBTITLE = "From Tokens to Specialized Small Language Models"
COMPANION_STEM = "llm-explained-visually"
COMPANION_EXPECTED_CHAPTERS = 21
COMPANION_EXPECTED_FIGURES = 16
COMPANION_CHAPTER_RE = re.compile(r"^## (\d+)\. (.+?)\s*$", re.MULTILINE)
COMPANION_FIGURE_RE = re.compile(
    r"^!\[([^\]]+)\]\(((?:assets/)?diagrams/[^)]+\.svg)\)\{#(fig-[a-z0-9-]+)\}$",
    re.MULTILINE,
)
COMPANION_IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)\)")


class BuildError(RuntimeError):
    pass


def run(command: list[str], cwd: Path = ROOT, timeout: int = 300) -> subprocess.CompletedProcess[str]:
    executable = shutil.which(command[0])
    if executable is None:
        raise BuildError(f"required executable not found: {command[0]}")
    completed = subprocess.run(
        [executable, *command[1:]],
        cwd=cwd,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
    )
    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout).strip()
        raise BuildError(f"command failed ({completed.returncode}): {' '.join(command)}\n{detail}")
    return completed


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_jsonl(path: Path, id_field: str) -> list[dict]:
    if not path.is_file():
        raise BuildError(f"missing registry: {path}")
    records: list[dict] = []
    ids: set[str] = set()
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise BuildError(f"{path}:{line_number}: invalid JSON: {exc}") from exc
        if id_field not in record:
            raise BuildError(f"{path}:{line_number}: missing {id_field}")
        if record[id_field] in ids:
            raise BuildError(f"{path}:{line_number}: duplicate {id_field} {record[id_field]}")
        ids.add(record[id_field])
        records.append(record)
    if not records:
        raise BuildError(f"empty registry: {path}")
    return records


def read_product_registries() -> tuple[dict, dict]:
    """Validate the Volume III product catalog and status snapshot."""

    required_product_fields = {
        "product_id",
        "vendor",
        "official_name",
        "category",
        "official_url",
        "docs_url",
        "release_status",
    }
    required_status_fields = {
        "product_id",
        "vendor",
        "official_name",
        "category",
        "release_status",
        "last_checked",
        "review_owner",
    }
    records: dict[str, dict] = {}
    for path, required in (
        (PRODUCT_CATALOG, required_product_fields),
        (PRODUCT_STATUS, required_status_fields),
    ):
        if not path.is_file():
            raise BuildError(f"missing product registry: {path}")
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise BuildError(f"{path}: invalid JSON: {exc}") from exc
        items = data.get("products")
        if not isinstance(items, list) or not items:
            raise BuildError(f"{path}: no product records")
        ids: set[str] = set()
        for number, item in enumerate(items, 1):
            missing = sorted(required - set(item))
            if missing:
                raise BuildError(f"{path}: product {number} missing {', '.join(missing)}")
            if item["product_id"] in ids:
                raise BuildError(f"{path}: duplicate product_id {item['product_id']}")
            ids.add(item["product_id"])
        records[path.name] = data
    catalog_ids = {item["product_id"] for item in records["product-catalog.json"]["products"]}
    status_ids = {item["product_id"] for item in records["product-status.json"]["products"]}
    if catalog_ids != status_ids:
        raise BuildError(
            "product catalog/status mismatch: "
            f"catalog-only={sorted(catalog_ids - status_ids)}, status-only={sorted(status_ids - catalog_ids)}"
        )
    return records["product-catalog.json"], records["product-status.json"]


def strip_code_fences(text: str) -> str:
    output: list[str] = []
    fenced = False
    marker = ""
    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            candidate = stripped[:3]
            if not fenced:
                fenced = True
                marker = candidate
            elif candidate == marker:
                fenced = False
            output.append("")
            continue
        output.append("" if fenced else line)
    return "\n".join(output)


def local_links(text: str) -> list[tuple[str, str]]:
    links: list[tuple[str, str]] = []
    for match in LINK_RE.finditer(strip_code_fences(text)):
        target = match.group(2).strip("<>")
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        if target.startswith("//"):
            continue
        links.append((match.group(1).strip(), target))
    return links


CHAPTER_FILENAME_RE = re.compile(r"^(\d{2})-.+\.md$")


def chapter_number(path: Path) -> int:
    match = CHAPTER_FILENAME_RE.match(path.name)
    if not match:
        raise BuildError(f"chapter filename must start with a two-digit chapter number: {path}")
    return int(match.group(1))


def discover_chapters(volume: Volume) -> list[Path]:
    if not volume.index.is_file():
        raise BuildError(f"missing volume index: {volume.index}")
    index_text = volume.index.read_text(encoding="utf-8")
    paths: list[Path] = []
    seen: set[Path] = set()
    for _, target in local_links(index_text):
        raw = unquote(target.split("#", 1)[0])
        if not raw.startswith("chapters/") or not raw.endswith(".md"):
            continue
        path = (volume.directory / raw).resolve()
        if path in seen:
            raise BuildError(f"{volume.volume_id}: duplicate chapter link {raw}")
        if not path.is_file():
            raise BuildError(f"{volume.volume_id}: chapter link does not exist: {raw}")
        if path.parent != (volume.directory / "chapters").resolve():
            raise BuildError(f"{volume.volume_id}: chapter outside chapters directory: {raw}")
        seen.add(path)
        paths.append(path)
    actual = sorted((volume.directory / "chapters").glob("*.md"))
    if len(paths) != volume.expected_chapters:
        raise BuildError(
            f"{volume.volume_id}: index lists {len(paths)} chapters; expected {volume.expected_chapters}"
        )
    if set(paths) != set(actual):
        missing = sorted(path.name for path in set(actual) - set(paths))
        extra = sorted(path.name for path in set(paths) - set(actual))
        raise BuildError(f"{volume.volume_id}: index/files mismatch; unlisted={missing}, missing={extra}")
    numbers = [chapter_number(path) for path in paths]
    expected = list(range(1, volume.expected_chapters + 1))
    if numbers != expected:
        raise BuildError(
            f"{volume.volume_id}: chapter links are out of order or numbering is not continuous; "
            f"index order={numbers}, expected={expected}"
        )
    return paths


def validate_chapter(path: Path, source_ids: set[str]) -> dict:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    if len(text.splitlines()) < 80:
        errors.append("chapter is unexpectedly short")
    if text.count("```") % 2:
        errors.append("unbalanced fenced code blocks")
    h1 = H1_RE.search(text)
    if not h1:
        errors.append("missing level-1 chapter heading")
    headings = "\n".join(
        line.lower()
        for line in text.splitlines()
        if re.match(r"^#{2,6}\s+", line)
    )
    for section in REQUIRED_SECTIONS:
        if section not in headings:
            errors.append(f"missing section heading containing '{section}'")
    if not any(section in headings for section in PRACTICAL_SECTIONS):
        errors.append(
            "missing practical verification/review/evaluation/acceptance/test heading"
        )
    if path.parent.parent.name == "volume-3-enterprise-context-ecosystem":
        try:
            chapter_number = int(path.name.split("-", 1)[0])
        except ValueError:
            chapter_number = 0
        if 6 <= chapter_number <= 16:
            for section in PRODUCT_CHAPTER_SECTIONS:
                if section not in headings:
                    errors.append(
                        f"product chapter missing section heading containing '{section}'"
                    )
    citations = set(CITATION_RE.findall(strip_code_fences(text)))
    references_text = text.rsplit("\n## References", 1)[-1]
    reference_ids = set(CITATION_RE.findall(references_text))
    if not reference_ids:
        errors.append("no resolvable bracketed source IDs in References")
    unresolved = sorted(citations - reference_ids - source_ids)
    if unresolved:
        errors.append(f"source IDs used but not resolved: {', '.join(unresolved)}")
    for _, target in IMAGE_SVG_RE.findall(text):
        resolved = (path.parent / unquote(target.split("#", 1)[0])).resolve()
        if not resolved.is_file():
            errors.append(f"missing diagram image: {target}")
    return {
        "file": str(path.relative_to(ROOT)),
        "lines": len(text.splitlines()),
        "citation_ids": sorted(citations),
        "errors": errors,
    }


VERIFICATION_DATE_RE = re.compile(
    r"(?i)(?:recorded|executed[^\n]*?\bon)\D*?(\d{4}-\d{2}-\d{2})"
)


def validate_verification_dates(root: Path = ROOT) -> list[str]:
    """Reject verification records dated after the current build date."""
    errors: list[str] = []
    for path in sorted((root / "examples").glob("*/VERIFICATION.md")):
        text = path.read_text(encoding="utf-8")
        matches = VERIFICATION_DATE_RE.findall(text)
        if not matches:
            errors.append(f"{path.relative_to(root)}: no recorded/executed date found")
        for raw_date in matches:
            try:
                recorded = date.fromisoformat(raw_date)
            except ValueError:
                errors.append(
                    f"{path.relative_to(root)}: invalid verification date {raw_date!r}"
                )
                continue
            if recorded > date.fromisoformat(TODAY):
                errors.append(
                    f"{path.relative_to(root)}: verification date {raw_date} is later "
                    f"than the build date {TODAY}"
                )
    return errors


def companion_inventory(book_text: str) -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    chapters: list[dict] = []
    for match in COMPANION_CHAPTER_RE.finditer(book_text):
        line = book_text[: match.start()].count("\n") + 1
        chapters.append(
            {"number": int(match.group(1)), "title": match.group(2).strip(), "line": line}
        )
    figures: list[dict] = []
    for match in COMPANION_FIGURE_RE.finditer(book_text):
        line = book_text[: match.start()].count("\n") + 1
        svg = match.group(2)
        figures.append(
            {
                "id": match.group(3),
                "caption": match.group(1),
                "svg": svg,
                "dot": svg.replace(".svg", ".dot"),
                "line": line,
            }
        )
    if "### Recommended primary sources" not in book_text:
        raise BuildError("companion manuscript missing recommended primary sources")
    ref_section = book_text.split("### Recommended primary sources", 1)[1]
    primary_text, docs_text = ref_section.split("Useful documentation:", 1)
    primary: list[dict] = []
    for line in primary_text.splitlines():
        match = re.match(r"^(\d+)\. (.+?)\s+(https?://\S+)$", line.strip())
        if match:
            primary.append(
                {
                    "number": int(match.group(1)),
                    "citation": match.group(2),
                    "url": match.group(3),
                }
            )
    documentation: list[dict] = []
    for line in docs_text.splitlines():
        match = re.match(r"^-\s+(.+?):\s+(https?://\S+)$", line.strip())
        if match:
            documentation.append({"name": match.group(1), "url": match.group(2)})
    return chapters, figures, primary, documentation


def validate_companion_manuscript() -> dict:
    if not COMPANION_DIR.is_dir():
        raise BuildError(f"missing companion directory: {COMPANION_DIR}")
    book_path = COMPANION_DIR / "book.md"
    metadata_path = COMPANION_DIR / "metadata.yaml"
    provenance_path = COMPANION_DIR / "PROVENANCE.json"
    for required in (book_path, metadata_path, provenance_path, COMPANION_DIR / "editorial-contract.md"):
        if not required.is_file():
            raise BuildError(f"missing companion file: {required}")
    errors: list[str] = []
    book_text = book_path.read_text(encoding="utf-8")
    metadata_text = metadata_path.read_text(encoding="utf-8")
    provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
    chapters, figures, primary_refs, documentation_refs = companion_inventory(book_text)

    if len(chapters) != COMPANION_EXPECTED_CHAPTERS:
        errors.append(
            f"companion has {len(chapters)} numbered chapters; expected {COMPANION_EXPECTED_CHAPTERS}"
        )
    if [chapter["number"] for chapter in chapters] != list(range(1, COMPANION_EXPECTED_CHAPTERS + 1)):
        errors.append("companion chapter numbering is not continuous 1..21")
    if len(figures) != COMPANION_EXPECTED_FIGURES:
        errors.append(f"companion has {len(figures)} figures; expected {COMPANION_EXPECTED_FIGURES}")
    figure_ids = [figure["id"] for figure in figures]
    if len(figure_ids) != len(set(figure_ids)):
        errors.append("companion figure IDs are not unique")
    for figure in figures:
        for key in ("svg", "dot"):
            asset = COMPANION_DIR / figure[key]
            if not asset.is_file() or asset.stat().st_size == 0:
                errors.append(f"companion figure missing asset: {figure[key]}")
    for label, target in local_links(book_text):
        path_part = unquote(target.split("#", 1)[0])
        if not path_part:
            continue
        resolved = (book_path.parent / path_part).resolve()
        if not resolved.exists():
            errors.append(f"companion broken local link {target!r} ({label})")
    if "docs/books/llm-explained-visually/" in book_text:
        errors.append("companion manuscript retains source-repository path literals")
    if not metadata_text.startswith("---\n"):
        errors.append("companion metadata.yaml lacks YAML front matter")
    for key in ("title", "subtitle", "author", "date", "lang", "rights", "publisher", "description"):
        if not re.search(rf"^{key}:\s*\S", metadata_text, re.MULTILINE):
            errors.append(f"companion metadata missing {key}")

    if provenance.get("source", {}).get("revision") != "e0e83197c6e4b021e7d43584d152d813fb4c1b4d":
        errors.append("companion provenance source revision mismatch")
    if provenance.get("title") != COMPANION_TITLE:
        errors.append("companion provenance title mismatch")
    if provenance.get("canonical", {}).get("book_sha256") != sha256(book_path):
        errors.append("companion book.md hash differs from PROVENANCE.json")
    if provenance.get("canonical", {}).get("metadata_sha256") != sha256(metadata_path):
        errors.append("companion metadata.yaml hash differs from PROVENANCE.json")
    if provenance.get("chapter_inventory") != chapters:
        errors.append("companion chapter inventory differs from PROVENANCE.json")
    if provenance.get("figure_inventory") != figures:
        errors.append("companion figure inventory differs from PROVENANCE.json")
    reference_inventory = provenance.get("reference_inventory", {})
    if reference_inventory.get("recommended_primary_sources") != primary_refs:
        errors.append("companion primary reference inventory differs from PROVENANCE.json")
    if reference_inventory.get("useful_documentation") != documentation_refs:
        errors.append("companion documentation inventory differs from PROVENANCE.json")
    if len(primary_refs) != 28 or len(documentation_refs) != 6:
        errors.append("companion reference inventory changed unexpectedly")
    experiment_paths = (
        "experiments/run_tokenizer_experiment.py",
        "experiments/run_attention_head_experiment.py",
        "experiments/run_multimodal_token_budget.py",
        "experiments/corpus/manifest.json",
        "experiments/tokenizer_experiment_results.json",
        "experiments/attention_head_experiment_results.json",
        "experiments/multimodal_token_budget_results.json",
    )
    for relative in experiment_paths:
        if not (COMPANION_DIR / relative).is_file():
            errors.append(f"companion experiment artifact missing: {relative}")
    for result_name in (
        "tokenizer_experiment_results.json",
        "attention_head_experiment_results.json",
        "multimodal_token_budget_results.json",
    ):
        result_path = COMPANION_DIR / "experiments" / result_name
        if result_path.is_file():
            try:
                json.loads(result_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                errors.append(f"companion result JSON invalid: {result_name}: {exc}")
    if errors:
        raise BuildError("companion validation failed:\n- " + "\n- ".join(errors))
    return {
        "chapters": chapters,
        "figures": figures,
        "primary_reference_count": len(primary_refs),
        "documentation_reference_count": len(documentation_refs),
        "provenance": provenance,
    }


def _svg_signature(svg_text: str) -> tuple[tuple[str, ...], tuple[str, ...]]:
    root = ET.fromstring(svg_text)
    titles: list[str] = []
    texts: list[str] = []
    for element in root.iter():
        local_name = element.tag.rsplit("}", 1)[-1]
        value = "".join(element.itertext()).strip()
        if not value:
            continue
        if local_name == "title":
            titles.append(value)
        elif local_name == "text":
            texts.append(value)
    return tuple(sorted(titles)), tuple(sorted(texts))


def render_companion_diagrams() -> int:
    diagrams_dir = COMPANION_DIR / "assets" / "diagrams"
    dots = sorted(diagrams_dir.glob("*.dot"))
    if len(dots) != COMPANION_EXPECTED_FIGURES:
        raise BuildError(
            f"companion has {len(dots)} Graphviz sources; expected {COMPANION_EXPECTED_FIGURES}"
        )
    main_diagram_names = {path.stem for path in DIAGRAMS.glob("*.dot")}
    companion_names = {dot.stem for dot in dots}
    collisions = sorted(main_diagram_names & companion_names)
    if collisions:
        raise BuildError(f"companion/main diagram filename collisions: {collisions}")
    for dot in dots:
        svg = dot.with_suffix(".svg")
        if not svg.is_file():
            raise BuildError(f"companion diagram missing committed SVG: {svg}")
        committed = svg.read_text(encoding="utf-8")
        try:
            committed_signature = _svg_signature(committed)
        except ET.ParseError as exc:
            raise BuildError(f"companion diagram invalid SVG {svg}: {exc}") from exc
        with tempfile.TemporaryDirectory() as tmpdir:
            generated_svg = Path(tmpdir) / f"{dot.stem}.svg"
            run(["dot", "-Tsvg", str(dot), "-o", str(generated_svg)], cwd=ROOT)
            try:
                generated_signature = _svg_signature(generated_svg.read_text(encoding="utf-8"))
            except ET.ParseError as exc:
                raise BuildError(f"Graphviz produced invalid SVG for {dot}: {exc}") from exc
        if committed_signature != generated_signature:
            raise BuildError(
                f"companion SVG out of date: {svg}; regenerate from {dot.name}"
            )
        dest_svg = DIAGRAM_DIST / f"{dot.stem}.svg"
        dest_pdf = DIAGRAM_DIST / f"{dot.stem}.pdf"
        dest_png = DIAGRAM_DIST / f"{dot.stem}.png"
        for destination in (dest_svg, dest_pdf, dest_png):
            if destination.exists():
                raise BuildError(f"diagram output collision: {destination}")
        shutil.copy2(svg, dest_svg)
        run(["dot", "-Tpdf", str(dot), "-o", str(dest_pdf)], cwd=ROOT)
        run(["dot", "-Gdpi=200", "-Tpng", str(dot), "-o", str(dest_png)], cwd=ROOT)
        for destination in (dest_svg, dest_pdf, dest_png):
            if not destination.is_file() or destination.stat().st_size == 0:
                raise BuildError(f"companion diagram rendering failed: {destination}")
    return len(dots)


def assemble_companion() -> str:
    metadata_text = (COMPANION_DIR / "metadata.yaml").read_text(encoding="utf-8").rstrip()
    book_text = (COMPANION_DIR / "book.md").read_text(encoding="utf-8")
    body = book_text.replace("](assets/diagrams/", "](diagrams/")
    if body.count("](diagrams/") < COMPANION_EXPECTED_FIGURES:
        raise BuildError("companion diagram path packaging failed")
    return metadata_text + "\n\n" + body.rstrip() + "\n"


def companion_pandoc_base() -> list[str]:
    return [
        "pandoc",
        "--from=markdown+smart+tex_math_single_backslash+pipe_tables+task_lists+implicit_figures+autolink_bare_uris",
        "--toc",
        "--toc-depth=2",
        f"--lua-filter={DIAGRAM_FILTER}",
    ]


def build_companion_formats(markdown_path: Path) -> dict:
    html_path = DIST / f"{COMPANION_STEM}.html"
    epub_path = DIST / f"{COMPANION_STEM}.epub"
    pdf_path = DIST / f"{COMPANION_STEM}.pdf"
    for path in (html_path, epub_path, pdf_path):
        path.unlink(missing_ok=True)
    commands: list[str] = []
    html_cmd = [
        *companion_pandoc_base(),
        "--standalone",
        "--embed-resources",
        "--mathml",
        f"--css={CSS}",
        f"--output={html_path}",
        str(markdown_path),
    ]
    run(html_cmd, cwd=DIST)
    commands.append(" ".join(html_cmd))
    epub_cmd = [
        *companion_pandoc_base(),
        "--epub-chapter-level=2",
        "--mathml",
        f"--css={CSS}",
        f"--output={epub_path}",
        str(markdown_path),
    ]
    run(epub_cmd, cwd=DIST)
    commands.append(" ".join(epub_cmd))
    pdf_cmd = [
        *companion_pandoc_base(),
        "--top-level-division=chapter",
        "--pdf-engine=xelatex",
        "--no-highlight",
        "-Vdocumentclass=report",
        "-Vclassoption=oneside",
        "-Vgeometry:a4paper",
        "-Vgeometry:margin=20mm",
        "-Vmainfont=DejaVu Serif",
        "-Vmonofont=DejaVu Sans Mono",
        "-Vfontsize=10pt",
        "-Vcolorlinks=true",
        "-Vlinkcolor=blue",
        "-Vurlcolor=blue",
        f"--include-in-header={PDF_FIGURE_HEADER}",
        f"--output={pdf_path}",
        str(markdown_path),
    ]
    try:
        run(pdf_cmd, cwd=DIST, timeout=600)
    except BuildError as exc:
        raise BuildError(
            f"companion PDF generation requires XeLaTeX; no alternate PDF converter is configured. {exc}"
        ) from exc
    commands.append(" ".join(pdf_cmd))
    return {
        "formats": {
            "markdown": str(markdown_path.relative_to(ROOT)),
            "html": str(html_path.relative_to(ROOT)),
            "epub": str(epub_path.relative_to(ROOT)),
            "pdf": str(pdf_path.relative_to(ROOT)),
        },
        "paths": {
            "markdown": markdown_path,
            "html": html_path,
            "epub": epub_path,
            "pdf": pdf_path,
        },
        "commands": commands,
        "pdf_engine": "pandoc+xelatex",
    }


def validate_companion_markdown(path: Path, inventory: dict) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    if not text.startswith("---\n"):
        errors.append("missing preserved YAML metadata")
    if text.count("```") % 2:
        errors.append("unbalanced code fences")
    chapters = COMPANION_CHAPTER_RE.findall(text)
    if len(chapters) != COMPANION_EXPECTED_CHAPTERS:
        errors.append(
            f"found {len(chapters)} chapter headings; expected {COMPANION_EXPECTED_CHAPTERS}"
        )
    if [int(number) for number, _ in chapters] != list(range(1, COMPANION_EXPECTED_CHAPTERS + 1)):
        errors.append("chapter numbering is not continuous")
    figure_matches = COMPANION_FIGURE_RE.findall(text)
    if len(figure_matches) != COMPANION_EXPECTED_FIGURES:
        errors.append(
            f"found {len(figure_matches)} figure declarations; expected {COMPANION_EXPECTED_FIGURES}"
        )
    for target in COMPANION_IMAGE_RE.findall(text):
        path_part = unquote(target.split("#", 1)[0])
        if path_part.startswith(("http://", "https://", "data:")):
            continue
        if not (path.parent / path_part).is_file():
            errors.append(f"missing packaged figure: {target}")
    remaining_links = [
        target for _, target in local_links(text) if not target.startswith("diagrams/")
    ]
    if remaining_links:
        errors.append(
            "assembled Markdown still contains non-package relative links: "
            + ", ".join(remaining_links[:5])
        )
    return errors


def validate_companion_html(path: Path, inventory: dict) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    errors: list[str] = []
    if "<html" not in text.lower() or "</html>" not in text.lower():
        errors.append("not a complete HTML document")
    if 'id="TOC"' not in text and "Table of Contents" not in text:
        errors.append("missing table of contents")
    image_count = text.count("<img")
    if image_count < COMPANION_EXPECTED_FIGURES:
        errors.append(f"HTML contains {image_count} images; expected at least 16")
    for target in re.findall(r'<img\b[^>]*\bsrc\s*=\s*["\']([^"\']+)["\']', text, re.IGNORECASE):
        if target.startswith(("data:", "http://", "https://")):
            continue
        if not (path.parent / unquote(target)).is_file():
            errors.append(f"HTML missing packaged image: {target}")
    for needle in (COMPANION_TITLE, COMPANION_SUBTITLE):
        if needle not in text:
            errors.append(f"HTML missing {needle!r}")
    if "<math" not in text:
        errors.append("HTML contains no MathML math elements")
    if '<span class="math' in text:
        errors.append("HTML contains raw TeX math fallback")
    without_annotations = re.sub(
        r"<annotation\b[^>]*>.*?</annotation>", "", text, flags=re.DOTALL | re.IGNORECASE
    )
    if re.search(r"\\\[|\\\(|\$\$|\\frac|\\sqrt", without_annotations):
        errors.append("HTML contains visible raw TeX math")
    return errors


def validate_companion_epub(path: Path, inventory: dict) -> list[str]:
    errors: list[str] = []
    try:
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            name_set = set(names)
            bad = archive.testzip()
            if bad:
                errors.append(f"corrupt ZIP member: {bad}")
            if "mimetype" not in names:
                errors.append("missing mimetype")
            if not any(name.endswith("content.opf") for name in names):
                errors.append("missing package document")
            nav_name = next((name for name in names if name.endswith("nav.xhtml")), None)
            if nav_name is None:
                errors.append("missing navigation document")
            content = [name for name in names if name.endswith((".xhtml", ".html"))]
            if len(content) < 3:
                errors.append("too few XHTML documents")
            media = [name for name in names if "/media/" in name or name.startswith("media/")]
            if len(media) < COMPANION_EXPECTED_FIGURES:
                errors.append(
                    f"EPUB contains {len(media)} media files; expected at least 16"
                )
            for media_name in media:
                payload = archive.read(media_name)
                if not payload:
                    errors.append(f"EPUB media file is empty: {media_name}")
                if media_name.lower().endswith(".svg") and b"<svg" not in payload.lower():
                    errors.append(f"EPUB SVG media is not valid SVG text: {media_name}")

            def resolve_local(source_name: str, target: str) -> str | None:
                if not target or target.startswith(("http://", "https://", "mailto:", "data:", "#")):
                    return None
                target = target.split("#", 1)[0]
                if not target:
                    return None
                return posixpath.normpath(posixpath.join(posixpath.dirname(source_name), target))

            if nav_name is not None:
                nav_text = archive.read(nav_name).decode("utf-8", errors="replace")
                if "<nav" not in nav_text.lower():
                    errors.append("EPUB navigation document has no nav element")
                nav_targets: set[str] = set()
                for href in re.findall(r'href="([^"]+)"', nav_text):
                    resolved = resolve_local(nav_name, href)
                    if resolved is None:
                        continue
                    if resolved not in name_set:
                        errors.append(f"EPUB nav target missing: {href} -> {resolved}")
                    elif resolved.endswith((".xhtml", ".html")) and resolved != nav_name:
                        nav_targets.add(resolved)
                if len(nav_targets) < COMPANION_EXPECTED_CHAPTERS:
                    errors.append(
                        f"EPUB nav links to {len(nav_targets)} content documents; expected at least 21"
                    )
            math_count = 0
            for content_name in content:
                content_text = archive.read(content_name).decode("utf-8", errors="replace")
                math_count += content_text.count("<math")
                if '<span class="math' in content_text:
                    errors.append(f"EPUB contains raw TeX math fallback: {content_name}")
                without_annotations = re.sub(
                    r"<annotation\b[^>]*>.*?</annotation>", "", content_text,
                    flags=re.DOTALL | re.IGNORECASE,
                )
                if re.search(r"\\\[|\\\(|\$\$|\\frac|\\sqrt", without_annotations):
                    errors.append(f"EPUB contains visible raw TeX math: {content_name}")
                for target in re.findall(r'(?:src|href)="([^"]+)"', content_text):
                    resolved = resolve_local(content_name, target)
                    if resolved is None:
                        continue
                    if resolved not in name_set:
                        errors.append(
                            f"EPUB content reference missing in {content_name}: {target} -> {resolved}"
                        )
            if math_count == 0:
                errors.append("EPUB contains no MathML math elements")
            opf = next((name for name in names if name.endswith("content.opf")), None)
            if opf:
                metadata_text = archive.read(opf).decode("utf-8", errors="replace")
                title_pages = [name for name in names if name.endswith("title_page.xhtml")]
                for name in title_pages:
                    metadata_text += archive.read(name).decode("utf-8", errors="replace")
                for needle in (COMPANION_TITLE, COMPANION_SUBTITLE):
                    if needle not in metadata_text:
                        errors.append(f"metadata missing {needle!r}")
    except zipfile.BadZipFile:
        errors.append("invalid EPUB ZIP archive")
    return errors


def validate_companion_pdf(path: Path, inventory: dict) -> tuple[list[str], dict]:
    errors: list[str] = []
    info: dict = {}
    completed = run(["pdfinfo", str(path)])
    for line in completed.stdout.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            if key.strip() in {"Pages", "Page size", "Title"}:
                info[key.strip()] = value.strip()
    pages = int(info.get("Pages", "0").split()[0]) if info.get("Pages") else 0
    if pages < 30:
        errors.append(f"PDF has unexpectedly few pages: {pages}")
    extracted = run(["pdftotext", "-layout", str(path), "-"])
    text = extracted.stdout
    if len(text) < 50000:
        errors.append(f"PDF extracted text is unexpectedly short: {len(text)} characters")
    if re.search(r"\\frac|\\sqrt|\\\[|\\\(|\$\$", text):
        errors.append("PDF contains raw TeX math markers")
    for needle in (COMPANION_TITLE, "Glossary and Further Reading", "Conclusion"):
        if needle not in text:
            errors.append(f"PDF missing expected section/title: {needle!r}")
    normalized = re.sub(r"-\s+", "-", re.sub(r"\s+", " ", text))
    caption_hits = 0
    for figure in inventory["figures"]:
        caption = re.sub(r"-\s+", "-", re.sub(r"\s+", " ", figure["caption"])).strip()
        if caption in normalized:
            caption_hits += 1
    if caption_hits < COMPANION_EXPECTED_FIGURES:
        errors.append(
            f"PDF contains {caption_hits} of {COMPANION_EXPECTED_FIGURES} figure captions"
        )
    raster_images = run(["pdfimages", "-list", str(path)]).stdout.splitlines()[2:]
    info["raster_images"] = len([line for line in raster_images if line.strip()])
    info["figure_captions"] = caption_hits
    info["extracted_characters"] = len(text)
    return errors, info


def validate_local_links(volume: Volume) -> list[dict]:
    failures: list[dict] = []
    for source in [volume.index, *discover_chapters(volume)]:
        text = source.read_text(encoding="utf-8")
        for label, target in local_links(text):
            path_part = unquote(target.split("#", 1)[0])
            if not path_part:
                continue
            resolved = (source.parent / path_part).resolve()
            if not resolved.exists():
                failures.append(
                    {
                        "source": str(source.relative_to(ROOT)),
                        "label": label,
                        "target": target,
                        "resolved": str(resolved),
                    }
                )
    return failures


def front_matter(volume: Volume, index_text: str) -> str:
    before_contents = index_text.split("\n## Contents", 1)[0]
    first_section = before_contents.find("\n### ")
    details = before_contents[first_section:].strip() if first_section >= 0 else ""
    details = re.sub(r"^###\s+", "## ", details, flags=re.MULTILINE)
    release_line = (
        f"**Release version:** {RELEASE_VERSION}  \n" if RELEASE_VERSION else ""
    )
    return (
        f"# About This Volume {{#about}}\n\n"
        f"**Author:** Andrei Minin  \n"
        f"**Contact:** [aminin@synanton.org](mailto:aminin@synanton.org)  \n"
        f"**Series:** Ontology and Knowledge Graph Engineering in Practice  \n"
        f"**Volume:** {volume.number} of {len(VOLUMES)}  \n"
        f"**Status:** Technical draft  \n"
        f"{release_line}"
        f"**Build date:** {TODAY}\n\n"
        f"{volume.description}\n\n"
        "This edition is a technical draft. It is not a substitute for the cited "
        "standards, project documentation, or human review. Source and implementation "
        "claims retain the evidence labels used in the chapters.\n\n"
        f"{details}\n\n"
        "## Reading the evidence labels\n\n"
        "A passing schema, parser, validator, or query does not establish semantic "
        "correctness. Repository behavior is pinned to the revisions recorded in "
        "`shared/evidence-status.md`. Recorded experiments are not automatic reproductions.\n"
    )


def publication_safe_links(text: str, chapter_map: dict[str, int]) -> str:
    """Rewrite chapter links to anchors and remove non-package relative links."""

    def replace(match: re.Match[str]) -> str:
        label, target = match.group(1), match.group(2)
        if target.startswith(("http://", "https://", "mailto:", "#", "//")):
            return match.group(0)
        raw = unquote(target.split("#", 1)[0])
        basename = Path(raw).name
        if basename in chapter_map:
            return f"[{label}](#chapter-{chapter_map[basename]})"
        # External workspace documents and companion files are not part of the
        # publication package. Their identity remains in the references section.
        return label

    return LINK_RE.sub(replace, text)


def package_diagram_images(text: str) -> str:
    """Map source-tree SVG links to package-local diagrams and copy assets."""

    def replace(match: re.Match[str]) -> str:
        alt, target = match.group(1), match.group(2)
        name = Path(unquote(target.split("#", 1)[0])).name
        for extension in ("svg", "pdf", "png"):
            source = DIAGRAM_BUILD / f"{Path(name).stem}.{extension}"
            if not source.is_file():
                raise BuildError(f"missing generated diagram derivative: {source}")
            shutil.copy2(source, DIAGRAM_DIST / source.name)
        return f"![{alt}](diagrams/{name})"

    return IMAGE_SVG_RE.sub(replace, text)


def assemble(volume: Volume, chapters: list[Path]) -> tuple[str, list[str]]:
    index_text = volume.index.read_text(encoding="utf-8")
    chapter_map = {path.name: chapter_number(path) for path in chapters}
    metadata_block = "\n".join(
        [
            "---",
            f"title: {json.dumps(volume.title, ensure_ascii=False)}",
            f"subtitle: {json.dumps(volume.subtitle, ensure_ascii=False)}",
            f"description: {json.dumps(volume.description, ensure_ascii=False)}",
            'author: "Andrei Minin"',
            'email: "aminin@synanton.org"',
            f"date: {json.dumps(DISPLAY_DATE)}",
            'lang: "en"',
            f"identifier: {json.dumps('ontology-kg-in-practice-' + volume.stem)}",
            'rights: "Technical draft. Cited standards and source materials retain their respective rights."',
            "---",
        ]
    )
    pieces = [
        metadata_block,
        publication_safe_links(front_matter(volume, index_text), chapter_map),
    ]
    errors: list[str] = []
    for path in chapters:
        number = chapter_number(path)
        text = path.read_text(encoding="utf-8")
        heading = H1_RE.search(text)
        if not heading:
            errors.append(f"{path}: missing H1")
            continue
        title = heading.group(1).strip()
        body = text[heading.end() :].lstrip("\n")
        body = package_diagram_images(body)
        body = publication_safe_links(body, chapter_map)
        pieces.append(f"# Chapter {number}. {title} {{#chapter-{number}}}\n\n{body.rstrip()}\n")
    return "\n\n".join(pieces).rstrip() + "\n", errors


def pandoc_base() -> list[str]:
    return [
        "pandoc",
        "--from=markdown+smart+pipe_tables+task_lists-implicit_figures+autolink_bare_uris",
        "--toc",
        "--toc-depth=2",
        "--metadata=lang:en",
        f"--lua-filter={DIAGRAM_FILTER}",
    ]


def build_formats(volume: Volume, markdown_path: Path) -> dict:
    html_path = DIST / f"{volume.stem}.html"
    epub_path = DIST / f"{volume.stem}.epub"
    pdf_path = DIST / f"{volume.stem}.pdf"
    for path in (html_path, epub_path, pdf_path):
        path.unlink(missing_ok=True)

    commands: list[str] = []
    html_cmd = [
        *pandoc_base(),
        "--standalone",
        "--embed-resources",
        f"--css={CSS}",
        f"--output={html_path}",
        str(markdown_path),
    ]
    run(html_cmd, cwd=DIST)
    commands.append(" ".join(html_cmd))

    epub_cmd = [
        *pandoc_base(),
        "--epub-chapter-level=1",
        f"--css={CSS}",
        f"--output={epub_path}",
        str(markdown_path),
    ]
    run(epub_cmd, cwd=DIST)
    commands.append(" ".join(epub_cmd))

    pdf_cmd = [
        *pandoc_base(),
        "--top-level-division=chapter",
        "--pdf-engine=xelatex",
        "--no-highlight",
        "-Vdocumentclass=report",
        "-Vclassoption=oneside",
        "-Vgeometry:a4paper",
        "-Vgeometry:margin=20mm",
        "-Vmainfont=DejaVu Serif",
        "-Vmonofont=DejaVu Sans Mono",
        "-Vfontsize=10pt",
        "-Vcolorlinks=true",
        "-Vlinkcolor=blue",
        "-Vurlcolor=blue",
        f"--include-in-header={PDF_FIGURE_HEADER}",
        f"--output={pdf_path}",
        str(markdown_path),
    ]
    try:
        run(pdf_cmd, cwd=DIST, timeout=600)
    except BuildError as exc:
        raise BuildError(f"PDF generation requires XeLaTeX; no alternate PDF converter is configured. {exc}") from exc
    pdf_engine = "pandoc+xelatex"
    commands.append(" ".join(pdf_cmd))

    return {
        "formats": {
            "markdown": str(markdown_path.relative_to(ROOT)),
            "html": str(html_path.relative_to(ROOT)),
            "epub": str(epub_path.relative_to(ROOT)),
            "pdf": str(pdf_path.relative_to(ROOT)),
        },
        "paths": {
            "markdown": markdown_path,
            "html": html_path,
            "epub": epub_path,
            "pdf": pdf_path,
        },
        "commands": commands,
        "pdf_engine": pdf_engine,
    }


def validate_markdown(path: Path, volume: Volume) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errors: list[str] = []
    if not text.startswith("---\n"):
        errors.append("missing YAML metadata")
    if text.count("```") % 2:
        errors.append("unbalanced code fences")
    chapters = re.findall(r"^# Chapter (\d+)\. ", text, flags=re.MULTILINE)
    if len(chapters) != volume.expected_chapters:
        errors.append(f"found {len(chapters)} chapter headings; expected {volume.expected_chapters}")
    if [int(x) for x in chapters] != list(range(1, volume.expected_chapters + 1)):
        errors.append("chapter numbering is not continuous")
    remaining_links = [
        target for _, target in local_links(text) if not target.startswith("diagrams/")
    ]
    if remaining_links:
        errors.append(
            "assembled Markdown still contains non-package relative links: "
            + ", ".join(remaining_links[:5])
        )
    return errors


def validate_html(path: Path, volume: Volume) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    errors: list[str] = []
    if "<html" not in text.lower() or "</html>" not in text.lower():
        errors.append("not a complete HTML document")
    if "Chapter 1." not in text or f"Chapter {volume.expected_chapters}." not in text:
        errors.append("missing chapter content")
    if 'id="TOC"' not in text and "Table of Contents" not in text:
        errors.append("missing table of contents")
    image_count = text.count("<img")
    if image_count < MIN_DIAGRAMS[volume.number]:
        errors.append(f"HTML contains {image_count} images; expected at least {MIN_DIAGRAMS[volume.number]}")
    return errors


def validate_epub(path: Path, volume: Volume) -> list[str]:
    errors: list[str] = []
    try:
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            name_set = set(names)
            bad = archive.testzip()
            if bad:
                errors.append(f"corrupt ZIP member: {bad}")
            if "mimetype" not in names:
                errors.append("missing mimetype")
            if not any(name.endswith("content.opf") for name in names):
                errors.append("missing package document")
            nav_name = next((name for name in names if name.endswith("nav.xhtml")), None)
            if nav_name is None:
                errors.append("missing navigation document")
            content = [name for name in names if name.endswith((".xhtml", ".html"))]
            # Pandoc EPUBs use one or more text files; chapter count is not
            # guaranteed to equal file count because of front/back matter.
            if len(content) < 3:
                errors.append("too few XHTML documents")
            media = [name for name in names if "/media/" in name or name.startswith("media/")]
            if len(media) < MIN_DIAGRAMS[volume.number]:
                errors.append(
                    f"EPUB contains {len(media)} media files; expected at least {MIN_DIAGRAMS[volume.number]}"
                )

            def resolve_local(source_name: str, target: str) -> str | None:
                if not target or target.startswith(("http://", "https://", "mailto:", "data:", "#")):
                    return None
                target = target.split("#", 1)[0]
                if not target:
                    return None
                return posixpath.normpath(posixpath.join(posixpath.dirname(source_name), target))

            if nav_name is not None:
                nav_text = archive.read(nav_name).decode("utf-8", errors="replace")
                if "<nav" not in nav_text.lower():
                    errors.append("EPUB navigation document has no nav element")
                nav_targets: set[str] = set()
                for href in re.findall(r'href="([^"]+)"', nav_text):
                    resolved = resolve_local(nav_name, href)
                    if resolved is None:
                        continue
                    if resolved not in name_set:
                        errors.append(f"EPUB nav target missing: {href} -> {resolved}")
                    elif resolved.endswith((".xhtml", ".html")) and resolved not in {nav_name}:
                        nav_targets.add(resolved)
                if len(nav_targets) < volume.expected_chapters:
                    errors.append(
                        f"EPUB nav links to {len(nav_targets)} content documents; expected at least {volume.expected_chapters}"
                    )

            for media_name in media:
                payload = archive.read(media_name)
                if not payload:
                    errors.append(f"EPUB media file is empty: {media_name}")
                lower_name = media_name.lower()
                if lower_name.endswith(".svg") and b"<svg" not in payload.lower():
                    errors.append(f"EPUB SVG media is not valid SVG text: {media_name}")
                if lower_name.endswith(".svgz"):
                    if b"<svg" in payload.lower():
                        svg_payload = payload
                    else:
                        try:
                            svg_payload = gzip.decompress(payload)
                        except OSError:
                            errors.append(f"EPUB SVGZ media is neither SVG text nor valid gzip: {media_name}")
                        else:
                            if b"<svg" not in svg_payload.lower():
                                errors.append(f"EPUB SVGZ media is not valid SVG content: {media_name}")

            for content_name in content:
                content_text = archive.read(content_name).decode("utf-8", errors="replace")
                for target in re.findall(r'(?:src|href)="([^"]+)"', content_text):
                    resolved = resolve_local(content_name, target)
                    if resolved is None:
                        continue
                    if resolved not in name_set:
                        errors.append(
                            f"EPUB content reference missing in {content_name}: {target} -> {resolved}"
                        )

            opf = next((name for name in names if name.endswith("content.opf")), None)
            if opf:
                metadata_text = archive.read(opf).decode("utf-8", errors="replace")
                title_pages = [name for name in names if name.endswith("title_page.xhtml")]
                for name in title_pages:
                    metadata_text += archive.read(name).decode("utf-8", errors="replace")
                for needle in (volume.title, volume.subtitle):
                    if needle not in metadata_text:
                        errors.append(f"metadata missing {needle!r}")
    except zipfile.BadZipFile:
        errors.append("invalid EPUB ZIP archive")
    return errors


def validate_pdf(path: Path, volume: Volume) -> tuple[list[str], dict]:
    errors: list[str] = []
    info: dict = {}
    completed = run(["pdfinfo", str(path)])
    for line in completed.stdout.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            if key.strip() in {"Pages", "Page size", "Title"}:
                info[key.strip()] = value.strip()
    pages = int(info.get("Pages", "0").split()[0]) if info.get("Pages") else 0
    if pages < 20:
        errors.append(f"PDF has unexpectedly few pages: {pages}")
    extracted = run(["pdftotext", "-layout", str(path), "-"])
    text = extracted.stdout
    if len(text) < 50000:
        errors.append(f"PDF extracted text is unexpectedly short: {len(text)} characters")
    if "Chapter 1." not in text:
        errors.append("Chapter 1 not found in PDF text")
    if f"Chapter {volume.expected_chapters}." not in text:
        errors.append(f"Chapter {volume.expected_chapters} not found in PDF text")
    # Diagrams are vector PDFs, so pdfimages reports no raster images. Their
    # captions and labels remain extractable and provide a format-level check.
    captions = set(re.findall(r"Figure \d+\.\d+", text))
    if len(captions) < MIN_DIAGRAMS[volume.number]:
        errors.append(
            f"PDF contains {len(captions)} figure captions; expected at least {MIN_DIAGRAMS[volume.number]}"
        )
    raster_images = run(["pdfimages", "-list", str(path)]).stdout.splitlines()[2:]
    info["raster_images"] = len([line for line in raster_images if line.strip()])
    info["figure_captions"] = len(captions)
    info["extracted_characters"] = len(text)
    return errors, info


def main() -> int:
    DIST.mkdir(exist_ok=True)
    # A successful build must publish only the editions produced by the current
    # VOLUMES configuration. Remove stale volume outputs left by renamed or
    # retired editions so release assembly cannot accidentally package them.
    for pattern in (
        "volume-*.pdf",
        "volume-*.epub",
        "volume-*.html",
        "volume-*.md",
        f"{COMPANION_STEM}.pdf",
        f"{COMPANION_STEM}.epub",
        f"{COMPANION_STEM}.html",
        f"{COMPANION_STEM}.md",
    ):
        for stale_output in DIST.glob(pattern):
            stale_output.unlink()
    if not CSS.is_file():
        raise BuildError(f"missing stylesheet: {CSS}")
    if not DIAGRAM_FILTER.is_file():
        raise BuildError(f"missing diagram filter: {DIAGRAM_FILTER}")
    if not PDF_FIGURE_HEADER.is_file():
        raise BuildError(f"missing PDF figure header: {PDF_FIGURE_HEADER}")
    if shutil.which("pandoc") is None:
        raise BuildError("pandoc is required")
    if shutil.which("dot") is None:
        raise BuildError("Graphviz 'dot' is required")
    verification_errors = validate_verification_dates()
    if verification_errors:
        raise BuildError(
            "verification record validation failed:\n- "
            + "\n- ".join(verification_errors)
        )
    companion_data = validate_companion_manuscript()
    run([sys.executable, str(DIAGRAM_SCRIPT)], cwd=ROOT, timeout=300)
    shutil.rmtree(DIAGRAM_DIST, ignore_errors=True)
    DIAGRAM_DIST.mkdir(parents=True, exist_ok=True)
    companion_figure_count = render_companion_diagrams()
    diagram_sources = sorted(DIAGRAMS.glob("*.dot"))
    sources = read_jsonl(SOURCE_CATALOG, "source_id")
    read_jsonl(CLAIM_REGISTER, "claim_id")
    status = json.loads(REPOSITORY_STATUS.read_text(encoding="utf-8"))
    product_catalog, product_status = read_product_registries()
    source_ids = {record["source_id"] for record in sources}

    report: dict = {
        "series": "Ontology and Knowledge Graph Engineering in Practice",
        "generated_at": TODAY,
        "build_date": TODAY,
        "release_version": RELEASE_VERSION or None,
        "publication_status": "technical-draft",
        "human_approval": "pending",
        "source_records": len(sources),
        "diagram_sources": len(diagram_sources),
        "product_records": len(product_catalog["products"]),
        "product_status_checked_at": product_status.get("checked_at"),
        "repository_baselines": status["repositories"],
        "volumes": {},
        "companions": {},
        "blocking_errors": [],
        "limitations": [],
    }

    for volume in VOLUMES:
        chapters = discover_chapters(volume)
        chapter_reports = [validate_chapter(path, source_ids) for path in chapters]
        chapter_errors = [
            f"{item['file']}: {error}"
            for item in chapter_reports
            for error in item["errors"]
        ]
        link_failures = validate_local_links(volume)
        for failure in link_failures:
            chapter_errors.append(
                f"{failure['source']}: broken local link {failure['target']}"
            )
        if chapter_errors:
            raise BuildError(
                f"{volume.volume_id}: manuscript validation failed:\n- "
                + "\n- ".join(chapter_errors)
            )

        assembled, assembly_errors = assemble(volume, chapters)
        if assembly_errors:
            raise BuildError("\n".join(assembly_errors))
        markdown_path = DIST / f"{volume.stem}.md"
        markdown_path.write_text(assembled, encoding="utf-8")
        markdown_errors = validate_markdown(markdown_path, volume)
        if markdown_errors:
            raise BuildError(f"{volume.volume_id}: assembled Markdown invalid: {markdown_errors}")

        output = build_formats(volume, markdown_path)
        format_errors = {
            "html": validate_html(output["paths"]["html"], volume),
            "epub": validate_epub(output["paths"]["epub"], volume),
        }
        pdf_errors, pdf_info = validate_pdf(output["paths"]["pdf"], volume)
        format_errors["pdf"] = pdf_errors
        all_errors = [error for errors in format_errors.values() for error in errors]
        if all_errors:
            raise BuildError(f"{volume.volume_id}: publication validation failed: {all_errors}")

        files = {}
        for format_name, path in output["paths"].items():
            files[format_name] = {
                "path": str(path.relative_to(ROOT)),
                "bytes": path.stat().st_size,
                "sha256": sha256(path),
            }
        report["volumes"][volume.volume_id] = {
            "title": volume.title,
            "subtitle": volume.subtitle,
            "chapter_count": len(chapters),
            "diagram_count": len(IMAGE_SVG_RE.findall(assembled)),
            "chapters": chapter_reports,
            "local_link_failures": link_failures,
            "word_count_markdown": len(assembled.split()),
            "pdf_engine": output["pdf_engine"],
            "pdf": pdf_info,
            "commands": output["commands"],
            "files": files,
            "validation": {
                "manuscript": "passed",
                "markdown": "passed",
                "html": "passed",
                "epub_structural": "passed",
                "pdf": "passed",
            },
        }

    companion_markdown_path = DIST / f"{COMPANION_STEM}.md"
    companion_markdown_path.write_text(assemble_companion(), encoding="utf-8")
    companion_markdown_errors = validate_companion_markdown(companion_markdown_path, companion_data)
    if companion_markdown_errors:
        raise BuildError(
            f"{COMPANION_ID}: assembled Markdown invalid: {companion_markdown_errors}"
        )
    companion_output = build_companion_formats(companion_markdown_path)
    companion_format_errors = {
        "html": validate_companion_html(companion_output["paths"]["html"], companion_data),
        "epub": validate_companion_epub(companion_output["paths"]["epub"], companion_data),
    }
    companion_pdf_errors, companion_pdf_info = validate_companion_pdf(
        companion_output["paths"]["pdf"], companion_data
    )
    companion_format_errors["pdf"] = companion_pdf_errors
    all_companion_errors = [
        error
        for errors in companion_format_errors.values()
        for error in errors
    ]
    if all_companion_errors:
        raise BuildError(
            f"{COMPANION_ID}: publication validation failed: {all_companion_errors}"
        )
    companion_files = {}
    for format_name, path in companion_output["paths"].items():
        companion_files[format_name] = {
            "path": str(path.relative_to(ROOT)),
            "bytes": path.stat().st_size,
            "sha256": sha256(path),
        }
    report["companions"][COMPANION_ID] = {
        "title": COMPANION_TITLE,
        "subtitle": COMPANION_SUBTITLE,
        "source_path": str((COMPANION_DIR / "book.md").relative_to(ROOT)),
        "canonical_location": str(COMPANION_DIR.relative_to(ROOT)),
        "source_revision": companion_data["provenance"]["source"]["revision"],
        "chapter_count": len(companion_data["chapters"]),
        "diagram_count": companion_figure_count,
        "chapters": companion_data["chapters"],
        "figures": companion_data["figures"],
        "reference_counts": {
            "primary_sources": companion_data["primary_reference_count"],
            "documentation": companion_data["documentation_reference_count"],
        },
        "word_count_markdown": len(companion_markdown_path.read_text(encoding="utf-8").split()),
        "pdf_engine": companion_output["pdf_engine"],
        "pdf": companion_pdf_info,
        "commands": companion_output["commands"],
        "files": companion_files,
        "experiments": companion_data["provenance"].get("experiments", {}),
        "validation": {
            "manuscript": "passed",
            "markdown": "passed",
            "html": "passed",
            "epub_structural": "passed",
            "pdf": "passed",
            "diagram_sources_and_svg": "passed",
            "chapter_figure_reference_inventory": "passed",
        },
    }

    report["limitations"] = [
        "EPUBCheck is not installed. EPUB validation is structural (ZIP, package, navigation, metadata, XHTML presence), not full conformance.",
        "PDF verification checks page count and extractable text with pdfinfo/pdftotext; it does not establish visual perfection.",
        "All four volumes and the LLMs as a Rail Yard — Explained Visually companion remain technical drafts until independent human editorial and technical approval.",
        "Volume III product status and quick starts are date-scoped documentation reviews; no cloud tenant walkthrough is claimed as independently executed, while the vendor-neutral Northstar labs are tested in the repository.",
        "LLMs as a Rail Yard — Explained Visually experiments are preserved recorded results; the publisher build validates their provenance/files but does not rerun the tokenizer/attention-head scripts or download model weights.",
    ]
    (DIST / "build-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    release_assets: list[dict] = []
    for publication_id, item in report["volumes"].items():
        for format_name, file_info in item["files"].items():
            release_assets.append(
                {
                    "publication_id": publication_id,
                    "kind": "volume",
                    "format": format_name,
                    "path": file_info["path"],
                    "bytes": file_info["bytes"],
                    "sha256": file_info["sha256"],
                }
            )
    for publication_id, item in report["companions"].items():
        for format_name, file_info in item["files"].items():
            release_assets.append(
                {
                    "publication_id": publication_id,
                    "kind": "companion",
                    "format": format_name,
                    "path": file_info["path"],
                    "bytes": file_info["bytes"],
                    "sha256": file_info["sha256"],
                }
            )
    release_manifest = {
        "manifest_version": "1.0.0",
        "generated_at": TODAY,
        "release_version": RELEASE_VERSION or None,
        "expected_asset_count": 20,
        "asset_count": len(release_assets),
        "assets": release_assets,
    }
    (DIST / "release-manifest.json").write_text(
        json.dumps(release_manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    lines = [
        "# Book Build Report",
        "",
        f"**Generated:** {TODAY}  ",
    ]
    if RELEASE_VERSION:
        lines.append(f"**Release version:** {RELEASE_VERSION}  ")
    lines.extend(
        [
            "**Status:** Technical draft; human approval pending  ",
            "**Series:** Ontology and Knowledge Graph Engineering in Practice",
            "",
            "## Outputs",
            "",
        ]
    )
    for volume in VOLUMES:
        item = report["volumes"][volume.volume_id]
        lines.extend(
            [
                f"### Volume {volume.number}: {volume.title}",
                "",
                f"- Chapters: {item['chapter_count']}",
                f"- Diagrams: {item['diagram_count']}",
                f"- Markdown words: {item['word_count_markdown']:,}",
                f"- PDF engine: {item['pdf_engine']}",
                f"- PDF pages: {item['pdf'].get('Pages', 'unknown')}",
                "",
                "| Format | File | Size | SHA-256 |",
                "|---|---|---:|---|",
            ]
        )
        for format_name, file_info in item["files"].items():
            lines.append(
                f"| {format_name.upper()} | `{file_info['path']}` | "
                f"{file_info['bytes']:,} B | `{file_info['sha256']}` |"
            )
        lines.extend(["", "Commands:", ""])
        for command in item["commands"]:
            if command.startswith("#"):
                lines.append(f"- {command}")
            else:
                lines.extend(["```bash", command, "```"])
        lines.append("")

    companion_item = report["companions"][COMPANION_ID]
    lines.extend(
        [
            f"### Companion: {COMPANION_TITLE}",
            "",
            f"- Chapters: {companion_item['chapter_count']}",
            f"- Figures: {companion_item['diagram_count']}",
            f"- Markdown words: {companion_item['word_count_markdown']:,}",
            f"- PDF engine: {companion_item['pdf_engine']}",
            f"- PDF pages: {companion_item['pdf'].get('Pages', 'unknown')}",
            f"- Source revision: `{companion_item['source_revision']}`",
            "",
            "| Format | File | Size | SHA-256 |",
            "|---|---|---:|---|",
        ]
    )
    for format_name, file_info in companion_item["files"].items():
        lines.append(
            f"| {format_name.upper()} | `{file_info['path']}` | "
            f"{file_info['bytes']:,} B | `{file_info['sha256']}` |"
        )
    lines.extend(
        [
            "",
            "Recorded companion experiments are inventoried in `PROVENANCE.json` and are not rerun by the publisher build.",
            "",
        ]
    )
    lines.extend(["## Validation", ""])
    lines.append(
        "The build rendered every Graphviz source in SVG, PDF, and PNG; validated chapter counts, "
        "required section headings, balanced code fences, source-ID resolution, local links, diagram "
        "assets, assembled chapter numbering, embedded HTML/EPUB images, and PDF page/text/image extraction. "
        "The LLMs as a Rail Yard — Explained Visually companion was validated for metadata, chapter/figure/reference inventories, "
        "Graphviz source/SVG sync, Markdown/HTML/EPUB/PDF rendering, and local links."
    )
    lines.extend(["", "## Limitations", ""])
    lines.extend(f"- {item}" for item in report["limitations"])
    (DIST / "BUILD.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")

    print("BUILD PASSED")
    for volume in VOLUMES:
        item = report["volumes"][volume.volume_id]
        print(
            f"- {volume.title}: {item['chapter_count']} chapters, "
            f"{item['word_count_markdown']:,} words, {item['pdf'].get('Pages')} PDF pages"
        )
    print(
        f"- {COMPANION_TITLE}: {companion_item['chapter_count']} chapters, "
        f"{companion_item['diagram_count']} figures, "
        f"{companion_item['word_count_markdown']:,} words, "
        f"{companion_item['pdf'].get('Pages')} PDF pages"
    )
    print(f"Report: {DIST / 'build-report.json'}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (BuildError, subprocess.TimeoutExpired) as exc:
        print(f"BUILD FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
