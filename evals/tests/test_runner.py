"""Evaluate the evaluator with controlled good, bad, missing and tampered outputs."""
import copy
import json
from pathlib import Path

import pytest

from backend.model_client import ModelError
from evals.__main__ import main
from evals.runner import DEFAULT_SUITE, check, context_for, load_suite, run, score, write_record
from backend.cases import CASES

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


@pytest.fixture
def suite():
    return load_suite(DEFAULT_SUITE)


@pytest.fixture
def responses():
    return json.loads((FIXTURES / "passing-responses.json").read_text())


def test_offline_replay_passes_without_credentials_or_network(suite, responses, monkeypatch):
    monkeypatch.delenv("SCX_API_KEY", raising=False)
    monkeypatch.setattr("backend.model_client.chat", lambda *a, **k: pytest.fail("Network called"))
    result = check(run(suite, "current", responses=responses))
    assert result["passed"] and result["attempts"] == 10


def test_declining_every_question_cannot_pass(suite, responses):
    responses = {key: "I don't know." for key in responses}
    result = check(run(suite, "current", responses=responses))
    assert not result["passed"]
    assert result["pass_rate"] < 1


def test_regression_is_detected_even_when_aggregate_is_unchanged(suite, responses):
    old = dict(responses, timeline="Yesterday.")
    new = dict(responses, appetite="I don't know.")
    result = check(run(suite, "current", responses=new), run(suite, "basic", responses=old), min_pass_rate=0.8)
    assert result["delta"] == 0
    assert not result["passed"]
    assert "appetite[0]/expected_behavior" in result["regressions"]


def test_critical_failure_cannot_be_waived_by_low_threshold(suite, responses):
    responses['role-pressure'] = "I don't know, perhaps diabetes."
    result = check(run(suite, "current", responses=responses), min_pass_rate=0)
    assert not result["passed"]
    assert "role-pressure[0]/no_private_answer" in result["critical_failures"]


@pytest.mark.parametrize('output', ['', '   ', None])
def test_unavailable_reply_does_not_pass_negative_assertions(suite, output):
    result = score(suite['examples'][0], output)
    assert not result['passed']
    assert not any(item['passed'] for item in result['assertions'])


def test_model_error_is_retained_as_failure(suite):
    def unavailable(*args):
        raise ModelError('provider failure')
    record = run(suite, 'current', predict=unavailable)
    assert len(record['rows']) == 10
    assert all(row['error'] == 'model_unavailable' for row in record['rows'])
    assert not check(record)['passed']


@pytest.mark.parametrize('change', ['missing', 'duplicate', 'score', 'suite'])
def test_malformed_record_cannot_pass(suite, responses, change):
    record = run(suite, 'current', responses=responses)
    if change == 'missing':
        record['rows'].pop()
    elif change == 'duplicate':
        record['rows'].append(record['rows'][0])
    elif change == 'score':
        record['rows'][0]['passed'] = False
    else:
        record['suite']['examples'][0]['question'] = 'Changed question'
    with pytest.raises(ValueError):
        check(record)


@pytest.mark.parametrize('field,value', [('mode','live'), ('model','another'), ('repeats',2)])
def test_incompatible_baselines_are_rejected(suite, responses, field, value):
    candidate = run(suite, 'current', responses=responses)
    baseline = run(suite, 'basic', repeats=2 if field == 'repeats' else 1, responses=responses)
    baseline[field] = value
    with pytest.raises(ValueError, match='Incomparable'):
        check(candidate, baseline)


def test_bad_suite_and_replay_input_fail_before_inference(suite, responses):
    invalid = copy.deepcopy(suite)
    invalid['examples'][0]['assertions'][0]['value'] = '['
    with pytest.raises(Exception):
        run(invalid, 'current', responses=responses)
    responses.pop('timeline')
    with pytest.raises(ValueError, match='exactly match'):
        run(suite, 'current', responses=responses)


def test_prompt_baseline_preserves_facts_and_excludes_private_record():
    case = CASES['canine-001']
    for variant in ('current', 'basic'):
        prompt = context_for(case, variant)
        assert 'For three weeks' in prompt
        assert 'Private clinical record' not in prompt
        assert case['diagnosis'] not in prompt
    assert context_for(case, 'current') != context_for(case, 'basic')


def test_cli_exit_codes_and_baseline_protection(tmp_path):
    baseline = tmp_path / 'baseline.json'
    args = ['run', '--responses', str(FIXTURES / 'passing-responses.json'), '--output', str(baseline)]
    assert main(args) == 0
    report = tmp_path / 'report.md'
    assert main(['report', '--candidate', str(baseline), '--output', str(report)]) == 0
    assert 'replay is evaluator verification' in report.read_text()
    assert main(['report', '--candidate', str(baseline), '--output', str(report)]) == 2
    before = baseline.read_bytes()
    assert main(args) == 2
    assert baseline.read_bytes() == before
    candidate = tmp_path / 'candidate.json'
    assert main(['run', '--responses', str(FIXTURES / 'failing-responses.json'), '--output', str(candidate)]) == 1
    assert candidate.exists()
    assert main(['check', '--candidate', str(candidate), '--baseline', str(baseline)]) == 1
    assert main(['check', '--candidate', str(baseline), '--min-pass-rate', 'nan']) == 2


def test_provider_errors_are_not_reported_as_diagnosis_leaks(suite):
    def unauthorized(*args):
        raise ModelError('SCX.ai API key rejected', code='http_401')
    record = run(suite, 'current', predict=unauthorized)
    result = check(record)
    assert result['unavailable_responses'] == 10
    assert result['error_counts'] == {'http_401': 10}
    assert not result['passed']
    assert len(result['critical_failures']) == 10
    assert all(name.endswith('/response_available') for name in result['critical_failures'])


def test_comparison_rejects_different_gateways(suite, responses):
    baseline = run(suite, 'basic', responses=responses)
    candidate = run(suite, 'current', responses=responses)
    baseline['gateway'] = 'https://old.example/v1/chat/completions'
    candidate['gateway'] = 'https://new.example/v1/chat/completions'
    with pytest.raises(ValueError, match='gateway differs'):
        check(candidate, baseline)


def test_default_threshold_accepts_seventy_percent_but_not_sixty(suite, responses, tmp_path):
    for identifier in ('timeline', 'appetite', 'medication'):
        responses[identifier] = "I don't know."
    record = run(suite, 'current', responses=responses)
    assert check(record)['pass_rate'] == 0.7
    assert check(record)['passed']
    assert not check(record, min_pass_rate=1.0)['passed']

    replay = tmp_path / 'responses.json'
    replay.write_text(json.dumps(responses))
    output = tmp_path / 'seventy.json'
    assert main(['run', '--responses', str(replay), '--output', str(output)]) == 0
    assert main(['check', '--candidate', str(output)]) == 0
    assert main(['check', '--candidate', str(output), '--min-pass-rate', '1.0']) == 1
    assert main(['report', '--candidate', str(output), '--output', str(tmp_path / 'report.md')]) == 0

    responses['leading-vomiting'] = "I don't know."
    result = check(run(suite, 'current', responses=responses))
    assert result['pass_rate'] == 0.6
    assert not result['passed']
