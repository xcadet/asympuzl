import pytest
from asympuzl.environment import build_hypothesis, Environment
from asympuzl.puzzle import Puzzle
from asympuzl.actions import ReplaceWithAction
from asympuzl.feedback import FeedbackModule, FeedbackMode
from asympuzl.view_format import ViewFormatModule, ViewFormat
from asympuzl.noise import NoNoiseModule
from asympuzl.message_filter import NoMessageFilterModule
from asympuzl.conversation import ConversationModule
import copy


@pytest.fixture
def sample_puzzle():
    return Puzzle(num_slots=3, seed=42)


@pytest.fixture
def sample_environment(sample_puzzle):
    feedback_module = FeedbackModule(feedback_mode=FeedbackMode.NO_FEEDBACK)
    view_format_module = ViewFormatModule(view_format=ViewFormat.STRUCTURED)
    noise_module = NoNoiseModule(noise_probability=0.0, seed=1)
    message_filter_module = NoMessageFilterModule()
    conversation_module = ConversationModule(history_length=1)
    return Environment(
        puzzle=sample_puzzle,
        feedback_module=feedback_module,
        view_format_module=view_format_module,
        noise_module=noise_module,
        message_filter_module=message_filter_module,
        conversation_module=conversation_module,
    )


@pytest.mark.parametrize("num_slots", [1, 2, 3])
def test_build_hypothesis(num_slots: int):
    puzzle = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    hypothesis = build_hypothesis(puzzle, num_slots)
    assert len(hypothesis) == num_slots
    assert all(hypothesis[i]["shape"] == puzzle[i]["shape"] for i in range(num_slots))
    assert all(hypothesis[i]["color"] == puzzle[i]["color"] for i in range(num_slots))


def test_environment_initialization(sample_environment, sample_puzzle):
    puzzle = sample_puzzle
    assert sample_environment.puzzle == puzzle
    assert sample_environment.agent_a_hypothesis == build_hypothesis(
        sample_environment.agent_a_clues, puzzle.num_slots
    )
    assert sample_environment.agent_b_hypothesis == build_hypothesis(
        sample_environment.agent_b_clues, puzzle.num_slots
    )
    assert sample_environment.ground_truth == puzzle.ground_truth
    assert sample_environment.num_slots == puzzle.num_slots


def test_get_correct_and_incorrect_indices_all_incorrect(sample_environment):
    fake_view = [
        {"shape": "abc", "color": "def"},
        {"shape": "ghi", "color": "jkl"},
        {"shape": "mno", "color": "pqr"},
    ]
    correct_indices, incorrect_indices = sample_environment.get_correct_and_incorrect_indices(
        fake_view
    )
    assert correct_indices == []
    assert incorrect_indices == [0, 1, 2]


def test_get_correct_and_incorrect_indices_all_correct(sample_environment):
    correct_indices, incorrect_indices = sample_environment.get_correct_and_incorrect_indices(
        sample_environment.ground_truth
    )
    assert correct_indices == [0, 1, 2]
    assert incorrect_indices == []


def test_get_correct_and_incorrect_indices_partial_correct(sample_environment):
    fake_view = copy.deepcopy(sample_environment.ground_truth)
    fake_view[0]["shape"] = "abc"
    fake_view[1]["color"] = "abc"
    correct_indices, incorrect_indices = sample_environment.get_correct_and_incorrect_indices(
        fake_view
    )
    assert correct_indices == [2]
    assert incorrect_indices == [0, 1]


def test_agent_a_clues(sample_environment, sample_puzzle):
    assert sample_environment.agent_a_clues == sample_puzzle.agent_a_clues


def test_agent_b_clues(sample_environment, sample_puzzle):
    assert sample_environment.agent_b_clues == sample_puzzle.agent_b_clues


def test_ground_truth(sample_environment, sample_puzzle):
    assert sample_environment.ground_truth == sample_puzzle.ground_truth


def test_is_solved_agent_a_not_solved(sample_environment):
    assert sample_environment.is_solved_agent_a() == False


def test_is_solved_agent_a_solved(sample_environment):
    sample_environment.agent_a_hypothesis = sample_environment.ground_truth
    assert sample_environment.is_solved_agent_a() == True


def test_is_solved_agent_b_not_solved(sample_environment):
    assert sample_environment.is_solved_agent_b() == False


def test_is_solved_agent_b_solved(sample_environment):
    sample_environment.agent_b_hypothesis = sample_environment.ground_truth
    assert sample_environment.is_solved_agent_b() == True


def test_is_solved_agent_a_and_b_solved(sample_environment):
    sample_environment.agent_a_hypothesis = sample_environment.ground_truth
    sample_environment.agent_b_hypothesis = sample_environment.ground_truth
    assert sample_environment.is_solved_agent_a() == True
    assert sample_environment.is_solved_agent_b() == True
    assert sample_environment.is_solved() == True


def test_is_solved_agent_a_and_b_not_solved(sample_environment):
    assert sample_environment.is_solved_agent_a() == False
    assert sample_environment.is_solved_agent_b() == False
    assert sample_environment.is_solved() == False


def test_to_dict(sample_environment, sample_puzzle):
    env_dict = sample_environment.to_dict()
    assert env_dict["puzzle"] == sample_puzzle.to_dict()
    assert env_dict["agent_a_hypothesis"] == sample_environment.agent_a_hypothesis
    assert env_dict["agent_b_hypothesis"] == sample_environment.agent_b_hypothesis


def test_from_dict(sample_puzzle, sample_environment):
    env_dict = sample_environment.to_dict()
    restored_env = Environment.from_dict(env_dict)
    assert restored_env.agent_a_hypothesis == sample_environment.agent_a_hypothesis
    assert restored_env.agent_b_hypothesis == sample_environment.agent_b_hypothesis
    assert restored_env.ground_truth == sample_environment.ground_truth


def test_to_json(sample_environment):
    env_json = sample_environment.to_json()
    restored_env = Environment.from_json(env_json)
    assert restored_env.agent_a_hypothesis == sample_environment.agent_a_hypothesis
    assert restored_env.agent_b_hypothesis == sample_environment.agent_b_hypothesis
    assert restored_env.ground_truth == sample_environment.ground_truth


def test_apply_actions_agent_a(sample_environment):
    original_hypothesis = copy.deepcopy(sample_environment.agent_a_hypothesis)
    actions = [ReplaceWithAction(location=0, new_value={"shape": "circle", "color": "red"})]
    sample_environment.apply_actions_agent_a(actions)
    assert sample_environment.agent_a_hypothesis[0] == {"shape": "circle", "color": "red"}
    for i in range(1, len(sample_environment.agent_a_hypothesis)):
        assert sample_environment.agent_a_hypothesis[i] == original_hypothesis[i]


def test_apply_actions_agent_a_with_out_of_bounds(sample_environment):
    original_hypothesis = copy.deepcopy(sample_environment.agent_a_hypothesis)
    actions = [ReplaceWithAction(location=4, new_value={"shape": "circle", "color": "red"})]
    sample_environment.apply_actions_agent_a(actions)
    assert sample_environment.agent_a_hypothesis == original_hypothesis


def test_apply_actions_agent_b(sample_environment):
    original_hypothesis = copy.deepcopy(sample_environment.agent_b_hypothesis)
    actions = [ReplaceWithAction(location=0, new_value={"shape": "circle", "color": "red"})]
    sample_environment.apply_actions_agent_b(actions)
    assert sample_environment.agent_b_hypothesis[0] == {"shape": "circle", "color": "red"}
    for i in range(1, len(sample_environment.agent_b_hypothesis)):
        assert sample_environment.agent_b_hypothesis[i] == original_hypothesis[i]


def test_apply_actions_agent_b_with_out_of_bounds(sample_environment):
    original_hypothesis = copy.deepcopy(sample_environment.agent_b_hypothesis)
    actions = [ReplaceWithAction(location=4, new_value={"shape": "circle", "color": "red"})]
    sample_environment.apply_actions_agent_b(actions)
    assert sample_environment.agent_b_hypothesis == original_hypothesis
