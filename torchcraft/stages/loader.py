"""User code loader for TorchCraft stages."""

import os
import sys
import importlib.util
from typing import Optional


class CodeLoader:
    """Loads and executes user code from stage submission files."""

    @staticmethod
    def load_code(stage_id: str, work_dir: str = None) -> Optional[str]:
        """Load user code from the stage's submission file."""
        if work_dir is None:
            work_dir = os.getcwd()
        submission_dir = os.path.join(work_dir, ".torchcraft", stage_id)
        submission_file = os.path.join(submission_dir, "solution.py")
        if not os.path.exists(submission_file):
            # Try common naming patterns
            for name in ["solution.py", "main.py", "answer.py", "code.py"]:
                candidate = os.path.join(submission_dir, name)
                if os.path.exists(candidate):
                    submission_file = candidate
                    break
            else:
                return None
        with open(submission_file) as f:
            return f.read()

    @staticmethod
    def save_code(stage_id: str, code: str, work_dir: str = None):
        """Save user code to the stage's submission file."""
        if work_dir is None:
            work_dir = os.getcwd()
        submission_dir = os.path.join(work_dir, ".torchcraft", stage_id)
        os.makedirs(submission_dir, exist_ok=True)
        with open(os.path.join(submission_dir, "solution.py"), "w") as f:
            f.write(code)

    @staticmethod
    def get_submission_dir(stage_id: str, work_dir: str = None) -> str:
        if work_dir is None:
            work_dir = os.getcwd()
        return os.path.join(work_dir, ".torchcraft", stage_id)

    @staticmethod
    def ensure_submission_dir(stage_id: str, work_dir: str = None):
        submission_dir = CodeLoader.get_submission_dir(stage_id, work_dir)
        os.makedirs(submission_dir, exist_ok=True)
