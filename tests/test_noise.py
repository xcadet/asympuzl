import pytest
from asympuzl.noise import (
    NoNoiseModule,
    CharacterNoiseModule,
    WordNoiseModule,
    get_noise_module,
    NoiseMode,
)
from scipy.stats import binomtest
import string


def test_no_noise():
    message = "Hello, world!"
    no_noise_module = NoNoiseModule(noise_probability=0.0, seed=1)
    assert no_noise_module.process_message(message) == message


@pytest.mark.parametrize("noise_probability", [0.0, 0.5, 1.0])
def test_character_noise(noise_probability):
    message = "Hello, world!"
    repetitions = 100
    noise_character = "_"
    p_value_threshold = 0.01
    character_noise_module = CharacterNoiseModule(
        noise_probability=noise_probability, seed=1, noise_character=noise_character
    )

    total_noisy = 0
    for _ in range(repetitions):
        noisy_message = character_noise_module.process_message(message)
        total_noisy += noisy_message.count(noise_character)

    num_trials = repetitions * len(message)
    result = binomtest(total_noisy, num_trials, noise_probability)

    assert result.pvalue > p_value_threshold


@pytest.mark.parametrize("noise_probability", [0.0, 0.5, 1.0])
def test_word_noise(noise_probability):
    message = "incident call bother rent command wander fireplace crutch slip marble"
    words = message.split()
    num_words = len(words)
    repetitions = 100
    word_noise_length = 3
    word_noise_module = WordNoiseModule(
        noise_probability=noise_probability, seed=1, noise_word_length=word_noise_length
    )

    noisy_messages = [word_noise_module.process_message(message) for _ in range(repetitions)]

    if noise_probability == 0.0:
        assert all(word_noise_module.noise_word not in msg for msg in noisy_messages)
    elif noise_probability == 1.0:
        assert all(
            msg.split() == [word_noise_module.noise_word] * num_words for msg in noisy_messages
        )
    else:
        total_noisy = sum(
            sum(w == word_noise_module.noise_word for w in msg.split()) for msg in noisy_messages
        )
        num_trials = repetitions * num_words
        result = binomtest(total_noisy, num_trials, noise_probability)
        assert result.pvalue > 0.01


def test_get_noise_module():
    seed = 1
    noise_probability = 0.0
    noise_character = "_"
    noise_word_length = 3
    assert get_noise_module(
        NoiseMode.NONE,
        noise_probability=noise_probability,
        seed=seed,
        noise_character=noise_character,
        noise_word_length=noise_word_length,
    ) == NoNoiseModule(noise_probability, seed, noise_character, noise_word_length)
    assert get_noise_module(
        NoiseMode.CHARACTER,
        noise_probability=noise_probability,
        seed=seed,
        noise_character=noise_character,
        noise_word_length=noise_word_length,
    ) == CharacterNoiseModule(noise_probability, seed, noise_character, noise_word_length)
    assert get_noise_module(
        NoiseMode.WORD,
        noise_probability=noise_probability,
        seed=seed,
        noise_character=noise_character,
        noise_word_length=noise_word_length,
    ) == WordNoiseModule(noise_probability, seed, noise_character, noise_word_length)
