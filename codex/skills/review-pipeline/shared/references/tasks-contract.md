# Review Tasks Contract

## Purpose

`reviews/<review-id>/tasks.md` is the cumulative, auditable backlog for one review cycle. Review stages append immutable contributions. Only the final executor may add decisions to the executor ledger.

Stage order, report ownership, applicability, and task prefixes come from `shared/pipeline.json`. Validate that registry before creating or appending contributions; never invent a prefix outside it.

## Ownership

- A stage owns exactly one contribution block and one task prefix.
- A review stage may create the document or append its own block.
- A review stage must not edit, reorder, delete, or recalculate an earlier block.
- A block checksum covers its complete body and exposes accidental changes.
- The final executor preserves original findings and appends checksum-protected `EVT-NNN` events instead of rewriting them.

## Task fields

Every deferred task uses a heading such as `### RJ-001 — Rename public contract safely` and contains:

- `Rules`: one or more checklist IDs;
- `Files`: repository-relative paths;
- `Finding`: concise violation description;
- `Evidence`: concrete code evidence;
- `Expected outcome`: observable completion state;
- `Risk`: `low`, `medium`, `high`, or `critical`;
- `Recommended execution`: `autonomous-candidate` or `user-review-candidate`;
- `Validation`: commands or checks required after implementation;
- `Dependencies`: task IDs or `none`;
- `Origin`: report and anchor that produced the task.

Recommendations are not final authorization. The executor adjudicates them using the complete review context.

## Status model

Original task definitions are immutable and do not carry mutable checkboxes. Current status is derived from the latest executor-ledger event. Future executor events may use:

- `accepted`;
- `needs-user-review`;
- `in-progress`;
- `completed`;
- `blocked`;
- `superseded`;
- `rejected`.

Allowed transitions are:

- no status -> `accepted`, `needs-user-review`, `blocked`, `superseded`, or `rejected`;
- `needs-user-review` -> `accepted`, `blocked`, or `rejected`;
- `accepted` -> `in-progress` or `blocked`;
- `in-progress` -> `completed` or `blocked`;
- `blocked` -> `accepted`, `needs-user-review`, or `rejected`;
- `completed`, `superseded`, and `rejected` are terminal.

Every event contains `Timestamp`, `Actor`, `Wave`, `Decision source`, `Summary`, and `Evidence`. Only `agent` and `user` are valid actors. `in-progress` and `completed` require an `EW-NNN` execution wave. User-authored decisions may only record `accepted`, `blocked`, or `rejected`.

## Required commands

Use `shared/scripts/review_tasks.py`:

```text
review_tasks.py init --document <tasks.md> --review-id <id> --timestamp <iso>
review_tasks.py append --document <tasks.md> --stage <skill> --prefix <prefix> --fragment <fragment.md> --timestamp <iso>
review_tasks.py validate --document <tasks.md>
review_tasks.py event --document <tasks.md> --task <ID> --status <status> --timestamp <iso> --actor <agent|user> --wave <EW-NNN|none> --decision-source <source> --summary <text> --evidence <text>
```

Create fragments from `shared/templates/stage-fragment.md`. A fragment contains only task headings and fields, or the exact line `_No deferred tasks._`.
