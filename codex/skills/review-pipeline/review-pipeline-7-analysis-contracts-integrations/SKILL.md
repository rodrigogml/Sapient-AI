---
name: review-pipeline-7-analysis-contracts-integrations
description: Analyze contracts and integration boundaries intersecting an active review-pipeline scope across layers, modules, APIs, persistence, configuration, events, files, queues, and external services; inventory producers and consumers; verify data shape, validation, errors, security context, transactions, idempotency, resilience, compatibility, observability, documentation, and test alignment; append immutable CI tasks for mismatches; publish analysis-contracts-integrations.md; and checkpoint the review branch. Use after review-pipeline-6-quality-tests, including when the stage must be recorded as not applicable. Do not use to modify code, contracts, schemas, configuration, tests, documentation, external systems, or final task decisions.
---

# Review Pipeline - 7. Analysis Contracts and Integrations

## Objective

Trace every meaningful boundary intersecting the immutable review scope and determine whether producers, consumers, transformations, failures, and operational behavior agree. Record evidence and defer all corrections; this stage never changes project artifacts.

## Resources

Define `<skill-dir>` as this skill directory and `<pipeline-dir>` as its parent.

- Validate `<pipeline-dir>/shared/pipeline.json` with `shared/scripts/review_pipeline.py`; resolve this stage, predecessor, report, and task prefix from the registry.
- Read `references/contracts-integrations-checklist.md` completely before reviewing.
- Use `templates/analysis-contracts-integrations.md` for the report.
- Use `<pipeline-dir>/shared/references/tasks-contract.md`, `shared/templates/stage-fragment.md`, and `shared/scripts/review_tasks.py` for `tasks.md`.
- Use `scripts/validate_contracts_integrations_review.py` for the checklist and final artifacts.

## Preconditions

1. Require a clean synchronized `review-YYYYMMDD_XXX` worktree with matching upstream.
2. Require matching active discovery, immutable baseline/scope, and discovery pipeline versions equal to the validated registry.
3. Require the registry predecessor completed and its checksum-valid task contribution before this stage.
4. Read all earlier reports and tasks. Reuse an earlier immutable task reference when it fully captures an identical mismatch; never create a duplicate merely to own the finding.
5. Route every language, framework, database, security, and project instruction applicable to the discovered boundaries. Add requirements absent from the curated baseline as dynamic overlays.

If the report and registry-defined task contribution already validate, report the stage as complete without modification or another commit.

## Applicability

Treat a boundary as a point where data, control, identity, state, or failure semantics cross between layers, modules, processes, schemas, protocols, files, queues, commands, public contracts, or external dependencies. Supporting files outside scope are evidence only.

Mark the stage `not-applicable` only when the included scope has no such boundary and exposes no data/error/configuration contract. Missing contract declarations or missing integration safeguards are applicable findings, not reasons for `not-applicable`.

## Execution

### 1. Build the boundary inventory

Trace calls and data flow outward and inward from each included entry point. Assign sequential `IB-001` IDs and record:

- boundary type and direction;
- producer/owner and consumer;
- contract evidence and source of truth;
- transformations between transport, domain, persistence, and presentation forms;
- success, validation, error, retry, timeout, transaction, security, and observability behavior.

Inspect supporting DTOs/VOs, schemas, serializers, controllers, facades, services, repositories, adapters, clients, configuration models, migrations, documentation, and tests only as necessary to close the trace. Never expand the mutable scope.

### 2. Classify each boundary

Use one result:

- `aligned`: producer, consumer, transformations, and failure semantics agree;
- `partial`: evidence exists but an important dimension is unspecified or weak;
- `mismatch`: concrete producer/consumer or implementation/contract disagreement exists;
- `blocked`: evidence or safe tooling cannot establish the boundary behavior.

Every `partial`, `mismatch`, or `blocked` boundary must reference a new CI task or an exact earlier task. Do not call a boundary aligned merely because code compiles or a happy-path test passes.

### 3. Execute the checklist

Apply every static `CIR` rule and dynamic overlay. Use:

- `compliant`: evidence confirms the rule;
- `tasked`: one or more new CI tasks cover the finding;
- `not-applicable`: the rule does not apply, was superseded, or is exactly covered by an earlier immutable task;
- `blocked`: evidence is insufficient and a CI task records the remaining analysis/correction.

The `fixed` status is forbidden. Never edit code, schemas, migrations, configuration, tests, snapshots, fixtures, or documentation.

### 4. Validate safely

Prefer static trace, existing contract/schema validators, compilation, and already configured read-only tests. Do not install tools, start infrastructure, use credentials, call real/shared services, publish messages, execute migrations, mutate databases, or replay production data. Record skipped unsafe validation with its reason.

Redact secrets, tokens, credentials, private URLs, personal/protected data, tenant identifiers, and production payloads. Record only paths, symbols, public schema names, configuration keys, sanitized shapes, and status/error identifiers.

### 5. Append immutable tasks

Append the registry-defined `CI` contribution using sequential IDs or `_No deferred tasks._`. Each task must name affected producers/consumers, observable mismatch, expected contract, compatibility risk, dependencies, and safe validation.

Recommend `user-review-candidate` for public API/schema/event changes, compatibility/versioning decisions, security/identity behavior, cross-service coordination, data migration, transaction redesign, or new infrastructure. Use `autonomous-candidate` only when the authoritative contract and correction are unambiguous and local.

### 6. Finalize the checkpoint

1. Update only `updated_at`, `current_stage`, and `stage_status` in discovery.
2. Validate registry/version, 20 static rows, dynamic rows, boundary counts, task references, predecessor contribution, and all task checksums.
3. Confirm `fixed_count` is zero and no project artifact changed.
4. Confirm evidence is sanitized and no external system was contacted or mutated.
5. Confirm a `not-applicable` stage contains no boundaries, validation commands, or CI tasks.
6. Commit only report, discovery checkpoint, and task contribution with `Analyze contracts and integrations for <ID>`.
7. Push the existing review branch and confirm a clean synchronized worktree.

## Output

Report review ID, project roots, scoped/evidence files, boundary counts, mismatches, safe validations, CI tasks, commit, and push. Point to `analysis-contracts-integrations.md` and `tasks.md`. Resolve the next implemented stage from the registry; report none when absent.

## Guards

- Never change discovery baseline or scope.
- Never modify project code, contracts, schemas, migrations, configuration, tests, fixtures, snapshots, or documentation.
- Never contact or mutate real/shared external systems.
- Never expose protected configuration, identity, tenant, or payload values.
- Never infer compatibility from compilation or happy-path success alone.
- Never duplicate an earlier task that fully captures the same mismatch.
- Never edit earlier task contributions.
- Never commit when registry, validation, scope, checksum, or sanitization fails.
