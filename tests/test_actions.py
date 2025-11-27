import pytest
from asympuzl.actions import (
    ReplaceWithAction,
    actions_to_list_dict,
    actions_from_list_dict,
    apply_replace_with_action,
    apply_actions,
)
from asympuzl.puzzle import Puzzle


@pytest.fixture
def simple_puzzle():
    return Puzzle(num_slots=3, seed=42)


@pytest.fixture
def simple_action():
    return ReplaceWithAction(location=0, new_value={"shape": "circle", "color": "red"})


@pytest.fixture
def simple_action_out_of_bounds():
    return ReplaceWithAction(location=3, new_value={"shape": "circle", "color": "red"})


@pytest.fixture
def multiple_actions():
    return [
        ReplaceWithAction(location=0, new_value={"shape": "circle", "color": "red"}),
        ReplaceWithAction(location=1, new_value={"shape": "square", "color": "blue"}),
        ReplaceWithAction(location=2, new_value={"shape": "triangle", "color": "green"}),
    ]


@pytest.fixture
def multiple_actions_with_out_of_bounds():
    return [
        ReplaceWithAction(location=4, new_value={"shape": "circle", "color": "red"}),
        ReplaceWithAction(location=0, new_value={"shape": "circle", "color": "red"}),
        ReplaceWithAction(location=1, new_value={"shape": "square", "color": "blue"}),
        ReplaceWithAction(location=2, new_value={"shape": "triangle", "color": "green"}),
        ReplaceWithAction(location=-1, new_value={"shape": "triangle", "color": "green"}),
    ]


@pytest.mark.parametrize(
    "location,new_value",
    [
        (0, {"shape": "circle", "color": "red"}),
        (1, {"shape": "square", "color": "blue"}),
        (2, {"shape": "triangle", "color": "green"}),
    ],
)
def test_constructor(location, new_value):
    action = ReplaceWithAction(location, new_value)
    assert action.location == location
    assert action.new_value == new_value


def test_repr(simple_action):
    assert str(simple_action) == "Replace(0) -> {'shape': 'circle', 'color': 'red'}"


def test_to_dict(simple_action):
    assert simple_action.to_dict() == {
        "type": "ReplaceWith",
        "location": 0,
        "new_value": {"shape": "circle", "color": "red"},
    }


def test_from_dict(simple_action):
    assert ReplaceWithAction.from_dict(simple_action.to_dict()) == simple_action


def test_actions_to_list_dict(multiple_actions):
    assert actions_to_list_dict(multiple_actions) == [
        {"type": "ReplaceWith", "location": 0, "new_value": {"shape": "circle", "color": "red"}},
        {"type": "ReplaceWith", "location": 1, "new_value": {"shape": "square", "color": "blue"}},
        {
            "type": "ReplaceWith",
            "location": 2,
            "new_value": {"shape": "triangle", "color": "green"},
        },
    ]


def test_actions_from_list_dict(multiple_actions):
    assert actions_from_list_dict(actions_to_list_dict(multiple_actions)) == multiple_actions


def test_apply_replace_with_action(simple_puzzle, simple_action):
    puzzle_view = simple_puzzle.ground_truth
    assert apply_replace_with_action(simple_action, puzzle_view) == (puzzle_view, None)


def test_apply_replace_with_action_out_of_bounds(simple_puzzle, simple_action_out_of_bounds):
    puzzle_view = simple_puzzle.ground_truth
    assert apply_replace_with_action(simple_action_out_of_bounds, puzzle_view) == (
        puzzle_view,
        {
            "type": "out_of_bounds",
            "location": 3,
            "max_location": 2,
            "message": "Location 3 is out of bounds (valid range: 0-2)",
        },
    )


def test_apply_actions(multiple_actions):
    puzzle_view = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    assert apply_actions(multiple_actions, puzzle_view) == (puzzle_view, [])


def test_apply_actions_with_two_out_of_bounds(simple_puzzle, multiple_actions_with_out_of_bounds):
    puzzle_view = simple_puzzle.ground_truth
    actions = multiple_actions_with_out_of_bounds
    assert apply_actions(actions, puzzle_view) == (
        puzzle_view,
        [
            {
                "action_index": 0,
                "type": "out_of_bounds",
                "location": 4,
                "max_location": 2,
                "message": "Location 4 is out of bounds (valid range: 0-2)",
            },
            {
                "action_index": 4,
                "type": "out_of_bounds",
                "location": -1,
                "max_location": 2,
                "message": "Location -1 is out of bounds (valid range: 0-2)",
            },
        ],
    )
