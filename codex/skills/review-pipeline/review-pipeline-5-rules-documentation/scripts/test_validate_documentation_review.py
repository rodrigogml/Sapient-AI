#!/usr/bin/env python3
"""Tests for documentation review artifact validation."""

from __future__ import annotations

import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("validate_documentation_review.py")
SPEC = importlib.util.spec_from_file_location("validate_documentation_review", SCRIPT)
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)
SKILL = Path(__file__).resolve().parents[1]
PIPELINE = SKILL.parent
CHECKLIST = SKILL / "references" / "documentation-checklist.md"
REGISTRY = PIPELINE / "shared" / "pipeline.json"
PIPELINE_SCRIPT = PIPELINE / "shared" / "scripts" / "review_pipeline.py"
TASKS_SCRIPT = PIPELINE / "shared" / "scripts" / "review_tasks.py"
PREDECESSOR = "review-pipeline-4-rules-database-mysql"
STAGE = validator.STAGE_ID


class DocumentationReviewValidatorTest(unittest.TestCase):
    def test_checklist_has_all_static_rules(self) -> None:
        rules = validator.validate_checklist(CHECKLIST)
        self.assertEqual(14, len(rules))
        self.assertEqual("direct", rules["DR-007"])

    def test_documentation_section_hash_normalizes_line_endings(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            lf_source = root / "lf.md"
            crlf_source = root / "crlf.md"
            content = "# Documentation\n- Rule one.\n- Rule two.\n"
            lf_source.write_bytes(content.encode("utf-8"))
            crlf_source.write_bytes(content.replace("\n", "\r\n").encode("utf-8"))
            self.assertEqual(
                validator.documentation_section_hash(lf_source),
                validator.documentation_section_hash(crlf_source),
            )

    def test_checklist_can_report_allowed_drift(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "AGENTS.md"
            source.write_text("# Documentation\n- Changed rule.\n", encoding="utf-8")
            self.assertEqual(14, len(validator.validate_checklist(CHECKLIST, source, allow_drift=True)))

    def test_report_template_contains_all_static_rows(self) -> None:
        template = (SKILL / "templates" / "rules-documentation.md").read_text(encoding="utf-8")
        row_ids = re.findall(r"^\| (DR-\d{3}) \|", template, re.MULTILINE)
        self.assertEqual(validator.STATIC_IDS, row_ids)

    def build_artifacts(self, root: Path, applicable: bool = True) -> tuple[Path, Path, Path]:
        review_id = "20260722_000"
        directory = root / "reviews" / review_id
        directory.mkdir(parents=True)
        registry_data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        included = ["project/docs/guide.md"]
        discovery = directory / "discovery.md"
        discovery.write_text("\n".join([
            "---", f'review_id: "{review_id}"', f'review_branch: "review-{review_id}"', 'status: "active"',
            f'pipeline_schema_version: {registry_data["schema_version"]}',
            f'pipeline_version: "{registry_data["pipeline_version"]}"', f'current_stage: "{STAGE}"',
            'stage_status: "completed"', 'baseline_commit: "abc123"',
            f'included_paths: {json.dumps(included)}', "---", "",
        ]), encoding="utf-8")

        tasks = directory / "tasks.md"
        tasks_module = validator.load_module(TASKS_SCRIPT, "review_tasks_test")
        tasks_module.initialize(tasks, review_id, "2026-07-22T10:00:00-03:00")
        fragment = root / "fragment.md"
        fragment.write_text("_No deferred tasks._\n", encoding="utf-8")
        tasks_module.append_stage(tasks, PREDECESSOR, "RD", fragment, "2026-07-22T10:30:00-03:00")
        tasks_module.append_stage(tasks, STAGE, "RDO", fragment, "2026-07-22T11:00:00-03:00")

        status = "completed" if applicable else "not-applicable"
        row_status = "compliant" if applicable else "not-applicable"
        roots = ["project/docs"] if applicable else []
        scoped = included if applicable else []
        impact = ["Developer guide for reviewed behavior"] if applicable else []
        rows = "\n".join(f"| {rule_id} | {row_status} | inspected | none |" for rule_id in validator.STATIC_IDS)
        embedded_hash = validator.checklist_hash(CHECKLIST.read_text(encoding="utf-8"))
        report = directory / "rules-documentation.md"
        report.write_text("\n".join([
            "---", f'review_id: "{review_id}"', f'review_branch: "review-{review_id}"', f'status: "{status}"',
            f'current_stage: "{STAGE}"', 'started_at: "2026-07-22T10:30:00-03:00"',
            'completed_at: "2026-07-22T11:00:00-03:00"', 'baseline_commit: "abc123"',
            'reviewed_commit: "abc123"', f'checklist_source_sha256: "{embedded_hash}"',
            'routed_documentation_section_sha256: "' + ("0" * 64) + '"', 'rule_sources: ["agent"]',
            f'documentation_roots: {json.dumps(roots)}', f'scoped_documentation: {json.dumps(scoped)}',
            'evidence_files: []', f'documentation_impact: {json.dumps(impact)}',
            f'compliant_count: {14 if applicable else 0}', 'fixed_count: 0', 'tasked_count: 0',
            f'not_applicable_count: {0 if applicable else 14}', 'blocked_count: 0', 'tasks_count: 0',
            "---", "", "## 3. Execution Checklist", "", "| Rule | Status | Sanitized evidence | Action/task |",
            "|---|---|---|---|", rows, "",
        ]), encoding="utf-8")
        return report, discovery, tasks

    def validate(self, report: Path, discovery: Path, tasks: Path) -> None:
        validator.validate_report(
            report, discovery, tasks, CHECKLIST, TASKS_SCRIPT, REGISTRY, PIPELINE_SCRIPT,
        )

    def test_valid_completed_and_not_applicable_reports(self) -> None:
        for applicable in (True, False):
            with self.subTest(applicable=applicable), tempfile.TemporaryDirectory() as temporary:
                self.validate(*self.build_artifacts(Path(temporary), applicable))

    def test_missing_predecessor_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            report, discovery, tasks = self.build_artifacts(root)
            tasks_module = validator.load_module(TASKS_SCRIPT, "review_tasks_missing_predecessor")
            tasks.unlink()
            tasks_module.initialize(tasks, "20260722_000", "2026-07-22T10:00:00-03:00")
            fragment = root / "fragment.md"
            tasks_module.append_stage(tasks, STAGE, "RDO", fragment, "2026-07-22T11:00:00-03:00")
            with self.assertRaisesRegex(validator.DocumentationReviewError, "predecessor"):
                self.validate(report, discovery, tasks)

    def test_tasked_row_requires_matching_documentation_task(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            content = report.read_text(encoding="utf-8").replace(
                "| DR-001 | compliant | inspected | none |",
                "| DR-001 | tasked | inspected | RDO-001 |",
            ).replace("compliant_count: 14", "compliant_count: 13").replace("tasked_count: 0", "tasked_count: 1")
            report.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(validator.DocumentationReviewError, "tasks do not match"):
                self.validate(report, discovery, tasks)

    def test_pipeline_version_drift_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            current = json.loads(REGISTRY.read_text(encoding="utf-8"))["pipeline_version"]
            discovery.write_text(
                discovery.read_text(encoding="utf-8").replace(
                    f'pipeline_version: "{current}"', 'pipeline_version: "0.0.0"'
                ), encoding="utf-8",
            )
            with self.assertRaisesRegex(validator.DocumentationReviewError, "pipeline version"):
                self.validate(report, discovery, tasks)

    def test_duplicate_scoped_documentation_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            content = report.read_text(encoding="utf-8").replace(
                'scoped_documentation: ["project/docs/guide.md"]',
                'scoped_documentation: ["project/docs/guide.md", "project/docs/guide.md"]',
            )
            report.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(validator.DocumentationReviewError, "duplicates"):
                self.validate(report, discovery, tasks)


if __name__ == "__main__":
    unittest.main()
