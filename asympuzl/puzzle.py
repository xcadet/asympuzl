from __future__ import annotations
import random
from copy import deepcopy
from typing import Any
from collections import OrderedDict
import json

COLORS_TO_HEX = OrderedDict(
    {
        "red": "#FF0000",
        "green": "#00FF00",
        "blue": "#0000FF",
        "yellow": "#FFFF00",
        "cyan": "#00FFFF",
        "magenta": "#FF00FF",
        "orange": "#FFA500",
        "purple": "#800080",
        "lime": "#BFFF00",
        "pink": "#FFC0CB",
        "teal": "#008080",
        "navy": "#000080",
        "maroon": "#800000",
        "olive": "#808000",
        "brown": "#A52A2A",
        "gold": "#FFD700",
        "indigo": "#4B0082",
        "coral": "#FF7F50",
        "turquoise": "#40E0D0",
        "salmon": "#FA8072",
    }
)

DEFAULT_COLORS: list[tuple[str, str]] = list(COLORS_TO_HEX.items())
COLOR_NAME_TO_HEX = dict(DEFAULT_COLORS)
COLOR_NAMES: list[str] = list(COLOR_NAME_TO_HEX.keys())


DEFAULT_SHAPES: list[str] = [
    "circle",
    "square",
    "triangle",
    "rectangle",
    "pentagon",
    "hexagon",
    "heptagon",
    "octagon",
    "nonagon",
    "decagon",
    "star",
    "heart",
    "diamond",
    "crescent",
    "arrow",
    "cross",
    "parallelogram",
    "trapezoid",
    "ellipse",
    "moon",
]


class Puzzle:
    def __init__(
        self,
        num_slots: int = 3,
        num_distractors_a: int = 0,
        num_distractors_b: int = 0,
        shapes: list[str] = DEFAULT_SHAPES,
        colors: list[str] = COLOR_NAMES,
        seed: int = None,
    ):
        """Puzzle class for the asymmetric puzzle game

        Args:
            num_slots (int, optional): Number of true slots in the puzzle. Defaults to 3.
            num_distractors_a (int, optional): Number of distractors for Agent A. Defaults to 0.
            num_distractors_b (int, optional): Number of distractors for Agent B. Defaults to 0.
            shapes (list[str], optional): List of shapes for the puzzle. Defaults to DEFAULT_SHAPES.
            colors (list[str], optional): List of colors for the puzzle. Defaults to COLOR_NAMES.
            seed (int, optional): Random seed for the puzzle. Defaults to None.
        """
        self.shapes = shapes
        self.colors = colors
        self.num_slots = num_slots
        self.num_distractors_a = num_distractors_a
        self.num_distractors_b = num_distractors_b
        self.seed = seed
        self.rng = random.Random(self.seed)

        assert num_slots <= min(
            len(self.shapes), len(self.colors)
        ), "Not enough unique shapes/colors for requested grid size"
        assert num_slots + max(num_distractors_a, num_distractors_b) <= min(
            len(self.shapes), len(self.colors)
        ), "Not enough unique shapes/colors for puzzle + distractors"

        self.ground_truth = generate_ground_truth(num_slots, self.rng, self.shapes, self.colors)
        self.agent_a_clues = generate_agent_a_clues(
            self.ground_truth, self.num_distractors_a, self.rng, self.shapes, self.colors
        )
        self.agent_b_clues = generate_agent_b_clues(
            self.ground_truth, self.num_distractors_b, self.rng, self.shapes, self.colors
        )

    def __repr__(self):
        return f"Puzzle(num_slots={self.num_slots}, num_distractors_a={self.num_distractors_a}, num_distractors_b={self.num_distractors_b})"

    def pretty_print(self, log=print):
        log("Ground Truth:")
        for i, x in enumerate(self.ground_truth):
            log(f"  {i}: {x}")
        log("Agent A View:")
        for i, x in enumerate(self.agent_a_clues):
            log(f"  {i}: {x}")
        log("Agent B View:")
        for i, x in enumerate(self.agent_b_clues):
            log(f"  {i}: {x}")

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-compliant dict representation of the puzzle."""
        return {
            "num_slots": self.num_slots,
            "num_distractors_a": self.num_distractors_a,
            "num_distractors_b": self.num_distractors_b,
            "shapes": list(self.shapes),
            "colors": list(self.colors),
            "ground_truth": deepcopy(self.ground_truth),
            "agent_a_clues": deepcopy(self.agent_a_clues),
            "agent_b_clues": deepcopy(self.agent_b_clues),
            "seed": self.seed,
        }

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> "Puzzle":
        """Rebuild a Puzzle from a dict created by to_dict()."""
        obj = cls(
            num_slots=d["num_slots"],
            num_distractors_a=d.get("num_distractors_a", 0),
            num_distractors_b=d.get("num_distractors_b", 0),
            shapes=d["shapes"],
            colors=d["colors"],
            seed=d["seed"],
        )
        obj.ground_truth = deepcopy(d["ground_truth"])
        obj.agent_a_clues = deepcopy(d["agent_a_clues"])
        obj.agent_b_clues = deepcopy(d["agent_b_clues"])
        return obj

    def to_json(self, **kwargs) -> str:
        """Serialize to a JSON string."""
        return json.dumps(self.to_dict(), ensure_ascii=False, **kwargs)

    @classmethod
    def from_json(cls, s: str) -> Puzzle:
        """Deserialize from a JSON string."""
        return cls.from_dict(json.loads(s))

    def __eq__(self, other: Puzzle) -> bool:
        return self.to_dict() == other.to_dict()


def generate_ground_truth(
    num_slots: int, rng: random.Random, shapes: list[str], colors: list[str]
) -> list[dict[str, Any]]:
    """Generates the ground truth for a puzzle:

    The ground truth uses the first num_slots shapes and colors,
    this simplifies generating the distractors after.
    The rest of the shapes and colors can then be used for the distractors.

    Args:
        num_slots (int): Number of slots in the puzzle
        rng (random.Random): Random number generator
        shapes (list[str]): List of shapes
        colors (list[str]): List of colors

    Returns:
        list[dict[str, Any]]: List of ground truth slots
    """
    assert num_slots >= 1, "num_slots must be at least 1"
    # Use only the first num_slots shapes and colors
    shapes = list(shapes[:num_slots])
    colors = list(colors[:num_slots])

    # Shuffle both lists to randomize order
    rng.shuffle(shapes)
    rng.shuffle(colors)

    # Create the ground truth
    ground_truth: list[dict[str, Any]] = [{"shape": s, "color": c} for s, c in zip(shapes, colors)]
    assert len(ground_truth) == num_slots, "Ground truth length does not match num_slots"
    used_colors = [position["color"] for position in ground_truth]
    used_shapes = [position["shape"] for position in ground_truth]
    assert len(used_colors) == num_slots, "Used colors length does not match num_slots"
    assert len(used_shapes) == num_slots, "Used shapes length does not match num_slots"
    assert len(set(used_colors)) == num_slots, "Used colors set length does not match num_slots"
    assert len(set(used_shapes)) == num_slots, "Used shapes set length does not match num_slots"
    assert set(used_colors) == set(colors[:num_slots]), "Used colors set does not match colors"
    assert set(used_shapes) == set(shapes[:num_slots]), "Used shapes set does not match shapes"
    return ground_truth


def generate_agent_a_clues(
    ground_truth: list[dict[str, Any]],
    num_distractors: int,
    rng: random.Random,
    shapes: list[str],
    colors: list[str],
) -> list[dict[str, Any]]:
    view = [{"shape": x["shape"], "color": "unknown"} for x in ground_truth]
    num_slots = len(view)

    if num_distractors > 0:
        # Generate distractors from shapes beyond the num_slots index
        # This ensures no overlap with the actual puzzle pieces
        start_idx = num_slots
        # Then take the following num_distractors shapes
        end_idx = num_slots + num_distractors

        distractor_shapes = list(shapes[start_idx:end_idx])

        # Shuffle distractor shapes
        rng.shuffle(distractor_shapes)

        # Create distractor items (Agent A only sees shapes)
        distractors = [{"shape": s, "color": "unknown"} for s in distractor_shapes]

        # Insert distractors at random positions while preserving order of real items
        # Generate random insertion positions (can be between any two real items or at ends)
        total_positions = len(view) + len(distractors)
        insertion_positions = sorted(rng.sample(range(total_positions), len(distractors)))

        # Create final view by inserting distractors at chosen positions
        final_view = []
        real_item_idx = 0
        distractor_idx = 0

        for pos in range(total_positions):
            if (
                distractor_idx < len(insertion_positions)
                and pos == insertion_positions[distractor_idx]
            ):
                # Insert distractor at this position
                final_view.append(distractors[distractor_idx])
                distractor_idx += 1
            else:
                # Insert next real item (preserving order)
                if real_item_idx < len(view):
                    final_view.append(view[real_item_idx])
                    real_item_idx += 1
        view = final_view
    assert (
        len(view) == num_slots + num_distractors
    ), "View length does not match num_slots + num_distractors"
    # Agent A clues should only contain unknown colrso
    colors = [x["color"] for x in view]
    assert all(
        color == "unknown" for color in colors
    ), "Agent A clues should only contain unknown colors"
    return view


def generate_agent_b_clues(
    ground_truth: list[dict[str, Any]],
    num_distractors: int,
    rng: random.Random,
    shapes: list[str],
    colors: list[str],
) -> list[dict[str, Any]]:
    shuffled = deepcopy(ground_truth)
    num_slots = len(shuffled)

    if num_distractors > 0:
        # Generate distractors from shapes/colors beyond the first num_slots
        # This ensures no overlap with the actual puzzle pieces
        start_idx = num_slots
        end_idx = num_slots + num_distractors

        distractor_shapes = list(shapes[start_idx:end_idx])
        distractor_colors = list(colors[start_idx:end_idx])

        # Shuffle distractor lists to create random pairings
        rng.shuffle(distractor_shapes)
        rng.shuffle(distractor_colors)

        # Create distractor items
        distractors = [
            {"shape": s, "color": c} for s, c in zip(distractor_shapes, distractor_colors)
        ]

        # Combine real items with distractors
        shuffled.extend(distractors)

    # Shuffle the entire view (real items + distractors)
    rng.shuffle(shuffled)
    assert (
        len(shuffled) == num_slots + num_distractors
    ), "Shuffled length does not match num_slots + num_distractors"
    return shuffled
