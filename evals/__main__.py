"""Run with python -m evals; exit codes: 0 pass, 1 assertion failure, 2 invalid input."""
import argparse
import json
from pathlib import Path
import sys

from backend.model_client import ModelError
from evals.runner import DEFAULT_MIN_PASS_RATE, DEFAULT_SUITE, check, load_suite, run, write_record, render_report, rescore


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    execute = commands.add_parser("run", help="Capture a baseline or candidate run")
    execute.add_argument("--suite", type=Path, default=DEFAULT_SUITE)
    execute.add_argument("--variant", choices=["basic", "current"], default="current")
    execute.add_argument("--repeats", type=int, default=1)
    execute.add_argument("--responses", type=Path, help="Replay JSON object keyed by example ID; no network")
    execute.add_argument("--output", type=Path, required=True)
    execute.add_argument("--no-weave", action="store_true", help="Keep this live run local")
    execute.add_argument("--weave-project", help="Explicitly upload to ENTITY/PROJECT")
    rescore_parser = commands.add_parser("rescore", help="Apply revised assertions to saved responses without inference")
    rescore_parser.add_argument("--run", type=Path, required=True)
    rescore_parser.add_argument("--suite", type=Path, default=DEFAULT_SUITE)
    rescore_parser.add_argument("--output", type=Path, required=True)
    rescore_parser.add_argument("--no-weave", action="store_true")
    rescore_parser.add_argument("--weave-project")
    for name in ("check", "report"):
        compare = commands.add_parser(name, help="Check assertions and optional baseline regressions")
        compare.add_argument("--candidate", type=Path, required=True)
        compare.add_argument("--baseline", type=Path)
        compare.add_argument("--min-pass-rate", type=float, default=DEFAULT_MIN_PASS_RATE)
        compare.add_argument("--max-drop", type=float, default=0.0)
        compare.add_argument("--no-weave", action="store_true", help="Keep this comparison local")
        compare.add_argument("--weave-project", help="Explicitly upload to ENTITY/PROJECT")
        if name == "report":
            compare.add_argument("--output", type=Path, required=True)
    publish = commands.add_parser("publish", help="Upload saved runs and their dataset to W&B Weave")
    publish.add_argument("--baseline", type=Path, required=True)
    publish.add_argument("--candidate", type=Path, required=True)
    publish.add_argument("--project", required=True, help="W&B ENTITY/PROJECT destination")
    sync = commands.add_parser("sync", help="Internal saved-run upload through the Weave environment")
    sync.add_argument("--candidate", type=Path, required=True)
    sync.add_argument("--baseline", type=Path)
    sync.add_argument("--project", required=True)
    sync.add_argument("--receipt", type=Path, required=True)
    sync.add_argument("--min-pass-rate", type=float, default=DEFAULT_MIN_PASS_RATE)
    sync.add_argument("--max-drop", type=float, default=0.0)
    args = parser.parse_args(argv)
    try:
        if args.command in {"publish", "sync"} or (args.command == "run" and args.responses is None):
            # Reuse app precedence and parsing; never source dotenv files as shell code.
            from scripts.product import load_environment
            load_environment()
        if args.command == "sync":
            from evals.weave_export import sync_files
            result = sync_files(args.candidate, args.project, args.receipt, args.baseline,
                                args.min_pass_rate, args.max_drop)
            print(json.dumps(result, indent=2))
            return 0
        if args.command == "publish":
            from evals.weave_export import publish_comparison
            result = publish_comparison(json.loads(args.baseline.read_text()),
                                        json.loads(args.candidate.read_text()), args.project)
            print(json.dumps(result, indent=2))
            # Upload success is separate from the candidate's quality gate.
            return 0
        if args.command in {"run", "rescore"}:
            if args.output.exists():
                raise ValueError("Output exists; choose a new path to preserve previous runs")
            suite = load_suite(args.suite)
            if args.command == "rescore":
                record = rescore(json.loads(args.run.read_text()), suite)
            else:
                responses = json.loads(args.responses.read_text()) if args.responses else None
                record = run(suite, args.variant, args.repeats, responses)
            write_record(args.output, record)
            result = check(record)
            if record['mode'] == 'live' and args.weave_project and not args.no_weave:
                from scripts.product import load_environment
                load_environment()
                from evals.auto_publish import automatic_publish
                result['weave'] = automatic_publish(args.output, project=args.weave_project)
        else:
            candidate = json.loads(args.candidate.read_text())
            result = check(candidate,
                           json.loads(args.baseline.read_text()) if args.baseline else None,
                           args.min_pass_rate, args.max_drop)
            if args.command == "report":
                args.output.parent.mkdir(parents=True, exist_ok=True)
                with args.output.open("x", encoding="utf-8") as stream:
                    stream.write(render_report(candidate, result))
            if candidate['mode'] == 'live' and args.weave_project and not args.no_weave:
                from scripts.product import load_environment
                load_environment()
                from evals.auto_publish import automatic_publish
                result['weave'] = automatic_publish(args.candidate, args.baseline, args.weave_project,
                                                    args.min_pass_rate, args.max_drop)
        print(json.dumps(result, indent=2))
        if result.get('weave', {}).get('uploaded') is False:
            return 2
        return 0 if result["passed"] else 1
    except ModelError as error:
        # ModelError messages are curated by model_client; never print raw HTTP errors.
        print(f"Evaluation configuration error: {error}", file=sys.stderr)
        print("Check .env, .env.local or exported shell settings. Shell values take precedence.", file=sys.stderr)
        return 2
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(f"Evaluation configuration error: {error}", file=sys.stderr)
        return 2
    except Exception as error:
        # Provider/library exception details must not expose credentials in CLI logs.
        print(f"Evaluation could not start ({type(error).__name__}); check configuration", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
