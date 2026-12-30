from __future__ import annotations

import importlib
import json
import sys
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = REPO_ROOT / "glon" / "dockuri.json"
EXPECTED_SCHEMA = "wellmanifest.dockuri/manifest/v1"
EXPECTED_APP = "semcod-glon"
EXPECTED_VERSION = "1.0.0"
EXPECTED_REPOSITORY = "https://github.com/semcod/glon"
EXPECTED_AUTHORITY = "catalog_only_no_execution_grant"
ALLOWED_EFFECTS = frozenset({"pure", "read"})
EXPECTED_URI_PREFIX = "proc://semcod-glon/"


def _load_manifest() -> dict[str, Any]:
    raw = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        msg = "Manifest root must be a JSON object"
        raise TypeError(msg)
    return raw


def _resolve_runtime_ref(runtime_ref: str) -> Callable[..., Any]:
    repo_root_str = str(REPO_ROOT)
    if repo_root_str not in sys.path:
        sys.path.insert(0, repo_root_str)

    rel_path, symbol_name = runtime_ref.split(":", maxsplit=1)
    module_name = (rel_path[:-3] if rel_path.endswith(".py") else rel_path).replace(
        "/", "."
    )
    module = importlib.import_module(module_name)
    target = getattr(module, symbol_name)
    if not callable(target):
        msg = f"Runtime ref is not callable: {runtime_ref}"
        raise TypeError(msg)
    return target  # type: ignore[no-any-return]


def test_dockuri_manifest_structure_and_closed_schemas() -> None:
    manifest = _load_manifest()

    assert manifest["schema"] == EXPECTED_SCHEMA
    assert manifest["app"] == EXPECTED_APP
    assert manifest["version"] == EXPECTED_VERSION
    assert manifest["repository"] == EXPECTED_REPOSITORY
    assert manifest["authority"] == EXPECTED_AUTHORITY
    assert manifest["grants_execution_authority"] is False

    operations = manifest["operations"]
    assert isinstance(operations, list)
    assert len(operations) == 6

    seen_ids: set[str] = set()
    seen_uris: set[str] = set()
    for op in operations:
        assert isinstance(op, dict)
        op_id = op["id"]
        uri = op["uri"]
        description = op["description"]
        effects = op["effects"]
        runtime_ref = op["runtimeRef"]
        input_schema = op["inputSchema"]

        assert isinstance(op_id, str) and op_id
        assert op_id not in seen_ids
        seen_ids.add(op_id)

        assert isinstance(uri, str)
        assert uri.startswith(EXPECTED_URI_PREFIX)
        assert uri.endswith("/v1")
        assert uri not in seen_uris
        seen_uris.add(uri)

        assert isinstance(description, str) and description

        assert isinstance(effects, list) and effects
        assert set(effects).issubset(ALLOWED_EFFECTS)

        assert isinstance(runtime_ref, str) and ":" in runtime_ref
        rel_path, symbol_name = runtime_ref.split(":", maxsplit=1)
        assert (REPO_ROOT / rel_path).is_file()
        assert symbol_name

        assert isinstance(input_schema, dict)
        assert input_schema["type"] == "object"
        assert input_schema["additionalProperties"] is False
        assert isinstance(input_schema["properties"], dict)

        output_schema = op.get("outputSchema")
        _assert_closed_output_schema(output_schema, f"{op_id}.outputSchema")


def _assert_closed_output_schema(schema: Any, label: str) -> None:
    assert isinstance(schema, dict) and schema, f"{label} must be a non-empty dict"
    for kw in ("anyOf", "oneOf"):
        branches = schema.get(kw)
        if isinstance(branches, list) and branches:
            for idx, branch in enumerate(branches):
                _assert_closed_output_schema(branch, f"{label}.{kw}[{idx}]")
            return
    schema_type = schema.get("type")
    type_list = schema_type if isinstance(schema_type, list) else ([schema_type] if schema_type is not None else [])
    if "object" in type_list:
        assert "properties" in schema or "required" in schema, f"{label} bare object"
        additional = schema.get("additionalProperties")
        assert additional is False or (isinstance(additional, dict) and bool(additional)), f"{label} open object"
        for prop_name, prop_schema in schema.get("properties", {}).items():
            _assert_closed_output_schema(prop_schema, f"{label}.{prop_name}")
    if "array" in type_list:
        assert isinstance(schema.get("items"), dict), f"{label} open array"
        _assert_closed_output_schema(schema["items"], f"{label}.items")
    assert type_list or "const" in schema or "enum" in schema, f"{label} unconstrained"


def test_runtime_refs_resolve_and_invoke_all_six_operations(tmp_path: Path) -> None:
    manifest = _load_manifest()
    by_id: dict[str, Callable[..., Any]] = {}
    for op in manifest["operations"]:
        by_id[op["id"]] = _resolve_runtime_ref(op["runtimeRef"])

    parse_git_url = by_id["parse_glon_git_url"]
    assert parse_git_url("https://github.com/semcod/glon.git") == ("semcod", "glon")
    assert parse_git_url("git@github.com:semcod/glon.git") == ("semcod", "glon")
    assert parse_git_url("not-a-url") is None

    parse_time_filter = by_id["parse_glon_time_filter"]
    assert isinstance(parse_time_filter("last week"), datetime)
    assert parse_time_filter("all") is None

    (tmp_path / "semcod" / "glon").mkdir(parents=True)
    (tmp_path / "wellmanifest" / "dockuri").mkdir(parents=True)

    list_projects = by_id["list_glon_projects"]
    assert list_projects(str(tmp_path)) == [
        "semcod/glon",
        "wellmanifest/dockuri",
    ]

    list_projects_with_time = by_id["list_glon_projects_with_time"]
    detailed = list_projects_with_time(str(tmp_path))
    assert len(detailed) == 2
    expected_keys = {"name", "path", "mtime", "owner", "repo"}
    for entry in detailed:
        assert expected_keys.issubset(entry.keys())
        assert isinstance(entry["mtime"], datetime)

    measure_object_size = by_id["measure_glon_object_size"]
    assert measure_object_size({"a": 1}) > 0

    find_object_cycles = by_id["find_glon_object_cycles"]
    node_a: list[Any] = []
    node_b: list[Any] = [node_a]
    node_a.append(node_b)
    try:
        cycles = find_object_cycles(node_a, max_depth=4)
        assert len(cycles) >= 1
    finally:
        node_a.clear()
        node_b.clear()
