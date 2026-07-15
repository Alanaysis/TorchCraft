"""Tests for stage manager."""

import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from torchcraft.engine.stage import StageManager, StageConfig


def test_load_stages():
    stages_dir = os.path.join(os.path.dirname(__file__), "..", "stages")
    manager = StageManager(stages_dir)
    manager.load_all()
    stages = manager.get_all_stages()
    assert len(stages) > 0


def test_get_stage():
    stages_dir = os.path.join(os.path.dirname(__file__), "..", "stages")
    manager = StageManager(stages_dir)
    manager.load_all()
    stage = manager.get_stage("data.01")
    assert stage is not None
    assert stage.id == "data.01"
    assert stage.name == "Tensor Basics"


def test_get_group():
    stages_dir = os.path.join(os.path.dirname(__file__), "..", "stages")
    manager = StageManager(stages_dir)
    manager.load_all()
    group = manager.get_group("data")
    assert group is not None
    assert group.module == "data"
    assert len(group.stages) > 0


def test_get_stages_by_difficulty():
    stages_dir = os.path.join(os.path.dirname(__file__), "..", "stages")
    manager = StageManager(stages_dir)
    manager.load_all()
    group = manager.get_group("data")
    beginner_stages = group.get_stages_by_difficulty("beginner")
    assert len(beginner_stages) > 0
    for s in beginner_stages:
        assert s.difficulty == "beginner"


def test_nonexistent_stage():
    manager = StageManager("/nonexistent")
    stage = manager.get_stage("nonexistent.01")
    assert stage is None
