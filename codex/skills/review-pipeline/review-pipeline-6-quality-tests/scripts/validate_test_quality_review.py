#!/usr/bin/env python3
"""Validate the test-quality checklist and review-stage artifacts."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any


STAGE_ID = "review-pipeline-6-quality-tests"
STATIC_IDS = [f"QTR-{index:03d}" for index in range(1, 7)]
CHECK_RE = re.compile(r"^- \[ \] (QTR-\d{3}) \[(conditional|defer)\] Verificar: (.+)$")
ROW_RE = re.compile(
    r"^\| (QTR-(?:\d{3}|DYN-\d{3})) \| "
    r"(compliant|tasked|not-applicable|blocked) \| (.*?) \| (.*?) \|$"
)
BEHAVIOR_RE = re.compile(
    r"^\| (B-\d{3}) \| (.*?) \| (.*?) \| "
    r"(covered|partial|uncovered|blocked) \| (.*?) \| (.*?) \|$"
)
TASK_RE = re.compile(r"\b([A-Z]{2,6}-\d{3})\b")


class TestQualityReviewError(RuntimeError):
    """Report an invalid test-quality review artifact."""


def parse_scalar(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw.strip().strip('"').strip("'")


def frontmatter(content: str) -> dict[str, Any]:
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        raise TestQualityReviewError("Document must start with YAML frontmatter.")
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration as exc:
        raise TestQualityReviewError("Frontmatter is not closed.") from exc
    data: dict[str, Any] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise TestQualityReviewError(f"Invalid frontmatter line: {line}")
        key, raw = line.split(":", 1)
        key = key.strip()
        if key in data:
            raise TestQualityReviewError(f"Duplicate frontmatter field: {key}")
        data[key] = parse_scalar(raw.strip())
    return data


def checklist_hash(content: str) -> str:
    match = re.search(r"^- \*\*SHA-256 da seção normalizada\*\*: `([0-9a-f]{64})`$", content, re.MULTILINE)
    if not match:
        raise TestQualityReviewError("Checklist tests-section SHA-256 is missing.")
    return match.group(1)


def tests_section(source: Path) -> str:
    lines = source.read_text(encoding="utf-8-sig").splitlines()
    start = next((index for index, line in enumerate(lines) if line == "# Testes"), None)
    if start is None:
        raise TestQualityReviewError("Source does not contain a Testes section.")
    end = next((index for index in range(start + 1, len(lines)) if lines[index].startswith("# ")), len(lines))
    return "\n".join(lines[start:end]).rstrip() + "\n"


def tests_section_hash(source: Path) -> str:
    return hashlib.sha256(tests_section(source).encode("utf-8")).hexdigest()


def validate_checklist(checklist: Path, source: Path | None = None, allow_drift: bool = False) -> dict[str, str]:
    content = checklist.read_text(encoding="utf-8")
    rules = [match for line in content.splitlines() if (match := CHECK_RE.fullmatch(line))]
    ids = [match.group(1) for match in rules]
    if ids != STATIC_IDS:
        raise TestQualityReviewError(f"Checklist must contain sequential QTR-001..QTR-006; found {len(ids)} rules.")
    expected_hash = checklist_hash(content)
    if source is not None:
        actual_hash = tests_section_hash(source)
        if actual_hash != expected_hash and not allow_drift:
            raise TestQualityReviewError(f"Test rules drift: expected {expected_hash}, found {actual_hash}.")
    return {match.group(1): match.group(2) for match in rules}


def load_module(script: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, script)
    if not spec or not spec.loader:
        raise TestQualityReviewError(f"Unable to load shared validator: {script}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def string_list(data: dict[str, Any], field: str) -> list[str]:
    value = data[field]
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        raise TestQualityReviewError(f"{field} must be a JSON list of non-empty values.")
    if len(value) != len(set(value)):
        raise TestQualityReviewError(f"{field} contains duplicates.")
    return value


def validate_report(
    report: Path,
    discovery: Path,
    tasks: Path,
    checklist: Path,
    tasks_script: Path,
    registry: Path,
    pipeline_script: Path,
) -> None:
    content = report.read_text(encoding="utf-8")
    if "{{" in content or "}}" in content:
        raise TestQualityReviewError("Report contains unresolved placeholders.")
    report_data = frontmatter(content)
    discovery_data = frontmatter(discovery.read_text(encoding="utf-8"))
    required = {
        "review_id", "review_branch", "status", "current_stage", "started_at", "completed_at",
        "baseline_commit", "reviewed_commit", "checklist_source_sha256", "routed_tests_section_sha256",
        "rule_sources", "project_roots", "scoped_code", "test_files", "test_commands", "coverage_evidence",
        "behavior_count", "covered_behavior_count", "partial_behavior_count", "uncovered_behavior_count",
        "blocked_behavior_count", "compliant_count", "fixed_count", "tasked_count", "not_applicable_count",
        "blocked_count", "tasks_count",
    }
    missing = sorted(required - report_data.keys())
    if missing:
        raise TestQualityReviewError(f"Missing report fields: {', '.join(missing)}")

    pipeline_module = load_module(pipeline_script, "review_pipeline_registry")
    registry_data = pipeline_module.validate_registry(registry, registry.parent.parent)
    stage = pipeline_module.stage_by_id(registry_data, STAGE_ID)
    predecessor = pipeline_module.stage_by_id(registry_data, stage["predecessor"])
    review_id = str(report_data["review_id"])
    if report.parent.name != review_id or report.name != stage["report"]:
        raise TestQualityReviewError(f"Report path must be reviews/<ID>/{stage['report']}.")
    if report_data["review_branch"] != f"review-{review_id}":
        raise TestQualityReviewError("review_branch does not match review_id.")
    if report_data["current_stage"] != STAGE_ID:
        raise TestQualityReviewError("current_stage is invalid.")
    if report_data["status"] not in {"completed", "not-applicable"}:
        raise TestQualityReviewError("status must be completed or not-applicable.")
    for field in ("review_id", "review_branch", "baseline_commit"):
        if report_data[field] != discovery_data.get(field):
            raise TestQualityReviewError(f"Report/discovery mismatch: {field}")
    if (
        discovery_data.get("pipeline_schema_version") != registry_data["schema_version"]
        or discovery_data.get("pipeline_version") != registry_data["pipeline_version"]
    ):
        raise TestQualityReviewError("Discovery pipeline version does not match the registry.")
    if discovery_data.get("current_stage") != STAGE_ID or discovery_data.get("stage_status") != "completed":
        raise TestQualityReviewError("Discovery checkpoint was not advanced to the test-quality stage.")

    roots = string_list(report_data, "project_roots")
    scoped_code = string_list(report_data, "scoped_code")
    test_files = string_list(report_data, "test_files")
    test_commands = string_list(report_data, "test_commands")
    coverage_evidence = string_list(report_data, "coverage_evidence")
    included = discovery_data.get("included_paths", [])
    if any(path not in included for path in scoped_code):
        raise TestQualityReviewError("scoped_code contains paths outside discovery scope.")

    validate_checklist(checklist)
    embedded_hash = checklist_hash(checklist.read_text(encoding="utf-8"))
    if report_data["checklist_source_sha256"] != embedded_hash:
        raise TestQualityReviewError("checklist_source_sha256 does not match the embedded checklist.")
    if not re.fullmatch(r"[0-9a-f]{64}", str(report_data["routed_tests_section_sha256"])):
        raise TestQualityReviewError("routed_tests_section_sha256 must be a lowercase SHA-256.")

    rule_rows = [match for line in content.splitlines() if (match := ROW_RE.fullmatch(line))]
    row_ids = [match.group(1) for match in rule_rows]
    if len(row_ids) != len(set(row_ids)):
        raise TestQualityReviewError("Checklist report contains duplicate rule rows.")
    static_rows = [rule_id for rule_id in row_ids if not rule_id.startswith("QTR-DYN-")]
    if static_rows != STATIC_IDS:
        raise TestQualityReviewError("Report must contain exactly one ordered row for QTR-001..QTR-006.")
    dynamic_rows = [rule_id for rule_id in row_ids if rule_id.startswith("QTR-DYN-")]
    if dynamic_rows != [f"QTR-DYN-{index:03d}" for index in range(1, len(dynamic_rows) + 1)]:
        raise TestQualityReviewError("Dynamic rule rows must use sequential QTR-DYN-NNN IDs.")

    behavior_rows = [match for line in content.splitlines() if (match := BEHAVIOR_RE.fullmatch(line))]
    behavior_ids = [match.group(1) for match in behavior_rows]
    if behavior_ids != [f"B-{index:03d}" for index in range(1, len(behavior_ids) + 1)]:
        raise TestQualityReviewError("Behavior rows must use unique sequential B-NNN IDs.")
    behavior_counts = {status: 0 for status in ("covered", "partial", "uncovered", "blocked")}
    behavior_task_refs: set[str] = set()
    for row in behavior_rows:
        status = row.group(4)
        behavior_counts[status] += 1
        refs = set(TASK_RE.findall(row.group(6)))
        if status in {"partial", "uncovered", "blocked"} and not refs:
            raise TestQualityReviewError(f"Behavior gap {row.group(1)} must reference a task.")
        behavior_task_refs.update(refs)
    behavior_fields = {
        "covered": "covered_behavior_count", "partial": "partial_behavior_count",
        "uncovered": "uncovered_behavior_count", "blocked": "blocked_behavior_count",
    }
    if report_data["behavior_count"] != len(behavior_rows):
        raise TestQualityReviewError("behavior_count does not match behavior rows.")
    for status, field in behavior_fields.items():
        if report_data[field] != behavior_counts[status]:
            raise TestQualityReviewError(f"{field} does not match behavior rows.")

    rule_counts = {status: 0 for status in ("compliant", "tasked", "not-applicable", "blocked")}
    rule_task_refs: set[str] = set()
    task_prefix = stage["task_prefix"]
    for row in rule_rows:
        status = row.group(2)
        rule_counts[status] += 1
        if status in {"tasked", "blocked"}:
            refs = set(re.findall(rf"\b{re.escape(task_prefix)}-\d{{3}}\b", row.group(4)))
            if not refs:
                raise TestQualityReviewError(f"{status.title()} row {row.group(1)} must reference a {task_prefix} task.")
            rule_task_refs.update(refs)
    count_fields = {
        "compliant": "compliant_count", "tasked": "tasked_count",
        "not-applicable": "not_applicable_count", "blocked": "blocked_count",
    }
    if report_data["fixed_count"] != 0:
        raise TestQualityReviewError("fixed_count must be zero; this stage is read-only.")
    for status, field in count_fields.items():
        if report_data[field] != rule_counts[status]:
            raise TestQualityReviewError(f"{field} does not match checklist rows.")

    tasks_module = load_module(tasks_script, "review_tasks_contract")
    task_state = tasks_module.validate_document(tasks)
    if task_state["review_id"] != review_id:
        raise TestQualityReviewError("tasks.md review_id does not match report.")
    blocks = tasks_module.stage_blocks(tasks.read_text(encoding="utf-8"))
    stage_keys = [block[0] for block in blocks]
    if (
        predecessor["id"] not in stage_keys
        or STAGE_ID not in stage_keys
        or stage_keys.index(predecessor["id"]) > stage_keys.index(STAGE_ID)
    ):
        raise TestQualityReviewError("tasks.md must contain the registry predecessor before the test-quality stage.")
    required_prefixes = {task_prefix}
    if predecessor["contributes_tasks"]:
        required_prefixes.add(predecessor["task_prefix"])
    if not required_prefixes.issubset(task_state["prefixes"]):
        raise TestQualityReviewError("tasks.md is missing registry-defined predecessor or test-quality prefixes.")

    all_task_ids = set(task_state["task_ids"])
    unknown_refs = behavior_task_refs - all_task_ids
    if unknown_refs:
        raise TestQualityReviewError(f"Behavior matrix references unknown tasks: {sorted(unknown_refs)}")
    quality_tasks = {task_id for task_id in all_task_ids if task_id.startswith(f"{task_prefix}-")}
    own_refs = rule_task_refs | {task_id for task_id in behavior_task_refs if task_id.startswith(f"{task_prefix}-")}
    if report_data["tasks_count"] != len(quality_tasks):
        raise TestQualityReviewError("tasks_count does not match test-quality tasks.")
    if own_refs != quality_tasks:
        raise TestQualityReviewError("Report task references and test-quality tasks do not match.")

    if report_data["status"] == "completed" and (not roots or not scoped_code or not behavior_rows):
        raise TestQualityReviewError("A completed report requires project roots, scoped code, and behaviors.")
    if report_data["status"] == "not-applicable":
        if roots or scoped_code or test_files or test_commands or coverage_evidence or behavior_rows or quality_tasks:
            raise TestQualityReviewError("A not-applicable report cannot contain test scope, behaviors, commands, or tasks.")
        if rule_counts != {"compliant": 0, "tasked": 0, "not-applicable": len(rule_rows), "blocked": 0}:
            raise TestQualityReviewError("Every rule must be not-applicable when the stage is not applicable.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    checklist_parser = commands.add_parser("checklist")
    checklist_parser.add_argument("--checklist", type=Path, required=True)
    checklist_parser.add_argument("--source", type=Path)
    checklist_parser.add_argument("--allow-drift", action="store_true")
    report_parser = commands.add_parser("report")
    for argument in ("report", "discovery", "tasks", "checklist", "tasks-script", "registry", "pipeline-script"):
        report_parser.add_argument(f"--{argument}", type=Path, required=True)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.command == "checklist":
            rules = validate_checklist(args.checklist, args.source, args.allow_drift)
            expected = checklist_hash(args.checklist.read_text(encoding="utf-8"))
            actual = tests_section_hash(args.source) if args.source else None
            print(json.dumps({
                "rules": len(rules), "expected_source_sha256": expected,
                "actual_source_sha256": actual, "drift": actual is not None and actual != expected,
            }, indent=2))
        else:
            validate_report(
                args.report, args.discovery, args.tasks, args.checklist, args.tasks_script,
                args.registry, args.pipeline_script,
            )
            print("Test-quality review artifacts are valid.")
        return 0
    except (OSError, TestQualityReviewError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
