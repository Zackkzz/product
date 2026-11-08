import json

import pytest

from backend.coverage import analyze_coverage, student_sources
from backend.model_client import ModelError
from backend.server import debrief


def model_result(score):
    return {"indicators": [
        {**item, "met": False, "analysis": "No supporting response was provided.", "evidence": []}
        for item in score["indicators"]
    ]}


def test_model_assessment_uses_verified_quotes_and_updates_total(monkeypatch):
    payload = {"questions": ["Since which day has she been like this?"], "management": "Arrange follow-up."}
    score = debrief(payload)["score"]
    assert score["total"] == 0  # The rubric is unassessed until the LLM returns verified evidence.
    result = model_result(score)
    result["indicators"][0].update(met=True, analysis="The question establishes symptom onset.", evidence=[
        {"source": "questions[0]", "quote": payload["questions"][0]},
    ])

    def chat(messages, **kwargs):
        context = json.loads(messages[1]["content"])
        assert context["sources"]["management"] == "Arrange follow-up."
        assert kwargs["json_output"] is True
        return json.dumps(result)

    monkeypatch.setattr("backend.coverage.chat", chat)
    assessed, source = analyze_coverage(payload, score)
    assert source == "scx"
    assert assessed["total"] == 1
    assert assessed["indicators"][0]["evidence"][0]["quote"] == payload["questions"][0]


@pytest.mark.parametrize("invalid", ["invented_quote", "unknown_source", "missing_point", "duplicate_point", "no_evidence", "invalid_json"])
def test_invalid_model_evidence_returns_an_error(monkeypatch, invalid):
    payload = {"questions": ["When did this start?"]}
    score = debrief(payload)["score"]
    result = model_result(score)
    result["indicators"][0].update(met=True, evidence=[{"source": "questions[0]", "quote": "When did this start?"}])
    if invalid == "invented_quote":
        result["indicators"][0]["evidence"][0]["quote"] = "Three weeks ago"
    elif invalid == "unknown_source":
        result["indicators"][0]["evidence"][0]["source"] = "ownerReply"
    elif invalid == "missing_point":
        result["indicators"].pop()
    elif invalid == "duplicate_point":
        result["indicators"][-1] = result["indicators"][0]
    elif invalid == "no_evidence":
        result["indicators"][0]["evidence"] = []
    monkeypatch.setattr("backend.coverage.chat", lambda *a, **k: "bad JSON" if invalid == "invalid_json" else json.dumps(result))
    with pytest.raises(ModelError):
        analyze_coverage(payload, score)


def test_model_outage_returns_an_error(monkeypatch):
    def unavailable(*args, **kwargs):
        raise ModelError("Offline")

    monkeypatch.setattr("backend.coverage.chat", unavailable)
    score = debrief({})["score"]
    with pytest.raises(ModelError):
        analyze_coverage({}, score)


def test_sources_include_only_student_work_and_selected_tests():
    sources = student_sources({
        "questions": ["Any medications?"],
        "differentials": [{"diagnosis": "Diabetes", "evidence": "Weight loss"}],
        "revision": "Dehydration supports fluid loss.", "note": "Polyuria.",
        "finalDiagnosis": "Diabetes", "management": "Review results.",
        "selectedTests": ["glucose"], "openingStatement": "Owner-only evidence",
    })
    assert len(sources) == 8
    assert sources["selectedTests.glucose"] == "Blood glucose"
    assert "selectedTests.urinalysis" not in sources
    assert "openingStatement" not in sources


def test_non_molly_case_supplies_its_own_rubric_and_investigations(monkeypatch):
    from backend.cases import CASES
    case = CASES["VET-SYN-001"]
    score = debrief({}, case)["score"]
    def infer(messages, **kwargs):
        context = json.loads(messages[1]["content"])
        assert context["case_rubric"] == case["diagnosis"]
        assert context["sources"]["selectedTests.test-1"] == case["investigations"][0]["label"]
        assert not any("Diabetes" in label for label in context["points"])
        return json.dumps(model_result(score))
    monkeypatch.setattr("backend.coverage.chat", infer)
    assert analyze_coverage({"selectedTests": ["test-1"]}, score, case=case)[1] == "scx"


def test_unrelated_note_cannot_earn_history_or_diagnosis_credit(monkeypatch):
    payload = {"note": "hello", "selectedTests": ["glucose"]}
    score = debrief(payload)["score"]
    result = model_result(score)
    for point in result["indicators"]:
        point.update(met=True, evidence=[{"source": "note", "quote": "hello"}])
    monkeypatch.setattr("backend.coverage.chat", lambda *args, **kwargs: json.dumps(result))
    assert analyze_coverage(payload, score)[0]["total"] == 0
    assert analyze_coverage({**payload, "selectedTests": ["glucose", "urinalysis"]}, score)[0]["total"] == 1
