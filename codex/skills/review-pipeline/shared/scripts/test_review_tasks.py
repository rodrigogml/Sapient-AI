#!/usr/bin/env python3
"""Tests for the shared review tasks contract."""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("review_tasks.py")
SPEC = importlib.util.spec_from_file_location("review_tasks", MODULE_PATH)
assert SPEC and SPEC.loader
review_tasks = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review_tasks)


def task_fragment(task_id: str = "RJ-001") -> str:
    return f'''### {task_id} — Split oversized service

**Rules**: JCR-018, JCR-020
**Files**: `src/main/java/example/LargeService.java`
**Finding**: The service has multiple responsibilities.
**Evidence**: The class coordinates persistence, formatting, and transport.
**Expected outcome**: Responsibilities are separated behind stable contracts.
**Risk**: high
**Recommended execution**: user-review-candidate
**Validation**: Run unit and integration tests.
**Dependencies**: none
**Origin**: rules-java-code.md#JCR-018
'''


class ReviewTasksTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        self.document = self.root / "reviews" / "20260717_000" / "tasks.md"
        review_tasks.initialize(self.document, "20260717_000", "2026-07-17T10:00:00-03:00")

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def append(self, content: str = task_fragment()) -> None:
        fragment = self.root / "fragment.md"
        fragment.write_text(content, encoding="utf-8")
        review_tasks.append_stage(
            self.document,
            "review-pipeline-2-rules-java-code",
            "RJ",
            fragment,
            "2026-07-17T11:00:00-03:00",
        )

    def test_initialize_and_append_valid_stage(self) -> None:
        self.append()
        state = review_tasks.validate_document(self.document)
        self.assertEqual({"RJ-001"}, state["task_ids"])
        self.assertEqual([], state["events"])
        self.assertEqual({}, state["task_statuses"])

    def test_empty_contribution_is_valid(self) -> None:
        self.append("_No deferred tasks._\n")
        state = review_tasks.validate_document(self.document)
        self.assertIn("review-pipeline-2-rules-java-code", state["stages"])

    def test_previous_stage_change_breaks_checksum(self) -> None:
        self.append()
        content = self.document.read_text(encoding="utf-8").replace("multiple responsibilities", "one responsibility")
        self.document.write_text(content, encoding="utf-8")
        with self.assertRaisesRegex(review_tasks.TaskContractError, "Checksum mismatch"):
            review_tasks.validate_document(self.document)

    def test_duplicate_stage_is_rejected(self) -> None:
        self.append()
        fragment = self.root / "fragment-2.md"
        fragment.write_text(task_fragment(), encoding="utf-8")
        with self.assertRaisesRegex(review_tasks.TaskContractError, "already contributed"):
            review_tasks.append_stage(
                self.document,
                "review-pipeline-2-rules-java-code",
                "RX",
                fragment,
                "2026-07-17T12:00:00-03:00",
            )

    def test_non_sequential_task_id_is_rejected(self) -> None:
        with self.assertRaisesRegex(review_tasks.TaskContractError, "RJ-001"):
            self.append(task_fragment("RJ-002"))

    def test_missing_task_field_is_rejected(self) -> None:
        with self.assertRaisesRegex(review_tasks.TaskContractError, "Origin"):
            self.append(task_fragment().replace("**Origin**: rules-java-code.md#JCR-018\n", ""))

    def event(self, status: str, *, actor: str = "agent", wave: str = "none") -> str:
        return review_tasks.append_event(
            self.document, "RJ-001", status, "2026-07-17T12:00:00-03:00", actor, wave,
            "findings-adjudication.md#RJ-001", f"record {status}", f"evidence for {status}",
        )

    def test_valid_executor_lifecycle_is_append_only(self) -> None:
        self.append()
        self.assertEqual("EVT-001", self.event("accepted"))
        self.assertEqual("EVT-002", self.event("in-progress", wave="EW-001"))
        self.assertEqual("EVT-003", self.event("completed", wave="EW-001"))
        state = review_tasks.validate_document(self.document)
        self.assertEqual("completed", state["task_statuses"]["RJ-001"])
        self.assertEqual(3, len(state["events"]))

    def test_user_can_accept_pending_review(self) -> None:
        self.append()
        self.event("needs-user-review")
        self.event("accepted", actor="user")
        self.assertEqual("accepted", review_tasks.validate_document(self.document)["task_statuses"]["RJ-001"])

    def test_invalid_transition_is_rejected(self) -> None:
        self.append()
        self.event("accepted")
        before = self.document.read_bytes()
        with self.assertRaisesRegex(review_tasks.TaskContractError, "accepted -> completed"):
            self.event("completed", wave="EW-001")
        self.assertEqual(before, self.document.read_bytes())

    def test_terminal_status_cannot_be_reopened(self) -> None:
        self.append()
        self.event("superseded")
        with self.assertRaisesRegex(review_tasks.TaskContractError, "superseded -> accepted"):
            self.event("accepted")

    def test_event_checksum_detects_mutation(self) -> None:
        self.append()
        self.event("accepted")
        self.document.write_text(
            self.document.read_text(encoding="utf-8").replace("record accepted", "changed decision"),
            encoding="utf-8",
        )
        with self.assertRaisesRegex(review_tasks.TaskContractError, "Checksum mismatch for executor event"):
            review_tasks.validate_document(self.document)

    def test_unknown_task_event_is_rejected(self) -> None:
        self.append()
        with self.assertRaisesRegex(review_tasks.TaskContractError, "unknown task"):
            review_tasks.append_event(
                self.document, "RJ-999", "accepted", "2026-07-17T12:00:00-03:00", "agent", "none",
                "adjudication", "summary", "evidence",
            )


if __name__ == "__main__":
    unittest.main()
