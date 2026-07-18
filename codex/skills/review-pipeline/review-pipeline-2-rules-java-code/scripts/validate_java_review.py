#!/usr/bin/env python3
"""Validate the Java rules checklist and review-stage artifacts."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any


STATIC_IDS = [f"JCR-{index:03d}" for index in range(1, 84)]
CHECK_RE = re.compile(r"^- \[ \] (JCR-\d{3}) \[(direct|conditional|defer)\] Verificar: (.+)$")
ROW_RE = re.compile(
    r"^\| (JCR-(?:\d{3}|DYN-\d{3})) \| "
    r"(compliant|fixed|tasked|not-applicable|blocked) \| (.*?) \| (.*?) \|$"
)


class JavaReviewError(RuntimeError):
    """Report an invalid Java review artifact."""


def parse_scalar(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw.strip().strip('"').strip("'")


def frontmatter(content: str) -> dict[str, Any]:
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        raise JavaReviewError("Document must start with YAML frontmatter.")
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration as exc:
        raise JavaReviewError("Frontmatter is not closed.") from exc
    data: dict[str, Any] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise JavaReviewError(f"Invalid frontmatter line: {line}")
        key, raw = line.split(":", 1)
        key = key.strip()
        if key in data:
            raise JavaReviewError(f"Duplicate frontmatter field: {key}")
        data[key] = parse_scalar(raw.strip())
    return data


def checklist_hash(content: str) -> str:
    hash_match = re.search(r"^- \*\*SHA-256\*\*: `([0-9a-f]{64})`$", content, re.MULTILINE)
    if not hash_match:
        raise JavaReviewError("Checklist source SHA-256 is missing.")
    return hash_match.group(1)


def validate_checklist(
    checklist: Path,
    source: Path | None = None,
    allow_drift: bool = False,
) -> dict[str, str]:
    content = checklist.read_text(encoding="utf-8")
    matches = [CHECK_RE.fullmatch(line) for line in content.splitlines()]
    rules = [match for match in matches if match]
    ids = [match.group(1) for match in rules]
    if ids != STATIC_IDS:
        raise JavaReviewError(f"Checklist must contain sequential JCR-001..JCR-083; found {len(ids)} rules.")
    expected_hash = checklist_hash(content)
    if source is not None:
        actual_hash = hashlib.sha256(source.read_bytes()).hexdigest()
        if actual_hash != expected_hash and not allow_drift:
            raise JavaReviewError(f"Java agent drift: expected {expected_hash}, found {actual_hash}.")
    return {match.group(1): match.group(2) for match in rules}


def load_tasks_module(script: Path):
    spec = importlib.util.spec_from_file_location("review_tasks_contract", script)
    if not spec or not spec.loader:
        raise JavaReviewError(f"Unable to load shared tasks validator: {script}")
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
    report_content = report.read_text(encoding="utf-8")
    if "{{" in report_content or "}}" in report_content:
        raise JavaReviewError("Report contains unresolved placeholders.")
    report_data = frontmatter(report_content)
    discovery_data = frontmatter(discovery.read_text(encoding="utf-8"))
    if registry is not None:
        try:
            registry_data = json.loads(registry.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise JavaReviewError("Pipeline registry is not valid JSON.") from exc
        if discovery_data.get("pipeline_schema_version") != registry_data.get("schema_version") or discovery_data.get("pipeline_version") != registry_data.get("pipeline_version"):
            raise JavaReviewError("Discovery pipeline version does not match the registry.")
    required = {
        "review_id", "review_branch", "status", "current_stage", "started_at", "completed_at",
        "baseline_commit", "reviewed_commit", "checklist_source_sha256", "routed_java_agent_sha256",
        "rule_sources", "java_files",
        "compliant_count", "fixed_count", "tasked_count", "not_applicable_count", "blocked_count", "tasks_count",
    }
    missing = sorted(required - report_data.keys())
    if missing:
        raise JavaReviewError(f"Missing report fields: {', '.join(missing)}")
    review_id = str(report_data["review_id"])
    if report.parent.name != review_id or report.name != "rules-java-code.md":
        raise JavaReviewError("Report path must be reviews/<ID>/rules-java-code.md.")
    if report_data["review_branch"] != f"review-{review_id}":
        raise JavaReviewError("review_branch does not match review_id.")
    if report_data["current_stage"] != "review-pipeline-2-rules-java-code":
        raise JavaReviewError("current_stage is invalid.")
    if report_data["status"] not in {"completed", "not-applicable"}:
        raise JavaReviewError("status must be completed or not-applicable.")
    for field in ("review_id", "review_branch", "baseline_commit"):
        if report_data[field] != discovery_data.get(field):
            raise JavaReviewError(f"Report/discovery mismatch: {field}")
    if discovery_data.get("current_stage") != "review-pipeline-2-rules-java-code" or discovery_data.get("stage_status") != "completed":
        raise JavaReviewError("Discovery checkpoint was not advanced to the Java rules stage.")
    java_files = report_data["java_files"]
    if not isinstance(java_files, list) or not all(isinstance(path, str) and path.endswith(".java") for path in java_files):
        raise JavaReviewError("java_files must be a JSON list of Java paths.")
    included = discovery_data.get("included_paths", [])
    if any(path not in included for path in java_files):
        raise JavaReviewError("java_files contains paths outside discovery scope.")
    expected_java_files = sorted(path for path in included if isinstance(path, str) and path.endswith(".java"))
    if sorted(java_files) != expected_java_files:
        raise JavaReviewError("java_files must contain every Java file and only Java files from discovery scope.")
    if report_data["status"] == "not-applicable" and java_files:
        raise JavaReviewError("A not-applicable report cannot contain Java files.")
    if report_data["status"] == "completed" and not java_files:
        raise JavaReviewError("A completed Java report must contain Java files.")

    validate_checklist(checklist)
    embedded_hash = checklist_hash(checklist.read_text(encoding="utf-8"))
    if report_data["checklist_source_sha256"] != embedded_hash:
        raise JavaReviewError("checklist_source_sha256 does not match the embedded checklist.")
    if not re.fullmatch(r"[0-9a-f]{64}", str(report_data["routed_java_agent_sha256"])):
        raise JavaReviewError("routed_java_agent_sha256 must be a lowercase SHA-256.")
    rows = [match for line in report_content.splitlines() if (match := ROW_RE.fullmatch(line))]
    row_ids = [match.group(1) for match in rows]
    if len(row_ids) != len(set(row_ids)):
        raise JavaReviewError("Checklist report contains duplicate rule rows.")
    static_rows = [match.group(1) for match in rows if not match.group(1).startswith("JCR-DYN-")]
    if static_rows != STATIC_IDS:
        raise JavaReviewError("Report must contain exactly one ordered row for JCR-001..JCR-083.")
    dynamic_rows = [rule_id for rule_id in row_ids if rule_id.startswith("JCR-DYN-")]
    expected_dynamic = [f"JCR-DYN-{index:03d}" for index in range(1, len(dynamic_rows) + 1)]
    if dynamic_rows != expected_dynamic:
        raise JavaReviewError("Dynamic rule rows must use sequential JCR-DYN-NNN IDs.")
    counts = {status: 0 for status in ("compliant", "fixed", "tasked", "not-applicable", "blocked")}
    referenced_tasks: set[str] = set()
    for row in rows:
        counts[row.group(2)] += 1
        if row.group(2) == "tasked":
            task_ids = set(re.findall(r"\bRJ-\d{3}\b", row.group(4)))
            if not task_ids:
                raise JavaReviewError(f"Tasked row {row.group(1)} does not reference an RJ task.")
            referenced_tasks.update(task_ids)
    count_fields = {
        "compliant": "compliant_count", "fixed": "fixed_count", "tasked": "tasked_count",
        "not-applicable": "not_applicable_count", "blocked": "blocked_count",
    }
    for status, field in count_fields.items():
        if report_data[field] != counts[status]:
            raise JavaReviewError(f"{field} does not match checklist rows.")

    tasks_module = load_tasks_module(tasks_script)
    task_state = tasks_module.validate_document(tasks)
    if task_state["review_id"] != review_id:
        raise JavaReviewError("tasks.md review_id does not match report.")
    if "review-pipeline-2-rules-java-code" not in task_state["stages"] or "RJ" not in task_state["prefixes"]:
        raise JavaReviewError("tasks.md is missing the Java rules contribution.")
    rj_tasks = {task_id for task_id in task_state["task_ids"] if task_id.startswith("RJ-")}
    if report_data["tasks_count"] != len(rj_tasks):
        raise JavaReviewError("tasks_count does not match RJ tasks.")
    if referenced_tasks != rj_tasks:
        raise JavaReviewError("Report tasked rows and RJ tasks do not match.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    checklist_parser = subparsers.add_parser("checklist")
    checklist_parser.add_argument("--checklist", type=Path, required=True)
    checklist_parser.add_argument("--source", type=Path)
    checklist_parser.add_argument("--allow-drift", action="store_true")
    report_parser = subparsers.add_parser("report")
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
            content = args.checklist.read_text(encoding="utf-8")
            expected_hash = checklist_hash(content)
            actual_hash = hashlib.sha256(args.source.read_bytes()).hexdigest() if args.source else None
            print(json.dumps({
                "rules": len(result),
                "expected_source_sha256": expected_hash,
                "actual_source_sha256": actual_hash,
                "drift": actual_hash is not None and actual_hash != expected_hash,
            }, indent=2))
        else:
            validate_report(args.report, args.discovery, args.tasks, args.checklist, args.tasks_script, args.registry)
            print("Java review artifacts are valid.")
        return 0
    except (OSError, JavaReviewError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
