#!/usr/bin/env python3
"""Validate expected publication assets against a build report and release directory."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "publishers" / "release-manifest.json"
DEFAULT_REPORT = ROOT / "dist" / "build-report.json"
REPORT_FILE_KEYS = {"pdf": "pdf", "epub": "epub", "html": "html", "md": "markdown"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_manifest(path: Path = DEFAULT_MANIFEST) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def expected_assets(manifest: dict) -> dict[str, tuple[dict, str]]:
    assets: dict[str, tuple[dict, str]] = {}
    for publication in manifest["publications"]:
        for extension in manifest["formats"]:
            filename = f"{publication['stem']}.{extension}"
            if filename in assets:
                raise ValueError(f"duplicate expected asset: {filename}")
            assets[filename] = (publication, extension)
    return assets


def validate_manifest(manifest: dict) -> list[str]:
    errors: list[str] = []
    formats = manifest.get("formats", [])
    publications = manifest.get("publications", [])
    if formats != ["pdf", "epub", "html", "md"]:
        errors.append(f"unexpected formats: {formats}")
    if len({p.get("id") for p in publications}) != len(publications):
        errors.append("publication ids are not unique")
    if len({p.get("stem") for p in publications}) != len(publications):
        errors.append("publication stems are not unique")
    actual_count = len(publications) * len(formats)
    if actual_count != manifest.get("expected_asset_count"):
        errors.append(
            f"manifest expected_asset_count={manifest.get('expected_asset_count')} "
            f"but publications x formats = {actual_count}"
        )
    if manifest.get("expected_asset_count") != 20:
        errors.append("manifest must expect exactly 20 publication assets")
    expected_assets(manifest)
    kinds = {p.get("kind") for p in publications}
    if kinds != {"volume", "companion"}:
        errors.append(f"unexpected publication kinds: {sorted(kinds)}")
    if sum(1 for p in publications if p.get("kind") == "volume") != 4:
        errors.append("manifest must contain four volumes")
    if sum(1 for p in publications if p.get("kind") == "companion") != 1:
        errors.append("manifest must contain one companion")
    return errors


def validate_build_report(
    report: dict,
    manifest: dict,
    root: Path = ROOT,
    *,
    require_files: bool = False,
    release_version: str | None = None,
) -> list[str]:
    errors: list[str] = []
    if release_version is not None and report.get("release_version") != release_version:
        errors.append(
            f"report release_version={report.get('release_version')!r}; expected {release_version!r}"
        )
    publications = manifest["publications"]
    formats = manifest["formats"]
    volumes = [p for p in publications if p["kind"] == "volume"]
    companions = [p for p in publications if p["kind"] == "companion"]
    report_volumes = report.get("volumes", {})
    report_companions = report.get("companions", {})
    if set(report_volumes) != {p["id"] for p in volumes}:
        errors.append(
            f"report volumes keys {sorted(report_volumes)} != {sorted(p['id'] for p in volumes)}"
        )
    if set(report_companions) != {p["id"] for p in companions}:
        errors.append(
            f"report companions keys {sorted(report_companions)} != {sorted(p['id'] for p in companions)}"
        )
    for publication in volumes:
        pub_id = publication["id"]
        stem = publication["stem"]
        item = report_volumes.get(pub_id)
        if not isinstance(item, dict):
            continue
        if item.get("chapter_count") != publication.get("chapter_count"):
            errors.append(
                f"{pub_id}: chapter_count={item.get('chapter_count')}; "
                f"expected {publication.get('chapter_count')}"
            )
        files = item.get("files", {})
        for extension in formats:
            report_key = REPORT_FILE_KEYS[extension]
            info = files.get(report_key)
            if not isinstance(info, dict):
                errors.append(f"{pub_id}: missing files entry for {report_key}")
                continue
            if info.get("path") != f"dist/{stem}.{extension}":
                errors.append(
                    f"{pub_id}: path={info.get('path')!r}; expected dist/{stem}.{extension}"
                )
            if not isinstance(info.get("bytes"), int) or info.get("bytes") <= 0:
                errors.append(f"{pub_id}: invalid bytes for {extension}")
            if len(str(info.get("sha256", ""))) != 64:
                errors.append(f"{pub_id}: invalid sha256 for {extension}")
            if require_files:
                path = root / str(info.get("path", ""))
                if not path.is_file():
                    errors.append(f"{pub_id}: missing built file {path}")
                elif path.stat().st_size != info.get("bytes"):
                    errors.append(f"{pub_id}: size mismatch for {path}")
    for publication in companions:
        pub_id = publication["id"]
        stem = publication["stem"]
        item = report_companions.get(pub_id)
        if not isinstance(item, dict):
            continue
        if item.get("chapter_count") != publication.get("chapter_count"):
            errors.append(
                f"{pub_id}: chapter_count={item.get('chapter_count')}; "
                f"expected {publication.get('chapter_count')}"
            )
        if item.get("diagram_count") != publication.get("figure_count"):
            errors.append(
                f"{pub_id}: diagram_count={item.get('diagram_count')}; "
                f"expected {publication.get('figure_count')}"
            )
        files = item.get("files", {})
        for extension in formats:
            report_key = REPORT_FILE_KEYS[extension]
            info = files.get(report_key)
            if not isinstance(info, dict):
                errors.append(f"{pub_id}: missing files entry for {report_key}")
                continue
            if info.get("path") != f"dist/{stem}.{extension}":
                errors.append(
                    f"{pub_id}: path={info.get('path')!r}; expected dist/{stem}.{extension}"
                )
            if not isinstance(info.get("bytes"), int) or info.get("bytes") <= 0:
                errors.append(f"{pub_id}: invalid bytes for {extension}")
            if len(str(info.get("sha256", ""))) != 64:
                errors.append(f"{pub_id}: invalid sha256 for {extension}")
            if require_files:
                path = root / str(info.get("path", ""))
                if not path.is_file():
                    errors.append(f"{pub_id}: missing built file {path}")
                elif path.stat().st_size != info.get("bytes"):
                    errors.append(f"{pub_id}: size mismatch for {path}")
    return errors


def validate_assets_dir(
    assets_dir: Path,
    report: dict,
    manifest: dict,
    *,
    release_version: str | None = None,
) -> list[str]:
    errors: list[str] = []
    assets_dir = assets_dir.resolve()
    expected = expected_assets(manifest)
    if not assets_dir.is_dir():
        return [f"missing release assets directory: {assets_dir}"]
    actual_names = {p.name for p in assets_dir.iterdir() if p.is_file()}
    if len(actual_names) != manifest["expected_asset_count"]:
        errors.append(
            f"release assets count={len(actual_names)}; expected {manifest['expected_asset_count']}"
        )
    missing = sorted(set(expected) - actual_names)
    extra = sorted(actual_names - set(expected))
    if missing:
        errors.append(f"missing release assets: {missing}")
    if extra:
        errors.append(f"unexpected release assets: {extra}")
    for filename, (publication, extension) in expected.items():
        asset = assets_dir / filename
        if not asset.is_file() or asset.stat().st_size == 0:
            errors.append(f"missing or empty release asset: {filename}")
            continue
        if publication["kind"] == "volume":
            item = report.get("volumes", {}).get(publication["id"], {})
        else:
            item = report.get("companions", {}).get(publication["id"], {})
        info = item.get("files", {}).get(REPORT_FILE_KEYS[extension])
        if not isinstance(info, dict):
            errors.append(f"{filename}: missing build-report entry")
            continue
        if asset.stat().st_size != info.get("bytes"):
            errors.append(f"{filename}: size differs from build report")
        if sha256(asset) != info.get("sha256"):
            errors.append(f"{filename}: SHA-256 differs from build report")
    if release_version is not None:
        if report.get("release_version") != release_version:
            errors.append(
                f"report release_version={report.get('release_version')!r}; "
                f"expected {release_version!r}"
            )
        for publication in manifest["publications"]:
            if publication["kind"] != "volume":
                continue
            markdown_path = assets_dir / f"{publication['stem']}.md"
            if not markdown_path.is_file():
                continue
            markdown = markdown_path.read_text(encoding="utf-8")
            if f"Release {release_version}" not in markdown or f"**Release version:** {release_version}" not in markdown:
                errors.append(f"{publication['id']}: release version missing from Markdown")
        for publication in manifest["publications"]:
            if publication["kind"] == "companion":
                markdown_path = assets_dir / f"{publication['stem']}.md"
                if markdown_path.is_file():
                    markdown = markdown_path.read_text(encoding="utf-8")
                    if "LLMs as a Rail Yard — Explained Visually" not in markdown:
                        errors.append("companion Markdown missing title")
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--build-report", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--require-files", action="store_true")
    parser.add_argument("--assets-dir", type=Path)
    parser.add_argument("--release-version")
    args = parser.parse_args(argv)
    manifest = load_manifest(args.manifest)
    report = json.loads(args.build_report.read_text(encoding="utf-8"))
    errors = validate_manifest(manifest)
    errors.extend(
        validate_build_report(
            report,
            manifest,
            args.root,
            require_files=args.require_files,
            release_version=args.release_version,
        )
    )
    if args.assets_dir is not None:
        errors.extend(
            validate_assets_dir(
                args.assets_dir,
                report,
                manifest,
                release_version=args.release_version,
            )
        )
    if errors:
        print("Release manifest validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1
    print(
        f"Validated {manifest['expected_asset_count']} expected publication assets "
        f"across {len(manifest['publications'])} publications"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
