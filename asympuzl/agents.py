from langchain.schema.messages import BaseMessage
from typing import Dict, Any


class Agent:
    def __init__(self, llm, name="agent", meta: Dict[str, Any] | None = None):
        """Initializes the Agent with the given LLM, name, and metadata."""
        self.name = name
        self.llm = llm
        self.meta = meta or {}

    def run(self, prompt: list[BaseMessage], log=print) -> BaseMessage | None:
        """Invokes the LLM with the given prompt and returns the response."""
        log(f"[{self.name}] Running LLM with prompt: {prompt}")
        try:
            response = self.llm.invoke(prompt)
            return response
        except Exception as e:
            log(f"[{self.name} error] Failed to call LLM: {e}")
            return None
