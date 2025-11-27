class ConversationModule:
    def __init__(self, history_length: int):
        self.history_length = history_length
        self.history = []
        self.message_ndx = 1

    def get_history(self) -> list[str]:
        # The history should contain history_length messages of each agent
        history = []
        alice_count = 0
        bob_count = 0
        for entry in reversed(self.history):
            _, agent, _ = entry
            if agent == "Alice":
                alice_count += 1
            elif agent == "Bob":
                bob_count += 1
            else:
                raise ValueError(f"Invalid agent: {agent}")
            if alice_count <= self.history_length and agent == "Alice":
                history.append(format_entry(entry))
            if bob_count <= self.history_length and agent == "Bob":
                history.append(format_entry(entry))
            if alice_count >= self.history_length and bob_count >= self.history_length:
                break
        return "\n".join(history)

    def add_message(self, message: str, agent: str):
        self.history.append((self.message_ndx, agent, message))
        self.message_ndx += 1

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, ConversationModule):
            return False
        return (
            self.history_length == other.history_length
            and self.history == other.history
            and self.message_ndx == other.message_ndx
        )

    def to_dict(self) -> dict:
        return {
            "history_length": self.history_length,
            "history": self.history,
            "message_ndx": self.message_ndx,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "ConversationModule":
        module = cls(d["history_length"])
        module.history = d["history"]
        module.message_ndx = d["message_ndx"]
        return module


def format_entry(entry: tuple[int, str, str]) -> str:
    return f"[{entry[0]}] {entry[1]}: {entry[2]}"
