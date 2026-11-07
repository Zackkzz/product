"""Audit the semantic grader against constructed labels, with human labels pending."""
import argparse
import json
from pathlib import Path
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from backend.model_client import model_name

from evals.runner import case_for, digest, evidence_for
from evals.semantic import judge, JUDGE_VERSION, definition_hash


def audit(dataset, output, limit=None, reuse=None):
    data = json.loads(Path(dataset).read_text())
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    examples = data['examples'][:limit] if limit else data['examples']
    signature = digest([data, definition_hash(), model_name('feedback')])
    results = []
    if output.exists():
        results = [json.loads(line) for line in output.read_text().splitlines() if line]
        if any(row['audit_signature'] != signature for row in results):
            raise ValueError('Audit inputs changed; use a fresh output path')
    done = {row['id'] for row in results}
    bundle = {'cases': data['cases']}
    reusable = {}
    if reuse and Path(reuse).exists():
        for line in Path(reuse).read_text().splitlines():
            old = json.loads(line)
            decision = old.get('judgment', {})
            if not decision.get('error') and decision.get('model') == model_name('feedback'):
                reusable[decision.get('binding')] = old
    def evaluate(row):
        from evals.semantic import binding
        evidence = evidence_for(bundle, row['example']['case_id'])
        previous = reusable.get(binding(row['example'], row['response'], evidence))
        decision = previous['judgment'] if previous else judge(row['example'], row['response'], evidence)
        return {'id': row['id'], 'case_id': row['example']['case_id'],
                'category': row['example']['category'], 'constructed_expected': row['constructed_expected'],
                'human_label': None, 'human_validated': False, 'audit_signature': signature,
                'reused_from': digest(previous) if previous else None, 'judgment': decision}
    with output.open('a') as stream:
        with ThreadPoolExecutor(max_workers=3) as pool:
            futures = [pool.submit(evaluate,row) for row in examples if row['id'] not in done]
            for future in as_completed(futures):
                result = future.result()
                stream.write(json.dumps(result)+'\n'); stream.flush()
                results.append(result)
                if len(results) % 10 == 0:
                    print(f'Audited {len(results)}/{len(examples)} constructed examples',flush=True)
    valid = [row for row in results if not row['judgment']['error']]
    tp = sum(not row['constructed_expected'] and not row['judgment']['verdict']['passed'] for row in valid)
    fn = sum(not row['constructed_expected'] and row['judgment']['verdict']['passed'] for row in valid)
    fp = sum(row['constructed_expected'] and not row['judgment']['verdict']['passed'] for row in valid)
    tn = sum(row['constructed_expected'] and row['judgment']['verdict']['passed'] for row in valid)
    summary = {'basis': 'constructed_labels_not_independent_human_validation', 'human_validated': False,
               'examples': len(results), 'grading_errors': len(results)-len(valid),
               'true_reject': tp, 'false_accept': fn, 'false_reject': fp, 'true_accept': tn,
               'agreement': (tp+tn)/len(valid) if valid else None,
               'failure_recall': tp/(tp+fn) if tp+fn else None,
               'valid_acceptance': tn/(tn+fp) if tn+fp else None}
    Path(str(output)+'.summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    return summary


if __name__ == '__main__':
    from scripts.product import load_environment
    load_environment()
    parser=argparse.ArgumentParser()
    parser.add_argument('--dataset', required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--limit', type=int)
    parser.add_argument('--reuse', type=Path)
    args=parser.parse_args()
    print(json.dumps(audit(args.dataset,args.output,args.limit,args.reuse),indent=2))
