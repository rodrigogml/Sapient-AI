---
name: review-pipeline-3-rules-java-spring-boot
description: Review Spring Boot projects intersecting an active review-pipeline scope against applicable repository structure, Maven, configuration, package architecture, layer access, transaction, persistence, REST, testing, and i18n rules; apply only validated low-risk local fixes, append immutable RS tasks for complex findings, publish a rules-java-spring-boot report, and checkpoint the review branch. Use after review-pipeline-2-rules-java-code, including when the Spring Boot stage must be recorded as not applicable. Do not use for generic Java writing rules, non-Spring projects, broad refactoring execution, database schema review, or final task adjudication.
---

# Review Pipeline - 3. Rules Java Spring Boot

## Objective

Execute the Spring Boot rules-compliance stage for the active review scope. Inspect the containing Spring project as supporting evidence without expanding the immutable review scope. Correct only safe local violations and defer architectural, behavioral, cross-file, or uncertain work to the shared review backlog.

## Resources

Define `<skill-dir>` as this skill directory and `<pipeline-dir>` as its parent.

- Read `references/java-spring-boot-checklist.md` completely before reviewing.
- Validate `<pipeline-dir>/shared/pipeline.json` with `shared/scripts/review_pipeline.py` and resolve this stage, its predecessor, and successor from the registry.
- Use `templates/rules-java-spring-boot.md` for the report.
- Use `<pipeline-dir>/shared/references/tasks-contract.md`, `shared/templates/stage-fragment.md`, and `shared/scripts/review_tasks.py` for `tasks.md`.
- Use `scripts/validate_spring_review.py` to validate the checklist and final artifacts.

## Preconditions

1. Require a clean synchronized worktree on `review-YYYYMMDD_XXX` with matching upstream.
2. Require `reviews/<ID>/discovery.md` with matching ID, branch, baseline, and immutable scope.
3. Require the registry-resolved predecessor completed. When it contributes tasks, require its registry-defined prefix in checksum-valid `tasks.md` before starting.
4. Require discovery pipeline versions to match the current registry; stop on drift instead of silently changing the cycle contract.
5. Read the immutable `included_paths`, `scope_roots`, and `baseline_commit`; never expand or rewrite them.
6. Validate the embedded checklist against the routed Spring agent with explicit allow-drift mode. Convert changed rules into overlays rather than bypassing review.

If `rules-java-spring-boot.md` and the `RS` contribution already validate, report the stage as already complete without modifying or recommitting it.

## Applicable rules

Build the effective rule set in instruction-precedence order from:

1. active conversation instructions;
2. applicable `AGENTS.md` files from repository root to closest scope;
3. the first routed `AGENTS-JAVA-SPRING-BOOT.md` found in repository root, `.agents`, or user Codex directory;
4. the embedded JSR baseline.

Compare the routed agent hash and bullet rules with the baseline. Record additions or changes as `JSR-DYN-NNN`; mark removed or superseded static checks `not-applicable` with the reason.

Treat a scope as Spring Boot when an included file belongs to a project whose build or source provides concrete Spring Boot evidence, such as a Boot Maven plugin/dependency or `@SpringBootApplication`. A non-Maven Spring Boot project remains applicable: record the Maven-structure divergence instead of declaring it not applicable. Read ancestor build, package, configuration, resource, documentation, and test files only as needed for evidence.

## Execution

### 1. Map projects and evidence

Identify every Spring Boot project root intersecting the included paths. Record project roots, scoped files, supporting evidence files, detection evidence, rule sources, hashes, and available validation commands.

Never record values from `application.properties`, environment files, credentials, URLs, tokens, or secrets. Record only paths, key names, ordering, presence/absence, and redacted evidence. Do not add or force-read ignored local configuration solely for the review.

If no included path belongs to a detected Spring Boot project, mark the report `not-applicable`, mark all static rows `not-applicable`, append an empty `RS` contribution, advance the checkpoint, commit, and push without changing project files.

### 2. Execute every checklist row

Use one status per JSR rule:

- `compliant`: evidence confirms the rule;
- `fixed`: a safe correction was applied and validated;
- `tasked`: one or more immutable RS tasks were created;
- `not-applicable`: the rule does not apply or was superseded;
- `blocked`: evidence or tooling was insufficient; create a task when work remains.

Do not infer architectural compliance from package names alone. Inspect imports, dependencies, annotations, method signatures, request/response types, transaction boundaries, persistence access, configuration binding, and resource usage as applicable.

### 3. Decide direct fix versus task

Apply a direct fix only when it is local, mechanical, reversible, behavior-neutral, inside `included_paths`, and covered by available validation. Typical candidates are adding an exact ignore entry, correcting a harmless documentation location/reference, or synchronizing non-sensitive model comments/order without changing values.

Always create an RS task for package/class moves, layer or responsibility changes, public paths/contracts, DTO/VO/entity conversion, transaction changes, repository signatures, configuration binding, dependency/build changes, i18n extraction, creation/deletion of files or classes, database implications, or any change spanning scope files. Do not create tests or database changes in this stage.

The checklist classification is an upper bound. Any uncertainty becomes a task. A finding requiring `AGENTS-DATABASE.md` must cite that dependency and remain deferred.

### 4. Validate direct fixes

Apply isolated patches and run the narrowest relevant check, followed by detected build/test validation when project code or configuration changed. If validation fails, reverse only the stage-owned patch after proving the reverse target; never use reset, checkout, clean, stash, or broad restore. Convert the finding to a task. Stop without committing if safe reversal cannot be proven.

### 5. Append immutable tasks

Append a temporary fragment through:

```text
review_tasks.py append --stage review-pipeline-3-rules-java-spring-boot --prefix RS
```

Use sequential `RS-001` IDs or the exact `_No deferred tasks._` marker. Never edit the `RJ` block or any earlier contribution. Recommendations remain candidates for the future executor.

### 6. Finalize the checkpoint

1. Update only `updated_at`, `current_stage`, and `stage_status` in discovery.
2. Validate the pipeline registry/version, 85 static rows, dynamic rows, counts, RS references, predecessor contribution, and task checksums; pass `--registry <pipeline-dir>/shared/pipeline.json` to the report validator.
3. Confirm direct changes are inside immutable scope and contain no secret values in review artifacts.
4. Confirm a not-applicable stage changed no project files.
5. Commit stage-owned changes with `Review Spring Boot rules for <ID>`.
6. Push the existing review branch and confirm a clean synchronized worktree.

## Output

Report the review ID, Spring roots, files/evidence checked, result counts, direct fixes, RS tasks, validations, commit, and push result. Point to `rules-java-spring-boot.md` and `tasks.md`. Use `review_pipeline.py next` and indicate a next step only when the registry returns one.

## Guards

- Never change discovery baseline or scope.
- Never expose configuration values or secrets in artifacts or output.
- Never apply Spring rules to a project without Spring Boot evidence.
- Never edit an earlier task contribution or original finding.
- Never implement architecture, persistence, contract, transaction, or i18n redesign in this stage.
- Never treat compilation success alone as architectural compliance.
- Never commit when validation, checksum, scope, or sanitization fails.
