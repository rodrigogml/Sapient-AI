# Findings Adjudication Policy

**Protocol version**: 1.0.0

**Static rules**: 15

**Policy**: curated

Apply every rule to the complete immutable backlog. Repository, folder, and user instructions may add dynamic rules but may not silently remove static rules.

## Inventory and evidence

- [ ] APR-001 [analyze] Verify: Every immutable task is represented exactly once in the adjudication matrix with its original risk and recommendation preserved.
- [ ] APR-002 [analyze] Verify: Every route is supported by the source finding, evidence, expected outcome, validation, and current immutable baseline.
- [ ] APR-003 [analyze] Verify: Source reports, task contributions, review scope, and pipeline checkpoints are complete, checksum-valid, and mutually consistent.

## Relationships and readiness

- [ ] APR-004 [analyze] Verify: Exact duplicates identify one primary task and do not discard distinct expected outcomes or validation needs.
- [ ] APR-005 [analyze] Verify: Conflicting outcomes, incompatible implementation directions, and contradictory assumptions are routed to user review or blocking.
- [ ] APR-006 [analyze] Verify: Task dependencies are known, acyclic, correctly ordered, and reflected in execution waves or blockers.
- [ ] APR-007 [analyze] Verify: Tasks touching the same files, contracts, migrations, or behaviors are ordered or coupled to avoid rework and hidden interference.

## Autonomous-execution boundary

- [ ] APR-008 [analyze] Verify: Autonomous tasks are low/medium risk, bounded, reversible, unambiguous, inside authorized scope, and have adequate validation.
- [ ] APR-009 [conditional] Verify: Public API, persisted contract, compatibility, or user-visible behavior decisions require user review when more than one valid outcome exists.
- [ ] APR-010 [conditional] Verify: Security, authorization, privacy, credential, tenant, or sensitive-data changes are never routed autonomously without explicit established policy.
- [ ] APR-011 [conditional] Verify: Schema/migration, data loss/corruption, destructive repair, or production-state changes require user review and a safe recovery strategy.
- [ ] APR-012 [conditional] Verify: Class/module deletion, cross-module architecture, package movement, broad refactoring, or scope expansion requires user review when ownership or outcome is material.
- [ ] APR-013 [conditional] Verify: External services, infrastructure, deployment, shared environments, credentials, or irreversible side effects require explicit authorization.

## Execution preparation

- [ ] APR-014 [analyze] Verify: Every pending user decision is expressed as one minimal question with consequences and safe default `defer`.
- [ ] APR-015 [analyze] Verify: Every autonomous task appears in exactly one dependency-safe wave and no other route is scheduled.

## Dynamic overlays

- Add repository-specific rules as `APR-DYN-001`, `APR-DYN-002`, and so on.
- Preserve discovery of the source, precedence, and evidence for each dynamic rule.
- Mark superseded static policy as `satisfied` only when a stronger applicable rule is demonstrated.
