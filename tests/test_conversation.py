import pytest
from asympuzl.conversation import ConversationModule, format_entry


def test_ConversationModule():
    conversation_module = ConversationModule(history_length=1)
    conversation_module.add_message("The color of the shape is red.", "Alice")
    assert conversation_module.get_history() == "[1] Alice: The color of the shape is red."
    conversation_module.add_message("The color of the shape is blue.", "Bob")
    assert (
        conversation_module.get_history()
        == "[2] Bob: The color of the shape is blue.\n[1] Alice: The color of the shape is red."
    )


def test_format_entry():
    entry = (1, "Alice", "The color of the shape is red.")
    assert format_entry(entry) == "[1] Alice: The color of the shape is red."


def test_equality():
    conversation_module1 = ConversationModule(history_length=1)
    conversation_module1.add_message("The color of the shape is red.", "Alice")
    conversation_module2 = ConversationModule(history_length=1)
    conversation_module2.add_message("The color of the shape is red.", "Alice")
    assert conversation_module1 == conversation_module2
    conversation_module3 = ConversationModule(history_length=2)
    conversation_module3.add_message("The color of the shape is red.", "Alice")
    assert conversation_module1 != conversation_module3
    assert conversation_module1 != "The color of the shape is red."


def test_equality_invalid_agent():
    conversation_module1 = ConversationModule(history_length=1)
    conversation_module1.add_message("The color of the shape is red.", "C")
    with pytest.raises(ValueError):
        conversation_module1.get_history()
