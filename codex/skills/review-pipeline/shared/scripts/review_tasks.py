#!/usr/bin/env python3
"""Create, append, and validate immutable review task contributions."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any


REVIEW_ID_RE = re.compile(r"^\d{8}_\d{3}$")
START_RE = re.compile(r'^<!-- stage:start key="([a-z0-9-]+)" prefix="([A-Z]{2,6})" -->$')
END_RE = re.compile(r'^<!-- stage:end key="([a-z0-9-]+)" checksum="sha256:([0-9a-f]{64})" -->$')
TASK_HEADING_RE = re.compile(r"^### ([A-Z]{2,6}-\d{3}) — (.+)$")
EVENT_START_RE = re.compile(r'^<!-- event:start id="(EVT-\d{3})" task="([A-Z]{2,6}-\d{3})" -->$')
EVENT_END_RE = re.compile(r'^<!-- event:end id="(EVT-\d{3})" checksum="sha256:([0-9a-f]{64})" -->$')
EVENT_HEADING_RE = re.compile(
    r"^### (EVT-\d{3}) — ([A-Z]{2,6}-\d{3}) — "
    r"(accepted|needs-user-review|in-progress|completed|blocked|superseded|rejected)$"
)
REQUIRED_FIELDS = (
    "Rules",
    "Files",
    "Finding",
    "Evidence",
    "Expected outcome",
    "Risk",
    "Recommended execution",
    "Validation",
    "Dependencies",
    "Origin",
)
EVENT_REQUIRED_FIELDS = ("Timestamp", "Actor", "Wave", "Decision source", "Summary", "Evidence")
INITIAL_EVENT_STATUSES = {"accepted", "needs-user-review", "blocked", "superseded", "rejected"}
EVENT_TRANSITIONS = {
    "accepted": {"in-progress", "blocked"},
    "needs-user-review": {"accepted", "blocked", "rejected"},
    "in-progress": {"completed", "blocked"},
    "blocked": {"accepted", "needs-user-review", "rejected"},
    "completed": set(),
    "superseded": set(),
    "rejected": set(),
}


class TaskContractError(RuntimeError):
    """Report a review tasks contract violation."""


def parse_scalar(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw.strip().strip('"').strip("'")


def parse_frontmatter(content: str) -> tuple[dict[str, Any], int]:
    lines = content.splitlines()
    if not lines or lines[0].strip() != "---":
        raise TaskContractError("tasks.md must start with YAML frontmatter.")
    try:
        end = next(index for index, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration as exc:
        raise TaskContractError("YAML frontmatter is not closed.") from exc
    data: dict[str, Any] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise TaskContractError(f"Invalid frontmatter line: {line}")
        key, raw = line.split(":", 1)
        key = key.strip()
        if key in data:
            raise TaskContractError(f"Duplicate frontmatter field: {key}")
        data[key] = parse_scalar(raw.strip())
    return data, end


def normalized_body(body: str) -> str:
    return body.replace("\r\n", "\n").strip("\n") + "\n"


def checksum(body: str) -> str:
    return hashlib.sha256(normalized_body(body).encode("utf-8")).hexdigest()


def parse_task_fields(task_body: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in task_body.splitlines():
        match = re.match(r"^\*\*([^*]+)\*\*: (.+)$", line)
        if match:
            fields[match.group(1)] = match.group(2).strip()
    return fields


def validate_fragment(fragment: str, prefix: str, existing_ids: set[str] | None = None) -> list[str]:
    body = normalized_body(fragment)
    if body.strip() == "_No deferred tasks._":
        return []
    headings = list(re.finditer(r"(?m)^### ([A-Z]{2,6}-\d{3}) — (.+)$", body))
    if not headings:
        raise TaskContractError("A contribution must contain tasks or '_No deferred tasks._'.")
    ids: list[str] = []
    for index, heading in enumerate(headings):
        task_id = heading.group(1)
        if not task_id.startswith(f"{prefix}-"):
            raise TaskContractError(f"Task {task_id} does not use prefix {prefix}.")
        expected_id = f"{prefix}-{index + 1:03d}"
        if task_id != expected_id:
            raise TaskContractError(f"Expected sequential task ID {expected_id}, found {task_id}.")
        if task_id in ids or existing_ids and task_id in existing_ids:
            raise TaskContractError(f"Duplicate task ID: {task_id}")
        end = headings[index + 1].start() if index + 1 < len(headings) else len(body)
        fields = parse_task_fields(body[heading.end():end])
        missing = [field for field in REQUIRED_FIELDS if not fields.get(field)]
        if missing:
            raise TaskContractError(f"Task {task_id} is missing fields: {', '.join(missing)}")
        if fields["Risk"] not in {"low", "medium", "high", "critical"}:
            raise TaskContractError(f"Task {task_id} has invalid Risk.")
        if fields["Recommended execution"] not in {"autonomous-candidate", "user-review-candidate"}:
            raise TaskContractError(f"Task {task_id} has invalid Recommended execution.")
        ids.append(task_id)
    return ids


def stage_blocks(content: str) -> list[tuple[str, str, str, str]]:
    lines = content.splitlines()
    blocks: list[tuple[str, str, str, str]] = []
    index = 0
    while index < len(lines):
        start = START_RE.fullmatch(lines[index].strip())
        if not start:
            index += 1
            continue
        body_start = index + 1
        cursor = body_start
        while cursor < len(lines) and not END_RE.fullmatch(lines[cursor].strip()):
            cursor += 1
        if cursor >= len(lines):
            raise TaskContractError(f"Stage block {start.group(1)} is not closed.")
        end = END_RE.fullmatch(lines[cursor].strip())
        assert end
        if end.group(1) != start.group(1):
            raise TaskContractError(f"Stage block key mismatch: {start.group(1)} / {end.group(1)}")
        body = "\n".join(lines[body_start:cursor])
        blocks.append((start.group(1), start.group(2), body, end.group(2)))
        index = cursor + 1
    return blocks


def ledger_blocks(content: str) -> list[tuple[str, str, str, str]]:
    marker = "<!-- executor-ledger -->"
    if content.count(marker) != 1:
        raise TaskContractError("Executor ledger marker is missing or ambiguous.")
    lines = content.split(marker, 1)[1].splitlines()
    blocks: list[tuple[str, str, str, str]] = []
    index = 0
    while index < len(lines):
        if not lines[index].strip():
            index += 1
            continue
        if lines[index].strip() == "_No adjudication events._":
            if blocks or any(line.strip() for line in lines[index + 1:]):
                raise TaskContractError("Empty-ledger marker cannot coexist with executor events.")
            return []
        start = EVENT_START_RE.fullmatch(lines[index].strip())
        if not start:
            raise TaskContractError(f"Invalid executor ledger content: {lines[index]}")
        body_start = index + 1
        cursor = body_start
        while cursor < len(lines) and not EVENT_END_RE.fullmatch(lines[cursor].strip()):
            cursor += 1
        if cursor >= len(lines):
            raise TaskContractError(f"Executor event {start.group(1)} is not closed.")
        end = EVENT_END_RE.fullmatch(lines[cursor].strip())
        assert end
        if end.group(1) != start.group(1):
            raise TaskContractError(f"Executor event ID mismatch: {start.group(1)} / {end.group(1)}")
        body = "\n".join(lines[body_start:cursor])
        blocks.append((start.group(1), start.group(2), body, end.group(2)))
        index = cursor + 1
    return blocks


def validate_ledger(content: str, task_ids: set[str]) -> tuple[list[dict[str, str]], dict[str, str]]:
    events: list[dict[str, str]] = []
    statuses: dict[str, str] = {}
    for index, (event_id, task_id, body, expected_checksum) in enumerate(ledger_blocks(content), 1):
        expected_id = f"EVT-{index:03d}"
        if event_id != expected_id:
            raise TaskContractError(f"Expected sequential executor event {expected_id}, found {event_id}.")
        if task_id not in task_ids:
            raise TaskContractError(f"Executor event {event_id} references unknown task {task_id}.")
        if checksum(body) != expected_checksum:
            raise TaskContractError(f"Checksum mismatch for executor event {event_id}.")
        lines = normalized_body(body).splitlines()
        heading = EVENT_HEADING_RE.fullmatch(lines[0]) if lines else None
        if not heading or heading.group(1) != event_id or heading.group(2) != task_id:
            raise TaskContractError(f"Executor event {event_id} has an invalid heading.")
        status = heading.group(3)
        fields = parse_task_fields("\n".join(lines[1:]))
        missing = [field for field in EVENT_REQUIRED_FIELDS if not fields.get(field)]
        if missing:
            raise TaskContractError(f"Executor event {event_id} is missing fields: {', '.join(missing)}")
        if fields["Actor"] not in {"agent", "user"}:
            raise TaskContractError(f"Executor event {event_id} has invalid Actor.")
        try:
            datetime.fromisoformat(fields["Timestamp"])
        except ValueError as exc:
            raise TaskContractError(f"Executor event {event_id} has invalid Timestamp.") from exc
        if fields["Actor"] == "user" and status not in {"accepted", "blocked", "rejected"}:
            raise TaskContractError(f"User actor cannot record status {status}.")
        wave = fields["Wave"]
        if wave != "none" and not re.fullmatch(r"EW-\d{3}", wave):
            raise TaskContractError(f"Executor event {event_id} has invalid Wave.")
        if status in {"in-progress", "completed"} and wave == "none":
            raise TaskContractError(f"Executor event {event_id} status {status} requires a wave.")
        if status in {"needs-user-review", "superseded", "rejected"} and wave != "none":
            raise TaskContractError(f"Executor event {event_id} status {status} cannot use a wave.")
        previous = statuses.get(task_id)
        allowed = INITIAL_EVENT_STATUSES if previous is None else EVENT_TRANSITIONS[previous]
        if status not in allowed:
            raise TaskContractError(
                f"Invalid executor transition for {task_id}: {previous or 'none'} -> {status}."
            )
        events.append({"id": event_id, "task": task_id, "status": status, **fields})
        statuses[task_id] = status
    return events, statuses


def validate_document(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise TaskContractError(f"tasks.md not found: {path}")
    content = path.read_text(encoding="utf-8")
    data, _ = parse_frontmatter(content)
    required = {"review_id", "schema_version", "status", "created_at", "updated_at"}
    missing = sorted(required - data.keys())
    if missing:
        raise TaskContractError(f"Missing frontmatter fields: {', '.join(missing)}")
    if not REVIEW_ID_RE.fullmatch(str(data["review_id"])):
        raise TaskContractError("review_id must use YYYYMMDD_XXX.")
    if data["schema_version"] != 1 or data["status"] != "open":
        raise TaskContractError("schema_version/status must be 1/open.")
    if "## Stage Contributions" not in content or "## Executor Ledger" not in content:
        raise TaskContractError("Required tasks.md sections are missing.")
    if content.count("<!-- executor-ledger -->") != 1:
        raise TaskContractError("Executor ledger marker is missing or ambiguous.")

    keys: set[str] = set()
    prefixes: set[str] = set()
    task_ids: set[str] = set()
    for key, prefix, body, expected_checksum in stage_blocks(content):
        if key in keys:
            raise TaskContractError(f"Duplicate stage key: {key}")
        if prefix in prefixes:
            raise TaskContractError(f"Duplicate stage prefix: {prefix}")
        if checksum(body) != expected_checksum:
            raise TaskContractError(f"Checksum mismatch for stage {key}.")
        ids = validate_fragment(body, prefix, task_ids)
        keys.add(key)
        prefixes.add(prefix)
        task_ids.update(ids)
    events, task_statuses = validate_ledger(content, task_ids)
    return {
        "review_id": data["review_id"], "stages": keys, "prefixes": prefixes,
        "task_ids": task_ids, "events": events, "task_statuses": task_statuses,
    }


def render_document(review_id: str, timestamp: str) -> str:
    if not REVIEW_ID_RE.fullmatch(review_id):
        raise TaskContractError("review_id must use YYYYMMDD_XXX.")
    return f'''---
review_id: "{review_id}"
schema_version: 1
status: "open"
created_at: "{timestamp}"
updated_at: "{timestamp}"
---

# Review Tasks: {review_id}

> [!IMPORTANT]
> Stage contributions are immutable and checksum-protected. Only the final executor may append adjudication events to the executor ledger.

## Stage Contributions

## Executor Ledger

<!-- executor-ledger -->

_No adjudication events._
'''


def initialize(path: Path, review_id: str, timestamp: str) -> None:
    if path.exists():
        raise TaskContractError(f"Refusing to overwrite existing tasks.md: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_document(review_id, timestamp), encoding="utf-8", newline="\n")


def replace_updated_at(content: str, timestamp: str) -> str:
    updated, count = re.subn(r'(?m)^updated_at: ".*"$', f'updated_at: "{timestamp}"', content, count=1)
    if count != 1:
        raise TaskContractError("Unable to update updated_at.")
    return updated


def append_stage(path: Path, stage: str, prefix: str, fragment_path: Path, timestamp: str) -> None:
    state = validate_document(path)
    if stage in state["stages"]:
        raise TaskContractError(f"Stage already contributed: {stage}")
    if prefix in state["prefixes"]:
        raise TaskContractError(f"Prefix already used: {prefix}")
    fragment = normalized_body(fragment_path.read_text(encoding="utf-8"))
    validate_fragment(fragment, prefix, state["task_ids"])
    block = (
        f'<!-- stage:start key="{stage}" prefix="{prefix}" -->\n'
        f'{fragment}'
        f'<!-- stage:end key="{stage}" checksum="sha256:{checksum(fragment)}" -->\n\n'
    )
    content = replace_updated_at(path.read_text(encoding="utf-8"), timestamp)
    marker = "## Executor Ledger"
    if content.count(marker) != 1:
        raise TaskContractError("Executor Ledger section is ambiguous.")
    content = content.replace(marker, block + marker, 1)
    path.write_text(content, encoding="utf-8", newline="\n")
    validate_document(path)


def render_event(
    event_id: str,
    task_id: str,
    status: str,
    timestamp: str,
    actor: str,
    wave: str,
    decision_source: str,
    summary: str,
    evidence: str,
) -> str:
    return normalized_body("\n".join([
        f"### {event_id} — {task_id} — {status}", "",
        f"**Timestamp**: {timestamp}", f"**Actor**: {actor}", f"**Wave**: {wave}",
        f"**Decision source**: {decision_source}", f"**Summary**: {summary}",
        f"**Evidence**: {evidence}",
    ]))


def append_event(
    path: Path,
    task_id: str,
    status: str,
    timestamp: str,
    actor: str,
    wave: str,
    decision_source: str,
    summary: str,
    evidence: str,
) -> str:
    state = validate_document(path)
    event_id = f"EVT-{len(state['events']) + 1:03d}"
    body = render_event(
        event_id, task_id, status, timestamp, actor, wave, decision_source, summary, evidence,
    )
    block = (
        f'<!-- event:start id="{event_id}" task="{task_id}" -->\n'
        f'{body}'
        f'<!-- event:end id="{event_id}" checksum="sha256:{checksum(body)}" -->\n'
    )
    content = replace_updated_at(path.read_text(encoding="utf-8"), timestamp)
    marker = "<!-- executor-ledger -->"
    before, ledger = content.split(marker, 1)
    if ledger.strip() == "_No adjudication events._":
        updated = before + marker + "\n\n" + block
    else:
        updated = content.rstrip() + "\n\n" + block
    validate_ledger(updated, set(state["task_ids"]))
    path.write_text(updated, encoding="utf-8", newline="\n")
    validate_document(path)
    return event_id


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    init_parser = subparsers.add_parser("init")
    init_parser.add_argument("--document", type=Path, required=True)
    init_parser.add_argument("--review-id", required=True)
    init_parser.add_argument("--timestamp", required=True)
    append_parser = subparsers.add_parser("append")
    append_parser.add_argument("--document", type=Path, required=True)
    append_parser.add_argument("--stage", required=True)
    append_parser.add_argument("--prefix", required=True)
    append_parser.add_argument("--fragment", type=Path, required=True)
    append_parser.add_argument("--timestamp", required=True)
    validate_parser = subparsers.add_parser("validate")
    validate_parser.add_argument("--document", type=Path, required=True)
    event_parser = subparsers.add_parser("event")
    event_parser.add_argument("--document", type=Path, required=True)
    event_parser.add_argument("--task", required=True)
    event_parser.add_argument(
        "--status", required=True,
        choices=("accepted", "needs-user-review", "in-progress", "completed", "blocked", "superseded", "rejected"),
    )
    event_parser.add_argument("--timestamp", required=True)
    event_parser.add_argument("--actor", required=True, choices=("agent", "user"))
    event_parser.add_argument("--wave", required=True)
    event_parser.add_argument("--decision-source", required=True)
    event_parser.add_argument("--summary", required=True)
    event_parser.add_argument("--evidence", required=True)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.command == "init":
            initialize(args.document, args.review_id, args.timestamp)
        elif args.command == "append":
            append_stage(args.document, args.stage, args.prefix, args.fragment, args.timestamp)
        elif args.command == "validate":
            state = validate_document(args.document)
            print(json.dumps({key: sorted(value) if isinstance(value, set) else value for key, value in state.items()}, indent=2))
        else:
            event_id = append_event(
                args.document, args.task, args.status, args.timestamp, args.actor, args.wave,
                args.decision_source, args.summary, args.evidence,
            )
            print(event_id)
        return 0
    except (OSError, TaskContractError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
