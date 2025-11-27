from enum import Enum, auto
from abc import ABC, abstractmethod


class MessageFilterMode(Enum):
    NONE = auto()


def message_filter_mode_to_str(mode: MessageFilterMode) -> str:
    return MESSAGE_FILTER_MODE_NAMES[mode]


MESSAGE_FILTER_MODE_NAMES: dict[MessageFilterMode, str] = {
    MessageFilterMode.NONE: "none",
}


class MessageFilterModule(ABC):

    @abstractmethod
    def filter_message(self, message: str) -> str:
        pass

    @abstractmethod
    def __eq__(self, other: object) -> bool:
        if not isinstance(other, MessageFilterModule):
            return False
        return self.message_filter_mode == other.message_filter_mode

    def to_dict(self) -> dict:
        return {"message_filter_mode": message_filter_mode_to_str(self.message_filter_mode)}

    @classmethod
    def from_dict(cls, d: dict) -> "MessageFilterModule":
        return get_message_filter_module_from_dict(d)


class NoMessageFilterModule(MessageFilterModule):
    def filter_message(self, message: str) -> str:
        return message

    def __eq__(self, other: object) -> bool:
        return super().__eq__(other) and isinstance(other, NoMessageFilterModule)

    def to_dict(self) -> dict:
        return {"message_filter_mode": message_filter_mode_to_str(MessageFilterMode.NONE)}

    @classmethod
    def from_dict(cls, d: dict) -> "NoMessageFilterModule":
        if str_to_message_filter_mode(d["message_filter_mode"]) != MessageFilterMode.NONE:
            raise ValueError(f"Invalid message filter mode: {d['message_filter_mode']}")
        return cls()


def str_to_message_filter_mode(message_filter_mode: str) -> MessageFilterMode:
    if message_filter_mode == message_filter_mode_to_str(MessageFilterMode.NONE):
        return MessageFilterMode.NONE
    else:
        raise ValueError(f"Unknown message filter mode: {message_filter_mode}")


def get_message_filter_module(message_filter_mode: MessageFilterMode) -> MessageFilterModule:
    if message_filter_mode == MessageFilterMode.NONE:
        return NoMessageFilterModule()
    else:
        raise ValueError(f"Unknown message filter mode: {message_filter_mode}")


def get_message_filter_module_from_dict(d: dict) -> MessageFilterModule:
    if d["message_filter_mode"] == message_filter_mode_to_str(MessageFilterMode.NONE):
        return NoMessageFilterModule.from_dict(d)
    else:
        raise ValueError(f"Unknown message filter mode: {d['message_filter_mode']}")
