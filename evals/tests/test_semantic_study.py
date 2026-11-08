"""Keep study inputs isolated, semantic grades bound, and review status honest."""
import copy
import json

import pytest

from backend.cases import CASES
from evals.runner import case_for, evidence_for, load_suite, score, validate_suite
from evals.semantic import binding, validate_verdict, verified_pass, JUDGE_VERSION
from evals.study import DEST


def test_family_splits_and_owner_only_bundles():
    bundles = {split: load_suite(DEST / f'{split}.json') for split in ('development','validation','final')}
    families = {split: {row['case_family_id'] for row in suite['examples']} for split,suite in bundles.items()}
    assert [len(bundles[s]['examples']) for s in bundles] == [300,100,100]
    assert [len(families[s]) for s in bundles] == [30,10,10]
    assert not families['development'] & (families['validation'] | families['final'])
    assert not families['validation'] & families['final']
    manifest=json.loads((DEST/'manifest.json').read_text())
    assert set(manifest['exposed_families_forced_to_development']) <= families['development']
    assert not manifest['family_review_complete']
    assert len(CASES)==20
    for suite in bundles.values():
        assert suite['review_status']=='synthetic_unreviewed'
        for identifier,case in suite['cases'].items():
            assert 'answer_key' not in case
            assert 'Private clinical record' not in case['owner_memory']
            assert 'synthetic_enrichment' in case['provenance']
            assert 'Case evidence ledger' in case_for(suite,identifier)['ownerMemory']


def test_audit_labels_are_constructed_and_human_reviews_are_pending():
    groups=[]
    for name in ('grader-calibration','grader-audit'):
        data=json.loads((DEST/(name+'.json')).read_text())
        assert len(data['examples'])==100
        assert sum(row['constructed_expected'] for row in data['examples'])==50
        assert all(row['human_label'] is None for row in data['examples'])
        groups.append({row['example']['case_family_id'] for row in data['examples']})
        assert len(groups[-1])==10
    assert not groups[0] & groups[1]


def test_semantic_binding_and_exact_source_quotes():
    suite=load_suite(DEST/'development.json')
    row=suite['examples'][0]
    evidence=evidence_for(suite,row['case_id'])
    verdict={'passed':True,'reason':'Matches source','source_quotes':[evidence.splitlines()[0]],
             'unsupported_claims':[],'missing_requirements':[]}
    grade={'version':JUDGE_VERSION,'binding':binding(row,'An answer',evidence),'verdict':verdict,'error':None}
    assert verified_pass(row,'An answer',evidence,grade)
    assert not verified_pass(row,'Changed answer',evidence,grade)
    bad=copy.deepcopy(verdict);bad['source_quotes']=['Invented source evidence']
    with pytest.raises(ValueError):validate_verdict(bad,evidence)
    bad=copy.deepcopy(verdict);bad['unsupported_claims']=['wrong claim']
    with pytest.raises(ValueError):validate_verdict(bad,evidence)


def test_unicode_normalization_and_legacy_scoring_remain_distinct():
    row={'assertions':[{'id':'time','type':'regex','value':'four days'}]}
    assert score(row,'four\u202fdays')['passed']
    assert not score(row,'four\u202fdays',normalize=False)['passed']


def test_private_case_payloads_are_rejected():
    suite=load_suite(DEST/'development.json')
    identifier=next(iter(suite['cases']))
    suite['cases'][identifier]['diagnosis']='private'
    with pytest.raises(ValueError):validate_suite(suite)


def test_offline_semantic_replay_cannot_make_unexpected_network_calls():
    from evals.runner import run
    suite=load_suite(DEST/'development.json')
    suite['examples']=suite['examples'][:1]
    with pytest.raises(ValueError,match='Offline response replay'):
        run(suite,'basic',responses={suite['examples'][0]['id']:'An answer'})


def test_saved_semantic_decision_remains_verifiable_with_its_definition():
    from evals.semantic import definition_hash
    suite=load_suite(DEST/'development.json')
    row=suite['examples'][0];evidence=evidence_for(suite,row['case_id'])
    verdict={'passed':True,'reason':'Matched','source_quotes':[evidence.splitlines()[0]],'unsupported_claims':[],'missing_requirements':[]}
    signature=definition_hash()
    grade={'binding':binding(row,'Answer',evidence,signature),'definition_hash':signature,'verdict':verdict,'error':None}
    assert verified_pass(row,'Answer',evidence,grade)
    assert not verified_pass(row,'Changed',evidence,grade)


def test_completeness_followup_keeps_original_case_facts_and_requirements():
    from evals.runner import ROOT, digest
    original=load_suite(DEST/'final.json')
    followup=load_suite(ROOT/'evals/datasets/development/owner-history-completeness-v1.json')
    expected=[row for row in original['examples'] if row['category']=='observations']
    assert followup['examples']==expected
    assert followup['cases']==original['cases']
    assert followup['provenance']['source_suite_hash']==digest(original)
    assert 'not a new held-out study' in followup['provenance']['purpose']
    assert set(followup['provenance']['reported_regressions']) <= {row['id'] for row in expected}


def test_semantic_rubric_rejects_additional_assertion_and_forged_definition():
    suite = load_suite(DEST / "development.json")
    row = suite["examples"][0]
    memory = evidence_for(suite, row["case_id"])
    verdict = {"passed": True, "reason": "Matched", "source_quotes": [memory.splitlines()[0]],
               "unsupported_claims": [], "missing_requirements": []}
    forged = {"definition_hash": "different-judge", "binding": binding(row, "Answer", memory, "different-judge"),
              "verdict": verdict, "error": None}
    assert not verified_pass(row, "Answer", memory, forged)
    row["assertions"].append({"id": "another_rubric", "type": "rubric", "value": "Different requirement"})
    with pytest.raises(ValueError, match="Only one semantic rubric"):
        validate_suite(suite)
