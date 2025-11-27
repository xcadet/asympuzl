from __future__ import annotations
from dataclasses import dataclass
from asympuzl.turn import Turn
from typing import Any
from copy import deepcopy
import json


@dataclass
class Record:
    """A full run: ordered list of turns + optional metadata."""

    turns: list[Turn]
    meta: dict[str, Any] | None = None  # e.g., args, run_id, config, etc.

    def to_dict(self) -> dict[str, Any]:
        return {
            "turns": [turn.to_dict() for turn in self.turns],
            "meta": deepcopy(self.meta) if self.meta else None,
        }

    def to_json(self, **kwargs) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, **kwargs)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> Record:
        return cls(
            turns=[Turn.from_dict(x) for x in d.get("turns", [])],
            meta=deepcopy(d.get("meta")),
        )

    @classmethod
    def from_json(cls, s: str) -> Record:
        return cls.from_dict(json.loads(s))
