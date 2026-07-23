---
name: review-pipeline-8-analysis-behavior-bugs
description: Investigate behavioral bug candidates in executable code within an active review-pipeline scope by tracing states, invariants, failure paths, partial effects, concurrency, transactions, retries, time, numeric boundaries, collections, caches, persistence, authorization, configuration, external failures, async behavior, and termination; reproduce only with safe local read-only or disposable techniques; classify evidence, severity, and confidence; append immutable BG tasks; publish analysis-behavior-bugs.md; and checkpoint the review branch. Use after review-pipeline-7-analysis-contracts-integrations, including when the stage must be recorded as not applicable. Do not use to fix bugs, change tests or code, exploit external systems, mutate data, install tooling, or make final adjudication decisions.
---

# Review Pipeline - 8. Analysis Behavioral Bugs

## Objective

Find defects that can produce incorrect observable behavior, corrupted state, security-impacting logic, or operational failure. Build explicit hypotheses, trace them through the immutable scope, attempt only safe reproduction, and defer all corrections.

## Resources

Define `<skill-dir>` as this skill directory and `<pipeline-dir>` as its parent.

- Validate `<pipeline-dir>/shared/pipeline.json` with `shared/scripts/review_pipeline.py`; resolve this stage, predecessor, report, and task prefix from the registry.
- Read `references/behavior-bugs-checklist.md` completely before investigating.
- Use `templates/analysis-behavior-bugs.md` for the report.
- Use `<pipeline-dir>/shared/references/tasks-contract.md`, `shared/templates/stage-fragment.md`, and `shared/scripts/review_tasks.py` for `tasks.md`.
- Use `scripts/validate_behavior_bugs_review.py` for checklist and artifact validation.

## Preconditions

1. Require a clean synchronized `review-YYYYMMDD_XXX` worktree with matching upstream.
2. Require matching active discovery, immutable baseline/scope, and discovery pipeline versions equal to the validated registry.
3. Require the registry predecessor completed and its checksum-valid task contribution before this stage.
4. Read earlier reports and tasks. Reference an exact earlier task instead of duplicating a previously established defect.
5. Route applicable project, language, framework, database, security, and runtime instructions. Add missing requirements as dynamic overlays.

If the report and registry-defined task contribution already validate, report the stage as complete without modification or another commit.

## Applicability

Apply when included code, scripts, queries, templates, runtime configuration, or contracts execute or influence behavior. Mark `not-applicable` only when the immutable scope has no executable or runtime behavior. Missing tests, unavailable reproduction, or uncertain behavior are not reasons for `not-applicable`.

## Execution

### 1. Model behavior and invariants

Identify entry points, inputs, outputs, states, invariants, side effects, persistence, external calls, authorization context, timing, concurrency, and failure outcomes. Trace normal and abnormal paths across supporting files without expanding mutable scope.

Use earlier behavior, contract, documentation, and test matrices as starting evidence, not as proof that implementation is correct.

### 2. Form and test hypotheses

Create a candidate only when a concrete trigger and observable impact can be stated. Assign sequential `BF-001` IDs. For each candidate record:

- symptom and trigger/preconditions;
- affected invariant or expected contract;
- impact and severity;
- exact static trace or safe reproduction evidence;
- confidence and unresolved assumptions;
- task or dismissal rationale.

Prefer existing focused tests, static traces, compilation, and disposable in-memory/local reproductions. Temporary reproduction artifacts must live outside the reviewed repository and be removed afterward.

Never install tools, change code/tests/configuration, start infrastructure, use credentials, contact real/shared services, mutate a database, publish messages, replay protected data, or exploit a vulnerability. Do not run a reproduction whose worst-case effect is not bounded and reversible.

### 3. Classify candidates

- `confirmed`: deterministic code path, failing existing test, or safe reproduction proves the defect;
- `probable`: coherent trace and impact exist, but safe reproduction or one material premise is unavailable;
- `dismissed`: evidence disproves the hypothesis; record why to avoid rediscovery;
- `blocked`: required evidence/tooling is unavailable or unsafe to obtain.

Every `confirmed`, `probable`, or `blocked` candidate must reference a new BG task or an exact earlier task. A `dismissed` candidate must not reference a new BG task.

Severity reflects impact if triggered: `low`, `medium`, `high`, or `critical`. Confidence reflects evidence strength: `low`, `medium`, or `high`. Never inflate severity because reproduction is difficult, nor confidence because impact is severe.

### 4. Execute the checklist

Apply every static `BAR` rule and dynamic overlay. Use:

- `compliant`: inspected evidence provides reasonable assurance for this bug class;
- `tasked`: one or more new BG tasks cover a defect;
- `not-applicable`: the bug class does not apply, was superseded, or is exactly covered by an earlier immutable task;
- `blocked`: investigation is incomplete and a BG task records the remaining work.

The `fixed` status is forbidden. Never modify project artifacts.

### 5. Append immutable tasks

Append the registry-defined `BG` contribution with sequential IDs or `_No deferred tasks._`. Each task must contain trigger, observable impact, evidence/confidence, expected invariant, risk, dependencies, and safe validation or reproduction.

Recommend `user-review-candidate` for high/critical impact, security or authorization behavior, possible data loss/corruption, concurrency/transaction redesign, public contract decisions, production-only reproduction, or destructive repair. Use `autonomous-candidate` only for well-proven, bounded defects with an unambiguous expected outcome.

### 6. Finalize the checkpoint

1. Update only `updated_at`, `current_stage`, and `stage_status` in discovery.
2. Validate registry/version, 24 static rows, dynamic rows, candidate counts, severity/confidence values, task references, predecessor contribution, and all task checksums.
3. Confirm `fixed_count` is zero and no project artifact changed.
4. Confirm all reproduction was bounded, local/disposable, sanitized, and left no artifact.
5. Confirm a `not-applicable` stage contains no candidates, reproduction commands, or BG tasks.
6. Commit only report, discovery checkpoint, and task contribution with `Analyze behavioral bugs for <ID>`.
7. Push the existing review branch and confirm a clean synchronized worktree.

## Output

Report review ID, scoped/evidence files, candidate classifications, severity/confidence, safe reproduction, BG tasks, validation, commit, and push. Point to `analysis-behavior-bugs.md` and `tasks.md`. Resolve the next implemented stage from the registry; report none when absent.

## Guards

- Never change discovery baseline or scope.
- Never fix code, tests, schemas, migrations, configuration, fixtures, snapshots, or documentation.
- Never contact or mutate real/shared systems or protected data.
- Never claim a confirmed bug without a deterministic trace or safe reproduction.
- Never omit a concrete trigger and observable impact for an active candidate.
- Never duplicate an earlier task that fully captures the defect.
- Never edit earlier task contributions.
- Never commit when registry, validation, scope, checksum, cleanup, or sanitization fails.
