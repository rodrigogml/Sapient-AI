---
review_id: "{{REVIEW_ID}}"
review_branch: "review-{{REVIEW_ID}}"
status: "{{STATUS}}"
current_stage: "review-pipeline-5-rules-documentation"
started_at: "{{STARTED_AT}}"
completed_at: "{{COMPLETED_AT}}"
baseline_commit: "{{BASELINE_COMMIT}}"
reviewed_commit: "{{REVIEWED_COMMIT}}"
checklist_source_sha256: "{{CHECKLIST_SOURCE_SHA256}}"
routed_documentation_section_sha256: "{{ROUTED_DOCUMENTATION_SECTION_SHA256}}"
rule_sources: {{RULE_SOURCES_JSON}}
documentation_roots: {{DOCUMENTATION_ROOTS_JSON}}
scoped_documentation: {{SCOPED_DOCUMENTATION_JSON}}
evidence_files: {{EVIDENCE_FILES_JSON}}
documentation_impact: {{DOCUMENTATION_IMPACT_JSON}}
compliant_count: {{COMPLIANT_COUNT}}
fixed_count: {{FIXED_COUNT}}
tasked_count: {{TASKED_COUNT}}
not_applicable_count: {{NOT_APPLICABLE_COUNT}}
blocked_count: {{BLOCKED_COUNT}}
tasks_count: {{TASKS_COUNT}}
---

# Documentation Rules Review: {{REVIEW_ID}}

## 1. Context and Impact

**Scope**: {{SCOPE_NAME}}

| Documentation root | Included documentation | Supporting evidence | Impact assessed |
|---|---|---|---|
| {{DOCUMENTATION_ROOT}} | {{SCOPED_DOCUMENTATION_LIST}} | {{EVIDENCE_FILE_LIST}} | {{IMPACT_SUMMARY}} |

## 2. Rule Sources and Drift

| Source | Scope/precedence | SHA-256 or identity |
|---|---|---|
| {{RULE_SOURCE}} | {{RULE_SCOPE}} | {{RULE_HASH}} |

{{DRIFT_DESCRIPTION}}

## 3. Execution Checklist

| Rule | Status | Sanitized evidence | Action/task |
|---|---|---|---|
| DR-001 | {{DR_001_STATUS}} | {{DR_001_EVIDENCE}} | {{DR_001_ACTION}} |
| DR-002 | {{DR_002_STATUS}} | {{DR_002_EVIDENCE}} | {{DR_002_ACTION}} |
| DR-003 | {{DR_003_STATUS}} | {{DR_003_EVIDENCE}} | {{DR_003_ACTION}} |
| DR-004 | {{DR_004_STATUS}} | {{DR_004_EVIDENCE}} | {{DR_004_ACTION}} |
| DR-005 | {{DR_005_STATUS}} | {{DR_005_EVIDENCE}} | {{DR_005_ACTION}} |
| DR-006 | {{DR_006_STATUS}} | {{DR_006_EVIDENCE}} | {{DR_006_ACTION}} |
| DR-007 | {{DR_007_STATUS}} | {{DR_007_EVIDENCE}} | {{DR_007_ACTION}} |
| DR-008 | {{DR_008_STATUS}} | {{DR_008_EVIDENCE}} | {{DR_008_ACTION}} |
| DR-009 | {{DR_009_STATUS}} | {{DR_009_EVIDENCE}} | {{DR_009_ACTION}} |
| DR-010 | {{DR_010_STATUS}} | {{DR_010_EVIDENCE}} | {{DR_010_ACTION}} |
| DR-011 | {{DR_011_STATUS}} | {{DR_011_EVIDENCE}} | {{DR_011_ACTION}} |
| DR-012 | {{DR_012_STATUS}} | {{DR_012_EVIDENCE}} | {{DR_012_ACTION}} |
| DR-013 | {{DR_013_STATUS}} | {{DR_013_EVIDENCE}} | {{DR_013_ACTION}} |
| DR-014 | {{DR_014_STATUS}} | {{DR_014_EVIDENCE}} | {{DR_014_ACTION}} |
{{DYNAMIC_RULE_ROWS}}

## 4. Direct Fixes

{{DIRECT_FIXES}}

## 5. Deferred Findings

{{DEFERRED_FINDINGS}}

## 6. Validation

{{VALIDATION_RESULTS}}

## 7. Sanitization and Scope Confirmation

{{SANITIZATION_AND_SCOPE}}
