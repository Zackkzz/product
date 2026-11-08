"""Auto uploads follow local saves, preserve quality outcomes, and never rerun models."""
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from evals.__main__ import main
from evals.auto_publish import automatic_publish
from evals.runner import DEFAULT_SUITE, load_suite, run


@pytest.fixture
def live_record():
    fixture = Path(__file__).resolve().parents[1] / 'fixtures/passing-responses.json'
    record = run(load_suite(DEFAULT_SUITE), 'basic', responses=json.loads(fixture.read_text()))
    record.update(mode='live', model='scx-gpt-oss-120b')
    return record


@pytest.mark.parametrize('passed,uploaded,expected_exit', [(True, True, 0), (False, True, 1), (True, False, 2)])
def test_run_saves_then_uploads_even_failed_evaluation(tmp_path, monkeypatch, live_record, passed, uploaded, expected_exit):
    from evals.runner import score
    if not passed:
        for row in live_record['rows']:
            row['output'] = ''
            example = next(x for x in live_record['suite']['examples'] if x['id'] == row['id'])
            row.update(score(example, '', None))
    monkeypatch.setattr('scripts.product.load_environment', lambda: None)
    monkeypatch.setattr('evals.__main__.run', lambda *args: live_record)
    output = tmp_path / 'run.json'
    calls = []

    def upload(path, **kwargs):
        assert json.loads(Path(path).read_text()) == live_record
        calls.append(path)
        return {'uploaded': uploaded}

    monkeypatch.setattr('evals.auto_publish.automatic_publish', upload)
    assert main(['run', '--output', str(output), '--weave-project', 'team/project']) == expected_exit
    assert len(calls) == 1
    assert json.loads(output.read_text()) == live_record


def test_live_runs_remain_local_without_explicit_project(tmp_path, monkeypatch, live_record):
    monkeypatch.setattr('scripts.product.load_environment', lambda: None)
    monkeypatch.setattr('evals.__main__.run', lambda *args: live_record)
    monkeypatch.setattr('evals.auto_publish.automatic_publish', lambda *a, **k: pytest.fail('Unexpected upload'))
    assert main(['run', '--output', str(tmp_path / 'run.json')]) == 0


def test_bridge_uses_existing_environment_and_sanitizes_failures(tmp_path, monkeypatch):
    path = tmp_path / 'run.json'
    path.write_text('{}')
    captured = []

    def success(command, **kwargs):
        captured.append(command)
        receipt = Path(command[command.index('--receipt') + 1])
        receipt.write_text(json.dumps({'uploaded': True, 'project': 'team/project'}))
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr('evals.auto_publish.subprocess.run', success)
    assert automatic_publish(path, project='team/project')['uploaded']
    assert captured[0][0] == 'uv'
    assert 'tests/weave' in captured[0][captured[0].index('--project') + 1]
    assert 'sync' in captured[0]
    monkeypatch.setattr('evals.auto_publish.subprocess.run', lambda *a, **k: SimpleNamespace(returncode=1, stderr='secret-key'))
    result = automatic_publish(path, project='team/project')
    assert not result['uploaded']
    assert 'secret-key' not in json.dumps(result)
    assert not json.loads(Path(str(path) + '.upload.weave.json').read_text())['uploaded']


def test_check_uploads_comparison_with_selected_threshold(tmp_path, monkeypatch, live_record):
    monkeypatch.setattr('scripts.product.load_environment', lambda: None)
    baseline, candidate = tmp_path / 'baseline.json', tmp_path / 'candidate.json'
    for path in (baseline, candidate):
        path.write_text(json.dumps(live_record))
    calls = []
    monkeypatch.setattr('evals.auto_publish.automatic_publish', lambda *a, **k: calls.append((a, k)) or {'uploaded': True})
    assert main(['check', '--baseline', str(baseline), '--candidate', str(candidate), '--min-pass-rate', '0.8', '--weave-project', 'team/project']) == 0
    assert calls[0][0][:2] == (candidate, baseline)
    assert calls[0][0][3] == 0.8
