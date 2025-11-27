# AsymPuzl: A minimal puzzle testbed for LLM-based two agent communication with information asymmetry

## 1. Installing dependencies
```
conda create --name asympuzl python=3.12 && conda activate asympuzl && pip install -e .
```

## 2. Starting mlflow

```
mlflow server --host 0.0.0.0 --port 5000
```

## 3. Setting up environment variables
We are using a `.env` file that gets loaded at runtime.
Please refer to [.env_template](./.env_template) and create your `.env` accordingly.
Set the `MLFLOW_TRACKING_URI` based on step 2.

Example of training run:
```bash
python experiments/main_two_agents.py --num-slots 5 --seed 0 --num-turns 15 --feedback-mode own_part_detailed --model anthropic-claude3.5 --temperature 0.0 --noise-mode none --noise-probability 0.0 --max-output-tokens 4096 --history-length 1 --view-format natural --output-format output_ending --experiment-name asympuzl --num-distractors-a 0 --num-distractors-b 0
```
This will evaluate claude3.5 on a puzzle with 5 pieces over 15 turns with per agent detailed feedback, with a temperature of 0.0, no noise in the communication a maximal number of output token of 4096, a history length of 1 a view natural view format with output enforcing a valid json at the end saved under the asympuzl mlflow experiment with 0 distractors for Alice and Bob.

At the end of you should get a run_id from mlflow.
```
Open locally: <MLFLOW_TRACKING_URI>/#/experiments/<experiment-name>/runs/<run_id>
```


## 4. Visualizing a game
Start the streamlit app

```
streamlit run visualizer.py
```

You can specify a run_id to analyze in the streamlit interface.

You can find the run_id either from step 3. or by accessing the mlflow dashboard directly (`MLFLOW_TRACKING_URI`).