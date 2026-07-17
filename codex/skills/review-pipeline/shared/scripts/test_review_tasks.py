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


if __name__ == "__main__":
    unittest.main()
