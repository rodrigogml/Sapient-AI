#!/usr/bin/env python3
"""Tests for final correction-execution artifact validation."""

from __future__ import annotations

import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("validate_corrections_execution.py")
SPEC = importlib.util.spec_from_file_location("validate_corrections_execution", SCRIPT)
assert SPEC and SPEC.loader
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)
SKILL = Path(__file__).resolve().parents[1]
PIPELINE = SKILL.parent
POLICY = SKILL / "references" / "execution-policy.md"
REGISTRY = PIPELINE / "shared" / "pipeline.json"
PIPELINE_SCRIPT = PIPELINE / "shared" / "scripts" / "review_pipeline.py"
TASKS_SCRIPT = PIPELINE / "shared" / "scripts" / "review_tasks.py"
STAGE = validator.STAGE_ID


class CorrectionsExecutionValidatorTest(unittest.TestCase):
    def test_policy_has_all_static_rules(self) -> None:
        rules = validator.validate_policy(POLICY)
        self.assertEqual(18, len(rules))
        self.assertEqual("conditional", rules["EXR-015"])

    def test_policy_hash_is_stable_across_outer_line_endings(self) -> None:
        content = POLICY.read_text(encoding="utf-8")
        self.assertEqual(
            validator.policy_rules_hash(content),
            validator.policy_rules_hash(content.replace("\n", "\r\n")),
        )

    def test_report_template_contains_all_static_rows(self) -> None:
        template = (SKILL / "templates" / "corrections-execution.md").read_text(encoding="utf-8")
        self.assertEqual(
            validator.STATIC_IDS,
            re.findall(r"^\| (EXR-\d{3}) \|", template, re.MULTILINE),
        )

    @staticmethod
    def task_fragment(task_id: str, risk: str, recommendation: str) -> str:
        return "\n".join([
            f"### {task_id} — Correction {task_id}", "", "**Rules**: TEST-001",
            f"**Files**: src/{task_id.lower()}.py", f"**Finding**: finding {task_id}",
            f"**Evidence**: evidence {task_id}", f"**Expected outcome**: outcome {task_id}",
            f"**Risk**: {risk}", f"**Recommended execution**: {recommendation}",
            f"**Validation**: validate {task_id}", "**Dependencies**: none",
            f"**Origin**: source.md#{task_id.lower()}", "",
        ])

    def build_artifacts(
        self,
        root: Path,
        *,
        blocked: bool = False,
        sensitive_actor: str = "user",
    ) -> tuple[Path, Path, Path, Path]:
        review_id = "20260722_008"
        directory = root / "reviews" / review_id
        directory.mkdir(parents=True)
        registry_data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        stage = next(item for item in registry_data["stages"] if item["id"] == STAGE)
        prior = [item for item in registry_data["stages"] if item["order"] < stage["order"]]

        tasks_module = validator.load_module(TASKS_SCRIPT, "review_tasks_execution_test")
        tasks = directory / "tasks.md"
        tasks_module.initialize(tasks, review_id, "2026-07-22T10:00:00-03:00")
        empty_fragment = root / "empty.md"
        empty_fragment.write_text("_No deferred tasks._\n", encoding="utf-8")
        fragments = {
            "RJ": self.task_fragment("RJ-001", "low", "autonomous-candidate"),
            "CI": self.task_fragment("CI-001", "high", "user-review-candidate"),
        }
        for index, item in enumerate((item for item in prior if item["contributes_tasks"]), 1):
            fragment = empty_fragment
            if item["task_prefix"] in fragments:
                fragment = root / f'{item["task_prefix"].lower()}.md'
                fragment.write_text(fragments[item["task_prefix"]], encoding="utf-8")
            tasks_module.append_stage(
                tasks, item["id"], item["task_prefix"], fragment,
                f"2026-07-22T10:{index:02d}:00-03:00",
            )

        contributions_hash = validator.task_contributions_hash(tasks.read_text(encoding="utf-8"), tasks_module)
        adjudication = directory / "findings-adjudication.md"
        adjudication.write_text("\n".join([
            "---", f'review_id: "{review_id}"', f'review_branch: "review-{review_id}"',
            'status: "completed"', f'current_stage: "{validator.ADJUDICATION_STAGE}"',
            'baseline_commit: "abc123"', f'task_contributions_sha256: "{contributions_hash}"',
            "---", "", "## Task matrix", "",
            "| RJ-001 | low | autonomous-candidate | autonomous | none | not-required | bounded |",
            "| CI-001 | high | user-review-candidate | user-review | none | pending-user | sensitive |", "",
        ]), encoding="utf-8")

        def event(task: str, status: str, actor: str, wave: str, suffix: str) -> None:
            tasks_module.append_event(
                tasks, task, status, f"2026-07-22T11:{suffix}:00-03:00", actor, wave,
                "findings-adjudication.md", f"{task} {status}", f"evidence {task} {status}",
            )

        event("RJ-001", "accepted", "agent", "none", "01")
        event("RJ-001", "in-progress", "agent", "EW-001", "02")
        event("RJ-001", "completed", "agent", "EW-001", "03")
        if blocked:
            event("CI-001", "blocked", sensitive_actor, "none", "04")
        else:
            event("CI-001", "accepted", sensitive_actor, "none", "04")
            event("CI-001", "in-progress", "agent", "EW-002", "05")
            event("CI-001", "completed", "agent", "EW-002", "06")

        report_status = "blocked" if blocked else "completed"
        discovery = directory / "discovery.md"
        discovery.write_text("\n".join([
            "---", f'review_id: "{review_id}"', f'review_branch: "review-{review_id}"',
            f'status: "{"active" if blocked else "completed"}"',
            f'pipeline_schema_version: {registry_data["schema_version"]}',
            f'pipeline_version: "{registry_data["pipeline_version"]}"', f'current_stage: "{STAGE}"',
            f'stage_status: "{report_status}"', 'baseline_commit: "abc123"', "---", "",
        ]), encoding="utf-8")

        adjudication_hash = validator.sha256_bytes(adjudication.read_bytes())
        policy_hash = validator.policy_rules_hash(POLICY.read_text(encoding="utf-8"))
        if blocked:
            changed_files = ["src/rj-001.py"]
            decision = "| UD-001 | CI-001 | deferred | user explicitly deferred the contract |"
            results = [
                "| RJ-001 | autonomous | completed | EVT-001, EVT-002, EVT-003 | src/rj-001.py | tests passed | corrected |",
                "| CI-001 | user-review | blocked | EVT-004 | none | not run | deferred by user |",
            ]
            waves = ["| EW-001 | RJ-001 | completed | src/rj-001.py | tests | passed |"]
            counts = {"completed": 1, "blocked": 1, "fixed": 1, "waves": 1, "satisfied": 17, "policy_blocked": 1}
        else:
            changed_files = ["src/ci-001.py", "src/rj-001.py"]
            decision = "| UD-001 | CI-001 | accepted | user approved the contract |"
            results = [
                "| RJ-001 | autonomous | completed | EVT-001, EVT-002, EVT-003 | src/rj-001.py | tests passed | corrected |",
                "| CI-001 | user-review | completed | EVT-004, EVT-005, EVT-006 | src/ci-001.py | tests passed | corrected |",
            ]
            waves = [
                "| EW-001 | RJ-001 | completed | src/rj-001.py | tests | passed |",
                "| EW-002 | CI-001 | completed | src/ci-001.py | tests | passed |",
            ]
            counts = {"completed": 2, "blocked": 0, "fixed": 2, "waves": 2, "satisfied": 18, "policy_blocked": 0}
        policy_rows = []
        for rule_id in validator.STATIC_IDS:
            status = "blocked" if blocked and rule_id == "EXR-018" else "satisfied"
            action = "CI-001" if status == "blocked" else "none"
            policy_rows.append(f"| {rule_id} | {status} | inspected | {action} |")

        report = directory / "corrections-execution.md"
        report.write_text("\n".join([
            "---", f'review_id: "{review_id}"', f'review_branch: "review-{review_id}"',
            f'status: "{report_status}"', f'current_stage: "{STAGE}"',
            'started_at: "2026-07-22T11:00:00-03:00"', 'completed_at: "2026-07-22T12:00:00-03:00"',
            'baseline_commit: "abc123"', 'execution_base_commit: "def456"',
            f'adjudication_report_sha256: "{adjudication_hash}"',
            f'task_contributions_sha256: "{contributions_hash}"', f'execution_policy_sha256: "{policy_hash}"',
            'task_count: 2', f'completed_count: {counts["completed"]}', 'superseded_count: 0',
            'rejected_count: 0', f'blocked_count: {counts["blocked"]}', 'needs_user_review_count: 0',
            'accepted_count: 0', 'in_progress_count: 0', f'fixed_count: {counts["fixed"]}',
            'user_decision_count: 1', f'execution_wave_count: {counts["waves"]}',
            f'changed_files: {json.dumps(changed_files)}', 'validation_commands: ["python -m unittest"]',
            f'satisfied_policy_count: {counts["satisfied"]}', 'not_applicable_policy_count: 0',
            f'blocked_policy_count: {counts["policy_blocked"]}', "---", "", "## User decisions", "",
            decision, "", "## Task results", "", *results, "", "## Waves", "", *waves, "",
            "## Policy", "", *policy_rows, "",
        ]), encoding="utf-8")
        return report, discovery, tasks, adjudication

    def validate(self, report: Path, discovery: Path, tasks: Path, adjudication: Path) -> None:
        validator.validate_report(
            report, discovery, tasks, adjudication, POLICY, TASKS_SCRIPT, REGISTRY, PIPELINE_SCRIPT,
        )

    def test_valid_completed_and_blocked_reports(self) -> None:
        for blocked in (False, True):
            with self.subTest(blocked=blocked), tempfile.TemporaryDirectory() as temporary:
                self.validate(*self.build_artifacts(Path(temporary), blocked=blocked))

    def test_sensitive_task_requires_user_event(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            artifacts = self.build_artifacts(Path(temporary), sensitive_actor="agent")
            with self.assertRaisesRegex(validator.CorrectionsExecutionError, "lacks an explicit user event"):
                self.validate(*artifacts)

    def test_missing_task_result_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks, adjudication = self.build_artifacts(Path(temporary))
            report.write_text(re.sub(r"(?m)^\| CI-001 \| user-review .*\n", "", report.read_text(encoding="utf-8")), encoding="utf-8")
            with self.assertRaisesRegex(validator.CorrectionsExecutionError, "cover every task"):
                self.validate(report, discovery, tasks, adjudication)

    def test_event_reference_drift_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks, adjudication = self.build_artifacts(Path(temporary))
            report.write_text(report.read_text(encoding="utf-8").replace("EVT-001, EVT-002, EVT-003", "EVT-001"), encoding="utf-8")
            with self.assertRaisesRegex(validator.CorrectionsExecutionError, "event references"):
                self.validate(report, discovery, tasks, adjudication)

    def test_missing_user_decision_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks, adjudication = self.build_artifacts(Path(temporary))
            content = re.sub(r"(?m)^\| UD-001 .*\n", "", report.read_text(encoding="utf-8"))
            content = content.replace("user_decision_count: 1", "user_decision_count: 0")
            report.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(validator.CorrectionsExecutionError, "cover every user-review"):
                self.validate(report, discovery, tasks, adjudication)

    def test_non_completed_task_cannot_claim_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks, adjudication = self.build_artifacts(Path(temporary), blocked=True)
            report.write_text(
                report.read_text(encoding="utf-8").replace("| CI-001 | user-review | blocked | EVT-004 | none |", "| CI-001 | user-review | blocked | EVT-004 | src/ci.py |"),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(validator.CorrectionsExecutionError, "cannot claim changed files"):
                self.validate(report, discovery, tasks, adjudication)

    def test_wave_must_match_ledger(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks, adjudication = self.build_artifacts(Path(temporary))
            report.write_text(report.read_text(encoding="utf-8").replace("| EW-002 | CI-001 |", "| EW-002 | RJ-001 |"), encoding="utf-8")
            with self.assertRaisesRegex(validator.CorrectionsExecutionError, "repeats an executed task"):
                self.validate(report, discovery, tasks, adjudication)

    def test_adjudication_hash_mismatch_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks, adjudication = self.build_artifacts(Path(temporary))
            adjudication.write_text(adjudication.read_text(encoding="utf-8") + "changed\n", encoding="utf-8")
            with self.assertRaisesRegex(validator.CorrectionsExecutionError, "adjudication_report_sha256"):
                self.validate(report, discovery, tasks, adjudication)

    def test_count_drift_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks, adjudication = self.build_artifacts(Path(temporary))
            report.write_text(report.read_text(encoding="utf-8").replace("completed_count: 2", "completed_count: 1"), encoding="utf-8")
            with self.assertRaisesRegex(validator.CorrectionsExecutionError, "completed_count"):
                self.validate(report, discovery, tasks, adjudication)

    def test_completed_report_cannot_have_blocked_policy(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            report, discovery, tasks, adjudication = self.build_artifacts(Path(temporary))
            content = report.read_text(encoding="utf-8").replace(
                "| EXR-018 | satisfied | inspected | none |", "| EXR-018 | blocked | inspected | CI-001 |"
            ).replace("satisfied_policy_count: 18", "satisfied_policy_count: 17").replace("blocked_policy_count: 0", "blocked_policy_count: 1")
            report.write_text(content, encoding="utf-8")
            with self.assertRaisesRegex(validator.CorrectionsExecutionError, "Completed execution requires"):
                self.validate(report, discovery, tasks, adjudication)


if __name__ == "__main__":
    unittest.main()
