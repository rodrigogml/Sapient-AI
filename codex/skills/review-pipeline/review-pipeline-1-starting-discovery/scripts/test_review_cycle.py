#!/usr/bin/env python3
"""Tests for review_cycle.py using temporary Git repositories."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("review_cycle.py")
REGISTRY = MODULE_PATH.parents[2] / "shared" / "pipeline.json"
PIPELINE_VERSION = json.loads(REGISTRY.read_text(encoding="utf-8"))["pipeline_version"]
SPEC = importlib.util.spec_from_file_location("review_cycle", MODULE_PATH)
assert SPEC and SPEC.loader
review_cycle = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(review_cycle)


def git(repo: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=repo,
        text=True,
        encoding="utf-8",
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        raise AssertionError(result.stderr or result.stdout)
    return result.stdout.strip()


class ReviewCycleTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        self.remote = self.root / "remote.git"
        self.repo = self.root / "repo"
        subprocess.run(["git", "init", "--bare", str(self.remote)], check=True, capture_output=True)
        subprocess.run(["git", "init", "-b", "main", str(self.repo)], check=True, capture_output=True)
        git(self.repo, "config", "user.name", "Review Test")
        git(self.repo, "config", "user.email", "review@example.test")
        for index in range(12):
            path = self.repo / "src" / f"file_{index:02d}.txt"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"file {index}\n", encoding="utf-8")
        git(self.repo, "add", "src")
        git(self.repo, "commit", "-m", "Initial")
        git(self.repo, "remote", "add", "origin", str(self.remote))
        git(self.repo, "push", "-u", "origin", "main")

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_next_id_uses_main_directories_and_review_branches(self) -> None:
        reviews = self.repo / "reviews" / "20260717_002"
        reviews.mkdir(parents=True)
        (reviews / "discovery.md").write_text("history\n", encoding="utf-8")
        git(self.repo, "add", "reviews")
        git(self.repo, "commit", "-m", "Add history")
        git(self.repo, "branch", "review-20260717_004")

        self.assertEqual("20260717_005", review_cycle.next_review_id(self.repo, "20260717"))
        self.assertEqual("20260718_000", review_cycle.next_review_id(self.repo, "20260718"))

    def test_pending_review_is_cleared_after_merge(self) -> None:
        git(self.repo, "switch", "-c", "review-20260717_000")
        discovery = self.repo / "reviews" / "20260717_000" / "discovery.md"
        discovery.parent.mkdir(parents=True)
        discovery.write_text('---\nstatus: "active"\n---\n', encoding="utf-8")
        git(self.repo, "add", "reviews")
        git(self.repo, "commit", "-m", "Pending review")
        git(self.repo, "push", "-u", "origin", "review-20260717_000")

        pending = review_cycle.pending_reviews(self.repo)
        self.assertEqual("20260717_000", pending[0]["review_id"])

        git(self.repo, "switch", "main")
        git(self.repo, "merge", "--no-ff", "review-20260717_000", "-m", "Merge review")
        git(self.repo, "push", "origin", "main")
        self.assertEqual([], review_cycle.pending_reviews(self.repo))

    def test_empty_local_review_branch_is_pending(self) -> None:
        git(self.repo, "branch", "review-20260717_001", "main")

        pending = review_cycle.pending_reviews(self.repo)

        self.assertEqual("20260717_001", pending[0]["review_id"])

    def test_completed_discovery_on_main_covers_squash_merge(self) -> None:
        review_id = "20260717_002"
        branch = f"review-{review_id}"
        git(self.repo, "switch", "-c", branch)
        discovery = self.repo / "reviews" / review_id / "discovery.md"
        discovery.parent.mkdir(parents=True)
        discovery.write_text('---\nstatus: "active"\n---\n', encoding="utf-8")
        git(self.repo, "add", "reviews")
        git(self.repo, "commit", "-m", "Initialize squashed review")
        git(self.repo, "push", "-u", "origin", branch)

        git(self.repo, "switch", "main")
        git(self.repo, "merge", "--squash", branch)
        discovery.write_text('---\nstatus: "completed"\n---\n', encoding="utf-8")
        git(self.repo, "add", "reviews")
        git(self.repo, "commit", "-m", "Squash review")
        git(self.repo, "push", "origin", "main")

        self.assertEqual([], review_cycle.pending_reviews(self.repo))

    def test_validate_discovery_accepts_valid_contract(self) -> None:
        baseline = git(self.repo, "rev-parse", "main")
        review_id = "20260717_000"
        branch = f"review-{review_id}"
        git(self.repo, "switch", "-c", branch)
        included = [f"src/file_{index:02d}.txt" for index in range(10)]
        directory = self.repo / "reviews" / review_id
        directory.mkdir(parents=True)
        frontmatter = {
            "review_id": review_id,
            "review_branch": branch,
            "status": "active",
            "pipeline_schema_version": 1,
            "pipeline_version": PIPELINE_VERSION,
            "current_stage": "review-pipeline-1-starting-discovery",
            "stage_status": "completed",
            "started_at": "2026-07-17T10:00:00-03:00",
            "updated_at": "2026-07-17T10:00:00-03:00",
            "repository_name": "repo",
            "remote_name": "origin",
            "baseline_branch": "main",
            "baseline_commit": baseline,
            "selection_mode": "automatic",
            "selection_owner": "agent",
            "selection_score": 80,
            "scope_key": "sample-scope",
            "scope_name": "Sample scope",
            "scope_roots": ["src"],
            "included_paths": included,
            "excluded_paths": [],
            "scope_budget_exception": False,
        }
        lines = ["---"]
        for key, value in frontmatter.items():
            lines.append(f"{key}: {json.dumps(value)}")
        lines.extend(["---", "", f"# Review Discovery: {review_id}", ""])
        document = directory / "discovery.md"
        document.write_text("\n".join(lines), encoding="utf-8")

        review_cycle.validate_discovery(self.repo, document, REGISTRY)

    def test_validate_discovery_rejects_out_of_budget_scope(self) -> None:
        baseline = git(self.repo, "rev-parse", "main")
        review_id = "20260717_000"
        git(self.repo, "switch", "-c", f"review-{review_id}")
        directory = self.repo / "reviews" / review_id
        directory.mkdir(parents=True)
        document = directory / "discovery.md"
        document.write_text(
            "\n".join(
                [
                    "---",
                    f'review_id: "{review_id}"',
                    f'review_branch: "review-{review_id}"',
                    'status: "active"',
                    "pipeline_schema_version: 1",
                    f'pipeline_version: "{PIPELINE_VERSION}"',
                    'current_stage: "review-pipeline-1-starting-discovery"',
                    'stage_status: "completed"',
                    'started_at: "2026-07-17T10:00:00-03:00"',
                    'updated_at: "2026-07-17T10:00:00-03:00"',
                    'repository_name: "repo"',
                    'remote_name: "origin"',
                    'baseline_branch: "main"',
                    f'baseline_commit: "{baseline}"',
                    'selection_mode: "automatic"',
                    'selection_owner: "agent"',
                    "selection_score: 50",
                    'scope_key: "small"',
                    'scope_name: "Small"',
                    'scope_roots: ["src"]',
                    'included_paths: ["src/file_00.txt"]',
                    'excluded_paths: []',
                    "scope_budget_exception: false",
                    "---",
                ]
            ),
            encoding="utf-8",
        )

        with self.assertRaisesRegex(review_cycle.ReviewCycleError, "10 a 30"):
            review_cycle.validate_discovery(self.repo, document, REGISTRY)


if __name__ == "__main__":
    unittest.main()
