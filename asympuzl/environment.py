from __future__ import annotations
import copy
import json
import logging
from typing import Any
from asympuzl.asympuzl_types import PUZZLE_TYPE
from asympuzl.puzzle import Puzzle
from asympuzl.actions import ReplaceWithAction, apply_actions
from asympuzl.solve_status import get_is_matching_color_and_shape_per_position
from asympuzl.feedback import FeedbackModule, ViewReport, SolveStatus
from asympuzl.view_format import ViewFormatModule
from asympuzl.noise import NoiseModule
from asympuzl.message_filter import MessageFilterModule
from asympuzl.conversation import ConversationModule

logger = logging.getLogger(__name__)


def build_hypothesis(clues: PUZZLE_TYPE, num_slots: int) -> PUZZLE_TYPE:
    """Build the hypothesis for an agent based on the clues and the number of slots.

    Args:
        clues (PUZZLE_TYPE): The clues for the agent
        num_slots (int): The number of slots in the puzzle

    Returns:
        PUZZLE_TYPE: The hypothesis should be the truncated clues
    """
    assert num_slots >= 1, "num_slots must be at least 1"
    assert num_slots <= len(
        clues
    ), "num_slots must be less than or equal to the length of the clues"
    hypothesis = copy.deepcopy(clues[:num_slots])
    assert len(hypothesis) == num_slots, "Hypothesis length does not match num_slots"
    return hypothesis


class Environment:
    def __init__(
        self,
        puzzle: Puzzle,
        feedback_module: FeedbackModule,
        view_format_module: ViewFormatModule,
        noise_module: NoiseModule,
        message_filter_module: MessageFilterModule,
        conversation_module: ConversationModule,
    ):

        self._puzzle = puzzle
        self.feedback_module = feedback_module
        self.view_format_module = view_format_module
        self.noise_module = noise_module
        self.message_filter_module = message_filter_module
        self.conversation_module = conversation_module

        # Hypotheses should always be exactly num_slots size, even if clues have distractors
        self.agent_a_hypothesis = build_hypothesis(puzzle.agent_a_clues, puzzle.num_slots)
        # For agent B, truncate to num_slots if there are distractors
        self.agent_b_hypothesis = build_hypothesis(puzzle.agent_b_clues, puzzle.num_slots)

    def get_correct_and_incorrect_indices(self, view: PUZZLE_TYPE) -> tuple[list[int], list[int]]:
        """For the given view, return the indices of the correct and incorrect positions.

        The view is compared to the ground truth.

        Args:
            view (PUZZLE_TYPE): The view to check

        Returns:
            tuple[list[int], list[int]]: The indices of the correct and incorrect positions
        """
        is_matching = get_is_matching_color_and_shape_per_position(view, self.ground_truth)
        correct_indices = [i for i, is_match in enumerate(is_matching) if is_match]
        incorrect_indices = [i for i, is_match in enumerate(is_matching) if not is_match]
        return correct_indices, incorrect_indices

    @property
    def agent_a_clues(self) -> PUZZLE_TYPE:
        """Just forward the puzzle.agent_a_clues

        Returns:
            PUZZLE_TYPE: The agent A clues
        """
        return self._puzzle.agent_a_clues

    @property
    def agent_b_clues(self) -> PUZZLE_TYPE:
        """Just forward the puzzle.agent_b_clues

        Returns:
            PUZZLE_TYPE: The agent B clues
        """
        return self._puzzle.agent_b_clues

    @property
    def ground_truth(self) -> PUZZLE_TYPE:
        """Just forward the puzzle.ground_truth

        Returns:
            PUZZLE_TYPE: The ground truth
        """
        return self._puzzle.ground_truth

    @property
    def puzzle(self) -> Puzzle:
        """Ensure that the puzzle cannot be modified

        Returns:
            Puzzle: The puzzle
        """
        return self._puzzle

    def is_solved_agent_a(self) -> bool:
        correct_indices, incorrect_indices = self.get_correct_and_incorrect_indices(
            self.agent_a_hypothesis
        )
        assert len(correct_indices) + len(incorrect_indices) == len(self.ground_truth)
        return len(incorrect_indices) == 0

    def is_solved_agent_b(self) -> bool:
        correct_indices, incorrect_indices = self.get_correct_and_incorrect_indices(
            self.agent_b_hypothesis
        )
        assert len(correct_indices) + len(incorrect_indices) == len(self.ground_truth)
        return len(incorrect_indices) == 0

    def is_solved(self) -> bool:
        return self.is_solved_agent_a() and self.is_solved_agent_b()

    def apply_actions_agent_a(
        self, actions: list[ReplaceWithAction]
    ) -> tuple[PUZZLE_TYPE, list[dict[str, Any]]]:
        """Apply actions to agent A's hypothesis.
        Returns tuple of (updated_hypothesis, list of errors)
        """
        self.agent_a_hypothesis, errors = apply_actions(
            actions, copy.deepcopy(self.agent_a_hypothesis)
        )
        if errors:
            logger.info(f"Agent A: {len(errors)} action(s) failed out of {len(actions)}")
            for error in errors:
                logger.debug(f"Agent A action error: {error}")
        return self.agent_a_hypothesis, errors

    def apply_actions_agent_b(
        self, actions: list[ReplaceWithAction]
    ) -> tuple[PUZZLE_TYPE, list[dict[str, Any]]]:
        """Apply actions to agent B's hypothesis.
        Returns tuple of (updated_hypothesis, list of errors)
        """
        self.agent_b_hypothesis, errors = apply_actions(
            actions, copy.deepcopy(self.agent_b_hypothesis)
        )
        if errors:
            logger.info(f"Agent B: {len(errors)} action(s) failed out of {len(actions)}")
            for error in errors:
                logger.debug(f"Agent B action error: {error}")
        return self.agent_b_hypothesis, errors

    def to_dict(self) -> dict:
        """JSON-compliant snapshot of the environment state."""
        return {
            "puzzle": self._puzzle.to_dict(),  # uses Puzzle’s serializer
            "agent_a_hypothesis": copy.deepcopy(self.agent_a_hypothesis),
            "agent_b_hypothesis": copy.deepcopy(self.agent_b_hypothesis),
            "feedback_module": self.feedback_module.to_dict(),
            "view_format_module": self.view_format_module.to_dict(),
            "noise_module": self.noise_module.to_dict(),
            "message_filter_module": self.message_filter_module.to_dict(),
            "conversation_module": self.conversation_module.to_dict(),
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Environment":
        """Rebuild Environment + exact hypotheses from a dict."""
        puzzle = Puzzle.from_dict(d["puzzle"])
        # Restore hypotheses (fallback to initial views if absent)
        agent_a_hypothesis = copy.deepcopy(d["agent_a_hypothesis"])
        agent_b_hypothesis = copy.deepcopy(d["agent_b_hypothesis"])
        feedback_module = FeedbackModule.from_dict(d["feedback_module"])
        view_format_module = ViewFormatModule.from_dict(d["view_format_module"])
        noise_module = NoiseModule.from_dict(d["noise_module"])
        message_filter_module = MessageFilterModule.from_dict(d["message_filter_module"])
        conversation_module = ConversationModule.from_dict(d["conversation_module"])
        env = cls(
            puzzle,
            feedback_module,
            view_format_module,
            noise_module,
            message_filter_module,
            conversation_module,
        )
        env.agent_a_hypothesis = copy.deepcopy(agent_a_hypothesis)
        env.agent_b_hypothesis = copy.deepcopy(agent_b_hypothesis)
        return env

    def get_status(self) -> SolveStatus:
        self.is_solved()
        a_correct_indices, a_incorrect_indices = self.get_correct_and_incorrect_indices(
            self.agent_a_hypothesis
        )
        b_correct_indices, b_incorrect_indices = self.get_correct_and_incorrect_indices(
            self.agent_b_hypothesis
        )
        solve_status = SolveStatus(
            joint_solved=self.is_solved(),
            a=ViewReport(
                solved=self.is_solved_agent_a(),
                correct_indices=a_correct_indices,
                incorrect_indices=a_incorrect_indices,
                meta={},
            ),
            b=ViewReport(
                solved=self.is_solved_agent_b(),
                correct_indices=b_correct_indices,
                incorrect_indices=b_incorrect_indices,
                meta={},
            ),
        )
        return solve_status

    def to_json(self, **kwargs) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, **kwargs)

    @classmethod
    def from_json(cls, s: str) -> Environment:
        return cls.from_dict(json.loads(s))

    @property
    def num_slots(self) -> int:
        return self._puzzle.num_slots
