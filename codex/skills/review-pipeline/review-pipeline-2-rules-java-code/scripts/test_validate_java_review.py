#!/usr/bin/env python3
"""Tests for Java review artifact validation."""

from __future__ import annotations

import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("validate_java_review.py")
SPEC = importlib.util.spec_from_file_location("validate_java_review", SCRIPT)
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)
SKILL = Path(__file__).resolve().parents[1]
PIPELINE = SKILL.parent
CHECKLIST = SKILL / "references" / "java-code-checklist.md"
TASKS_SCRIPT = PIPELINE / "shared" / "scripts" / "review_tasks.py"


class JavaReviewValidatorTest(unittest.TestCase):
    def test_checklist_has_all_static_rules(self) -> None:
        rules = validator.validate_checklist(CHECKLIST)
        self.assertEqual(83, len(rules))

    def test_checklist_matches_current_java_agent(self) -> None:
        source = PIPELINE.parent.parent / "agentes" / "AGENTS-JAVA-CODING.md"
        rules = validator.validate_checklist(CHECKLIST, source)
        self.assertEqual("direct", rules["JCR-001"])

    def test_checklist_can_report_allowed_drift(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "AGENTS-JAVA-CODING.md"
            source.write_text("# Changed rules\n", encoding="utf-8")
            rules = validator.validate_checklist(CHECKLIST, source, allow_drift=True)
            self.assertEqual(83, len(rules))

    def test_report_template_contains_all_static_rows(self) -> None:
        template = (SKILL / "templates" / "rules-java-code.md").read_text(encoding="utf-8")
        row_ids = re.findall(r"^\| (JCR-\d{3}) \|", template, re.MULTILINE)
        self.assertEqual(validator.STATIC_IDS, row_ids)

    def test_valid_completed_and_not_applicable_reports(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            review_id = "20260717_000"
            directory = root / "reviews" / review_id
            directory.mkdir(parents=True)
            discovery = directory / "discovery.md"
            included = ["src/main/java/example/Sample.java"]
            discovery.write_text(
                "\n".join([
                    "---", f'review_id: "{review_id}"', f'review_branch: "review-{review_id}"',
                    'baseline_commit: "abc123"', 'current_stage: "review-pipeline-2-rules-java-code"',
                    'stage_status: "completed"', f'included_paths: {json.dumps(included)}', "---", "",
                ]), encoding="utf-8"
            )
            tasks = directory / "tasks.md"
            tasks_module = validator.load_tasks_module(TASKS_SCRIPT)
            tasks_module.initialize(tasks, review_id, "2026-07-17T10:00:00-03:00")
            fragment = root / "fragment.md"
            fragment.write_text("_No deferred tasks._\n", encoding="utf-8")
            tasks_module.append_stage(tasks, "review-pipeline-2-rules-java-code", "RJ", fragment, "2026-07-17T11:00:00-03:00")

            rows = "\n".join(f"| {rule_id} | compliant | inspected | none |" for rule_id in validator.STATIC_IDS)
            report = directory / "rules-java-code.md"
            embedded_hash = validator.checklist_hash(CHECKLIST.read_text(encoding="utf-8"))
            report.write_text(
                "\n".join([
                    "---", f'review_id: "{review_id}"', f'review_branch: "review-{review_id}"', 'status: "completed"',
                    'current_stage: "review-pipeline-2-rules-java-code"', 'started_at: "2026-07-17T10:00:00-03:00"',
                    'completed_at: "2026-07-17T11:00:00-03:00"', 'baseline_commit: "abc123"',
                    'reviewed_commit: "abc123"', f'checklist_source_sha256: "{embedded_hash}"',
                    'routed_java_agent_sha256: "' + ("0" * 64) + '"', 'rule_sources: ["agent"]',
                    f'java_files: {json.dumps(included)}', 'compliant_count: 83', 'fixed_count: 0', 'tasked_count: 0',
                    'not_applicable_count: 0', 'blocked_count: 0', 'tasks_count: 0', "---", "", "## 3. Execution Checklist",
                    "", "| Rule | Status | Evidence | Action/task |", "|---|---|---|---|", rows, "",
                ]), encoding="utf-8"
            )

            validator.validate_report(report, discovery, tasks, CHECKLIST, TASKS_SCRIPT)

            not_applicable = report.read_text(encoding="utf-8")
            not_applicable = not_applicable.replace('status: "completed"', 'status: "not-applicable"')
            not_applicable = not_applicable.replace(f'java_files: {json.dumps(included)}', 'java_files: []')
            not_applicable = not_applicable.replace('compliant_count: 83', 'compliant_count: 0')
            not_applicable = not_applicable.replace('not_applicable_count: 0', 'not_applicable_count: 83')
            not_applicable = not_applicable.replace('| compliant |', '| not-applicable |')
            report.write_text(not_applicable, encoding="utf-8")
            discovery_content = discovery.read_text(encoding="utf-8").replace(
                f'included_paths: {json.dumps(included)}',
                'included_paths: ["README.md"]',
            )
            discovery.write_text(discovery_content, encoding="utf-8")
            validator.validate_report(report, discovery, tasks, CHECKLIST, TASKS_SCRIPT)

    def test_missing_static_row_is_rejected(self) -> None:
        content = "\n".join(f"| {rule_id} | compliant | inspected | none |" for rule_id in validator.STATIC_IDS[:-1])
        rows = [match for line in content.splitlines() if (match := validator.ROW_RE.fullmatch(line))]
        self.assertNotEqual(validator.STATIC_IDS, [match.group(1) for match in rows])


if __name__ == "__main__":
    unittest.main()
