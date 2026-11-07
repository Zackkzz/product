
import weave
import ollama
import json
import asyncio
from pathlib import Path
from sentence_transformers import CrossEncoder

MODEL_NAME="qwen3.5-9b-v1:latest"
OLLAMA_URL = "http://127.0.0.1:11434"
EXAMPLE_PATH = Path(__file__).resolve().parents[4] / "dataset" / "v1" / "heldout" / "owner_dialogue.jsonl"
LABELS = ['contradiction', 'entailment', 'neutral']

client = ollama.Client(host=OLLAMA_URL)
nli_model = CrossEncoder('cross-encoder/nli-deberta-v3-small')


# Format data
def format_data() -> list:
    try:
        cycle = 20
        count = 0
        dataset = []
        with EXAMPLE_PATH.open(encoding="utf-8") as f:
            for line in f:
                if count == cycle:
                    break
                if not line.strip():
                    continue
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
                count += 1
        return dataset
    except FileNotFoundError:
        print("can't find the expected file")
        exit(1)

def call_ollama(msg: list[dict]) -> str:
    response = client.chat(
        model=MODEL_NAME,
        messages=msg,
        stream=False,
    )
    print(f"response from model: {response["message"]["content"]}")
    return response["message"]["content"]

@weave.op()
def predict(prompt: list[dict]) -> str:
    return call_ollama(prompt)

@weave.op()
def exact_match(expected: list[dict], output: str) -> dict:
    ref = expected[0]["content"]
    return { "correct": ref.strip() == output.strip() }

@weave.op()
def result_comparison(expected: list[dict], output: str) -> dict:
    ref = expected[0]["content"]
    prob = nli_model.predict([(ref, output)], apply_softmax=True)[0]
    label = LABELS[int(prob.argmax())]
    return {
        "label": label,
        "entailment_score": float(prob[1]),
        "contradiction_score": float(prob[0]),
        "neutral_score": float(prob[2]),
        "is_entailment": label == "entailment",
        "expected": ref,
        "output": output
    }

def main():
    weave.init("zackzengg-unsw/qwen3-5-9b-v1")
    dataset = weave.Dataset(
        name="heldout-v1",
        rows=weave.Table(format_data())
    )
    evaluation = weave.Evaluation(
        dataset=dataset,
        scorers=[result_comparison],
    )
    results = asyncio.run(evaluation.evaluate(predict))
    print(results)

if __name__ == "__main__":
    main()