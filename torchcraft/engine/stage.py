"""Stage definition and management."""

import os
import json
from dataclasses import dataclass, field, asdict
from typing import Optional, List, Dict, Any
import yaml


@dataclass
class StageConfig:
    """Defines a single learning stage."""
    id: str
    name: str
    module: str
    difficulty: str
    description: str
    prerequisites: List[str] = field(default_factory=list)
    hints: Dict[int, str] = field(default_factory=dict)
    reference_code: Optional[str] = None
    benchmark: Optional[Dict[str, Any]] = None
    required_imports: List[str] = field(default_factory=list)
    forbidden_imports: List[str] = field(default_factory=list)
    expected_outputs: Optional[Dict[str, Any]] = None

    @classmethod
    def from_dict(cls, d: dict) -> "StageConfig":
        return cls(**d)

    @classmethod
    def from_yaml(cls, path: str) -> "StageConfig":
        with open(path) as f:
            d = yaml.safe_load(f)
        return cls.from_dict(d)

    @classmethod
    def from_json(cls, path: str) -> "StageConfig":
        with open(path) as f:
            d = json.load(f)
        return cls.from_dict(d)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class StageGroup:
    """A group of stages organized by module and difficulty."""
    module: str
    stages: List[StageConfig] = field(default_factory=list)

    def add_stage(self, stage: StageConfig):
        self.stages.append(stage)

    def get_stages_by_difficulty(self, difficulty: str) -> List[StageConfig]:
        return [s for s in self.stages if s.difficulty == difficulty]

    def get_all_ids(self) -> List[str]:
        return [s.id for s in self.stages]


class StageManager:
    """Manages loading and organization of all stages."""

    def __init__(self, stages_dir: str):
        self.stages_dir = stages_dir
        self.groups: Dict[str, StageGroup] = {}

    def load_all(self):
        for module_name in os.listdir(self.stages_dir):
            module_path = os.path.join(self.stages_dir, module_name)
            if not os.path.isdir(module_path):
                continue
            group = StageGroup(module=module_name)
            for difficulty in ["beginner", "intermediate", "advanced"]:
                diff_path = os.path.join(module_path, difficulty)
                if not os.path.isdir(diff_path):
                    continue
                for config_file in sorted(os.listdir(diff_path)):
                    if config_file.endswith((".yaml", ".yml", ".json")):
                        file_path = os.path.join(diff_path, config_file)
                        if config_file.endswith(".yaml") or config_file.endswith(".yml"):
                            stage = StageConfig.from_yaml(file_path)
                        else:
                            stage = StageConfig.from_json(file_path)
                        group.add_stage(stage)
            self.groups[module_name] = group

    def get_group(self, module: str) -> Optional[StageGroup]:
        return self.groups.get(module)

    def get_all_stages(self) -> List[StageConfig]:
        all_stages = []
        for group in self.groups.values():
            all_stages.extend(group.stages)
        return all_stages

    def get_stage(self, stage_id: str) -> Optional[StageConfig]:
        for group in self.groups.values():
            for stage in group.stages:
                if stage.id == stage_id:
                    return stage
        return None
