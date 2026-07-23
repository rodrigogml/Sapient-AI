---
review_id: "{{REVIEW_ID}}"
review_branch: "review-{{REVIEW_ID}}"
status: "completed"
current_stage: "review-pipeline-9-planning-findings-adjudication"
started_at: "{{STARTED_AT}}"
completed_at: "{{COMPLETED_AT}}"
baseline_commit: "{{BASELINE_COMMIT}}"
reviewed_commit: "{{REVIEWED_COMMIT}}"
policy_rules_sha256: "{{POLICY_RULES_SHA256}}"
reviewed_reports: {{REVIEWED_REPORTS_JSON}}
source_report_hashes: {{SOURCE_REPORT_HASHES_JSON}}
tasks_file_sha256: "{{TASKS_FILE_SHA256}}"
task_contributions_sha256: "{{TASK_CONTRIBUTIONS_SHA256}}"
task_count: {{TASK_COUNT}}
autonomous_count: {{AUTONOMOUS_COUNT}}
user_review_count: {{USER_REVIEW_COUNT}}
superseded_count: {{SUPERSEDED_COUNT}}
rejected_count: {{REJECTED_COUNT}}
blocked_count: {{BLOCKED_COUNT}}
relationship_count: {{RELATIONSHIP_COUNT}}
execution_wave_count: {{EXECUTION_WAVE_COUNT}}
question_count: {{QUESTION_COUNT}}
satisfied_policy_count: {{SATISFIED_POLICY_COUNT}}
user_review_policy_count: {{USER_REVIEW_POLICY_COUNT}}
blocked_policy_count: {{BLOCKED_POLICY_COUNT}}
fixed_count: 0
---

# Findings Adjudication: {{REVIEW_ID}}

## 1. Source Integrity

{{SOURCE_INTEGRITY_SUMMARY}}

## 2. Task Adjudication Matrix

| Task | Risk | Original recommendation | Route | Related task/blocker | Approval | Rationale |
|---|---|---|---|---|---|---|
| {{TASK_ID}} | {{TASK_RISK}} | {{TASK_RECOMMENDATION}} | {{TASK_ROUTE}} | {{RELATED_TASK_OR_BLOCKER}} | {{APPROVAL_STATUS}} | {{RATIONALE}} |
{{ADDITIONAL_TASK_ROWS}}

## 3. Relationships

| Relationship | Type | Tasks | Resolution |
|---|---|---|---|
| REL-001 | {{RELATIONSHIP_TYPE}} | {{RELATIONSHIP_TASKS}} | {{RELATIONSHIP_RESOLUTION}} |
{{ADDITIONAL_RELATIONSHIP_ROWS}}

## 4. Adjudication Policy

| Rule | Status | Evidence | Action/task |
|---|---|---|---|
| APR-001 | {{APR_001_STATUS}} | {{APR_001_EVIDENCE}} | {{APR_001_ACTION}} |
| APR-002 | {{APR_002_STATUS}} | {{APR_002_EVIDENCE}} | {{APR_002_ACTION}} |
| APR-003 | {{APR_003_STATUS}} | {{APR_003_EVIDENCE}} | {{APR_003_ACTION}} |
| APR-004 | {{APR_004_STATUS}} | {{APR_004_EVIDENCE}} | {{APR_004_ACTION}} |
| APR-005 | {{APR_005_STATUS}} | {{APR_005_EVIDENCE}} | {{APR_005_ACTION}} |
| APR-006 | {{APR_006_STATUS}} | {{APR_006_EVIDENCE}} | {{APR_006_ACTION}} |
| APR-007 | {{APR_007_STATUS}} | {{APR_007_EVIDENCE}} | {{APR_007_ACTION}} |
| APR-008 | {{APR_008_STATUS}} | {{APR_008_EVIDENCE}} | {{APR_008_ACTION}} |
| APR-009 | {{APR_009_STATUS}} | {{APR_009_EVIDENCE}} | {{APR_009_ACTION}} |
| APR-010 | {{APR_010_STATUS}} | {{APR_010_EVIDENCE}} | {{APR_010_ACTION}} |
| APR-011 | {{APR_011_STATUS}} | {{APR_011_EVIDENCE}} | {{APR_011_ACTION}} |
| APR-012 | {{APR_012_STATUS}} | {{APR_012_EVIDENCE}} | {{APR_012_ACTION}} |
| APR-013 | {{APR_013_STATUS}} | {{APR_013_EVIDENCE}} | {{APR_013_ACTION}} |
| APR-014 | {{APR_014_STATUS}} | {{APR_014_EVIDENCE}} | {{APR_014_ACTION}} |
| APR-015 | {{APR_015_STATUS}} | {{APR_015_EVIDENCE}} | {{APR_015_ACTION}} |
{{DYNAMIC_POLICY_ROWS}}

## 5. User Decisions Required

| Question | Task | Decision requested and consequences | Safe default |
|---|---|---|---|
| Q-001 | {{USER_REVIEW_TASK}} | {{USER_DECISION_QUESTION}} | defer |
{{ADDITIONAL_QUESTION_ROWS}}

## 6. Autonomous Execution Waves

| Wave | Tasks | Prerequisite waves | Combined validation |
|---|---|---|---|
| W-001 | {{AUTONOMOUS_TASKS}} | none | {{WAVE_VALIDATION}} |
{{ADDITIONAL_WAVE_ROWS}}

## 7. Handoff

{{HANDOFF_SUMMARY}}
