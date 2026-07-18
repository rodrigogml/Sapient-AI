---
name: review-pipeline-2-rules-java-code
description: Review Java files in an active review-pipeline scope against applicable user, repository, folder, and Java coding rules; fix only validated low-risk violations, record complex findings as immutable RJ tasks, publish a rules-java-code report, and checkpoint the review branch. Use after review-pipeline-1-starting-discovery when the selected scope contains Java or when the Java rules stage must be explicitly recorded as not applicable. Do not use for non-Java language rules, broad refactoring execution, or final task adjudication.
---

# Review Pipeline - 2. Rules Java Code

## Objective

Execute the Java rules-compliance stage for the active review scope. Preserve the discovery baseline and scope, correct only safe local violations, and defer every complex or uncertain change to the shared review backlog.

## Resources

Define `<skill-dir>` as this skill directory and `<pipeline-dir>` as its parent.

- Read `references/java-code-checklist.md` completely before reviewing code.
- Validate `<pipeline-dir>/shared/pipeline.json` with `shared/scripts/review_pipeline.py` and resolve this stage, its predecessor, and successor from the registry.
- Use `templates/rules-java-code.md` for the stage report.
- Use `<pipeline-dir>/shared/references/tasks-contract.md`, `shared/templates/stage-fragment.md`, and `shared/scripts/review_tasks.py` for `tasks.md`.
- Use `scripts/validate_java_review.py` to validate the checklist and final artifacts.

## Preconditions

1. Require a clean worktree and current branch `review-YYYYMMDD_XXX` with matching upstream.
2. Require `reviews/<ID>/discovery.md` with `status: "active"`, the registry-resolved predecessor completed, matching `review_id`/branch, and pipeline versions matching the current registry.
3. Require the current branch to contain no commits or files outside this review cycle that are not already published.
4. Read only the immutable `included_paths`, `scope_roots`, and `baseline_commit` from discovery. Never expand them.
5. Run checklist validation against the routed Java agent before analysis, using the explicit allow-drift mode so changed rules become overlays instead of bypassing review.

If `rules-java-code.md` and the `RJ` contribution already validate, report the stage as already complete without modifying or recommitting it.

## Applicable rules

Build the effective rule set from:

1. instructions in the active conversation;
2. applicable `AGENTS.md` files from repository root to the closest file scope;
3. the first routed `AGENTS-JAVA-CODING.md` found in repository root, `.agents`, or the user Codex directory;
4. the embedded JCR baseline.

Respect instruction precedence. Compare the routed Java agent hash and bullet rules with the embedded baseline. Record additions or changes as `JCR-DYN-NNN`; mark removed or superseded static checks `not-applicable` with the drift explanation.

Apply Java rules only to `.java` files listed in discovery. Read supporting resources only as evidence. Never alter Python, JavaScript, XML, properties, SQL, documentation, or other non-Java files in this stage, except the three review documents.

## Execution

### 1. Prepare the report

Record the starting commit, rule sources and hashes, Java files, relevant build/test commands, and drift. Create one result row for every JCR-001 through JCR-083 and every dynamic rule.

Allowed row statuses:

- `compliant` - evidence confirms the rule;
- `fixed` - a safe correction was applied and validated;
- `tasked` - one or more immutable RJ tasks were created;
- `not-applicable` - the rule does not apply or was superseded;
- `blocked` - evidence or tooling was insufficient; create a task when work remains.

If no included path ends with `.java`, mark the report `not-applicable`, mark all static rows `not-applicable`, create an empty RJ contribution, update the discovery checkpoint, commit the documents, and do not alter code.

### 2. Decide direct fix versus task

Apply a direct fix only when all conditions hold:

- local, mechanical, reversible, and behavior-neutral;
- no public/external contract, reflection, serialization, persistence, framework binding, or runner impact;
- no package, class, file, or module move;
- no class extraction, merge, responsibility redesign, or cross-layer change;
- all changed Java files are already in `included_paths`;
- relevant static/build/test validation is available and passes.

Typical candidates include comment/Javadoc language, TODO format, explicit imports, safe explicit types replacing `var`, missing documentation, and strictly local private naming. The checklist classification is only an upper bound; uncertainty always becomes a task.

Create tasks for architectural concerns, large classes/methods, layer violations, public names, package changes, model-role changes, shared enums, i18n resources, utility redesign, new tests, or any correction requiring a non-Java file.

Do not create tests. Existing Java tests are in review scope and may receive safe writing-rule corrections, but new coverage or structural test work becomes a task.

### 3. Validate direct fixes

Apply fixes in isolated patches and retain each patch until validation completes. Run the narrowest relevant checks followed by the detected project compilation/test command when code changed.

If a fix fails validation, reverse only that stage-owned patch after a successful reverse check; never use `reset`, `checkout`, `clean`, stash, or broad restore. Convert the finding to an RJ task. If safe reversal cannot be proven, stop and report the dirty stage without committing.

### 4. Append immutable tasks

Create `reviews/<ID>/tasks.md` with `review_tasks.py init` when absent. Generate a temporary fragment outside the repository containing sequential `RJ-001` tasks, or `_No deferred tasks._`. Append it with:

```text
review_tasks.py append --stage review-pipeline-2-rules-java-code --prefix RJ
```

Never edit an existing stage block. Recommendations are candidates only; the future executor makes the final autonomous/user-review decision.

### 5. Finalize the checkpoint

1. Update only `updated_at`, `current_stage`, and `stage_status` in discovery.
2. Validate the pipeline registry/version, `tasks.md`, the 83-rule checklist, report counts, task references, and absence of placeholders; pass `--registry <pipeline-dir>/shared/pipeline.json` to the report validator.
3. Confirm changed code is Java and within discovery scope.
4. Confirm no source change exists for a `not-applicable` stage.
5. Commit only stage-owned changes with `Review Java code rules for <ID>`.
6. Push to the existing `review-<ID>` upstream and confirm a clean synchronized worktree.

## Output

Report the review ID, Java files checked, compliant/fixed/tasked/not-applicable/blocked counts, direct fixes, RJ task IDs, validations, commit, and push result. Point to `rules-java-code.md` and `tasks.md`. Use `review_pipeline.py next` to identify the next implemented stage; do not hardcode it.

## Guards

- Never change discovery baseline or scope.
- Never change another stage task block.
- Never rewrite an original finding; executor adjudication is append-only.
- Never fix code outside included Java files.
- Never treat compilation success alone as proof of architectural compliance.
- Never commit when a validation or checksum fails.
