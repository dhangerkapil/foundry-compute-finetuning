"""Command line entry point. Run ``python -m fsi_ft --help``."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from openai import OpenAIError

from .config import Settings


def _json(value):
    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json")
    if hasattr(value, "to_dict"):
        return value.to_dict()
    return value


def _save(value, output=None):
    text = json.dumps(_json(value), indent=2, ensure_ascii=False, default=str)
    if output:
        path = Path(output)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)


def parser():
    p = argparse.ArgumentParser(description="FSI fine-tuning workshop harness (Entra auth only)")
    p.add_argument("--env-file", default=".env")
    sub = p.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check-env", help="Read-only project, catalog and quota checks")
    check.add_argument("--model", default="gpt-oss-20b")
    check.add_argument("--output")
    deploy = sub.add_parser("deploy-base", help="Create a serverless deployment")
    deploy.add_argument("--name", required=True)
    deploy.add_argument("--model", default="gpt-oss-20b")
    deploy.add_argument("--model-version", required=True)
    deploy.add_argument("--model-format", default="OpenAI")
    deploy.add_argument("--sku", choices=["GlobalStandard", "DataZoneStandard", "Developer"], default="GlobalStandard")
    deploy.add_argument("--capacity", type=int, default=1)
    deploy.add_argument("--owner-task", default="manual")
    for technique in ("sft", "rft"):
        job = sub.add_parser(technique)
        actions = job.add_subparsers(dest="action", required=True)
        submit = actions.add_parser("submit", help="Validate and upload local data, then submit")
        submit.add_argument("--training-file", required=True)
        submit.add_argument("--validation-file")
        submit.add_argument("--model", default="gpt-oss-20b" if technique == "sft" else None, required=technique == "rft")
        submit.add_argument("--training-type", choices=["global", "datazone", "developer"],
                            help="Defaults to global for SFT and developer for RFT")
        submit.add_argument("--journal-dir", type=Path,
                            help="Receipt directory for this experiment; reuse it to resume, choose a new one for a new run")
        submit.add_argument("--hyperparameters", help="Path to a JSON object")
        submit.add_argument("--suffix")
        submit.add_argument("--owner-task", default="manual")
        submit.add_argument("--execute", action="store_true", help="Enable a billable training submission")
        submit.add_argument("--approve-billable", action="store_true", help="Explicit facilitator approval of billable work")
        if technique == "rft":
            submit.add_argument("--grader", required=True, help="Path to grader JSON")
        for action in ("status", "events", "checkpoints", "cancel", "results"):
            status = actions.add_parser(action)
            status.add_argument("job_id")
            if action == "status":
                status.add_argument("--wait", action="store_true")
                status.add_argument("--timeout", type=float, default=3600)
            if action == "results":
                status.add_argument("--output", required=True)
    evaluate = sub.add_parser("eval", help="Run the same fixed prompt over a frozen JSONL set")
    evaluate.add_argument("--deployment", required=True)
    evaluate.add_argument("--data", required=True)
    evaluate.add_argument("--prompt", required=True, help="Path to a UTF-8 prompt file")
    evaluate.add_argument("--kind", choices=["classification", "extraction", "code"], default="classification")
    evaluate.add_argument("--dataset-type", choices=["benchmark", "synthetic", "realistic"], required=True,
                          help="Declare data provenance so synthetic results require a reality check")
    evaluate.add_argument("--labels", help="Path to a JSON list of allowed labels")
    evaluate.add_argument("--fields", help="Path to a JSON list of extraction fields")
    evaluate.add_argument("--abstention", help="Path to frozen validation threshold and calibration provenance JSON")
    evaluate.add_argument("--model-id", required=True)
    evaluate.add_argument("--model-version", required=True)
    evaluate.add_argument("--base-model-id", required=True)
    evaluate.add_argument("--base-model-version", required=True)
    evaluate.add_argument("--concurrency", type=int, default=4)
    evaluate.add_argument("--prices", help="Path to a sourced prices JSON file")
    evaluate.add_argument("--price-key", help="Entry under the prices mapping; defaults to model-id")
    evaluate.add_argument("--output", required=True)
    evidence = sub.add_parser("evidence", help="Build a before/after evidence pack offline")
    evidence.add_argument("--config", required=True)
    evidence.add_argument("--output", required=True)
    hillclimb = sub.add_parser("hillclimb", help="Evaluate one frozen development attempt offline")
    hillclimb.add_argument("--config", required=True)
    hillclimb.add_argument("--output", required=True)
    hillclimb.add_argument("--root", default=".", help="Root for paths in the frozen five-split contract")
    hillclimb.add_argument("--stage", choices=("baseline", "attempt"), default="attempt")
    policy = sub.add_parser("hillclimb-policy", help="Freeze evaluation policy before measuring candidates")
    policy.add_argument("--contract", required=True)
    policy.add_argument("--config", required=True, help="Explicit metric, SLA, thresholds and flag applicability JSON")
    policy.add_argument("--output", required=True)
    policy.add_argument("--root", default=".")
    cleanup = sub.add_parser("cleanup", help="List cleanup actions; dry run unless --execute")
    cleanup.add_argument("--registry", default="evidence/RESOURCES.md")
    cleanup.add_argument("--execute", action="store_true")
    cleanup.add_argument("--name", action="append", help="Limit cleanup to this recorded resource; repeat as needed")
    return p


def _read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8")) if path else None


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.command == "evidence":
            from .evidence import build_evidence
            _save(build_evidence(args.config, args.output))
            return 0
        if args.command == "hillclimb-policy":
            from .splits import freeze_evaluation_policy
            policy = json.loads(Path(args.config).read_text(encoding="utf-8"))
            _save(freeze_evaluation_policy(args.contract, root=args.root, output=args.output, policy=policy))
            return 0
        if args.command == "hillclimb":
            from .hillclimb import evaluate_attempt, evaluate_baseline
            evaluate = evaluate_baseline if args.stage == "baseline" else evaluate_attempt
            _save(evaluate(args.config, args.output, root=args.root))
            return 0
        if args.command in ("sft", "rft") and args.action == "submit":
            from .gates import require_billable
            require_billable(execute=args.execute, approve_billable=args.approve_billable)
        settings = Settings.load(args.env_file)
        if args.command == "check-env":
            from .readiness import check_environment
            result = check_environment(settings, model=args.model)
            _save(result, args.output)
            return 0 if result["ok"] else 1
        if args.command == "deploy-base":
            from .deploy import create_deployment
            from .cleanup import record_resource
            _save(create_deployment(settings, args.name, model=args.model, model_version=args.model_version,
                                    sku=args.sku, capacity=args.capacity, model_format=args.model_format,
                                    on_created=lambda result: record_resource(args.name, "deployment", owner_task=args.owner_task)))
        elif args.command in ("sft", "rft"):
            from . import jobs
            if args.action == "submit":
                from .data import validate_jsonl, validate_split_isolation
                from .cleanup import record_resource
                train = Path(args.training_file)
                validate_jsonl(train, kind=args.command).require_valid()
                if args.validation_file:
                    validate_jsonl(args.validation_file, kind=args.command).require_valid()
                    validate_split_isolation({"train": train, "validation": args.validation_file})
                hyperparameters = _read_json(args.hyperparameters)
                grader = _read_json(args.grader) if args.command == "rft" else None
                journal = lambda name: args.journal_dir / name if args.journal_dir else None
                receipt = lambda result: record_resource(result["id"], "file", owner_task=args.owner_task)
                training_file = jobs.upload_file(settings, train, on_created=receipt,
                                                 journal_path=journal("training-upload.json"))
                validation_file = jobs.upload_file(settings, args.validation_file, on_created=receipt,
                                                   journal_path=journal("validation-upload.json")) if args.validation_file else None
                params = dict(model=args.model,
                              validation_file=validation_file["id"] if validation_file else None,
                              hyperparameters=hyperparameters, suffix=args.suffix, journal_path=journal("job.json"),
                              on_created=lambda result: record_resource(result["id"], "job", owner_task=args.owner_task))
                if args.training_type is not None:
                    params["training_type"] = args.training_type
                if args.command == "rft":
                    params["grader"] = grader
                _save(getattr(jobs, "submit_" + args.command)(
                    settings, training_file["id"], **params))
            elif args.action == "status":
                _save(jobs.monitor_job(settings, args.job_id, timeout=args.timeout) if args.wait
                      else jobs.get_job(settings, args.job_id))
            elif args.action == "results":
                _save(jobs.download_results(settings, args.job_id, args.output))
            else:
                fn = {"events": jobs.list_events, "checkpoints": jobs.list_checkpoints, "cancel": jobs.cancel_job}[args.action]
                _save(fn(settings, args.job_id))
        elif args.command == "eval":
            from .data import read_jsonl
            from .evaluate import run_evaluation
            price = _read_json(args.prices)
            if price and "prices" in price:
                key = args.price_key or args.model_id
                if key not in price["prices"]:
                    raise ValueError(f"Price key is missing: {key}")
                price = price["prices"][key]
            result = run_evaluation(settings, args.deployment, read_jsonl(args.data),
                                    Path(args.prompt).read_text(encoding="utf-8"),
                                    model_id=args.model_id, model_version=args.model_version,
                                    base_model_id=args.base_model_id, base_model_version=args.base_model_version,
                                    kind=args.kind, labels=_read_json(args.labels), fields=_read_json(args.fields),
                                    concurrency=args.concurrency, price=price,
                                    abstention=_read_json(args.abstention), dataset_type=args.dataset_type)
            _save(result, args.output)
        elif args.command == "cleanup":
            from .cleanup import cleanup
            _save(cleanup(settings, registry=args.registry, execute=args.execute, names=args.name))
        return 0
    except OpenAIError as exc:
        # SDK exception text can include the full service body and connection
        # identifiers. Keep beginner-facing diagnostics useful without that body.
        status = getattr(exc, "status_code", None)
        detail = f"HTTP {status}" if status is not None else type(exc).__name__
        print(f"fsi_ft: Service request failed ({detail}). Check access, quota and request data. "
              "Check the saved receipt before retrying a submission.", file=sys.stderr)
        return 2
    except (ValueError, FileNotFoundError, TimeoutError, RuntimeError) as exc:
        print(f"fsi_ft: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
