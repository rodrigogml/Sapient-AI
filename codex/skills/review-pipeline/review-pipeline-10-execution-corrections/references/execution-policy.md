# Review Correction Execution Policy

**Protocol version**: 1.0.0

**Static rules**: 18

## Authorization and integrity

- [ ] EXR-001 [analyze] Verify: Registry, discovery, adjudication report, source hashes, task contributions, ledger checksums, branch, upstream, and execution base are consistent before changes.
- [ ] EXR-002 [analyze] Verify: Every adjudication question received an explicit per-task user decision before any project artifact changed.
- [ ] EXR-003 [analyze] Verify: Autonomous acceptance follows adjudication; sensitive, high/critical, or user-review work has explicit user authorization and constraints.
- [ ] EXR-004 [analyze] Verify: Task contributions and prior ledger events remain byte-for-byte immutable and every new event follows an allowed transition.

## Scope and implementation

- [ ] EXR-005 [analyze] Verify: Each change is necessary for an accepted task, stays within task files or a justified directly required dependency, and avoids opportunistic work.
- [ ] EXR-006 [analyze] Verify: Applicable repository, folder, language, framework, database, security, documentation, and interaction-surface instructions were read before editing.
- [ ] EXR-007 [conditional] Verify: Technical claims about runtime, types, payloads, schema, symbols, versions, or failures were tested empirically with retained evidence.
- [ ] EXR-008 [analyze] Verify: The implementation is the smallest complete correction, preserves encoding and project patterns, and contains no unjustified TODO or partial behavior.
- [ ] EXR-009 [conditional] Verify: Emergent root-cause, contract, security, migration, destructive, external, or scope drift stopped execution and produced a blocker instead of silent expansion.

## Ordering and validation

- [ ] EXR-010 [analyze] Verify: Execution waves are dependency-safe; overlapping or coupled changes have deterministic ordering and failed prerequisites do not release dependents.
- [ ] EXR-011 [analyze] Verify: Every completed task satisfies its expected outcome and task-specific validation with actual command/result evidence.
- [ ] EXR-012 [conditional] Verify: Tests were created or updated for changed behavior, relevant existing tests passed, and omitted tests have a concrete justification.
- [ ] EXR-013 [conditional] Verify: Applicable lint, compile, build, coverage, documentation, interface, accessibility, and integration checks passed or have a disclosed blocker.
- [ ] EXR-014 [analyze] Verify: Final regression validation covers the combined changes and distinguishes pre-existing failures from introduced regressions.

## Safety and closure

- [ ] EXR-015 [conditional] Verify: Destructive data, external service, infrastructure, deployment, credential, message, push, PR, merge, or production actions have separate explicit authorization.
- [ ] EXR-016 [analyze] Verify: Changed files, task result rows, execution waves, ledger events, validations, and Git diff are mutually consistent.
- [ ] EXR-017 [analyze] Verify: Completed, superseded, rejected, blocked, and pending counts match the latest ledger state; no task is omitted.
- [ ] EXR-018 [analyze] Verify: The review closes only with terminal completed/superseded/rejected tasks; otherwise it remains active and blocked with an actionable handoff.

## Dynamic overlays

- Add applicable repository rules as `EXR-DYN-001`, `EXR-DYN-002`, and so on.
- Record the source and evidence for every dynamic rule.
- Dynamic rules may strengthen but never weaken authorization, integrity, validation, or closure gates.
