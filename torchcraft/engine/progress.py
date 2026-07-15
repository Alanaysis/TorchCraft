"""Progress tracking for TorchCraft stages."""

import json
import os
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from typing import Optional


class StageStatus(str, Enum):
    LOCKED = "locked"
    AVAILABLE = "available"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


@dataclass
class StageRecord:
    stage_id: str
    status: StageStatus = StageStatus.LOCKED
    completed_at: Optional[str] = None
    started_at: Optional[str] = None
    attempts: int = 0
    hints_used: list = field(default_factory=list)
    metrics: dict = field(default_factory=dict)

    def to_dict(self):
        d = asdict(self)
        d["status"] = self.status.value
        return d

    @classmethod
    def from_dict(cls, d):
        d["status"] = StageStatus(d["status"])
        return cls(**d)


@dataclass
class Progress:
    user_id: str
    current_stage: Optional[str] = None
    stage_records: dict = field(default_factory=dict)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self):
        d = asdict(self)
        d["stage_records"] = {k: v.to_dict() for k, v in self.stage_records.items()}
        return d

    @classmethod
    def from_dict(cls, d):
        d["stage_records"] = {k: StageRecord.from_dict(v) for k, v in d["stage_records"].items()}
        return cls(**d)

    def save(self, path: str):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, path: str) -> Optional["Progress"]:
        if not os.path.exists(path):
            return None
        with open(path) as f:
            return cls.from_dict(json.load(f))

    def get_stage_status(self, stage_id: str, all_stages: list = None) -> StageStatus:
        record = self.stage_records.get(stage_id)
        if record:
            return record.status
        if all_stages:
            stage = next((s for s in all_stages if s.id == stage_id), None)
            if stage and all(
                self.stage_records.get(p, StageRecord(p, StageStatus.COMPLETED)).status == StageStatus.COMPLETED
                for p in stage.prerequisites
            ):
                return StageStatus.AVAILABLE
        return StageStatus.LOCKED

    def get_unlocked_stages(self, all_stages: list) -> list:
        unlocked = []
        for stage in all_stages:
            sid = stage.id
            status = self.get_stage_status(sid, all_stages)
            if status in (StageStatus.AVAILABLE, StageStatus.IN_PROGRESS):
                unlocked.append(sid)
        return unlocked

    def start_stage(self, stage_id: str):
        if stage_id not in self.stage_records:
            self.stage_records[stage_id] = StageRecord(
                stage_id=stage_id,
                status=StageStatus.AVAILABLE,
            )
        self.stage_records[stage_id].status = StageStatus.IN_PROGRESS
        self.stage_records[stage_id].started_at = datetime.now().isoformat()
        self.current_stage = stage_id
        self.updated_at = datetime.now().isoformat()

    def complete_stage(self, stage_id: str, metrics: dict = None):
        record = self.stage_records.get(stage_id)
        if not record:
            record = StageRecord(stage_id=stage_id)
            self.stage_records[stage_id] = record
        record.status = StageStatus.COMPLETED
        record.completed_at = datetime.now().isoformat()
        if metrics:
            record.metrics = metrics
        self.updated_at = datetime.now().isoformat()

    def record_attempt(self, stage_id: str):
        record = self.stage_records.get(stage_id)
        if record:
            record.attempts += 1
        self.updated_at = datetime.now().isoformat()

    def use_hint(self, stage_id: str, hint_level: int):
        record = self.stage_records.get(stage_id)
        if record:
            record.hints_used.append(hint_level)
        self.updated_at = datetime.now().isoformat()
