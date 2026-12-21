#!/usr/bin/env python3
"""Render every Graphviz diagram used by the three-book series."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "books" / "ontology-kg-in-practice-series" / "shared" / "diagrams"
BUILD_DIR = SOURCE_DIR / "build"
FORMATS = (("svg", []), ("pdf", []), ("png", ["-Gdpi=200"]))


def main() -> int:
    if shutil.which("dot") is None:
        print("BUILD FAILED: Graphviz 'dot' is required", file=sys.stderr)
        return 1
    sources = sorted(SOURCE_DIR.glob("*.dot"))
    if not sources:
        print("BUILD FAILED: no diagram sources found", file=sys.stderr)
        return 1
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    for source in sources:
        for extension, extra in FORMATS:
            output = BUILD_DIR / f"{source.stem}.{extension}"
            command = ["dot", *extra, f"-T{extension}", str(source), "-o", str(output)]
            completed = subprocess.run(
                command,
                cwd=ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            if completed.returncode != 0 or not output.is_file() or output.stat().st_size == 0:
                detail = (completed.stderr or completed.stdout).strip()
                print(
                    f"BUILD FAILED: {source.name} -> {extension}: {detail}",
                    file=sys.stderr,
                )
                return 1
            if completed.stderr.strip():
                print(f"warning: {source.name} -> {extension}: {completed.stderr.strip()}")
    print(f"Rendered {len(sources)} diagrams in SVG, PDF, and PNG.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
