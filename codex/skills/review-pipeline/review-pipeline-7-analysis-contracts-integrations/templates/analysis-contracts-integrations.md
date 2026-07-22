---
review_id: "{{REVIEW_ID}}"
review_branch: "review-{{REVIEW_ID}}"
status: "{{STATUS}}"
current_stage: "review-pipeline-7-analysis-contracts-integrations"
started_at: "{{STARTED_AT}}"
completed_at: "{{COMPLETED_AT}}"
baseline_commit: "{{BASELINE_COMMIT}}"
reviewed_commit: "{{REVIEWED_COMMIT}}"
checklist_rules_sha256: "{{CHECKLIST_RULES_SHA256}}"
rule_sources: {{RULE_SOURCES_JSON}}
project_roots: {{PROJECT_ROOTS_JSON}}
scoped_files: {{SCOPED_FILES_JSON}}
evidence_files: {{EVIDENCE_FILES_JSON}}
validation_commands: {{VALIDATION_COMMANDS_JSON}}
boundary_count: {{BOUNDARY_COUNT}}
aligned_boundary_count: {{ALIGNED_BOUNDARY_COUNT}}
partial_boundary_count: {{PARTIAL_BOUNDARY_COUNT}}
mismatch_boundary_count: {{MISMATCH_BOUNDARY_COUNT}}
blocked_boundary_count: {{BLOCKED_BOUNDARY_COUNT}}
compliant_count: {{COMPLIANT_COUNT}}
fixed_count: 0
tasked_count: {{TASKED_COUNT}}
not_applicable_count: {{NOT_APPLICABLE_COUNT}}
blocked_count: {{BLOCKED_COUNT}}
tasks_count: {{TASKS_COUNT}}
---

# Contracts and Integrations Analysis: {{REVIEW_ID}}

## 1. Context

**Scope**: {{SCOPE_NAME}}

| Project root | Scoped files | Supporting evidence | Validation |
|---|---|---|---|
| {{PROJECT_ROOT}} | {{SCOPED_FILE_LIST}} | {{EVIDENCE_FILE_LIST}} | {{VALIDATION_SUMMARY}} |

## 2. Rule Sources

| Source | Scope/precedence | SHA-256 or identity |
|---|---|---|
| {{RULE_SOURCE}} | {{RULE_SCOPE}} | {{RULE_HASH}} |

{{DYNAMIC_RULE_DESCRIPTION}}

## 3. Integration Boundary Matrix

| Boundary | Type/direction | Producer/owner | Consumer | Contract evidence | Status | Action/task |
|---|---|---|---|---|---|---|
| IB-001 | {{BOUNDARY_TYPE}} | {{BOUNDARY_PRODUCER}} | {{BOUNDARY_CONSUMER}} | {{BOUNDARY_EVIDENCE}} | {{BOUNDARY_STATUS}} | {{BOUNDARY_ACTION}} |
{{ADDITIONAL_BOUNDARY_ROWS}}

## 4. Analysis Checklist

| Rule | Status | Sanitized evidence | Action/task |
|---|---|---|---|
| CIR-001 | {{CIR_001_STATUS}} | {{CIR_001_EVIDENCE}} | {{CIR_001_ACTION}} |
| CIR-002 | {{CIR_002_STATUS}} | {{CIR_002_EVIDENCE}} | {{CIR_002_ACTION}} |
| CIR-003 | {{CIR_003_STATUS}} | {{CIR_003_EVIDENCE}} | {{CIR_003_ACTION}} |
| CIR-004 | {{CIR_004_STATUS}} | {{CIR_004_EVIDENCE}} | {{CIR_004_ACTION}} |
| CIR-005 | {{CIR_005_STATUS}} | {{CIR_005_EVIDENCE}} | {{CIR_005_ACTION}} |
| CIR-006 | {{CIR_006_STATUS}} | {{CIR_006_EVIDENCE}} | {{CIR_006_ACTION}} |
| CIR-007 | {{CIR_007_STATUS}} | {{CIR_007_EVIDENCE}} | {{CIR_007_ACTION}} |
| CIR-008 | {{CIR_008_STATUS}} | {{CIR_008_EVIDENCE}} | {{CIR_008_ACTION}} |
| CIR-009 | {{CIR_009_STATUS}} | {{CIR_009_EVIDENCE}} | {{CIR_009_ACTION}} |
| CIR-010 | {{CIR_010_STATUS}} | {{CIR_010_EVIDENCE}} | {{CIR_010_ACTION}} |
| CIR-011 | {{CIR_011_STATUS}} | {{CIR_011_EVIDENCE}} | {{CIR_011_ACTION}} |
| CIR-012 | {{CIR_012_STATUS}} | {{CIR_012_EVIDENCE}} | {{CIR_012_ACTION}} |
| CIR-013 | {{CIR_013_STATUS}} | {{CIR_013_EVIDENCE}} | {{CIR_013_ACTION}} |
| CIR-014 | {{CIR_014_STATUS}} | {{CIR_014_EVIDENCE}} | {{CIR_014_ACTION}} |
| CIR-015 | {{CIR_015_STATUS}} | {{CIR_015_EVIDENCE}} | {{CIR_015_ACTION}} |
| CIR-016 | {{CIR_016_STATUS}} | {{CIR_016_EVIDENCE}} | {{CIR_016_ACTION}} |
| CIR-017 | {{CIR_017_STATUS}} | {{CIR_017_EVIDENCE}} | {{CIR_017_ACTION}} |
| CIR-018 | {{CIR_018_STATUS}} | {{CIR_018_EVIDENCE}} | {{CIR_018_ACTION}} |
| CIR-019 | {{CIR_019_STATUS}} | {{CIR_019_EVIDENCE}} | {{CIR_019_ACTION}} |
| CIR-020 | {{CIR_020_STATUS}} | {{CIR_020_EVIDENCE}} | {{CIR_020_ACTION}} |
{{DYNAMIC_RULE_ROWS}}

## 5. Findings and Cross-Boundary Trace

{{FINDINGS_AND_TRACE}}

## 6. Safe Validation

{{VALIDATION_RESULTS}}

## 7. Sanitization and Scope Confirmation

{{SANITIZATION_AND_SCOPE}}
