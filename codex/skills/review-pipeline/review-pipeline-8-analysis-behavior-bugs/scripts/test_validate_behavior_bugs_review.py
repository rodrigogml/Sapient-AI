#!/usr/bin/env python3
"""Tests for behavioral-bug analysis artifact validation."""

from __future__ import annotations

import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("validate_behavior_bugs_review.py")
SPEC = importlib.util.spec_from_file_location("validate_behavior_bugs_review", SCRIPT)
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)
SKILL = Path(__file__).resolve().parents[1]
PIPELINE = SKILL.parent
CHECKLIST = SKILL / "references" / "behavior-bugs-checklist.md"
REGISTRY = PIPELINE / "shared" / "pipeline.json"
PIPELINE_SCRIPT = PIPELINE / "shared" / "scripts" / "review_pipeline.py"
TASKS_SCRIPT = PIPELINE / "shared" / "scripts" / "review_tasks.py"
PREDECESSOR = "review-pipeline-7-analysis-contracts-integrations"
STAGE = validator.STAGE_ID


class BehaviorBugsReviewValidatorTest(unittest.TestCase):
    def test_checklist_has_all_static_rules(self) -> None:
        rules = validator.validate_checklist(CHECKLIST)
        self.assertEqual(24, len(rules))
        self.assertEqual("conditional", rules["BAR-023"])

    def test_checklist_hash_is_stable_across_outer_line_endings(self) -> None:
        content = CHECKLIST.read_text(encoding="utf-8")
        self.assertEqual(
            validator.checklist_rules_hash(content),
            validator.checklist_rules_hash(content.replace("\n", "\r\n")),
        )

    def test_report_template_contains_all_static_rows(self) -> None:
        template = (SKILL / "templates" / "analysis-behavior-bugs.md").read_text(encoding="utf-8")
        row_ids = re.findall(r"^\| (BAR-\d{3}) \|", template, re.MULTILINE)
        self.assertEqual(validator.STATIC_IDS, row_ids)

    def build_artifacts(
        self,
        root: Path,
        applicable: bool = True,
        candidate_status: str = "dismissed",
    ) -> tuple[Path, Path, Path]:
        review_id = "20260722_005"
        directory = root / "reviews" / review_id
        directory.mkdir(parents=True)
        registry_data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        included = ["src/transfer.py"]
        discovery = directory / "discovery.md"
        discovery.write_text("\n".join([
            "---", f'review_id: "{review_id}"', f'review_branch: "review-{review_id}"',
            'status: "active"', f'pipeline_schema_version: {registry_data["schema_version"]}',
            f'pipeline_version: "{registry_data["pipeline_version"]}"', f'current_stage: "{STAGE}"',
            'stage_status: "completed"', 'baseline_commit: "abc123"',
            f'included_paths: {json.dumps(included)}', "---", "",
        ]), encoding="utf-8")

        tasks = directory / "tasks.md"
        tasks_module = validator.load_module(TASKS_SCRIPT, "review_tasks_test")
        tasks_module.initialize(tasks, review_id, "2026-07-22T10:00:00-03:00")
        empty_fragment = root / "empty-fragment.md"
        empty_fragment.write_text("_No deferred tasks._\n", encoding="utf-8")
        tasks_module.append_stage(tasks, PREDECESSOR, "CI", empty_fragment, "2026-07-22T10:30:00-03:00")

        task_count = 1 if applicable and candidate_status != "dismissed" else 0
        stage_fragment = empty_fragment
        if task_count:
            stage_fragment = root / "bug-fragment.md"
            stage_fragment.write_text("\n".join([
                "### BG-001 — Preserve source balance when destination is absent", "",
                "**Rules**: BAR-004", "**Files**: src/transfer.py",
                "**Finding**: source balance is debited before destination validation",
                "**Evidence**: deterministic trace through the failure path",
                "**Expected outcome**: a failed transfer changes no balance", "**Risk**: high",
                "**Recommended execution**: autonomous-candidate",
                "**Validation**: reproduce in a disposable in-memory mapping",
                "**Dependencies**: none", "**Origin**: analysis-behavior-bugs.md#bf-001", "",
            ]), encoding="utf-8")
        tasks_module.append_stage(tasks, STAGE, "BG", stage_fragment, "2026-07-22T11:00:00-03:00")

        status = "completed" if applicable else "not-applicable"
        row_status = "compliant" if applicable else "not-applicable"
        roots = ["."] if applicable else []
        scoped = included if applicable else []
        evidence = ["src/transfer.py"] if applicable else []
        commands = ["python -m unittest"] if applicable else []
        candidate = ""
        candidate_counts = {name: 0 for name in ("confirmed", "probable", "dismissed", "blocked")}
        if applicable:
            candidate_counts[candidate_status] = 1
            action = "none" if candidate_status == "dismissed" else "BG-001"
            candidate = (
                "| BF-001 | source balance may change on failure | missing destination | "
                f"atomic transfer | high | high | {candidate_status} | deterministic path | {action} |"
            )
        rule_rows = "\n".join(
            f"| {rule_id} | {row_status} | inspected | none |" for rule_id in validator.STATIC_IDS
        )
        digest = validator.checklist_rules_hash(CHECKLIST.read_text(encoding="utf-8"))
        report = directory / "analysis-behavior-bugs.md"
        report.write_text("\n".join([
            "---", f'review_id: "{review_id}"', f'review_branch: "review-{review_id}"',
            f'status: "{status}"', f'current_stage: "{STAGE}"',
            'started_at: "2026-07-22T10:30:00-03:00"', 'completed_at: "2026-07-22T11:00:00-03:00"',
            'baseline_commit: "abc123"', 'reviewed_commit: "abc123"',
            f'checklist_rules_sha256: "{digest}"', 'rule_sources: ["protocol"]',
            f'project_roots: {json.dumps(roots)}', f'scoped_files: {json.dumps(scoped)}',
            f'evidence_files: {json.dumps(evidence)}', f'reproduction_commands: {json.dumps(commands)}',
            f'candidate_count: {1 if applicable else 0}',
            f'confirmed_count: {candidate_counts["confirmed"]}',
            f'probable_count: {candidate_counts["probable"]}',
            f'dismissed_count: {candidate_counts["dismissed"]}',
            f'blocked_candidate_count: {candidate_counts["blocked"]}',
            f'high_critical_count: {1 if applicable else 0}',
            f'compliant_count: {24 if applicable else 0}', 'fixed_count: 0', 'tasked_count: 0',
            f'not_applicable_count: {0 if applicable else 24}', 'blocked_count: 0',
            f'tasks_count: {task_count}', "---", "", "## 3. Bug Candidate Matrix", "", candidate, "",
            "## 4. Analysis Checklist", "", rule_rows, "",
        ]), encoding="utf-8")
        return report, discovery, tasks

    def validate(self, report: Path, discovery: Path, tasks: Path) -> None:
        validator.validate_report(report, discovery, tasks, CHECKLIST, TASKS_SCRIPT, REGISTRY, PIPELINE_SCRIPT)

    def test_valid_completed_and_not_applicable_reports(self) -> None:
        for applicable in (True, False):
            with self.subTest(applicable=applicable), tempfile.TemporaryDirectory() as temporary:
                self.validate(*self.build_artifacts(Path(temporary), applicable))

    def test_valid_confirmed_candidate_with_task(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            self.validate(*self.build_artifacts(Path(temporary), candidate_status="confirmed"))

    def test_active_candidate_without_task_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            content = report.read_text(encoding="utf-8").replace("| dismissed |", "| probable |")
            content = content.replace("probable_count: 0", "probable_count: 1").replace("dismissed_count: 1", "dismissed_count: 0")
            report.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(validator.BehaviorBugsReviewError, "must reference a task"):
                self.validate(report, discovery, tasks)

    def test_dismissed_candidate_with_task_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            report.write_text(
                report.read_text(encoding="utf-8").replace("| deterministic path | none |", "| deterministic path | CI-001 |"),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(validator.BehaviorBugsReviewError, "must not reference a task"):
                self.validate(report, discovery, tasks)

    def test_checklist_hash_mismatch_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            report.write_text(
                re.sub(r'checklist_rules_sha256: "[0-9a-f]{64}"', f'checklist_rules_sha256: "{"0" * 64}"', report.read_text(encoding="utf-8")),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(validator.BehaviorBugsReviewError, "ordered checklist rules"):
                self.validate(report, discovery, tasks)

    def test_fixed_count_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            report.write_text(report.read_text(encoding="utf-8").replace("fixed_count: 0", "fixed_count: 1"), encoding="utf-8")
            with self.assertRaisesRegex(validator.BehaviorBugsReviewError, "read-only"):
                self.validate(report, discovery, tasks)

    def test_missing_predecessor_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            report, discovery, tasks = self.build_artifacts(root)
            tasks_module = validator.load_module(TASKS_SCRIPT, "review_tasks_missing_predecessor")
            tasks.unlink()
            tasks_module.initialize(tasks, "20260722_005", "2026-07-22T10:00:00-03:00")
            fragment = root / "empty-fragment.md"
            tasks_module.append_stage(tasks, STAGE, "BG", fragment, "2026-07-22T11:00:00-03:00")
            with self.assertRaisesRegex(validator.BehaviorBugsReviewError, "predecessor"):
                self.validate(report, discovery, tasks)

    def test_pipeline_version_drift_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            current = json.loads(REGISTRY.read_text(encoding="utf-8"))["pipeline_version"]
            discovery.write_text(
                discovery.read_text(encoding="utf-8").replace(f'pipeline_version: "{current}"', 'pipeline_version: "0.0.0"'),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(validator.BehaviorBugsReviewError, "pipeline version"):
                self.validate(report, discovery, tasks)

    def test_duplicate_scoped_file_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            report.write_text(
                report.read_text(encoding="utf-8").replace(
                    'scoped_files: ["src/transfer.py"]', 'scoped_files: ["src/transfer.py", "src/transfer.py"]'
                ), encoding="utf-8",
            )
            with self.assertRaisesRegex(validator.BehaviorBugsReviewError, "duplicates"):
                self.validate(report, discovery, tasks)


if __name__ == "__main__":
    unittest.main()
