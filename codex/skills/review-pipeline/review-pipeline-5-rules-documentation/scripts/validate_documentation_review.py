#!/usr/bin/env python3
"""Validate the documentation checklist and review-stage artifacts."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any


STAGE_ID = "review-pipeline-5-rules-documentation"
STATIC_IDS = [f"DR-{index:03d}" for index in range(1, 15)]
CHECK_RE = re.compile(r"^- \[ \] (DR-\d{3}) \[(direct|conditional|defer)\] Verificar: (.+)$")
ROW_RE = re.compile(
    r"^\| (DR-(?:\d{3}|DYN-\d{3})) \| "
    r"(compliant|fixed|tasked|not-applicable|blocked) \| (.*?) \| (.*?) \|$"
)


class DocumentationReviewError(RuntimeError):
    """Report an invalid documentation review artifact."""


def parse_scalar(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw.strip().strip('"').strip("'")


def frontmatter(content: str) -> dict[str, Any]:
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        raise DocumentationReviewError("Document must start with YAML frontmatter.")
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration as exc:
        raise DocumentationReviewError("Frontmatter is not closed.") from exc
    data: dict[str, Any] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise DocumentationReviewError(f"Invalid frontmatter line: {line}")
        key, raw = line.split(":", 1)
        key = key.strip()
        if key in data:
            raise DocumentationReviewError(f"Duplicate frontmatter field: {key}")
        data[key] = parse_scalar(raw.strip())
    return data


def checklist_hash(content: str) -> str:
    match = re.search(r"^- \*\*SHA-256 da seção normalizada\*\*: `([0-9a-f]{64})`$", content, re.MULTILINE)
    if not match:
        raise DocumentationReviewError("Checklist documentation-section SHA-256 is missing.")
    return match.group(1)


def documentation_section(source: Path) -> str:
    lines = source.read_text(encoding="utf-8-sig").splitlines()
    start = next((index for index, line in enumerate(lines) if line.startswith("# Documenta")), None)
    if start is None:
        raise DocumentationReviewError("Source does not contain a Documentation section.")
    end = next((index for index in range(start + 1, len(lines)) if lines[index].startswith("# ")), len(lines))
    return "\n".join(lines[start:end]).rstrip() + "\n"


def documentation_section_hash(source: Path) -> str:
    return hashlib.sha256(documentation_section(source).encode("utf-8")).hexdigest()


def validate_checklist(checklist: Path, source: Path | None = None, allow_drift: bool = False) -> dict[str, str]:
    content = checklist.read_text(encoding="utf-8")
    rules = [match for line in content.splitlines() if (match := CHECK_RE.fullmatch(line))]
    ids = [match.group(1) for match in rules]
    if ids != STATIC_IDS:
        raise DocumentationReviewError(f"Checklist must contain sequential DR-001..DR-014; found {len(ids)} rules.")
    expected_hash = checklist_hash(content)
    if source is not None:
        actual_hash = documentation_section_hash(source)
        if actual_hash != expected_hash and not allow_drift:
            raise DocumentationReviewError(
                f"Documentation rules drift: expected {expected_hash}, found {actual_hash}."
            )
    return {match.group(1): match.group(2) for match in rules}


def load_module(script: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, script)
    if not spec or not spec.loader:
        raise DocumentationReviewError(f"Unable to load shared validator: {script}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def string_list(data: dict[str, Any], field: str) -> list[str]:
    value = data[field]
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        raise DocumentationReviewError(f"{field} must be a JSON list of non-empty values.")
    if len(value) != len(set(value)):
        raise DocumentationReviewError(f"{field} contains duplicates.")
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
        raise DocumentationReviewError("Report contains unresolved placeholders.")
    report_data = frontmatter(content)
    discovery_data = frontmatter(discovery.read_text(encoding="utf-8"))
    required = {
        "review_id", "review_branch", "status", "current_stage", "started_at", "completed_at",
        "baseline_commit", "reviewed_commit", "checklist_source_sha256",
        "routed_documentation_section_sha256", "rule_sources", "documentation_roots",
        "scoped_documentation", "evidence_files", "documentation_impact", "compliant_count",
        "fixed_count", "tasked_count", "not_applicable_count", "blocked_count", "tasks_count",
    }
    missing = sorted(required - report_data.keys())
    if missing:
        raise DocumentationReviewError(f"Missing report fields: {', '.join(missing)}")

    pipeline_module = load_module(pipeline_script, "review_pipeline_registry")
    registry_data = pipeline_module.validate_registry(registry, registry.parent.parent)
    stage = pipeline_module.stage_by_id(registry_data, STAGE_ID)
    predecessor = pipeline_module.stage_by_id(registry_data, stage["predecessor"])
    review_id = str(report_data["review_id"])
    if report.parent.name != review_id or report.name != stage["report"]:
        raise DocumentationReviewError(f"Report path must be reviews/<ID>/{stage['report']}.")
    if report_data["review_branch"] != f"review-{review_id}":
        raise DocumentationReviewError("review_branch does not match review_id.")
    if report_data["current_stage"] != STAGE_ID:
        raise DocumentationReviewError("current_stage is invalid.")
    if report_data["status"] not in {"completed", "not-applicable"}:
        raise DocumentationReviewError("status must be completed or not-applicable.")
    for field in ("review_id", "review_branch", "baseline_commit"):
        if report_data[field] != discovery_data.get(field):
            raise DocumentationReviewError(f"Report/discovery mismatch: {field}")
    if (
        discovery_data.get("pipeline_schema_version") != registry_data["schema_version"]
        or discovery_data.get("pipeline_version") != registry_data["pipeline_version"]
    ):
        raise DocumentationReviewError("Discovery pipeline version does not match the registry.")
    if discovery_data.get("current_stage") != STAGE_ID or discovery_data.get("stage_status") != "completed":
        raise DocumentationReviewError("Discovery checkpoint was not advanced to the documentation stage.")

    roots = string_list(report_data, "documentation_roots")
    scoped_docs = string_list(report_data, "scoped_documentation")
    string_list(report_data, "evidence_files")
    impact = string_list(report_data, "documentation_impact")
    included = discovery_data.get("included_paths", [])
    if any(path not in included for path in scoped_docs):
        raise DocumentationReviewError("scoped_documentation contains paths outside discovery scope.")
    if report_data["status"] == "completed" and not impact:
        raise DocumentationReviewError("A completed documentation report requires impact evidence.")
    if report_data["status"] == "not-applicable" and (roots or scoped_docs or impact):
        raise DocumentationReviewError("A not-applicable report cannot declare documentation impact or scope.")

    validate_checklist(checklist)
    embedded_hash = checklist_hash(checklist.read_text(encoding="utf-8"))
    if report_data["checklist_source_sha256"] != embedded_hash:
        raise DocumentationReviewError("checklist_source_sha256 does not match the embedded checklist.")
    if not re.fullmatch(r"[0-9a-f]{64}", str(report_data["routed_documentation_section_sha256"])):
        raise DocumentationReviewError("routed_documentation_section_sha256 must be a lowercase SHA-256.")

    rows = [match for line in content.splitlines() if (match := ROW_RE.fullmatch(line))]
    row_ids = [match.group(1) for match in rows]
    if len(row_ids) != len(set(row_ids)):
        raise DocumentationReviewError("Checklist report contains duplicate rule rows.")
    static_rows = [rule_id for rule_id in row_ids if not rule_id.startswith("DR-DYN-")]
    if static_rows != STATIC_IDS:
        raise DocumentationReviewError("Report must contain exactly one ordered row for DR-001..DR-014.")
    dynamic_rows = [rule_id for rule_id in row_ids if rule_id.startswith("DR-DYN-")]
    if dynamic_rows != [f"DR-DYN-{index:03d}" for index in range(1, len(dynamic_rows) + 1)]:
        raise DocumentationReviewError("Dynamic rule rows must use sequential DR-DYN-NNN IDs.")

    counts = {status: 0 for status in ("compliant", "fixed", "tasked", "not-applicable", "blocked")}
    referenced_tasks: set[str] = set()
    task_prefix = stage["task_prefix"]
    for row in rows:
        counts[row.group(2)] += 1
        if row.group(2) == "tasked":
            ids = set(re.findall(rf"\b{re.escape(task_prefix)}-\d{{3}}\b", row.group(4)))
            if not ids:
                raise DocumentationReviewError(f"Tasked row {row.group(1)} does not reference an {task_prefix} task.")
            referenced_tasks.update(ids)
    count_fields = {
        "compliant": "compliant_count", "fixed": "fixed_count", "tasked": "tasked_count",
        "not-applicable": "not_applicable_count", "blocked": "blocked_count",
    }
    for status, field in count_fields.items():
        if report_data[field] != counts[status]:
            raise DocumentationReviewError(f"{field} does not match checklist rows.")
    if report_data["status"] == "not-applicable" and counts != {
        "compliant": 0, "fixed": 0, "tasked": 0, "not-applicable": len(rows), "blocked": 0,
    }:
        raise DocumentationReviewError("Every rule must be not-applicable when the stage is not applicable.")

    tasks_module = load_module(tasks_script, "review_tasks_contract")
    task_state = tasks_module.validate_document(tasks)
    if task_state["review_id"] != review_id:
        raise DocumentationReviewError("tasks.md review_id does not match report.")
    blocks = tasks_module.stage_blocks(tasks.read_text(encoding="utf-8"))
    stage_keys = [block[0] for block in blocks]
    if (
        predecessor["id"] not in stage_keys
        or STAGE_ID not in stage_keys
        or stage_keys.index(predecessor["id"]) > stage_keys.index(STAGE_ID)
    ):
        raise DocumentationReviewError("tasks.md must contain the registry predecessor before the documentation stage.")
    required_prefixes = {task_prefix}
    if predecessor["contributes_tasks"]:
        required_prefixes.add(predecessor["task_prefix"])
    if not required_prefixes.issubset(task_state["prefixes"]):
        raise DocumentationReviewError("tasks.md is missing registry-defined predecessor or documentation prefixes.")
    documentation_tasks = {
        task_id for task_id in task_state["task_ids"] if task_id.startswith(f"{task_prefix}-")
    }
    if report_data["tasks_count"] != len(documentation_tasks):
        raise DocumentationReviewError("tasks_count does not match documentation tasks.")
    if referenced_tasks != documentation_tasks:
        raise DocumentationReviewError("Report tasked rows and documentation tasks do not match.")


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
            actual = documentation_section_hash(args.source) if args.source else None
            print(json.dumps({
                "rules": len(rules), "expected_source_sha256": expected,
                "actual_source_sha256": actual, "drift": actual is not None and actual != expected,
            }, indent=2))
        else:
            validate_report(
                args.report, args.discovery, args.tasks, args.checklist, args.tasks_script,
                args.registry, args.pipeline_script,
            )
            print("Documentation review artifacts are valid.")
        return 0
    except (OSError, DocumentationReviewError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
