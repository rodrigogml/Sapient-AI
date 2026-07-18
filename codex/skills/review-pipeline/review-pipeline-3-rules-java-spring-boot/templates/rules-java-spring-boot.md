---
review_id: "{{REVIEW_ID}}"
review_branch: "review-{{REVIEW_ID}}"
status: "{{STATUS}}"
current_stage: "review-pipeline-3-rules-java-spring-boot"
started_at: "{{STARTED_AT}}"
completed_at: "{{COMPLETED_AT}}"
baseline_commit: "{{BASELINE_COMMIT}}"
reviewed_commit: "{{REVIEWED_COMMIT}}"
checklist_source_sha256: "{{CHECKLIST_SOURCE_SHA256}}"
routed_spring_agent_sha256: "{{ROUTED_SPRING_AGENT_SHA256}}"
rule_sources: {{RULE_SOURCES_JSON}}
spring_project_roots: {{SPRING_PROJECT_ROOTS_JSON}}
reviewed_files: {{REVIEWED_FILES_JSON}}
compliant_count: {{COMPLIANT_COUNT}}
fixed_count: {{FIXED_COUNT}}
tasked_count: {{TASKED_COUNT}}
not_applicable_count: {{NOT_APPLICABLE_COUNT}}
blocked_count: {{BLOCKED_COUNT}}
tasks_count: {{TASKS_COUNT}}
---

# Java Spring Boot Rules Review: {{REVIEW_ID}}

## 1. Context and Detection

**Scope**: {{SCOPE_NAME}}

| Project root | Spring Boot evidence | Scoped files | Supporting evidence |
|---|---|---|---|
| {{PROJECT_ROOT}} | {{SPRING_EVIDENCE}} | {{SCOPED_FILES}} | {{SUPPORTING_FILES}} |

## 2. Rule Sources and Drift

| Source | Scope/precedence | SHA-256 or identity |
|---|---|---|
| {{RULE_SOURCE}} | {{RULE_SCOPE}} | {{RULE_HASH}} |

{{DRIFT_DESCRIPTION}}

## 3. Execution Checklist

| Rule | Status | Evidence | Action/task |
|---|---|---|---|
| JSR-001 | {{JSR_001_STATUS}} | {{JSR_001_EVIDENCE}} | {{JSR_001_ACTION}} |
| JSR-002 | {{JSR_002_STATUS}} | {{JSR_002_EVIDENCE}} | {{JSR_002_ACTION}} |
| JSR-003 | {{JSR_003_STATUS}} | {{JSR_003_EVIDENCE}} | {{JSR_003_ACTION}} |
| JSR-004 | {{JSR_004_STATUS}} | {{JSR_004_EVIDENCE}} | {{JSR_004_ACTION}} |
| JSR-005 | {{JSR_005_STATUS}} | {{JSR_005_EVIDENCE}} | {{JSR_005_ACTION}} |
| JSR-006 | {{JSR_006_STATUS}} | {{JSR_006_EVIDENCE}} | {{JSR_006_ACTION}} |
| JSR-007 | {{JSR_007_STATUS}} | {{JSR_007_EVIDENCE}} | {{JSR_007_ACTION}} |
| JSR-008 | {{JSR_008_STATUS}} | {{JSR_008_EVIDENCE}} | {{JSR_008_ACTION}} |
| JSR-009 | {{JSR_009_STATUS}} | {{JSR_009_EVIDENCE}} | {{JSR_009_ACTION}} |
| JSR-010 | {{JSR_010_STATUS}} | {{JSR_010_EVIDENCE}} | {{JSR_010_ACTION}} |
| JSR-011 | {{JSR_011_STATUS}} | {{JSR_011_EVIDENCE}} | {{JSR_011_ACTION}} |
| JSR-012 | {{JSR_012_STATUS}} | {{JSR_012_EVIDENCE}} | {{JSR_012_ACTION}} |
| JSR-013 | {{JSR_013_STATUS}} | {{JSR_013_EVIDENCE}} | {{JSR_013_ACTION}} |
| JSR-014 | {{JSR_014_STATUS}} | {{JSR_014_EVIDENCE}} | {{JSR_014_ACTION}} |
| JSR-015 | {{JSR_015_STATUS}} | {{JSR_015_EVIDENCE}} | {{JSR_015_ACTION}} |
| JSR-016 | {{JSR_016_STATUS}} | {{JSR_016_EVIDENCE}} | {{JSR_016_ACTION}} |
| JSR-017 | {{JSR_017_STATUS}} | {{JSR_017_EVIDENCE}} | {{JSR_017_ACTION}} |
| JSR-018 | {{JSR_018_STATUS}} | {{JSR_018_EVIDENCE}} | {{JSR_018_ACTION}} |
| JSR-019 | {{JSR_019_STATUS}} | {{JSR_019_EVIDENCE}} | {{JSR_019_ACTION}} |
| JSR-020 | {{JSR_020_STATUS}} | {{JSR_020_EVIDENCE}} | {{JSR_020_ACTION}} |
| JSR-021 | {{JSR_021_STATUS}} | {{JSR_021_EVIDENCE}} | {{JSR_021_ACTION}} |
| JSR-022 | {{JSR_022_STATUS}} | {{JSR_022_EVIDENCE}} | {{JSR_022_ACTION}} |
| JSR-023 | {{JSR_023_STATUS}} | {{JSR_023_EVIDENCE}} | {{JSR_023_ACTION}} |
| JSR-024 | {{JSR_024_STATUS}} | {{JSR_024_EVIDENCE}} | {{JSR_024_ACTION}} |
| JSR-025 | {{JSR_025_STATUS}} | {{JSR_025_EVIDENCE}} | {{JSR_025_ACTION}} |
| JSR-026 | {{JSR_026_STATUS}} | {{JSR_026_EVIDENCE}} | {{JSR_026_ACTION}} |
| JSR-027 | {{JSR_027_STATUS}} | {{JSR_027_EVIDENCE}} | {{JSR_027_ACTION}} |
| JSR-028 | {{JSR_028_STATUS}} | {{JSR_028_EVIDENCE}} | {{JSR_028_ACTION}} |
| JSR-029 | {{JSR_029_STATUS}} | {{JSR_029_EVIDENCE}} | {{JSR_029_ACTION}} |
| JSR-030 | {{JSR_030_STATUS}} | {{JSR_030_EVIDENCE}} | {{JSR_030_ACTION}} |
| JSR-031 | {{JSR_031_STATUS}} | {{JSR_031_EVIDENCE}} | {{JSR_031_ACTION}} |
| JSR-032 | {{JSR_032_STATUS}} | {{JSR_032_EVIDENCE}} | {{JSR_032_ACTION}} |
| JSR-033 | {{JSR_033_STATUS}} | {{JSR_033_EVIDENCE}} | {{JSR_033_ACTION}} |
| JSR-034 | {{JSR_034_STATUS}} | {{JSR_034_EVIDENCE}} | {{JSR_034_ACTION}} |
| JSR-035 | {{JSR_035_STATUS}} | {{JSR_035_EVIDENCE}} | {{JSR_035_ACTION}} |
| JSR-036 | {{JSR_036_STATUS}} | {{JSR_036_EVIDENCE}} | {{JSR_036_ACTION}} |
| JSR-037 | {{JSR_037_STATUS}} | {{JSR_037_EVIDENCE}} | {{JSR_037_ACTION}} |
| JSR-038 | {{JSR_038_STATUS}} | {{JSR_038_EVIDENCE}} | {{JSR_038_ACTION}} |
| JSR-039 | {{JSR_039_STATUS}} | {{JSR_039_EVIDENCE}} | {{JSR_039_ACTION}} |
| JSR-040 | {{JSR_040_STATUS}} | {{JSR_040_EVIDENCE}} | {{JSR_040_ACTION}} |
| JSR-041 | {{JSR_041_STATUS}} | {{JSR_041_EVIDENCE}} | {{JSR_041_ACTION}} |
| JSR-042 | {{JSR_042_STATUS}} | {{JSR_042_EVIDENCE}} | {{JSR_042_ACTION}} |
| JSR-043 | {{JSR_043_STATUS}} | {{JSR_043_EVIDENCE}} | {{JSR_043_ACTION}} |
| JSR-044 | {{JSR_044_STATUS}} | {{JSR_044_EVIDENCE}} | {{JSR_044_ACTION}} |
| JSR-045 | {{JSR_045_STATUS}} | {{JSR_045_EVIDENCE}} | {{JSR_045_ACTION}} |
| JSR-046 | {{JSR_046_STATUS}} | {{JSR_046_EVIDENCE}} | {{JSR_046_ACTION}} |
| JSR-047 | {{JSR_047_STATUS}} | {{JSR_047_EVIDENCE}} | {{JSR_047_ACTION}} |
| JSR-048 | {{JSR_048_STATUS}} | {{JSR_048_EVIDENCE}} | {{JSR_048_ACTION}} |
| JSR-049 | {{JSR_049_STATUS}} | {{JSR_049_EVIDENCE}} | {{JSR_049_ACTION}} |
| JSR-050 | {{JSR_050_STATUS}} | {{JSR_050_EVIDENCE}} | {{JSR_050_ACTION}} |
| JSR-051 | {{JSR_051_STATUS}} | {{JSR_051_EVIDENCE}} | {{JSR_051_ACTION}} |
| JSR-052 | {{JSR_052_STATUS}} | {{JSR_052_EVIDENCE}} | {{JSR_052_ACTION}} |
| JSR-053 | {{JSR_053_STATUS}} | {{JSR_053_EVIDENCE}} | {{JSR_053_ACTION}} |
| JSR-054 | {{JSR_054_STATUS}} | {{JSR_054_EVIDENCE}} | {{JSR_054_ACTION}} |
| JSR-055 | {{JSR_055_STATUS}} | {{JSR_055_EVIDENCE}} | {{JSR_055_ACTION}} |
| JSR-056 | {{JSR_056_STATUS}} | {{JSR_056_EVIDENCE}} | {{JSR_056_ACTION}} |
| JSR-057 | {{JSR_057_STATUS}} | {{JSR_057_EVIDENCE}} | {{JSR_057_ACTION}} |
| JSR-058 | {{JSR_058_STATUS}} | {{JSR_058_EVIDENCE}} | {{JSR_058_ACTION}} |
| JSR-059 | {{JSR_059_STATUS}} | {{JSR_059_EVIDENCE}} | {{JSR_059_ACTION}} |
| JSR-060 | {{JSR_060_STATUS}} | {{JSR_060_EVIDENCE}} | {{JSR_060_ACTION}} |
| JSR-061 | {{JSR_061_STATUS}} | {{JSR_061_EVIDENCE}} | {{JSR_061_ACTION}} |
| JSR-062 | {{JSR_062_STATUS}} | {{JSR_062_EVIDENCE}} | {{JSR_062_ACTION}} |
| JSR-063 | {{JSR_063_STATUS}} | {{JSR_063_EVIDENCE}} | {{JSR_063_ACTION}} |
| JSR-064 | {{JSR_064_STATUS}} | {{JSR_064_EVIDENCE}} | {{JSR_064_ACTION}} |
| JSR-065 | {{JSR_065_STATUS}} | {{JSR_065_EVIDENCE}} | {{JSR_065_ACTION}} |
| JSR-066 | {{JSR_066_STATUS}} | {{JSR_066_EVIDENCE}} | {{JSR_066_ACTION}} |
| JSR-067 | {{JSR_067_STATUS}} | {{JSR_067_EVIDENCE}} | {{JSR_067_ACTION}} |
| JSR-068 | {{JSR_068_STATUS}} | {{JSR_068_EVIDENCE}} | {{JSR_068_ACTION}} |
| JSR-069 | {{JSR_069_STATUS}} | {{JSR_069_EVIDENCE}} | {{JSR_069_ACTION}} |
| JSR-070 | {{JSR_070_STATUS}} | {{JSR_070_EVIDENCE}} | {{JSR_070_ACTION}} |
| JSR-071 | {{JSR_071_STATUS}} | {{JSR_071_EVIDENCE}} | {{JSR_071_ACTION}} |
| JSR-072 | {{JSR_072_STATUS}} | {{JSR_072_EVIDENCE}} | {{JSR_072_ACTION}} |
| JSR-073 | {{JSR_073_STATUS}} | {{JSR_073_EVIDENCE}} | {{JSR_073_ACTION}} |
| JSR-074 | {{JSR_074_STATUS}} | {{JSR_074_EVIDENCE}} | {{JSR_074_ACTION}} |
| JSR-075 | {{JSR_075_STATUS}} | {{JSR_075_EVIDENCE}} | {{JSR_075_ACTION}} |
| JSR-076 | {{JSR_076_STATUS}} | {{JSR_076_EVIDENCE}} | {{JSR_076_ACTION}} |
| JSR-077 | {{JSR_077_STATUS}} | {{JSR_077_EVIDENCE}} | {{JSR_077_ACTION}} |
| JSR-078 | {{JSR_078_STATUS}} | {{JSR_078_EVIDENCE}} | {{JSR_078_ACTION}} |
| JSR-079 | {{JSR_079_STATUS}} | {{JSR_079_EVIDENCE}} | {{JSR_079_ACTION}} |
| JSR-080 | {{JSR_080_STATUS}} | {{JSR_080_EVIDENCE}} | {{JSR_080_ACTION}} |
| JSR-081 | {{JSR_081_STATUS}} | {{JSR_081_EVIDENCE}} | {{JSR_081_ACTION}} |
| JSR-082 | {{JSR_082_STATUS}} | {{JSR_082_EVIDENCE}} | {{JSR_082_ACTION}} |
| JSR-083 | {{JSR_083_STATUS}} | {{JSR_083_EVIDENCE}} | {{JSR_083_ACTION}} |
| JSR-084 | {{JSR_084_STATUS}} | {{JSR_084_EVIDENCE}} | {{JSR_084_ACTION}} |
| JSR-085 | {{JSR_085_STATUS}} | {{JSR_085_EVIDENCE}} | {{JSR_085_ACTION}} |
{{DYNAMIC_CHECKLIST_ROWS}}

## 4. Direct Fixes

{{DIRECT_FIXES}}

## 5. Deferred Tasks

{{DEFERRED_TASKS}}

## 6. Validation

| Check | Result | Sanitized evidence |
|---|---|---|
| {{VALIDATION_CHECK}} | {{VALIDATION_RESULT}} | {{VALIDATION_EVIDENCE}} |

## 7. Limitations and Exit Gate

{{LIMITATIONS}}

- [x] All 85 static rules have exactly one result.
- [x] Dynamic applicable rules were recorded.
- [x] Spring Boot applicability has concrete evidence.
- [x] Configuration values and secrets are absent from review artifacts.
- [x] Direct fixes are local, safe, validated, and inside immutable scope.
- [x] Complex or uncertain findings became immutable RS tasks.
- [x] Earlier task contributions remain checksum-valid.
- [x] Discovery baseline and scope remain unchanged.
