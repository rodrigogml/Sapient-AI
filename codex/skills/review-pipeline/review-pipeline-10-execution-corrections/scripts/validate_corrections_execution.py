#!/usr/bin/env python3
"""Validate final review-correction execution artifacts."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


STAGE_ID = "review-pipeline-10-execution-corrections"
ADJUDICATION_STAGE = "review-pipeline-9-planning-findings-adjudication"
STATIC_IDS = [f"EXR-{index:03d}" for index in range(1, 19)]
POLICY_RE = re.compile(r"^- \[ \] (EXR-\d{3}) \[(analyze|conditional)\] Verify: (.+)$")
POLICY_ROW_RE = re.compile(
    r"^\| (EXR-(?:\d{3}|DYN-\d{3})) \| (satisfied|not-applicable|blocked) \| (.*?) \| (.*?) \|$"
)
ADJUDICATION_TASK_RE = re.compile(
    r"^\| ([A-Z]{2,6}-\d{3}) \| (low|medium|high|critical) \| "
    r"(autonomous-candidate|user-review-candidate) \| "
    r"(autonomous|user-review|superseded|rejected|blocked) \| (.*?) \| "
    r"(not-required|pending-user|blocked) \| (.*?) \|$"
)
RESULT_RE = re.compile(
    r"^\| ([A-Z]{2,6}-\d{3}) \| "
    r"(autonomous|user-review|superseded|rejected|blocked) \| "
    r"(completed|superseded|rejected|blocked|needs-user-review|accepted|in-progress) \| "
    r"(.*?) \| (.*?) \| (.*?) \| (.*?) \|$"
)
DECISION_RE = re.compile(
    r"^\| (UD-\d{3}) \| ([A-Z]{2,6}-\d{3}) \| (accepted|rejected|deferred) \| (.*?) \|$"
)
WAVE_RE = re.compile(
    r"^\| (EW-\d{3}) \| (.*?) \| (completed|blocked) \| (.*?) \| (.*?) \| (.*?) \|$"
)
TASK_REF_RE = re.compile(r"\b([A-Z]{2,6}-\d{3})\b")
EVENT_REF_RE = re.compile(r"\b(EVT-\d{3})\b")


class CorrectionsExecutionError(RuntimeError):
    """Report invalid correction-execution artifacts."""


def parse_scalar(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw.strip().strip('"').strip("'")


def frontmatter(content: str) -> dict[str, Any]:
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        raise CorrectionsExecutionError("Document must start with YAML frontmatter.")
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration as exc:
        raise CorrectionsExecutionError("Frontmatter is not closed.") from exc
    data: dict[str, Any] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise CorrectionsExecutionError(f"Invalid frontmatter line: {line}")
        key, raw = line.split(":", 1)
        key = key.strip()
        if key in data:
            raise CorrectionsExecutionError(f"Duplicate frontmatter field: {key}")
        data[key] = parse_scalar(raw.strip())
    return data


def load_module(script: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, script)
    if not spec or not spec.loader:
        raise CorrectionsExecutionError(f"Unable to load shared validator: {script}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def string_list(data: dict[str, Any], field: str) -> list[str]:
    value = data[field]
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        raise CorrectionsExecutionError(f"{field} must be a JSON list of non-empty strings.")
    if len(value) != len(set(value)):
        raise CorrectionsExecutionError(f"{field} contains duplicates.")
    return value


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def policy_rules_hash(content: str) -> str:
    lines = [line for line in content.splitlines() if POLICY_RE.fullmatch(line)]
    return sha256_bytes(("\n".join(lines) + "\n").encode("utf-8"))


def validate_policy(policy: Path) -> dict[str, str]:
    rules = [
        match for line in policy.read_text(encoding="utf-8").splitlines()
        if (match := POLICY_RE.fullmatch(line))
    ]
    if [match.group(1) for match in rules] != STATIC_IDS:
        raise CorrectionsExecutionError(
            f"Policy must contain sequential EXR-001..EXR-018; found {len(rules)} rules."
        )
    if len({match.group(3) for match in rules}) != len(rules):
        raise CorrectionsExecutionError("Policy contains duplicate rule text.")
    return {match.group(1): match.group(2) for match in rules}


def task_contributions_hash(content: str, tasks_module: Any) -> str:
    payload = [
        {"stage": stage, "prefix": prefix, "body": tasks_module.normalized_body(body), "checksum": checksum}
        for stage, prefix, body, checksum in tasks_module.stage_blocks(content)
    ]
    encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return sha256_bytes(encoded)


def extract_tasks(content: str, tasks_module: Any) -> dict[str, dict[str, str]]:
    result: dict[str, dict[str, str]] = {}
    heading_re = re.compile(r"(?m)^### ([A-Z]{2,6}-\d{3}) — (.+)$")
    for _, _, body, _ in tasks_module.stage_blocks(content):
        headings = list(heading_re.finditer(body))
        for index, heading in enumerate(headings):
            end = headings[index + 1].start() if index + 1 < len(headings) else len(body)
            result[heading.group(1)] = tasks_module.parse_task_fields(body[heading.end():end])
    return result


def split_csv(value: str) -> list[str]:
    if value.strip() == "none":
        return []
    return [item.strip().strip("`") for item in value.split(",") if item.strip()]


def run_git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args], cwd=repo, text=True, encoding="utf-8", errors="replace",
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
    )
    if result.returncode:
        raise CorrectionsExecutionError(f"Git command failed: git {' '.join(args)}: {result.stderr.strip()}")
    return result.stdout.strip()


def git_changed_files(repo: Path, base: str, review_id: str) -> list[str]:
    run_git(repo, "cat-file", "-e", f"{base}^{{commit}}")
    tracked = run_git(repo, "diff", "--name-only", base, "--").splitlines()
    untracked = run_git(repo, "ls-files", "--others", "--exclude-standard").splitlines()
    review_prefix = f"reviews/{review_id}/"
    return sorted({path.replace("\\", "/") for path in tracked + untracked if path and not path.startswith(review_prefix)})


def validate_report(
    report: Path,
    discovery: Path,
    tasks: Path,
    adjudication: Path,
    policy: Path,
    tasks_script: Path,
    registry: Path,
    pipeline_script: Path,
    repo: Path | None = None,
) -> None:
    content = report.read_text(encoding="utf-8")
    if "{{" in content or "}}" in content:
        raise CorrectionsExecutionError("Report contains unresolved placeholders.")
    data = frontmatter(content)
    discovery_data = frontmatter(discovery.read_text(encoding="utf-8"))
    adjudication_content = adjudication.read_text(encoding="utf-8")
    adjudication_data = frontmatter(adjudication_content)
    required = {
        "review_id", "review_branch", "status", "current_stage", "started_at", "completed_at",
        "baseline_commit", "execution_base_commit", "adjudication_report_sha256",
        "task_contributions_sha256", "execution_policy_sha256", "task_count", "completed_count",
        "superseded_count", "rejected_count", "blocked_count", "needs_user_review_count",
        "accepted_count", "in_progress_count", "fixed_count", "user_decision_count",
        "execution_wave_count", "changed_files", "validation_commands", "satisfied_policy_count",
        "not_applicable_policy_count", "blocked_policy_count",
    }
    missing = sorted(required - data.keys())
    if missing:
        raise CorrectionsExecutionError(f"Missing report fields: {', '.join(missing)}")

    pipeline_module = load_module(pipeline_script, "review_pipeline_execution")
    registry_data = pipeline_module.validate_registry(registry, registry.parent.parent)
    stage = pipeline_module.stage_by_id(registry_data, STAGE_ID)
    review_id = str(data["review_id"])
    if report.parent.name != review_id or report.name != stage["report"]:
        raise CorrectionsExecutionError(f"Report path must be reviews/<ID>/{stage['report']}.")
    if data["review_branch"] != f"review-{review_id}" or data["current_stage"] != STAGE_ID:
        raise CorrectionsExecutionError("review_branch/current_stage does not match the review.")
    if data["status"] not in {"completed", "blocked"}:
        raise CorrectionsExecutionError("Execution status must be completed or blocked.")
    for field in ("review_id", "review_branch", "baseline_commit"):
        if data[field] != discovery_data.get(field):
            raise CorrectionsExecutionError(f"Report/discovery mismatch: {field}")
    if (
        discovery_data.get("pipeline_schema_version") != registry_data["schema_version"]
        or discovery_data.get("pipeline_version") != registry_data["pipeline_version"]
    ):
        raise CorrectionsExecutionError("Discovery pipeline version does not match the registry.")
    if discovery_data.get("current_stage") != STAGE_ID or discovery_data.get("stage_status") != data["status"]:
        raise CorrectionsExecutionError("Discovery execution checkpoint does not match report status.")
    expected_discovery_status = "completed" if data["status"] == "completed" else "active"
    if discovery_data.get("status") != expected_discovery_status:
        raise CorrectionsExecutionError("Discovery lifecycle status does not match execution status.")

    if (
        adjudication_data.get("review_id") != review_id
        or adjudication_data.get("review_branch") != data["review_branch"]
        or adjudication_data.get("baseline_commit") != data["baseline_commit"]
        or adjudication_data.get("current_stage") != ADJUDICATION_STAGE
        or adjudication_data.get("status") != "completed"
    ):
        raise CorrectionsExecutionError("Adjudication identity/checkpoint is invalid.")
    adjudication_hash = sha256_bytes(adjudication.read_bytes())
    if data["adjudication_report_sha256"] != adjudication_hash:
        raise CorrectionsExecutionError("adjudication_report_sha256 does not match stage 9 report.")

    validate_policy(policy)
    if data["execution_policy_sha256"] != policy_rules_hash(policy.read_text(encoding="utf-8")):
        raise CorrectionsExecutionError("execution_policy_sha256 does not match ordered policy rules.")

    tasks_content = tasks.read_text(encoding="utf-8")
    tasks_module = load_module(tasks_script, "review_tasks_execution")
    task_state = tasks_module.validate_document(tasks)
    if task_state["review_id"] != review_id:
        raise CorrectionsExecutionError("tasks.md review_id does not match report.")
    prior_stages = [item for item in registry_data["stages"] if item["order"] < stage["order"]]
    expected_task_stages = [item["id"] for item in prior_stages if item["contributes_tasks"]]
    actual_task_stages = [block[0] for block in tasks_module.stage_blocks(tasks_content)]
    if actual_task_stages != expected_task_stages:
        raise CorrectionsExecutionError("tasks.md contributions must cover prior task stages in registry order.")
    contributions_hash = task_contributions_hash(tasks_content, tasks_module)
    if (
        data["task_contributions_sha256"] != contributions_hash
        or adjudication_data.get("task_contributions_sha256") != contributions_hash
    ):
        raise CorrectionsExecutionError("Immutable task contributions differ from adjudication.")

    adjudication_rows = [
        match for line in adjudication_content.splitlines()
        if (match := ADJUDICATION_TASK_RE.fullmatch(line))
    ]
    task_ids = [row.group(1) for row in adjudication_rows]
    routes = {row.group(1): row.group(4) for row in adjudication_rows}
    if task_ids != list(extract_tasks(tasks_content, tasks_module)):
        raise CorrectionsExecutionError("Adjudication task order does not match immutable tasks.")
    task_fields = extract_tasks(tasks_content, tasks_module)
    statuses = task_state["task_statuses"]
    if set(statuses) != set(task_ids):
        raise CorrectionsExecutionError("Every task must have a final executor-ledger status.")
    if any(status in {"accepted", "in-progress"} for status in statuses.values()):
        raise CorrectionsExecutionError("Checkpoint cannot retain accepted or in-progress tasks.")

    events_by_task: dict[str, list[dict[str, str]]] = {task_id: [] for task_id in task_ids}
    for event in task_state["events"]:
        events_by_task[event["task"]].append(event)
    for task_id in task_ids:
        route = routes[task_id]
        status = statuses[task_id]
        allowed = {
            "autonomous": {"completed", "blocked"},
            "user-review": {"completed", "rejected", "blocked", "needs-user-review"},
            "superseded": {"superseded"},
            "rejected": {"rejected"},
            "blocked": {"completed", "rejected", "blocked", "needs-user-review"},
        }[route]
        if status not in allowed:
            raise CorrectionsExecutionError(f"Task {task_id} status {status} is incompatible with route {route}.")
        task_events = events_by_task[task_id]
        event_statuses = [event["status"] for event in task_events]
        if status == "completed" and not all(value in event_statuses for value in ("accepted", "in-progress", "completed")):
            raise CorrectionsExecutionError(f"Completed task {task_id} lacks the full lifecycle.")
        sensitive = route == "user-review" or task_fields[task_id]["Risk"] in {"high", "critical"}
        if sensitive and status in {"completed", "rejected", "blocked"} and not any(
            event["Actor"] == "user" for event in task_events
        ):
            raise CorrectionsExecutionError(f"Sensitive task {task_id} lacks an explicit user event.")

    result_rows = [match for line in content.splitlines() if (match := RESULT_RE.fullmatch(line))]
    if [row.group(1) for row in result_rows] != task_ids:
        raise CorrectionsExecutionError("Task results must cover every task once in adjudication order.")
    row_changed_files: set[str] = set()
    for row in result_rows:
        task_id, route, status = row.group(1), row.group(2), row.group(3)
        if route != routes[task_id] or status != statuses[task_id]:
            raise CorrectionsExecutionError(f"Task result drift for {task_id}.")
        expected_events = [event["id"] for event in events_by_task[task_id]]
        if EVENT_REF_RE.findall(row.group(4)) != expected_events:
            raise CorrectionsExecutionError(f"Task result event references do not match {task_id} ledger.")
        changed = split_csv(row.group(5))
        if status != "completed" and changed:
            raise CorrectionsExecutionError(f"Non-completed task {task_id} cannot claim changed files.")
        row_changed_files.update(changed)
        if not row.group(6).strip() or not row.group(7).strip():
            raise CorrectionsExecutionError(f"Task result {task_id} requires validation and evidence.")

    status_counts = {
        status: sum(1 for value in statuses.values() if value == status)
        for status in ("completed", "superseded", "rejected", "blocked", "needs-user-review", "accepted", "in-progress")
    }
    count_fields = {
        "completed": "completed_count", "superseded": "superseded_count", "rejected": "rejected_count",
        "blocked": "blocked_count", "needs-user-review": "needs_user_review_count",
        "accepted": "accepted_count", "in-progress": "in_progress_count",
    }
    if data["task_count"] != len(task_ids):
        raise CorrectionsExecutionError("task_count does not match immutable tasks.")
    for status, field in count_fields.items():
        if data[field] != status_counts[status]:
            raise CorrectionsExecutionError(f"{field} does not match latest ledger status.")
    if data["fixed_count"] != status_counts["completed"]:
        raise CorrectionsExecutionError("fixed_count must equal completed_count.")

    decision_rows = [match for line in content.splitlines() if (match := DECISION_RE.fullmatch(line))]
    decision_ids = [row.group(1) for row in decision_rows]
    if decision_ids != [f"UD-{index:03d}" for index in range(1, len(decision_ids) + 1)]:
        raise CorrectionsExecutionError("User decisions must use unique sequential UD-NNN IDs.")
    user_review_tasks = [task_id for task_id in task_ids if routes[task_id] == "user-review"]
    if [row.group(2) for row in decision_rows] != user_review_tasks:
        raise CorrectionsExecutionError("User decisions must cover every user-review task in task order.")
    for row in decision_rows:
        task_id, outcome = row.group(2), row.group(3)
        user_events = [event for event in events_by_task[task_id] if event["Actor"] == "user"]
        expected_status = {"accepted": "accepted", "rejected": "rejected", "deferred": "blocked"}[outcome]
        if not user_events or user_events[0]["status"] != expected_status or not row.group(4).strip():
            raise CorrectionsExecutionError(f"User decision {row.group(1)} does not match ledger evidence.")
    if data["user_decision_count"] != len(decision_rows):
        raise CorrectionsExecutionError("user_decision_count does not match decision rows.")

    wave_rows = [match for line in content.splitlines() if (match := WAVE_RE.fullmatch(line))]
    wave_ids = [row.group(1) for row in wave_rows]
    if wave_ids != [f"EW-{index:03d}" for index in range(1, len(wave_ids) + 1)]:
        raise CorrectionsExecutionError("Execution waves must use unique sequential EW-NNN IDs.")
    wave_tasks: set[str] = set()
    for row in wave_rows:
        refs = TASK_REF_RE.findall(row.group(2))
        if not refs or len(refs) != len(set(refs)) or any(task_id not in statuses for task_id in refs):
            raise CorrectionsExecutionError(f"Wave {row.group(1)} contains invalid tasks.")
        if any(task_id in wave_tasks for task_id in refs):
            raise CorrectionsExecutionError(f"Wave {row.group(1)} repeats an executed task.")
        event_waves = {
            event["Wave"] for task_id in refs for event in events_by_task[task_id]
            if event["status"] in {"in-progress", "completed", "blocked"} and event["Wave"] != "none"
        }
        if event_waves != {row.group(1)}:
            raise CorrectionsExecutionError(f"Wave {row.group(1)} does not match ledger wave events.")
        expected_wave_status = "completed" if all(statuses[task_id] == "completed" for task_id in refs) else "blocked"
        if row.group(3) != expected_wave_status or not row.group(5).strip() or not row.group(6).strip():
            raise CorrectionsExecutionError(f"Wave {row.group(1)} status/evidence is invalid.")
        wave_tasks.update(refs)
    executed_tasks = {
        task_id for task_id, events in events_by_task.items()
        if any(event["status"] == "in-progress" for event in events)
    }
    if wave_tasks != executed_tasks:
        raise CorrectionsExecutionError("Execution waves must cover every started task exactly once.")
    if data["execution_wave_count"] != len(wave_rows):
        raise CorrectionsExecutionError("execution_wave_count does not match wave rows.")

    policy_rows = [match for line in content.splitlines() if (match := POLICY_ROW_RE.fullmatch(line))]
    policy_ids = [row.group(1) for row in policy_rows]
    if len(policy_ids) != len(set(policy_ids)):
        raise CorrectionsExecutionError("Execution policy contains duplicate rows.")
    static_rows = [rule_id for rule_id in policy_ids if not rule_id.startswith("EXR-DYN-")]
    if static_rows != STATIC_IDS:
        raise CorrectionsExecutionError("Execution policy must contain ordered EXR-001..EXR-018 rows.")
    dynamic_rows = [rule_id for rule_id in policy_ids if rule_id.startswith("EXR-DYN-")]
    if dynamic_rows != [f"EXR-DYN-{index:03d}" for index in range(1, len(dynamic_rows) + 1)]:
        raise CorrectionsExecutionError("Dynamic execution rows must use sequential EXR-DYN-NNN IDs.")
    policy_counts = {status: 0 for status in ("satisfied", "not-applicable", "blocked")}
    for row in policy_rows:
        policy_counts[row.group(2)] += 1
        if row.group(2) == "blocked" and row.group(4).strip() == "none":
            raise CorrectionsExecutionError(f"Blocked policy {row.group(1)} requires an action/blocker.")
    for status, field in {
        "satisfied": "satisfied_policy_count", "not-applicable": "not_applicable_policy_count",
        "blocked": "blocked_policy_count",
    }.items():
        if data[field] != policy_counts[status]:
            raise CorrectionsExecutionError(f"{field} does not match policy rows.")

    changed_files = string_list(data, "changed_files")
    if changed_files != sorted(changed_files) or set(changed_files) != row_changed_files:
        raise CorrectionsExecutionError("changed_files must be sorted and match completed task result rows.")
    string_list(data, "validation_commands")
    unresolved = status_counts["blocked"] + status_counts["needs-user-review"]
    terminal = status_counts["completed"] + status_counts["superseded"] + status_counts["rejected"]
    if data["status"] == "completed":
        if terminal != len(task_ids) or unresolved or policy_counts["blocked"]:
            raise CorrectionsExecutionError("Completed execution requires every task terminal and no blocked policy.")
    elif not unresolved or not policy_counts["blocked"]:
        raise CorrectionsExecutionError("Blocked execution requires unresolved tasks and a blocked policy row.")

    if repo is not None:
        repo = repo.resolve()
        current_branch = run_git(repo, "branch", "--show-current")
        if current_branch != data["review_branch"]:
            raise CorrectionsExecutionError("Git branch does not match review_branch.")
        base = str(data["execution_base_commit"])
        base_blob = run_git(repo, "rev-parse", f"{base}:reviews/{review_id}/{adjudication.name}")
        adjudication_path = f"reviews/{review_id}/{adjudication.name}"
        current_blob = run_git(repo, "hash-object", f"--path={adjudication_path}", str(adjudication.resolve()))
        if base_blob != current_blob:
            raise CorrectionsExecutionError("execution_base_commit does not contain the adjudication report.")
        if git_changed_files(repo, base, review_id) != changed_files:
            raise CorrectionsExecutionError("Git project diff does not match changed_files.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    policy_parser = commands.add_parser("policy")
    policy_parser.add_argument("--policy", type=Path, required=True)
    report_parser = commands.add_parser("report")
    for argument in (
        "report", "discovery", "tasks", "adjudication", "policy", "tasks-script",
        "registry", "pipeline-script", "repo",
    ):
        report_parser.add_argument(f"--{argument}", type=Path, required=True)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.command == "policy":
            rules = validate_policy(args.policy)
            digest = policy_rules_hash(args.policy.read_text(encoding="utf-8"))
            print(json.dumps({"rules": len(rules), "rules_sha256": digest}, indent=2))
        else:
            validate_report(
                args.report, args.discovery, args.tasks, args.adjudication, args.policy,
                args.tasks_script, args.registry, args.pipeline_script, args.repo,
            )
            print("Correction-execution artifacts are valid.")
        return 0
    except (OSError, CorrectionsExecutionError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
