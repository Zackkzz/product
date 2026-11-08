"""Publish saved evaluations to Weave without rerunning inference."""

import json
from pathlib import Path
import re

from evals.runner import DEFAULT_MIN_PASS_RATE, check, digest


def validate_project(project):
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", project):
        raise ValueError("Use a Weave project in ENTITY/PROJECT format")


def log_run(weave, record, dataset, role, comparison=None, min_pass_rate=DEFAULT_MIN_PASS_RATE):
    """Log one immutable saved run, retaining original timings and trial identity."""
    metadata = {key: record[key] for key in (
        "mode", "variant", "model", "suite_hash", "context_hash", "runner_hash",
        "temperature", "max_tokens", "repeats", "created_at", "git_revision", "dirty_workspace",
    )}
    for key in ('rescored_from', 'generation_suite_hash', 'rescored_at', 'scorer_hash', 'scorer_version', 'semantic_judge', 'study_protocol_hash'):
        if key in record:
            metadata[key] = record[key]
    model = {"name": f"Owner{role.title()}{record['variant'].title()}", "provider_model": record['model'],
             "variant": record['variant'], "contexts": record['contexts']}
    logger = weave.EvaluationLogger(
        name=f"{role}-{record['variant']}-{digest(record)[:12]}", model=model, dataset=dataset,
        eval_attributes={**metadata, "gateway": record.get("gateway"), "comparison_role": role,
                         "imported_saved_responses": True, "suite_name": record["suite"].get("name"),
                         "review_status": record["suite"].get("review_status")},
    )
    examples = {example["id"]: example for example in record["suite"]["examples"]}
    for row in record["rows"]:
        prediction = logger.log_prediction(
            inputs=examples[row["id"]], example_id=row["id"],
            row_digest=digest(examples[row["id"]]), trial_index=row["repeat"],
            output={"text": row["output"], "error": row["error"], "original_latency_ms": row["latency_ms"],
                    "grading_latency_ms": row.get("grading_latency_ms", 0),
                    "generation_metadata": row.get("generation_metadata"),
                    **({'judgment': row['judgment']} if row.get('judgment') else {})},
        )
        prediction.log_score("all_assertions", row["passed"])
        for assertion in row["assertions"]:
            prediction.log_score(assertion["id"], assertion["passed"])
        prediction.finish()
    summary = check(record, min_pass_rate=min_pass_rate)
    extra = {"pass_rate": summary["pass_rate"], "attempts": summary["attempts"],
             "critical_failure_count": len(summary["critical_failures"]),
             "unavailable_responses": summary["unavailable_responses"],
             "grading_errors": summary.get("grading_errors", 0),
             "absolute_gate_passed": summary["passed"], "min_pass_rate": min_pass_rate}
    if comparison is not None and role == "candidate":
        extra.update({"baseline_pass_rate": comparison["baseline_pass_rate"],
                      "pass_rate_delta": comparison["delta"],
                      "regression_count": len(comparison["regressions"]),
                      "comparison_gate_passed": comparison["passed"]})
    logger.log_summary(extra)
    return logger.ui_url


def publish_comparison(baseline, candidate, project, weave_module=None):
    """Explicit export retained for compatibility and manual recovery."""
    return publish_records([("baseline", baseline), ("candidate", candidate)], project, weave_module=weave_module)


def log_paired_comparison(weave, baseline, candidate, comparison):
    """Join by scenario and repeat so responses remain together in one table row."""
    old = {(row['id'], row['repeat']): row for row in baseline['rows']}
    new = {(row['id'], row['repeat']): row for row in candidate['rows']}
    rows = []
    for example in candidate['suite']['examples']:
        for repeat in range(candidate['repeats']):
            a, b = old[example['id'], repeat], new[example['id'], repeat]
            row = {'id': example['id'], 'repeat': repeat, 'case_id': example['case_id'],
                   'category': example.get('category'), 'question': example['question'],
                   'history': example.get('history', []),
                   'outcome': ('both_pass' if a['passed'] else 'improvement') if b['passed'] else
                              ('regression' if a['passed'] else 'both_fail')}
            for role, item in [('baseline', a), ('candidate', b)]:
                verdict = (item.get('judgment') or {}).get('verdict') or {}
                row.update({f'{role}_response': item['output'], f'{role}_passed': item['passed'],
                            f'{role}_error': item['error'],
                            f'{role}_grading_error': (item.get('judgment') or {}).get('error'),
                            f'{role}_reason': verdict.get('reason'),
                            f'{role}_assertions': item['assertions']})
            rows.append(row)
    identity = digest([baseline, candidate])[:12]
    dataset = weave.Dataset(name=f'owner-side-by-side-{identity}', rows=rows)
    ref = weave.publish(dataset)
    logger = weave.EvaluationLogger(
        name=f'side-by-side-{candidate["suite"].get("name", "owner")}-{identity}',
        model={'name': 'SavedBaselineCandidatePair', 'provider_model': candidate['model'],
               'baseline_record_hash': digest(baseline), 'candidate_record_hash': digest(candidate)},
        dataset=dataset,
        eval_attributes={'view': 'paired_responses', 'suite_hash': candidate['suite_hash'],
                         'imported_saved_responses': True, 'inference_calls': 0,
                         'review_status': candidate['suite'].get('review_status')})
    for row in rows:
        prediction = logger.log_prediction(
            inputs={key: row[key] for key in ('id', 'repeat', 'case_id', 'question', 'history')},
            example_id=row['id'], trial_index=row['repeat'], row_digest=digest(row),
            output={key: value for key, value in row.items()
                    if key.startswith(('baseline_', 'candidate_')) or key == 'outcome'})
        prediction.log_score('baseline_passed', row['baseline_passed'])
        prediction.log_score('candidate_passed', row['candidate_passed'])
        prediction.finish()
    logger.log_summary(comparison)
    return {'evaluation_url': logger.ui_url, 'dataset_ref': ref.uri(), 'rows': len(rows)}


def publish_records(records, project, weave_module=None, cached=None,
                    min_pass_rate=DEFAULT_MIN_PASS_RATE, max_drop=0.0, paired_cached=None):
    """Upload missing runs and a comparison object; cached URLs prevent duplicates."""
    validate_project(project)
    for _, record in records:
        check(record, min_pass_rate=min_pass_rate)
    comparison = check(records[-1][1], records[0][1], min_pass_rate, max_drop) if len(records) == 2 else None
    if weave_module is None:
        import weave as weave_module
    weave = weave_module
    client = weave.init(project)
    try:
        first = records[0][1]
        dataset = weave.Dataset(name=f"owner-assertions-{first['suite_hash'][:12]}", rows=first["suite"]["examples"])
        dataset_ref = weave.publish(dataset)
        evaluations = {}
        for role, record in records:
            evaluations[role] = (cached or {}).get(role) or log_run(
                weave, record, dataset, role, comparison, min_pass_rate,
            )
        result = {"project": project, "dataset_ref": dataset_ref.uri(),
                  "evaluations": evaluations, "uploaded": True}
        if comparison is not None:
            paired = paired_cached or log_paired_comparison(weave, records[0][1], records[-1][1], comparison)
            ref = weave.publish(
                {"comparison": comparison, "evaluations": evaluations,
                 "paired_comparison": paired,
                 "suite_hash": first['suite_hash'], "mode": first['mode'],
                 "min_pass_rate": min_pass_rate, "max_drop": max_drop},
                name=f"owner-comparison-{digest([records, min_pass_rate, max_drop])[:12]}",
            )
            result.update(comparison_ref=ref.uri(), comparison=comparison, paired_comparison=paired)
        client.finish()
        return result
    finally:
        weave.finish()


def sync_files(candidate_path, project, receipt_path, baseline_path=None,
               min_pass_rate=DEFAULT_MIN_PASS_RATE, max_drop=0.0, weave_module=None):
    """Publish from disk and retain acknowledgments outside immutable run records."""
    paths = [("baseline", Path(baseline_path))] if baseline_path else []
    candidate_path = Path(candidate_path)
    candidate = json.loads(candidate_path.read_text())
    paths.append(("candidate" if baseline_path or candidate['variant'] != 'basic' else 'baseline', candidate_path))
    records = [(role, json.loads(path.read_text())) for role, path in paths]
    cached = {}
    comparison_hash = digest([records, min_pass_rate, max_drop]) if baseline_path else None
    paired_sidecar = Path(str(candidate_path) + '.paired.weave.json')
    paired_key = digest([records, min_pass_rate, max_drop, 'paired-view-v1'])
    paired_cached = None
    if baseline_path and paired_sidecar.exists():
        prior = json.loads(paired_sidecar.read_text())
        if prior.get('project') == project and prior.get('pair_hash') == paired_key:
            paired_cached = prior.get('paired_comparison')
    for (role, path), (_, record) in zip(paths, records):
        sidecar = Path(str(path) + '.weave.json')
        if sidecar.exists():
            prior = json.loads(sidecar.read_text())
            if (prior.get('project') == project and prior.get('record_hash') == digest(record)
                    and prior.get('role') == role and prior.get('min_pass_rate') == min_pass_rate
                    and prior.get('comparison_hash') == (comparison_hash if role == 'candidate' else None)
                    and prior.get('uploaded') and prior.get('evaluation_url')):
                cached[role] = prior['evaluation_url']
    if len(records) == 1 and len(cached) == 1:
        check(records[0][1], min_pass_rate=min_pass_rate)
        validate_project(project)
        result = {'uploaded': True, 'project': project, 'evaluations': cached, 'reused': True}
    else:
        result = publish_records(records, project, weave_module, cached, min_pass_rate, max_drop, paired_cached)
    if result.get('paired_comparison'):
        paired_sidecar.write_text(json.dumps({'project': project, 'pair_hash': paired_key,
                                            'paired_comparison': result['paired_comparison']}, indent=2)+'\n')
    for (role, path), (_, record) in zip(paths, records):
        sidecar = Path(str(path) + '.weave.json')
        sidecar.write_text(json.dumps({'uploaded': True, 'project': project,
                                       'record_hash': digest(record), 'role': role, 'min_pass_rate': min_pass_rate,
                                      'comparison_hash': comparison_hash if role == 'candidate' else None,
                                      'evaluation_url': result['evaluations'][role]}, indent=2)+'\n')
    receipt = Path(receipt_path)
    receipt.parent.mkdir(parents=True, exist_ok=True)
    receipt.write_text(json.dumps(result, indent=2)+'\n')
    return result
