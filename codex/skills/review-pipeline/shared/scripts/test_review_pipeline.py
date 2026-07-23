#!/usr/bin/env python3
"""Tests for the central review-pipeline registry."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("review_pipeline.py")
SPEC = importlib.util.spec_from_file_location("review_pipeline", SCRIPT)
assert SPEC and SPEC.loader
pipeline = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pipeline)
PIPELINE_DIRECTORY = SCRIPT.parents[2]
REGISTRY = PIPELINE_DIRECTORY / "shared" / "pipeline.json"


class ReviewPipelineRegistryTest(unittest.TestCase):
    def registry_copy(self) -> dict:
        return json.loads(REGISTRY.read_text(encoding="utf-8"))

    def write_registry(self, root: Path, data: dict) -> Path:
        path = root / "pipeline.json"
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    def test_current_registry_is_valid(self) -> None:
        registry = pipeline.validate_registry(REGISTRY, PIPELINE_DIRECTORY)
        self.assertEqual("1.7.0", registry["pipeline_version"])
        self.assertEqual(10, len(registry["stages"]))

    def test_adjacent_stages_follow_registry_order(self) -> None:
        registry = pipeline.validate_registry(REGISTRY, PIPELINE_DIRECTORY)
        first = registry["stages"][0]["id"]
        second = registry["stages"][1]["id"]
        third = registry["stages"][2]["id"]
        fourth = registry["stages"][3]["id"]
        fifth = registry["stages"][4]["id"]
        sixth = registry["stages"][5]["id"]
        seventh = registry["stages"][6]["id"]
        eighth = registry["stages"][7]["id"]
        ninth = registry["stages"][8]["id"]
        tenth = registry["stages"][9]["id"]
        self.assertEqual(second, pipeline.adjacent_stage(registry, first, 1)["id"])
        self.assertEqual(second, pipeline.adjacent_stage(registry, third, -1)["id"])
        self.assertEqual(fourth, pipeline.adjacent_stage(registry, third, 1)["id"])
        self.assertEqual(fifth, pipeline.adjacent_stage(registry, fourth, 1)["id"])
        self.assertEqual(sixth, pipeline.adjacent_stage(registry, fifth, 1)["id"])
        self.assertEqual(seventh, pipeline.adjacent_stage(registry, sixth, 1)["id"])
        self.assertEqual(eighth, pipeline.adjacent_stage(registry, seventh, 1)["id"])
        self.assertEqual(ninth, pipeline.adjacent_stage(registry, eighth, 1)["id"])
        self.assertEqual(tenth, pipeline.adjacent_stage(registry, ninth, 1)["id"])
        self.assertIsNone(pipeline.adjacent_stage(registry, tenth, 1))

    def test_invalid_predecessor_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            data = self.registry_copy()
            data["stages"][2]["predecessor"] = data["stages"][0]["id"]
            path = self.write_registry(Path(temporary), data)
            with self.assertRaisesRegex(pipeline.PipelineRegistryError, "predecessor"):
                pipeline.validate_registry(path, PIPELINE_DIRECTORY)

    def test_duplicate_task_prefix_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            data = self.registry_copy()
            data["stages"][2]["task_prefix"] = data["stages"][1]["task_prefix"]
            path = self.write_registry(Path(temporary), data)
            with self.assertRaisesRegex(pipeline.PipelineRegistryError, "Duplicate task prefix"):
                pipeline.validate_registry(path, PIPELINE_DIRECTORY)

    def test_non_sequential_order_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            data = self.registry_copy()
            data["stages"][1]["order"] = 4
            path = self.write_registry(Path(temporary), data)
            with self.assertRaisesRegex(pipeline.PipelineRegistryError, "order or id"):
                pipeline.validate_registry(path, PIPELINE_DIRECTORY)

    def test_numeric_stage_id_must_match_order(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            data = self.registry_copy()
            data["stages"][1]["id"] = "review-pipeline-7-rules-java-code"
            path = self.write_registry(Path(temporary), data)
            with self.assertRaisesRegex(pipeline.PipelineRegistryError, "numeric id"):
                pipeline.validate_registry(path, PIPELINE_DIRECTORY)

    def test_implemented_stage_cannot_follow_planned_stage(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            data = self.registry_copy()
            data["stages"][1]["lifecycle"] = "planned"
            path = self.write_registry(Path(temporary), data)
            with self.assertRaisesRegex(pipeline.PipelineRegistryError, "contiguous prefix"):
                pipeline.validate_registry(path, PIPELINE_DIRECTORY)

    def test_duplicate_json_key_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "pipeline.json"
            path.write_text('{"schema_version": 1, "schema_version": 1}', encoding="utf-8")
            with self.assertRaisesRegex(pipeline.PipelineRegistryError, "Duplicate JSON key"):
                pipeline.load_registry(path)

    def test_unknown_top_level_field_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            data = self.registry_copy()
            data["unexpected"] = True
            path = self.write_registry(Path(temporary), data)
            with self.assertRaisesRegex(pipeline.PipelineRegistryError, "fields mismatch"):
                pipeline.validate_registry(path, PIPELINE_DIRECTORY)


if __name__ == "__main__":
    unittest.main()
