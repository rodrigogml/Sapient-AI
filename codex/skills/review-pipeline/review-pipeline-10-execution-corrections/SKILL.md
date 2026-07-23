---
name: review-pipeline-10-execution-corrections
description: Execute the final corrections of an active review pipeline from a completed findings-adjudication.md and immutable tasks.md, collect explicit user decisions before sensitive work, append checksum-protected executor-ledger events, release dependencies safely, implement approved tasks in execution waves, run task and project validation, publish corrections-execution.md, close or block the review checkpoint, commit, and push the review branch. Use after review-pipeline-9-planning-findings-adjudication when the user wants to implement all currently authorized review findings or resume a partially blocked execution. Do not use without adjudication, to infer approval, rewrite findings or prior events, execute unapproved destructive/external actions, broaden scope silently, merge main, or open a pull request without authorization.
---

# Review Pipeline - 10. Execution Corrections

## Objective

Implement every authorized correction safely and audibly. Preserve immutable findings, obtain user decisions before sensitive work, execute dependency-safe waves, record append-only lifecycle evidence, and close the review only when no unresolved task remains.

## Resources

Define `<skill-dir>` as this skill directory and `<pipeline-dir>` as its parent.

- Validate the registry and resolve this stage and predecessor.
- Read `references/execution-policy.md` completely before changing project artifacts.
- Read the applicable repository/language/framework/database/interaction instructions for each task.
- Use `templates/corrections-execution.md` for the resumable report.
- Use `shared/scripts/review_tasks.py event` for every executor-ledger transition.
- Use `scripts/validate_corrections_execution.py` for policy and artifact validation.

## Preconditions

1. Require a clean synchronized `review-YYYYMMDD_XXX` branch, matching discovery, immutable baseline/scope, and pipeline version.
2. Require the stage 9 report completed and valid, with source reports and task-contribution hash unchanged.
3. Require all prior contribution checksums and existing executor events valid.
4. Record the current stage 9 checkpoint commit as immutable `execution_base_commit` on first execution; preserve it on resume.
5. Refuse execution from `main`, a detached HEAD, a dirty worktree, a divergent upstream, or a different review branch.

If a completed execution report and ledger already validate, report completion without changes or another commit.

## User-decision gate

Before the first project change, present every stage 9 `Q-NNN` question together in task order. The invocation of this skill is not approval. Accept only an explicit per-task decision:

- approve, including any required choice or constraint;
- reject, with the task recorded `rejected`;
- defer, recorded `blocked` with no implementation.

Do not write the ledger or project files while required questions remain unanswered. Approval of a design does not authorize production access, destructive data operations, external messages, deployment, push, PR, or merge unless the user explicitly grants that separate authority.

## Execution

### 1. Initialize or resume task state

Reconcile stage 9 routes with the latest ledger:

- `autonomous` -> append `accepted` as `agent` when no event exists;
- `user-review` -> append the explicit user `accepted`, `rejected`, or `blocked` decision;
- `superseded` -> append `superseded` as `agent`;
- `rejected` -> append `rejected` as `agent`;
- `blocked` -> append `blocked` as `agent`, then reconsider only after its blocker is resolved.

Never duplicate an existing transition. Preserve terminal events. A blocked task may become accepted only when its concrete blocker is demonstrably resolved and its risk/authorization still permits execution.

### 2. Build executable waves

Start from stage 9 waves and add approved or newly unblocked tasks in sequential `EW-NNN` waves. Respect declared dependencies, relationship ordering, overlapping files, user constraints, and validation cost. Do not place a task in a wave until every dependency is terminal `completed` or `superseded` by a completed primary.

Use one wave for tightly coupled changes that cannot validate independently. Otherwise prefer small reversible waves. Never schedule rejected, superseded, deferred, unresolved, or unauthorized work.

### 3. Execute each task end to end

For every task in a wave:

1. Append `in-progress` with the wave ID.
2. Re-read the complete task, origin report, adjudication rationale, user decision, affected code, local instructions, and related contracts.
3. Confirm technical premises empirically when behavior, types, payloads, schema, symbols, versions, or runtime claims matter.
4. Plan exact files, expected outcome, tests, lint/build, risks, and logical rollback.
5. Implement the smallest complete correction consistent with project patterns and task authorization.
6. Add or update tests and documentation when the task outcome requires them.
7. Run task-specific validation, relevant tests, and appropriate lint/build. Capture actual commands and results.
8. Append `completed` only when the expected outcome and validation pass; otherwise remove unsafe partial work when safely possible and append `blocked` with concrete evidence.

Do not mark work complete merely because code changed. Do not hide pre-existing failures; distinguish them with evidence.

### 4. Stop and remap on drift

Stop the affected task when implementation reveals a materially different root cause, public contract, migration, security decision, destructive action, scope expansion, unavailable dependency, or conflicting user instruction. Do not pursue emergent work opportunistically. Append `blocked`, explain the new decision needed, and continue only with independent waves.

Never rewrite an original task or prior ledger event. New findings outside authorized corrections require a separate review cycle or explicit user-directed work.

### 5. Commit waves and finalize

After a wave validates, update the execution report and commit the project changes, report, discovery checkpoint, and new ledger events together using `Execute review wave <EW-NNN> for <ID>`. Push only when authorized by the review workflow and repository rules.

After all possible waves:

- `completed`: every task is terminal `completed`, `superseded`, or `rejected`; set discovery `status` and `stage_status` to `completed`;
- `blocked`: at least one task is `blocked` or `needs-user-review`; keep discovery `status: active` and set `stage_status: blocked`.

Run final relevant tests, lint/build, task/ledger validation, report validation against Git, UTF-8/no-BOM checks, and `git diff --check`. A blocked checkpoint may be committed and pushed for safe resumption but is not ready for PR or merge.

## Output

Report review ID/status, user decisions, completed/superseded/rejected/blocked counts, execution waves, changed files, commands/results, ledger events, commits, push state, and unresolved decisions. Point to `corrections-execution.md` and `tasks.md`. When completed, state that the branch is ready for user-authorized PR creation; never open or merge it implicitly.

## Guards

- Never infer approval from invocation, silence, prior recommendation, or risk label.
- Never edit task contributions or existing ledger events.
- Never complete a task without `accepted -> in-progress -> completed` evidence.
- Never execute a dependency before its prerequisite is resolved.
- Never expand task scope silently or combine unrelated opportunistic fixes.
- Never use destructive Git recovery to hide a failed wave.
- Never contact or mutate production/shared systems without separate explicit authority.
- Never close the review with accepted, in-progress, blocked, or needs-user-review tasks.
- Never create a PR, merge, delete the branch, or modify `main` without explicit authorization.
