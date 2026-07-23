---
review_id: "{{REVIEW_ID}}"
review_branch: "review-{{REVIEW_ID}}"
status: "{{STATUS}}"
current_stage: "review-pipeline-4-rules-database-mysql"
started_at: "{{STARTED_AT}}"
completed_at: "{{COMPLETED_AT}}"
baseline_commit: "{{BASELINE_COMMIT}}"
reviewed_commit: "{{REVIEWED_COMMIT}}"
checklist_source_sha256: "{{CHECKLIST_SOURCE_SHA256}}"
routed_database_agent_sha256: "{{ROUTED_DATABASE_AGENT_SHA256}}"
rule_sources: {{RULE_SOURCES_JSON}}
database_roots: {{DATABASE_ROOTS_JSON}}
scoped_files: {{SCOPED_FILES_JSON}}
evidence_files: {{EVIDENCE_FILES_JSON}}
mysql_evidence: {{MYSQL_EVIDENCE_JSON}}
compliant_count: {{COMPLIANT_COUNT}}
fixed_count: {{FIXED_COUNT}}
tasked_count: {{TASKED_COUNT}}
not_applicable_count: {{NOT_APPLICABLE_COUNT}}
blocked_count: {{BLOCKED_COUNT}}
tasks_count: {{TASKS_COUNT}}
---

# Database MySQL Rules Review: {{REVIEW_ID}}

## 1. Context and Detection

**Scope**: {{SCOPE_NAME}}

| Database/project root | MySQL evidence | Scoped files | Supporting evidence |
|---|---|---|---|
| {{DATABASE_ROOT}} | {{MYSQL_DETECTION}} | {{SCOPED_FILE_LIST}} | {{EVIDENCE_FILE_LIST}} |

## 2. Rule Sources and Drift

| Source | Scope/precedence | SHA-256 or identity |
|---|---|---|
| {{RULE_SOURCE}} | {{RULE_SCOPE}} | {{RULE_HASH}} |

{{DRIFT_DESCRIPTION}}

## 3. Execution Checklist

| Rule | Status | Sanitized evidence | Action/task |
|---|---|---|---|
| DBR-001 | {{DBR_001_STATUS}} | {{DBR_001_EVIDENCE}} | {{DBR_001_ACTION}} |
| DBR-002 | {{DBR_002_STATUS}} | {{DBR_002_EVIDENCE}} | {{DBR_002_ACTION}} |
| DBR-003 | {{DBR_003_STATUS}} | {{DBR_003_EVIDENCE}} | {{DBR_003_ACTION}} |
| DBR-004 | {{DBR_004_STATUS}} | {{DBR_004_EVIDENCE}} | {{DBR_004_ACTION}} |
| DBR-005 | {{DBR_005_STATUS}} | {{DBR_005_EVIDENCE}} | {{DBR_005_ACTION}} |
| DBR-006 | {{DBR_006_STATUS}} | {{DBR_006_EVIDENCE}} | {{DBR_006_ACTION}} |
| DBR-007 | {{DBR_007_STATUS}} | {{DBR_007_EVIDENCE}} | {{DBR_007_ACTION}} |
| DBR-008 | {{DBR_008_STATUS}} | {{DBR_008_EVIDENCE}} | {{DBR_008_ACTION}} |
| DBR-009 | {{DBR_009_STATUS}} | {{DBR_009_EVIDENCE}} | {{DBR_009_ACTION}} |
| DBR-010 | {{DBR_010_STATUS}} | {{DBR_010_EVIDENCE}} | {{DBR_010_ACTION}} |
| DBR-011 | {{DBR_011_STATUS}} | {{DBR_011_EVIDENCE}} | {{DBR_011_ACTION}} |
| DBR-012 | {{DBR_012_STATUS}} | {{DBR_012_EVIDENCE}} | {{DBR_012_ACTION}} |
| DBR-013 | {{DBR_013_STATUS}} | {{DBR_013_EVIDENCE}} | {{DBR_013_ACTION}} |
| DBR-014 | {{DBR_014_STATUS}} | {{DBR_014_EVIDENCE}} | {{DBR_014_ACTION}} |
| DBR-015 | {{DBR_015_STATUS}} | {{DBR_015_EVIDENCE}} | {{DBR_015_ACTION}} |
| DBR-016 | {{DBR_016_STATUS}} | {{DBR_016_EVIDENCE}} | {{DBR_016_ACTION}} |
| DBR-017 | {{DBR_017_STATUS}} | {{DBR_017_EVIDENCE}} | {{DBR_017_ACTION}} |
| DBR-018 | {{DBR_018_STATUS}} | {{DBR_018_EVIDENCE}} | {{DBR_018_ACTION}} |
| DBR-019 | {{DBR_019_STATUS}} | {{DBR_019_EVIDENCE}} | {{DBR_019_ACTION}} |
| DBR-020 | {{DBR_020_STATUS}} | {{DBR_020_EVIDENCE}} | {{DBR_020_ACTION}} |
| DBR-021 | {{DBR_021_STATUS}} | {{DBR_021_EVIDENCE}} | {{DBR_021_ACTION}} |
| DBR-022 | {{DBR_022_STATUS}} | {{DBR_022_EVIDENCE}} | {{DBR_022_ACTION}} |
| DBR-023 | {{DBR_023_STATUS}} | {{DBR_023_EVIDENCE}} | {{DBR_023_ACTION}} |
| DBR-024 | {{DBR_024_STATUS}} | {{DBR_024_EVIDENCE}} | {{DBR_024_ACTION}} |
| DBR-025 | {{DBR_025_STATUS}} | {{DBR_025_EVIDENCE}} | {{DBR_025_ACTION}} |
| DBR-026 | {{DBR_026_STATUS}} | {{DBR_026_EVIDENCE}} | {{DBR_026_ACTION}} |
| DBR-027 | {{DBR_027_STATUS}} | {{DBR_027_EVIDENCE}} | {{DBR_027_ACTION}} |
| DBR-028 | {{DBR_028_STATUS}} | {{DBR_028_EVIDENCE}} | {{DBR_028_ACTION}} |
| DBR-029 | {{DBR_029_STATUS}} | {{DBR_029_EVIDENCE}} | {{DBR_029_ACTION}} |
| DBR-030 | {{DBR_030_STATUS}} | {{DBR_030_EVIDENCE}} | {{DBR_030_ACTION}} |
| DBR-031 | {{DBR_031_STATUS}} | {{DBR_031_EVIDENCE}} | {{DBR_031_ACTION}} |
| DBR-032 | {{DBR_032_STATUS}} | {{DBR_032_EVIDENCE}} | {{DBR_032_ACTION}} |
| DBR-033 | {{DBR_033_STATUS}} | {{DBR_033_EVIDENCE}} | {{DBR_033_ACTION}} |
| DBR-034 | {{DBR_034_STATUS}} | {{DBR_034_EVIDENCE}} | {{DBR_034_ACTION}} |
| DBR-035 | {{DBR_035_STATUS}} | {{DBR_035_EVIDENCE}} | {{DBR_035_ACTION}} |
| DBR-036 | {{DBR_036_STATUS}} | {{DBR_036_EVIDENCE}} | {{DBR_036_ACTION}} |
| DBR-037 | {{DBR_037_STATUS}} | {{DBR_037_EVIDENCE}} | {{DBR_037_ACTION}} |
| DBR-038 | {{DBR_038_STATUS}} | {{DBR_038_EVIDENCE}} | {{DBR_038_ACTION}} |
| DBR-039 | {{DBR_039_STATUS}} | {{DBR_039_EVIDENCE}} | {{DBR_039_ACTION}} |
| DBR-040 | {{DBR_040_STATUS}} | {{DBR_040_EVIDENCE}} | {{DBR_040_ACTION}} |
| DBR-041 | {{DBR_041_STATUS}} | {{DBR_041_EVIDENCE}} | {{DBR_041_ACTION}} |
| DBR-042 | {{DBR_042_STATUS}} | {{DBR_042_EVIDENCE}} | {{DBR_042_ACTION}} |
| DBR-043 | {{DBR_043_STATUS}} | {{DBR_043_EVIDENCE}} | {{DBR_043_ACTION}} |
| DBR-044 | {{DBR_044_STATUS}} | {{DBR_044_EVIDENCE}} | {{DBR_044_ACTION}} |
| DBR-045 | {{DBR_045_STATUS}} | {{DBR_045_EVIDENCE}} | {{DBR_045_ACTION}} |
| DBR-046 | {{DBR_046_STATUS}} | {{DBR_046_EVIDENCE}} | {{DBR_046_ACTION}} |
| DBR-047 | {{DBR_047_STATUS}} | {{DBR_047_EVIDENCE}} | {{DBR_047_ACTION}} |
| DBR-048 | {{DBR_048_STATUS}} | {{DBR_048_EVIDENCE}} | {{DBR_048_ACTION}} |
| DBR-049 | {{DBR_049_STATUS}} | {{DBR_049_EVIDENCE}} | {{DBR_049_ACTION}} |
| DBR-050 | {{DBR_050_STATUS}} | {{DBR_050_EVIDENCE}} | {{DBR_050_ACTION}} |
| DBR-051 | {{DBR_051_STATUS}} | {{DBR_051_EVIDENCE}} | {{DBR_051_ACTION}} |
| DBR-052 | {{DBR_052_STATUS}} | {{DBR_052_EVIDENCE}} | {{DBR_052_ACTION}} |
| DBR-053 | {{DBR_053_STATUS}} | {{DBR_053_EVIDENCE}} | {{DBR_053_ACTION}} |
| DBR-054 | {{DBR_054_STATUS}} | {{DBR_054_EVIDENCE}} | {{DBR_054_ACTION}} |
| DBR-055 | {{DBR_055_STATUS}} | {{DBR_055_EVIDENCE}} | {{DBR_055_ACTION}} |
| DBR-056 | {{DBR_056_STATUS}} | {{DBR_056_EVIDENCE}} | {{DBR_056_ACTION}} |
| DBR-057 | {{DBR_057_STATUS}} | {{DBR_057_EVIDENCE}} | {{DBR_057_ACTION}} |
| DBR-058 | {{DBR_058_STATUS}} | {{DBR_058_EVIDENCE}} | {{DBR_058_ACTION}} |
| DBR-059 | {{DBR_059_STATUS}} | {{DBR_059_EVIDENCE}} | {{DBR_059_ACTION}} |
| DBR-060 | {{DBR_060_STATUS}} | {{DBR_060_EVIDENCE}} | {{DBR_060_ACTION}} |
| DBR-061 | {{DBR_061_STATUS}} | {{DBR_061_EVIDENCE}} | {{DBR_061_ACTION}} |
| DBR-062 | {{DBR_062_STATUS}} | {{DBR_062_EVIDENCE}} | {{DBR_062_ACTION}} |
| DBR-063 | {{DBR_063_STATUS}} | {{DBR_063_EVIDENCE}} | {{DBR_063_ACTION}} |
| DBR-064 | {{DBR_064_STATUS}} | {{DBR_064_EVIDENCE}} | {{DBR_064_ACTION}} |
| DBR-065 | {{DBR_065_STATUS}} | {{DBR_065_EVIDENCE}} | {{DBR_065_ACTION}} |
| DBR-066 | {{DBR_066_STATUS}} | {{DBR_066_EVIDENCE}} | {{DBR_066_ACTION}} |
| DBR-067 | {{DBR_067_STATUS}} | {{DBR_067_EVIDENCE}} | {{DBR_067_ACTION}} |
| DBR-068 | {{DBR_068_STATUS}} | {{DBR_068_EVIDENCE}} | {{DBR_068_ACTION}} |
| DBR-069 | {{DBR_069_STATUS}} | {{DBR_069_EVIDENCE}} | {{DBR_069_ACTION}} |
| DBR-070 | {{DBR_070_STATUS}} | {{DBR_070_EVIDENCE}} | {{DBR_070_ACTION}} |
| DBR-071 | {{DBR_071_STATUS}} | {{DBR_071_EVIDENCE}} | {{DBR_071_ACTION}} |
| DBR-072 | {{DBR_072_STATUS}} | {{DBR_072_EVIDENCE}} | {{DBR_072_ACTION}} |
| DBR-073 | {{DBR_073_STATUS}} | {{DBR_073_EVIDENCE}} | {{DBR_073_ACTION}} |
| DBR-074 | {{DBR_074_STATUS}} | {{DBR_074_EVIDENCE}} | {{DBR_074_ACTION}} |
| DBR-075 | {{DBR_075_STATUS}} | {{DBR_075_EVIDENCE}} | {{DBR_075_ACTION}} |
| DBR-076 | {{DBR_076_STATUS}} | {{DBR_076_EVIDENCE}} | {{DBR_076_ACTION}} |
| DBR-077 | {{DBR_077_STATUS}} | {{DBR_077_EVIDENCE}} | {{DBR_077_ACTION}} |
| DBR-078 | {{DBR_078_STATUS}} | {{DBR_078_EVIDENCE}} | {{DBR_078_ACTION}} |
| DBR-079 | {{DBR_079_STATUS}} | {{DBR_079_EVIDENCE}} | {{DBR_079_ACTION}} |
| DBR-080 | {{DBR_080_STATUS}} | {{DBR_080_EVIDENCE}} | {{DBR_080_ACTION}} |
| DBR-081 | {{DBR_081_STATUS}} | {{DBR_081_EVIDENCE}} | {{DBR_081_ACTION}} |
| DBR-082 | {{DBR_082_STATUS}} | {{DBR_082_EVIDENCE}} | {{DBR_082_ACTION}} |
| DBR-083 | {{DBR_083_STATUS}} | {{DBR_083_EVIDENCE}} | {{DBR_083_ACTION}} |
| DBR-084 | {{DBR_084_STATUS}} | {{DBR_084_EVIDENCE}} | {{DBR_084_ACTION}} |
| DBR-085 | {{DBR_085_STATUS}} | {{DBR_085_EVIDENCE}} | {{DBR_085_ACTION}} |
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
- [x] MySQL applicability has concrete evidence.
- [x] Credentials, connection strings, configuration values, seed rows, and protected data are absent.
- [x] No database environment or migration was executed.
- [x] Direct fixes are text-only, eligible init SQL, validated, and inside immutable scope.
- [x] Existing updates, seeds, fixtures, entities, and JPA mappings were not edited.
- [x] Complex or uncertain findings became immutable RD tasks.
- [x] Earlier task contributions remain checksum-valid.
- [x] Discovery baseline and scope remain unchanged.
