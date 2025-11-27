from __future__ import annotations
from enum import Enum, auto
from typing import Iterable


class ViewFormat(Enum):
    STRUCTURED = auto()
    NATURAL = auto()


VIEW_FORMAT_NAMES: dict[ViewFormat, str] = {
    ViewFormat.STRUCTURED: "structured",
    ViewFormat.NATURAL: "natural",
}


def _norm_shape_color(item: dict[str, str]) -> dict[str, str]:
    """Normalize shape/color to lowercase without surrounding whitespace."""
    shape = str(item.get("shape", "")).strip().lower()
    color = str(item.get("color", "")).strip().lower() or "unknown"
    return {"shape": shape, "color": color}


def _iter_positions(view: list[dict[str, str]]) -> Iterable[tuple[int, dict[str, str]]]:
    """Yield (1-based position, normalized item)."""
    for idx, raw in enumerate(view, start=1):
        yield idx, _norm_shape_color(raw)


def _render_structured(view: list[dict[str, str]], sep: str = "\n") -> str:
    lines = [
        f'Position {pos}: {{"shape": "{it["shape"]}", "color": "{it["color"]}"}}'
        for pos, it in _iter_positions(view)
    ]
    return sep.join(lines)


def _render_natural(view: list[dict[str, str]], sep: str = " ") -> str:
    sentences = [
        (f'Position {pos}: the {it["shape"]} is {it["color"]}') for pos, it in _iter_positions(view)
    ]
    return (". ".join(sentences) + ".") if sentences else ""


def _render_natural_no_positions(view: list[dict[str, str]], sep: str = " ") -> str:
    sentences = [
        (f'the {it["shape"]}' + (" is " + it["color"] if it["color"] != "unknown" else ""))
        for pos, it in _iter_positions(view)
    ]
    # The first t should be capitalized
    sentences[0] = sentences[0].capitalize()
    return (", ".join(sentences) + ".") if sentences else ""


_RENDERERS = {
    ViewFormat.STRUCTURED: _render_structured,
    ViewFormat.NATURAL: _render_natural,
}


def convert_puzzle_view_to_prompt(view: list[dict[str, str]]) -> str:
    return _render_structured(view, sep="\n")


def convert_puzzle_view_to_natural_language(view: list[dict[str, str]]) -> str:
    return _render_natural(view, sep=" ")


def format_puzzle_view(
    view: list[dict[str, str]],
    view_format: ViewFormat = ViewFormat.STRUCTURED,
    *,
    sep: str | None = None,
) -> str:
    """
    Format puzzle view with several styles.
    """
    if view_format not in _RENDERERS:
        raise ValueError(f"Invalid view format: {view_format}")

    renderer = _RENDERERS[view_format]
    default_sep = {
        ViewFormat.STRUCTURED: "\n",
        ViewFormat.NATURAL: " ",
    }[view_format]

    return renderer(view, sep=sep or default_sep)


def format_puzzle_clues(
    clues: list[dict[str, str]],
    view_format: ViewFormat = ViewFormat.STRUCTURED,
    *,
    sep: str | None = None,
) -> str:
    """
    Format puzzle view with several styles.
    """
    if view_format not in [ViewFormat.NATURAL] or view_format not in _RENDERERS:
        raise ValueError(f"Invalid view format: {view_format}")

    return _render_natural_no_positions(clues)


class ViewFormatModule:
    def __init__(self, view_format: ViewFormat):
        self.view_format = view_format

    def format_view(self, view: list[dict[str, str]]) -> str:
        assert isinstance(view, list), "View must be a list, not a " + type(view).__name__
        if self.view_format == ViewFormat.STRUCTURED:
            return format_puzzle_view(view, ViewFormat.STRUCTURED)
        elif self.view_format == ViewFormat.NATURAL:
            return format_puzzle_view(view, ViewFormat.NATURAL)

    def format_clues(self, clues: list[dict[str, str]]) -> str:
        assert isinstance(clues, list), "Clues must be a list, not a " + type(clues).__name__
        if self.view_format == ViewFormat.STRUCTURED:
            return format_puzzle_clues(clues, ViewFormat.STRUCTURED)
        elif self.view_format == ViewFormat.NATURAL:
            return format_puzzle_clues(clues, ViewFormat.NATURAL)

    def to_dict(self) -> dict:
        return {"view_format": view_format_to_str(self.view_format)}

    @classmethod
    def from_dict(cls, d: dict) -> "ViewFormatModule":
        return cls(str_to_view_format(d["view_format"]))

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ViewFormatModule):
            return False
        return self.view_format == other.view_format


def view_format_to_str(view_format: ViewFormat) -> str:
    return VIEW_FORMAT_NAMES[view_format]


def str_to_view_format(view_format: str) -> ViewFormat:
    if view_format == "structured":
        return ViewFormat.STRUCTURED
    elif view_format == "natural":
        return ViewFormat.NATURAL
    else:
        raise ValueError(f"Unknown view format: {view_format}")


def get_view_format_module(view_format: ViewFormat) -> ViewFormatModule:
    return ViewFormatModule(view_format)
