import streamlit as st
import mlflow
import os
import json
from dotenv import load_dotenv
from experiments.mlflow_manager import MLflowManager

load_dotenv(".env")

st.set_page_config(
    page_title="Asympuz Experiment Viewer",
    layout="wide",
)

st.title("Asympuz Experiment Record Viewer")


@st.cache_resource
def init_mlflow():
    """Initialize MLflow manager and connection."""
    tracking_uri = os.getenv("MLFLOW_TRACKING_URI")
    if not tracking_uri:
        raise ValueError("MLFLOW_TRACKING_URI not set in .env file")

    mlflow.set_tracking_uri(tracking_uri)
    manager = MLflowManager(tracking_uri)
    return manager


def load_single_record(run_id):
    """Load record.json for a specific run."""
    manager = init_mlflow()
    artifact_path = manager.download_artifact(run_id, "data/record.json")
    with open(artifact_path, "r") as f:
        record = json.load(f)
    return record


def load_run_parameters(run_id):
    """Load parameters for a specific run."""
    manager = init_mlflow()
    return manager.get_run_params(run_id)


def is_position_correct(hypothesis_item, ground_truth_item):
    """Check if a hypothesis item matches the ground truth."""
    return (
        hypothesis_item["shape"] == ground_truth_item["shape"]
        and hypothesis_item["color"] == ground_truth_item["color"]
    )


def display_hypothesis_with_correctness(hypothesis, ground_truth, title):
    """Display hypothesis with correctness indicators."""
    with st.expander(title, expanded=False):
        for i, item in enumerate(hypothesis):
            pos = i + 1  # 1-indexed position
            if i < len(ground_truth):
                is_correct = is_position_correct(item, ground_truth[i])
                indicator = "[correct]" if is_correct else "[wrong]"
                color = "green" if is_correct else "red"
                st.markdown(f":{color}[**P{pos}**: {item['shape']} {item['color']} {indicator}]")
            else:
                st.text(f"P{pos}: {item['shape']} {item['color']}")


def display_turn(turn_data, turn_number, previous_turn_data=None):
    """Display a single turn with Alice, Feedback/Actions, and Bob in columns."""
    st.markdown(f"### Turn {turn_number}")

    agent_a = turn_data["agent_a"]
    agent_b = turn_data["agent_b"]

    env = turn_data["environment"]
    ground_truth = env["puzzle"]["ground_truth"]

    if previous_turn_data:
        prev_agent_a_hypothesis = previous_turn_data["agent_a"]["hypothesis"]
        prev_agent_b_hypothesis = previous_turn_data["agent_b"]["hypothesis"]
    else:
        prev_agent_a_hypothesis = env["agent_a_hypothesis"]
        prev_agent_b_hypothesis = env["agent_b_hypothesis"]

    col_alice, col_middle, col_bob = st.columns([2, 3, 2])

    with col_alice:
        st.markdown("**Alice**")

        display_hypothesis_with_correctness(
            prev_agent_a_hypothesis, ground_truth, "Puzzle State (before turn)"
        )

        with st.container(border=True):
            st.markdown(agent_a["final_message"])

        display_hypothesis_with_correctness(
            agent_a["hypothesis"], ground_truth, "Hypothesis (after actions)"
        )

        with st.expander("Input Prompt", expanded=False):
            st.code(agent_a.get("prompt", "N/A"), language=None)

        with st.expander("Raw LLM Output", expanded=False):
            st.code(agent_a["output"], language=None)

    with col_middle:
        st.markdown("**System & Actions**")

        with st.expander("Alice's Feedback & Actions", expanded=True):
            feedback_dict = agent_a["feedback"]
            alice_feedback = feedback_dict.get("a", feedback_dict)
            if alice_feedback:
                st.info(f"**Feedback:** {alice_feedback}")

            if agent_a["actions"]:
                st.markdown("**Actions:**")
                for action in agent_a["actions"]:
                    new_value = action["new_value"]
                    loc = action["location"] + 1  # 1-indexed
                    st.code(
                        f"Location {loc}: {new_value['shape']} {new_value['color']}",
                        language=None,
                    )
            else:
                st.text("No actions")

        with st.expander("Bob's Feedback & Actions", expanded=True):
            feedback_dict = agent_b["feedback"]
            bob_feedback = feedback_dict.get("b", feedback_dict)
            if bob_feedback:
                st.info(f"**Feedback:** {bob_feedback}")

            if agent_b["actions"]:
                st.markdown("**Actions:**")
                for action in agent_b["actions"]:
                    new_value = action["new_value"]
                    loc = action["location"] + 1  # 1-indexed
                    st.code(
                        f"Location {loc}: {new_value['shape']} {new_value['color']}",
                        language=None,
                    )
            else:
                st.text("No actions")

    with col_bob:
        st.markdown("**Bob**")

        display_hypothesis_with_correctness(
            prev_agent_b_hypothesis, ground_truth, "Puzzle State (before turn)"
        )

        with st.container(border=True):
            st.markdown(agent_b["final_message"])

        display_hypothesis_with_correctness(
            agent_b["hypothesis"], ground_truth, "Hypothesis (after actions)"
        )

        with st.expander("Input Prompt", expanded=False):
            st.code(agent_b.get("prompt", "N/A"), language=None)

        with st.expander("Raw LLM Output", expanded=False):
            st.code(agent_b["output"], language=None)

    st.divider()


def main():
    init_mlflow()

    st.sidebar.header("Run Selection")
    run_id = st.sidebar.text_input("Enter Run ID", placeholder="e.g., abc123def456...")

    if not run_id:
        st.info("Enter a run ID in the sidebar to view the experiment record.")
        return

    try:
        with st.spinner(f"Loading record for run {run_id[:8]}..."):
            record = load_single_record(run_id)
            run_params = load_run_parameters(run_id)

        meta = record["meta"]
        solved = meta["solved"]
        num_turns = meta["num_turns"]

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Run ID", run_id[:8])
        with col2:
            st.metric("Solved", "Yes" if solved else "No")
        with col3:
            st.metric("Turns", num_turns)
        with col4:
            seed_val = run_params.get("seed", "?")
            st.metric("Seed", seed_val)

        # Get ground truth from first turn
        turns = record["turns"]
        first_turn_env = turns[0]["environment"]
        ground_truth = first_turn_env["puzzle"]["ground_truth"]

        # Display Ground Truth at the top
        st.markdown("### Ground Truth")
        gt_cols = st.columns(len(ground_truth))
        for i, item in enumerate(ground_truth):
            with gt_cols[i]:
                st.markdown(f"**P{i + 1}**")
                st.markdown(f"{item['shape']} {item['color']}")

        st.markdown("---")

        with st.expander("Run Parameters"):
            import pandas as pd

            params_df = pd.DataFrame.from_dict(run_params, orient="index", columns=["Value"])
            st.dataframe(params_df, use_container_width=True)

        st.markdown("---")
        st.subheader("Conversation View")

        for turn_idx, turn_data in enumerate(turns, start=1):
            previous_turn = turns[turn_idx - 2] if turn_idx > 1 else None
            display_turn(turn_data, turn_idx, previous_turn)

    except Exception as e:
        st.error(f"Error loading run: {str(e)}")
        st.exception(e)


if __name__ == "__main__":
    main()
