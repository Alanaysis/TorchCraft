"""Tests for progress tracking."""

import os
import sys
import tempfile
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from torchcraft.engine.progress import Progress, StageStatus, StageRecord


def test_progress_save_load():
    with tempfile.TemporaryDirectory() as tmpdir:
        path = os.path.join(tmpdir, "progress.json")
        progress = Progress(user_id="test_user")
        progress.save(path)
        loaded = Progress.load(path)
        assert loaded is not None
        assert loaded.user_id == "test_user"


def test_start_stage():
    progress = Progress(user_id="test")
    progress.start_stage("data.01")
    assert progress.current_stage == "data.01"
    assert progress.get_stage_status("data.01") == StageStatus.IN_PROGRESS


def test_complete_stage():
    progress = Progress(user_id="test")
    progress.start_stage("data.01")
    progress.complete_stage("data.01", {"accuracy": 0.95})
    assert progress.get_stage_status("data.01") == StageStatus.COMPLETED
    record = progress.stage_records["data.01"]
    assert record.metrics["accuracy"] == 0.95


def test_progress_persistence():
    with tempfile.TemporaryDirectory() as tmpdir:
        path = os.path.join(tmpdir, "progress.json")
        progress = Progress(user_id="test")
        progress.start_stage("data.01")
        progress.complete_stage("data.01")
        progress.save(path)

        loaded = Progress.load(path)
        assert loaded.get_stage_status("data.01") == StageStatus.COMPLETED


def test_record_attempt():
    progress = Progress(user_id="test")
    progress.start_stage("data.01")
    progress.record_attempt("data.01")
    progress.record_attempt("data.01")
    record = progress.stage_records["data.01"]
    assert record.attempts == 2


def test_use_hint():
    progress = Progress(user_id="test")
    progress.start_stage("data.01")
    progress.use_hint("data.01", 1)
    progress.use_hint("data.01", 2)
    record = progress.stage_records["data.01"]
    assert record.hints_used == [1, 2]
