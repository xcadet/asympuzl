from __future__ import annotations
from dataclasses import dataclass
from asympuzl.event import Event
from typing import Any
from asympuzl.environment import Environment
from copy import deepcopy


@dataclass
class Turn:
    """
    A single turn containing both agents' events and an environment snapshot
    AFTER both agents' actions have been applied.
    """

    agent_a: Event
    agent_b: Event
    environment: Environment

    def to_dict(self) -> dict[str, Any]:
        return {
            "agent_a": self.agent_a.to_dict(),
            "agent_b": self.agent_b.to_dict(),
            "environment": deepcopy(self.environment).to_dict(),
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> Turn:
        return cls(
            agent_a=Event.from_dict(d["agent_a"]),
            agent_b=Event.from_dict(d["agent_b"]),
            environment=Environment.from_dict(deepcopy(d["environment"])),
        )

    def __eq__(self, other: Turn) -> bool:
        return self.to_dict() == other.to_dict()
