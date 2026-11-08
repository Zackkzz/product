"""Load authoritative case memories; keep private clinical material server-side."""

import json
from pathlib import Path

from backend.owner_prompt import build_owner_memory

DEFAULT_CASE_ID = "canine-001"
KNOWLEDGE_PATH = Path(__file__).resolve().parents[1] / "knowledge"
PUBLIC_FIELDS = (
    "id", "name", "species", "breed", "ageYears", "sex", "presentingConcern",
    "openingStatement", "suggestedQuestions", "investigations",
)


def validate_record(record):
    strings = ("id", "name", "species", "breed", "sex", "presentingConcern", "openingStatement",
               "teachingPoint", "teachingCaveat", "diagnosis")
    if any(not isinstance(record[key], str) or not record[key].strip() for key in strings):
        raise ValueError("case text fields must be nonempty")
    if type(record["ageYears"]) not in (int, float) or not 0 <= record["ageYears"] <= 100:
        raise ValueError("ageYears must be between 0 and 100")
    for key in ("suggestedQuestions", "checklist"):
        items = record[key]
        if (not isinstance(items, list) or not items
                or any(not isinstance(item, str) or not item.strip() for item in items)
                or len(set(items)) != len(items)):
            raise ValueError(f"{key} must have unique nonempty labels")
    for key, fields in (("examination", ("label", "title", "description")),
                        ("investigations", ("id", "label"))):
        items = record[key]
        if (not isinstance(items, list) or not items
                or any(not isinstance(item[field], str) or not item[field].strip()
                       for item in items for field in fields)
                or len({item[fields[0]] for item in items}) != len(items)):
            raise ValueError(f"{key} must have unique entries with nonempty fields")
    ids = [item["id"] for item in record["investigations"]]
    results = record["results"]
    if set(results) != set(ids) or any(not isinstance(value, str) or not value.strip() for value in results.values()):
        raise ValueError("each investigation must have exactly one result")
    required = record.get("requiredInvestigationIds", ids)
    if not isinstance(required, list) or not required or any(item not in ids for item in required):
        raise ValueError("required investigation IDs must reference available investigations")
    record["requiredInvestigationIds"] = required


def load_cases():
    cases = {}
    for path in sorted(KNOWLEDGE_PATH.glob("*.md")):
        try:
            memory = path.read_text(encoding="utf-8")
            owner_memory, private = memory.split("## Private clinical record", 1)
            record = json.loads(private.split("```json\n", 1)[1].split("```", 1)[0])
            if record["id"] != path.stem or record["id"] in cases:
                raise ValueError("invalid or duplicate case ID")
            validate_record(record)
            cases[record["id"]] = {**record, "ownerMemory": build_owner_memory(owner_memory), "memory": memory}
        except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError) as error:
            raise ValueError(f"{path.name}: {error}") from error
    if DEFAULT_CASE_ID not in cases:
        raise ValueError(f"The case library needs {DEFAULT_CASE_ID}.md")
    return dict(sorted(cases.items(), key=lambda item: (item[0] != DEFAULT_CASE_ID, item[0])))


CASES = load_cases()


def public_case(case):
    return {key: case[key] for key in PUBLIC_FIELDS}
