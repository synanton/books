import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "publishers"))

import validate_release_manifest as release  # noqa: E402


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ReleaseManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifest = release.load_manifest(ROOT / "publishers" / "release-manifest.json")
        cls.expected = release.expected_assets(cls.manifest)

    def setUp(self) -> None:
        self.assertTrue(self.manifest["publications"])

    def _synthetic_publications(self, root: Path, release_version: str | None = None) -> tuple[dict, Path]:
        dist = root / "dist"
        dist.mkdir()
        report: dict = {"volumes": {}, "companions": {}, "release_version": release_version}
        for publication in self.manifest["publications"]:
            pub_id = publication["id"]
            kind = publication["kind"]
            item: dict = {
                "files": {},
                "chapter_count": publication["chapter_count"],
            }
            if kind == "companion":
                item["diagram_count"] = publication["figure_count"]
            for extension in self.manifest["formats"]:
                name = f"{publication['stem']}.{extension}"
                path = dist / name
                if extension == "md":
                    if kind == "volume" and release_version:
                        path.write_text(
                            f"# Volume\n\nRelease {release_version}\n\n"
                            f"**Release version:** {release_version}\n",
                            encoding="utf-8",
                        )
                    elif kind == "companion":
                        path.write_text("# LLMs as a Rail Yard — Explained Visually\n", encoding="utf-8")
                    else:
                        path.write_text("# Publication\n", encoding="utf-8")
                else:
                    path.write_text(f"content for {name}\n", encoding="utf-8")
                item["files"][release.REPORT_FILE_KEYS[extension]] = {
                    "path": f"dist/{name}",
                    "bytes": path.stat().st_size,
                    "sha256": sha256(path),
                }
            if kind == "volume":
                report["volumes"][pub_id] = item
            else:
                report["companions"][pub_id] = item
        return report, dist

    def test_expected_manifest_has_twenty_assets(self) -> None:
        self.assertEqual(release.validate_manifest(self.manifest), [])
        self.assertEqual(self.manifest["expected_asset_count"], 20)
        self.assertEqual(len(self.expected), 20)
        self.assertEqual(len(self.manifest["publications"]), 5)
        self.assertEqual(
            {p["id"] for p in self.manifest["publications"]},
            {
                "volume-1-generic-demo",
                "volume-2-synanton",
                "volume-3-enterprise-context-ecosystem",
                "volume-4-domain-adaptive-intelligence",
                "llm-explained-visually",
            },
        )
        self.assertIn("llm-explained-visually.pdf", self.expected)
        self.assertIn("volume-4-domain-adaptive-intelligence.epub", self.expected)

    def test_build_report_and_assets_dir_validation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report, dist = self._synthetic_publications(root, "v0.1.0")
            self.assertEqual(
                release.validate_build_report(
                    report, self.manifest, root, require_files=True, release_version="v0.1.0"
                ),
                [],
            )
            release_dir = root / "release-assets"
            shutil.copytree(dist, release_dir)
            self.assertEqual(
                release.validate_assets_dir(
                    release_dir, report, self.manifest, release_version="v0.1.0"
                ),
                [],
            )

            # One missing asset must fail, not merely reduce the count.
            (release_dir / "llm-explained-visually.pdf").unlink()
            missing_errors = release.validate_assets_dir(
                release_dir, report, self.manifest, release_version="v0.1.0"
            )
            self.assertTrue(any("missing release assets" in e or "release assets count" in e for e in missing_errors))
            self.assertTrue(any("missing or empty release asset" in e for e in missing_errors))

            # An extra asset must fail even if the 20 expected files are present.
            for _, (pub, ext) in self.expected.items():
                path = release_dir / f"{pub['stem']}.{ext}"
                if not path.exists():
                    path.write_text("restored\n", encoding="utf-8")
            (release_dir / "unexpected-extra.pdf").write_text("extra\n", encoding="utf-8")
            extra_errors = release.validate_assets_dir(release_dir, report, self.manifest)
            self.assertTrue(any("unexpected release assets" in e for e in extra_errors))
            self.assertTrue(any("release assets count=21" in e for e in extra_errors))

    def test_mismatched_hash_or_report_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            report, dist = self._synthetic_publications(root)
            (dist / "volume-1-from-documents-to-trustworthy-knowledge-graphs.pdf").write_text(
                "altered content\n", encoding="utf-8"
            )
            errors = release.validate_build_report(report, self.manifest, root, require_files=True)
            self.assertTrue(any("size mismatch" in e for e in errors))

            report["companions"].pop("llm-explained-visually")
            errors = release.validate_build_report(report, self.manifest, root)
            self.assertTrue(any("report companions keys" in e for e in errors))

    def test_workflows_use_release_manifest_validation(self) -> None:
        build_workflow = (ROOT / ".github" / "workflows" / "build-books.yml").read_text(encoding="utf-8")
        release_workflow = (ROOT / ".github" / "workflows" / "release-books.yml").read_text(encoding="utf-8")
        self.assertIn("validate_release_manifest.py", build_workflow)
        self.assertIn("validate_release_manifest.py", release_workflow)
        self.assertIn("--assets-dir release-assets", release_workflow)
        self.assertIn("--release-version", release_workflow)
        build_script = (ROOT / "publishers" / "build_books.py").read_text(encoding="utf-8")
        self.assertIn("release-manifest.json", build_script)
        self.assertIn("release_manifest", build_script)
        for publication in self.manifest["publications"]:
            self.assertIn(publication["stem"], release_workflow, publication["id"])
            self.assertIn(publication["stem"], build_workflow, publication["id"])
        self.assertIn("files: release-assets/*", release_workflow)
        self.assertIn("20 publication files", release_workflow)
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("20 assets", readme)
        self.assertIn("Review-and-correction phase", readme)
        self.assertIn("books/review/independent-review-plan.md", readme)
        review_plan = (ROOT / "books" / "review" / "independent-review-plan.md").read_text(encoding="utf-8")
        for track in (
            "Track 1 — Technical and evidence review",
            "Track 2 — Editorial, reader-path, and copy review",
            "Track 3 — Publication, CI, and release review",
        ):
            self.assertIn(track, review_plan)
        self.assertIn("publication architecture is now frozen", review_plan)


if __name__ == "__main__":
    unittest.main()
