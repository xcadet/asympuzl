from __future__ import annotations
import argparse
import os

from dotenv import load_dotenv
from logger import MLflowRunLogger as Logger

from two_agents_config import get_two_agents_parser
from asympuzl.puzzle import Puzzle
from asympuzl.llms import create_llm
from asympuzl.prompt import PromptTwoAgentsModule
from asympuzl.environment import Environment
from asympuzl.agents import Agent
from asympuzl.feedback import str_to_feedback_mode, get_feedback_module
from asympuzl.view_format import get_view_format_module, str_to_view_format
from asympuzl.noise import str_to_noise_mode, get_noise_module
from asympuzl.message_filter import get_message_filter_module, str_to_message_filter_mode
from asympuzl.conversation import ConversationModule
from two_player_experiment import TwoPlayerExperiment


def format_run_name(args: argparse.Namespace) -> str:
    return f"{args.model}-{args.num_slots}-{args.num_turns}-{args.num_distractors_a}-{args.num_distractors_b}-{args.feedback_mode}-{args.noise_mode}-{args.noise_probability}-{args.seed}-{args.view_format}-{args.output_format}-{args.experiment_name}"


def safe_create_llm(model_name: str, temperature: float, max_output_tokens: int, logger):
    try:
        llm = create_llm(model_name, temperature, max_output_tokens)
        logger.log_text(f"LLM: {llm}")
        return llm
    except Exception as e:
        logger.log_text(f"Error creating LLM: {e}")
        logger.end_run(status="FAILED")
        raise e


def main(args):
    load_dotenv()

    tracking_uri = os.getenv("MLFLOW_TRACKING_URI")
    assert tracking_uri is not None, "MLFLOW_TRACKING_URI is not set (Add it to your .env file)"

    with Logger(
        experiment=args.experiment_name,
        tracking_uri=tracking_uri,
        make_temp_run_dir=True,
        run_name=format_run_name(args),
    ) as logger:
        logger.set_tags(
            {
                "project": args.experiment_name,
                "stage": "train",
                "host": os.uname().nodename,
            }
        )
        logger.log_params(vars(args))

        # setup
        puzzle = Puzzle(
            num_slots=args.num_slots,
            num_distractors_a=args.num_distractors_a,
            num_distractors_b=args.num_distractors_b,
            seed=args.seed,
        )
        puzzle.pretty_print(log=logger.log_text)
        logger.log_text("Puzzle setup complete")
        logger.log_text("Setting up LLMs")
        llm = safe_create_llm(args.model, args.temperature, args.max_output_tokens, logger)
        logger.log_text(f"LLM: {llm}")
        logger.log_text("LLM setup complete")
        logger.log_text("Setting up environment")
        prompt_module = PromptTwoAgentsModule()
        feedback_module = get_feedback_module(str_to_feedback_mode(args.feedback_mode))
        view_format_module = get_view_format_module(str_to_view_format(args.view_format))
        noise_module = get_noise_module(
            str_to_noise_mode(args.noise_mode),
            args.noise_probability,
            args.seed,
            args.noise_character,
            args.noise_word_length,
        )
        message_filter_module = get_message_filter_module(
            str_to_message_filter_mode(args.message_filter_mode)
        )
        conversation_module = ConversationModule(args.history_length)
        env = Environment(
            puzzle=puzzle,
            feedback_module=feedback_module,
            view_format_module=view_format_module,
            noise_module=noise_module,
            message_filter_module=message_filter_module,
            conversation_module=conversation_module,
        )
        logger.log_text("Environment setup complete")
        logger.log_text("Setting up experiment")

        meta = {
            "model": args.model,
            "temperature": args.temperature,
            "max_output_tokens": args.max_output_tokens,
            "history_length": args.history_length,
            "view_format": args.view_format,
            "output_format": args.output_format,
        }

        experiment = TwoPlayerExperiment(
            env, Agent(llm, "Alice", meta=meta), Agent(llm, "Bob", meta=meta), prompt_module, logger
        )
        logger.log_text("Experiment setup complete")
        logger.log_text("Running experiment")
        record = experiment.run(max_turns=args.num_turns)
        logger.log_text("Experiment finished")
        logger.log_text(f"Record: {record}")
        logger.log_text("Record finished")

        out_dir = logger.run_dir
        (out_dir / "puzzle.json").write_text(puzzle.to_json(indent=2), encoding="utf-8")
        (out_dir / "record.json").write_text(record.to_json(indent=2), encoding="utf-8")
        logger.log_artifact(out_dir / "puzzle.json", artifact_path="data")
        logger.log_artifact(out_dir / "record.json", artifact_path="data")


if __name__ == "__main__":
    parser = get_two_agents_parser()
    args = parser.parse_args()
    main(args)
