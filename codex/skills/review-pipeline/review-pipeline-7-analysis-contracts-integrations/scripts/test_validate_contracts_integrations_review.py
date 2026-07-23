#!/usr/bin/env python3
"""Tests for contracts-and-integrations artifact validation."""

from __future__ import annotations

import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("validate_contracts_integrations_review.py")
SPEC = importlib.util.spec_from_file_location("validate_contracts_integrations_review", SCRIPT)
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)
SKILL = Path(__file__).resolve().parents[1]
PIPELINE = SKILL.parent
CHECKLIST = SKILL / "references" / "contracts-integrations-checklist.md"
REGISTRY = PIPELINE / "shared" / "pipeline.json"
PIPELINE_SCRIPT = PIPELINE / "shared" / "scripts" / "review_pipeline.py"
TASKS_SCRIPT = PIPELINE / "shared" / "scripts" / "review_tasks.py"
PREDECESSOR = "review-pipeline-6-quality-tests"
STAGE = validator.STAGE_ID


class ContractsIntegrationsReviewValidatorTest(unittest.TestCase):
    def test_checklist_has_all_static_rules(self) -> None:
        rules = validator.validate_checklist(CHECKLIST)
        self.assertEqual(20, len(rules))
        self.assertEqual("conditional", rules["CIR-017"])

    def test_checklist_hash_is_stable_across_outer_line_endings(self) -> None:
        content = CHECKLIST.read_text(encoding="utf-8")
        self.assertEqual(
            validator.checklist_rules_hash(content),
            validator.checklist_rules_hash(content.replace("\n", "\r\n")),
        )

    def test_report_template_contains_all_static_rows(self) -> None:
        template = (SKILL / "templates" / "analysis-contracts-integrations.md").read_text(encoding="utf-8")
        row_ids = re.findall(r"^\| (CIR-\d{3}) \|", template, re.MULTILINE)
        self.assertEqual(validator.STATIC_IDS, row_ids)

    def build_artifacts(self, root: Path, applicable: bool = True) -> tuple[Path, Path, Path]:
        review_id = "20260722_003"
        directory = root / "reviews" / review_id
        directory.mkdir(parents=True)
        registry_data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        included = ["src/order_controller.py"]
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
        tasks_module.append_stage(tasks, PREDECESSOR, "QT", fragment, "2026-07-22T10:30:00-03:00")
        tasks_module.append_stage(tasks, STAGE, "CI", fragment, "2026-07-22T11:00:00-03:00")

        status = "completed" if applicable else "not-applicable"
        row_status = "compliant" if applicable else "not-applicable"
        roots = ["."] if applicable else []
        scoped = included if applicable else []
        evidence = ["src/order_service.py"] if applicable else []
        commands = ["python -m compileall src"] if applicable else []
        boundary = "| IB-001 | HTTP inbound | order controller | order service | request schema | aligned | none |" if applicable else ""
        rule_rows = "\n".join(f"| {rule_id} | {row_status} | inspected | none |" for rule_id in validator.STATIC_IDS)
        digest = validator.checklist_rules_hash(CHECKLIST.read_text(encoding="utf-8"))
        report = directory / "analysis-contracts-integrations.md"
        report.write_text("\n".join([
            "---", f'review_id: "{review_id}"', f'review_branch: "review-{review_id}"', f'status: "{status}"',
            f'current_stage: "{STAGE}"', 'started_at: "2026-07-22T10:30:00-03:00"',
            'completed_at: "2026-07-22T11:00:00-03:00"', 'baseline_commit: "abc123"',
            'reviewed_commit: "abc123"', f'checklist_rules_sha256: "{digest}"', 'rule_sources: ["protocol"]',
            f'project_roots: {json.dumps(roots)}', f'scoped_files: {json.dumps(scoped)}',
            f'evidence_files: {json.dumps(evidence)}', f'validation_commands: {json.dumps(commands)}',
            f'boundary_count: {1 if applicable else 0}', f'aligned_boundary_count: {1 if applicable else 0}',
            'partial_boundary_count: 0', 'mismatch_boundary_count: 0', 'blocked_boundary_count: 0',
            f'compliant_count: {20 if applicable else 0}', 'fixed_count: 0', 'tasked_count: 0',
            f'not_applicable_count: {0 if applicable else 20}', 'blocked_count: 0', 'tasks_count: 0',
            "---", "", "## 3. Integration Boundary Matrix", "", boundary, "",
            "## 4. Analysis Checklist", "", rule_rows, "",
        ]), encoding="utf-8")
        return report, discovery, tasks

    def validate(self, report: Path, discovery: Path, tasks: Path) -> None:
        validator.validate_report(report, discovery, tasks, CHECKLIST, TASKS_SCRIPT, REGISTRY, PIPELINE_SCRIPT)

    def test_valid_completed_and_not_applicable_reports(self) -> None:
        for applicable in (True, False):
            with self.subTest(applicable=applicable), tempfile.TemporaryDirectory() as temporary:
                self.validate(*self.build_artifacts(Path(temporary), applicable))

    def test_boundary_mismatch_requires_task_reference(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            report.write_text(
                report.read_text(encoding="utf-8")
                .replace("| aligned | none |", "| mismatch | none |")
                .replace("aligned_boundary_count: 1", "aligned_boundary_count: 0")
                .replace("mismatch_boundary_count: 0", "mismatch_boundary_count: 1"),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(validator.ContractsIntegrationsReviewError, "must reference a task"):
                self.validate(report, discovery, tasks)

    def test_checklist_hash_mismatch_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            report.write_text(
                re.sub(
                    r'checklist_rules_sha256: "[0-9a-f]{64}"',
                    'checklist_rules_sha256: "' + ("0" * 64) + '"',
                    report.read_text(encoding="utf-8"),
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(validator.ContractsIntegrationsReviewError, "ordered checklist rules"):
                self.validate(report, discovery, tasks)

    def test_fixed_count_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            report.write_text(report.read_text(encoding="utf-8").replace("fixed_count: 0", "fixed_count: 1"), encoding="utf-8")
            with self.assertRaisesRegex(validator.ContractsIntegrationsReviewError, "read-only"):
                self.validate(report, discovery, tasks)

    def test_missing_predecessor_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            report, discovery, tasks = self.build_artifacts(root)
            tasks_module = validator.load_module(TASKS_SCRIPT, "review_tasks_missing_predecessor")
            tasks.unlink()
            tasks_module.initialize(tasks, "20260722_003", "2026-07-22T10:00:00-03:00")
            fragment = root / "fragment.md"
            tasks_module.append_stage(tasks, STAGE, "CI", fragment, "2026-07-22T11:00:00-03:00")
            with self.assertRaisesRegex(validator.ContractsIntegrationsReviewError, "predecessor"):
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
            with self.assertRaisesRegex(validator.ContractsIntegrationsReviewError, "pipeline version"):
                self.validate(report, discovery, tasks)

    def test_duplicate_scoped_file_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            report.write_text(
                report.read_text(encoding="utf-8").replace(
                    'scoped_files: ["src/order_controller.py"]',
                    'scoped_files: ["src/order_controller.py", "src/order_controller.py"]',
                ), encoding="utf-8",
            )
            with self.assertRaisesRegex(validator.ContractsIntegrationsReviewError, "duplicates"):
                self.validate(report, discovery, tasks)


if __name__ == "__main__":
    unittest.main()
