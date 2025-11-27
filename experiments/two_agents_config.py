import argparse
from asympuzl.llms import load_valid_models_info
from asympuzl.feedback import get_valid_feedback_modes

# Number of slots
DEFAULT_NUM_SLOTS = 5
# Number of distractors for Agent A (Alice)
DEFAULT_NUM_DISTRACTORS_A = 0
# Number of distractors for Agent B (Bob)
DEFAULT_NUM_DISTRACTORS_B = 0
# Random seed for the puzzle
DEFAULT_SEED = 1
# Number of turns in the experiment
DEFAULT_NUM_TURNS = 10
# Feedbakc mode
DEFAULT_FEEDBACK_MODE = "no_feedback"
# Model to use for the experiment see experiments/configs/models
DEFAULT_MODEL = "openai-gpt3.5-turbo"
# Temperature for the model
DEFAULT_TEMPERATURE = 0.0
# Maximum number of tokens in the model's output
DEFAULT_MAX_OUTPUT_TOKENS = 4096
# History length for the model
DEFAULT_HISTORY_LENGTH = 1
# View format for the puzzle
DEFAULT_VIEW_FORMAT = "natural"
# Output format for the model
DEFAULT_OUTPUT_FORMAT = "output_ending"
# Experiment name (Where the results will be stored in mlflow)
DEFAULT_EXPERIMENT_NAME = "asympuzl-iclr"
# Noise type for the model
DEFAULT_NOISE_MODE = "none"
# Noise probability for the model (used when noise-type is not "none")
DEFAULT_NOISE_PROBABILITY = 0.0
DEFAULT_MESSAGE_FILTER_MODE = "none"
DEFAULT_NOISE_CHARACTER = "_"
DEFAULT_NOISE_WORD_LENGTH = 5


def get_two_agents_parser():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--num-slots", type=int, default=DEFAULT_NUM_SLOTS, help="Number of slots in the puzzle"
    )
    parser.add_argument(
        "--num-distractors-a",
        type=int,
        default=DEFAULT_NUM_DISTRACTORS_A,
        help="Number of distractors for Agent A (Alice)",
    )
    parser.add_argument(
        "--num-distractors-b",
        type=int,
        default=DEFAULT_NUM_DISTRACTORS_B,
        help="Number of distractors for Agent B (Bob)",
    )
    parser.add_argument("--seed", type=int, default=1, help="Random seed for the puzzle")
    parser.add_argument(
        "--num-turns", type=int, default=DEFAULT_NUM_TURNS, help="Number of turns in the experiment"
    )
    parser.add_argument(
        "--feedback-mode",
        type=str,
        default=DEFAULT_FEEDBACK_MODE,
        choices=get_valid_feedback_modes(),
        help="Feedback mode for the experiment",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=DEFAULT_MODEL,
        help="Model to use for the experiment",
        choices=load_valid_models_info(),
    )
    parser.add_argument(
        "--noise-mode",
        type=str,
        default=DEFAULT_NOISE_MODE,
        choices=["none", "character", "random_character", "word"],
        help="Noise type for the model",
    )
    parser.add_argument(
        "--noise-probability",
        type=float,
        default=DEFAULT_NOISE_PROBABILITY,
        help="Noise level for the model (used when noise-type is not 'none')",
    )
    parser.add_argument(
        "--noise-character",
        type=str,
        default=DEFAULT_NOISE_CHARACTER,
        help="Noise character for the model (used when noise-type is not 'none')",
    )
    parser.add_argument(
        "--noise-word-length",
        type=int,
        default=DEFAULT_NOISE_WORD_LENGTH,
        help="Noise word length for the model (used when noise-type is not 'none')",
    )
    parser.add_argument(
        "--message-filter-mode",
        type=str,
        default=DEFAULT_MESSAGE_FILTER_MODE,
        choices=["none"],
        help="Message filter mode for the model",
    )
    parser.add_argument(
        "--temperature", type=float, default=DEFAULT_TEMPERATURE, help="Temperature for the model"
    )
    parser.add_argument(
        "--max-output-tokens",
        type=int,
        default=DEFAULT_MAX_OUTPUT_TOKENS,
        help="Maximum number of tokens in the model's output ()",
    )
    parser.add_argument(
        "--history-length",
        type=int,
        default=DEFAULT_HISTORY_LENGTH,
        help="History length for the model",
    )
    parser.add_argument(
        "--view-format",
        type=str,
        default=DEFAULT_VIEW_FORMAT,
        choices=["natural", "structured"],
        help="View format for the puzzle",
    )
    parser.add_argument(
        "--output-format",
        type=str,
        default=DEFAULT_OUTPUT_FORMAT,
        choices=["output_ending", "output_only"],
        help="Output format for the model",
    )
    parser.add_argument(
        "--experiment-name", type=str, default=DEFAULT_EXPERIMENT_NAME, help="Experiment name"
    )
    return parser
