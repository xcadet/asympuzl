from asympuzl.solve_status import (
    get_is_matching_color_and_shape_per_position,
    are_puzzle_views_equal,
    generate_per_position_match,
)


def test_get_is_matching_color_and_shape_per_position_complete():
    puzzle1 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    puzzle2 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    assert get_is_matching_color_and_shape_per_position(puzzle1, puzzle2) == [True, True, True]


def test_get_is_matching_color_and_shape_per_position_partial_color():
    puzzle1 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    puzzle2 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "yellow"},
    ]
    assert get_is_matching_color_and_shape_per_position(puzzle1, puzzle2) == [True, True, False]


def test_get_is_matching_color_and_shape_per_position_partial_shape():
    puzzle1 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    puzzle2 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "square", "color": "green"},
    ]
    assert get_is_matching_color_and_shape_per_position(puzzle1, puzzle2) == [True, True, False]


def test_get_is_matching_color_and_shape_per_position_partial_both():
    puzzle1 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    puzzle2 = [
        {"shape": "square", "color": "pink"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    assert get_is_matching_color_and_shape_per_position(puzzle1, puzzle2) == [False, True, True]


def test_are_views_equal_complete():
    puzzle1 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    puzzle2 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    assert are_puzzle_views_equal(puzzle1, puzzle2) == True


def test_are_views_equal_partial_color():
    puzzle1 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    puzzle2 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "yellow"},
    ]
    assert are_puzzle_views_equal(puzzle1, puzzle2) == False


def test_are_views_equal_partial_shape():
    puzzle1 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    puzzle2 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "square", "color": "green"},
    ]
    assert are_puzzle_views_equal(puzzle1, puzzle2) == False


def test_generate_per_position_no_mismatch():
    puzzle1 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    puzzle2 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    assert generate_per_position_match(puzzle1, puzzle2) == {
        0: {"color": True, "shape": True},
        1: {"color": True, "shape": True},
        2: {"color": True, "shape": True},
    }


def test_generate_per_position_mismatch_partial_color():
    puzzle1 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    puzzle2 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "yellow"},
    ]
    assert generate_per_position_match(puzzle1, puzzle2) == {
        0: {"color": True, "shape": True},
        1: {"color": True, "shape": True},
        2: {"color": False, "shape": True},
    }


def test_generate_per_position_mismatch_partial_shape():
    puzzle1 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    puzzle2 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "square", "color": "green"},
    ]
    assert generate_per_position_match(puzzle1, puzzle2) == {
        0: {"color": True, "shape": True},
        1: {"color": True, "shape": True},
        2: {"color": True, "shape": False},
    }


def test_generate_per_position_mismatch_partial_both():
    puzzle1 = [
        {"shape": "circle", "color": "red"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    puzzle2 = [
        {"shape": "square", "color": "pink"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    assert generate_per_position_match(puzzle1, puzzle2) == {
        0: {"color": False, "shape": False},
        1: {"color": True, "shape": True},
        2: {"color": True, "shape": True},
    }


def test_generate_per_position_mismatch_all():
    puzzle1 = [
        {"shape": "abc", "color": "def"},
        {"shape": "ghi", "color": "jkl"},
        {"shape": "mno", "color": "pqr"},
    ]
    puzzle2 = [
        {"shape": "square", "color": "pink"},
        {"shape": "square", "color": "blue"},
        {"shape": "triangle", "color": "green"},
    ]
    assert generate_per_position_match(puzzle1, puzzle2) == {
        0: {"color": False, "shape": False},
        1: {"color": False, "shape": False},
        2: {"color": False, "shape": False},
    }
