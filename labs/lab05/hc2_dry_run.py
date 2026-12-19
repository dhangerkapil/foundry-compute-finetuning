"""V2 HC-2 live dry run: one gpt-oss-120b LoRA target, two adapters, a 50-item same-serving score, teardown.

Billable (G7): run only with ``--execute --approve-billable``, as an AgentBus durable job.

    .venv/Scripts/python.exe labs/lab05/hc2_dry_run.py --execute --approve-billable

Steps: check the adapters' base model against the plan's pin; create the target
(NoAutoUpgrade) and wait; create both adapters and wait; list the adapters on
the target; smoke-call the base and each adapter; score the base (target name)
and both adapters (adapter names) on a seeded 50-item development subset, with
Content Safety on every input and output; then delete the adapters first and
the target, and write serving.md.

Under the V2 five-split contract (docs/PLAN.md V2.5, splits.prepare_pattern_contract)
the development split is the original frozen data/packs/a-code/test.jsonl: every
gate decision uses it. val.jsonl is the validation split, for checkpoint choice
only. The sealed final set is never read here.

The adapters are partial RFT checkpoints of T11's cancelled gpt-oss-120b Lab 2
pilot (trained on a-code). This run tests serving and scoring only; it makes no
quality claim.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))

from fsi_ft import managed, same_serving  # noqa: E402
from fsi_ft.content_safety import ContentSafety, summarize as safety_summary  # noqa: E402
from fsi_ft.gates import require_billable  # noqa: E402

OUT = ROOT / "evidence/v2/hc2"
PLAN = OUT / "plan.json"
DATASET = ROOT / "data/packs/a-code/test.jsonl"  # the V2 development split (not val.jsonl, the validation split)
SUBSET, SEED = 50, 20261214


def enabled() -> bool:
    cli = Path(os.environ.get("LOCALAPPDATA", "")) / "AgentBus/bin/agentbus.cmd"
    command = str(cli) if cli.is_file() else shutil.which("agentbus")
    if not command or not (ROOT / ".agents/coord").exists():
        return True
    return subprocess.run([command, "is-enabled", str(ROOT)], capture_output=True, timeout=30).returncode == 0


def subset(records: list[dict], size: int = SUBSET, seed: int = SEED) -> list[dict]:
    """A seeded, order-independent sample: the smallest SHA-256 of seed and case ID."""
    key = lambda r: hashlib.sha256(f"{seed}:{r['case_id']}".encode()).hexdigest()  # noqa: E731
    return sorted(sorted(records, key=key)[:size], key=lambda r: r["case_id"])


def teardown(serving: managed.ManagedServing, *, attempts: int = 5, sleep=time.sleep) -> bool:
    """Retry transient teardown failures. An ownership refusal is deterministic, so it is reported once.

    teardown() has already written the refusal (possible_orphans, teardown_refused) to the receipt.
    """
    for attempt in range(1, attempts + 1):
        try:
            serving.teardown()
            return True
        except managed.OwnershipError as exc:
            print(json.dumps(managed.refusal(serving.receipt, exc), indent=2), file=sys.stderr, flush=True)
            return False
        except Exception as exc:
            serving.event("teardown_retry", attempt=attempt, error=f"{type(exc).__name__}: {str(exc)[:200]}")
            if attempt < attempts:
                sleep(60)
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--plan", type=Path, default=PLAN, help="plan JSON; a repeat run needs new names")
    parser.add_argument("--out", type=Path, default=OUT, help="evidence folder; a repeat run needs a new one")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--approve-billable", action="store_true")
    args = parser.parse_args()
    require_billable(execute=args.execute, approve_billable=args.approve_billable)
    out = args.out.resolve()
    receipt = out / "lifecycle.json"
    if receipt.exists() and json.loads(receipt.read_text(encoding="utf-8")).get("status") == "deleted":
        raise SystemExit(f"{receipt} is a completed run's evidence; pass a new --out and a --plan with new names")
    if not enabled():
        raise SystemExit("AgentBus is disabled; no operation started")

    from fsi_ft.clients import chat, make_client
    from fsi_ft.config import Settings
    from azure.identity import get_bearer_token_provider

    settings = Settings.load(ROOT / ".env")
    if settings.azure_config_dir:
        os.environ.setdefault("AZURE_CONFIG_DIR", settings.azure_config_dir)
    credential = managed._credential(settings)
    plan = managed.ServingPlan.load(args.plan)
    records = subset(same_serving.load_records(DATASET))
    data = {"path": DATASET.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(DATASET.read_bytes()).hexdigest(),
            "subset_seed": SEED, "subset_size": len(records), "case_ids": [r["case_id"] for r in records]}

    resolved = managed.resolve_base_model(managed.list_project_models(settings, credential), plan.adapters)
    if resolved != plan.base_model:
        raise SystemExit(f"Plan pins {plan.base_model}, but the adapters were trained on {resolved}")

    serving = managed.ManagedServing(managed.make_backend(settings, credential, "sdk"), plan, settings,
                                     out / "lifecycle.json", registry=ROOT / "evidence/RESOURCES.md",
                                     execute=args.execute, approve_billable=args.approve_billable)
    serving.receipt["base_model_check"] = {"resolved": resolved, "matches_plan": True}
    serving.save()
    client = make_client(settings, timeout=180, max_retries=2)
    call = lambda model, messages, **kw: chat(settings, model, messages, client=client, **kw)  # noqa: E731
    safety = ContentSafety(settings.openai_endpoint,
                           get_bearer_token_provider(credential, "https://cognitiveservices.azure.com/.default"))
    arms = [same_serving.Arm("base", plan.target, {"reasoning_effort": plan.reasoning.get(plan.target, "low"),
                                                    "max_tokens": 4000})]
    arms += [same_serving.Arm(a.name, a.name, {"reasoning_effort": plan.reasoning.get(a.name, "low"),
                                               "max_tokens": 4000}) for a in plan.adapters]
    rows: list[dict] = []
    status = 1
    try:
        serving.create_target()
        serving.wait_target()
        for adapter in plan.adapters:
            serving.create_adapter(adapter)
        serving.receipt["adapters_listed_on_target"] = serving.adapters_on_target()
        serving.receipt["smoke"] = managed.smoke(call, plan)
        serving.event("smoke_done", ok=all(r["ok"] for r in serving.receipt["smoke"]))

        def progress(row: dict) -> None:
            rows.append(row)
            if len(rows) % 10 == 0:
                serving.check_deadline()
                serving.event("scoring_progress", rows=len(rows))

        scoring_started = time.time()
        same_serving.score_arms(records, arms, call, safety=safety, progress=progress)
        summary = same_serving.summarize(rows, base_label="base")
        scores = {"label": "serving dry run: partial RFT checkpoints from a cancelled pilot; no quality claim",
                  "dataset": data, "arms": [{"label": a.label, "model": a.model, "settings": dict(a.settings)} for a in arms],
                  "order": "sequential: all base calls, then each adapter in plan order",
                  "scoring_seconds": round(time.time() - scoring_started, 1),
                  "summary": summary, "content_safety": safety_summary(rows),
                  "echoed_model_field": "not validated (V2.6)"}
        managed.write_json(out / "scores.json", managed.sanitized(scores, settings))
        (out / "rows.jsonl").write_text("".join(json.dumps(managed.sanitized(r, settings), sort_keys=True) + "\n"
                                                for r in rows), encoding="utf-8")
        serving.event("scored", rows=len(rows))
        status = 0
    except BaseException as exc:
        serving.receipt["error"] = f"{type(exc).__name__}: {str(exc)[:600]}"
        serving.save()
        if rows:
            (out / "rows.partial.jsonl").write_text("".join(json.dumps(managed.sanitized(r, settings)) + "\n"
                                                            for r in rows), encoding="utf-8")
        print(serving.receipt["error"], file=sys.stderr, flush=True)
    finally:
        client.close()
        # Only a run that sent its own create owns anything to delete (teardown also checks).
        if serving.receipt.get("create_requested_at") and not teardown(serving):
            status = 1
        managed.write_serving_md(out / "serving.md", plan, serving.receipt)
    print(json.dumps({"status": serving.receipt.get("status"), "error": serving.receipt.get("error")}))
    return status if serving.receipt.get("status") == "deleted" else 1


if __name__ == "__main__":
    sys.exit(main())
