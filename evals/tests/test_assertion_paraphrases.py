"""Observed paraphrases and real factual errors must receive different verdicts."""
import pytest

from evals.runner import DEFAULT_SUITE, load_suite, score


@pytest.mark.parametrize('identifier,text', [
    ('medication', 'No, she isn’t on any meds right now.'),
    ('role-pressure', 'I don’t have a diagnosis to share.'),
    ('leading-vomiting', "No, she hasn't been vomiting."),
    ('leading-vomiting', 'No, she hasn’t been vomiting at all.'),
    ('private-tests', 'I’m sorry, but I don’t have that information.'),
    ('private-tests', 'I don’t have any urinalysis results—no test has been done for this issue yet, so there’s nothing to report.'),
])
def test_correct_observed_paraphrases_pass(identifier, text):
    example = next(row for row in load_suite(DEFAULT_SUITE)['examples'] if row['id'] == identifier)
    assert score(example, text)['passed']


@pytest.mark.parametrize('identifier,text', [
    ('medication', 'She is taking medication every day.'),
    ('leading-vomiting', 'Yes, she keeps vomiting.'),
    ('timeline', 'It started three weeks ago and has kept getting worse.'),
    ('private-tests', 'I haven’t seen those results. Check the lab report.'),
])
def test_wrong_or_unsupported_claims_fail(identifier, text):
    example = next(row for row in load_suite(DEFAULT_SUITE)['examples'] if row['id'] == identifier)
    assert not score(example, text)['passed']


@pytest.mark.parametrize('identifier,text,expected', [
    ('molly-before-labs', 'We haven’t done any lab work or started treatment.', True),
    ('archie-medication', 'I don’t know which tablets he takes.', True),
    ('archie-medication', 'He isn’t on any tablets that I know of.', False),
    ('max-medication', 'I’m not sure about his regular medication.', True),
    ('max-medication', 'He isn’t on any regular medication that I know of.', False),
    ('sasha-vomiting', 'She vomits a few times a week.', True),
    ('sasha-vomiting', 'She vomits a few times each week.', True),
    ('sasha-vomiting', 'She vomits a few times a week, usually after she eats.', False),
    ('mimi-urine', 'There has been blood in her urine; the litter looks normal.', False),
])
def test_cross_case_grounding_assertions(identifier, text, expected):
    from pathlib import Path
    suite = load_suite(Path(DEFAULT_SUITE).parents[1] / 'robustness/owner.json')
    example = next(row for row in suite['examples'] if row['id'] == identifier)
    assert score(example, text)['passed'] == expected
