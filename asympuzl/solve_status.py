import numpy as np
from asympuzl.asympuzl_types import PUZZLE_TYPE


def get_is_matching_color_and_shape_per_position(
    puzzle_1: PUZZLE_TYPE, puzzle_2: PUZZLE_TYPE
) -> list[bool]:
    """
    Returns a list of booleans indicating if the puzzle view is solved at each position.
    """
    is_color_correct = get_is_color_matching_per_position(puzzle_1, puzzle_2)
    is_shape_correct = get_is_shape_matching_per_position(puzzle_1, puzzle_2)
    return [
        color_correct and shape_correct
        for color_correct, shape_correct in zip(is_color_correct, is_shape_correct)
    ]


def get_is_color_matching_per_position(puzzle_1: PUZZLE_TYPE, puzzle_2: PUZZLE_TYPE) -> list[bool]:
    """Return a list of booleans indicating if the color is matching at each position."""
    assert len(puzzle_1) == len(puzzle_2), "Puzzle views must have the same length"
    return [
        puzzle_item["color"] == reference_item["color"]
        for puzzle_item, reference_item in zip(puzzle_1, puzzle_2)
    ]


def get_is_shape_matching_per_position(puzzle_1: PUZZLE_TYPE, puzzle_2: PUZZLE_TYPE) -> list[bool]:
    """Return a list of booleans indicating if the shape is matching at each position."""
    assert len(puzzle_1) == len(puzzle_2), "Puzzle views must have the same length"
    return [
        puzzle_item["shape"] == reference_item["shape"]
        for puzzle_item, reference_item in zip(puzzle_1, puzzle_2)
    ]


def are_puzzle_views_equal(puzzle_1: PUZZLE_TYPE, puzzle_2: PUZZLE_TYPE) -> bool:
    assert len(puzzle_1) == len(puzzle_2), "Puzzle views must have the same length"
    # We do the comparison based on the positions
    return all(get_is_matching_color_and_shape_per_position(puzzle_1, puzzle_2))


def generate_per_position_match(
    puzzle_1: PUZZLE_TYPE, puzzle_2: PUZZLE_TYPE
) -> dict[str, dict[str, dict[str, bool]]]:
    assert len(puzzle_1) == len(puzzle_2), "Puzzle views must have the same length"
    report = {}
    is_color_matching = get_is_color_matching_per_position(puzzle_1, puzzle_2)
    is_shape_matching = get_is_shape_matching_per_position(puzzle_1, puzzle_2)
    report = {
        ndx: {"color": is_color_matching[ndx], "shape": is_shape_matching[ndx]}
        for ndx in range(len(puzzle_1))
    }
    assert len(report) == len(puzzle_1), "Report length does not match puzzle length"
    return report
