from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class ProcessingState:
    last_event_id: Optional[str]


class StateStore:
    def __init__(self, data_dir: str) -> None:
        self._dir = data_dir
        self._path = os.path.join(self._dir, "state.json")

    def load(self) -> ProcessingState:
        if not os.path.isdir(self._dir):
            os.makedirs(self._dir, exist_ok=True)
        if not os.path.exists(self._path):
            return ProcessingState(last_event_id=None)
        try:
            with open(self._path, "r", encoding="utf-8") as f:
                data = json.load(f)
            return ProcessingState(last_event_id=data.get("last_event_id"))
        except Exception:
            return ProcessingState(last_event_id=None)

    def save(self, state: ProcessingState) -> None:
        if not os.path.isdir(self._dir):
            os.makedirs(self._dir, exist_ok=True)
        with open(self._path, "w", encoding="utf-8") as f:
            json.dump({"last_event_id": state.last_event_id}, f, ensure_ascii=False, indent=2)


