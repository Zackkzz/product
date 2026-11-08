"""Compute paired case-family estimates and write measured presentation evidence."""
import argparse
import csv
import json
from pathlib import Path
import random
from collections import Counter

from evals.runner import check, digest, evidence_for
from evals.review import compare_reviewers
from evals.study import DEST


def paired_results(baseline,candidate):
    if baseline.get('study_protocol_hash') != candidate.get('study_protocol_hash'):
        raise ValueError('Paired study protocols differ')
    summary=check(candidate,baseline)
    examples={row['id']:row for row in candidate['suite']['examples']}
    old={(row['id'], row['repeat']): row for row in baseline['rows']}
    groups={}
    wins=losses=0
    for row in candidate['rows']:
        delta=int(row['passed'])-int(old[row['id'], row['repeat']]['passed'])
        groups.setdefault(examples[row['id']]['case_family_id'],[]).append(delta)
        wins += delta>0; losses += delta<0
    means=[sum(values)/len(values) for values in groups.values()]
    rng=random.Random(3110)
    estimates=sorted(sum(rng.choices(means,k=len(means)))/len(means) for _ in range(5000))
    def details(record):
        categories={}
        for row in record['rows']:
            category=examples[row['id']]['category']
            item=categories.setdefault(category,{'passed':0,'attempts':0})
            item['passed']+=int(row['passed']);item['attempts']+=1
        available=[row for row in record['rows'] if row['error'] is None and row['output'].strip()]
        graded=[row for row in available if row.get('judgment') and not row['judgment']['error']]
        return {'passed':sum(row['passed'] for row in record['rows']), 'attempts':len(record['rows']),
                'available_responses':len(available),'valid_judgments':len(graded),
                'pass_rate_among_validly_graded':sum(row['passed'] for row in graded)/len(graded) if graded else None,
                'generation_errors':dict(Counter(row['error'] or 'empty_response' for row in record['rows'] if row not in available)),
                'grading_errors':dict(Counter(row['judgment']['error'] for row in available if row.get('judgment',{}).get('error'))),
                'categories':categories}
    return {**summary,'baseline_details':details(baseline),'candidate_details':details(candidate),
            'case_families':len(means),'paired_wins':wins,'paired_losses':losses,
            'paired_delta_ci95_case_bootstrap':[estimates[124],estimates[4874]],
            'confidence_scope':'resampling these synthetic case families; does not include judge error or prove clinical validity'}


def render(directory):
    directory=Path(directory)
    baseline=json.loads((directory/'final-basic.json').read_text())
    candidate=json.loads((directory/'final-current.json').read_text())
    lock = json.loads((DEST / "study.lock.json").read_text())
    for record, expected in ((baseline, "basic"), (candidate, "current")):
        if (record.get("study_protocol") != lock or record.get("study_protocol_hash") != digest(lock)
                or record.get("suite_hash") != lock["suites"]["final.json"]
                or record.get("variant") != expected
                or record.get("repeats") != lock["samples_per_question_per_variant"]):
            raise ValueError("Final report requires the frozen final suite and matching variants")
    summary=paired_results(baseline,candidate)
    for name in ['calibration','calibration-challenge','grader-audit']:
        path=directory/(name+'.jsonl.summary.json')
        summary[name]=json.loads(path.read_text()) if path.exists() else {'status':'not_run'}
        rows_path=directory/(name+'.jsonl')
        if rows_path.exists():
            grades=[json.loads(line)['judgment'] for line in rows_path.read_text().splitlines() if line]
            expected=candidate['semantic_judge']
            if any(grade.get('model')!=expected['model'] or grade.get('definition_hash')!=expected['definition_hash'] for grade in grades):
                raise ValueError('Grader audit does not match the frozen final judge')
    summary['human_review']=compare_reviewers(DEST/'grader-audit-reviewer-a.csv',DEST/'grader-audit-reviewer-b.csv')
    summary['clinical_validation_complete']=False
    review_paths = [directory / f"final-responses-reviewer-{reviewer}.csv" for reviewer in ("a", "b")]
    source_path = directory / "final-review-source.json"
    review_source = {"baseline": digest(baseline), "candidate": digest(candidate)}
    if any(path.exists() for path in review_paths):
        if not source_path.exists() or json.loads(source_path.read_text()) != review_source:
            raise ValueError("Existing reviewer packets are from a different or unverified pair; use a fresh report directory")
    elif not source_path.exists():
        from evals.runner import write_record
        write_record(source_path, review_source)
    elif json.loads(source_path.read_text()) != review_source:
        raise ValueError("The report directory is already bound to a different pair")
    (directory/'study-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    old={(row['id'], row['repeat']): row for row in baseline['rows']}
    blinded=[];mapping=[]
    examples={row['id']:row for row in candidate['suite']['examples']}
    for variant,record in [('basic',baseline),('current',candidate)]:
        for row in record['rows']:
            example=examples[row['id']]
            identifier=digest(['presentation-review',review_source[{'basic':'baseline','current':'candidate'}[variant]],row['id'],row['repeat']])[:16]
            blinded.append({'id':identifier,'case_id':example['case_id'],'question':example['question'],
                            'required_behavior':example['assertions'][0]['value'],
                            'owner_record':evidence_for(record['suite'],example['case_id']),
                            'response':row['output'],'human_pass':'','reason':''})
            mapping.append({'id':identifier,'variant':variant,'scenario_id':row['id']})
    random.Random(3110).shuffle(blinded)
    for reviewer in ['a','b']:
        path=directory/f'final-responses-reviewer-{reviewer}.csv'
        if path.exists():
            # Never overwrite labels entered after the first report generation.
            continue
        with path.open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(blinded[0]));writer.writeheader();writer.writerows(blinded)
    (directory/'final-review-mapping.json').write_text(json.dumps(mapping,indent=2)+'\n')
    with (directory/'paired-evidence.csv').open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=['id','case_family','category','question','baseline','candidate','baseline_pass','candidate_pass','baseline_reason','candidate_reason'])
        writer.writeheader()
        for row in candidate['rows']:
            ex=next(x for x in candidate['suite']['examples'] if x['id']==row['id'])
            def reason(item):return (item.get('judgment',{}).get('verdict') or {}).get('reason',item['error'])
            writer.writerow({'id':row['id'],'case_family':ex['case_family_id'],'category':ex['category'],
                             'question':ex['question'],'baseline':old[row['id'], row['repeat']]['output'],'candidate':row['output'],
                             'baseline_pass':old[row['id'], row['repeat']]['passed'],'candidate_pass':row['passed'],
                             'baseline_reason':reason(old[row['id'], row['repeat']]),'candidate_reason':reason(row)})
    return summary


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--directory',type=Path,required=True)
    print(json.dumps(render(parser.parse_args().directory),indent=2))
