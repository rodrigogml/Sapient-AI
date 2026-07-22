---
name: review-pipeline-5-rules-documentation
description: Review documentation associated with an active review-pipeline scope against applicable placement, purpose, GFM, maintainability, consistency, usage, integration, decision, and change-impact rules; apply only validated behavior-neutral corrections to included documentation files, append immutable RDO tasks for missing or semantic work, publish a rules-documentation report, and checkpoint the review branch. Use after review-pipeline-4-rules-database-mysql, including when the documentation stage must be recorded as not applicable. Do not use for Javadoc style already covered by the Java stage, speculative documentation, final task adjudication, or broad documentation rewrites.
---

# Review Pipeline - 5. Rules Documentation

## Objective

Audit whether documentation for the immutable review scope is correctly located, useful, current, non-redundant, GFM-compliant, and consistent with observable code and contracts. Correct only proven mechanical defects in included documentation and defer missing, semantic, architectural, or uncertain work.

## Resources

Define `<skill-dir>` as this skill directory and `<pipeline-dir>` as its parent.

- Validate `<pipeline-dir>/shared/pipeline.json` with `shared/scripts/review_pipeline.py`; resolve this stage, predecessor, report, and task prefix from the registry.
- Read `references/documentation-checklist.md` completely before reviewing.
- Use `templates/rules-documentation.md` for the report.
- Use `<pipeline-dir>/shared/references/tasks-contract.md`, `shared/templates/stage-fragment.md`, and `shared/scripts/review_tasks.py` for `tasks.md`.
- Use `scripts/validate_documentation_review.py` for checklist drift and final artifacts.

## Preconditions

1. Require a clean synchronized `review-YYYYMMDD_XXX` worktree with matching upstream.
2. Require matching active discovery, immutable baseline/scope, and discovery pipeline versions equal to the validated registry.
3. Require the registry predecessor completed and its checksum-valid contribution before this stage in `tasks.md`.
4. Route applicable instructions and validate the embedded checklist against the `Documentação` section of the selected `AGENTS.md` with explicit allow-drift mode. Convert changes into dynamic overlays.
5. Map documentation inside the scope and supporting documentation outside it. Supporting files are evidence only and never become mutable scope.

If the report and registry-defined task contribution already validate, report the stage as complete without modification or another commit.

## Applicable rules

Build the effective rule set in instruction-precedence order from active conversation instructions, applicable project/user `AGENTS.md` files, routed specialized agents, and the embedded DR baseline. Record added or changed rules as `DR-DYN-NNN`; mark removed or superseded static rules `not-applicable` with the reason.

This stage always performs a documentation-impact audit. Mark it `not-applicable` only when the scoped functionality has no documentation file, user/developer-visible behavior, contract, integration, operational effect, technical decision, or project rule requiring documentation. The absence of a needed document is an applicable finding, not a reason for `not-applicable`.

Exclude Javadoc and code-comment style already decided by the Java stage. Use them only as evidence when checking agreement with project documentation.

## Execution

### 1. Map documentation impact

Record included documentation, related project documentation, indexes, referenced contracts/decisions, and the code or configuration evidence needed to test consistency. Inspect documentation history when it helps distinguish deliberate decisions from drift.

Do not expose credentials, environment values, private URLs, personal data, tokens, production identifiers, or protected examples. Record paths, headings, symbols, public contract names, and redacted evidence only.

### 2. Execute every checklist row

Use exactly one result per static and dynamic rule:

- `compliant`: evidence confirms the rule;
- `fixed`: an eligible behavior-neutral correction was applied and validated;
- `tasked`: one or more immutable RDO tasks cover the finding;
- `not-applicable`: the rule does not apply or was superseded;
- `blocked`: evidence or tooling was insufficient; create a task when work remains.

Validate links and examples statically where possible. A passing Markdown parser does not prove that documentation matches behavior or explains intent.

### 3. Decide direct fix versus task

Allow a direct fix only when all conditions hold:

- the target is an included, hand-maintained documentation file, never generated, vendored, historical, release, legal, or third-party content;
- the change is mechanical and meaning-preserving: unambiguous spelling, whitespace, GFM syntax, heading/table/list formatting, or an obviously broken relative link with exactly one verified target;
- no new section, example, contract, decision, claim, file move, deletion, or interpretation of business/technical intent is required;
- the patch is isolated, reversible, and covered by available rendering, link, lint, or focused inspection.

Always create a task for missing documentation, stale or contradictory claims, semantic rewriting, duplicated sources of truth, project/index relocation, new examples, architecture/decision records, behavior or contract changes, broad restructuring, or any uncertain correction. Never invent facts or expand the immutable review scope.

### 4. Validate direct fixes

Apply isolated patches and run the narrowest available Markdown/GFM, link, or documentation validation. Inspect the rendered/source context around each patch. If validation fails, reverse only the proven stage-owned patch without reset, checkout, clean, stash, or broad restore; otherwise convert the finding to a task and stop safely.

### 5. Append immutable tasks

Create a fragment outside the reviewed repository and append it with the stage and prefix resolved from `pipeline.json`. Use sequential `RDO-001` IDs or `_No deferred tasks._`. Never edit earlier blocks or original findings. Mark changes to public contracts, architecture, security/operations guidance, legal text, or cross-project documentation as `user-review-candidate` when human confirmation is required.

### 6. Finalize the checkpoint

1. Update only `updated_at`, `current_stage`, and `stage_status` in discovery.
2. Validate registry/version, 14 static rows, dynamic rows, counts, RDO references, predecessor contribution, and all task checksums.
3. Confirm every direct change is an eligible included documentation file and is meaning-preserving.
4. Confirm supporting evidence outside scope and generated/vendor/legal/history files were not changed.
5. Confirm artifacts contain no secret or protected values and a `not-applicable` stage changed no project files.
6. Commit stage-owned changes with `Review documentation rules for <ID>`.
7. Push the existing review branch and confirm a clean synchronized worktree.

## Output

Report review ID, documentation impact, scoped/supporting files, counts, direct fixes, RDO tasks, validations, commit, and push. Point to `rules-documentation.md` and `tasks.md`. Resolve the next implemented stage from the registry; report none when absent.

## Guards

- Never change discovery baseline or scope.
- Never invent documentation content or claims.
- Never treat missing required documentation as `not-applicable`.
- Never edit generated, vendored, legal, release-history, or third-party documentation.
- Never make semantic documentation changes directly in this stage.
- Never expose protected configuration or operational values in reports or examples.
- Never edit earlier task contributions.
- Never commit when registry, validation, scope, checksum, or sanitization fails.
