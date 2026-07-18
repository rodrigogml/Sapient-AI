#!/usr/bin/env python3
"""Validate the Spring Boot rules checklist and review-stage artifacts."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any


STATIC_IDS = [f"JSR-{index:03d}" for index in range(1, 86)]
CHECK_RE = re.compile(r"^- \[ \] (JSR-\d{3}) \[(direct|conditional|defer)\] Verificar: (.+)$")
ROW_RE = re.compile(
    r"^\| (JSR-(?:\d{3}|DYN-\d{3})) \| "
    r"(compliant|fixed|tasked|not-applicable|blocked) \| (.*?) \| (.*?) \|$"
)


class SpringReviewError(RuntimeError):
    """Report an invalid Spring Boot review artifact."""


def parse_scalar(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw.strip().strip('"').strip("'")


def frontmatter(content: str) -> dict[str, Any]:
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        raise SpringReviewError("Document must start with YAML frontmatter.")
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration as exc:
        raise SpringReviewError("Frontmatter is not closed.") from exc
    data: dict[str, Any] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise SpringReviewError(f"Invalid frontmatter line: {line}")
        key, raw = line.split(":", 1)
        key = key.strip()
        if key in data:
            raise SpringReviewError(f"Duplicate frontmatter field: {key}")
        data[key] = parse_scalar(raw.strip())
    return data


def checklist_hash(content: str) -> str:
    match = re.search(r"^- \*\*SHA-256\*\*: `([0-9a-f]{64})`$", content, re.MULTILINE)
    if not match:
        raise SpringReviewError("Checklist source SHA-256 is missing.")
    return match.group(1)


def validate_checklist(checklist: Path, source: Path | None = None, allow_drift: bool = False) -> dict[str, str]:
    content = checklist.read_text(encoding="utf-8")
    rules = [match for line in content.splitlines() if (match := CHECK_RE.fullmatch(line))]
    ids = [match.group(1) for match in rules]
    if ids != STATIC_IDS:
        raise SpringReviewError(f"Checklist must contain sequential JSR-001..JSR-085; found {len(ids)} rules.")
    expected_hash = checklist_hash(content)
    if source is not None:
        actual_hash = hashlib.sha256(source.read_bytes()).hexdigest()
        if actual_hash != expected_hash and not allow_drift:
            raise SpringReviewError(f"Spring agent drift: expected {expected_hash}, found {actual_hash}.")
    return {match.group(1): match.group(2) for match in rules}


def load_tasks_module(script: Path):
    spec = importlib.util.spec_from_file_location("review_tasks_contract", script)
    if not spec or not spec.loader:
        raise SpringReviewError(f"Unable to load shared tasks validator: {script}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_report(
    report: Path,
    discovery: Path,
    tasks: Path,
    checklist: Path,
    tasks_script: Path,
    registry: Path | None = None,
) -> None:
    content = report.read_text(encoding="utf-8")
    if "{{" in content or "}}" in content:
        raise SpringReviewError("Report contains unresolved placeholders.")
    report_data = frontmatter(content)
    discovery_data = frontmatter(discovery.read_text(encoding="utf-8"))
    if registry is not None:
        try:
            registry_data = json.loads(registry.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise SpringReviewError("Pipeline registry is not valid JSON.") from exc
        if discovery_data.get("pipeline_schema_version") != registry_data.get("schema_version") or discovery_data.get("pipeline_version") != registry_data.get("pipeline_version"):
            raise SpringReviewError("Discovery pipeline version does not match the registry.")
    required = {
        "review_id", "review_branch", "status", "current_stage", "started_at", "completed_at",
        "baseline_commit", "reviewed_commit", "checklist_source_sha256", "routed_spring_agent_sha256",
        "rule_sources", "spring_project_roots", "reviewed_files", "compliant_count", "fixed_count",
        "tasked_count", "not_applicable_count", "blocked_count", "tasks_count",
    }
    missing = sorted(required - report_data.keys())
    if missing:
        raise SpringReviewError(f"Missing report fields: {', '.join(missing)}")
    review_id = str(report_data["review_id"])
    stage = "review-pipeline-3-rules-java-spring-boot"
    if report.parent.name != review_id or report.name != "rules-java-spring-boot.md":
        raise SpringReviewError("Report path must be reviews/<ID>/rules-java-spring-boot.md.")
    if report_data["review_branch"] != f"review-{review_id}":
        raise SpringReviewError("review_branch does not match review_id.")
    if report_data["current_stage"] != stage:
        raise SpringReviewError("current_stage is invalid.")
    if report_data["status"] not in {"completed", "not-applicable"}:
        raise SpringReviewError("status must be completed or not-applicable.")
    for field in ("review_id", "review_branch", "baseline_commit"):
        if report_data[field] != discovery_data.get(field):
            raise SpringReviewError(f"Report/discovery mismatch: {field}")
    if discovery_data.get("current_stage") != stage or discovery_data.get("stage_status") != "completed":
        raise SpringReviewError("Discovery checkpoint was not advanced to the Spring rules stage.")
    roots = report_data["spring_project_roots"]
    reviewed_files = report_data["reviewed_files"]
    if not isinstance(roots, list) or not all(isinstance(path, str) and path for path in roots):
        raise SpringReviewError("spring_project_roots must be a JSON list of paths.")
    if not isinstance(reviewed_files, list) or not all(isinstance(path, str) and path for path in reviewed_files):
        raise SpringReviewError("reviewed_files must be a JSON list of paths.")
    if report_data["status"] == "completed" and not roots:
        raise SpringReviewError("A completed Spring report requires at least one project root.")
    if report_data["status"] == "completed" and not reviewed_files:
        raise SpringReviewError("A completed Spring report requires reviewed files.")
    if report_data["status"] == "not-applicable" and roots:
        raise SpringReviewError("A not-applicable Spring report cannot contain project roots.")

    validate_checklist(checklist)
    embedded_hash = checklist_hash(checklist.read_text(encoding="utf-8"))
    if report_data["checklist_source_sha256"] != embedded_hash:
        raise SpringReviewError("checklist_source_sha256 does not match the embedded checklist.")
    if not re.fullmatch(r"[0-9a-f]{64}", str(report_data["routed_spring_agent_sha256"])):
        raise SpringReviewError("routed_spring_agent_sha256 must be a lowercase SHA-256.")
    rows = [match for line in content.splitlines() if (match := ROW_RE.fullmatch(line))]
    row_ids = [match.group(1) for match in rows]
    if len(row_ids) != len(set(row_ids)):
        raise SpringReviewError("Checklist report contains duplicate rule rows.")
    static_rows = [rule_id for rule_id in row_ids if not rule_id.startswith("JSR-DYN-")]
    if static_rows != STATIC_IDS:
        raise SpringReviewError("Report must contain exactly one ordered row for JSR-001..JSR-085.")
    dynamic_rows = [rule_id for rule_id in row_ids if rule_id.startswith("JSR-DYN-")]
    expected_dynamic = [f"JSR-DYN-{index:03d}" for index in range(1, len(dynamic_rows) + 1)]
    if dynamic_rows != expected_dynamic:
        raise SpringReviewError("Dynamic rule rows must use sequential JSR-DYN-NNN IDs.")

    counts = {status: 0 for status in ("compliant", "fixed", "tasked", "not-applicable", "blocked")}
    referenced_tasks: set[str] = set()
    for row in rows:
        counts[row.group(2)] += 1
        if row.group(2) == "tasked":
            ids = set(re.findall(r"\bRS-\d{3}\b", row.group(4)))
            if not ids:
                raise SpringReviewError(f"Tasked row {row.group(1)} does not reference an RS task.")
            referenced_tasks.update(ids)
    fields = {
        "compliant": "compliant_count", "fixed": "fixed_count", "tasked": "tasked_count",
        "not-applicable": "not_applicable_count", "blocked": "blocked_count",
    }
    for status, field in fields.items():
        if report_data[field] != counts[status]:
            raise SpringReviewError(f"{field} does not match checklist rows.")
    if report_data["status"] == "not-applicable" and counts != {
        "compliant": 0, "fixed": 0, "tasked": 0, "not-applicable": len(rows), "blocked": 0,
    }:
        raise SpringReviewError("Every rule must be not-applicable when the stage is not applicable.")

    tasks_module = load_tasks_module(tasks_script)
    task_state = tasks_module.validate_document(tasks)
    if task_state["review_id"] != review_id:
        raise SpringReviewError("tasks.md review_id does not match report.")
    blocks = tasks_module.stage_blocks(tasks.read_text(encoding="utf-8"))
    stage_keys = [block[0] for block in blocks]
    java_stage = "review-pipeline-2-rules-java-code"
    if java_stage not in stage_keys or stage not in stage_keys or stage_keys.index(java_stage) > stage_keys.index(stage):
        raise SpringReviewError("tasks.md must contain the earlier Java stage before the Spring stage.")
    if "RJ" not in task_state["prefixes"] or "RS" not in task_state["prefixes"]:
        raise SpringReviewError("tasks.md is missing RJ or RS contributions.")
    rs_tasks = {task_id for task_id in task_state["task_ids"] if task_id.startswith("RS-")}
    if report_data["tasks_count"] != len(rs_tasks):
        raise SpringReviewError("tasks_count does not match RS tasks.")
    if referenced_tasks != rs_tasks:
        raise SpringReviewError("Report tasked rows and RS tasks do not match.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    checklist_parser = commands.add_parser("checklist")
    checklist_parser.add_argument("--checklist", type=Path, required=True)
    checklist_parser.add_argument("--source", type=Path)
    checklist_parser.add_argument("--allow-drift", action="store_true")
    report_parser = commands.add_parser("report")
    report_parser.add_argument("--report", type=Path, required=True)
    report_parser.add_argument("--discovery", type=Path, required=True)
    report_parser.add_argument("--tasks", type=Path, required=True)
    report_parser.add_argument("--checklist", type=Path, required=True)
    report_parser.add_argument("--tasks-script", type=Path, required=True)
    report_parser.add_argument("--registry", type=Path, required=True)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.command == "checklist":
            result = validate_checklist(args.checklist, args.source, args.allow_drift)
            expected = checklist_hash(args.checklist.read_text(encoding="utf-8"))
            actual = hashlib.sha256(args.source.read_bytes()).hexdigest() if args.source else None
            print(json.dumps({
                "rules": len(result), "expected_source_sha256": expected,
                "actual_source_sha256": actual, "drift": actual is not None and actual != expected,
            }, indent=2))
        else:
            validate_report(args.report, args.discovery, args.tasks, args.checklist, args.tasks_script, args.registry)
            print("Spring Boot review artifacts are valid.")
        return 0
    except (OSError, SpringReviewError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
