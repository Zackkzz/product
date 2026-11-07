"""Verify export content and failure gates without contacting W&B or SCX.ai."""
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from evals.runner import DEFAULT_SUITE, load_suite, run
from evals.weave_export import publish_comparison


class FakeWeave:
    def __init__(self):
        self.initialized = False
        self.closed = False
        self.uploaded = []
        self.loggers = []

    def init(self, project):
        self.initialized = True
        return SimpleNamespace(finish=lambda: None)

    def finish(self):
        self.closed = True

    def Dataset(self, **kwargs):
        return kwargs

    def publish(self, obj, **kwargs):
        self.uploaded.append(obj)
        return SimpleNamespace(uri=lambda: 'weave:///test/ref')

    def EvaluationLogger(self, **kwargs):
        logger = FakeLogger(kwargs)
        self.loggers.append(logger)
        return logger


class FakeLogger:
    def __init__(self, config):
        self.config = config
        self.rows = []
        self.ui_url = 'https://wandb.ai/test/project/weave/evaluations/test'

    def log_prediction(self, **kwargs):
        row = {**kwargs, 'scores': {}, 'finished': False}
        self.rows.append(row)
        return SimpleNamespace(log_score=lambda name, score: row['scores'].update({name: score}),
                               finish=lambda: row.update(finished=True))

    def log_summary(self, summary):
        self.summary = summary


def records():
    suite = load_suite(DEFAULT_SUITE)
    fixtures = Path(__file__).resolve().parents[1] / 'fixtures'
    responses = json.loads((fixtures / 'passing-responses.json').read_text())
    return run(suite, 'basic', responses=responses), run(suite, 'current', responses=responses)


def test_export_versions_shared_dataset_and_both_prompt_runs_without_inference():
    baseline, candidate = records()
    sdk = FakeWeave()
    result = publish_comparison(baseline, candidate, 'team/project', sdk)
    assert result['uploaded'] and sdk.closed
    assert sdk.uploaded[0]['rows'] == baseline['suite']['examples']
    assert len(sdk.loggers) == 3
    assert sdk.loggers[0].config['dataset'] is sdk.loggers[1].config['dataset']
    assert sdk.loggers[0].config['model']['contexts'] == baseline['contexts']
    assert sdk.loggers[1].config['model']['contexts'] == candidate['contexts']
    assert sdk.loggers[0].config['eval_attributes']['mode'] == 'replay'
    for logger in sdk.loggers[:2]:
        assert len(logger.rows) == 10
        assert all(row['finished'] and row['scores']['all_assertions'] for row in logger.rows)
    assert sdk.loggers[1].summary['comparison_gate_passed']
    assert result['evaluations']['baseline']


def test_bad_baseline_is_rejected_before_initializing_weave():
    baseline, candidate = records()
    candidate['rows'].pop()
    sdk = FakeWeave()
    with pytest.raises(ValueError):
        publish_comparison(baseline, candidate, 'team/project', sdk)
    assert not sdk.initialized
    with pytest.raises(ValueError, match='ENTITY/PROJECT'):
        publish_comparison(baseline, baseline, 'invalid', sdk)


def test_failed_candidate_is_still_published_for_review():
    baseline, _ = records()
    fixtures = Path(__file__).resolve().parents[1] / 'fixtures'
    candidate = run(load_suite(DEFAULT_SUITE), 'current', responses=json.loads((fixtures / 'failing-responses.json').read_text()))
    sdk = FakeWeave()
    result = publish_comparison(baseline, candidate, 'team/project', sdk)
    assert result['uploaded'] and not result['comparison']['passed']
    assert sdk.loggers[1].summary['regression_count'] > 0
    assert not sdk.loggers[1].summary['comparison_gate_passed']


def test_saved_upload_receipts_prevent_duplicate_evaluations(tmp_path):
    from evals.weave_export import sync_files
    baseline, candidate = records()
    baseline_path, candidate_path = tmp_path / 'baseline.json', tmp_path / 'candidate.json'
    baseline_path.write_text(json.dumps(baseline))
    candidate_path.write_text(json.dumps(candidate))
    sdk = FakeWeave()
    sync_files(baseline_path, 'team/project', tmp_path / 'upload.json', weave_module=sdk)
    assert len(sdk.loggers) == 1
    sync_files(baseline_path, 'team/project', tmp_path / 'upload.json', weave_module=sdk)
    assert len(sdk.loggers) == 1
    result = sync_files(candidate_path, 'team/project', tmp_path / 'compare.json', baseline_path, weave_module=sdk)
    assert len(sdk.loggers) == 3
    assert result['comparison']['passed']
    assert json.loads(Path(str(candidate_path) + '.weave.json').read_text())['uploaded']
    again = sync_files(candidate_path, 'team/project', tmp_path / 'compare.json', baseline_path, weave_module=sdk)
    assert len(sdk.loggers) == 3
    assert again['paired_comparison'] == result['paired_comparison']


def test_paired_view_joins_reordered_answers_and_keeps_failed_candidate_visible():
    baseline, _ = records()
    suite = load_suite(DEFAULT_SUITE)
    fixture = Path(__file__).resolve().parents[1] / 'fixtures/failing-responses.json'
    candidate = run(suite, 'current', responses=json.loads(fixture.read_text()))
    candidate['rows'].reverse()
    sdk = FakeWeave()
    result = publish_comparison(baseline, candidate, 'team/project', sdk)
    paired = sdk.loggers[-1]
    old = {row['id']: row for row in baseline['rows']}
    new = {row['id']: row for row in candidate['rows']}
    assert result['paired_comparison']['rows'] == len(suite['examples'])
    assert not result['comparison']['passed']
    for row in paired.config['dataset']['rows']:
        assert row['baseline_response'] == old[row['id']]['output']
        assert row['candidate_response'] == new[row['id']]['output']
        assert row['baseline_passed'] == old[row['id']]['passed']
        assert row['candidate_passed'] == new[row['id']]['passed']
        assert row['outcome'] == ('both_pass' if new[row['id']]['passed'] else 'regression')
    assert paired.rows[0]['output']['candidate_response'] == new[paired.rows[0]['inputs']['id']]['output']


def test_paired_view_keeps_repeats_separate():
    suite = load_suite(DEFAULT_SUITE)
    fixture = Path(__file__).resolve().parents[1] / 'fixtures/passing-responses.json'
    responses = json.loads(fixture.read_text())
    baseline = run(suite, 'basic', repeats=2, responses=responses)
    candidate = run(suite, 'current', repeats=2, responses=responses)
    sdk = FakeWeave()
    result = publish_comparison(baseline, candidate, 'team/project', sdk)
    rows = sdk.loggers[-1].config['dataset']['rows']
    assert result['paired_comparison']['rows'] == 20
    assert len({(row['id'], row['repeat']) for row in rows}) == 20


def test_paired_view_retains_provider_errors_instead_of_dropping_rows():
    from backend.model_client import ModelError
    suite = load_suite(DEFAULT_SUITE)
    responses = json.loads((Path(__file__).resolve().parents[1] / 'fixtures/passing-responses.json').read_text())
    baseline = run(suite, 'basic', predict=lambda row, variant: responses[row['id']])
    def unavailable(row, variant):
        raise ModelError('Unavailable', code='http_503')
    candidate = run(suite, 'current', predict=unavailable)
    sdk = FakeWeave()
    publish_comparison(baseline, candidate, 'team/project', sdk)
    rows = sdk.loggers[-1].config['dataset']['rows']
    assert len(rows) == len(suite['examples'])
    assert all(row['candidate_error'] == 'http_503' and row['candidate_response'] == '' for row in rows)
    assert all(row['outcome'] == 'regression' for row in rows)
