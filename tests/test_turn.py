import pytest
from asympuzl.turn import Turn
from asympuzl.event import Event
from asympuzl.environment import Environment
from asympuzl.puzzle import Puzzle
from asympuzl.feedback import FeedbackModule, FeedbackMode
from asympuzl.view_format import ViewFormatModule, ViewFormat
from asympuzl.noise import NoNoiseModule
from asympuzl.message_filter import NoMessageFilterModule
from asympuzl.conversation import ConversationModule


@pytest.fixture
def sample_event1():
    return Event(
        prompt="What is the color of the shape?",
        output="The color of the shape is red.",
        raw_message="The color of the shape is red.",
        filtered_message="The color of the shape is red.",
        noisy_message="The color of the shape is red.",
        final_message="The color of the shape is red.",
        actions=[{"replace": 1, "by": {"shape": "circle", "color": "red"}}],
        hypothesis=[{"shape": "circle", "color": "red"}],
        feedback="",
        llm={
            "request": {
                "agent_name": "Alice",
                "model": "gpt-4o",
                "temperature": 0.0,
            },
        },
        parsing_info={},
    )


@pytest.fixture
def sample_event2():
    return Event(
        prompt="What is the color of the shape?",
        output="The color of the shape is red.",
        raw_message="The color of the shape is red.",
        filtered_message="The color of the shape is red.",
        noisy_message="The color of the shape is red.",
        final_message="The color of the shape is red.",
        actions=[{"replace": 2, "by": {"shape": "square", "color": "green"}}],
        hypothesis=[{"shape": "circle", "color": "red"}],
        feedback="",
        llm={
            "request": {
                "agent_name": "Bob",
                "model": "gpt-4o",
                "temperature": 0.0,
            },
        },
        parsing_info={},
    )


@pytest.fixture
def sample_environment():
    return Environment(
        puzzle=Puzzle(num_slots=3, seed=42),
        feedback_module=FeedbackModule(feedback_mode=FeedbackMode.NO_FEEDBACK),
        view_format_module=ViewFormatModule(view_format=ViewFormat.STRUCTURED),
        noise_module=NoNoiseModule(noise_probability=0.0, seed=1),
        message_filter_module=NoMessageFilterModule(),
        conversation_module=ConversationModule(history_length=1),
    )


@pytest.fixture
def sample_turn(sample_event1, sample_event2, sample_environment):
    return Turn(
        agent_a=sample_event1,
        agent_b=sample_event2,
        environment=sample_environment,
    )


def test_turn_construction(sample_turn, sample_event1, sample_event2, sample_environment):
    assert sample_turn.agent_a == sample_event1
    assert sample_turn.agent_b == sample_event2
    assert sample_turn.environment == sample_environment


def test_turn_to_dict(sample_turn, sample_event1, sample_event2, sample_environment):
    assert sample_turn.to_dict() == {
        "agent_a": sample_event1.to_dict(),
        "agent_b": sample_event2.to_dict(),
        "environment": sample_environment.to_dict(),
    }


def test_turn_from_dict(sample_turn):
    assert Turn.from_dict(sample_turn.to_dict()) == sample_turn
