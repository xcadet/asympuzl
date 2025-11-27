from asympuzl.feedback import (
    FeedbackMode,
    render_no_feedback,
    str_to_feedback_mode,
    feedback_mode_to_str,
    format_own_part_count,
    format_other_part_count,
    ViewReport,
    SolveStatus,
    render_feedback_text,
    render_overall_puzzle,
    render_both_parts,
    render_own_part_only,
    render_own_part_count,
    render_both_parts_count,
    render_own_part_detailed,
    render_both_parts_detailed,
    get_valid_feedback_modes,
    get_feedback_module,
    FeedbackModule,
)
import pytest


def test_str_to_feedback_mode():
    assert str_to_feedback_mode("no_feedback") == FeedbackMode.NO_FEEDBACK
    assert str_to_feedback_mode("overall_puzzle") == FeedbackMode.OVERALL_PUZZLE
    assert str_to_feedback_mode("own_part_only") == FeedbackMode.OWN_PART_ONLY
    assert str_to_feedback_mode("own_part_detailed") == FeedbackMode.OWN_PART_DETAILED
    assert str_to_feedback_mode("both_parts") == FeedbackMode.BOTH_PARTS
    assert str_to_feedback_mode("both_parts_detailed") == FeedbackMode.BOTH_PARTS_DETAILED


def test_feedback_mode_to_str():
    assert feedback_mode_to_str(FeedbackMode.NO_FEEDBACK) == "no_feedback"
    assert feedback_mode_to_str(FeedbackMode.OVERALL_PUZZLE) == "overall_puzzle"
    assert feedback_mode_to_str(FeedbackMode.OWN_PART_ONLY) == "own_part_only"
    assert feedback_mode_to_str(FeedbackMode.OWN_PART_DETAILED) == "own_part_detailed"
    assert feedback_mode_to_str(FeedbackMode.BOTH_PARTS) == "both_parts"
    assert feedback_mode_to_str(FeedbackMode.BOTH_PARTS_DETAILED) == "both_parts_detailed"


def test_format_own_part_count():
    assert format_own_part_count(ViewReport(solved=True)) == "Your part of the puzzle is solved"
    assert (
        format_own_part_count(ViewReport(solved=False, incorrect_indices=[1, 2]))
        == "Your part of the puzzle is unsolved with 2 incorrect positions"
    )


def test_format_other_part_count():
    assert (
        format_other_part_count(ViewReport(solved=True)) == "The other part of the puzzle is solved"
    )
    assert (
        format_other_part_count(ViewReport(solved=False, incorrect_indices=[1, 2]))
        == "The other part of the puzzle is unsolved with 2 incorrect positions"
    )


def test_render_feedback_text_both_correct():
    report_a = ViewReport(solved=True, correct_indices=[0, 1, 2], incorrect_indices=[])
    report_b = ViewReport(solved=True, correct_indices=[3, 4], incorrect_indices=[])
    status = SolveStatus(joint_solved=True, a=report_a, b=report_b)

    assert render_no_feedback(status) == {"a": "", "b": ""}
    assert render_feedback_text(FeedbackMode.NO_FEEDBACK, status) == render_no_feedback(status)
    assert render_overall_puzzle(status) == {
        "a": "The puzzle is solved.",
        "b": "The puzzle is solved.",
    }
    assert render_feedback_text(FeedbackMode.OVERALL_PUZZLE, status) == render_overall_puzzle(
        status
    )
    assert render_both_parts(status) == {
        "a": "Your part of the puzzle is solved and the other part of the puzzle is solved.",
        "b": "Your part of the puzzle is solved and the other part of the puzzle is solved.",
    }
    assert render_feedback_text(FeedbackMode.BOTH_PARTS, status) == render_both_parts(status)
    assert render_own_part_only(status) == {
        "a": "Your part of the puzzle is solved.",
        "b": "Your part of the puzzle is solved.",
    }
    assert render_feedback_text(FeedbackMode.OWN_PART_ONLY, status) == render_own_part_only(status)
    assert render_own_part_count(status) == {
        "a": "Your part of the puzzle is solved.",
        "b": "Your part of the puzzle is solved.",
    }
    assert render_feedback_text(FeedbackMode.OWN_PART_COUNT, status) == render_own_part_count(
        status
    )
    assert render_both_parts_count(status) == {
        "a": "Your part of the puzzle is solved and the other part of the puzzle is solved.",
        "b": "Your part of the puzzle is solved and the other part of the puzzle is solved.",
    }
    assert render_feedback_text(FeedbackMode.BOTH_PARTS_COUNT, status) == render_both_parts_count(
        status
    )
    assert render_own_part_detailed(status) == {
        "a": "Your part of the puzzle is solved.",
        "b": "Your part of the puzzle is solved.",
    }
    assert render_feedback_text(FeedbackMode.OWN_PART_DETAILED, status) == render_own_part_detailed(
        status
    )
    assert render_both_parts_detailed(status) == {
        "a": "Your part of the puzzle is solved and the other part of the puzzle is solved.",
        "b": "Your part of the puzzle is solved and the other part of the puzzle is solved.",
    }
    assert render_feedback_text(
        FeedbackMode.BOTH_PARTS_DETAILED, status
    ) == render_both_parts_detailed(status)


def test_render_feedback_text_a_correct_b_incorrect():
    report_a = ViewReport(solved=True, correct_indices=[0, 1, 2], incorrect_indices=[])
    report_b = ViewReport(solved=False, correct_indices=[1], incorrect_indices=[0, 2])
    status = SolveStatus(joint_solved=report_a.solved and report_b.solved, a=report_a, b=report_b)

    assert render_no_feedback(status) == {"a": "", "b": ""}
    assert render_feedback_text(FeedbackMode.NO_FEEDBACK, status) == render_no_feedback(status)
    assert render_overall_puzzle(status) == {
        "a": "The puzzle is unsolved.",
        "b": "The puzzle is unsolved.",
    }
    assert render_feedback_text(FeedbackMode.OVERALL_PUZZLE, status) == render_overall_puzzle(
        status
    )
    assert render_both_parts(status) == {
        "a": "Your part of the puzzle is solved and the other part of the puzzle is unsolved.",
        "b": "Your part of the puzzle is unsolved and the other part of the puzzle is solved.",
    }
    assert render_feedback_text(FeedbackMode.BOTH_PARTS, status) == render_both_parts(status)
    assert render_own_part_only(status) == {
        "a": "Your part of the puzzle is solved.",
        "b": "Your part of the puzzle is unsolved.",
    }
    assert render_feedback_text(FeedbackMode.OWN_PART_ONLY, status) == render_own_part_only(status)
    assert render_own_part_count(status) == {
        "a": "Your part of the puzzle is solved.",
        "b": "Your part of the puzzle is unsolved with 2 incorrect positions.",
    }
    assert render_feedback_text(FeedbackMode.OWN_PART_COUNT, status) == render_own_part_count(
        status
    )
    assert render_both_parts_count(status) == {
        "a": "Your part of the puzzle is solved and the other part of the puzzle is unsolved with 2 incorrect positions.",
        "b": "Your part of the puzzle is unsolved with 2 incorrect positions and the other part of the puzzle is solved.",
    }
    assert render_feedback_text(FeedbackMode.BOTH_PARTS_COUNT, status) == render_both_parts_count(
        status
    )
    assert render_both_parts_count(status) == {
        "a": "Your part of the puzzle is solved and the other part of the puzzle is unsolved with 2 incorrect positions.",
        "b": "Your part of the puzzle is unsolved with 2 incorrect positions and the other part of the puzzle is solved.",
    }
    assert render_feedback_text(FeedbackMode.BOTH_PARTS_COUNT, status) == render_both_parts_count(
        status
    )
    assert render_own_part_detailed(status) == {
        "a": "Your part of the puzzle is solved.",
        "b": "Your part of the puzzle is unsolved (positions 1, 3 are incorrect).",
    }
    assert render_feedback_text(FeedbackMode.OWN_PART_DETAILED, status) == render_own_part_detailed(
        status
    )
    assert render_both_parts_detailed(status) == {
        "a": "Your part of the puzzle is solved and the other part of the puzzle is unsolved (positions 1, 3 are incorrect).",
        "b": "Your part of the puzzle is unsolved (positions 1, 3 are incorrect) and the other part of the puzzle is solved.",
    }
    assert render_feedback_text(
        FeedbackMode.BOTH_PARTS_DETAILED, status
    ) == render_both_parts_detailed(status)


def test_render_feedback_text_a_incorrect_b_correct():
    report_a = ViewReport(solved=False, correct_indices=[1], incorrect_indices=[0, 2])
    report_b = ViewReport(solved=True, correct_indices=[0, 1, 2], incorrect_indices=[])
    status = SolveStatus(joint_solved=report_a.solved and report_b.solved, a=report_a, b=report_b)

    assert render_no_feedback(status) == {"a": "", "b": ""}
    assert render_feedback_text(FeedbackMode.NO_FEEDBACK, status) == render_no_feedback(status)
    assert render_overall_puzzle(status) == {
        "a": "The puzzle is unsolved.",
        "b": "The puzzle is unsolved.",
    }
    assert render_feedback_text(FeedbackMode.OVERALL_PUZZLE, status) == render_overall_puzzle(
        status
    )
    assert render_both_parts(status) == {
        "a": "Your part of the puzzle is unsolved and the other part of the puzzle is solved.",
        "b": "Your part of the puzzle is solved and the other part of the puzzle is unsolved.",
    }
    assert render_feedback_text(FeedbackMode.BOTH_PARTS, status) == render_both_parts(status)
    assert render_own_part_only(status) == {
        "a": "Your part of the puzzle is unsolved.",
        "b": "Your part of the puzzle is solved.",
    }
    assert render_feedback_text(FeedbackMode.OWN_PART_ONLY, status) == render_own_part_only(status)
    assert render_own_part_count(status) == {
        "a": "Your part of the puzzle is unsolved with 2 incorrect positions.",
        "b": "Your part of the puzzle is solved.",
    }
    assert render_feedback_text(FeedbackMode.OWN_PART_COUNT, status) == render_own_part_count(
        status
    )
    assert render_both_parts_count(status) == {
        "a": "Your part of the puzzle is unsolved with 2 incorrect positions and the other part of the puzzle is solved.",
        "b": "Your part of the puzzle is solved and the other part of the puzzle is unsolved with 2 incorrect positions.",
    }
    assert render_feedback_text(FeedbackMode.BOTH_PARTS_COUNT, status) == render_both_parts_count(
        status
    )
    assert render_own_part_detailed(status) == {
        "a": "Your part of the puzzle is unsolved (positions 1, 3 are incorrect).",
        "b": "Your part of the puzzle is solved.",
    }
    assert render_feedback_text(FeedbackMode.OWN_PART_DETAILED, status) == render_own_part_detailed(
        status
    )
    assert render_both_parts_detailed(status) == {
        "a": "Your part of the puzzle is unsolved (positions 1, 3 are incorrect) and the other part of the puzzle is solved.",
        "b": "Your part of the puzzle is solved and the other part of the puzzle is unsolved (positions 1, 3 are incorrect).",
    }


def test_render_feedback_text_a_incorrect_b_incorrect():
    report_a = ViewReport(solved=False, correct_indices=[1], incorrect_indices=[0, 2])
    report_b = ViewReport(solved=False, correct_indices=[0], incorrect_indices=[1, 2])
    status = SolveStatus(joint_solved=report_a.solved and report_b.solved, a=report_a, b=report_b)

    assert render_no_feedback(status) == {"a": "", "b": ""}
    assert render_feedback_text(FeedbackMode.NO_FEEDBACK, status) == render_no_feedback(status)
    assert render_overall_puzzle(status) == {
        "a": "The puzzle is unsolved.",
        "b": "The puzzle is unsolved.",
    }
    assert render_feedback_text(FeedbackMode.OVERALL_PUZZLE, status) == render_overall_puzzle(
        status
    )
    assert render_both_parts(status) == {
        "a": "Your part of the puzzle is unsolved and the other part of the puzzle is unsolved.",
        "b": "Your part of the puzzle is unsolved and the other part of the puzzle is unsolved.",
    }
    assert render_feedback_text(FeedbackMode.BOTH_PARTS, status) == render_both_parts(status)
    assert render_own_part_only(status) == {
        "a": "Your part of the puzzle is unsolved.",
        "b": "Your part of the puzzle is unsolved.",
    }
    assert render_feedback_text(FeedbackMode.OWN_PART_ONLY, status) == render_own_part_only(status)
    assert render_own_part_count(status) == {
        "a": "Your part of the puzzle is unsolved with 2 incorrect positions.",
        "b": "Your part of the puzzle is unsolved with 2 incorrect positions.",
    }
    assert render_feedback_text(FeedbackMode.OWN_PART_COUNT, status) == render_own_part_count(
        status
    )
    assert render_both_parts_count(status) == {
        "a": "Your part of the puzzle is unsolved with 2 incorrect positions and the other part of the puzzle is unsolved with 2 incorrect positions.",
        "b": "Your part of the puzzle is unsolved with 2 incorrect positions and the other part of the puzzle is unsolved with 2 incorrect positions.",
    }
    assert render_feedback_text(FeedbackMode.BOTH_PARTS_COUNT, status) == render_both_parts_count(
        status
    )
    assert render_own_part_detailed(status) == {
        "a": "Your part of the puzzle is unsolved (positions 1, 3 are incorrect).",
        "b": "Your part of the puzzle is unsolved (positions 2, 3 are incorrect).",
    }
    assert render_feedback_text(FeedbackMode.OWN_PART_DETAILED, status) == render_own_part_detailed(
        status
    )
    assert render_both_parts_detailed(status) == {
        "a": "Your part of the puzzle is unsolved (positions 1, 3 are incorrect) and the other part of the puzzle is unsolved (positions 2, 3 are incorrect).",
        "b": "Your part of the puzzle is unsolved (positions 2, 3 are incorrect) and the other part of the puzzle is unsolved (positions 1, 3 are incorrect).",
    }
    assert render_feedback_text(
        FeedbackMode.BOTH_PARTS_DETAILED, status
    ) == render_both_parts_detailed(status)


def test_render_feedback_text_a_b_incorrect_single():
    report_a = ViewReport(solved=True, correct_indices=[0, 1, 2], incorrect_indices=[])
    report_b = ViewReport(solved=False, correct_indices=[0, 1], incorrect_indices=[2])
    status = SolveStatus(joint_solved=report_a.solved and report_b.solved, a=report_a, b=report_b)

    assert render_no_feedback(status) == {"a": "", "b": ""}
    assert render_feedback_text(FeedbackMode.NO_FEEDBACK, status) == render_no_feedback(status)
    assert render_overall_puzzle(status) == {
        "a": "The puzzle is unsolved.",
        "b": "The puzzle is unsolved.",
    }
    assert render_feedback_text(FeedbackMode.OVERALL_PUZZLE, status) == render_overall_puzzle(
        status
    )
    assert render_both_parts(status) == {
        "a": "Your part of the puzzle is solved and the other part of the puzzle is unsolved.",
        "b": "Your part of the puzzle is unsolved and the other part of the puzzle is solved.",
    }
    assert render_feedback_text(FeedbackMode.BOTH_PARTS, status) == render_both_parts(status)
    assert render_own_part_only(status) == {
        "a": "Your part of the puzzle is solved.",
        "b": "Your part of the puzzle is unsolved.",
    }
    assert render_feedback_text(FeedbackMode.OWN_PART_ONLY, status) == render_own_part_only(status)
    assert render_own_part_count(status) == {
        "a": "Your part of the puzzle is solved.",
        "b": "Your part of the puzzle is unsolved with 1 incorrect position.",
    }
    assert render_feedback_text(FeedbackMode.OWN_PART_COUNT, status) == render_own_part_count(
        status
    )
    assert render_both_parts_count(status) == {
        "a": "Your part of the puzzle is solved and the other part of the puzzle is unsolved with 1 incorrect position.",
        "b": "Your part of the puzzle is unsolved with 1 incorrect position and the other part of the puzzle is solved.",
    }
    assert render_feedback_text(FeedbackMode.BOTH_PARTS_COUNT, status) == render_both_parts_count(
        status
    )
    assert render_own_part_detailed(status) == {
        "a": "Your part of the puzzle is solved.",
        "b": "Your part of the puzzle is unsolved (position 3 is incorrect).",
    }
    assert render_feedback_text(FeedbackMode.OWN_PART_DETAILED, status) == render_own_part_detailed(
        status
    )
    assert render_both_parts_detailed(status) == {
        "a": "Your part of the puzzle is solved and the other part of the puzzle is unsolved (position 3 is incorrect).",
        "b": "Your part of the puzzle is unsolved (position 3 is incorrect) and the other part of the puzzle is solved.",
    }


def test_render_feedback_text_unknown_mode():
    status = SolveStatus(
        joint_solved=False,
        a=ViewReport(solved=False, correct_indices=[0], incorrect_indices=[1, 2]),
        b=ViewReport(solved=False, correct_indices=[], incorrect_indices=[3, 4]),
    )
    with pytest.raises(ValueError, match="Unknown feedback mode"):
        render_feedback_text(None, status)


def test_get_valid_feedback_modes():
    assert get_valid_feedback_modes() == [
        "no_feedback",
        "overall_puzzle",
        "own_part_only",
        "own_part_detailed",
        "both_parts",
        "both_parts_detailed",
        "own_part_count",
        "both_parts_count",
    ]


def test_invalid_feedback_mode():
    with pytest.raises(ValueError, match="Unknown feedback mode: None"):
        render_feedback_text(
            None,
            SolveStatus(
                joint_solved=False,
                a=ViewReport(solved=False, correct_indices=[0], incorrect_indices=[1, 2]),
                b=ViewReport(solved=False, correct_indices=[], incorrect_indices=[3, 4]),
            ),
        )


def test_str_to_feedback_mode_invalid():
    with pytest.raises(ValueError, match="Invalid feedback mode: invalid_mode"):
        str_to_feedback_mode("invalid_mode")


def test_get_feedback_module():
    assert get_feedback_module(FeedbackMode.NO_FEEDBACK) == FeedbackModule(
        feedback_mode=FeedbackMode.NO_FEEDBACK
    )


def test_comparison_invalid():
    feedback = FeedbackModule(feedback_mode=FeedbackMode.NO_FEEDBACK)
    assert feedback != "invalid_object"


def test_get_feedback():
    feedback = FeedbackModule(feedback_mode=FeedbackMode.NO_FEEDBACK)
    feedback.get_feedback(
        SolveStatus(
            joint_solved=False,
            a=ViewReport(solved=False, correct_indices=[0], incorrect_indices=[1, 2]),
            b=ViewReport(solved=False, correct_indices=[], incorrect_indices=[3, 4]),
        )
    )
