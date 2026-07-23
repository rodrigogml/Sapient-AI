#!/usr/bin/env python3
"""Validate findings-adjudication policy and review artifacts."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any


STAGE_ID = "review-pipeline-9-planning-findings-adjudication"
STATIC_IDS = [f"APR-{index:03d}" for index in range(1, 16)]
POLICY_RE = re.compile(r"^- \[ \] (APR-\d{3}) \[(analyze|conditional)\] Verify: (.+)$")
POLICY_ROW_RE = re.compile(
    r"^\| (APR-(?:\d{3}|DYN-\d{3})) \| (satisfied|user-review|blocked) \| (.*?) \| (.*?) \|$"
)
TASK_ROW_RE = re.compile(
    r"^\| ([A-Z]{2,6}-\d{3}) \| (low|medium|high|critical) \| "
    r"(autonomous-candidate|user-review-candidate) \| "
    r"(autonomous|user-review|superseded|rejected|blocked) \| (.*?) \| "
    r"(not-required|pending-user|blocked) \| (.*?) \|$"
)
RELATIONSHIP_RE = re.compile(
    r"^\| (REL-\d{3}) \| (duplicate|conflict|dependency|coupled) \| (.*?) \| (.*?) \|$"
)
QUESTION_RE = re.compile(r"^\| (Q-\d{3}) \| ([A-Z]{2,6}-\d{3}) \| (.*?) \| defer \|$")
WAVE_RE = re.compile(r"^\| (W-\d{3}) \| (.*?) \| (.*?) \| (.*?) \|$")
TASK_REF_RE = re.compile(r"\b([A-Z]{2,6}-\d{3})\b")
WAVE_REF_RE = re.compile(r"\b(W-\d{3})\b")


class FindingsAdjudicationError(RuntimeError):
    """Report an invalid findings-adjudication artifact."""


def parse_scalar(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw.strip().strip('"').strip("'")


def frontmatter(content: str) -> dict[str, Any]:
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        raise FindingsAdjudicationError("Document must start with YAML frontmatter.")
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration as exc:
        raise FindingsAdjudicationError("Frontmatter is not closed.") from exc
    data: dict[str, Any] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise FindingsAdjudicationError(f"Invalid frontmatter line: {line}")
        key, raw = line.split(":", 1)
        key = key.strip()
        if key in data:
            raise FindingsAdjudicationError(f"Duplicate frontmatter field: {key}")
        data[key] = parse_scalar(raw.strip())
    return data


def load_module(script: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, script)
    if not spec or not spec.loader:
        raise FindingsAdjudicationError(f"Unable to load shared validator: {script}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def string_list(data: dict[str, Any], field: str) -> list[str]:
    value = data[field]
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        raise FindingsAdjudicationError(f"{field} must be a JSON list of non-empty strings.")
    if len(value) != len(set(value)):
        raise FindingsAdjudicationError(f"{field} contains duplicates.")
    return value


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def policy_rules_hash(content: str) -> str:
    lines = [line for line in content.splitlines() if POLICY_RE.fullmatch(line)]
    return sha256_bytes(("\n".join(lines) + "\n").encode("utf-8"))


def validate_policy(policy: Path) -> dict[str, str]:
    content = policy.read_text(encoding="utf-8")
    rules = [match for line in content.splitlines() if (match := POLICY_RE.fullmatch(line))]
    ids = [match.group(1) for match in rules]
    if ids != STATIC_IDS:
        raise FindingsAdjudicationError(
            f"Policy must contain sequential APR-001..APR-015; found {len(ids)} rules."
        )
    if len({match.group(3) for match in rules}) != len(rules):
        raise FindingsAdjudicationError("Policy contains duplicate rule text.")
    return {match.group(1): match.group(2) for match in rules}


def task_contributions_hash(content: str, tasks_module: Any) -> str:
    payload = [
        {"stage": stage, "prefix": prefix, "body": tasks_module.normalized_body(body), "checksum": checksum}
        for stage, prefix, body, checksum in tasks_module.stage_blocks(content)
    ]
    encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return sha256_bytes(encoded)


def extract_tasks(content: str, tasks_module: Any) -> list[dict[str, Any]]:
    tasks: list[dict[str, Any]] = []
    heading_re = re.compile(r"(?m)^### ([A-Z]{2,6}-\d{3}) — (.+)$")
    for stage, prefix, body, _ in tasks_module.stage_blocks(content):
        headings = list(heading_re.finditer(body))
        for index, heading in enumerate(headings):
            end = headings[index + 1].start() if index + 1 < len(headings) else len(body)
            fields = tasks_module.parse_task_fields(body[heading.end():end])
            tasks.append({
                "id": heading.group(1), "stage": stage, "prefix": prefix,
                "title": heading.group(2), "fields": fields,
            })
    return tasks


def dependency_state(tasks: list[dict[str, Any]]) -> tuple[dict[str, set[str]], set[str]]:
    known = {task["id"] for task in tasks}
    graph: dict[str, set[str]] = {}
    issues: set[str] = set()
    for task in tasks:
        task_id = task["id"]
        raw = task["fields"]["Dependencies"]
        refs = set(TASK_REF_RE.findall(raw))
        graph[task_id] = refs & known
        if raw.strip().lower() != "none" and not refs:
            issues.add(task_id)
        if task_id in refs or refs - known:
            issues.add(task_id)

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(task_id: str, trail: list[str]) -> None:
        if task_id in visiting:
            start = trail.index(task_id)
            issues.update(trail[start:])
            return
        if task_id in visited:
            return
        visiting.add(task_id)
        for dependency in graph[task_id]:
            visit(dependency, trail + [dependency])
        visiting.remove(task_id)
        visited.add(task_id)

    for task_id in graph:
        visit(task_id, [task_id])
    return graph, issues


def validate_report(
    report: Path,
    discovery: Path,
    tasks: Path,
    policy: Path,
    tasks_script: Path,
    registry: Path,
    pipeline_script: Path,
) -> None:
    content = report.read_text(encoding="utf-8")
    if "{{" in content or "}}" in content:
        raise FindingsAdjudicationError("Report contains unresolved placeholders.")
    report_data = frontmatter(content)
    discovery_data = frontmatter(discovery.read_text(encoding="utf-8"))
    required = {
        "review_id", "review_branch", "status", "current_stage", "started_at", "completed_at",
        "baseline_commit", "reviewed_commit", "policy_rules_sha256", "reviewed_reports",
        "source_report_hashes", "tasks_file_sha256", "task_contributions_sha256", "task_count",
        "autonomous_count", "user_review_count", "superseded_count", "rejected_count",
        "blocked_count", "relationship_count", "execution_wave_count", "question_count",
        "satisfied_policy_count", "user_review_policy_count", "blocked_policy_count", "fixed_count",
    }
    missing = sorted(required - report_data.keys())
    if missing:
        raise FindingsAdjudicationError(f"Missing report fields: {', '.join(missing)}")

    pipeline_module = load_module(pipeline_script, "review_pipeline_adjudication")
    registry_data = pipeline_module.validate_registry(registry, registry.parent.parent)
    stage = pipeline_module.stage_by_id(registry_data, STAGE_ID)
    predecessor = pipeline_module.stage_by_id(registry_data, stage["predecessor"])
    review_id = str(report_data["review_id"])
    if report.parent.name != review_id or report.name != stage["report"]:
        raise FindingsAdjudicationError(f"Report path must be reviews/<ID>/{stage['report']}.")
    if report_data["review_branch"] != f"review-{review_id}":
        raise FindingsAdjudicationError("review_branch does not match review_id.")
    if report_data["status"] != "completed" or report_data["current_stage"] != STAGE_ID:
        raise FindingsAdjudicationError("status/current_stage must identify a completed adjudication.")
    for field in ("review_id", "review_branch", "baseline_commit"):
        if report_data[field] != discovery_data.get(field):
            raise FindingsAdjudicationError(f"Report/discovery mismatch: {field}")
    if (
        discovery_data.get("pipeline_schema_version") != registry_data["schema_version"]
        or discovery_data.get("pipeline_version") != registry_data["pipeline_version"]
    ):
        raise FindingsAdjudicationError("Discovery pipeline version does not match the registry.")
    if discovery_data.get("current_stage") != STAGE_ID or discovery_data.get("stage_status") != "completed":
        raise FindingsAdjudicationError("Discovery checkpoint was not advanced to findings adjudication.")

    prior_stages = [item for item in registry_data["stages"] if item["order"] < stage["order"]]
    report_stages = [item for item in prior_stages if item["order"] > 1]
    expected_reports = [item["report"] for item in report_stages]
    reviewed_reports = string_list(report_data, "reviewed_reports")
    if reviewed_reports != expected_reports:
        raise FindingsAdjudicationError("reviewed_reports must list every prior review report in registry order.")
    expected_hashes: list[str] = []
    for source_stage in report_stages:
        filename = source_stage["report"]
        source = report.parent / filename
        if not source.is_file():
            raise FindingsAdjudicationError(f"Missing source report: {filename}")
        source_bytes = source.read_bytes()
        source_data = frontmatter(source_bytes.decode("utf-8"))
        if (
            source_data.get("review_id") != review_id
            or source_data.get("review_branch") != report_data["review_branch"]
            or source_data.get("baseline_commit") != report_data["baseline_commit"]
            or source_data.get("current_stage") != source_stage["id"]
            or source_data.get("status") not in {"completed", "not-applicable"}
        ):
            raise FindingsAdjudicationError(f"Source report identity/checkpoint mismatch: {filename}")
        expected_hashes.append(f"{filename}:{sha256_bytes(source_bytes)}")
    if string_list(report_data, "source_report_hashes") != expected_hashes:
        raise FindingsAdjudicationError("source_report_hashes do not match the reviewed reports.")

    validate_policy(policy)
    if report_data["policy_rules_sha256"] != policy_rules_hash(policy.read_text(encoding="utf-8")):
        raise FindingsAdjudicationError("policy_rules_sha256 does not match the ordered policy rules.")

    tasks_content = tasks.read_text(encoding="utf-8")
    tasks_module = load_module(tasks_script, "review_tasks_adjudication")
    task_state = tasks_module.validate_document(tasks)
    if task_state["review_id"] != review_id:
        raise FindingsAdjudicationError("tasks.md review_id does not match report.")
    ledger_marker = "<!-- executor-ledger -->"
    if tasks_content.count(ledger_marker) != 1 or tasks_content.split(ledger_marker, 1)[1].strip() != "_No adjudication events._":
        raise FindingsAdjudicationError("Executor ledger must be untouched before findings adjudication.")
    expected_task_stages = [item["id"] for item in prior_stages if item["contributes_tasks"]]
    actual_task_stages = [block[0] for block in tasks_module.stage_blocks(tasks_content)]
    if actual_task_stages != expected_task_stages or actual_task_stages[-1] != predecessor["id"]:
        raise FindingsAdjudicationError("tasks.md contributions must cover prior task stages in registry order.")
    if report_data["tasks_file_sha256"] != sha256_bytes(tasks.read_bytes()):
        raise FindingsAdjudicationError("tasks_file_sha256 does not match tasks.md.")
    if report_data["task_contributions_sha256"] != task_contributions_hash(tasks_content, tasks_module):
        raise FindingsAdjudicationError("task_contributions_sha256 does not match immutable task contributions.")

    tasks_data = extract_tasks(tasks_content, tasks_module)
    task_ids = [task["id"] for task in tasks_data]
    task_by_id = {task["id"]: task for task in tasks_data}
    graph, dependency_issues = dependency_state(tasks_data)
    task_rows = [match for line in content.splitlines() if (match := TASK_ROW_RE.fullmatch(line))]
    if [row.group(1) for row in task_rows] != task_ids:
        raise FindingsAdjudicationError("Task matrix must cover every immutable task exactly once in source order.")

    routes: dict[str, str] = {}
    related: dict[str, str] = {}
    route_counts = {route: 0 for route in ("autonomous", "user-review", "superseded", "rejected", "blocked")}
    approval_for = {
        "autonomous": "not-required", "user-review": "pending-user", "superseded": "not-required",
        "rejected": "not-required", "blocked": "blocked",
    }
    for row in task_rows:
        task_id, risk, recommendation, route = row.group(1), row.group(2), row.group(3), row.group(4)
        relation, approval, rationale = row.group(5).strip(), row.group(6), row.group(7).strip()
        fields = task_by_id[task_id]["fields"]
        if risk != fields["Risk"] or recommendation != fields["Recommended execution"]:
            raise FindingsAdjudicationError(f"Task {task_id} risk/recommendation drifted from tasks.md.")
        if not rationale:
            raise FindingsAdjudicationError(f"Task {task_id} requires a rationale.")
        if approval != approval_for[route]:
            raise FindingsAdjudicationError(f"Task {task_id} has invalid approval for route {route}.")
        if route == "autonomous":
            if risk in {"high", "critical"} or recommendation == "user-review-candidate":
                raise FindingsAdjudicationError(f"Task {task_id} cannot be routed autonomously.")
            if relation != "none":
                raise FindingsAdjudicationError(f"Autonomous task {task_id} must use related value none.")
        elif route in {"user-review", "rejected"} and relation != "none":
            raise FindingsAdjudicationError(f"Task {task_id} route {route} must use related value none.")
        elif route == "superseded":
            refs = TASK_REF_RE.findall(relation)
            if len(refs) != 1 or refs[0] == task_id or refs[0] not in task_by_id:
                raise FindingsAdjudicationError(f"Superseded task {task_id} requires one known primary task.")
        elif route == "blocked" and relation == "none":
            raise FindingsAdjudicationError(f"Blocked task {task_id} requires a task or blocker.")
        if task_id in dependency_issues and route != "blocked":
            raise FindingsAdjudicationError(f"Task {task_id} has an invalid/cyclic dependency and must be blocked.")
        routes[task_id] = route
        related[task_id] = relation
        route_counts[route] += 1

    if report_data["task_count"] != len(task_ids):
        raise FindingsAdjudicationError("task_count does not match the task matrix.")
    for route, field in {
        "autonomous": "autonomous_count", "user-review": "user_review_count",
        "superseded": "superseded_count", "rejected": "rejected_count", "blocked": "blocked_count",
    }.items():
        if report_data[field] != route_counts[route]:
            raise FindingsAdjudicationError(f"{field} does not match task routes.")

    relationship_rows = [
        match for line in content.splitlines() if (match := RELATIONSHIP_RE.fullmatch(line))
    ]
    relationship_ids = [row.group(1) for row in relationship_rows]
    if relationship_ids != [f"REL-{index:03d}" for index in range(1, len(relationship_ids) + 1)]:
        raise FindingsAdjudicationError("Relationships must use unique sequential REL-NNN IDs.")
    duplicate_pairs: set[frozenset[str]] = set()
    for row in relationship_rows:
        refs = TASK_REF_RE.findall(row.group(3))
        if len(refs) < 2 or len(refs) != len(set(refs)) or any(ref not in task_by_id for ref in refs):
            raise FindingsAdjudicationError(f"Relationship {row.group(1)} requires two or more unique known tasks.")
        if not row.group(4).strip():
            raise FindingsAdjudicationError(f"Relationship {row.group(1)} requires a resolution.")
        if row.group(2) == "duplicate":
            for left in refs:
                for right in refs:
                    if left != right:
                        duplicate_pairs.add(frozenset((left, right)))
        if row.group(2) == "conflict" and any(routes[ref] == "autonomous" for ref in refs):
            raise FindingsAdjudicationError(f"Conflicting relationship {row.group(1)} cannot contain autonomous tasks.")
    for task_id, route in routes.items():
        if route == "superseded":
            primary = TASK_REF_RE.findall(related[task_id])[0]
            if routes[primary] not in {"autonomous", "user-review"}:
                raise FindingsAdjudicationError(f"Primary task {primary} is not executable or reviewable.")
            if frozenset((task_id, primary)) not in duplicate_pairs:
                raise FindingsAdjudicationError(f"Superseded task {task_id} lacks a duplicate relationship.")
    if report_data["relationship_count"] != len(relationship_rows):
        raise FindingsAdjudicationError("relationship_count does not match relationship rows.")

    policy_rows = [match for line in content.splitlines() if (match := POLICY_ROW_RE.fullmatch(line))]
    policy_ids = [row.group(1) for row in policy_rows]
    if len(policy_ids) != len(set(policy_ids)):
        raise FindingsAdjudicationError("Policy matrix contains duplicate rule rows.")
    static_rows = [rule_id for rule_id in policy_ids if not rule_id.startswith("APR-DYN-")]
    if static_rows != STATIC_IDS:
        raise FindingsAdjudicationError("Policy matrix must contain ordered APR-001..APR-015 rows.")
    dynamic_rows = [rule_id for rule_id in policy_ids if rule_id.startswith("APR-DYN-")]
    if dynamic_rows != [f"APR-DYN-{index:03d}" for index in range(1, len(dynamic_rows) + 1)]:
        raise FindingsAdjudicationError("Dynamic policy rows must use sequential APR-DYN-NNN IDs.")
    policy_counts = {status: 0 for status in ("satisfied", "user-review", "blocked")}
    for row in policy_rows:
        policy_counts[row.group(2)] += 1
        if row.group(2) != "satisfied" and row.group(4).strip() == "none":
            raise FindingsAdjudicationError(f"Policy row {row.group(1)} requires an action or blocker.")
    for status, field in {
        "satisfied": "satisfied_policy_count", "user-review": "user_review_policy_count",
        "blocked": "blocked_policy_count",
    }.items():
        if report_data[field] != policy_counts[status]:
            raise FindingsAdjudicationError(f"{field} does not match policy rows.")

    question_rows = [match for line in content.splitlines() if (match := QUESTION_RE.fullmatch(line))]
    question_ids = [row.group(1) for row in question_rows]
    if question_ids != [f"Q-{index:03d}" for index in range(1, len(question_ids) + 1)]:
        raise FindingsAdjudicationError("Questions must use unique sequential Q-NNN IDs.")
    question_tasks = [row.group(2) for row in question_rows]
    expected_questions = [task_id for task_id in task_ids if routes[task_id] == "user-review"]
    if question_tasks != expected_questions or any(not row.group(3).strip() for row in question_rows):
        raise FindingsAdjudicationError("Questions must cover each user-review task exactly once in task order.")
    if report_data["question_count"] != len(question_rows):
        raise FindingsAdjudicationError("question_count does not match question rows.")

    wave_rows = [match for line in content.splitlines() if (match := WAVE_RE.fullmatch(line))]
    wave_ids = [row.group(1) for row in wave_rows]
    if wave_ids != [f"W-{index:03d}" for index in range(1, len(wave_ids) + 1)]:
        raise FindingsAdjudicationError("Execution waves must use unique sequential W-NNN IDs.")
    task_wave: dict[str, int] = {}
    wave_prerequisites: list[set[str]] = []
    for index, row in enumerate(wave_rows):
        refs = TASK_REF_RE.findall(row.group(2))
        if not refs or len(refs) != len(set(refs)):
            raise FindingsAdjudicationError(f"Wave {row.group(1)} requires unique task IDs.")
        for task_id in refs:
            if task_id not in routes or routes[task_id] != "autonomous" or task_id in task_wave:
                raise FindingsAdjudicationError(f"Wave {row.group(1)} contains an invalid or duplicate task {task_id}.")
            task_wave[task_id] = index
        prerequisite_text = row.group(3).strip()
        prerequisites = set(WAVE_REF_RE.findall(prerequisite_text))
        if prerequisite_text != "none" and not prerequisites:
            raise FindingsAdjudicationError(f"Wave {row.group(1)} has invalid prerequisites.")
        allowed = set(wave_ids[:index])
        if not prerequisites.issubset(allowed) or not row.group(4).strip():
            raise FindingsAdjudicationError(f"Wave {row.group(1)} has invalid order or validation.")
        wave_prerequisites.append(prerequisites)
    autonomous = {task_id for task_id, route in routes.items() if route == "autonomous"}
    if set(task_wave) != autonomous:
        raise FindingsAdjudicationError("Every autonomous task must appear in exactly one wave.")
    for task_id in autonomous:
        required_waves: set[str] = set()
        for dependency in graph[task_id]:
            if routes[dependency] != "autonomous" or task_wave[dependency] >= task_wave[task_id]:
                raise FindingsAdjudicationError(f"Autonomous task {task_id} has an unsatisfied dependency.")
            required_waves.add(wave_ids[task_wave[dependency]])
        if not required_waves.issubset(wave_prerequisites[task_wave[task_id]]):
            raise FindingsAdjudicationError(f"Wave for {task_id} omits a dependency wave.")
    if report_data["execution_wave_count"] != len(wave_rows):
        raise FindingsAdjudicationError("execution_wave_count does not match wave rows.")
    if report_data["fixed_count"] != 0:
        raise FindingsAdjudicationError("fixed_count must be zero; adjudication is read-only.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    policy_parser = commands.add_parser("policy")
    policy_parser.add_argument("--policy", type=Path, required=True)
    report_parser = commands.add_parser("report")
    for argument in ("report", "discovery", "tasks", "policy", "tasks-script", "registry", "pipeline-script"):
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
                args.report, args.discovery, args.tasks, args.policy, args.tasks_script,
                args.registry, args.pipeline_script,
            )
            print("Findings-adjudication artifacts are valid.")
        return 0
    except (OSError, FindingsAdjudicationError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
