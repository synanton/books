import copy
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "publishers"))

import schema_validation as sv  # noqa: E402

CHAPTERS = (
    ROOT
    / "books"
    / "ontology-kg-in-practice-series"
    / "volume-4-domain-adaptive-intelligence"
    / "chapters"
)


class SharedSchemaTests(unittest.TestCase):
    def setUp(self) -> None:
        self.schema_dir = sv.SCHEMA_DIR
        self.examples_dir = self.schema_dir / "examples"

    def _load(self, name: str) -> dict:
        return json.loads((self.schema_dir / name).read_text(encoding="utf-8"))

    def test_canonical_valid_and_invalid_examples(self) -> None:
        self.assertEqual(sv.validate_examples(self.schema_dir), [])

    def test_required_enum_pattern_and_extra_property_errors(self) -> None:
        result = json.loads(
            (self.examples_dir / "extraction-result.valid.json").read_text(encoding="utf-8")
        )
        schema = self._load("extraction-result.schema.json")
        self.assertEqual(sv.validate_instance(result, schema, schemas_dir=self.schema_dir), [])

        missing = copy.deepcopy(result)
        del missing["documentId"]
        errors = sv.validate_instance(missing, schema, schemas_dir=self.schema_dir)
        self.assertTrue(any("missing required property 'documentId'" in e for e in errors))

        bad_enum = copy.deepcopy(result)
        bad_enum["candidates"][0]["status"] = "PROBABLY_FOUND"
        errors = sv.validate_instance(bad_enum, schema, schemas_dir=self.schema_dir)
        self.assertTrue(any("not in enum" in e for e in errors))

        extra = copy.deepcopy(result)
        extra["unexpected"] = True
        errors = sv.validate_instance(extra, schema, schemas_dir=self.schema_dir)
        self.assertTrue(any("unexpected property 'unexpected'" in e for e in errors))

        bad_pattern = copy.deepcopy(result)
        bad_pattern["documentId"] = "policy-00421"
        errors = sv.validate_instance(bad_pattern, schema, schemas_dir=self.schema_dir)
        self.assertTrue(any("does not match pattern" in e for e in errors))

    def test_referenced_evidence_schema_is_enforced(self) -> None:
        result = json.loads(
            (self.examples_dir / "extraction-result.valid.json").read_text(encoding="utf-8")
        )
        schema = self._load("extraction-result.schema.json")
        broken = copy.deepcopy(result)
        del broken["candidates"][0]["evidence"][0]["sourceSha256"]
        errors = sv.validate_instance(broken, schema, schemas_dir=self.schema_dir)
        self.assertTrue(any("sourceSha256" in e for e in errors))

    def test_schema_compatibility_detects_breaking_changes(self) -> None:
        old = {
            "type": "object",
            "required": ["field"],
            "properties": {
                "field": {"type": "string"},
                "status": {"type": "string", "enum": ["FOUND", "NOT_FOUND"]},
            },
        }
        additive = copy.deepcopy(old)
        additive["properties"]["confidence"] = {"type": "number"}
        self.assertEqual(sv.schema_compatibility_errors(old, additive), [])

        newly_required = copy.deepcopy(old)
        newly_required["required"].append("confidence")
        newly_required["properties"]["confidence"] = {"type": "number"}
        errors = sv.schema_compatibility_errors(old, newly_required)
        self.assertTrue(any("newly required" in e for e in errors))

        narrowed_enum = copy.deepcopy(old)
        narrowed_enum["properties"]["status"]["enum"] = ["FOUND"]
        errors = sv.schema_compatibility_errors(old, narrowed_enum)
        self.assertTrue(any("enum values removed" in e for e in errors))

        removed = copy.deepcopy(old)
        del removed["properties"]["status"]
        errors = sv.schema_compatibility_errors(old, removed)
        self.assertTrue(any("property 'status' removed" in e for e in errors))

        changed_type = copy.deepcopy(old)
        changed_type["properties"]["field"]["type"] = "number"
        errors = sv.schema_compatibility_errors(old, changed_type)
        self.assertTrue(any("type changed" in e for e in errors))

    def test_all_chapter_json_examples_parse(self) -> None:
        checked = 0
        for path in sorted(CHAPTERS.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            for index, match in enumerate(
                re.finditer(r"```json\n(.*?)\n```", text, re.DOTALL), 1
            ):
                try:
                    json.loads(match.group(1))
                except json.JSONDecodeError as exc:
                    self.fail(f"{path.name} JSON block {index}: {exc}")
                checked += 1
        self.assertGreater(checked, 100)


if __name__ == "__main__":
    unittest.main()
