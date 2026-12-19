"""Serve the RL-trained FSI Intake Desk adapters on Managed Compute (T106).

The Programmed Training checkpoints and the RLE job's model are already
registered project models (LoRA, base qwen--qwen3.8-27b version 3), so no
checkpoint download is needed. This script:

1. checks Global H100 quota (fails closed);
2. creates one Qwen3.8-27B LoRA target (catalog template, ``labels/latest``,
   base pinned to version 3, NoAutoUpgrade) through the HC-2 harness
   (``fsi_ft.managed``), which writes the lifecycle receipt and the
   RESOURCES.md row with its delete-by time;
3. creates one adapter deployment per registered model (``sourceModelId``);
4. smoke-calls the target and each adapter, then polls a tiny chat call on
   the eval's route (``/managed-deployments/<name>/v1/chat/completions``)
   until the target and every adapter answer, and only then writes
   ``ready.json`` (in the T106 run, control plane ``Succeeded`` came about
   14 minutes before the first successful inference);
5. waits until ``mc2_eval.py`` writes an ``eval-done.json`` naming this run
   (or the delete-by time comes close), then deletes the adapters first and
   the target last.

Each run writes to its own folder, ``evidence/v2/rle/mc2-serving/run-<run-id>``
by default, and refuses a folder that already holds files, so a rerun never
overwrites or reuses an earlier run's receipts. (The first T106 run, c3e1a,
predates this and sits at the top of ``evidence/v2/rle/mc2-serving``.)

The harness delete-by guard (``python -m fsi_ft.managed guard``) runs as a
separate job on the same plan and receipt.

Billable steps need ``MC_EXECUTE=1`` and ``MC_APPROVE_BILLABLE=1`` (gate G7).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))
sys.path.insert(0, str(ROOT))

from fsi_ft import managed  # noqa: E402
from labs.mc01 import mc01  # noqa: E402
from labs.mc02 import mc02  # noqa: E402

OWNER_TASK = "T106"
TEMPLATE = ("azureml://registries/azure-huggingface/deploymenttemplates/"
            "qwen--qwen3-8-27b--lora-256k-nvidia-2xh100/labels/latest")
BASE_MODEL = "azureml://registries/azure-huggingface/models/qwen--qwen3.8-27b/versions/3"
# label -> registered project model. step20: the Programmed Training pilot
# checkpoint behind the +0.0715 sampler result. rlesmoke: the RLE job
# ftjob-7459a36c96754521b9dbcdb4baf79e72 (its deployment_options name this model).
ADAPTERS = (("step20", "model_f01c5b36-fsi-desk-pilot-step-20"), ("rlesmoke", "model_817539fe-final"))
PRICE = 7.91  # USD per H100 GPU-hour, Global (same rate as MC-2; 2 GPUs = USD 15.82 per hour)
LIFETIME_MINUTES, MAX_USD = 150, 40
OUT_ROOT = ROOT / "evidence/v2/rle/mc2-serving"
REGISTRY = ROOT / "evidence/RESOURCES.md"
TEARDOWN_MARGIN_MINUTES = 12
READY_TIMEOUT_MINUTES, READY_POLL_SECONDS = 40, 60


def new_plan(run_id: str) -> managed.ServingPlan:
    target = f"fsi-rle-mc2-{run_id}"
    adapters = [{"name": f"fsi-rle-{label}-{run_id}", "model": model, "version": "1"} for label, model in ADAPTERS]
    return managed.ServingPlan.from_dict({
        "target": target, "template": TEMPLATE, "base_model": BASE_MODEL, "adapters": adapters,
        "owner_task": OWNER_TASK, "lifetime_minutes": LIFETIME_MINUTES, "max_usd": MAX_USD,
        "usd_per_gpu_hour": PRICE, "gpus": 2, "accelerator": "H100_80GB", "sku": "GlobalManagedCompute",
        "capacity": 1, "reasoning": {}})


def log(msg: str) -> None:
    print(f"{managed.stamp()} {msg}", flush=True)


def run_dir(run_id: str, out: Path | None = None) -> Path:
    """A fresh folder for this run; one that already holds files is refused, so its receipts are kept."""
    out = out or OUT_ROOT / f"run-{run_id}"
    if out.exists() and any(out.iterdir()):
        raise SystemExit(f"{out} already holds files; use a new --run-id or --out")
    out.mkdir(parents=True, exist_ok=True)
    return out


def wait_ready(ping, models: list[str], deadline: datetime, *, poll_seconds: int = READY_POLL_SECONDS,
               timeout_minutes: float = READY_TIMEOUT_MINUTES, now=None, sleep=time.sleep) -> dict:
    """Poll one cheap inference call per model until all succeed in the same round, the readiness budget ends,
    or the delete-by margin comes close. Every round is kept."""
    now = now or managed.utcnow
    started, polls = now(), []
    while True:
        rows = [ping(m) for m in models]
        polls.append({"at": now().isoformat(), "results": rows})
        if all(r.get("ok") for r in rows):
            return {"ok": True, "polls": polls}
        t = now()
        if ((t - started).total_seconds() / 60 >= timeout_minutes
                or (deadline - t).total_seconds() / 60 < TEARDOWN_MARGIN_MINUTES):
            return {"ok": False, "polls": polls}
        sleep(poll_seconds)


def eval_done(out: Path, run_id: str) -> bool:
    marker = out / "eval-done.json"
    return marker.exists() and json.loads(marker.read_text(encoding="utf-8")).get("run_id") == run_id


def run(run_id: str, out: Path | None = None) -> int:
    OUT = run_dir(run_id, out)
    s = mc02.settings()
    cred = managed._credential(s)
    flags = mc02.billable_flags()
    plan_path, receipt = OUT / "plan.json", OUT / "lifecycle.json"
    plan = new_plan(run_id)

    # Every adapter must be a registered LoRA on exactly the pinned base.
    resolved = managed.resolve_base_model(managed.list_project_models(s, cred), plan.adapters)
    if resolved != BASE_MODEL:
        raise SystemExit(f"adapters resolve to {resolved}, not {BASE_MODEL}")

    rows = mc01.quota(s, cred)
    check = mc01.quota_check(rows, accelerator="H100_80GB", sku="GlobalManagedCompute", needed=2)
    managed.write_json(OUT / "quota.json", {"checked_at": managed.stamp(), "rows": rows, "check": check})
    log(f"quota: {check['reason']}")
    if not check["ok"]:
        raise SystemExit("not enough Global H100 quota")

    managed.write_json(plan_path, plan.to_dict())
    sv = managed.ManagedServing(managed.make_backend(s, cred, "sdk"), plan, s, receipt, registry=REGISTRY, **flags)
    try:
        sv.create_target()
        log("target create sent")
        sv.wait_target()
        log("target ready")
        for adapter in plan.adapters:
            sv.create_adapter(adapter)
            log(f"adapter ready: {adapter.name}")
        sv.receipt["adapters_listed_on_target"] = sv.adapters_on_target()
        from fsi_ft import clients

        def call(model, messages, **kw):
            return clients.chat(s, model, messages, timeout=120, **kw)
        sv.receipt["smoke"] = managed.smoke(call, plan)
        sv.save()
        deadline = datetime.fromisoformat(sv.receipt["delete_by"])
        from labs.rle01.mc2_eval import Serving
        readiness = wait_ready(Serving().ping, [plan.target, *(a.name for a in plan.adapters)], deadline)
        managed.write_json(OUT / "readiness.json", readiness)
        if not readiness["ok"]:
            sv.event("not_ready", polls=len(readiness["polls"]))
            log("inference never answered on every deployment; tearing down without ready.json")
            return 1
        managed.write_json(OUT / "ready.json", {"at": managed.stamp(), "run_id": run_id, "target": plan.target,
                                                "adapters": {a.name: a.model for a in plan.adapters},
                                                "delete_by": sv.receipt.get("delete_by")})
        log(f"ready; waiting for an eval-done.json for run {run_id} in {OUT}")
        while not eval_done(OUT, run_id):
            left = (deadline - managed.utcnow()).total_seconds() / 60
            if left < TEARDOWN_MARGIN_MINUTES:
                sv.event("eval_wait_timeout", minutes_left=round(left, 1))
                log("delete-by close; tearing down without eval-done")
                break
            time.sleep(30)
    finally:
        log("teardown: adapters first, then target")
        result = mc02.teardown(sv)
        sv.receipt["cost"] = mc02.spend(sv.receipt, plan) if sv.receipt.get("create_requested_at") else None
        sv.save()
        managed.write_serving_md(OUT / "serving.md", plan, sv.receipt)
        log(f"teardown result: {json.dumps(result, default=str)[:400]}")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run-id", default=uuid.uuid4().hex[:5])
    ap.add_argument("--out", type=Path, help="run folder (default evidence/v2/rle/mc2-serving/run-<run-id>)")
    args = ap.parse_args(argv)
    return run(args.run_id, args.out)


if __name__ == "__main__":
    sys.exit(main())
