"""Test file for the Puzzle class"""

import json
import pytest

from asympuzl.puzzle import (
    Puzzle,
    DEFAULT_SHAPES,
    COLOR_NAMES,
    DEFAULT_COLORS,
    generate_ground_truth,
    generate_agent_a_clues,
    generate_agent_b_clues,
)
import random


@pytest.fixture
def ground_truth_3():
    return generate_ground_truth(
        num_slots=3, rng=random.Random(123), shapes=DEFAULT_SHAPES, colors=COLOR_NAMES
    )


@pytest.fixture
def puzzle_3():
    return Puzzle(num_slots=3, seed=123)


@pytest.fixture
def puzzle_3_2_a_distractors():
    return Puzzle(num_slots=3, num_distractors_a=2, seed=123)


@pytest.fixture
def puzzle_3_2_b_distractors():
    return Puzzle(num_slots=3, num_distractors_b=2, seed=123)


@pytest.mark.parametrize("num_slots", [3, 4, 5])
def test_puzzle_initialization(num_slots: int, seed: int = 42):
    puzzle = Puzzle(num_slots=num_slots, seed=seed)
    print(puzzle)
    assert puzzle.num_slots == num_slots
    assert len(puzzle.ground_truth) == num_slots
    assert len(puzzle.agent_a_clues) == num_slots
    assert len(puzzle.agent_b_clues) == num_slots
    assert puzzle.num_distractors_a == 0
    assert puzzle.num_distractors_b == 0
    assert puzzle.seed == seed


def test_seeded_initialization():
    seed = 123
    puzzle1 = Puzzle(num_slots=3, seed=seed)
    puzzle2 = Puzzle(num_slots=3, seed=seed)

    # Verify seed is stored
    assert puzzle1.seed == seed
    assert puzzle2.seed == seed

    # Verify reproducibility - same seed produces same puzzle
    assert puzzle1.ground_truth == puzzle2.ground_truth
    assert puzzle1.agent_a_clues == puzzle2.agent_a_clues
    assert puzzle1.agent_b_clues == puzzle2.agent_b_clues

    # Different seed should produce different puzzle
    puzzle3 = Puzzle(num_slots=3, seed=456)
    assert puzzle3.ground_truth != puzzle1.ground_truth


def test_seeded_construction():
    seed = 123
    expected_ground_truth = [
        {"shape": "triangle", "color": "blue"},
        {"shape": "square", "color": "green"},
        {"shape": "circle", "color": "red"},
    ]
    expected_agent_a_clues = [
        {"shape": "triangle", "color": "unknown"},
        {"shape": "square", "color": "unknown"},
        {"shape": "circle", "color": "unknown"},
    ]
    expected_agent_b_clues = [
        {"shape": "circle", "color": "red"},
        {"shape": "triangle", "color": "blue"},
        {"shape": "square", "color": "green"},
    ]
    puzzle1 = Puzzle(num_slots=3, seed=seed)
    ground_truth = puzzle1.ground_truth
    agent_a_clues = puzzle1.agent_a_clues
    agent_b_clues = puzzle1.agent_b_clues
    assert ground_truth == expected_ground_truth
    assert agent_a_clues == expected_agent_a_clues
    assert agent_b_clues == expected_agent_b_clues


def test_seeded_ground_truth():
    seed = 123
    ground_truth = generate_ground_truth(
        num_slots=3, rng=random.Random(seed), shapes=DEFAULT_SHAPES, colors=COLOR_NAMES
    )
    assert ground_truth == [
        {"shape": "triangle", "color": "blue"},
        {"shape": "square", "color": "green"},
        {"shape": "circle", "color": "red"},
    ]


def test_seeded_agent_a_clues_no_distractors(ground_truth_3):
    seed = 123
    ground_truth = ground_truth_3
    agent_a_clues = generate_agent_a_clues(
        ground_truth=ground_truth,
        num_distractors=0,
        rng=random.Random(seed),
        shapes=DEFAULT_SHAPES,
        colors=COLOR_NAMES,
    )
    assert agent_a_clues == [
        {"shape": "triangle", "color": "unknown"},
        {"shape": "square", "color": "unknown"},
        {"shape": "circle", "color": "unknown"},
    ]


def test_seeded_agent_a_clues_with_distractors(ground_truth_3):
    seed = 123
    expected_agent_a_clues = [
        {"shape": "pentagon", "color": "unknown"},
        {"shape": "triangle", "color": "unknown"},
        {"shape": "rectangle", "color": "unknown"},
        {"shape": "square", "color": "unknown"},
        {"shape": "circle", "color": "unknown"},
    ]
    ground_truth = ground_truth_3
    agent_a_clues = generate_agent_a_clues(
        ground_truth=ground_truth,
        num_distractors=2,
        rng=random.Random(seed),
        shapes=DEFAULT_SHAPES,
        colors=COLOR_NAMES,
    )
    assert agent_a_clues == expected_agent_a_clues


def test_seeded_agent_b_clues_no_distractors(ground_truth_3):
    seed = 123
    ground_truth = ground_truth_3
    agent_b_clues = generate_agent_b_clues(
        ground_truth=ground_truth,
        num_distractors=0,
        rng=random.Random(seed),
        shapes=DEFAULT_SHAPES,
        colors=COLOR_NAMES,
    )
    assert agent_b_clues == [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "green"},
        {"shape": "triangle", "color": "blue"},
    ]


def test_seeded_agent_b_clues_with_distractors(ground_truth_3):
    seed = 123
    expected = [
        {"shape": "circle", "color": "red"},
        {"shape": "rectangle", "color": "cyan"},
        {"shape": "square", "color": "green"},
        {"shape": "pentagon", "color": "yellow"},
        {"shape": "triangle", "color": "blue"},
    ]
    ground_truth = ground_truth_3
    agent_b_clues = generate_agent_b_clues(
        ground_truth=ground_truth,
        num_distractors=2,
        rng=random.Random(seed),
        shapes=DEFAULT_SHAPES,
        colors=COLOR_NAMES,
    )
    assert agent_b_clues == expected


def test_puzzle_to_dict(puzzle_3):
    puzzle = puzzle_3
    result = puzzle.to_dict()
    assert "num_slots" in result
    assert "num_distractors_a" in result
    assert "num_distractors_b" in result
    assert "shapes" in result
    assert "colors" in result
    assert "ground_truth" in result
    assert "agent_a_clues" in result
    assert "agent_b_clues" in result
    assert "seed" in result


def test_puzzle_from_dict(puzzle_3):
    puzzle = puzzle_3
    puzzle_dict = puzzle.to_dict()
    restored = Puzzle.from_dict(puzzle_dict)
    assert restored.ground_truth == puzzle.ground_truth
    assert restored.agent_a_clues == puzzle.agent_a_clues
    assert restored.agent_b_clues == puzzle.agent_b_clues
    assert restored == puzzle


def test_puzzle_to_json(puzzle_3):
    puzzle = puzzle_3
    result = json.loads(puzzle.to_json())
    restored = Puzzle.from_dict(result)
    assert restored == puzzle


def test_puzzle_from_json(puzzle_3):
    puzzle = puzzle_3
    json_rtr = puzzle.to_json()
    restored = Puzzle.from_json(json_rtr)
    assert restored == puzzle


def test_pretty_print(puzzle_3):
    puzzle = puzzle_3
    puzzle.pretty_print()
