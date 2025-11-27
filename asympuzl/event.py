from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Any
from copy import deepcopy


@dataclass
class Event:
    prompt: str  # The prompt that was sent to the LLM
    output: str  # The raw output from the LLM
    raw_message: str  # The raw message from the LLM
    filtered_message: str  # The processed message from the LLM
    noisy_message: str  # The noisy message from the LLM
    final_message: str  # The final message from the LLM
    actions: list[dict[str, Any]]  # The list of actions to apply  provided by the LLM
    hypothesis: list[dict[str, Any]]  # The hypothesis of the agent
    feedback: str  # The feedback given to the agent
    llm: dict[str, Any]  # The full raw info about request/response for auditability
    parsing_info: dict[str, Any]  # The parsing information (errors, warnings, extra keys, etc.)

    def to_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["actions"] = deepcopy(self.actions)
        d["hypothesis"] = [dict(x) for x in self.hypothesis]
        d["llm"] = deepcopy(self.llm)
        d["parsing_info"] = deepcopy(self.parsing_info)
        return d

    @classmethod
    def from_dict(cls, entry: dict[str, Any]) -> Event:
        return cls(
            prompt=entry["prompt"],
            output=entry["output"],
            raw_message=entry["raw_message"],
            filtered_message=entry["filtered_message"],
            noisy_message=entry["noisy_message"],
            final_message=entry["final_message"],
            actions=[dict(x) for x in entry["actions"]],
            hypothesis=[dict(x) for x in entry["hypothesis"]],
            feedback=entry["feedback"],
            llm=entry["llm"],
            parsing_info=deepcopy(entry["parsing_info"]),
        )

    def __eq__(self, other: Event) -> bool:
        return self.to_dict() == other.to_dict()
