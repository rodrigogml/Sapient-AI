---
name: review-pipeline-9-planning-findings-adjudication
description: Consolidate and adjudicate every immutable task produced by an active review pipeline, verify source reports and task checksums, detect duplicates, conflicts, dependencies, scope overlap, and unsafe execution, route each task to autonomous execution, user review, supersession, rejection, or blocking, prepare dependency-safe execution waves and explicit user questions, publish findings-adjudication.md, and checkpoint the review branch. Use after review-pipeline-8-analysis-behavior-bugs and before any review correction is implemented. Do not use to change project artifacts, create or rewrite findings, modify tasks.md or its executor ledger, infer user approval, or execute corrections.
---

# Review Pipeline - 9. Planning Findings Adjudication

## Objective

Turn the complete immutable review backlog into a safe execution decision. Cover every task exactly once, preserve original findings, separate bounded autonomous work from decisions requiring the user, and order only currently autonomous work.

## Resources

Define `<skill-dir>` as this skill directory and `<pipeline-dir>` as its parent.

- Validate `<pipeline-dir>/shared/pipeline.json` and resolve this stage and predecessor from the registry.
- Read `references/adjudication-policy.md` completely before classifying tasks.
- Use `templates/findings-adjudication.md` for the report.
- Validate `tasks.md` with `shared/scripts/review_tasks.py`; do not modify it.
- Use `scripts/validate_findings_adjudication.py` for the policy and final artifact validation.

## Preconditions

1. Require a clean synchronized `review-YYYYMMDD_XXX` branch and matching discovery.
2. Require every earlier implemented checkpoint completed, every expected report present, and all task-contributing stage blocks present in registry order.
3. Require discovery pipeline versions equal to the validated registry and preserve baseline and scope.
4. Hash every source report and the immutable task contributions before analysis.
5. Read all source reports and every task field. A stage recommendation is evidence, not final authorization.
6. Require an untouched executor ledger containing only `_No adjudication events._`; this stage must precede execution.

If this report already validates against unchanged reports and task contributions, report the stage as complete without modification or another commit.

## Execution

### 1. Build the complete task inventory

Map each task to its stage, rules, files, finding, evidence, expected outcome, risk, recommendation, validation, dependencies, and origin. Cover every task exactly once, including tasks that will not execute.

Do not create a replacement task, edit an earlier contribution, or append to the executor ledger. If a source artifact is invalid or incomplete, stop before checkpointing.

### 2. Reconcile relationships and dependencies

Compare tasks by root cause, affected files/contracts, expected outcome, validation, and ordering constraints. Record sequential `REL-001` relationships for:

- `duplicate`: one task fully subsumes another;
- `conflict`: outcomes or implementation directions cannot both hold;
- `dependency`: execution order or a missing prerequisite changes readiness;
- `coupled`: tasks should be considered together but remain independently necessary.

Never call tasks duplicates merely because they touch the same file. A superseded task must point to one non-superseded primary task in a duplicate relationship.

### 3. Assign one route per task

Use exactly one route:

- `autonomous`: bounded, reversible, unambiguous, low/medium risk, inside scope, with adequate validation and no sensitive decision;
- `user-review`: a material choice or explicit authorization is required;
- `superseded`: an identified primary task fully covers the finding;
- `rejected`: evidence proves the task invalid, obsolete, or already satisfied at the immutable baseline;
- `blocked`: execution cannot be planned safely because a dependency, conflict, evidence, or capability is unresolved.

Never route high/critical risk or an original `user-review-candidate` to `autonomous`. Never infer approval. Every `user-review` task keeps approval `pending-user`; its safe default is `defer`.

Use `rejected` only with decisive evidence. When reasonable outcomes differ, route to `user-review`; when evidence is unavailable, route to `blocked`.

### 4. Apply the policy checklist

Apply all 15 static `APR` rules and any dynamic repository overlays. Use `satisfied`, `user-review`, or `blocked`. Every non-satisfied policy row must reference affected task IDs or a concrete artifact-level blocker.

### 5. Prepare questions and execution waves

Create one sequential `Q-NNN` question for every `user-review` task. Ask for the minimum decision that removes ambiguity, state consequences, and use `defer` as the safe default.

Create sequential `W-NNN` waves containing every `autonomous` task exactly once. Respect task dependencies and place overlapping or coupled changes in a deterministic order. A wave may depend only on an earlier wave. Do not schedule pending-user, superseded, rejected, or blocked tasks.

If there are no autonomous tasks, record no waves. If there are no user-review tasks, record no questions.

### 6. Finalize the checkpoint

1. Render `findings-adjudication.md` with source hashes, complete task matrix, relationships, policy checklist, questions, and waves.
2. Update only `updated_at`, `current_stage`, and `stage_status` in discovery.
3. Validate source hashes, task contribution hash, exact task coverage, routes, approvals, relationships, questions, wave coverage/order, counts, and `fixed_count: 0`.
4. Confirm `tasks.md`, prior reports, project code, tests, schema, configuration, fixtures, and documentation are unchanged.
5. Commit only the report and discovery checkpoint with `Adjudicate review findings for <ID>`.
6. Push the existing review branch and confirm a clean synchronized worktree.

## Output

Report review ID, source/task counts, each route count, relationships, pending user questions, autonomous waves, validation, commit, and push. Point to `findings-adjudication.md` and `tasks.md`. Resolve the next implemented stage from the registry.

## Guards

- Never modify `tasks.md` or its executor ledger in this stage.
- Never change or implement project artifacts.
- Never invent user approval or silently downgrade a sensitive task.
- Never omit, merge, or rewrite an original task.
- Never schedule a task whose route is not `autonomous`.
- Never supersede without an exact primary task and duplicate relationship.
- Never reject based only on preference, effort, or uncertainty.
- Never checkpoint with stale hashes, incomplete coverage, unresolved placeholders, or failed validation.
