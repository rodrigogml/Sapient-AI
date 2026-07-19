#!/usr/bin/env python3
"""Validate and query the central review-pipeline registry."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


STAGE_ID_RE = re.compile(r"^review-pipeline-[1-9][0-9]*-[a-z0-9]+(?:-[a-z0-9]+)*$")
VERSION_RE = re.compile(r"^[1-9][0-9]*\.[0-9]+\.[0-9]+$")
PREFIX_RE = re.compile(r"^[A-Z]{2,6}$")
ALLOWED_LIFECYCLES = {"implemented", "planned", "retired"}
ALLOWED_APPLICABILITY = {"always", "file-extension", "spring-boot-project", "mysql-database-scope"}
REGISTRY_FIELDS = {
    "schema_version", "pipeline_id", "pipeline_version", "review_directory",
    "review_id_pattern", "branch_pattern", "single_active_review", "stages",
}
STAGE_FIELDS = {
    "order", "id", "lifecycle", "predecessor", "mandatory_checkpoint", "skill_directory",
    "report", "report_template", "contributes_tasks", "task_prefix", "applicability",
}


class PipelineRegistryError(RuntimeError):
    """Report an invalid pipeline registry."""


def reject_duplicate_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise PipelineRegistryError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def load_registry(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=reject_duplicate_keys)
    except json.JSONDecodeError as exc:
        raise PipelineRegistryError(f"Invalid pipeline JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise PipelineRegistryError("Pipeline registry root must be an object.")
    return data


def validate_applicability(stage_id: str, applicability: Any) -> None:
    if not isinstance(applicability, dict):
        raise PipelineRegistryError(f"{stage_id}: applicability must be an object.")
    mode = applicability.get("mode")
    description = applicability.get("description")
    if mode not in ALLOWED_APPLICABILITY or not isinstance(description, str) or not description.strip():
        raise PipelineRegistryError(f"{stage_id}: invalid applicability mode or description.")
    if mode == "file-extension":
        if set(applicability) != {"mode", "extensions", "description"}:
            raise PipelineRegistryError(f"{stage_id}: file-extension has unexpected fields.")
        extensions = applicability.get("extensions")
        if not isinstance(extensions, list) or not extensions or not all(
            isinstance(value, str) and re.fullmatch(r"\.[a-z0-9]+", value) for value in extensions
        ):
            raise PipelineRegistryError(f"{stage_id}: file-extension requires normalized extensions.")
    if mode == "spring-boot-project":
        if set(applicability) != {"mode", "evidence", "description"}:
            raise PipelineRegistryError(f"{stage_id}: spring-boot-project has unexpected fields.")
        evidence = applicability.get("evidence")
        if not isinstance(evidence, list) or not evidence or not all(isinstance(value, str) and value for value in evidence):
            raise PipelineRegistryError(f"{stage_id}: spring-boot-project requires evidence markers.")
    if mode == "mysql-database-scope":
        if set(applicability) != {"mode", "extensions", "evidence", "description"}:
            raise PipelineRegistryError(f"{stage_id}: mysql-database-scope has unexpected fields.")
        extensions = applicability.get("extensions")
        evidence = applicability.get("evidence")
        if not isinstance(extensions, list) or not extensions or not all(
            isinstance(value, str) and re.fullmatch(r"\.[a-z0-9]+", value) for value in extensions
        ):
            raise PipelineRegistryError(f"{stage_id}: mysql-database-scope requires normalized extensions.")
        if not isinstance(evidence, list) or not evidence or not all(isinstance(value, str) and value for value in evidence):
            raise PipelineRegistryError(f"{stage_id}: mysql-database-scope requires evidence markers.")
    if mode == "always" and set(applicability) != {"mode", "description"}:
        raise PipelineRegistryError(f"{stage_id}: always applicability has unexpected fields.")


def validate_registry(path: Path, pipeline_directory: Path | None = None) -> dict[str, Any]:
    data = load_registry(path)
    if set(data) != REGISTRY_FIELDS:
        missing = sorted(REGISTRY_FIELDS - data.keys())
        extra = sorted(data.keys() - REGISTRY_FIELDS)
        raise PipelineRegistryError(f"Registry fields mismatch; missing={missing}, extra={extra}.")
    if data["schema_version"] != 1 or data["pipeline_id"] != "review-pipeline":
        raise PipelineRegistryError("schema_version/pipeline_id must be 1/review-pipeline.")
    if not isinstance(data["pipeline_version"], str) or not VERSION_RE.fullmatch(data["pipeline_version"]):
        raise PipelineRegistryError("pipeline_version must use semantic numeric versioning.")
    if data["review_directory"] != "reviews" or data["single_active_review"] is not True:
        raise PipelineRegistryError("review_directory/single_active_review must be reviews/true.")
    for field in ("review_id_pattern", "branch_pattern"):
        try:
            re.compile(data[field])
        except (TypeError, re.error) as exc:
            raise PipelineRegistryError(f"{field} must be a valid regular expression.") from exc
    if not re.fullmatch(data["review_id_pattern"], "20260717_000") or re.fullmatch(data["review_id_pattern"], "20260717_00"):
        raise PipelineRegistryError("review_id_pattern does not enforce YYYYMMDD_XXX.")
    if not re.fullmatch(data["branch_pattern"], "review-20260717_000") or re.fullmatch(data["branch_pattern"], "codex/review-20260717_000"):
        raise PipelineRegistryError("branch_pattern does not enforce review-YYYYMMDD_XXX.")

    stages = data["stages"]
    if not isinstance(stages, list) or not stages:
        raise PipelineRegistryError("stages must be a non-empty list.")
    ids: set[str] = set()
    reports: set[str] = set()
    prefixes: set[str] = set()
    base = pipeline_directory or path.parent.parent
    previous: str | None = None
    seen_non_implemented = False
    for index, stage in enumerate(stages, 1):
        if not isinstance(stage, dict) or set(stage) != STAGE_FIELDS:
            raise PipelineRegistryError(f"Stage {index} must contain exactly the registry stage fields.")
        stage_id = stage["id"]
        if stage["order"] != index or not isinstance(stage_id, str) or not STAGE_ID_RE.fullmatch(stage_id):
            raise PipelineRegistryError(f"Stage {index} has invalid order or id.")
        if int(stage_id.split("-pipeline-", 1)[1].split("-", 1)[0]) != index:
            raise PipelineRegistryError(f"{stage_id}: numeric id must match stage order {index}.")
        if stage_id in ids or stage["report"] in reports:
            raise PipelineRegistryError(f"Duplicate stage id or report: {stage_id}")
        if stage["predecessor"] != previous:
            raise PipelineRegistryError(f"{stage_id}: predecessor must be {previous!r}.")
        if stage["lifecycle"] not in ALLOWED_LIFECYCLES or not isinstance(stage["mandatory_checkpoint"], bool):
            raise PipelineRegistryError(f"{stage_id}: invalid lifecycle or mandatory_checkpoint.")
        if stage["lifecycle"] != "implemented":
            seen_non_implemented = True
        elif seen_non_implemented:
            raise PipelineRegistryError(f"{stage_id}: implemented stages must form a contiguous prefix.")
        contributes = stage["contributes_tasks"]
        prefix = stage["task_prefix"]
        if not isinstance(contributes, bool) or (contributes and (not isinstance(prefix, str) or not PREFIX_RE.fullmatch(prefix))):
            raise PipelineRegistryError(f"{stage_id}: task contribution requires a valid prefix.")
        if not contributes and prefix is not None:
            raise PipelineRegistryError(f"{stage_id}: non-task stage must use a null task_prefix.")
        if prefix in prefixes:
            raise PipelineRegistryError(f"Duplicate task prefix: {prefix}")
        validate_applicability(stage_id, stage["applicability"])
        if not isinstance(stage["report"], str) or not re.fullmatch(r"[a-z0-9-]+\.md", stage["report"]):
            raise PipelineRegistryError(f"{stage_id}: invalid report filename.")
        if stage["lifecycle"] == "implemented":
            if stage["skill_directory"] != stage_id:
                raise PipelineRegistryError(f"{stage_id}: skill_directory must equal the stage id.")
            for field in ("skill_directory", "report_template"):
                candidate = Path(stage[field])
                if candidate.is_absolute() or ".." in candidate.parts or "\\" in stage[field]:
                    raise PipelineRegistryError(f"{stage_id}: {field} must be a safe POSIX-relative path.")
            skill_directory = base / stage["skill_directory"]
            template = base / stage["report_template"]
            skill_file = skill_directory / "SKILL.md"
            if not skill_file.is_file() or not template.is_file():
                raise PipelineRegistryError(f"{stage_id}: implemented skill or report template is missing.")
            match = re.search(r"(?m)^name: ([a-z0-9-]+)$", skill_file.read_text(encoding="utf-8"))
            if not match or match.group(1) != stage_id or skill_directory.name != stage["skill_directory"]:
                raise PipelineRegistryError(f"{stage_id}: skill identity does not match its directory.")
        ids.add(stage_id)
        reports.add(stage["report"])
        if prefix is not None:
            prefixes.add(prefix)
        previous = stage_id
    return data


def stage_by_id(registry: dict[str, Any], stage_id: str) -> dict[str, Any]:
    for stage in registry["stages"]:
        if stage["id"] == stage_id:
            return stage
    raise PipelineRegistryError(f"Unknown stage: {stage_id}")


def adjacent_stage(registry: dict[str, Any], stage_id: str, offset: int) -> dict[str, Any] | None:
    stages = [stage for stage in registry["stages"] if stage["lifecycle"] == "implemented"]
    for index, stage in enumerate(stages):
        if stage["id"] == stage_id:
            adjacent = index + offset
            return stages[adjacent] if 0 <= adjacent < len(stages) else None
    raise PipelineRegistryError(f"Unknown implemented stage: {stage_id}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", type=Path, required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("validate")
    for command in ("stage", "previous", "next"):
        subparser = commands.add_parser(command)
        subparser.add_argument("--stage", required=True)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        registry = validate_registry(args.registry)
        if args.command == "validate":
            result: Any = {
                "pipeline_id": registry["pipeline_id"],
                "pipeline_version": registry["pipeline_version"],
                "schema_version": registry["schema_version"],
                "implemented_stages": len([stage for stage in registry["stages"] if stage["lifecycle"] == "implemented"]),
            }
        elif args.command == "stage":
            result = stage_by_id(registry, args.stage)
        else:
            result = adjacent_stage(registry, args.stage, -1 if args.command == "previous" else 1)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (OSError, PipelineRegistryError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
