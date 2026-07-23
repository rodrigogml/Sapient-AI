---
review_id: "{{REVIEW_ID}}"
review_branch: "review-{{REVIEW_ID}}"
status: "{{completed|blocked}}"
current_stage: "review-pipeline-10-execution-corrections"
started_at: "{{STARTED_AT}}"
completed_at: "{{COMPLETED_AT}}"
baseline_commit: "{{BASELINE_COMMIT}}"
execution_base_commit: "{{EXECUTION_BASE_COMMIT}}"
adjudication_report_sha256: "{{ADJUDICATION_REPORT_SHA256}}"
task_contributions_sha256: "{{TASK_CONTRIBUTIONS_SHA256}}"
execution_policy_sha256: "{{EXECUTION_POLICY_SHA256}}"
task_count: {{TASK_COUNT}}
completed_count: {{COMPLETED_COUNT}}
superseded_count: {{SUPERSEDED_COUNT}}
rejected_count: {{REJECTED_COUNT}}
blocked_count: {{BLOCKED_COUNT}}
needs_user_review_count: {{NEEDS_USER_REVIEW_COUNT}}
accepted_count: {{ACCEPTED_COUNT}}
in_progress_count: {{IN_PROGRESS_COUNT}}
fixed_count: {{FIXED_COUNT}}
user_decision_count: {{USER_DECISION_COUNT}}
execution_wave_count: {{EXECUTION_WAVE_COUNT}}
changed_files: {{CHANGED_FILES_JSON}}
validation_commands: {{VALIDATION_COMMANDS_JSON}}
satisfied_policy_count: {{SATISFIED_POLICY_COUNT}}
not_applicable_policy_count: {{NOT_APPLICABLE_POLICY_COUNT}}
blocked_policy_count: {{BLOCKED_POLICY_COUNT}}
---

# Review Corrections Execution: {{REVIEW_ID}}

## 1. Integrity and Authorization

{{INTEGRITY_AND_AUTHORIZATION_SUMMARY}}

## 2. User Decisions

| Decision | Task | Outcome | Evidence/instruction |
|---|---|---|---|
| UD-001 | {{USER_TASK}} | {{accepted|rejected|deferred}} | {{USER_DECISION_EVIDENCE}} |
{{ADDITIONAL_USER_DECISION_ROWS}}

## 3. Task Results

| Task | Adjudicated route | Final status | Ledger events | Changed files | Validation | Evidence |
|---|---|---|---|---|---|---|
| {{TASK_ID}} | {{TASK_ROUTE}} | {{TASK_STATUS}} | {{EVENT_IDS}} | {{TASK_CHANGED_FILES}} | {{TASK_VALIDATION}} | {{TASK_EVIDENCE}} |
{{ADDITIONAL_TASK_RESULT_ROWS}}

## 4. Execution Waves

| Wave | Tasks | Status | Changed files | Commands | Evidence |
|---|---|---|---|---|---|
| EW-001 | {{WAVE_TASKS}} | {{completed|blocked}} | {{WAVE_CHANGED_FILES}} | {{WAVE_COMMANDS}} | {{WAVE_EVIDENCE}} |
{{ADDITIONAL_EXECUTION_WAVE_ROWS}}

## 5. Execution Policy

| Rule | Status | Evidence | Action/blocker |
|---|---|---|---|
| EXR-001 | {{EXR_001_STATUS}} | {{EXR_001_EVIDENCE}} | {{EXR_001_ACTION}} |
| EXR-002 | {{EXR_002_STATUS}} | {{EXR_002_EVIDENCE}} | {{EXR_002_ACTION}} |
| EXR-003 | {{EXR_003_STATUS}} | {{EXR_003_EVIDENCE}} | {{EXR_003_ACTION}} |
| EXR-004 | {{EXR_004_STATUS}} | {{EXR_004_EVIDENCE}} | {{EXR_004_ACTION}} |
| EXR-005 | {{EXR_005_STATUS}} | {{EXR_005_EVIDENCE}} | {{EXR_005_ACTION}} |
| EXR-006 | {{EXR_006_STATUS}} | {{EXR_006_EVIDENCE}} | {{EXR_006_ACTION}} |
| EXR-007 | {{EXR_007_STATUS}} | {{EXR_007_EVIDENCE}} | {{EXR_007_ACTION}} |
| EXR-008 | {{EXR_008_STATUS}} | {{EXR_008_EVIDENCE}} | {{EXR_008_ACTION}} |
| EXR-009 | {{EXR_009_STATUS}} | {{EXR_009_EVIDENCE}} | {{EXR_009_ACTION}} |
| EXR-010 | {{EXR_010_STATUS}} | {{EXR_010_EVIDENCE}} | {{EXR_010_ACTION}} |
| EXR-011 | {{EXR_011_STATUS}} | {{EXR_011_EVIDENCE}} | {{EXR_011_ACTION}} |
| EXR-012 | {{EXR_012_STATUS}} | {{EXR_012_EVIDENCE}} | {{EXR_012_ACTION}} |
| EXR-013 | {{EXR_013_STATUS}} | {{EXR_013_EVIDENCE}} | {{EXR_013_ACTION}} |
| EXR-014 | {{EXR_014_STATUS}} | {{EXR_014_EVIDENCE}} | {{EXR_014_ACTION}} |
| EXR-015 | {{EXR_015_STATUS}} | {{EXR_015_EVIDENCE}} | {{EXR_015_ACTION}} |
| EXR-016 | {{EXR_016_STATUS}} | {{EXR_016_EVIDENCE}} | {{EXR_016_ACTION}} |
| EXR-017 | {{EXR_017_STATUS}} | {{EXR_017_EVIDENCE}} | {{EXR_017_ACTION}} |
| EXR-018 | {{EXR_018_STATUS}} | {{EXR_018_EVIDENCE}} | {{EXR_018_ACTION}} |
{{DYNAMIC_POLICY_ROWS}}

## 6. Changed Files and Validation

{{CHANGED_FILES_AND_VALIDATION}}

## 7. Handoff

{{HANDOFF_SUMMARY}}
