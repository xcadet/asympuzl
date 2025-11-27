from asympuzl.environment import Environment
from asympuzl.agents import Agent
from logger import MLflowRunLogger as Logger
from asympuzl.turn import Turn
from asympuzl.record import Record
from asympuzl.event import Event
from asympuzl.parser import safe_parse_message_and_actions, serialize_lc_message, normalize_prompt
import copy
from asympuzl.prompt import PromptTwoAgentsModule
from asympuzl.actions import actions_to_list_dict


class TwoPlayerExperiment:
    def __init__(
        self,
        env: Environment,
        agent_a: Agent,
        agent_b: Agent,
        prompt_module: PromptTwoAgentsModule,
        logger: Logger,
    ):
        self.env = env
        self.agent_a = agent_a
        self.agent_b = agent_b
        self.logger = logger
        self.prompt_module = prompt_module
        self.turns: list[Turn] = []

    def run(self, max_turns: int) -> Record:
        for turn_ndx in range(max_turns):
            self.logger.log_text(f"[{turn_ndx + 1}/{max_turns}] Turn started.")
            turn = self.run_turn()
            solved = self.env.is_solved()
            self.turns.append(turn)
            self.logger.log_text(f"[{turn_ndx + 1}/{max_turns}] Turn finished.")
            if solved:
                self.logger.log_text(f"[{turn_ndx + 1}/{max_turns}] Turn solved.")
                break
        record = Record(
            turns=self.turns,
            meta={"max_turns": max_turns, "solved": solved, "num_turns": turn_ndx + 1},
        )
        return record

    def run_turn(self) -> Turn:
        status = self.env.get_status()
        feedback = self.env.feedback_module.get_feedback(status)
        agent_a_prompt = self.prompt_module.get_agent_a_turn_prompt(self.env)
        agent_a_output = self.agent_a.run(agent_a_prompt)
        agent_a_content = agent_a_output.content
        agent_a_raw_message, agent_a_actions, parsing_info_a = safe_parse_message_and_actions(
            agent_a_content
        )
        agent_a_filtered_message = self.env.message_filter_module.filter_message(
            agent_a_raw_message
        )
        agent_a_noisy_message = self.env.noise_module.process_message(agent_a_filtered_message)
        agent_a_final_message = agent_a_noisy_message
        self.env.conversation_module.add_message(agent_a_final_message, "Alice")
        agent_a_llm = {
            "request": {
                "agent_name": self.agent_a.name,
                **(self.agent_a.meta or {}),
            },
        }
        agent_b_prompt = self.prompt_module.get_agent_b_turn_prompt(self.env)
        agent_b_output = self.agent_b.run(agent_b_prompt)
        agent_b_content = agent_b_output.content
        agent_b_raw_message, agent_b_actions, parsing_info_b = safe_parse_message_and_actions(
            agent_b_content
        )
        agent_b_filtered_message = self.env.message_filter_module.filter_message(
            agent_b_raw_message
        )
        agent_b_noisy_message = self.env.noise_module.process_message(agent_b_filtered_message)
        agent_b_final_message = agent_b_noisy_message
        agent_b_llm = {
            "request": {
                "agent_name": self.agent_b.name,
                **(self.agent_b.meta or {}),
            },
        }
        self.env.conversation_module.add_message(agent_b_final_message, "Bob")
        self.env.apply_actions_agent_a(agent_a_actions)
        self.env.apply_actions_agent_b(agent_b_actions)
        agent_a_event = Event(
            prompt=normalize_prompt(agent_a_prompt),
            output=agent_a_content,
            raw_message=agent_a_raw_message,
            filtered_message=agent_a_filtered_message,
            noisy_message=agent_a_noisy_message,
            final_message=agent_a_final_message,
            actions=actions_to_list_dict(agent_a_actions),
            hypothesis=self.env.agent_a_hypothesis,
            feedback=feedback,
            llm=agent_a_llm,
            parsing_info=parsing_info_a,
        )
        agent_b_event = Event(
            prompt=normalize_prompt(agent_b_prompt),
            output=agent_b_content,
            raw_message=agent_b_raw_message,
            filtered_message=agent_b_filtered_message,
            noisy_message=agent_b_noisy_message,
            final_message=agent_b_final_message,
            actions=actions_to_list_dict(agent_b_actions),
            hypothesis=self.env.agent_b_hypothesis,
            feedback=feedback,
            llm=agent_b_llm,
            parsing_info=parsing_info_b,
        )

        return Turn(
            agent_a=agent_a_event, agent_b=agent_b_event, environment=copy.deepcopy(self.env)
        )
