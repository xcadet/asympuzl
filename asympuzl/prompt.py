from typing import Dict, List, Literal
from langchain.prompts import ChatPromptTemplate
import json
from asympuzl.environment import Environment
from asympuzl.view_format import _norm_shape_color
from asympuzl.templates import ROLE_SYSTEM_TEXT

ViewStyle = Literal["structured", "natural"]
OutputFormat = Literal["output_only", "output_ending"]


def format_authorized_actions_prompt(
    output_format: OutputFormat = "output_ending",
    include_message: bool = True,
) -> str:
    """
    Generate authorized actions prompt with specified output format.

    Args:
        output_format: "output_only" (must be exactly JSON) or "output_ending" (JSON at the end).
        include_message: If True, require a "message" field; if False, only "actions".
    """
    action_format = """Each action must follow this format:  
{"replace": <position>, "by": {"shape": <shape>, "color": <color>}}

Note: <position> uses 1-based indexing (position 1 is the first item, position 2 is the second item, etc.)

"""

    if include_message:
        fields = (
            '- "message": What you want to tell and ask to the other agent (the only thing the other agent will receive).\n'
            '- "actions": A list of actions to take (the other agent will not see your actions).'
        )
        example = {
            "message": "Please confirm the color of the circle.",
            "actions": [{"replace": 1, "by": {"shape": "circle", "color": "red"}}],
        }
    else:
        fields = '- "actions": A list of actions to take.'
        example = {
            "message": "Please confirm the color of the circle.",
            "actions": [{"replace": 1, "by": {"shape": "circle", "color": "red"}}],
        }

    if output_format == "output_only":
        prefix = "Your answer MUST be only a **valid JSON object** with the following fields:"
        suffix = "Return only this JSON object. Do not include explanations or comments outside the JSON."

    elif output_format == "output_ending":
        prefix = (
            "Your answer MUST END WITH a **valid JSON object** and include the following fields:"
        )
        suffix = ""
    else:
        raise ValueError(f"Invalid output_format: {output_format}")

    # Use json.dumps to render the example safely
    example_str = json.dumps(example, indent=2)
    return action_format + f"{prefix}\n{fields}\n\nExample:\n```json\n{example_str}\n```\n{suffix}"


def build_human_template(feedback: str, conversation_history: str) -> str:
    """Build human template conditionally including feedback section."""
    template_parts = [
        "# Puzzle State",
        "Initial clues:",
        "{agent_clues}",
        "",
        "Your current working hypothesis:",
        "{agent_hypothesis}",
        "",
    ]

    # Only include feedback section if there's actual feedback
    if feedback and feedback.strip():
        template_parts.extend(["Feedback:", "{feedback}", ""])

    if conversation_history and conversation_history.strip():
        template_parts.extend(["Recent conversation:", "{conversation_history}", ""])

    template_parts.extend(["Output format:", "{authorized_actions_prompt}"])

    return "\n".join(template_parts)


def get_agent_turn_prompt(
    role: Literal["A", "B"],
    agent_clues,
    agent_hypothesis,
    conversation_history: str,
    authorized_actions_prompt: str,
    feedback: str,
    num_slots: int,
):
    """
    Build a ChatPromptTemplate for either Agent A or Agent B without duplication.
    - role: "A" or "B"
    """
    if role not in ROLE_SYSTEM_TEXT:
        raise ValueError(f"Unknown role: {role}")

    system_txt = ROLE_SYSTEM_TEXT[role].format(num_slots=num_slots)

    # Use dynamic template that conditionally includes feedback
    human_template = build_human_template(feedback, conversation_history)

    return ChatPromptTemplate.from_messages(
        [
            ("system", system_txt),
            ("human", human_template),
        ]
    ).format_messages(
        agent_clues=agent_clues,
        agent_hypothesis=agent_hypothesis,
        conversation_history=conversation_history,
        authorized_actions_prompt=authorized_actions_prompt,
        feedback=feedback,
    )


def get_agent_a_turn_prompt(
    agent_clues: str,
    agent_hypothesis: str,
    conversation_history: str,
    authorized_actions_prompt: str,
    feedback: str,
    num_slots: int,
):
    return get_agent_turn_prompt(
        role="A",
        agent_clues=agent_clues,
        agent_hypothesis=agent_hypothesis,
        conversation_history=conversation_history,
        authorized_actions_prompt=authorized_actions_prompt,
        feedback=feedback,
        num_slots=num_slots,
    )


def get_agent_b_turn_prompt(
    agent_clues: str,
    agent_hypothesis: str,
    conversation_history: str,
    authorized_actions_prompt: str,
    feedback: str,
    num_slots: int,
):
    return get_agent_turn_prompt(
        role="B",
        agent_clues=agent_clues,
        agent_hypothesis=agent_hypothesis,
        conversation_history=conversation_history,
        authorized_actions_prompt=authorized_actions_prompt,
        feedback=feedback,
        num_slots=num_slots,
    )


class PromptTwoAgentsModule:

    def get_agent_a_turn_prompt(self, environment: Environment) -> str:
        return get_agent_a_turn_prompt(
            agent_clues=environment.view_format_module.format_clues(environment.agent_a_clues),
            agent_hypothesis=environment.view_format_module.format_view(
                environment.agent_a_hypothesis
            ),
            conversation_history=environment.conversation_module.get_history(),
            authorized_actions_prompt=format_authorized_actions_prompt(),
            feedback=environment.feedback_module.get_feedback(environment.get_status())["a"],
            num_slots=environment.num_slots,
        )

    def get_agent_b_turn_prompt(self, environment: Environment) -> str:
        return get_agent_b_turn_prompt(
            agent_clues=environment.view_format_module.format_clues(environment.agent_b_clues),
            agent_hypothesis=environment.view_format_module.format_view(
                environment.agent_b_hypothesis
            ),
            conversation_history=environment.conversation_module.get_history(),
            authorized_actions_prompt=format_authorized_actions_prompt(),
            feedback=environment.feedback_module.get_feedback(environment.get_status())["b"],
            num_slots=environment.num_slots,
        )
