#!/usr/bin/env python3
"""Tests for Spring Boot review artifact validation."""

from __future__ import annotations

import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("validate_spring_review.py")
SPEC = importlib.util.spec_from_file_location("validate_spring_review", SCRIPT)
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)
SKILL = Path(__file__).resolve().parents[1]
PIPELINE = SKILL.parent
CHECKLIST = SKILL / "references" / "java-spring-boot-checklist.md"
TASKS_SCRIPT = PIPELINE / "shared" / "scripts" / "review_tasks.py"
JAVA_STAGE = "review-pipeline-2-rules-java-code"
SPRING_STAGE = "review-pipeline-3-rules-java-spring-boot"


class SpringReviewValidatorTest(unittest.TestCase):
    def test_checklist_has_all_static_rules(self) -> None:
        rules = validator.validate_checklist(CHECKLIST)
        self.assertEqual(85, len(rules))
        self.assertEqual("direct", rules["JSR-012"])

    def test_checklist_matches_current_spring_agent(self) -> None:
        source = PIPELINE.parent.parent / "agentes" / "AGENTS-JAVA-SPRING-BOOT.md"
        rules = validator.validate_checklist(CHECKLIST, source)
        self.assertEqual("defer", rules["JSR-085"])

    def test_checklist_can_report_allowed_drift(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "AGENTS-JAVA-SPRING-BOOT.md"
            source.write_text("# Changed rules\n", encoding="utf-8")
            self.assertEqual(85, len(validator.validate_checklist(CHECKLIST, source, allow_drift=True)))

    def test_report_template_contains_all_static_rows(self) -> None:
        template = (SKILL / "templates" / "rules-java-spring-boot.md").read_text(encoding="utf-8")
        row_ids = re.findall(r"^\| (JSR-\d{3}) \|", template, re.MULTILINE)
        self.assertEqual(validator.STATIC_IDS, row_ids)

    def build_artifacts(self, root: Path, applicable: bool = True) -> tuple[Path, Path, Path]:
        review_id = "20260717_000"
        directory = root / "reviews" / review_id
        directory.mkdir(parents=True)
        discovery = directory / "discovery.md"
        discovery.write_text("\n".join([
            "---", f'review_id: "{review_id}"', f'review_branch: "review-{review_id}"',
            'baseline_commit: "abc123"', f'current_stage: "{SPRING_STAGE}"', 'stage_status: "completed"',
            'included_paths: ["src/main/java/example/App.java"]', "---", "",
        ]), encoding="utf-8")

        tasks = directory / "tasks.md"
        tasks_module = validator.load_tasks_module(TASKS_SCRIPT)
        tasks_module.initialize(tasks, review_id, "2026-07-17T10:00:00-03:00")
        fragment = root / "fragment.md"
        fragment.write_text("_No deferred tasks._\n", encoding="utf-8")
        tasks_module.append_stage(tasks, JAVA_STAGE, "RJ", fragment, "2026-07-17T10:30:00-03:00")
        tasks_module.append_stage(tasks, SPRING_STAGE, "RS", fragment, "2026-07-17T11:00:00-03:00")

        status = "completed" if applicable else "not-applicable"
        row_status = "compliant" if applicable else "not-applicable"
        roots = ["."] if applicable else []
        rows = "\n".join(f"| {rule_id} | {row_status} | inspected | none |" for rule_id in validator.STATIC_IDS)
        embedded_hash = validator.checklist_hash(CHECKLIST.read_text(encoding="utf-8"))
        report = directory / "rules-java-spring-boot.md"
        report.write_text("\n".join([
            "---", f'review_id: "{review_id}"', f'review_branch: "review-{review_id}"', f'status: "{status}"',
            f'current_stage: "{SPRING_STAGE}"', 'started_at: "2026-07-17T10:30:00-03:00"',
            'completed_at: "2026-07-17T11:00:00-03:00"', 'baseline_commit: "abc123"',
            'reviewed_commit: "abc123"', f'checklist_source_sha256: "{embedded_hash}"',
            'routed_spring_agent_sha256: "' + ("0" * 64) + '"', 'rule_sources: ["agent"]',
            f'spring_project_roots: {json.dumps(roots)}',
            'reviewed_files: ["src/main/java/example/App.java"]',
            f'compliant_count: {85 if applicable else 0}', 'fixed_count: 0', 'tasked_count: 0',
            f'not_applicable_count: {0 if applicable else 85}', 'blocked_count: 0', 'tasks_count: 0',
            "---", "", "## 3. Execution Checklist", "", "| Rule | Status | Evidence | Action/task |",
            "|---|---|---|---|", rows, "",
        ]), encoding="utf-8")
        return report, discovery, tasks

    def test_valid_completed_and_not_applicable_reports(self) -> None:
        for applicable in (True, False):
            with self.subTest(applicable=applicable), tempfile.TemporaryDirectory() as temporary:
                report, discovery, tasks = self.build_artifacts(Path(temporary), applicable)
                validator.validate_report(report, discovery, tasks, CHECKLIST, TASKS_SCRIPT)

    def test_missing_prior_java_stage_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            report, discovery, tasks = self.build_artifacts(root)
            tasks_module = validator.load_tasks_module(TASKS_SCRIPT)
            review_id = "20260717_000"
            tasks.unlink()
            tasks_module.initialize(tasks, review_id, "2026-07-17T10:00:00-03:00")
            fragment = root / "fragment.md"
            tasks_module.append_stage(tasks, SPRING_STAGE, "RS", fragment, "2026-07-17T11:00:00-03:00")
            with self.assertRaisesRegex(validator.SpringReviewError, "earlier Java stage"):
                validator.validate_report(report, discovery, tasks, CHECKLIST, TASKS_SCRIPT)

    def test_not_applicable_report_rejects_compliant_row(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary), applicable=False)
            content = report.read_text(encoding="utf-8").replace(
                "| JSR-001 | not-applicable | inspected | none |",
                "| JSR-001 | compliant | inspected | none |",
            ).replace("compliant_count: 0", "compliant_count: 1").replace(
                "not_applicable_count: 85", "not_applicable_count: 84",
            )
            report.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(validator.SpringReviewError, "Every rule"):
                validator.validate_report(report, discovery, tasks, CHECKLIST, TASKS_SCRIPT)

    def test_tasked_row_requires_matching_rs_task(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            content = report.read_text(encoding="utf-8").replace(
                "| JSR-001 | compliant | inspected | none |",
                "| JSR-001 | tasked | inspected | RS-001 |",
            ).replace("compliant_count: 85", "compliant_count: 84").replace("tasked_count: 0", "tasked_count: 1")
            report.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(validator.SpringReviewError, "Report tasked rows and RS tasks"):
                validator.validate_report(report, discovery, tasks, CHECKLIST, TASKS_SCRIPT)


if __name__ == "__main__":
    unittest.main()
