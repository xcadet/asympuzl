HUMAN_TEMPLATE = (
    "# Puzzle State\n"
    "Initial clues:\n"
    "{agent_clues}\n\n"
    "Your current working hypothesis:\n"
    "{agent_hypothesis}\n\n"
    "Feedback:\n"
    "{feedback}\n\n"
    "Recent conversation:\n"
    "{conversation_history}\n\n"
    "Output format:\n"
    "{authorized_actions_prompt}\n"
)

ROLE_SYSTEM_TEXT = {
    "A": (
        "You are Alice.\n"
        "Your goal is to solve a symbolic puzzle with {num_slots} positions.\n"
        "Each position must have the correct (shape, color) pair.\n"
        "There might be invalid shapes in your clues.\n"
        "- Your initial clues contain the correct relative order of the shapes, but all colors are unknown.\n"
        "- Bob knows the shape–color mappings but not their positions.\n"
        "Communicate with Bob and update your WORKING HYPOTHESIS until the puzzle is solved."
    ),
    "B": (
        "You are Bob.\n"
        "Your goal is to solve a symbolic puzzle with {num_slots} positions.\n"
        "Each position must have the correct (shape, color) pair.\n"
        "There might be invalid shapes in your clues.\n"
        "- Your initial clues contain the correct shape–color mappings, but in random order.\n"
        "- Alice knows the correct order of shapes but not the colors.\n"
        "Communicate with Alice and update your WORKING HYPOTHESIS until the puzzle is solved."
    ),
}
