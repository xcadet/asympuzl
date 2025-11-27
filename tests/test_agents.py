import pytest
from asympuzl.agents import Agent
from langchain.schema.messages import BaseMessage


@pytest.fixture
def mock_llm():
    return MockLLM()


class MockLLM:
    def __init__(self):
        pass

    def invoke(self, prompt: list[BaseMessage]) -> BaseMessage:
        return BaseMessage(content="test", type="test")


class MockLLMError:
    def __init__(self):
        pass

    def invoke(self, prompt: list[BaseMessage]) -> BaseMessage:
        raise Exception("test")


def test_agents_constructor():
    name = "Alice"
    llm = MockLLM()
    agent = Agent(llm, name)
    assert agent.llm == llm
    assert agent.name == name
    assert agent.meta == {}


def test_agents_run():
    agent = Agent(MockLLM(), "Alice")
    result = agent.run([])
    print(result)
    assert result.content == "test"


def test_agents_run_error():
    agent = Agent(MockLLMError(), "Alice")
    result = agent.run([])
    assert result is None
