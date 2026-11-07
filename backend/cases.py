"""Load authoritative case memories; keep private clinical material server-side."""

import json
from pathlib import Path

from backend.owner_prompt import build_owner_memory

KNOWLEDGE_PATH = Path(__file__).resolve().parents[1] / "knowledge"
PUBLIC_FIELDS = (
    "id", "name", "species", "breed", "ageYears", "sex", "presentingConcern",
    "openingStatement", "suggestedQuestions", "investigations",
)


def load_cases():
    cases = {}
    for path in sorted(KNOWLEDGE_PATH.glob("*.md")):
        memory = path.read_text(encoding="utf-8")
        owner_memory, private = memory.split("## Private clinical record", 1)
        record = json.loads(private.split("```json\n", 1)[1].split("```", 1)[0])
        if record["id"] != path.stem or record["id"] in cases:
            raise ValueError(f"Invalid or duplicate case id in {path.name}")
        cases[record["id"]] = {**record, "ownerMemory": build_owner_memory(owner_memory), "memory": memory}
    if len(cases) != 20:
        raise ValueError("The case library must contain exactly 20 case memories")
    return dict(sorted(cases.items(), key=lambda item: (item[0] != "canine-001", item[0])))


CASES = load_cases()
DEFAULT_CASE_ID = "canine-001"


def public_case(case):
    return {key: case[key] for key in PUBLIC_FIELDS}
