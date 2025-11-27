from __future__ import annotations
from dataclasses import dataclass
from typing import Any
from asympuzl.asympuzl_types import PUZZLE_VALUE, PUZZLE_TYPE
import logging

logger = logging.getLogger(__name__)


def is_puzzle_value_valid(puzzle_value: PUZZLE_VALUE) -> bool:
    """Validate the puzzle value."""
    assert "shape" in puzzle_value, "Shape is required"
    assert "color" in puzzle_value, "Color is required"
    return True


@dataclass
class ReplaceWithAction:
    """An action to replace a slot with a new value."""

    location: int
    new_value: PUZZLE_VALUE

    def __post_init__(self):
        """Validate the puzzle value."""
        assert is_puzzle_value_valid(self.new_value), f"Invalid puzzle value: {self.new_value}"

    def __repr__(self) -> str:
        """Return a string representation of the action."""
        return f"Replace({self.location}) -> {self.new_value}"

    def to_dict(self) -> dict[str, Any]:
        """Return a dictionary representation of the action."""
        return {
            "type": "ReplaceWith",
            "location": int(self.location),
            "new_value": dict(self.new_value),
        }

    @classmethod
    def from_dict(cls, entry: dict[str, Any]) -> ReplaceWithAction:
        """Create an action from a dictionary."""
        action_type = entry.get("type", "ReplaceWith")
        assert action_type == "ReplaceWith", f"Unknown action type: {action_type}"
        return cls(location=int(entry["location"]), new_value=dict(entry["new_value"]))


def actions_to_list_dict(actions: list[ReplaceWithAction]) -> list[dict[str, Any]]:
    """Convert a list of actions to a list of dictionaries."""
    return [a.to_dict() for a in (actions or [])]


def actions_from_list_dict(items: list[dict[str, Any]]) -> list[ReplaceWithAction]:
    """Convert a list of dictionaries to a list of actions."""
    return [ReplaceWithAction.from_dict(x) for x in (items or [])]


def apply_replace_with_action(
    action: ReplaceWithAction, puzzle_view: PUZZLE_TYPE
) -> tuple[PUZZLE_TYPE, dict | None]:
    """Apply a single replace action to the puzzle view.
    Returns tuple of (modified_view, error_info or None)
    """
    error_info = None

    # Check if location is out of bounds
    if action.location >= len(puzzle_view) or action.location < 0:
        error_info = {
            "type": "out_of_bounds",
            "location": action.location,
            "max_location": len(puzzle_view) - 1,
            "message": f"Location {action.location} is out of bounds (valid range: 0-{len(puzzle_view)-1})",
        }
        logger.warning(f"Action failed: {error_info['message']}")
        # Don't modify the puzzle view if action is invalid
        return puzzle_view, error_info

    # Apply the action
    puzzle_view[action.location] = action.new_value
    return puzzle_view, error_info


def apply_actions(
    actions: list[ReplaceWithAction], puzzle_view: PUZZLE_TYPE
) -> tuple[PUZZLE_TYPE, list[dict]]:
    """Apply multiple actions to the puzzle view.
    Returns tuple of (modified_view, list of error_info for failed actions)
    """
    errors = []
    for i, action in enumerate(actions):
        puzzle_view, error_info = apply_replace_with_action(action, puzzle_view)
        if error_info:
            error_info["action_index"] = i
            errors.append(error_info)
    return puzzle_view, errors
