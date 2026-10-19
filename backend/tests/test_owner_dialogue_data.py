"""Data integrity checks for the Colab owner-dialogue demonstration."""

import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "examples/colab/owner_dialogue_demo.jsonl"
NOTEBOOK_PATH = ROOT / "examples/colab/veterinary_owner_lora.ipynb"


def read_records():
    return [json.loads(line) for line in DATA_PATH.read_text().splitlines() if line.strip()]


def test_demo_records_have_trainer_prompt_completion_shape():
    records = read_records()
    assert records

    for record in records:
        assert record["case_id"]
        assert record["review_status"] == "fictional_unreviewed_demo"
        assert len(record["prompt"]) >= 2
        assert record["prompt"][0]["role"] == "system"
        assert record["prompt"][-1]["role"] == "user"
        assert len(record["completion"]) == 1
        assert record["completion"][0]["role"] == "assistant"
        for message in record["prompt"] + record["completion"]:
            assert message["content"].strip()


def test_standalone_jsonl_matches_notebook_records():
    notebook = json.loads(NOTEBOOK_PATH.read_text())
    source = "\n".join("".join(cell["source"]) for cell in notebook["cells"])
    match = re.search(r"records = json\.loads\(r'''\s*([\s\S]*?)\s*'''\)", source)

    assert match is not None, "Could not find the embedded training records"
    assert json.loads(match.group(1)) == read_records()
