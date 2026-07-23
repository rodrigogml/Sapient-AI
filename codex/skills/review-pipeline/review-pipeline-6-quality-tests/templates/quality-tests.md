---
review_id: "{{REVIEW_ID}}"
review_branch: "review-{{REVIEW_ID}}"
status: "{{STATUS}}"
current_stage: "review-pipeline-6-quality-tests"
started_at: "{{STARTED_AT}}"
completed_at: "{{COMPLETED_AT}}"
baseline_commit: "{{BASELINE_COMMIT}}"
reviewed_commit: "{{REVIEWED_COMMIT}}"
checklist_source_sha256: "{{CHECKLIST_SOURCE_SHA256}}"
routed_tests_section_sha256: "{{ROUTED_TESTS_SECTION_SHA256}}"
rule_sources: {{RULE_SOURCES_JSON}}
project_roots: {{PROJECT_ROOTS_JSON}}
scoped_code: {{SCOPED_CODE_JSON}}
test_files: {{TEST_FILES_JSON}}
test_commands: {{TEST_COMMANDS_JSON}}
coverage_evidence: {{COVERAGE_EVIDENCE_JSON}}
behavior_count: {{BEHAVIOR_COUNT}}
covered_behavior_count: {{COVERED_BEHAVIOR_COUNT}}
partial_behavior_count: {{PARTIAL_BEHAVIOR_COUNT}}
uncovered_behavior_count: {{UNCOVERED_BEHAVIOR_COUNT}}
blocked_behavior_count: {{BLOCKED_BEHAVIOR_COUNT}}
compliant_count: {{COMPLIANT_COUNT}}
fixed_count: 0
tasked_count: {{TASKED_COUNT}}
not_applicable_count: {{NOT_APPLICABLE_COUNT}}
blocked_count: {{BLOCKED_COUNT}}
tasks_count: {{TASKS_COUNT}}
---

# Test Quality Review: {{REVIEW_ID}}

## 1. Context

**Scope**: {{SCOPE_NAME}}

| Project root | Scoped executable code | Relevant tests | Test system |
|---|---|---|---|
| {{PROJECT_ROOT}} | {{SCOPED_CODE_LIST}} | {{TEST_FILE_LIST}} | {{TEST_SYSTEM}} |

## 2. Rule Sources and Drift

| Source | Scope/precedence | SHA-256 or identity |
|---|---|---|
| {{RULE_SOURCE}} | {{RULE_SCOPE}} | {{RULE_HASH}} |

{{DRIFT_DESCRIPTION}}

## 3. Behavior-to-Test Matrix

| Behavior | Observable contract | Evidence | Coverage | Tests/evidence | Action/task |
|---|---|---|---|---|---|
| B-001 | {{BEHAVIOR_CONTRACT}} | {{BEHAVIOR_EVIDENCE}} | {{BEHAVIOR_COVERAGE}} | {{BEHAVIOR_TESTS}} | {{BEHAVIOR_ACTION}} |
{{ADDITIONAL_BEHAVIOR_ROWS}}

## 4. Execution Checklist

| Rule | Status | Sanitized evidence | Action/task |
|---|---|---|---|
| QTR-001 | {{QTR_001_STATUS}} | {{QTR_001_EVIDENCE}} | {{QTR_001_ACTION}} |
| QTR-002 | {{QTR_002_STATUS}} | {{QTR_002_EVIDENCE}} | {{QTR_002_ACTION}} |
| QTR-003 | {{QTR_003_STATUS}} | {{QTR_003_EVIDENCE}} | {{QTR_003_ACTION}} |
| QTR-004 | {{QTR_004_STATUS}} | {{QTR_004_EVIDENCE}} | {{QTR_004_ACTION}} |
| QTR-005 | {{QTR_005_STATUS}} | {{QTR_005_EVIDENCE}} | {{QTR_005_ACTION}} |
| QTR-006 | {{QTR_006_STATUS}} | {{QTR_006_EVIDENCE}} | {{QTR_006_ACTION}} |
{{DYNAMIC_RULE_ROWS}}

## 5. Test and Coverage Execution

{{TEST_EXECUTION_RESULTS}}

## 6. Deferred Findings

{{DEFERRED_FINDINGS}}

## 7. Validation and Sanitization

{{VALIDATION_RESULTS}}
