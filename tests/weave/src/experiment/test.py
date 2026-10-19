
import weave
import ollama
import json
import asyncio
from pathlib import Path

MODEL_NAME="qwen3.5-9b-v1"
OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
EXAMPLE_PATH = Path(__file__).resolve().parents[4] / "dataset" / "v1" / "heldout" / "owner_dialogue.jsonl"


# Format data
def format_data() -> list:
    try:
        dataset = []
        with EXAMPLE_PATH.open(encoding="utf-8") as f:
            for line in f:
                raw_row = json.loads(line)
                row = {
                    "example_id": raw_row["example_id"],
                    "case_id": raw_row["case_id"],
                    "case_family_id": raw_row["case_family_id"],
                    "scenario": raw_row["scenario"],
                    "review_status": raw_row["review_status"],
                    "prompt": raw_row["prompt"],
                    "expected": raw_row["completion"]
                }
                dataset.append(row)
        return dataset
    except FileNotFoundError:
        print("can't find the expected file")
        exit(1)

def call_ollama(msg: list[dict]) -> str:
    response = ollama.chat(
        model=MODEL_NAME,
        messages=msg,
        stream=False,
    )
    return response["message"]["content"]

# run weave
weave.init("zackzengg-unsw/qwen3-5-9b-v1")

dataset = weave.Dataset(
    name="heldout-v1",
    rows=weave.Table(format_data())
)

@weave.op()
def predict(prompt: list[dict]) -> str:
    return call_ollama(prompt)

@weave.op()
def exact_match(expected: list[dict], output: str) -> dict:
    ref = expected[0]["content"]
    return { "correct": expected.strip() == output.strip() }

evaluation = weave.Evaluation(
    dataset=dataset,
    scorers=[exact_match],
)

results = asyncio.run(evaluation.evaluate(predict))

