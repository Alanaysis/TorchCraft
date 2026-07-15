"""State observer for intermediate debugging."""

import torch
from typing import Dict, Any, Optional


class StateObserver:
    """Allows users to inspect intermediate tensor states during a stage."""

    def __init__(self):
        self._state: Dict[str, Any] = {}
        self._history: list = []

    def register(self, name: str, value: Any):
        self._state[name] = value
        self._history.append({"name": name, "value": self._snapshot(name)})

    def get(self, name: str) -> Optional[Any]:
        return self._state.get(name)

    def get_all(self) -> Dict[str, Any]:
        return self._state.copy()

    def get_history(self, name: str) -> list:
        return [h for h in self._history if h["name"] == name]

    def _snapshot(self, name: str) -> Any:
        value = self._state.get(name)
        if value is None:
            return None
        if isinstance(value, torch.Tensor):
            return {
                "shape": list(value.shape),
                "dtype": str(value.dtype),
                "device": str(value.device),
                "mean": value.mean().item(),
                "std": value.std().item(),
                "min": value.min().item(),
                "max": value.max().item(),
            }
        if isinstance(value, (int, float, str, bool, list, dict)):
            return value
        return str(value)

    def clear(self):
        self._state.clear()
        self._history.clear()
