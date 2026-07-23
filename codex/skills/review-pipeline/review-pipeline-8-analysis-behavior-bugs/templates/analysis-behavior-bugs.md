---
review_id: "{{REVIEW_ID}}"
review_branch: "review-{{REVIEW_ID}}"
status: "{{STATUS}}"
current_stage: "review-pipeline-8-analysis-behavior-bugs"
started_at: "{{STARTED_AT}}"
completed_at: "{{COMPLETED_AT}}"
baseline_commit: "{{BASELINE_COMMIT}}"
reviewed_commit: "{{REVIEWED_COMMIT}}"
checklist_rules_sha256: "{{CHECKLIST_RULES_SHA256}}"
rule_sources: {{RULE_SOURCES_JSON}}
project_roots: {{PROJECT_ROOTS_JSON}}
scoped_files: {{SCOPED_FILES_JSON}}
evidence_files: {{EVIDENCE_FILES_JSON}}
reproduction_commands: {{REPRODUCTION_COMMANDS_JSON}}
candidate_count: {{CANDIDATE_COUNT}}
confirmed_count: {{CONFIRMED_COUNT}}
probable_count: {{PROBABLE_COUNT}}
dismissed_count: {{DISMISSED_COUNT}}
blocked_candidate_count: {{BLOCKED_CANDIDATE_COUNT}}
high_critical_count: {{HIGH_CRITICAL_COUNT}}
compliant_count: {{COMPLIANT_COUNT}}
fixed_count: 0
tasked_count: {{TASKED_COUNT}}
not_applicable_count: {{NOT_APPLICABLE_COUNT}}
blocked_count: {{BLOCKED_COUNT}}
tasks_count: {{TASKS_COUNT}}
---

# Behavioral Bugs Analysis: {{REVIEW_ID}}

## 1. Context and Behavior Model

**Scope**: {{SCOPE_NAME}}

| Project root | Scoped files | Supporting evidence | Safe validation/reproduction |
|---|---|---|---|
| {{PROJECT_ROOT}} | {{SCOPED_FILE_LIST}} | {{EVIDENCE_FILE_LIST}} | {{REPRODUCTION_SUMMARY}} |

## 2. Rule Sources

| Source | Scope/precedence | SHA-256 or identity |
|---|---|---|
| {{RULE_SOURCE}} | {{RULE_SCOPE}} | {{RULE_HASH}} |

{{DYNAMIC_RULE_DESCRIPTION}}

## 3. Bug Candidate Matrix

| Candidate | Symptom | Trigger/preconditions | Impact/invariant | Severity | Confidence | Status | Sanitized evidence | Action/task |
|---|---|---|---|---|---|---|---|---|
| BF-001 | {{BUG_SYMPTOM}} | {{BUG_TRIGGER}} | {{BUG_IMPACT}} | {{BUG_SEVERITY}} | {{BUG_CONFIDENCE}} | {{BUG_STATUS}} | {{BUG_EVIDENCE}} | {{BUG_ACTION}} |
{{ADDITIONAL_BUG_ROWS}}

## 4. Analysis Checklist

| Rule | Status | Sanitized evidence | Action/task |
|---|---|---|---|
| BAR-001 | {{BAR_001_STATUS}} | {{BAR_001_EVIDENCE}} | {{BAR_001_ACTION}} |
| BAR-002 | {{BAR_002_STATUS}} | {{BAR_002_EVIDENCE}} | {{BAR_002_ACTION}} |
| BAR-003 | {{BAR_003_STATUS}} | {{BAR_003_EVIDENCE}} | {{BAR_003_ACTION}} |
| BAR-004 | {{BAR_004_STATUS}} | {{BAR_004_EVIDENCE}} | {{BAR_004_ACTION}} |
| BAR-005 | {{BAR_005_STATUS}} | {{BAR_005_EVIDENCE}} | {{BAR_005_ACTION}} |
| BAR-006 | {{BAR_006_STATUS}} | {{BAR_006_EVIDENCE}} | {{BAR_006_ACTION}} |
| BAR-007 | {{BAR_007_STATUS}} | {{BAR_007_EVIDENCE}} | {{BAR_007_ACTION}} |
| BAR-008 | {{BAR_008_STATUS}} | {{BAR_008_EVIDENCE}} | {{BAR_008_ACTION}} |
| BAR-009 | {{BAR_009_STATUS}} | {{BAR_009_EVIDENCE}} | {{BAR_009_ACTION}} |
| BAR-010 | {{BAR_010_STATUS}} | {{BAR_010_EVIDENCE}} | {{BAR_010_ACTION}} |
| BAR-011 | {{BAR_011_STATUS}} | {{BAR_011_EVIDENCE}} | {{BAR_011_ACTION}} |
| BAR-012 | {{BAR_012_STATUS}} | {{BAR_012_EVIDENCE}} | {{BAR_012_ACTION}} |
| BAR-013 | {{BAR_013_STATUS}} | {{BAR_013_EVIDENCE}} | {{BAR_013_ACTION}} |
| BAR-014 | {{BAR_014_STATUS}} | {{BAR_014_EVIDENCE}} | {{BAR_014_ACTION}} |
| BAR-015 | {{BAR_015_STATUS}} | {{BAR_015_EVIDENCE}} | {{BAR_015_ACTION}} |
| BAR-016 | {{BAR_016_STATUS}} | {{BAR_016_EVIDENCE}} | {{BAR_016_ACTION}} |
| BAR-017 | {{BAR_017_STATUS}} | {{BAR_017_EVIDENCE}} | {{BAR_017_ACTION}} |
| BAR-018 | {{BAR_018_STATUS}} | {{BAR_018_EVIDENCE}} | {{BAR_018_ACTION}} |
| BAR-019 | {{BAR_019_STATUS}} | {{BAR_019_EVIDENCE}} | {{BAR_019_ACTION}} |
| BAR-020 | {{BAR_020_STATUS}} | {{BAR_020_EVIDENCE}} | {{BAR_020_ACTION}} |
| BAR-021 | {{BAR_021_STATUS}} | {{BAR_021_EVIDENCE}} | {{BAR_021_ACTION}} |
| BAR-022 | {{BAR_022_STATUS}} | {{BAR_022_EVIDENCE}} | {{BAR_022_ACTION}} |
| BAR-023 | {{BAR_023_STATUS}} | {{BAR_023_EVIDENCE}} | {{BAR_023_ACTION}} |
| BAR-024 | {{BAR_024_STATUS}} | {{BAR_024_EVIDENCE}} | {{BAR_024_ACTION}} |
{{DYNAMIC_RULE_ROWS}}

## 5. Traces and Reproduction

{{TRACES_AND_REPRODUCTION}}

## 6. Deferred Findings

{{DEFERRED_FINDINGS}}

## 7. Validation, Cleanup, and Sanitization

{{VALIDATION_RESULTS}}
