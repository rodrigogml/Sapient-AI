#!/usr/bin/env python3
"""Validate behavioral-bug analysis artifacts."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any


STAGE_ID = "review-pipeline-8-analysis-behavior-bugs"
STATIC_IDS = [f"BAR-{index:03d}" for index in range(1, 25)]
CHECK_RE = re.compile(r"^- \[ \] (BAR-\d{3}) \[(analyze|conditional)\] Verificar: (.+)$")
ROW_RE = re.compile(
    r"^\| (BAR-(?:\d{3}|DYN-\d{3})) \| "
    r"(compliant|tasked|not-applicable|blocked) \| (.*?) \| (.*?) \|$"
)
CANDIDATE_RE = re.compile(
    r"^\| (BF-\d{3}) \| (.*?) \| (.*?) \| (.*?) \| "
    r"(low|medium|high|critical) \| (low|medium|high) \| "
    r"(confirmed|probable|dismissed|blocked) \| (.*?) \| (.*?) \|$"
)
TASK_RE = re.compile(r"\b([A-Z]{2,6}-\d{3})\b")


class BehaviorBugsReviewError(RuntimeError):
    """Report an invalid behavioral-bug analysis artifact."""


def parse_scalar(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw.strip().strip('"').strip("'")


def frontmatter(content: str) -> dict[str, Any]:
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        raise BehaviorBugsReviewError("Document must start with YAML frontmatter.")
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration as exc:
        raise BehaviorBugsReviewError("Frontmatter is not closed.") from exc
    data: dict[str, Any] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise BehaviorBugsReviewError(f"Invalid frontmatter line: {line}")
        key, raw = line.split(":", 1)
        key = key.strip()
        if key in data:
            raise BehaviorBugsReviewError(f"Duplicate frontmatter field: {key}")
        data[key] = parse_scalar(raw.strip())
    return data


def checklist_rules_hash(content: str) -> str:
    lines = [line for line in content.splitlines() if CHECK_RE.fullmatch(line)]
    return hashlib.sha256(("\n".join(lines) + "\n").encode("utf-8")).hexdigest()


def validate_checklist(checklist: Path) -> dict[str, str]:
    content = checklist.read_text(encoding="utf-8")
    rules = [match for line in content.splitlines() if (match := CHECK_RE.fullmatch(line))]
    ids = [match.group(1) for match in rules]
    if ids != STATIC_IDS:
        raise BehaviorBugsReviewError(
            f"Checklist must contain sequential BAR-001..BAR-024; found {len(ids)} rules."
        )
    if len({match.group(3) for match in rules}) != len(rules):
        raise BehaviorBugsReviewError("Checklist contains duplicate rule text.")
    return {match.group(1): match.group(2) for match in rules}


def load_module(script: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, script)
    if not spec or not spec.loader:
        raise BehaviorBugsReviewError(f"Unable to load shared validator: {script}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def string_list(data: dict[str, Any], field: str) -> list[str]:
    value = data[field]
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        raise BehaviorBugsReviewError(f"{field} must be a JSON list of non-empty values.")
    if len(value) != len(set(value)):
        raise BehaviorBugsReviewError(f"{field} contains duplicates.")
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
        raise BehaviorBugsReviewError("Report contains unresolved placeholders.")
    report_data = frontmatter(content)
    discovery_data = frontmatter(discovery.read_text(encoding="utf-8"))
    required = {
        "review_id", "review_branch", "status", "current_stage", "started_at", "completed_at",
        "baseline_commit", "reviewed_commit", "checklist_rules_sha256", "rule_sources", "project_roots",
        "scoped_files", "evidence_files", "reproduction_commands", "candidate_count", "confirmed_count",
        "probable_count", "dismissed_count", "blocked_candidate_count", "high_critical_count",
        "compliant_count", "fixed_count", "tasked_count", "not_applicable_count", "blocked_count",
        "tasks_count",
    }
    missing = sorted(required - report_data.keys())
    if missing:
        raise BehaviorBugsReviewError(f"Missing report fields: {', '.join(missing)}")

    pipeline_module = load_module(pipeline_script, "review_pipeline_registry")
    registry_data = pipeline_module.validate_registry(registry, registry.parent.parent)
    stage = pipeline_module.stage_by_id(registry_data, STAGE_ID)
    predecessor = pipeline_module.stage_by_id(registry_data, stage["predecessor"])
    review_id = str(report_data["review_id"])
    if report.parent.name != review_id or report.name != stage["report"]:
        raise BehaviorBugsReviewError(f"Report path must be reviews/<ID>/{stage['report']}.")
    if report_data["review_branch"] != f"review-{review_id}":
        raise BehaviorBugsReviewError("review_branch does not match review_id.")
    if report_data["current_stage"] != STAGE_ID:
        raise BehaviorBugsReviewError("current_stage is invalid.")
    if report_data["status"] not in {"completed", "not-applicable"}:
        raise BehaviorBugsReviewError("status must be completed or not-applicable.")
    for field in ("review_id", "review_branch", "baseline_commit"):
        if report_data[field] != discovery_data.get(field):
            raise BehaviorBugsReviewError(f"Report/discovery mismatch: {field}")
    if (
        discovery_data.get("pipeline_schema_version") != registry_data["schema_version"]
        or discovery_data.get("pipeline_version") != registry_data["pipeline_version"]
    ):
        raise BehaviorBugsReviewError("Discovery pipeline version does not match the registry.")
    if discovery_data.get("current_stage") != STAGE_ID or discovery_data.get("stage_status") != "completed":
        raise BehaviorBugsReviewError("Discovery checkpoint was not advanced to behavioral-bug analysis.")

    roots = string_list(report_data, "project_roots")
    scoped_files = string_list(report_data, "scoped_files")
    evidence_files = string_list(report_data, "evidence_files")
    reproduction_commands = string_list(report_data, "reproduction_commands")
    included = discovery_data.get("included_paths", [])
    if any(path not in included for path in scoped_files):
        raise BehaviorBugsReviewError("scoped_files contains paths outside discovery scope.")

    validate_checklist(checklist)
    actual_checklist_hash = checklist_rules_hash(checklist.read_text(encoding="utf-8"))
    if report_data["checklist_rules_sha256"] != actual_checklist_hash:
        raise BehaviorBugsReviewError("checklist_rules_sha256 does not match the ordered checklist rules.")

    rule_rows = [match for line in content.splitlines() if (match := ROW_RE.fullmatch(line))]
    row_ids = [match.group(1) for match in rule_rows]
    if len(row_ids) != len(set(row_ids)):
        raise BehaviorBugsReviewError("Checklist report contains duplicate rule rows.")
    static_rows = [rule_id for rule_id in row_ids if not rule_id.startswith("BAR-DYN-")]
    if static_rows != STATIC_IDS:
        raise BehaviorBugsReviewError("Report must contain exactly one ordered row for BAR-001..BAR-024.")
    dynamic_rows = [rule_id for rule_id in row_ids if rule_id.startswith("BAR-DYN-")]
    if dynamic_rows != [f"BAR-DYN-{index:03d}" for index in range(1, len(dynamic_rows) + 1)]:
        raise BehaviorBugsReviewError("Dynamic rule rows must use sequential BAR-DYN-NNN IDs.")

    candidate_rows = [match for line in content.splitlines() if (match := CANDIDATE_RE.fullmatch(line))]
    candidate_ids = [match.group(1) for match in candidate_rows]
    if candidate_ids != [f"BF-{index:03d}" for index in range(1, len(candidate_ids) + 1)]:
        raise BehaviorBugsReviewError("Candidate rows must use unique sequential BF-NNN IDs.")
    candidate_counts = {status: 0 for status in ("confirmed", "probable", "dismissed", "blocked")}
    high_critical_count = 0
    candidate_task_refs: set[str] = set()
    for row in candidate_rows:
        severity = row.group(5)
        status = row.group(7)
        candidate_counts[status] += 1
        if severity in {"high", "critical"}:
            high_critical_count += 1
        refs = set(TASK_RE.findall(row.group(9)))
        if status in {"confirmed", "probable", "blocked"} and not refs:
            raise BehaviorBugsReviewError(f"Active candidate {row.group(1)} must reference a task.")
        if status == "dismissed" and refs:
            raise BehaviorBugsReviewError(f"Dismissed candidate {row.group(1)} must not reference a task.")
        candidate_task_refs.update(refs)
    candidate_fields = {
        "confirmed": "confirmed_count", "probable": "probable_count",
        "dismissed": "dismissed_count", "blocked": "blocked_candidate_count",
    }
    if report_data["candidate_count"] != len(candidate_rows):
        raise BehaviorBugsReviewError("candidate_count does not match candidate rows.")
    for status, field in candidate_fields.items():
        if report_data[field] != candidate_counts[status]:
            raise BehaviorBugsReviewError(f"{field} does not match candidate rows.")
    if report_data["high_critical_count"] != high_critical_count:
        raise BehaviorBugsReviewError("high_critical_count does not match candidate severity.")

    rule_counts = {status: 0 for status in ("compliant", "tasked", "not-applicable", "blocked")}
    rule_task_refs: set[str] = set()
    task_prefix = stage["task_prefix"]
    for row in rule_rows:
        status = row.group(2)
        rule_counts[status] += 1
        if status in {"tasked", "blocked"}:
            refs = set(re.findall(rf"\b{re.escape(task_prefix)}-\d{{3}}\b", row.group(4)))
            if not refs:
                raise BehaviorBugsReviewError(
                    f"{status.title()} row {row.group(1)} must reference a {task_prefix} task."
                )
            rule_task_refs.update(refs)
    count_fields = {
        "compliant": "compliant_count", "tasked": "tasked_count",
        "not-applicable": "not_applicable_count", "blocked": "blocked_count",
    }
    if report_data["fixed_count"] != 0:
        raise BehaviorBugsReviewError("fixed_count must be zero; this stage is read-only.")
    for status, field in count_fields.items():
        if report_data[field] != rule_counts[status]:
            raise BehaviorBugsReviewError(f"{field} does not match checklist rows.")

    tasks_module = load_module(tasks_script, "review_tasks_contract")
    task_state = tasks_module.validate_document(tasks)
    if task_state["review_id"] != review_id:
        raise BehaviorBugsReviewError("tasks.md review_id does not match report.")
    blocks = tasks_module.stage_blocks(tasks.read_text(encoding="utf-8"))
    stage_keys = [block[0] for block in blocks]
    if (
        predecessor["id"] not in stage_keys
        or STAGE_ID not in stage_keys
        or stage_keys.index(predecessor["id"]) > stage_keys.index(STAGE_ID)
    ):
        raise BehaviorBugsReviewError("tasks.md must contain the predecessor before this stage.")
    required_prefixes = {task_prefix}
    if predecessor["contributes_tasks"]:
        required_prefixes.add(predecessor["task_prefix"])
    if not required_prefixes.issubset(task_state["prefixes"]):
        raise BehaviorBugsReviewError("tasks.md is missing predecessor or behavioral-bug prefixes.")

    all_task_ids = set(task_state["task_ids"])
    unknown_refs = candidate_task_refs - all_task_ids
    if unknown_refs:
        raise BehaviorBugsReviewError(f"Candidate matrix references unknown tasks: {sorted(unknown_refs)}")
    bug_tasks = {task_id for task_id in all_task_ids if task_id.startswith(f"{task_prefix}-")}
    own_refs = rule_task_refs | {
        task_id for task_id in candidate_task_refs if task_id.startswith(f"{task_prefix}-")
    }
    if report_data["tasks_count"] != len(bug_tasks):
        raise BehaviorBugsReviewError("tasks_count does not match behavioral-bug tasks.")
    if own_refs != bug_tasks:
        raise BehaviorBugsReviewError("Report task references and behavioral-bug tasks do not match.")

    if report_data["status"] == "completed" and (not roots or not scoped_files):
        raise BehaviorBugsReviewError("A completed report requires project roots and scoped files.")
    if report_data["status"] == "not-applicable":
        if roots or scoped_files or evidence_files or reproduction_commands or candidate_rows or bug_tasks:
            raise BehaviorBugsReviewError(
                "A not-applicable report cannot contain scope, candidates, reproduction, or tasks."
            )
        if rule_counts != {"compliant": 0, "tasked": 0, "not-applicable": len(rule_rows), "blocked": 0}:
            raise BehaviorBugsReviewError(
                "Every rule must be not-applicable when the stage is not applicable."
            )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    checklist_parser = commands.add_parser("checklist")
    checklist_parser.add_argument("--checklist", type=Path, required=True)
    report_parser = commands.add_parser("report")
    for argument in ("report", "discovery", "tasks", "checklist", "tasks-script", "registry", "pipeline-script"):
        report_parser.add_argument(f"--{argument}", type=Path, required=True)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.command == "checklist":
            rules = validate_checklist(args.checklist)
            digest = checklist_rules_hash(args.checklist.read_text(encoding="utf-8"))
            print(json.dumps({"rules": len(rules), "rules_sha256": digest}, indent=2))
        else:
            validate_report(
                args.report, args.discovery, args.tasks, args.checklist, args.tasks_script,
                args.registry, args.pipeline_script,
            )
            print("Behavioral-bug analysis artifacts are valid.")
        return 0
    except (OSError, BehaviorBugsReviewError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
