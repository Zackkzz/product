"""Verify no-resampling checkpoints, reviewer states and paired estimates offline."""
import copy
import csv
import json

import pytest

from evals.review import compare_reviewers
from evals.runner import load_suite, run
from evals.study import DEST
from evals.study_report import paired_results


def deterministic_suite():
    suite=load_suite(DEST/'development.json')
    suite['examples']=suite['examples'][:2]
    for example in suite['examples']:
        example['assertions']=[{'id':'contains_fact','type':'regex','value':'documented','critical':False}]
    return suite


def test_checkpoint_resume_preserves_failures_without_resampling():
    suite=deterministic_suite()
    original=run(suite,'basic',predict=lambda row,variant:'documented' if row==suite['examples'][0] else 'missing')
    calls=[]
    def predict(row,variant):
        calls.append(row['id']);return 'documented'
    resumed=run(suite,'basic',predict=predict,resume_rows=original['rows'][1:])
    assert calls==[suite['examples'][0]['id']]
    assert resumed['rows'][1]==original['rows'][1]
    assert not resumed['rows'][1]['passed']
    tampered=copy.deepcopy(original['rows']);tampered[0]['output']='missing'
    with pytest.raises(ValueError,match='Checkpoint score'):
        run(suite,'basic',predict=predict,resume_rows=tampered)


def test_frozen_execution_refuses_changed_inputs_before_inference(monkeypatch,tmp_path):
    import evals.study_run as study
    suite=deterministic_suite()
    path=tmp_path/'suite.json';path.write_text(json.dumps(suite))
    (tmp_path/'study.lock.json').write_text(json.dumps({'version':'original'}))
    monkeypatch.setattr(study,'DEST',tmp_path)
    monkeypatch.setattr(study,'protocol',lambda:{'version':'changed'})
    def unexpected(*args,**kwargs):raise AssertionError('Inference must not run')
    monkeypatch.setattr(study,'run',unexpected)
    with pytest.raises(ValueError,match='Frozen study'):
        study.execute(path,'basic',tmp_path/'result.json',frozen=True,no_weave=True)


def test_paired_report_retains_regressions_and_case_grouping():
    suite=deterministic_suite()
    old=run(suite,'basic',predict=lambda row,variant:'documented')
    new=run(suite,'current',predict=lambda row,variant:'documented' if row==suite['examples'][0] else 'missing')
    result=paired_results(old,new)
    assert result['paired_wins']==0 and result['paired_losses']==1
    assert result['case_families']==1
    assert result['delta']==-.5
    assert result['paired_delta_ci95_case_bootstrap']==[-.5,-.5]
    assert result['regressions'] and not result['passed']


def test_reviewer_blanks_and_disagreements_never_imply_validation(tmp_path):
    def write(name,values):
        path=tmp_path/name
        with path.open('w',newline='') as stream:
            writer=csv.DictWriter(stream,fieldnames=['id','human_pass']);writer.writeheader()
            writer.writerows({'id':str(i),'human_pass':value} for i,value in enumerate(values))
        return path
    a=write('a.csv',['',''])
    b=write('b.csv',['',''])
    assert compare_reviewers(a,b)['status']=='pending'
    write('a.csv',['pass','fail']);write('b.csv',['pass','pass'])
    result=compare_reviewers(a,b)
    assert result['status']=='needs_adjudication'
    assert result['agreement']==.5 and result['cohens_kappa']==0
    assert not result['human_validated']


def test_grader_audit_counts_false_acceptance_and_unavailable_grades(monkeypatch,tmp_path):
    import evals.study_audit as audit
    corpus=json.loads((DEST/'grader-calibration.json').read_text())
    corpus['examples']=corpus['examples'][:3]
    # Valid accepted, defective incorrectly accepted, then a judge outage.
    def judge(row,response,evidence):
        if row['id']==corpus['examples'][2]['example']['id']:
            return {'error':'http_503','verdict':None}
        return {'error':None,'verdict':{'passed':True}}
    monkeypatch.setattr(audit,'judge',judge)
    source=tmp_path/'audit.json';source.write_text(json.dumps(corpus))
    result=audit.audit(source,tmp_path/'result.jsonl')
    assert result['examples']==3 and result['grading_errors']==1
    assert result['false_accept']==1 and result['true_accept']==1
    assert result['agreement']==.5 and not result['human_validated']
