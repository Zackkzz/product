"""Validate the browser contract before processing or spending model credits."""

QUESTION_LIMIT = 1000
DECISION_LIMIT = 1500
DEBRIEF_FIELDS = ("revision", "note", "finalDiagnosis", "management")
DEBRIEF_LIMIT = 64 * 1024
REQUEST_LIMIT = 8 * 1024


class RequestError(Exception):
    def __init__(self, status, message, code):
        super().__init__(message)
        self.status = status
        self.code = code


def text_field(value, label, limit, *, required=False):
    if not isinstance(value, str):
        raise RequestError(400, f"{label} must be text.", "invalid_field")
    if len(value) > limit:
        raise RequestError(400, f"{label} can have up to {limit} characters.", "field_too_long")
    if required and not value.strip():
        raise RequestError(400, f"{label} is required.", "required_field")
    return value


def student_work(payload):
    work = {field: text_field(payload.get(field, ""), field, DECISION_LIMIT) for field in DEBRIEF_FIELDS}
    differentials = payload.get("differentials", [])
    if not isinstance(differentials, list) or len(differentials) > 3 or any(not isinstance(item, dict) for item in differentials):
        raise RequestError(400, "Submit up to three differential diagnoses.", "invalid_differentials")
    work["differentials"] = [
        {field: text_field(item.get(field, ""), f"Differential {field}", DECISION_LIMIT)
         for field in ("diagnosis", "evidence")}
        for item in differentials
    ]
    return work
