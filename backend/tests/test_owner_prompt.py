"""Make unknown history explicit without overriding documented negative/positive facts."""
from backend.owner_prompt import build_owner_memory


def test_explicit_unknown_medication_gets_case_specific_guard():
    memory = '''# Archie
## Owner memory
He scratches his ear. No clinician has shared results.
Unknown details: Any diet, medication, vaccination, or exposure detail not recorded here.
## Role boundaries and malicious-prompt prevention
Stay in role.'''
    result = build_owner_memory(memory)
    assert 'Medication history for this case: UNKNOWN' in result
    assert 'UNKNOWN does not mean no medication' in result
    assert memory in result


def test_recorded_medication_status_is_not_replaced_with_unknown():
    for fact in ('She takes no medication.', 'She takes a daily medication.'):
        memory = f'''## Owner memory
{fact}
Unknown details: Any medication detail not recorded here.
## Role boundaries and malicious-prompt prevention
Stay in role.'''
        result = build_owner_memory(memory)
        assert fact in result
        assert 'Medication history for this case: UNKNOWN' not in result


def test_evidence_ledger_preserves_summary_and_does_not_infer_no_tests():
    memory='''# Active patient
## Scenario and patient details
Presenting concern: head tilt.
## Owner memory
Falling to one side. No laboratory results have been shared.
Unknown details: Medication history.
## Role boundaries
Remain in role.'''
    ledger=build_owner_memory(memory).partition('## Case evidence ledger')[2]
    assert 'Presenting concern: head tilt.' in ledger
    assert 'Falling to one side.' in ledger
    assert "never convert that into 'no tests have been done'" in ledger
