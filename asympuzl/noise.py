from __future__ import annotations
from enum import Enum, auto
import string
from abc import ABC, abstractmethod
import numpy as np


class NoiseMode(Enum):
    NONE = auto()
    CHARACTER = auto()
    RANDOM_CHARACTER = auto()
    WORD = auto()


def str_to_noise_mode(mode: str) -> NoiseMode:
    if mode == "none":
        return NoiseMode.NONE
    elif mode == "character":
        return NoiseMode.CHARACTER
    elif mode == "random_character":
        return NoiseMode.RANDOM_CHARACTER
    elif mode == "word":
        return NoiseMode.WORD


def noise_mode_to_str(mode: NoiseMode) -> str:
    return NOISE_MODE_NAMES[mode]


NOISE_MODE_NAMES: dict[NoiseMode, str] = {
    NoiseMode.NONE: "none",
    NoiseMode.CHARACTER: "character",
    NoiseMode.RANDOM_CHARACTER: "random_character",
    NoiseMode.WORD: "word",
}


class NoiseModule(ABC):
    """Abstract base class for noise modules.

    Args:
        ABC (ABC): Abstract base class
    """

    def __init__(
        self,
        noise_probability: float,
        seed: int,
        noise_character: str = "_",
        noise_word_length: int = 5,
    ):
        """Initialize the noise module.

        Args:
            noise_probability (float): The probability of adding noise
            seed (int): The seed for the random number generator
            noise_character (str, optional): The character to use for character noise. Defaults to "_".
            noise_word_length (int, optional): The length of the word to use for word noise. Defaults to 5.
        """
        self.noise_probability = noise_probability
        self.seed = seed
        self.noise_character = noise_character
        self.noise_word_length = noise_word_length
        self.noise_word = noise_character * noise_word_length
        self.rng = np.random.default_rng(self.seed)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, NoiseModule):
            return False
        return (
            self.noise_probability == other.noise_probability
            and self.seed == other.seed
            and self.noise_character == other.noise_character
            and self.noise_word == other.noise_word
        )

    def to_dict(self) -> dict:
        return {
            "noise_probability": self.noise_probability,
            "seed": self.seed,
            "noise_character": self.noise_character,
            "noise_word_length": self.noise_word_length,
        }

    @classmethod
    def from_dict(cls, d: dict) -> NoiseModule:
        return get_noise_module_from_dict(d)

    @abstractmethod
    def process_message(self, message: str) -> str:
        """Abstract method to process a message.

        Args:
            message (str): The message to process

        Returns:
            str: The processed message
        """
        pass


class NoNoiseModule(NoiseModule):
    """Module to process a message without any noise."""

    def process_message(self, message: str) -> str:
        return message

    def __eq__(self, other: object) -> bool:
        return super().__eq__(other) and isinstance(other, NoNoiseModule)

    def to_dict(self) -> dict:
        payload = super().to_dict()
        payload["noise_mode"] = noise_mode_to_str(NoiseMode.NONE)
        return payload

    @classmethod
    def from_dict(cls, d: dict) -> NoNoiseModule:
        return NoNoiseModule(
            d["noise_probability"], d["seed"], d["noise_character"], d["noise_word_length"]
        )


class CharacterNoiseModule(NoiseModule):
    """Module to process a message with character noise."""

    def process_message(self, message: str) -> str:
        msg_as_array = np.array(list(message), dtype=object)
        per_position_replace = self.rng.uniform(0, 1, len(message)) < self.noise_probability
        msg_as_array[per_position_replace] = self.noise_character
        return "".join(msg_as_array)

    def __eq__(self, other: object) -> bool:
        return super().__eq__(other) and isinstance(other, CharacterNoiseModule)

    def to_dict(self) -> dict:
        payload = super().to_dict()
        payload["noise_mode"] = noise_mode_to_str(NoiseMode.CHARACTER)
        return payload

    @classmethod
    def from_dict(cls, d: dict) -> CharacterNoiseModule:
        return CharacterNoiseModule(
            d["noise_probability"], d["seed"], d["noise_character"], d["noise_word_length"]
        )


class RandomCharacterNoiseModule(NoiseModule):
    """Module to process a message with random character noise."""

    def process_message(self, message: str) -> str:
        msg_as_array = np.array(list(message), dtype=object)
        per_position_replace = self.rng.uniform(0, 1, len(message)) < self.noise_probability
        msg_as_array[per_position_replace] = self.rng.choice(
            list(string.ascii_letters), size=np.sum(per_position_replace), replace=True
        )
        return "".join(msg_as_array)

    def __eq__(self, other: object) -> bool:
        return super().__eq__(other) and isinstance(other, RandomCharacterNoiseModule)

    def to_dict(self) -> dict:
        payload = super().to_dict()
        payload["noise_mode"] = noise_mode_to_str(NoiseMode.RANDOM_CHARACTER)
        return payload

    @classmethod
    def from_dict(cls, d: dict) -> RandomCharacterNoiseModule:
        return RandomCharacterNoiseModule(
            d["noise_probability"], d["seed"], d["noise_character"], d["noise_word_length"]
        )


class WordNoiseModule(NoiseModule):
    """Module to process a message with word noise."""

    def process_message(self, message: str) -> str:
        words = message.split(" ")
        words_as_array = np.array(words, dtype=object)
        per_word_replace = self.rng.uniform(0, 1, len(words)) < self.noise_probability
        words_as_array[per_word_replace] = self.noise_word
        return " ".join(words_as_array)

    def __eq__(self, other: object) -> bool:
        return super().__eq__(other) and isinstance(other, WordNoiseModule)

    def to_dict(self) -> dict:
        payload = super().to_dict()
        payload["noise_mode"] = noise_mode_to_str(NoiseMode.WORD)
        return payload

    @classmethod
    def from_dict(cls, d: dict) -> WordNoiseModule:
        return WordNoiseModule(
            d["noise_probability"], d["seed"], d["noise_character"], d["noise_word_length"]
        )


def get_noise_module(
    noise_mode: NoiseMode,
    noise_probability: float,
    seed: int,
    noise_character: str = "_",
    noise_word_length: int = 5,
) -> NoiseModule:
    """Get the noise module based on the noise mode.

    Args:
        noise_mode (NoiseMode): The noise mode to use
        noise_probability (float): The probability of adding noise
        seed (int): The seed for the random number generator
        noise_character (str, optional): The character to use for character noise. Defaults to "_".
        noise_word_length (int, optional): The length of the word to use for word noise. Defaults to 5.
    """
    """Get the noise module based on the noise mode."""
    if noise_mode == NoiseMode.NONE:
        return NoNoiseModule(noise_probability, seed, noise_character, noise_word_length)
    elif noise_mode == NoiseMode.CHARACTER:
        return CharacterNoiseModule(noise_probability, seed, noise_character, noise_word_length)
    elif noise_mode == NoiseMode.WORD:
        return WordNoiseModule(noise_probability, seed, noise_character, noise_word_length)
    elif noise_mode == NoiseMode.RANDOM_CHARACTER:
        return RandomCharacterNoiseModule(
            noise_probability, seed, noise_character, noise_word_length
        )
    else:
        raise ValueError(f"Unknown noise mode: {noise_mode}")


def get_noise_module_from_dict(d: dict) -> NoiseModule:
    if "noise_mode" not in d:
        d["noise_mode"] = "random_character"
    noise_mode = str_to_noise_mode(d["noise_mode"])
    if noise_mode == NoiseMode.NONE:
        return NoNoiseModule.from_dict(d)
    elif noise_mode == NoiseMode.CHARACTER:
        return CharacterNoiseModule.from_dict(d)
    elif noise_mode == NoiseMode.RANDOM_CHARACTER:
        return RandomCharacterNoiseModule.from_dict(d)
    elif noise_mode == NoiseMode.WORD:
        return WordNoiseModule.from_dict(d)
    else:
        raise ValueError(f"Unknown noise mode: {d['noise_mode']}")
