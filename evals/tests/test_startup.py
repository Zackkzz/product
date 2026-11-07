"""Startup failures must explain configuration problems without exposing secrets."""
import json
import os
from pathlib import Path

import pytest

from evals.__main__ import main


@pytest.fixture(autouse=True)
def isolated_dotenv(tmp_path, monkeypatch):
    monkeypatch.setattr('scripts.product.ROOT', tmp_path)
    for key in ('LITELLM_API_KEY', 'LITELLM_BASE_URL', 'LITELLM_OWNER_MODEL', 'LITELLM_COVERAGE_MODEL', 'LITELLM_FEEDBACK_MODEL'):
        monkeypatch.delenv(key, raising=False)


def test_missing_key_reports_actionable_error_before_network(tmp_path, monkeypatch, capsys):
    monkeypatch.delenv('SCX_API_KEY', raising=False)
    for task in ('OWNER', 'COVERAGE', 'FEEDBACK'):
        monkeypatch.delenv(f'SCX_{task}_MODEL', raising=False)
    monkeypatch.setattr('backend.model_client.urlopen', lambda *a, **k: (_ for _ in ()).throw(AssertionError('Network called')))
    output = tmp_path / 'baseline.json'
    assert main(['run', '--variant', 'basic', '--output', str(output)]) == 2
    message = capsys.readouterr().err
    assert 'SCX_API_KEY' in message
    assert 'export' in message
    assert not output.exists()


def test_bad_model_override_reports_exact_variable_without_key(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv('SCX_API_KEY', 'secret-must-never-be-printed')
    monkeypatch.setenv('SCX_OWNER_MODEL', 'not-supported')
    assert main(['run', '--output', str(tmp_path / 'run.json')]) == 2
    message = capsys.readouterr().err
    assert 'SCX_OWNER_MODEL' in message
    assert 'secret-must-never-be-printed' not in message


def test_dotenv_loads_before_live_run_with_shell_precedence(tmp_path, monkeypatch):
    from evals.runner import run as actual_run
    fixtures = Path(__file__).resolve().parents[1] / 'fixtures/passing-responses.json'
    responses = json.loads(fixtures.read_text())
    monkeypatch.delenv('SCX_API_KEY', raising=False)
    monkeypatch.setenv('SCX_OWNER_MODEL', 'gpt-oss-120b')
    (tmp_path / '.env').write_text('SCX_API_KEY=file-key\nSCX_OWNER_MODEL=gemma-4-31B-it\n')
    (tmp_path / '.env.local').write_text('SCX_API_KEY=local-key\n')
    monkeypatch.delenv('SCX_API_KEY', raising=False)

    def fake_run(suite, variant, repeats, replay):
        assert os.environ['SCX_API_KEY'] == 'local-key'
        assert os.environ['SCX_OWNER_MODEL'] == 'gpt-oss-120b'
        return actual_run(suite, variant, repeats, responses=responses)

    monkeypatch.setattr('evals.__main__.run', fake_run)
    output = tmp_path / 'run.json'
    assert main(['run', '--output', str(output)]) == 0
    assert 'local-key' not in output.read_text()
