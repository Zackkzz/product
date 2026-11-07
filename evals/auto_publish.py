"""Bridge to the existing Weave uv environment, keeping backend dependencies small."""
import json
import os
from pathlib import Path
import subprocess

from evals.runner import DEFAULT_MIN_PASS_RATE, ROOT
from evals.weave_export import validate_project

DEFAULT_PROJECT = 'zackzengg-unsw/vetsim-prompt-evals'


def automatic_publish(candidate_path, baseline_path=None, project=None,
                      min_pass_rate=DEFAULT_MIN_PASS_RATE, max_drop=0.0):
    """Always retain local results; return a separate, sanitized upload outcome."""
    project = project or os.environ.get('WEAVE_PROJECT') or DEFAULT_PROJECT
    validate_project(project)
    receipt = Path(str(candidate_path) + ('.comparison.weave.json' if baseline_path else '.upload.weave.json'))
    command = ['uv', 'run', '--project', str(ROOT / 'tests/weave'), '--locked',
               'python', '-m', 'evals', 'sync', '--candidate', str(Path(candidate_path).resolve()),
               '--project', project, '--receipt', str(receipt.resolve()),
               '--min-pass-rate', str(min_pass_rate), '--max-drop', str(max_drop)]
    if baseline_path:
        command.extend(['--baseline', str(Path(baseline_path).resolve())])
    try:
        # Do not echo SDK logs or provider exception bodies; they may contain secrets.
        process = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=180)
        if process.returncode != 0:
            raise RuntimeError('Weave subprocess failed')
        result = json.loads(receipt.read_text())
        if not result.get('uploaded') or result.get('project') != project:
            raise RuntimeError('No confirmed upload receipt')
        return result
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired):
        result = {'uploaded': False, 'project': project,
                  'error': 'Weave upload could not be confirmed. Check W&B login, project access, '
                           'network and the tests/weave uv environment. Local evaluation results are saved.'}
        # A failed attempt must not leave a stale success receipt.
        receipt.parent.mkdir(parents=True, exist_ok=True)
        receipt.write_text(json.dumps(result, indent=2)+'\n')
        return result
