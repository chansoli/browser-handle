from __future__ import annotations

import json
from pathlib import Path
from typing import Any


DEFAULT_STATE: dict[str, Any] = {
    "goal": "",
    "searched_queries": [],
    "visited_urls": [],
    "evidence": [],
    "notes": [],
}


class ResearchState:
    def __init__(self, path: str | Path = "research_state.json") -> None:
        self.path = Path(path)

    def load(self) -> dict[str, Any]:
        if not self.path.exists():
            self.save(DEFAULT_STATE.copy())
            return DEFAULT_STATE.copy()

        with self.path.open("r", encoding="utf-8") as f:
            data = json.load(f)

        state = DEFAULT_STATE.copy()
        state.update(data)
        return state

    def save(self, state: dict[str, Any]) -> None:
        with self.path.open("w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)

    def append_unique(self, key: str, value: str) -> dict[str, Any]:
        state = self.load()
        bucket = state.setdefault(key, [])
        if value not in bucket:
            bucket.append(value)
            self.save(state)
        return state

    def append(self, key: str, value: Any) -> dict[str, Any]:
        state = self.load()
        state.setdefault(key, []).append(value)
        self.save(state)
        return state
