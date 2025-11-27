import pytest
from asympuzl.view_format import (
    str_to_view_format,
    view_format_to_str,
    get_view_format_module,
    ViewFormatModule,
    ViewFormat,
)


def test_str_to_view_format():
    assert str_to_view_format("structured") == ViewFormat.STRUCTURED
    assert str_to_view_format("natural") == ViewFormat.NATURAL


def test_view_format_to_str():
    assert view_format_to_str(ViewFormat.STRUCTURED) == "structured"
    assert view_format_to_str(ViewFormat.NATURAL) == "natural"


def test_get_view_format_module():
    assert get_view_format_module(ViewFormat.STRUCTURED) == ViewFormatModule(
        view_format=ViewFormat.STRUCTURED
    )
    assert get_view_format_module(ViewFormat.NATURAL) == ViewFormatModule(
        view_format=ViewFormat.NATURAL
    )


@pytest.mark.parametrize(
    "format, expected",
    [
        (ViewFormat.STRUCTURED, 'Position 1: {"shape": "circle", "color": "red"}'),
        (ViewFormat.NATURAL, "Position 1: the circle is red."),
    ],
)
def test_format_view_structured(format, expected):
    view = [{"shape": "circle", "color": "red"}]
    view_format_module = ViewFormatModule(view_format=format)
    formatted = view_format_module.format_view(view)
    assert formatted == expected, f"Expected {expected}, got {formatted}"


@pytest.mark.parametrize("format, expected", [(ViewFormat.NATURAL, "The circle is red.")])
def test_format_clues_structured(format, expected):
    view_format_module = ViewFormatModule(view_format=format)
    clues = [{"shape": "circle", "color": "red"}]
    formatted = view_format_module.format_clues(clues)
    assert formatted == expected, f"Expected {expected}, got {formatted}"


@pytest.mark.parametrize("format, expected", [(ViewFormat.NATURAL, "The circle.")])
def test_format_clues_structured_unknown(format, expected):
    view_format_module = ViewFormatModule(view_format=format)
    clues = [{"shape": "circle", "color": "unknown"}]
    formatted = view_format_module.format_clues(clues)
    assert formatted == expected, f"Expected {expected}, got {formatted}"


@pytest.mark.parametrize("format", [ViewFormat.STRUCTURED])
def test_format_clues_structured_unknown(format):
    view_format_module = ViewFormatModule(view_format=format)
    clues = [{"shape": "circle", "color": "unknown"}]
    with pytest.raises(ValueError, match=f"Invalid view format: {format}"):
        view_format_module.format_clues(clues)
