"""Publish constructed grader audits and the measured study summary to Weave."""
import argparse
import json
from pathlib import Path

from evals.weave_export import validate_project
from evals.runner import digest
from evals.study import DEST


def publish(directory, project):
    validate_project(project)
    import weave
    directory=Path(directory)
    weave.init(project)
    refs={}
    try:
        for name,source in [('calibration','grader-calibration'),('calibration-challenge','grader-calibration-challenge'),('grader-audit','grader-audit')]:
            path=directory/(name+'.jsonl')
            if not path.exists():continue
            records=[json.loads(line) for line in path.read_text().splitlines() if line]
            corpus=json.loads((DEST/(source+'.json')).read_text())
            by_id={item['id']:item for item in corpus['examples']}
            dataset=weave.Dataset(name='presentation-v2-'+source+'-'+digest(corpus)[:10], rows=[
                {'id':row['id'],'case_id':row['example']['case_id'],'question':row['example']['question'],
                 'response':row['response'],'constructed_expected':row['constructed_expected'],
                 'label_status':'constructed_not_independently_reviewed'} for row in corpus['examples']])
            weave.publish(dataset)
            logger=weave.EvaluationLogger(name='presentation-v2-'+source,
                model={'name':'CourseSemanticJudge','provider_model':records[0]['judgment']['model']},dataset=dataset,
                eval_attributes={'human_validated':False,'clinical_validation_complete':False,
                                 'basis':'constructed_labels','dataset_hash':digest(corpus)})
            for row in records:
                expected=by_id[row['id']]['constructed_expected']
                grade=row['judgment']
                prediction=logger.log_prediction(inputs={'id':row['id'],'case_id':row['case_id']},output=grade)
                prediction.log_score('grade_available',not grade['error'])
                prediction.log_score('constructed_check_succeeded',not grade['error'] and grade['verdict']['passed']==expected)
                prediction.finish()
            summary=json.loads(Path(str(path)+'.summary.json').read_text())
            logger.log_summary(summary)
            refs[name]=logger.ui_url
        summary_path=directory/'study-summary.json'
        summary=json.loads(summary_path.read_text()) if summary_path.exists() else {'status':'study_in_progress','human_validated':False}
        ref=weave.publish({'summary':summary,'audits':refs,'review_status':'synthetic_unreviewed',
                           'frozen_protocol':json.loads((DEST/'study.lock.json').read_text()),
                           'manifest':json.loads((DEST/'manifest.json').read_text())},name='presentation-v2-study-results')
        result={'project':project,'audit_urls':refs,'summary_ref':ref.uri(),'uploaded':True}
        (directory/'study-weave.json').write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps(result,indent=2))
        return result
    finally:weave.finish()


if __name__=='__main__':
    from scripts.product import load_environment
    load_environment()
    parser=argparse.ArgumentParser();parser.add_argument('--directory',required=True,type=Path)
    parser.add_argument('--project',required=True)
    args=parser.parse_args();publish(args.directory,args.project)
