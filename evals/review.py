"""Validate independently supplied reviewer labels; blank labels stay pending."""
import csv
import json
from pathlib import Path


def read_labels(path):
    result = {}
    for row in csv.DictReader(Path(path).open()):
        if row['id'] in result:
            raise ValueError('Duplicate reviewer example ID')
        value = row['human_pass'].strip().lower()
        if value not in {'','true','false','pass','fail','1','0'}:
            raise ValueError('Human label must be pass/fail or blank')
        result[row['id']] = None if not value else value in {'true','pass','1'}
    return result


def compare_reviewers(a_path,b_path):
    a,b = read_labels(a_path),read_labels(b_path)
    if set(a)!=set(b):
        raise ValueError('Reviewer files contain different examples')
    paired = [key for key in a if a[key] is not None and b[key] is not None]
    disagreements = [key for key in paired if a[key]!=b[key]]
    if not paired:
        return {'status':'pending','independently_labeled_pairs':0,'total':len(a),'human_validated':False}
    observed = sum(a[key]==b[key] for key in paired)/len(paired)
    pa = sum(a[key] for key in paired)/len(paired)
    pb = sum(b[key] for key in paired)/len(paired)
    chance = pa*pb+(1-pa)*(1-pb)
    return {'status':'needs_adjudication' if disagreements else 'agreement_recorded',
            'total':len(a),'independently_labeled_pairs':len(paired),
            'agreement':observed, 'cohens_kappa': (observed-chance)/(1-chance) if chance<1 else None,
            'disagreements':disagreements,'human_validated':False,
            'note':'Reviewer identity, expertise, independence and adjudication require human verification.'}
