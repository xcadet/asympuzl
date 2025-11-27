import pytest
from asympuzl.event import Event


@pytest.fixture
def sample_event():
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


def test_event_construction(sample_event):
    assert sample_event.prompt == "What is the color of the shape?"
    assert sample_event.output == "The color of the shape is red."
    assert sample_event.raw_message == "The color of the shape is red."
    assert sample_event.filtered_message == "The color of the shape is red."
    assert sample_event.noisy_message == "The color of the shape is red."
    assert sample_event.final_message == "The color of the shape is red."
    assert sample_event.actions == [{"replace": 1, "by": {"shape": "circle", "color": "red"}}]
    assert sample_event.hypothesis == [{"shape": "circle", "color": "red"}]
    assert sample_event.feedback == ""
    assert sample_event.llm == {
        "request": {
            "agent_name": "Alice",
            "model": "gpt-4o",
            "temperature": 0.0,
        },
    }
    assert sample_event.parsing_info == {}


def test_event_to_dict(sample_event):
    assert sample_event.to_dict() == {
        "prompt": "What is the color of the shape?",
        "output": "The color of the shape is red.",
        "raw_message": "The color of the shape is red.",
        "filtered_message": "The color of the shape is red.",
        "noisy_message": "The color of the shape is red.",
        "final_message": "The color of the shape is red.",
        "actions": [{"replace": 1, "by": {"shape": "circle", "color": "red"}}],
        "hypothesis": [{"shape": "circle", "color": "red"}],
        "feedback": "",
        "llm": {
            "request": {
                "agent_name": "Alice",
                "model": "gpt-4o",
                "temperature": 0.0,
            },
        },
        "parsing_info": {},
    }


def test_event_from_dict(sample_event):
    assert Event.from_dict(sample_event.to_dict()) == sample_event
