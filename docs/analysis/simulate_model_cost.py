"""Deterministic scenario arithmetic. No inference or billing requests are made.

Usage: python3 docs/analysis/simulate_model_cost.py [replacement-config.json]
Uses user-supplied course activity rates. Substitute an account quote for actual billing.
"""
import json
import sys
from decimal import Decimal
from pathlib import Path


def simulate(config):
    D = lambda value: Decimal(str(value))
    prices = config['prices_per_million_tokens']
    result = {'currency': config['currency'], 'status': config['status'], 'cost_scope': config['cost_scope'], 'scenarios': {}}
    for label, single in [('current_mix', None), ('all_gpt_oss', 'gpt-oss-120b'), ('all_gemma', 'gemma-4-31B-it')]:
        tasks = {}
        for task in config['tasks']:
            rate = prices[single or task['current_model']]
            tasks[task['task']] = D(task['calls']) * (
                D(task['input_tokens_per_call']) * D(rate['input']) +
                D(task['billed_output_tokens_per_call']) * D(rate['output'])
            ) / D(1000000)
        api = sum(tasks.values(), D(0))
        # Scope intentionally excludes all local voice and compute costs.
        result['scenarios'][label] = {
            'api_by_task': {k: str(v) for k, v in tasks.items()},
            'api_per_consultation': str(api),
            'total_per_consultation': str(api),
            'total_by_volume': {str(n): str(api * D(n)) for n in config['consultation_volumes']},
            'api_retry_sensitivity_per_consultation': {str(m): str(api * D(m)) for m in config['retry_multipliers']},
        }
    current = D(result['scenarios']['current_mix']['total_per_consultation'])
    for label in ('all_gpt_oss', 'all_gemma'):
        baseline = D(result['scenarios'][label]['total_per_consultation'])
        result['scenarios'][label]['current_minus_baseline_per_consultation'] = str(current - baseline)
        result['scenarios'][label]['current_minus_baseline_percent'] = str((current / baseline - 1) * 100)
    return result


if __name__ == '__main__':
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name('model-cost-scenario.json')
    print(json.dumps(simulate(json.loads(path.read_text())), indent=2))
