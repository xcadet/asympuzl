# feedback.py
from enum import Enum, auto
from dataclasses import dataclass, field


@dataclass
class ViewReport:
    solved: bool
    correct_indices: list[int] = field(default_factory=list)
    incorrect_indices: list[int] = field(default_factory=list)
    # Optionally expand later (color/shape/position deltas, etc.) - currently unused
    meta: dict[str, int] = field(default_factory=dict)


@dataclass
class SolveStatus:
    joint_solved: bool
    a: ViewReport
    b: ViewReport


class FeedbackMode(Enum):
    NO_FEEDBACK = auto()  # 1) No feedback is provided
    OVERALL_PUZZLE = auto()  # 2) Each agent is told if the puzzle is solved
    OWN_PART_ONLY = auto()  # 3) Each agent is told if their part of the puzzle is solved
    OWN_PART_DETAILED = auto()  # 4) Each agent is told detailed info about their part only
    BOTH_PARTS = auto()  # 5) Each agent is told if their and the other agent's part is solved
    BOTH_PARTS_DETAILED = auto()  # 6) Each agent is told detailed info about both parts
    OWN_PART_COUNT = auto()  # 7) Each agent is told the number of correct slots in their part
    BOTH_PARTS_COUNT = auto()  # 8) Each agent is told the number of correct slots in both parts


# Mapping from enum to string names
FEEDBACK_MODE_NAMES: dict[FeedbackMode, str] = {
    FeedbackMode.NO_FEEDBACK: "no_feedback",
    FeedbackMode.OVERALL_PUZZLE: "overall_puzzle",
    FeedbackMode.OWN_PART_ONLY: "own_part_only",
    FeedbackMode.OWN_PART_DETAILED: "own_part_detailed",
    FeedbackMode.BOTH_PARTS: "both_parts",
    FeedbackMode.BOTH_PARTS_DETAILED: "both_parts_detailed",
    FeedbackMode.OWN_PART_COUNT: "own_part_count",
    FeedbackMode.BOTH_PARTS_COUNT: "both_parts_count",
}


class FeedbackModule:
    def __init__(self, feedback_mode: FeedbackMode):
        self.feedback_mode = feedback_mode

    def get_feedback(self, status: SolveStatus) -> dict[str, str]:
        return render_feedback_text(self.feedback_mode, status)

    def to_dict(self) -> dict:
        return {"feedback_mode": feedback_mode_to_str(self.feedback_mode)}

    @classmethod
    def from_dict(cls, d: dict) -> "FeedbackModule":
        return cls(str_to_feedback_mode(d["feedback_mode"]))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, FeedbackModule):
            return False
        return self.feedback_mode == other.feedback_mode


def str_to_feedback_mode(mode: str) -> FeedbackMode:
    """Convert string name to FeedbackMode enum."""
    # Create reverse mapping for lookup
    name_to_mode = {name: mode for mode, name in FEEDBACK_MODE_NAMES.items()}
    if mode in name_to_mode:
        return name_to_mode[mode]
    else:
        raise ValueError(
            f"Invalid feedback mode: {mode}. Valid options: {list(name_to_mode.keys())}"
        )


def feedback_mode_to_str(mode: FeedbackMode) -> str:
    """Convert FeedbackMode enum to string name."""
    return FEEDBACK_MODE_NAMES[mode]


def get_valid_feedback_modes() -> list[str]:
    """Get list of valid string feedback modes for CLI choices."""
    return list(FEEDBACK_MODE_NAMES.values())


def _format_detailed_status(report: ViewReport) -> str:
    """Helper to format detailed status for a single agent's view."""
    if report.solved:
        return "solved"

    # Convert 0-based indices to 1-based for user-friendly display (the feedback api is 1-based)
    human_indices = [idx + 1 for idx in report.incorrect_indices]

    # Format indices nicely
    if len(human_indices) == 1:
        return f"unsolved (position {human_indices[0]} is incorrect)"
    else:
        indices_str = ", ".join(map(str, human_indices))
        return f"unsolved (positions {indices_str} are incorrect)"


def format_own_part_count(report: ViewReport, lowercase_first: bool = False) -> str:
    """Helper to format the number of correct positions in the own part."""
    start = "your" if lowercase_first else "Your"
    if report.solved:
        return start + " part of the puzzle is solved"
    else:
        return (
            start
            + f" part of the puzzle is unsolved with {len(report.incorrect_indices)} incorrect position"
            + "s" * (len(report.incorrect_indices) > 1)
        )


def format_other_part_count(report: ViewReport, lowercase_first: bool = False) -> str:
    start = "the" if lowercase_first else "The"
    if report.solved:
        return start + " other part of the puzzle is solved"
    else:
        return (
            start
            + f" other part of the puzzle is unsolved with {len(report.incorrect_indices)} incorrect position"
            + "s" * (len(report.incorrect_indices) > 1)
        )


def render_no_feedback(status: SolveStatus) -> dict[str, str]:
    return {"a": "", "b": ""}


def render_overall_puzzle(status: SolveStatus) -> dict[str, str]:
    txt = "solved" if status.joint_solved else "unsolved"
    return {"a": f"The puzzle is {txt}.", "b": f"The puzzle is {txt}."}


def render_both_parts(status: SolveStatus) -> dict[str, str]:
    a_txt = "solved" if status.a.solved else "unsolved"
    b_txt = "solved" if status.b.solved else "unsolved"
    return {
        "a": "Your part of the puzzle is "
        + a_txt
        + " and the other part of the puzzle is "
        + b_txt
        + ".",
        "b": "Your part of the puzzle is "
        + b_txt
        + " and the other part of the puzzle is "
        + a_txt
        + ".",
    }


def render_own_part_only(status: SolveStatus) -> dict[str, str]:
    a_txt = "solved" if status.a.solved else "unsolved"
    b_txt = "solved" if status.b.solved else "unsolved"
    return {
        "a": f"Your part of the puzzle is {a_txt}.",
        "b": f"Your part of the puzzle is {b_txt}.",
    }


def render_own_part_count(status: SolveStatus) -> dict[str, str]:
    return {"a": format_own_part_count(status.a) + ".", "b": format_own_part_count(status.b) + "."}


def render_both_parts_count(status: SolveStatus) -> dict[str, str]:
    return {
        "a": format_own_part_count(status.a)
        + " and "
        + format_other_part_count(status.b, lowercase_first=True)
        + ".",
        "b": format_own_part_count(status.b)
        + " and "
        + format_other_part_count(status.a, lowercase_first=True)
        + ".",
    }


def render_own_part_detailed(status: SolveStatus) -> dict[str, str]:
    a_txt = _format_detailed_status(status.a)
    b_txt = _format_detailed_status(status.b)
    return {
        "a": f"Your part of the puzzle is {a_txt}.",
        "b": f"Your part of the puzzle is {b_txt}.",
    }


def render_both_parts_detailed(status: SolveStatus) -> dict[str, str]:
    a_txt = _format_detailed_status(status.a)
    b_txt = _format_detailed_status(status.b)
    a_complete_txt = (
        "Your part of the puzzle is "
        + a_txt
        + " and the other part of the puzzle is "
        + b_txt
        + "."
    )
    b_complete_txt = (
        "Your part of the puzzle is "
        + b_txt
        + " and the other part of the puzzle is "
        + a_txt
        + "."
    )
    return {"a": a_complete_txt, "b": b_complete_txt}


def render_feedback_text(mode: FeedbackMode, status: SolveStatus) -> dict[str, str]:
    """
    Returns per-agent feedback strings, so you can tell each agent something different
    if you want (right now we mirror them, but this makes it future-proof).
    """
    if mode == FeedbackMode.NO_FEEDBACK:
        return render_no_feedback(status)
    elif mode == FeedbackMode.OVERALL_PUZZLE:
        return render_overall_puzzle(status)
    elif mode == FeedbackMode.BOTH_PARTS:
        return render_both_parts(status)
    elif mode == FeedbackMode.OWN_PART_ONLY:
        return render_own_part_only(status)
    elif mode == FeedbackMode.OWN_PART_COUNT:
        return render_own_part_count(status)
    elif mode == FeedbackMode.BOTH_PARTS_COUNT:
        return render_both_parts_count(status)
    elif mode == FeedbackMode.OWN_PART_DETAILED:
        return render_own_part_detailed(status)
    elif mode == FeedbackMode.BOTH_PARTS_DETAILED:
        return render_both_parts_detailed(status)
    else:
        raise ValueError(f"Unknown feedback mode: {mode}")


def get_feedback_module(feedback_mode: FeedbackMode) -> FeedbackModule:
    return FeedbackModule(feedback_mode)
