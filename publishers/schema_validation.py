#!/usr/bin/env python3
"""Validate shared Volume IV JSON examples and test schema compatibility.

This is a small, dependency-free JSON Schema subset validator for the teaching
schemas in this repository. It is not a replacement for a full JSON Schema
library; it covers the keywords used by the shared contracts and fails closed
on unsupported keywords encountered in fixtures.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = (
    ROOT
    / "books"
    / "ontology-kg-in-practice-series"
    / "shared"
    / "schemas"
)
EXAMPLES_DIR = SCHEMA_DIR / "examples"
SUPPORTED_KEYWORDS = {
    "$schema", "$id", "$ref", "$defs", "title", "description", "type",
    "required", "properties", "additionalProperties", "items", "enum", "const",
    "pattern", "minLength", "maxLength", "minimum", "maximum", "minItems",
    "maxItems", "minProperties",
}


def _json_pointer(document: Any, pointer: str) -> Any:
    if pointer in ("", "/"):
        return document
    if not pointer.startswith("/"):
        raise ValueError(f"unsupported JSON pointer: {pointer}")
    current = document
    for raw in pointer.lstrip("/").split("/"):
        token = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(current, dict):
            current = current[token]
        elif isinstance(current, list):
            current = current[int(token)]
        else:
            raise KeyError(pointer)
    return current


def _resolve_ref(
    ref: str,
    root_schema: dict,
    schemas_dir: Path,
) -> tuple[dict, dict]:
    if ref.startswith("#"):
        return _json_pointer(root_schema, ref[1:]), root_schema
    file_part, _, fragment = ref.partition("#")
    path = (schemas_dir / file_part).resolve()
    if not path.is_file():
        raise FileNotFoundError(f"schema reference not found: {ref}")
    loaded = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, dict):
        raise ValueError(f"referenced schema is not an object: {ref}")
    if fragment:
        return _json_pointer(loaded, "/" + fragment.lstrip("/")), loaded
    return loaded, loaded


def _type_matches(instance: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(instance, dict)
    if expected == "array":
        return isinstance(instance, list)
    if expected == "string":
        return isinstance(instance, str)
    if expected == "integer":
        return isinstance(instance, int) and not isinstance(instance, bool)
    if expected == "number":
        return isinstance(instance, (int, float)) and not isinstance(instance, bool)
    if expected == "boolean":
        return isinstance(instance, bool)
    if expected == "null":
        return instance is None
    raise ValueError(f"unsupported schema type: {expected}")


def validate_instance(
    instance: Any,
    schema: dict,
    *,
    root_schema: dict | None = None,
    schemas_dir: Path = SCHEMA_DIR,
    path: str = "$",
    errors: list[str] | None = None,
) -> list[str]:
    if errors is None:
        errors = []
    if root_schema is None:
        root_schema = schema
    if not isinstance(schema, dict):
        errors.append(f"{path}: schema is not an object")
        return errors
    unknown = set(schema) - SUPPORTED_KEYWORDS
    if unknown:
        errors.append(f"{path}: unsupported schema keywords: {sorted(unknown)}")
        return errors
    if "$ref" in schema:
        try:
            resolved, resolved_root = _resolve_ref(schema["$ref"], root_schema, schemas_dir)
        except (FileNotFoundError, KeyError, ValueError) as exc:
            errors.append(f"{path}: unresolved $ref {schema['$ref']!r}: {exc}")
            return errors
        return validate_instance(
            instance,
            resolved,
            root_schema=resolved_root,
            schemas_dir=schemas_dir,
            path=path,
            errors=errors,
        )
    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: value {instance!r} not in enum {schema['enum']!r}")
    expected_type = schema.get("type")
    if expected_type is not None:
        if isinstance(expected_type, list):
            ok = any(_type_matches(instance, t) for t in expected_type)
        else:
            ok = _type_matches(instance, expected_type)
        if not ok:
            errors.append(f"{path}: expected type {expected_type!r}, got {type(instance).__name__}")
            return errors
    if isinstance(instance, dict):
        for key in schema.get("required", []):
            if key not in instance:
                errors.append(f"{path}: missing required property {key!r}")
        properties = schema.get("properties", {})
        for key, value in instance.items():
            if key in properties:
                validate_instance(
                    value,
                    properties[key],
                    root_schema=root_schema,
                    schemas_dir=schemas_dir,
                    path=f"{path}.{key}",
                    errors=errors,
                )
                continue
            additional = schema.get("additionalProperties", True)
            if additional is False:
                errors.append(f"{path}: unexpected property {key!r}")
            elif isinstance(additional, dict):
                validate_instance(
                    value,
                    additional,
                    root_schema=root_schema,
                    schemas_dir=schemas_dir,
                    path=f"{path}.{key}",
                    errors=errors,
                )
        minimum_properties = schema.get("minProperties")
        if minimum_properties is not None and len(instance) < minimum_properties:
            errors.append(f"{path}: expected at least {minimum_properties} properties")
    if isinstance(instance, list):
        minimum_items = schema.get("minItems")
        maximum_items = schema.get("maxItems")
        if minimum_items is not None and len(instance) < minimum_items:
            errors.append(f"{path}: expected at least {minimum_items} items")
        if maximum_items is not None and len(instance) > maximum_items:
            errors.append(f"{path}: expected at most {maximum_items} items")
        items = schema.get("items")
        if isinstance(items, dict):
            for index, item in enumerate(instance):
                validate_instance(
                    item,
                    items,
                    root_schema=root_schema,
                    schemas_dir=schemas_dir,
                    path=f"{path}[{index}]",
                    errors=errors,
                )
    if isinstance(instance, str):
        minimum_length = schema.get("minLength")
        maximum_length = schema.get("maxLength")
        if minimum_length is not None and len(instance) < minimum_length:
            errors.append(f"{path}: string shorter than minLength {minimum_length}")
        if maximum_length is not None and len(instance) > maximum_length:
            errors.append(f"{path}: string longer than maxLength {maximum_length}")
        if "pattern" in schema and re.search(schema["pattern"], instance) is None:
            errors.append(f"{path}: string does not match pattern {schema['pattern']!r}")
    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: value {instance} below minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: value {instance} above maximum {schema['maximum']}")
    return errors


def validate_file(instance_path: Path, schema_path: Path) -> list[str]:
    instance = json.loads(instance_path.read_text(encoding="utf-8"))
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    return validate_instance(instance, schema, schemas_dir=schema_path.parent)


def schema_compatibility_errors(
    old: dict,
    new: dict,
    *,
    path: str = "$",
) -> list[str]:
    """Report common breaking changes for additive/backward-compatible schemas."""
    errors: list[str] = []
    old_props = old.get("properties", {}) if isinstance(old, dict) else {}
    new_props = new.get("properties", {}) if isinstance(new, dict) else {}
    old_required = set(old.get("required", []))
    new_required = set(new.get("required", []))
    for key in sorted(new_required - old_required):
        errors.append(f"{path}: newly required property {key!r} is breaking")
    for key in sorted(set(old_props) - set(new_props)):
        errors.append(f"{path}: property {key!r} removed")
    for key in sorted(set(old_props) & set(new_props)):
        old_prop, new_prop = old_props[key], new_props[key]
        if old_prop.get("type") != new_prop.get("type"):
            errors.append(f"{path}.{key}: type changed {old_prop.get('type')!r} -> {new_prop.get('type')!r}")
        old_enum = old_prop.get("enum")
        new_enum = new_prop.get("enum")
        if old_enum is not None and new_enum is not None:
            removed = sorted(set(old_enum) - set(new_enum))
            if removed:
                errors.append(f"{path}.{key}: enum values removed: {removed}")
        if old_prop.get("additionalProperties") is not False and new_prop.get("additionalProperties") is False:
            errors.append(f"{path}.{key}: additionalProperties tightened to false")
    return errors


def validate_examples(schema_dir: Path = SCHEMA_DIR) -> list[str]:
    errors: list[str] = []
    examples = schema_dir / "examples"
    for instance_path in sorted(examples.glob("*.json")):
        name = instance_path.name
        if name.endswith(".valid.json"):
            stem = name[: -len(".valid.json")]
            schema_path = schema_dir / f"{stem}.schema.json"
            if not schema_path.is_file():
                errors.append(f"{name}: missing schema {schema_path.name}")
                continue
            validation = validate_file(instance_path, schema_path)
            if validation:
                errors.append(f"{name}: expected valid but got {validation}")
        elif name.endswith(".invalid.json"):
            stem = name[: -len(".invalid.json")]
            schema_path = schema_dir / f"{stem}.schema.json"
            if not schema_path.is_file():
                errors.append(f"{name}: missing schema {schema_path.name}")
                continue
            validation = validate_file(instance_path, schema_path)
            if not validation:
                errors.append(f"{name}: expected validation to fail, but it passed")
        else:
            errors.append(f"{name}: example name must end with .valid.json or .invalid.json")
    return errors


def main() -> int:
    errors = validate_examples()
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        print(f"Schema example validation failed with {len(errors)} error(s).", file=sys.stderr)
        return 1
    count = len(list(EXAMPLES_DIR.glob("*.json")))
    print(f"Validated {count} schema example fixture(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
