from asympuzl.prompt import (
    build_human_template,
    format_authorized_actions_prompt,
    get_agent_turn_prompt,
    get_agent_a_turn_prompt,
    get_agent_b_turn_prompt,
    PromptTwoAgentsModule,
)
from asympuzl.conversation import ConversationModule
from asympuzl.environment import Environment
from asympuzl.puzzle import Puzzle
from asympuzl.feedback import FeedbackModule, FeedbackMode
from asympuzl.view_format import ViewFormatModule, ViewFormat
from asympuzl.noise import NoNoiseModule
from asympuzl.message_filter import NoMessageFilterModule
import pytest


@pytest.fixture
def sample_feedback():
    return "The color of the shape is red."


@pytest.fixture
def sample_environment():
    return Environment(
        puzzle=Puzzle(num_slots=3, seed=42),
        feedback_module=FeedbackModule(feedback_mode=FeedbackMode.NO_FEEDBACK),
        view_format_module=ViewFormatModule(view_format=ViewFormat.NATURAL),
        noise_module=NoNoiseModule(noise_probability=0.0, seed=1),
        message_filter_module=NoMessageFilterModule(),
        conversation_module=ConversationModule(history_length=1),
    )


@pytest.fixture
def sample_conversation_history():
    conversation_module = ConversationModule(history_length=1)
    conversation_module.add_message("The color of the shape is red.", "Alice")
    conversation_module.add_message("The color of the shape is blue.", "Bob")
    return conversation_module.get_history()


def test_build_human_template(sample_feedback, sample_conversation_history):
    feedback = sample_feedback
    conversation_history = sample_conversation_history
    human_template = build_human_template(feedback, conversation_history)
    assert (
        human_template
        == "# Puzzle State\nInitial clues:\n{agent_clues}\n\nYour current working hypothesis:\n{agent_hypothesis}\n\nFeedback:\n{feedback}\n\nRecent conversation:\n{conversation_history}\n\nOutput format:\n{authorized_actions_prompt}"
    )


def test_format_authorized_actions_prompt():
    authorized_actions_prompt = format_authorized_actions_prompt(output_format="output_ending")
    assert (
        authorized_actions_prompt
        == """Each action must follow this format:  
{"replace": <position>, "by": {"shape": <shape>, "color": <color>}}

Note: <position> uses 1-based indexing (position 1 is the first item, position 2 is the second item, etc.)

Your answer MUST END WITH a **valid JSON object** and include the following fields:
- "message": What you want to tell and ask to the other agent (the only thing the other agent will receive).
- "actions": A list of actions to take (the other agent will not see your actions).

Example:
```json
{
  "message": "Please confirm the color of the circle.",
  "actions": [
    {
      "replace": 1,
      "by": {
        "shape": "circle",
        "color": "red"
      }
    }
  ]
}
```
"""
    )


def test_get_agent_turn_prompt():
    agent_clues = "The color of the shape is red."
    agent_hypothesis = "The color of the shape is blue."
    conversation_history = "The color of the shape is red."
    authorized_actions_prompt = format_authorized_actions_prompt(output_format="output_ending")
    feedback = "The color of the shape is red."
    num_slots = 1
    agent_turn_prompt = get_agent_turn_prompt(
        role="A",
        agent_clues=agent_clues,
        agent_hypothesis=agent_hypothesis,
        conversation_history=conversation_history,
        authorized_actions_prompt=authorized_actions_prompt,
        feedback=feedback,
        num_slots=num_slots,
    )


def test_get_agent_turn_prompt_b():
    agent_clues = "The color of the shape is red."
    agent_hypothesis = "The color of the shape is blue."
    conversation_history = "The color of the shape is red."
    authorized_actions_prompt = format_authorized_actions_prompt(output_format="output_ending")
    feedback = "The color of the shape is red."
    num_slots = 1
    agent_turn_prompt = get_agent_turn_prompt(
        role="B",
        agent_clues=agent_clues,
        agent_hypothesis=agent_hypothesis,
        conversation_history=conversation_history,
        authorized_actions_prompt=authorized_actions_prompt,
        feedback=feedback,
        num_slots=num_slots,
    )


def test_get_agent_turn_prompt_invalid_role():
    agent_clues = "The color of the shape is red."
    agent_hypothesis = "The color of the shape is blue."
    conversation_history = "The color of the shape is red."
    authorized_actions_prompt = format_authorized_actions_prompt(output_format="output_ending")
    feedback = "The color of the shape is red."
    num_slots = 1
    with pytest.raises(ValueError):
        agent_turn_prompt = get_agent_turn_prompt(
            role="C",
            agent_clues=agent_clues,
            agent_hypothesis=agent_hypothesis,
            conversation_history=conversation_history,
            authorized_actions_prompt=authorized_actions_prompt,
            feedback=feedback,
            num_slots=num_slots,
        )


def test_get_agent_a_turn_prompt():
    agent_clues = "The color of the shape is red."
    agent_hypothesis = "The color of the shape is blue."
    conversation_history = "The color of the shape is red."
    authorized_actions_prompt = format_authorized_actions_prompt(output_format="output_ending")
    feedback = "The color of the shape is red."
    num_slots = 1
    agent_turn_prompt = get_agent_a_turn_prompt(
        agent_clues=agent_clues,
        agent_hypothesis=agent_hypothesis,
        conversation_history=conversation_history,
        authorized_actions_prompt=authorized_actions_prompt,
        feedback=feedback,
        num_slots=num_slots,
    )
    assert agent_turn_prompt == get_agent_turn_prompt(
        role="A",
        agent_clues=agent_clues,
        agent_hypothesis=agent_hypothesis,
        conversation_history=conversation_history,
        authorized_actions_prompt=authorized_actions_prompt,
        feedback=feedback,
        num_slots=num_slots,
    )


def test_get_agent_b_turn_prompt():
    agent_clues = "The color of the shape is red."
    agent_hypothesis = "The color of the shape is blue."
    conversation_history = "The color of the shape is red."
    authorized_actions_prompt = format_authorized_actions_prompt(output_format="output_ending")
    feedback = "The color of the shape is red."
    num_slots = 1
    agent_turn_prompt = get_agent_b_turn_prompt(
        agent_clues=agent_clues,
        agent_hypothesis=agent_hypothesis,
        conversation_history=conversation_history,
        authorized_actions_prompt=authorized_actions_prompt,
        feedback=feedback,
        num_slots=num_slots,
    )
    assert agent_turn_prompt == get_agent_turn_prompt(
        role="B",
        agent_clues=agent_clues,
        agent_hypothesis=agent_hypothesis,
        conversation_history=conversation_history,
        authorized_actions_prompt=authorized_actions_prompt,
        feedback=feedback,
        num_slots=num_slots,
    )


def test_PromptTwoAgentsModule(sample_environment):
    prompt_module = PromptTwoAgentsModule()
    environment = sample_environment
    agent_clues = environment.view_format_module.format_clues(environment.agent_a_clues)
    agent_hypothesis = environment.view_format_module.format_view(environment.agent_a_hypothesis)
    conversation_history = environment.conversation_module.get_history()
    authorized_actions_prompt = format_authorized_actions_prompt(output_format="output_ending")
    feedback = environment.feedback_module.get_feedback(environment.get_status())["a"]
    num_slots = environment.num_slots
    agent_turn_prompt = prompt_module.get_agent_a_turn_prompt(environment)
    assert agent_turn_prompt == get_agent_turn_prompt(
        role="A",
        agent_clues=environment.view_format_module.format_clues(environment.agent_a_clues),
        agent_hypothesis=environment.view_format_module.format_view(environment.agent_a_hypothesis),
        conversation_history=environment.conversation_module.get_history(),
        authorized_actions_prompt=format_authorized_actions_prompt(output_format="output_ending"),
        feedback=environment.feedback_module.get_feedback(environment.get_status())["a"],
        num_slots=environment.num_slots,
    )
    agent_turn_prompt = prompt_module.get_agent_b_turn_prompt(environment)
    assert agent_turn_prompt == get_agent_turn_prompt(
        role="B",
        agent_clues=environment.view_format_module.format_clues(environment.agent_b_clues),
        agent_hypothesis=environment.view_format_module.format_view(environment.agent_b_hypothesis),
        conversation_history=environment.conversation_module.get_history(),
        authorized_actions_prompt=format_authorized_actions_prompt(output_format="output_ending"),
        feedback=environment.feedback_module.get_feedback(environment.get_status())["b"],
        num_slots=environment.num_slots,
    )
    # conversation_history = "The color of the shape is red."
    # authorized_actions_prompt = format_authorized_actions_prompt(output_format="output_ending")
    # feedback = "The color of the shape is red."
    # num_slots = 1
    # agent_turn_prompt = prompt_module.get_agent_a_turn_prompt(environment)
    # assert agent_turn_prompt == get_agent_turn_prompt(role="A", agent_clues=agent_clues, agent_hypothesis=agent_hypothesis, conversation_history=conversation_history, authorized_actions_prompt=authorized_actions_prompt, feedback=feedback, num_slots=num_slots)
    # agent_turn_prompt = prompt_module.get_agent_b_turn_prompt(environment)
    # assert agent_turn_prompt == get_agent_turn_prompt(role="B", agent_clues=agent_clues, agent_hypothesis=agent_hypothesis, conversation_history=conversation_history, authorized_actions_prompt=authorized_actions_prompt, feedback=feedback, num_slots=num_slots)
