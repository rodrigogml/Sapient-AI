---
name: review-pipeline-6-quality-tests
description: Audit behavioral test quality for executable code in an active review-pipeline scope by mapping observable behaviors to existing unit, integration, and system tests; run safe preconfigured test and coverage commands; evaluate relevant flows, boundaries, determinism, independence, clarity, regression protection, and coverage evidence; append immutable QT tasks for every gap; publish quality-tests.md; and checkpoint the review branch. Use after review-pipeline-5-rules-documentation, including when the stage must be recorded as not applicable. Do not use to create or modify tests, install tooling, change coverage configuration, run environment-dependent infrastructure, fix production code, or adjudicate final tasks.
---

# Review Pipeline - 6. Quality Tests

## Objective

Assess whether existing tests protect the observable behavior of the immutable review scope. Build a behavior-to-test matrix, execute only safe project-provided validation, and defer every missing, weak, flaky, misleading, or unverifiable test concern without changing project code or tests.

## Resources

Define `<skill-dir>` as this skill directory and `<pipeline-dir>` as its parent.

- Validate `<pipeline-dir>/shared/pipeline.json` with `shared/scripts/review_pipeline.py`; resolve this stage, predecessor, report, and task prefix from the registry.
- Read `references/test-quality-checklist.md` completely before reviewing.
- Use `templates/quality-tests.md` for the report.
- Use `<pipeline-dir>/shared/references/tasks-contract.md`, `shared/templates/stage-fragment.md`, and `shared/scripts/review_tasks.py` for `tasks.md`.
- Use `scripts/validate_test_quality_review.py` for checklist drift and final artifacts.

## Preconditions

1. Require a clean synchronized `review-YYYYMMDD_XXX` worktree with matching upstream.
2. Require matching active discovery, immutable baseline/scope, and discovery pipeline versions equal to the validated registry.
3. Require the registry predecessor completed and its checksum-valid task contribution before this stage.
4. Validate the embedded checklist against the `Testes` section of the applicable user instruction source with explicit allow-drift mode. Treat language, framework, and project test rules as dynamic overlays.
5. Read preceding review reports and tasks to avoid duplicating an identical finding. Cite an earlier task and mark the corresponding quality check `not-applicable` when that exact issue is already fully represented.

If the report and registry-defined task contribution already validate, report the stage as complete without modification or another commit.

## Applicability and rules

Always audit whether the immutable scope contains executable behavior. Mark the stage `not-applicable` only when the included scope contains no executable code, runtime configuration with behavioral effect, query, script, migration, template logic, or public/internal contract whose behavior can be tested. Missing tests or missing test infrastructure are applicable findings.

Build the effective rule set in instruction-precedence order from active conversation instructions, applicable `AGENTS.md`, routed language/framework agents, and the embedded QTR baseline. Record additions or changes as `QTR-DYN-NNN`; mark removed, superseded, or exactly pre-tasked static rules `not-applicable` with evidence.

## Execution

### 1. Build the behavior inventory

Derive externally observable behaviors from included code and supporting contracts. Record normal flows, invalid/null inputs, boundaries, errors, state transitions, side effects, integration boundaries, permissions, concurrency/time sensitivity, and regression-sensitive cases when applicable. Use supporting files only as evidence; never expand mutable scope.

Create sequential `B-001` matrix entries. Do not infer that a method, line, or class is a behavior merely to inflate counts.

### 2. Map existing tests

Locate relevant unit, integration, contract, component, end-to-end, schema, or system tests. For each behavior, classify:

- `covered`: assertions exercise the observable contract and meaningful outcome;
- `partial`: a test touches the path but omits an important outcome, variation, or assertion;
- `uncovered`: no credible test protects the behavior;
- `blocked`: available evidence cannot establish coverage or execute the relevant test.

Inspect assertions, fixtures, mocks, disabled/ignored tests, parameterization, cleanup, shared state, time/randomness, retries, external dependencies, and exception handling. File names and line coverage alone do not prove behavioral coverage.

### 3. Run safe validation

Use commands already documented or configured by the repository. Prefer the narrowest relevant test target, then the existing broader unit suite when proportionate. Run an existing coverage command only when already configured.

Never install dependencies or plugins, modify build/coverage configuration, update snapshots/golden files, start infrastructure, use credentials, contact production/shared services, or run destructive/data-mutating tests. Skip unsafe integration commands and record the limitation. Do not repeatedly run expensive suites merely to search for flakiness; repeat a narrow suspicious test only when cheap and isolated.

Treat coverage percentages as evidence, not a substitute for behavior mapping. Record unavailable coverage honestly; never manufacture or estimate a percentage.

### 4. Execute every checklist row

Use exactly one result per static and dynamic rule:

- `compliant`: evidence confirms the rule;
- `tasked`: one or more immutable QT tasks cover the finding;
- `not-applicable`: the rule does not apply, was superseded, or is exactly covered by an earlier immutable task;
- `blocked`: evidence/tooling was insufficient and a QT task records remaining work.

The `fixed` status is forbidden in this stage. Never change project code, tests, snapshots, fixtures, build files, or configuration.

### 5. Append immutable tasks

Create one or more tasks for every `partial`, `uncovered`, or `blocked` behavior unless an earlier task already covers the exact gap. Create tasks for weak assertions, false positives, nondeterminism, shared-state leakage, unrealistic mocking, unsafe test dependencies, misleading coverage, or missing test infrastructure.

Append a fragment with the registry-defined stage and prefix. Use sequential `QT-001` IDs or `_No deferred tasks._`. Never edit earlier blocks. Recommend `user-review-candidate` for tests requiring contract decisions, production-like data, new infrastructure, security-sensitive scenarios, or material build/coverage changes; otherwise use `autonomous-candidate` when the expected behavior is already explicit.

### 6. Finalize the checkpoint

1. Update only `updated_at`, `current_stage`, and `stage_status` in discovery.
2. Validate registry/version, six static rows, dynamic rows, matrix counts, QT references, predecessor contribution, and all task checksums.
3. Confirm `fixed_count` is zero and no project/test/build/configuration file changed.
4. Confirm commands used no credentials, protected values, shared services, or persistent infrastructure.
5. Confirm a `not-applicable` stage contains no behaviors, project changes, or QT tasks.
6. Commit only the report, discovery checkpoint, and tasks contribution with `Review test quality for <ID>`.
7. Push the existing review branch and confirm a clean synchronized worktree.

## Output

Report review ID, project roots, scoped code, relevant tests, behavior coverage counts, commands/results, coverage evidence, QT tasks, validation, commit, and push. Point to `quality-tests.md` and `tasks.md`. Resolve the next implemented stage from the registry; report none when absent.

## Guards

- Never change discovery baseline or scope.
- Never create, edit, delete, rename, or regenerate tests in this stage.
- Never change production code, build files, snapshots, fixtures, or coverage settings.
- Never install test tooling or dependencies.
- Never equate test execution or line coverage with behavioral adequacy.
- Never mark missing tests or infrastructure as `not-applicable` when executable behavior exists.
- Never expose credentials, private endpoints, protected data, or secret configuration.
- Never edit earlier task contributions.
- Never commit when registry, validation, scope, checksum, or sanitization fails.
