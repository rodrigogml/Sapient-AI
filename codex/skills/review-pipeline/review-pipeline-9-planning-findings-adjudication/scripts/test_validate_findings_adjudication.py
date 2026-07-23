#!/usr/bin/env python3
"""Tests for findings-adjudication artifact validation."""

from __future__ import annotations

import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("validate_findings_adjudication.py")
SPEC = importlib.util.spec_from_file_location("validate_findings_adjudication", SCRIPT)
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)
SKILL = Path(__file__).resolve().parents[1]
PIPELINE = SKILL.parent
POLICY = SKILL / "references" / "adjudication-policy.md"
REGISTRY = PIPELINE / "shared" / "pipeline.json"
PIPELINE_SCRIPT = PIPELINE / "shared" / "scripts" / "review_pipeline.py"
TASKS_SCRIPT = PIPELINE / "shared" / "scripts" / "review_tasks.py"
STAGE = validator.STAGE_ID


class FindingsAdjudicationValidatorTest(unittest.TestCase):
    def test_policy_has_all_static_rules(self) -> None:
        rules = validator.validate_policy(POLICY)
        self.assertEqual(15, len(rules))
        self.assertEqual("conditional", rules["APR-013"])

    def test_policy_hash_is_stable_across_outer_line_endings(self) -> None:
        content = POLICY.read_text(encoding="utf-8")
        self.assertEqual(
            validator.policy_rules_hash(content),
            validator.policy_rules_hash(content.replace("\n", "\r\n")),
        )

    def test_report_template_contains_all_static_rows(self) -> None:
        template = (SKILL / "templates" / "findings-adjudication.md").read_text(encoding="utf-8")
        row_ids = re.findall(r"^\| (APR-\d{3}) \|", template, re.MULTILINE)
        self.assertEqual(validator.STATIC_IDS, row_ids)

    @staticmethod
    def task_fragment(task_id: str, risk: str, recommendation: str, dependencies: str) -> str:
        return "\n".join([
            f"### {task_id} — Review finding {task_id}", "", "**Rules**: TEST-001",
            f"**Files**: src/{task_id.lower()}.py", f"**Finding**: finding for {task_id}",
            f"**Evidence**: evidence for {task_id}", f"**Expected outcome**: outcome for {task_id}",
            f"**Risk**: {risk}", f"**Recommended execution**: {recommendation}",
            f"**Validation**: validate {task_id}", f"**Dependencies**: {dependencies}",
            f"**Origin**: report.md#{task_id.lower()}", "",
        ])

    def build_artifacts(
        self,
        root: Path,
        *,
        empty: bool = False,
        supersede_qt: bool = False,
    ) -> tuple[Path, Path, Path]:
        review_id = "20260722_006"
        directory = root / "reviews" / review_id
        directory.mkdir(parents=True)
        registry_data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        stage = next(item for item in registry_data["stages"] if item["id"] == STAGE)
        prior = [item for item in registry_data["stages"] if item["order"] < stage["order"]]
        expected_reports = [item["report"] for item in prior if item["order"] > 1]
        for source_stage in (item for item in prior if item["order"] > 1):
            filename = source_stage["report"]
            (directory / filename).write_text("\n".join([
                "---", f'review_id: "{review_id}"', f'review_branch: "review-{review_id}"',
                'status: "completed"', f'current_stage: "{source_stage["id"]}"',
                'baseline_commit: "abc123"', "---", "", f"# Source {filename}", "",
            ]), encoding="utf-8")

        discovery = directory / "discovery.md"
        discovery.write_text("\n".join([
            "---", f'review_id: "{review_id}"', f'review_branch: "review-{review_id}"',
            'status: "active"', f'pipeline_schema_version: {registry_data["schema_version"]}',
            f'pipeline_version: "{registry_data["pipeline_version"]}"', f'current_stage: "{STAGE}"',
            'stage_status: "completed"', 'baseline_commit: "abc123"',
            'included_paths: ["src"]', "---", "",
        ]), encoding="utf-8")

        tasks_module = validator.load_module(TASKS_SCRIPT, "review_tasks_adjudication_test")
        tasks = directory / "tasks.md"
        tasks_module.initialize(tasks, review_id, "2026-07-22T10:00:00-03:00")
        empty_fragment = root / "empty.md"
        empty_fragment.write_text("_No deferred tasks._\n", encoding="utf-8")
        fragments = {
            "RJ": self.task_fragment("RJ-001", "low", "autonomous-candidate", "none"),
            "QT": self.task_fragment("QT-001", "medium", "autonomous-candidate", "RJ-001"),
            "BG": self.task_fragment("BG-001", "high", "user-review-candidate", "none"),
        }
        for index, item in enumerate((item for item in prior if item["contributes_tasks"]), 1):
            fragment = empty_fragment
            if not empty and item["task_prefix"] in fragments:
                fragment = root / f'{item["task_prefix"].lower()}.md'
                fragment.write_text(fragments[item["task_prefix"]], encoding="utf-8")
            tasks_module.append_stage(
                tasks, item["id"], item["task_prefix"], fragment,
                f"2026-07-22T10:{index:02d}:00-03:00",
            )

        source_hashes = [
            f"{filename}:{validator.sha256_bytes((directory / filename).read_bytes())}"
            for filename in expected_reports
        ]
        tasks_content = tasks.read_text(encoding="utf-8")
        policy_hash = validator.policy_rules_hash(POLICY.read_text(encoding="utf-8"))
        policy_rows = "\n".join(
            f"| {rule_id} | satisfied | policy inspected | none |" for rule_id in validator.STATIC_IDS
        )

        task_rows = ""
        relationship_rows = ""
        question_rows = ""
        wave_rows = ""
        counts = {"autonomous": 0, "user_review": 0, "superseded": 0}
        relationship_count = 0
        wave_count = 0
        question_count = 0
        if not empty:
            qt_route = "superseded" if supersede_qt else "autonomous"
            qt_related = "RJ-001" if supersede_qt else "none"
            task_rows = "\n".join([
                "| RJ-001 | low | autonomous-candidate | autonomous | none | not-required | bounded correction |",
                f"| QT-001 | medium | autonomous-candidate | {qt_route} | {qt_related} | not-required | "
                f"{'duplicate validation covered by RJ-001' if supersede_qt else 'execute after RJ-001'} |",
                "| BG-001 | high | user-review-candidate | user-review | none | pending-user | policy decision required |",
            ])
            counts = {"autonomous": 1 if supersede_qt else 2, "user_review": 1, "superseded": 1 if supersede_qt else 0}
            question_rows = "| Q-001 | BG-001 | Approve the high-risk behavioral change and its consequences? | defer |"
            question_count = 1
            if supersede_qt:
                relationship_rows = "| REL-001 | duplicate | QT-001, RJ-001 | RJ-001 fully covers the outcome |"
                relationship_count = 1
                wave_rows = "| W-001 | RJ-001 | none | validate RJ-001 |"
                wave_count = 1
            else:
                wave_rows = "\n".join([
                    "| W-001 | RJ-001 | none | validate RJ-001 |",
                    "| W-002 | QT-001 | W-001 | validate QT-001 |",
                ])
                wave_count = 2

        report = directory / "findings-adjudication.md"
        report.write_text("\n".join([
            "---", f'review_id: "{review_id}"', f'review_branch: "review-{review_id}"',
            'status: "completed"', f'current_stage: "{STAGE}"',
            'started_at: "2026-07-22T11:00:00-03:00"', 'completed_at: "2026-07-22T11:30:00-03:00"',
            'baseline_commit: "abc123"', 'reviewed_commit: "abc123"',
            f'policy_rules_sha256: "{policy_hash}"', f'reviewed_reports: {json.dumps(expected_reports)}',
            f'source_report_hashes: {json.dumps(source_hashes)}',
            f'tasks_file_sha256: "{validator.sha256_bytes(tasks.read_bytes())}"',
            f'task_contributions_sha256: "{validator.task_contributions_hash(tasks_content, tasks_module)}"',
            f'task_count: {0 if empty else 3}', f'autonomous_count: {counts["autonomous"]}',
            f'user_review_count: {counts["user_review"]}', f'superseded_count: {counts["superseded"]}',
            'rejected_count: 0', 'blocked_count: 0', f'relationship_count: {relationship_count}',
            f'execution_wave_count: {wave_count}', f'question_count: {question_count}',
            'satisfied_policy_count: 15', 'user_review_policy_count: 0', 'blocked_policy_count: 0',
            'fixed_count: 0', "---", "", "## 2. Task Adjudication Matrix", "", task_rows, "",
            "## 3. Relationships", "", relationship_rows, "", "## 4. Adjudication Policy", "",
            policy_rows, "", "## 5. User Decisions Required", "", question_rows, "",
            "## 6. Autonomous Execution Waves", "", wave_rows, "",
        ]), encoding="utf-8")
        return report, discovery, tasks

    def validate(self, report: Path, discovery: Path, tasks: Path) -> None:
        validator.validate_report(report, discovery, tasks, POLICY, TASKS_SCRIPT, REGISTRY, PIPELINE_SCRIPT)

    def test_valid_standard_empty_and_superseded_reports(self) -> None:
        for options in ({}, {"empty": True}, {"supersede_qt": True}):
            with self.subTest(options=options), tempfile.TemporaryDirectory() as temporary:
                self.validate(*self.build_artifacts(Path(temporary), **options))

    def test_high_risk_task_cannot_be_autonomous(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            content = report.read_text(encoding="utf-8")
            content = content.replace(
                "| BG-001 | high | user-review-candidate | user-review | none | pending-user |",
                "| BG-001 | high | user-review-candidate | autonomous | none | not-required |",
            ).replace("autonomous_count: 2", "autonomous_count: 3").replace("user_review_count: 1", "user_review_count: 0")
            report.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(validator.FindingsAdjudicationError, "cannot be routed autonomously"):
                self.validate(report, discovery, tasks)

    def test_missing_task_coverage_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            content = re.sub(r"(?m)^\| QT-001 .*\n", "", report.read_text(encoding="utf-8"))
            report.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(validator.FindingsAdjudicationError, "cover every immutable task"):
                self.validate(report, discovery, tasks)

    def test_user_review_task_requires_question(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            content = re.sub(r"(?m)^\| Q-001 .*\n", "", report.read_text(encoding="utf-8"))
            content = content.replace("question_count: 1", "question_count: 0")
            report.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(validator.FindingsAdjudicationError, "Questions must cover"):
                self.validate(report, discovery, tasks)

    def test_non_autonomous_task_cannot_be_scheduled(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            content = report.read_text(encoding="utf-8").replace(
                "| W-001 | RJ-001 | none |", "| W-001 | RJ-001, BG-001 | none |"
            )
            report.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(validator.FindingsAdjudicationError, "invalid or duplicate task"):
                self.validate(report, discovery, tasks)

    def test_missing_dependency_wave_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            report.write_text(
                report.read_text(encoding="utf-8").replace("| W-002 | QT-001 | W-001 |", "| W-002 | QT-001 | none |"),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(validator.FindingsAdjudicationError, "omits a dependency wave"):
                self.validate(report, discovery, tasks)

    def test_superseded_task_requires_duplicate_relationship(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary), supersede_qt=True)
            content = re.sub(r"(?m)^\| REL-001 .*\n", "", report.read_text(encoding="utf-8"))
            content = content.replace("relationship_count: 1", "relationship_count: 0")
            report.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(validator.FindingsAdjudicationError, "lacks a duplicate relationship"):
                self.validate(report, discovery, tasks)

    def test_tasks_hash_mismatch_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            report.write_text(
                re.sub(r'tasks_file_sha256: "[0-9a-f]{64}"', f'tasks_file_sha256: "{"0" * 64}"', report.read_text(encoding="utf-8")),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(validator.FindingsAdjudicationError, "tasks_file_sha256"):
                self.validate(report, discovery, tasks)

    def test_existing_executor_event_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            tasks_module = validator.load_module(TASKS_SCRIPT, "review_tasks_existing_event")
            tasks_module.append_event(
                tasks, "RJ-001", "accepted", "2026-07-22T12:00:00-03:00", "agent", "none",
                "findings-adjudication.md#RJ-001", "accept bounded task", "adjudication route autonomous",
            )
            with self.assertRaisesRegex(validator.FindingsAdjudicationError, "ledger must be untouched"):
                self.validate(report, discovery, tasks)

    def test_source_hash_mismatch_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            source = report.parent / "rules-java-code.md"
            source.write_text(source.read_text(encoding="utf-8") + "changed\n", encoding="utf-8")
            with self.assertRaisesRegex(validator.FindingsAdjudicationError, "source_report_hashes"):
                self.validate(report, discovery, tasks)

    def test_pipeline_version_drift_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            current = json.loads(REGISTRY.read_text(encoding="utf-8"))["pipeline_version"]
            discovery.write_text(
                discovery.read_text(encoding="utf-8").replace(f'pipeline_version: "{current}"', 'pipeline_version: "0.0.0"'),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(validator.FindingsAdjudicationError, "pipeline version"):
                self.validate(report, discovery, tasks)

    def test_fixed_count_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks = self.build_artifacts(Path(temporary))
            report.write_text(report.read_text(encoding="utf-8").replace("fixed_count: 0", "fixed_count: 1"), encoding="utf-8")
            with self.assertRaisesRegex(validator.FindingsAdjudicationError, "read-only"):
                self.validate(report, discovery, tasks)


if __name__ == "__main__":
    unittest.main()
