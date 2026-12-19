"""MC-2: LoRA adapters and multi-LoRA serving (helpers for mc02_lora_multi_lora.ipynb).

One gpt-oss-120b LoRA target on two H100 80 GB GPUs, with two fine-tuned LoRA
adapters deployed onto it. Each adapter is called by its own deployment name;
the target name serves the base model. The same seeded development subset is
scored on all three, twice, and the HC-3 gates (G1 to G5) are computed. Then the
adapters are deleted first and the target last.

The lifecycle, ownership checks, receipts and the delete-by guard are the
workshop harness (``fsi_ft.managed``, HC-2). Billable steps need both
``MC_EXECUTE=1`` and ``MC_APPROVE_BILLABLE=1`` (gate G7).

The build used two partial RFT checkpoints (steps 5 and 10) of a cancelled
gpt-oss-120b pilot trained on the a-code pack. A participant sets their own
adapters with ``MC02_ADAPTERS`` (see ``adapter_models``). This lab teaches
serving and same-serving comparison; it makes no claim that either adapter is
fit for use.

Sources checked 2026-12-14:
https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview
https://learn.microsoft.com/azure/foundry/how-to/deploy-lora-managed-compute
https://learn.microsoft.com/azure/foundry/how-to/deploy-models-managed
docs/PLAN.md V2.6 (HC-1 verified facts) and evidence/v2/hc2/ (HC-2 dry run)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))

from fsi_ft import gates, managed, same_serving  # noqa: E402

OWNER_TASK = "T100"
TEMPLATE = ("azureml://registries/azure-huggingface/deploymenttemplates/"
            "openai--gpt-oss-120b--lora-64k-nvidia-2xh100/labels/latest")
BASE_MODEL = "azureml://registries/azure-huggingface/models/openai--gpt-oss-120b/versions/7"
# The build project's adapters. Set MC02_ADAPTERS to your own, for example
#   MC02_ADAPTERS="rft10=model_381d4bf8-10,rft5=model_381d4bf8-5"
# (short label = registered LoRA model name in your Foundry project, trained on BASE_MODEL).
BUILD_ADAPTERS = (("rft10", "model_381d4bf8-10"), ("rft5", "model_381d4bf8-5"))
# Labels become part of fsi-mc02-<label>-<5 hex>; keep them short and to the safe deployment-name characters.
MAX_LABEL = 20
LABEL_RE = re.compile(rf"[a-z0-9](?:[a-z0-9-]{{0,{MAX_LABEL - 2}}}[a-z0-9])?")
PRICE = 7.91  # USD per H100 GPU-hour, Global, East US 2 (Retail Prices API, 14 Dec 2026)
LIFETIME_MINUTES, MAX_USD = 80, 25
DATASET = ROOT / "data/packs/a-code/test.jsonl"  # the development split; the sealed set is never read
SUBSET, SEED, REPEATS = 50, 20261214, ("1", "2")
SLA_P95_SECONDS = 5.0  # an illustrative service level for G5, not a customer requirement
REGISTRY = ROOT / "evidence/RESOURCES.md"


def settings():
    s = managed._settings()
    if getattr(s, "azure_config_dir", None):
        os.environ.setdefault("AZURE_CONFIG_DIR", s.azure_config_dir)
    return s


def output_dir() -> Path:
    out = ROOT / ("evidence/v2/mc/mc02" if os.environ.get("MC_BUILD") == "1" else "outputs/mc02")
    out.mkdir(parents=True, exist_ok=True)
    return out


def billable_flags() -> dict:
    return {"execute": os.environ.get("MC_EXECUTE") == "1",
            "approve_billable": os.environ.get("MC_APPROVE_BILLABLE") == "1"}


def adapter_models(value: str | None = None) -> tuple[tuple[str, str], ...]:
    """Adapters to serve: MC02_ADAPTERS="label=model_name,label=model_name" (1 to 8), else the build's two."""
    raw = os.environ.get("MC02_ADAPTERS", "") if value is None else value
    if not raw.strip():
        return BUILD_ADAPTERS
    pairs = []
    for item in raw.split(","):
        label, sep, model = item.strip().partition("=")
        if not sep or not label.strip() or not model.strip():
            raise ValueError(f"MC02_ADAPTERS item {item!r} is not label=model_name")
        label = label.strip().lower()
        # Checked here, before Step 1, so a bad label never fails at adapter create after the GPU target bills.
        if not LABEL_RE.fullmatch(label):
            raise ValueError(f"MC02_ADAPTERS label {label!r} must be 1 to {MAX_LABEL} of a-z, 0-9 or '-', "
                             "starting and ending with a letter or digit")
        pairs.append((label, model.strip()))
    if not 1 <= len(pairs) <= 8 or len({lbl for lbl, _ in pairs}) != len(pairs):
        raise ValueError("MC02_ADAPTERS needs 1 to 8 adapters with distinct labels")
    return tuple(pairs)


def new_plan(run_id: str | None = None, adapters_setting: str | None = None) -> managed.ServingPlan:
    rid = run_id or uuid.uuid4().hex[:5]
    target = f"fsi-mc02-lora-{rid}"
    adapters = [{"name": f"fsi-mc02-{short}-{rid}", "model": model, "version": "1"}
                for short, model in adapter_models(adapters_setting)]
    return managed.ServingPlan.from_dict({
        "target": target, "template": TEMPLATE, "base_model": BASE_MODEL, "adapters": adapters,
        "owner_task": OWNER_TASK, "lifetime_minutes": LIFETIME_MINUTES, "max_usd": MAX_USD,
        "usd_per_gpu_hour": PRICE, "gpus": 2, "accelerator": "H100_80GB", "sku": "GlobalManagedCompute",
        "capacity": 1, "reasoning": {n: "low" for n in [target, *(a["name"] for a in adapters)]}})


def start_fresh(out: Path, plan: managed.ServingPlan) -> None:
    """One create per name: refuse to overwrite a receipt that may still own something."""
    receipt = out / "lifecycle.json"
    if receipt.exists():
        status = json.loads(receipt.read_text(encoding="utf-8")).get("status")
        if status not in ("deleted", "nothing_owned", "planned"):
            raise SystemExit(f"{receipt} is {status}; tear it down first (Step 6) before a new run")
        receipt.unlink()
    managed.write_json(out / "plan.json", plan.to_dict())


def serving(s, cred, plan: managed.ServingPlan, out: Path, flags: dict) -> managed.ManagedServing:
    return managed.ManagedServing(managed.make_backend(s, cred, "sdk"), plan, s, out / "lifecycle.json",
                                  registry=REGISTRY, **flags)


def resume(s, cred, out: Path, flags: dict) -> managed.ManagedServing | None:
    """Rebuild the lifecycle from plan.json and lifecycle.json, for Step 6 after a kernel restart."""
    plan_path, receipt = out / "plan.json", out / "lifecycle.json"
    if not (plan_path.exists() and receipt.exists()):
        return None
    plan = managed.ServingPlan.from_dict(json.loads(plan_path.read_text(encoding="utf-8")))
    return serving(s, cred, plan, out, flags)


def dataset() -> tuple[list[dict], dict]:
    records = same_serving.load_records(DATASET)
    key = lambda r: hashlib.sha256(f"{SEED}:{r['case_id']}".encode()).hexdigest()  # noqa: E731
    chosen = sorted(sorted(records, key=key)[:SUBSET], key=lambda r: r["case_id"])
    info = {"path": DATASET.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(DATASET.read_bytes()).hexdigest(),
            "subset_seed": SEED, "subset_size": len(chosen), "case_ids": [r["case_id"] for r in chosen]}
    return chosen, info


def arms(plan: managed.ServingPlan) -> list[same_serving.Arm]:
    knobs = lambda n: {"reasoning_effort": plan.reasoning.get(n, "low"), "max_tokens": 4000}  # noqa: E731
    return ([same_serving.Arm("base", plan.target, knobs(plan.target))]
            + [same_serving.Arm(a.name, a.name, knobs(a.name)) for a in plan.adapters])


def slices(case_ids: list[str]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    wanted = set(case_ids)
    for line in DATASET.with_suffix(".meta.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row["id"] in wanted:
            out.setdefault(row["subtask"], []).append(row["id"])
    return out


def subtasks() -> dict[str, str]:
    meta = DATASET.with_suffix(".meta.jsonl").read_text(encoding="utf-8").splitlines()
    return {row["id"]: row["subtask"] for row in map(json.loads, meta)}


def schema_check(output: str, subtask: str) -> dict:
    """The a-code output contract: exactly one JSON object that validates against the subtask's schema
    (an allowed code, no extra keys). Stricter than the scorer, which only reads the ``code`` key."""
    import jsonschema
    schema = json.loads((ROOT / f"data/schemas/a-code.{subtask}.schema.json").read_text(encoding="utf-8"))
    try:
        answer = json.loads(output.strip())
    except (json.JSONDecodeError, AttributeError) as exc:
        return {"schema_valid": False, "schema_errors": [f"not one JSON object: {type(exc).__name__}"]}
    validator = jsonschema.validators.validator_for(schema)(schema)
    errors = sorted(e.message[:160] for e in validator.iter_errors(answer))
    return {"schema_valid": not errors, "schema_errors": errors[:3]}


def schema_recorder(call):
    """Wrap ``call`` so every scored row also records its raw answer and its schema check (G4)."""
    last: dict = {}
    by_case = subtasks()

    def wrapped(model, messages, **kw):
        last.clear()
        result = call(model, messages, **kw)
        last["output"] = result.output
        return result

    def progress(row: dict) -> None:
        if row.get("error") is None and "output" in last:
            row["output"] = last["output"]
            row.update(schema_check(last["output"], by_case[row["case_id"]]))
        else:
            row.update(schema_valid=False, schema_errors=["no answer"])

    return wrapped, progress


def schema_rate(rows: list[dict]) -> float | None:
    """Share of rows whose answer met the schema; None when the rows carry no schema check."""
    if not rows or any("schema_valid" not in r for r in rows):
        return None
    return sum(bool(r["schema_valid"]) for r in rows) / len(rows)


def p95(rows: list[dict]) -> float | None:
    lat = sorted(r["latency_seconds"] for r in rows if r.get("error") is None)
    return lat[max(0, int(round(0.95 * len(lat))) - 1)] if lat else None


def score_gates(rows: list[dict], plan: managed.ServingPlan, case_ids: list[str], spend_usd: float) -> dict:
    """G1 to G5 for each adapter against the base, on the same target, cases and repeats."""
    from fsi_ft.content_safety import summarize as safety_summary
    by_arm: dict[str, list[dict]] = {}
    for r in rows:
        by_arm.setdefault(r["arm"], []).append(r)
    base = by_arm["base"]
    out = {"G1": gates.gate1(base), "candidates": {}}
    cuts = slices(case_ids)
    for a in plan.adapters:
        cand = by_arm[a.name]
        accepted = sum(r.get("score", 0) for r in cand)
        g = {"G1": out["G1"], "G2": gates.gate2(base, cand), "G3": gates.gate3(base, cand, slice_cases=cuts),
             "G4": gates.gate4(incumbent_schema_validity=schema_rate(base),
                               candidate_schema_validity=schema_rate(cand),
                               unhandled_errors=sum(r.get("error") is not None for r in cand),
                               content_safety_passed=safety_summary(cand)["content_safety_passed"],
                               escalation_flags={"applicable": False,
                                                 "reason": "a-code returns one code; no escalation field in its contract"}),
             "G5": gates.gate5(cost_per_accepted_usd=round(spend_usd / accepted, 4) if accepted else None,
                               latency_p95_seconds=p95(cand), incumbent_latency_p95_seconds=p95(base),
                               max_cost_per_accepted_usd=1.0, max_latency_p95_seconds=SLA_P95_SECONDS)}
        g["decision"] = gates.decision(g, training=True)
        out["candidates"][a.name] = g
    return out


def spend(receipt: dict, plan: managed.ServingPlan) -> dict:
    start = datetime.fromisoformat(receipt["create_requested_at"])
    end_s = (((receipt.get("teardown") or {}).get("target") or {}).get("confirmed_absent_at")
             or managed.stamp())
    end = datetime.fromisoformat(end_s)
    hours = (end - start).total_seconds() / 3600
    return {"window": "target create request to confirmed delete (upper bound on billed time)",
            "hours": round(hours, 3), "gpus": plan.gpus * plan.capacity, "usd_per_gpu_hour": plan.usd_per_gpu_hour,
            "estimate_usd": round(hours * plan.gpus * plan.capacity * plan.usd_per_gpu_hour, 2),
            "adapters": "no separate meter: adapters share the target's GPUs (PLAN V2.6)"}


def teardown(sv: managed.ManagedServing, *, attempts: int = 5) -> dict:
    """Adapters first, then the target. Transient failures are retried; an ownership refusal is not."""
    for attempt in range(1, attempts + 1):
        try:
            return sv.teardown()
        except managed.OwnershipError as exc:
            return managed.refusal(sv.receipt, exc)
        except Exception as exc:
            sv.event("teardown_retry", attempt=attempt, error=f"{type(exc).__name__}: {str(exc)[:200]}")
            time.sleep(60)
    raise RuntimeError("teardown did not complete; run Step 6 again or use the guard")


def guard(out: Path, *, wait_seconds: float = 30) -> int:
    """Wait for this run's plan.json, then hand over to the harness delete-by guard."""
    plan_path, receipt = out / "plan.json", out / "lifecycle.json"
    while not receipt.exists():
        time.sleep(wait_seconds)
    return managed.main(["guard", "--plan", str(plan_path), "--receipt", str(receipt)])


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("action", choices=["guard"])
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)
    return guard(args.out.resolve())


if __name__ == "__main__":
    sys.exit(main())
