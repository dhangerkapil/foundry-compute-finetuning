"""Untuned gpt-oss-20b on the round-3 VALIDATION split only (T82 realism check).

This measures whether generator 1.0 tasks are realistically hard (the round-3 build specification (not published),
acceptance check 5). It is not a target to tune against, and it never opens
sealed-v2 or sealed-v3 items.

Run only as an BuildCoordinator durable job, after labs.lab00.managed_base has the
bounded Managed Compute deployment ready (the untuned base cannot be deployed
serverless in this subscription; lead instruction O3):

    python -m labs.lab00.managed_base run --name fsi-lab01-r3base-82a --owner-task T82 \
        --receipt outputs/round3/managed-base.json \
        --public-receipt evidence/round3/base/managed-base-deployment.json
    python -m labs.round3.base_val --name fsi-lab01-r3base-82a --receipt outputs/round3/managed-base.json

Every raw completion is cached before parsing (labs.lab00.evaluate_managed.ManagedChat),
so a resumed run never pays twice for one item. Aggregates go to
evidence/round3/base/<pack>-val.json.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path

from azure.identity import AzureCliCredential
from jsonschema import Draft202012Validator

from fsi_ft.clients import make_client
from fsi_ft.config import Settings
from fsi_ft.evaluate import parse_json_object
from labs.lab00 import evaluate_managed, managed_base
from labs.lab00.run_cloud import enabled, save, stamp
from labs.round3.score import aggregate, score_item

ROOT = Path(__file__).resolve().parents[2]
PACKS = ("a-extract", "a-code", "b-extract", "b-code")
OPTIONS = {"max_completion_tokens": 16384}
EVIDENCE = ROOT / "evidence/round3/base"
LOCAL = ROOT / "outputs/round3"


def load_val(pack: str) -> list[tuple[dict, dict]]:
    folder = ROOT / "data/packs" / pack / "round3"
    chats = [json.loads(x) for x in (folder / "val.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    metas = [json.loads(x) for x in (folder / "val.meta.jsonl").read_text(encoding="utf-8").splitlines() if x.strip()]
    return list(zip(chats, metas))


def schema(pack: str, subtask: str) -> Draft202012Validator:
    path = ROOT / "data/schemas/round3" / f"{pack}.{subtask}.schema.json"
    return Draft202012Validator(json.loads(path.read_text(encoding="utf-8")))


def main() -> None:
    os.chdir(ROOT)
    enabled()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--name", required=True, help="the bounded Managed Compute deployment name")
    ap.add_argument("--receipt", type=Path, default=LOCAL / "managed-base.json")
    ap.add_argument("--pack", action="append", choices=PACKS)
    ap.add_argument("--limit", type=int, help="smoke test: first N items per pack, written with a -smoke suffix")
    ap.add_argument("--concurrency", type=int, default=4)
    args = ap.parse_args()
    managed_base.NAME = args.name
    evaluate_managed.OPTIONS = OPTIONS
    settings = Settings.load(ROOT / ".env")
    if settings.azure_config_dir:
        os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
    suffix = "-smoke" if args.limit else ""
    # ManagedChat freezes timeout=120 as its deadline-margin contract; the HTTP
    # timeout itself comes from the client, and long packet outputs need more.
    with make_client(settings, timeout=600, max_retries=2,
                     credential=AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=120)) as client:
        call = evaluate_managed.ManagedChat(settings, args.receipt, client, LOCAL / "responses/base-managed")
        for pack in args.pack or PACKS:
            rows = load_val(pack)[: args.limit] if args.limit else load_val(pack)
            started = stamp()

            def one(row):
                chat, meta = row
                messages = chat["messages"][:2]
                try:
                    result = call(settings, args.name, messages, timeout=120, max_retries=5, **OPTIONS)
                    output, error = result["output"], None
                except Exception as exc:  # recorded, never retried silently
                    output, error, result = "", f"{type(exc).__name__}: {str(exc)[:200]}", {}
                pred = parse_json_object(output) if output else None
                valid = bool(pred) and not list(schema(pack, meta["subtask"]).iter_errors(pred))
                s = score_item(pred if isinstance(pred, dict) else None, meta["target"])
                return {"id": meta["id"], "subtask": meta["subtask"], "schema_valid": valid, "error": error,
                        "completion_tokens": result.get("completion_tokens"), **s}

            with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
                scored = list(pool.map(one, rows))
            by_sub = defaultdict(list)
            for s in scored:
                by_sub[s["subtask"]].append(s)
            value = {"task": "T82", "pack": pack, "split": "round3 val", "model": "gpt-oss-20b (untuned)",
                     "serving": "Managed Compute, bounded deployment " + args.name, "options": OPTIONS,
                     "started": started, "finished": stamp(), "items": len(scored),
                     "errors": sum(1 for s in scored if s["error"]),
                     "schema_valid_share": round(sum(s["schema_valid"] for s in scored) / len(scored), 4),
                     "overall": aggregate(scored),
                     "overall_excluding_errors": aggregate([s for s in scored if not s["error"]]),
                     "by_subtask": {k: aggregate(v) for k, v in sorted(by_sub.items())},
                     "per_item": scored,
                     "note": "Realism check only (ROUND3-SPEC acceptance check 5). Never used to tune data, prompts, "
                             "epochs or learning rates."}
            save(EVIDENCE / f"{pack}-val{suffix}.json", value, settings)
            print(json.dumps({"pack": pack, "items": len(scored), "overall": value["overall"]}), flush=True)


if __name__ == "__main__":
    main()
