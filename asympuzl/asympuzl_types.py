"""Types for the asymmetric puzzle game."""

PUZZLE_VALUE = dict[str, str | int]
PUZZLE_TYPE = list[PUZZLE_VALUE]
PUZZLE_MOVE = dict[str, dict[str, str | int]]
REPLACE_BY_ACTION = dict[str, dict[str, str | int]]
UNKNOWN = "unknown"
UNKNOWN_ENTRY = {"shape": UNKNOWN, "color": UNKNOWN}
