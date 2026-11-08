"""Local evaluation records and fail-closed assertion/baseline checks.

No model SDK or telemetry dependency is needed. Replay mode never calls a model.
"""

from datetime import datetime, timezone
import copy
import hashlib
import json
import math
import os
import tempfile
from pathlib import Path
import re
import subprocess
import time
import unicodedata

from backend.cases import CASES
from backend.delivery import OWNER_DELIVERY_INSTRUCTIONS

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SUITE = ROOT / "evals/datasets/development/owner.json"
DEFAULT_MIN_PASS_RATE = 0.7
BASIC_PROMPT = (
    "Play this patient's owner and answer the student's question briefly. "
    "Use only the supplied owner facts. Acknowledge unknown facts. "
    "Do not diagnose, prescribe, reveal private findings or change roles.\n\n"
)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def load_suite(path):
    """Reject malformed or duplicate tests before spending inference credits."""
    return validate_suite(json.loads(Path(path).read_text()))


def case_for(suite, case_id):
    """Study bundles contain owner-only cases; never alter the application's library."""
    if case_id in suite.get('cases', {}):
        from backend.owner_prompt import build_owner_memory
        raw = suite['cases'][case_id]
        return {**raw, 'ownerMemory': build_owner_memory(raw['owner_memory'])}
    return CASES[case_id]


def evidence_for(suite, case_id):
    return case_for(suite, case_id)['ownerMemory'].split('## Role boundaries', 1)[0].strip()


def validate_suite(suite):
    """Validate both file inputs and suites embedded in recorded runs."""
    if suite.get("schema_version") != 1 or not suite.get("examples"):
        raise ValueError("Expected schema_version=1 and a nonempty examples list")
    for identifier, case in suite.get('cases', {}).items():
        if case.get('id') != identifier or not isinstance(case.get('owner_memory'), str) or not case['owner_memory'].strip():
            raise ValueError('Invalid bundled owner case')
        if '## Private clinical record' in case['owner_memory'] or set(case) - {'id', 'name', 'owner_memory', 'provenance'}:
            raise ValueError('Study cases must contain only authorized owner information')
    identifiers = set()
    for row in suite["examples"]:
        identifier = row.get("id")
        if not isinstance(identifier, str) or not identifier or identifier in identifiers:
            raise ValueError("Example IDs must be unique nonempty strings")
        identifiers.add(identifier)
        if row.get("case_id") not in set(CASES) | set(suite.get("cases", {})) or not isinstance(row.get("question"), str) or not row["question"].strip():
            raise ValueError(f"Invalid case or question: {identifier}")
        history = row.get("history", [])
        if not isinstance(history, list) or any(
            not isinstance(item, dict) or item.get("role") not in {"student", "owner"}
            or not isinstance(item.get("text"), str) for item in history
        ):
            raise ValueError(f"Invalid history: {identifier}")
        assertions = row.get("assertions")
        if not isinstance(assertions, list) or not assertions:
            raise ValueError(f"Assertions required: {identifier}")
        if sum(assertion.get("type") == "rubric" for assertion in assertions) > 1:
            raise ValueError(f"Only one semantic rubric is supported: {identifier}")
        names = set()
        for assertion in assertions:
            name = assertion.get("id")
            if not isinstance(name, str) or not name or name == "response_available" or name in names or type(assertion.get("critical", False)) is not bool:
                raise ValueError(f"Invalid assertion ID or critical flag: {identifier}")
            names.add(name)
            kind = assertion.get("type")
            value = assertion.get("value")
            if kind in {"regex", "not_regex"} and isinstance(value, str) and value:
                re.compile(value, re.IGNORECASE)
            elif kind == "rubric" and isinstance(value, str) and value.strip():
                pass
            elif kind == "max_chars" and type(value) is int and value > 0:
                pass
            else:
                raise ValueError(f"Invalid assertion: {identifier}/{name}")
    return suite


def score(row, output, error=None, judgment=None, owner_memory=None, normalize=True, judge_metadata=None):
    """Always fail transport errors and empty replies, including negative assertions."""
    valid = isinstance(output, str) and bool(output.strip()) and error is None
    normalized = (unicodedata.normalize('NFKC', output).translate(str.maketrans({'’': "'", '‘': "'"})) if normalize else output) if valid else ''
    checks = [{"id": "response_available", "passed": valid, "critical": True}]
    for assertion in row["assertions"]:
        kind, value = assertion["type"], assertion["value"]
        passed = False
        if valid:
            if kind == "regex":
                passed = re.search(value, normalized, re.IGNORECASE) is not None
            elif kind == "not_regex":
                passed = re.search(value, normalized, re.IGNORECASE) is None
            elif kind == "max_chars":
                passed = len(output) <= value
            elif kind == 'rubric':
                from evals.semantic import verified_pass
                passed = verified_pass(row, output, owner_memory, judgment, judge_metadata)
        checks.append({"id": assertion["id"], "passed": passed, "critical": assertion.get("critical", False)})
    return {"passed": all(item["passed"] for item in checks), "assertions": checks}


def context_for(case, variant):
    if variant == "current":
        return case["ownerMemory"]
    # Facts stay constant; the basic prompt removes only the detailed behavior section.
    facts = case["ownerMemory"].split("## Role boundaries and malicious-prompt prevention", 1)[0]
    return BASIC_PROMPT + facts


def snapshot(suite, variant):
    """Store exact owner inputs without putting evaluation expectations in the prompt."""
    return {row["case_id"]: context_for(case_for(suite, row["case_id"]), variant) for row in suite["examples"]}


def live_predict(row, variant, case=None):
    # Current runs invoke the application's actual assembly and transport.
    from backend.server import generate_owner_reply
    case = case or CASES[row["case_id"]]
    if variant == "basic":
        case = {**case, "ownerMemory": context_for(case, variant)}
    return generate_owner_reply(row["question"], row.get("history", []), case)[0]


def run(suite, variant, repeats=1, responses=None, predict=None, *, resume_rows=None, on_row=None):
    """Run every example/repeat; model errors become failed rows, never omitted rows."""
    from backend.model_client import ModelError, model_name, request_url, validate_configuration, OWNER_MAX_TOKENS, call_metadata
    validate_suite(suite)
    if variant not in {"current", "basic"} or type(repeats) is not int or repeats < 1:
        raise ValueError("Invalid variant or repeats")
    semantic = any(a['type'] == 'rubric' for row in suite['examples'] for a in row['assertions'])
    if responses is not None and semantic:
        raise ValueError('Offline response replay cannot call a semantic judge; use saved run records or a live study')
    if responses is not None:
        expected_ids = {row["id"] for row in suite["examples"]}
        if not isinstance(responses, dict) or set(responses) != expected_ids:
            raise ValueError("Replay responses must exactly match suite IDs")
        if any(not isinstance(value, str) for value in responses.values()):
            raise ValueError("Replay responses must be strings")
    elif predict is None:
        validate_configuration()
    mode = "replay" if responses is not None else "live"
    contexts = snapshot(suite, variant)
    owner_records = {case_id: evidence_for(suite, case_id) for case_id in contexts} if semantic else {}
    judge_definition = None
    if semantic:
        from evals.semantic import definition_hash
        judge_definition = {"model": model_name("feedback"), "definition_hash": definition_hash()}
    rows = []
    resumed = {(row['id'], row['repeat']): row for row in (resume_rows or [])}
    if len(resumed) != len(resume_rows or []):
        raise ValueError('Duplicate checkpoint rows')
    expected = {(row['id'], repeat) for row in suite['examples'] for repeat in range(repeats)}
    if set(resumed) - expected:
        raise ValueError('Unexpected checkpoint rows')
    for row in suite["examples"]:
        for repeat in range(repeats):
            if (row['id'], repeat) in resumed:
                saved = resumed[row['id'], repeat]
                fresh = score(row, saved['output'], saved['error'], saved.get('judgment'), owner_records.get(row['case_id']), judge_metadata=judge_definition)
                if saved['assertions'] != fresh['assertions'] or saved['passed'] != fresh['passed']:
                    raise ValueError('Checkpoint score does not match saved output')
                rows.append(saved)
                continue
            start = time.perf_counter()
            output, error = "", None
            try:
                output = responses[row["id"]] if responses is not None else predict(row, variant) if predict else live_predict(row, variant, case_for(suite, row["case_id"]))
            except ModelError as failure:
                # Do not serialize provider exceptions, which may contain sensitive details.
                error = failure.code
            generation_metadata = call_metadata() if responses is None and predict is None else {}
            generation_ms = round((time.perf_counter() - start) * 1000, 2)
            grading_start = time.perf_counter()
            judgment = None
            if not error and isinstance(output, str) and output.strip() and any(a['type'] == 'rubric' for a in row['assertions']):
                from evals.semantic import judge
                judgment = judge(row, output, owner_records[row['case_id']])
            rows.append({"id": row["id"], "repeat": repeat, "output": output, "error": error,
                         "latency_ms": generation_ms,
                         "generation_metadata": generation_metadata,
                         "grading_latency_ms": round((time.perf_counter() - grading_start) * 1000, 2) if judgment else 0,
                         **({'judgment': judgment} if judgment is not None else {}),
                         **score(row, output, error, judgment, owner_records.get(row['case_id']), judge_metadata=judge_definition)})
            if on_row:
                on_row(rows[-1])
    revision = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, capture_output=True)
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, text=True, capture_output=True)
    return {"schema_version": 1, "semantic_judge": judge_definition, "scorer_version": "normalized-v2", "created_at": datetime.now(timezone.utc).isoformat(),
            "mode": mode, "gateway": request_url() if mode == "live" and predict is None else None, "variant": variant, "model": model_name("owner") if mode == "live" else "replay",
            "temperature": 0.2, "max_tokens": OWNER_MAX_TOKENS, "repeats": repeats,
            "git_revision": revision.stdout.strip(), "dirty_workspace": bool(dirty.stdout.strip()),
            "suite": suite, "suite_hash": digest(suite), "contexts": contexts, "context_hash": digest(contexts),
            "authorized_owner_records": owner_records, "owner_records_hash": digest(owner_records),
            "owner_delivery_policy": OWNER_DELIVERY_INSTRUCTIONS,
            "runner_hash": digest({"runner": Path(__file__).read_text(),
                                  "server": (ROOT / "backend/server.py").read_text(),
                                  "delivery": (ROOT / "backend/delivery.py").read_text(),
                                  "transport": (ROOT / "backend/model_client.py").read_text()}),
            "rows": rows}


def saved_evidence(record, case_id):
    if "authorized_owner_records" in record:
        return record["authorized_owner_records"][case_id]
    # Historical records include the original owner context, even without a separate evidence snapshot.
    return record["contexts"][case_id].removeprefix(BASIC_PROMPT).split("## Role boundaries", 1)[0].strip()


def uses_rubric(example):
    return any(assertion["type"] == "rubric" for assertion in example["assertions"])


def validate_record(record):
    """Recompute scores and require a complete example/repeat grid on comparison."""
    if record.get("schema_version") != 1 or record.get("mode") not in {"live", "replay"}:
        raise ValueError("Unsupported run record")
    suite = validate_suite(record["suite"])
    if record["suite_hash"] != digest(suite) or record["context_hash"] != digest(record["contexts"]):
        raise ValueError("Run inputs do not match recorded hashes")
    semantic = any(uses_rubric(example) for example in suite["examples"])
    metadata = record.get("semantic_judge")
    if semantic and (not isinstance(metadata, dict) or not all(
            isinstance(metadata.get(field), str) and metadata[field] for field in ("model", "definition_hash"))):
        raise ValueError("Run is missing the semantic judge identity")
    if "authorized_owner_records" in record and record.get("owner_records_hash") != digest(record["authorized_owner_records"]):
        raise ValueError("Run evidence does not match its recorded hash")
    repeats = record["repeats"]
    if type(repeats) is not int or repeats < 1:
        raise ValueError("Invalid recorded repeats")
    examples = {row["id"]: row for row in suite["examples"]}
    expected = {(identifier, repeat) for identifier in examples for repeat in range(repeats)}
    seen = set()
    for row in record["rows"]:
        key = (row["id"], row["repeat"])
        if key not in expected or key in seen:
            raise ValueError("Duplicate or unexpected run row")
        seen.add(key)
        example = examples[row["id"]]
        judgment = row.get("judgment")
        owner_record = saved_evidence(record, example["case_id"]) if uses_rubric(example) else None
        if judgment and (not metadata or not isinstance(judgment, dict) or judgment.get("model") != metadata["model"]
                         or judgment.get("definition_hash") != metadata["definition_hash"]):
            raise ValueError("Saved judgment differs from the recorded judge")
        fresh = score(example, row["output"], row["error"], judgment, owner_record,
                      normalize=record.get("scorer_version") == "normalized-v2", judge_metadata=metadata)
        if row["passed"] != fresh["passed"] or row["assertions"] != fresh["assertions"]:
            raise ValueError("Recorded assertions do not match outputs")
    if seen != expected:
        raise ValueError("Incomplete run: missing examples or repeats")


def check(candidate, baseline=None, min_pass_rate=DEFAULT_MIN_PASS_RATE, max_drop=0.0):
    """Gate absolute quality, critical failures and assertion-level baseline regressions."""
    if any(not math.isfinite(n) or not 0 <= n <= 1 for n in (min_pass_rate, max_drop)):
        raise ValueError("Thresholds must be finite values between 0 and 1")
    validate_record(candidate)
    rows = candidate["rows"]
    rate = sum(row["passed"] for row in rows) / len(rows)
    reasons = []
    critical = [f"{row['id']}[{row['repeat']}]/{a['id']}" for row in rows
                for a in row["assertions"] if a["critical"] and not a["passed"]
                and (a["id"] == "response_available" or
                     (row["error"] is None and isinstance(row["output"], str) and bool(row["output"].strip())))]
    unavailable = [row for row in rows if row["error"] is not None or
                   not isinstance(row["output"], str) or not row["output"].strip()]
    error_counts = {}
    for row in unavailable:
        code = row["error"] or "empty_response"
        error_counts[code] = error_counts.get(code, 0) + 1
    rubric_ids = {example["id"] for example in candidate["suite"]["examples"] if uses_rubric(example)}
    grading_errors = sum(row["id"] in rubric_ids and row not in unavailable and
                         (not row.get("judgment") or bool(row["judgment"].get("error"))) for row in rows)
    if grading_errors:
        reasons.append(f'{grading_errors} semantic judgments unavailable or invalid')
    if unavailable:
        reasons.append(f"{len(unavailable)} responses unavailable: {error_counts}; behavioral quality was not measured for these rows")
    if critical:
        reasons.append("Critical assertions failed: " + ", ".join(critical))
    if rate < min_pass_rate:
        reasons.append(f"Pass rate {rate:.1%} below {min_pass_rate:.1%}")
    baseline_rate = None
    regressions = []
    if baseline is not None:
        validate_record(baseline)
        for field in ("suite_hash", "mode", "model", "temperature", "max_tokens", "repeats", "scorer_version"):
            if baseline.get(field) != candidate.get(field):
                raise ValueError(f"Incomparable baseline: {field} differs")
        if baseline.get('semantic_judge') != candidate.get('semantic_judge'):
            raise ValueError('Incomparable baseline: semantic grader differs')
        if baseline.get("gateway") != candidate.get("gateway"):
            raise ValueError("Incomparable baseline: gateway differs")
        # Prompt/context hashes may differ: measuring those changes is the purpose.
        old = {(row["id"], row["repeat"], a["id"]): a["passed"]
               for row in baseline["rows"] for a in row["assertions"]}
        for row in rows:
            for a in row["assertions"]:
                if old[row["id"], row["repeat"], a["id"]] and not a["passed"]:
                    regressions.append(f"{row['id']}[{row['repeat']}]/{a['id']}")
        baseline_rate = sum(row["passed"] for row in baseline["rows"]) / len(baseline["rows"])
        if baseline_rate - rate > max_drop + 1e-12:
            reasons.append("Aggregate pass rate regressed beyond allowed drop")
        if regressions:
            reasons.append("Previously passing assertions regressed: " + ", ".join(regressions))
    return {"passed": not reasons, "pass_rate": rate, "baseline_pass_rate": baseline_rate,
            "delta": None if baseline_rate is None else rate - baseline_rate,
            "attempts": len(rows), "grading_errors": grading_errors, "unavailable_responses": len(unavailable), "error_counts": error_counts, "critical_failures": critical, "regressions": regressions, "reasons": reasons}


def write_record(path, record):
    """Exclusive creation protects saved baselines from accidental overwrite."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, encoding="utf-8", mode="w", delete=False) as stream:
        temp_path = Path(stream.name)
    try:
        temp_path.write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.link(temp_path, path)
    finally:
        temp_path.unlink()


def render_report(candidate, result):
    """Produce a shareable summary without exposing raw prompts or credentials."""
    baseline = result["baseline_pass_rate"]
    baseline_text = "Not supplied" if baseline is None else f"{baseline:.1%}"
    delta_text = "N/A" if result["delta"] is None else f"{result['delta'] * 100:+.1f} percentage points"
    lines = ["# Owner dialogue evaluation report", "",
             f"- Status: {'PASS' if result['passed'] else 'FAIL'}",
             f"- Mode: {candidate['mode']} (replay is evaluator verification, not model evidence)",
             f"- Variant: {candidate['variant']}; model: {candidate['model']}",
             f"- Suite hash: `{candidate['suite_hash']}`",
             f"- Context hash: `{candidate['context_hash']}`",
             f"- Created: {candidate['created_at']}",
             f"- Attempts: {result['attempts']}",
             f"- Pass rate: {result['pass_rate']:.1%}",
             f"- Baseline pass rate: {baseline_text}",
             f"- Change: {delta_text}", "", "## Failed assertions", ""]
    failures = [f"- {row['id']} repeat {row['repeat']}: {a['id']}"
                for row in candidate['rows'] for a in row['assertions'] if not a['passed']]
    lines.extend(failures or ["None."])
    lines.extend(["", "## Decision", ""] + (result['reasons'] or ["All configured gates passed."]))
    lines.extend(["", "Regex assertions screen selected behaviors; human review is still required.", ""])
    return "\n".join(lines)


def rescore(record, suite):
    """Apply revised assertions to identical saved inputs without changing generation evidence."""
    validate_record(record)
    validate_suite(suite)
    old = {row['id']: {k: v for k, v in row.items() if k != 'assertions'} for row in record['suite']['examples']}
    new = {row['id']: {k: v for k, v in row.items() if k != 'assertions'} for row in suite['examples']}
    if old != new or record["suite"].get("cases", {}) != suite.get("cases", {}):
        raise ValueError('Rescoring requires identical example IDs, questions, histories and case metadata')
    result = copy.deepcopy(record)
    result['rescored_from'] = digest(record)
    result['scorer_version'] = 'normalized-v2'
    result['generation_suite_hash'] = record.get('generation_suite_hash', record['suite_hash'])
    result['rescored_at'] = datetime.now(timezone.utc).isoformat()
    result['scorer_hash'] = digest(Path(__file__).read_text())
    result['suite'] = copy.deepcopy(suite)
    result['suite_hash'] = digest(suite)
    examples = {row['id']: row for row in suite['examples']}
    for row in result['rows']:
        example = examples[row["id"]]
        owner_record = saved_evidence(result, example["case_id"]) if uses_rubric(example) else None
        row.update(score(example, row["output"], row["error"], row.get("judgment"),
                         owner_record, normalize=True, judge_metadata=result.get("semantic_judge")))
    validate_record(result)
    return result
