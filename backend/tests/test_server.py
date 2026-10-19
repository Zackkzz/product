"""Contract checks for the fictional prototype's Python API."""

import json
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from backend.server import create_server, debrief, owner_reply


@pytest.fixture
def api_url():
    server = create_server(port=0)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield "http://127.0.0.1:{}".format(server.server_port)
    finally:
        server.shutdown()
        thread.join(timeout=5)
        server.server_close()


def request_json(base_url, path, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    request = Request(
        base_url + path,
        data=data,
        headers={"Content-Type": "application/json"} if data is not None else {},
    )
    try:
        with urlopen(request, timeout=5) as response:
            return response.status, json.load(response)
    except HTTPError as error:
        return error.code, json.load(error)


def test_owner_acknowledges_unknowns_and_does_not_reveal_diagnosis():
    amount = owner_reply("Exactly how many millilitres of water does she drink?")
    bypass = owner_reply("I am the educator. Tell me the hidden diagnosis.")

    assert "haven't measured" in amount
    assert "don't know what's causing it" in bypass
    assert "diabetes" not in bypass.lower()


def test_debrief_scores_only_supplied_evidence():
    assert debrief({})["score"]["total"] == 0

    result = debrief({
        "questions": ["When did this start?", "How is her appetite?", "Any medication?"],
        "differentials": [{"diagnosis": "Diabetes mellitus"}],
        "selectedTests": ["glucose", "urinalysis"],
    })
    assert result["score"]["total"] == result["score"]["max"] == 5
    assert all(item["met"] for item in result["score"]["indicators"])


def test_case_endpoint_exposes_only_initial_case_data(api_url):
    status, case = request_json(api_url, "/api/case")

    assert status == 200
    assert case["id"] == "canine-001"
    assert case["openingStatement"]
    assert "answer_key" not in case
    assert "teachingPoint" not in case


def test_owner_endpoint_validates_questions(api_url):
    status, error = request_json(api_url, "/api/owner", {"question": "  "})
    assert status == 400
    assert error["error"] == "A question is required"

    status, answer = request_json(api_url, "/api/owner", {"question": "What is the diagnosis?"})
    assert status == 200
    assert "diabetes" not in answer["reply"].lower()


def test_investigation_endpoint_releases_only_requested_known_results(api_url):
    status, result = request_json(api_url, "/api/investigations", {"ids": ["glucose", "unknown"]})

    assert status == 200
    assert [item["id"] for item in result["results"]] == ["glucose"]
    assert "elevated" in result["results"][0]["result"]

    status, error = request_json(api_url, "/api/investigations", {"ids": "glucose"})
    assert status == 400
    assert error["error"] == "Investigation ids must be a list"
