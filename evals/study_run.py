"""Checkpointed study execution, predeclared locks and automatic Weave publication."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path

from backend.model_client import model_name, request_url, OWNER_MAX_TOKENS
from evals.auto_publish import automatic_publish
from evals.runner import ROOT, digest, load_suite, run, snapshot, write_record, check
from evals.semantic import definition_hash
from evals.study import DEST

SOURCES = ['backend/owner_prompt.py','backend/model_client.py','backend/cases.py',
           'backend/server.py','evals/runner.py','evals/semantic.py','evals/study.py','evals/study_run.py','evals/study_audit.py','evals/study_report.py']


def protocol():
    return {'sources': {name: digest((ROOT/name).read_text()) for name in SOURCES},
            'suites': {name: digest(json.loads((DEST/name).read_text())) for name in
                       ['development.json','validation.json','final.json','grader-calibration.json','grader-calibration-challenge.json','grader-audit.json']},
            'generator_model': model_name('owner'), 'judge_model': model_name('feedback'),
            'gateway': request_url(), 'judge_definition': definition_hash(),
            'generation_temperature': 0.2, 'generation_max_tokens': OWNER_MAX_TOKENS,
            'judge_temperature': 0, 'judge_max_tokens': 1000,
            'samples_per_question_per_variant': 1, 'automatic_retries': 0, 'concurrent_scenarios': 3,
            'human_review_complete': False, 'clinical_validation_complete': False,
            'primary_metric': 'all_required_assertions_passed_per_attempt',
            'grader_audit_rule': 'Report confusion matrix and grading errors unchanged; no clinical or human-validation claim.',
            'comparison': 'paired by case family; all failures retained'}


def execute(suite_path, variant, output, frozen=False, no_weave=False):
    suite = load_suite(suite_path)
    current = protocol()
    if frozen:
        locked = json.loads((DEST/'study.lock.json').read_text())
        if locked != current:
            raise ValueError('Frozen study inputs or model settings changed; do not run final study')
    output = Path(output)
    if output.exists():
        raise ValueError('Completed run exists; do not resample it')
    output.parent.mkdir(parents=True, exist_ok=True)
    checkpoint = Path(str(output)+'.checkpoint.jsonl')
    metadata = {'signature': digest([suite, variant, current, snapshot(suite,variant)])}
    rows = []
    if checkpoint.exists():
        lines = checkpoint.read_text().splitlines()
        if json.loads(lines[0]) != metadata:
            raise ValueError('Checkpoint inputs changed; use a different output path')
        rows = [json.loads(line) for line in lines[1:] if line]
    else:
        checkpoint.write_text(json.dumps(metadata)+'\n')
    completed = {row['id'] for row in rows}
    pending = [row for row in suite['examples'] if row['id'] not in completed]
    def evaluate(example):
        subset = {**suite, 'examples': [example]}
        return run(subset, variant)['rows'][0]
    with checkpoint.open('a') as stream:
        with ThreadPoolExecutor(max_workers=3) as pool:
            futures = [pool.submit(evaluate, example) for example in pending]
            for future in as_completed(futures):
                row = future.result()
                stream.write(json.dumps(row)+'\n'); stream.flush()
                rows.append(row)
                if len(rows) % 10 == 0:
                    print(f'{variant}: completed {len(rows)}/{len(suite["examples"])} scenarios',flush=True)
    # Assemble and validate the full run from checkpoint rows, without inference.
    record = run(suite,variant,resume_rows=rows)
    record['study_protocol'] = current
    record['study_protocol_hash'] = digest(current)
    write_record(output,record)
    result = check(record)
    if not no_weave:
        result['weave'] = automatic_publish(output)
    print(json.dumps(result,indent=2),flush=True)
    return result


if __name__ == '__main__':
    from scripts.product import load_environment
    load_environment()
    parser = argparse.ArgumentParser()
    commands=parser.add_subparsers(dest='command',required=True)
    lock=commands.add_parser('lock')
    execute_parser=commands.add_parser('run')
    execute_parser.add_argument('--suite',required=True,type=Path)
    execute_parser.add_argument('--variant',required=True,choices=['basic','current'])
    execute_parser.add_argument('--output',required=True,type=Path)
    execute_parser.add_argument('--frozen',action='store_true')
    execute_parser.add_argument('--no-weave',action='store_true')
    args=parser.parse_args()
    if args.command=='lock':
        if (DEST/'study.lock.json').exists():
            raise ValueError('Study is already locked; preserve the original lock')
        frozen=protocol()
        # Keep reconstructable source inputs as well as hashes; this excludes .env.
        snapshot_path=ROOT/'artifacts/evaluations/presentation-final/frozen-sources.json'
        write_record(snapshot_path,{'protocol':frozen,'sources':{name:(ROOT/name).read_text() for name in SOURCES}})
        write_record(DEST/'study.lock.json',frozen)
        print('Study inputs and scoring protocol frozen.')
    else:
        execute(args.suite,args.variant,args.output,args.frozen,args.no_weave)
