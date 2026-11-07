"""Scoring revisions must not relabel generation inputs or change saved answers."""
import copy
import json
from pathlib import Path

import pytest

from evals.runner import DEFAULT_SUITE, digest, load_suite, rescore, run


def test_rescore_preserves_generation_and_uses_new_assertions():
    suite = load_suite(DEFAULT_SUITE)
    fixture = Path(__file__).resolve().parents[1] / 'fixtures/passing-responses.json'
    record = run(suite, 'current', responses=json.loads(fixture.read_text()))
    revised = copy.deepcopy(suite)
    revised['examples'][0]['assertions'].append({'id':'additional_check','type':'regex','value':'never-present-phrase'})
    updated = rescore(record, revised)
    assert not updated['rows'][0]['passed']
    assert updated['rescored_from'] == digest(record)
    assert updated['contexts'] == record['contexts']
    assert updated['context_hash'] == record['context_hash']
    assert updated['created_at'] == record['created_at']
    assert [r['output'] for r in updated['rows']] == [r['output'] for r in record['rows']]
    assert record['rows'][0]['passed']
    changed = copy.deepcopy(revised)
    changed['examples'][0]['question'] = 'A different question'
    with pytest.raises(ValueError, match='identical'):
        rescore(record, changed)


def test_cli_rescores_without_inference(tmp_path, monkeypatch):
    from evals.__main__ import main
    from evals.runner import write_record
    suite = load_suite(DEFAULT_SUITE)
    fixture = Path(__file__).resolve().parents[1] / 'fixtures/passing-responses.json'
    record = run(suite, 'current', responses=json.loads(fixture.read_text()))
    source, output = tmp_path / 'original.json', tmp_path / 'rescored.json'
    write_record(source, record)
    monkeypatch.setattr('backend.model_client.chat', lambda *a, **k: pytest.fail('No inference during rescoring'))
    assert main(['rescore', '--run', str(source), '--output', str(output)]) == 0
    assert json.loads(output.read_text())['rescored_from'] == digest(record)
    assert source.read_text() != output.read_text()
