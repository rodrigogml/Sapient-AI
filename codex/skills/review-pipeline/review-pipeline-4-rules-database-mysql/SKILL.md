---
name: review-pipeline-4-rules-database-mysql
description: Review MySQL database concerns intersecting an active review-pipeline scope against applicable schema modeling, naming, charset, engine, key, relationship, JPA mapping, init script, incremental update, database version, multi-tenancy, and validation rules; apply only validated comment or formatting fixes in eligible init SQL, append immutable RD tasks for every semantic or unsafe finding, publish a rules-database-mysql report, and checkpoint the review branch. Use after review-pipeline-3-rules-java-spring-boot, including when the database stage must be recorded as not applicable. Do not use for non-MySQL rules, live database changes, migration execution, existing update modification, destructive correction, or final task adjudication.
---

# Review Pipeline - 4. Rules Database MySQL

## Objective

Execute MySQL rules compliance for the active review scope. Cross-check SQL, persisted entities, JPA mappings, configuration models, and database documentation without expanding the immutable scope. Correct only proven behavior-neutral text in eligible init scripts and defer every semantic, structural, historical, or uncertain change.

## Resources

Define `<skill-dir>` as this skill directory and `<pipeline-dir>` as its parent.

- Validate `<pipeline-dir>/shared/pipeline.json` with `shared/scripts/review_pipeline.py` and resolve this stage, predecessor, successor, report, and task prefix from the registry.
- Read `references/database-mysql-checklist.md` completely before reviewing.
- Use `templates/rules-database-mysql.md` for the report.
- Use `<pipeline-dir>/shared/references/tasks-contract.md`, `shared/templates/stage-fragment.md`, and `shared/scripts/review_tasks.py` for `tasks.md`.
- Use `scripts/validate_database_review.py` for the checklist and final artifacts.

## Preconditions

1. Require a clean synchronized `review-YYYYMMDD_XXX` worktree with matching upstream.
2. Require matching active discovery, immutable baseline/scope, and discovery pipeline versions equal to the validated registry.
3. Require the registry predecessor completed and, when it contributes tasks, its prefix present before this stage in checksum-valid `tasks.md`.
4. Validate the embedded checklist against the routed database agent with explicit allow-drift mode. Convert changed instructions into dynamic overlays.
5. Identify included database-relevant files and their containing database/project roots. Read supporting files only as evidence; never add them to scope.

If the report and registry-defined task contribution already validate, report the stage as complete without modification or another commit.

## Applicable rules

Build the effective rule set in instruction-precedence order from active conversation instructions, applicable `AGENTS.md`, the first routed `AGENTS-DATABASE.md`, and the embedded DBR baseline. Record added or changed rules as `DBR-DYN-NNN`; mark removed or superseded static rules `not-applicable` with the reason.

Treat the stage as applicable when an included file or its cohesive functionality has concrete MySQL database impact: MySQL SQL, schema objects, init/update scripts, persisted entities, physical JPA/Hibernate names, database configuration models, or database contracts. Confirm MySQL from dialect, syntax, configuration, documentation, or routed project rules. Do not apply MySQL rules merely because generic SQL or another database exists.

## Execution

### 1. Map database evidence

Record database roots, scoped files, supporting evidence, MySQL detection, existing init/update scripts, persisted entities, relevant configuration key names, and safe validation commands. Inspect Git history when necessary to distinguish existing update files.

Never reveal credentials, URLs, tokens, connection strings, production identifiers, seed contents, or protected data. Record only paths, symbols, schema object names, configuration key names, and redacted evidence. Never connect to or mutate a real/local shared database, use environment credentials, execute migrations, or start infrastructure for this review. Existing disposable schema-test commands may run only when they require no external credentials or persistent environment.

If no included scope belongs to a confirmed MySQL concern, mark the report `not-applicable`, all 85 rows `not-applicable`, append an empty registry-defined contribution, advance the checkpoint, commit, and push without changing project files.

### 2. Execute every checklist row

Use exactly one result per static and dynamic rule:

- `compliant`: evidence confirms the rule;
- `fixed`: an eligible behavior-neutral correction was applied and validated;
- `tasked`: one or more immutable RD tasks cover the finding;
- `not-applicable`: the rule does not apply or was superseded;
- `blocked`: evidence/tooling was insufficient; create a task when work remains.

Cross-check SQL against entities, annotations, init/update state, documentation, and configuration. Compilation alone is not evidence that schemas, migrations, or persisted mappings agree.

### 3. Decide direct fix versus task

Allow a direct fix only when all conditions hold:

- the target is an included `.sql` file under the applicable init area, never an update, seed, fixture, historical-data, or generated file;
- the change affects only comments, whitespace, or formatting and cannot change SQL tokens, delimiters, execution order, object names, data, permissions, or behavior;
- no new file, schema object, migration, Entity/JPA change, property value, or database connection is required;
- the patch is isolated, reversible, and covered by available static/project validation.

Always create a task for SQL statements, schema/model changes, naming, types, nullability, defaults, keys, indexes, relationships, charset/collation/engine, physical naming, Entity/JPA synchronization, init/update parity, version views, multi-tenancy, seeds, new scripts, or any destructive/irreversible implication.

Never edit an existing file under the update area, even for comments. A correction requires a future incremental update and corresponding init synchronization. Never create that update in this stage. Do not create tests.

### 4. Validate direct fixes

Apply isolated patches and run the narrowest safe static validation, then existing build/schema tests only when disposable and credential-free. If validation fails, reverse only the proven stage-owned patch; never use reset, checkout, clean, stash, or broad restore. Convert the finding to a task. Stop without committing when safe reversal cannot be proven.

### 5. Append immutable tasks

Create a fragment outside the reviewed repository and append it using the stage/prefix returned by `pipeline.json`. Use sequential `RD-001` IDs or `_No deferred tasks._`. Never edit earlier blocks or original findings. Mark destructive migrations, data loss, cross-schema redesign, or production-sensitive work `user-review-candidate` with `high` or `critical` risk as applicable.

### 6. Finalize the checkpoint

1. Update only `updated_at`, `current_stage`, and `stage_status` in discovery.
2. Validate registry/version, 85 static rows, dynamic rows, counts, RD references, predecessor contribution, and all task checksums; pass the registry and shared scripts to the report validator.
3. Confirm direct changes are eligible init SQL inside immutable scope and that no update, entity, configuration value, seed, fixture, or data was changed.
4. Confirm artifacts and output contain no secret or protected values.
5. Confirm a not-applicable stage changed no project files.
6. Commit stage-owned changes with `Review MySQL database rules for <ID>`.
7. Push the existing review branch and confirm a clean synchronized worktree.

## Output

Report review ID, MySQL/database roots, scoped/evidence files, counts, direct fixes, RD tasks, validations, commit, and push. Point to `rules-database-mysql.md` and `tasks.md`. Resolve the next implemented stage from the registry; report none when absent.

## Guards

- Never change discovery baseline or scope.
- Never connect to or mutate a database environment.
- Never expose configuration values, credentials, connection strings, or protected data.
- Never edit existing update scripts, seed/fixture/history data, entities, or JPA mappings directly in this stage.
- Never create or execute a migration.
- Never apply MySQL rules without MySQL evidence.
- Never edit earlier task contributions.
- Never commit when registry, validation, scope, checksum, or sanitization fails.
