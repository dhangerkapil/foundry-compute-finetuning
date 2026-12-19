"""Journalled batch-one OOM recovery, separate from all original T83 jobs.

Run only as a durable job after recovery_guard is live for the requested pack:
    python -m labs.round3.recover_grid run --pack a-extract
    python -m labs.round3.recover_grid collect --pack a-extract --seconds 14400

The committed Q79 amendment authorizes a-extract e1/e2/e3 immediately. Another
pack needs an original terminal OOM before its recovery is admitted. Original
jobs are never cancelled or changed here. Unknown POST outcomes never replay.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime
import json
import os
from pathlib import Path
import re
import time

from fsi_ft import jobs
from fsi_ft.config import Settings
from fsi_ft.data import hash_file
from labs.lab00.run_cloud import safe
from labs.round2.model_identity import training_model_matches
from . import guard, train

ROOT = Path(__file__).resolve().parents[2]
PUBLIC = ROOT / "evidence/round3/recovery/bs1-r1"
LOCAL = ROOT / "outputs/round3/recovery/bs1-r1"
AMENDMENT = PUBLIC / "amendment.json"
SOURCES = ("labs/round3/recover_grid.py", "labs/round3/recovery_guard.py", "labs/round3/recovery_validation.py")
MAX_SECONDS = 4 * 3600


def candidate_id(pack, epoch):
    return train.candidate_id(pack, epoch) + "-bs1-r1"


def candidate(cid):
    match = re.fullmatch(r"(a-extract|a-code|b-extract|b-code)-e([123])-lr03-bs1-r1", cid)
    if not match: raise ValueError("Unknown recovery attempt")
    return match.group(1), int(match.group(2))


@contextmanager
def lock(pack):
    if pack not in train.PACKS: raise ValueError("Unknown recovery pack")
    LOCAL.mkdir(parents=True, exist_ok=True)
    with (LOCAL / (pack + "-training.lock")).open("a+b") as handle:
        handle.seek(0)
        if not handle.read(1): handle.write(b"0"); handle.flush()
        handle.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        try: yield
        finally:
            handle.seek(0)
            if os.name == "nt": msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else: fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def registration(settings):
    spec, original = train.preregistration()
    hashes = {name: hash_file(ROOT / name) for name in SOURCES}
    commits = {name: train.committed_bytes(ROOT / name) for name in SOURCES}
    amendment_hash, commit = hash_file(AMENDMENT), train.committed_bytes(AMENDMENT)
    amendment, old_guard = train.read(AMENDMENT), guard.freeze(settings)
    wanted = {pack: "immediate_full_grid" if pack == "a-extract" else "terminal_oom_only" for pack in train.PACKS}
    if (amendment.get("task") != "T83" or amendment.get("action") != "recover_oom_grid"
            or amendment.get("decision", {}).get("by") != "copilot" or amendment.get("decision", {}).get("question_id") != "Q79"
            or amendment.get("original_preregistration_sha256") != original["preregistration_sha256"]
            or amendment.get("original_guard_plan_sha256") != old_guard["plan_sha256"]
            or amendment.get("packs") != wanted or amendment.get("epochs") != [1, 2, 3]
            or amendment.get("hyperparameters") != {"batch_size": 1, "learning_rate_multiplier": .3}
            or amendment.get("metrics_unchanged") is not True
            or amendment.get("versioned_validation_contract") != {"path": SOURCES[2], "sha256": hashes[SOURCES[2]]}):
        raise ValueError("Committed Q79 amendment does not authorize the recovery grid")
    return spec, {"amendment_sha256": amendment_hash, "amendment_commit": commit,
        "original_preregistration_sha256": original["preregistration_sha256"],
        "original_guard_plan_sha256": old_guard["plan_sha256"], "source_hashes": hashes, "source_commits": commits}


def guard_ready(settings, cid):
    from . import recovery_guard
    return recovery_guard.admission_ready(settings, cid)


def check(settings, cid, binding):
    train.enabled(ROOT)
    if hash_file(AMENDMENT) != binding["amendment_sha256"] or any(hash_file(ROOT / n) != h for n, h in binding["source_hashes"].items()):
        raise ValueError("Recovery authorization or sources changed")
    return guard_ready(settings, cid)


def eligible(settings, pack, epoch):
    if pack == "a-extract": return
    for original_epoch in (1, 2, 3):
        parent = train.candidate_id(pack, original_epoch)
        path = train.PUBLIC / "training" / parent / "status.json"
        if not path.exists(): continue
        admission, value = train.checked_admission(settings, parent), train.read(path)
        if (value.get("status") == "failed" and "out of memory" in str(value.get("error", {}).get("message", "")).casefold()
                and all(value.get(k) == admission["response"].get(k) for k in ("id", "training_file", "validation_file", "created_at", "suffix"))
                and training_model_matches("gpt-oss-20b", admission["response"].get("model"), value.get("model"))):
            return {"candidate_id": parent, "job_id": value["id"], "status": "failed",
                    "error_message": value["error"]["message"], "status_sha256": hash_file(path)}
    raise ValueError("This pack recovery requires an original terminal OOM")


def spend(cid, amount, binding, *, summary=None):
    marker = f"<!-- T83 recovery bs1-r1 {cid} -->" if summary is None else f"<!-- T83 recovery settled bs1-r1 {cid} -->"
    with train.resource_lock("spend.lock"):
        path = ROOT / "evidence/SPEND.md"
        raw = path.read_bytes() if path.exists() else b"# Workshop spend\n"
        if marker.encode() in raw: return
        if summary is None:
            text = f"Recovery `{cid}`: USD {amount:.6f} training estimate, batch size 1, LR 0.3; planning bytes estimate, not an invoice."
        else:
            text = f"Recovery `{cid}` ended `{summary['status']}`; service-token cost estimate USD {amount} (null means unknown), not an invoice."
        text += " [Dated training rate](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)."
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw + ("\n" + marker + "\n" + text + "\n").encode())


def submit(settings, pack, epoch):
    cid = candidate_id(pack, epoch)
    spec, binding = registration(settings)
    oom_trigger = eligible(settings, pack, epoch)
    if (PUBLIC / "training" / cid / "submit.json").exists():
        admission = checked_admission(settings, cid)
        train.register(admission["response"]["id"], "job", admission["delete_by"])
        return admission["response"]
    checked = train.validate_inputs(pack, spec)
    original = train.checked_admission(settings, train.candidate_id(pack, epoch))
    if (original.get("candidate_id") != train.candidate_id(pack, epoch) or original.get("pack") != pack
            or original.get("preregistration_sha256") != binding["original_preregistration_sha256"]
            or checked["hashes"] != original.get("input_hashes") or checked["schemas"] != original.get("schema_hashes")):
        raise ValueError("Recovery data or schemas differ from the original admission")
    from . import recovery_validation
    validation = recovery_validation.build_contract(spec, train.read(AMENDMENT),
        original_preregistration_sha256=binding["original_preregistration_sha256"],
        amendment_sha256=binding["amendment_sha256"], pack=pack, schema_hashes=checked["schemas"], oom_trigger=oom_trigger)
    lifecycle = check(settings, cid, binding)
    spend(cid, checked["estimated_usd_per_epoch"] * epoch, binding)
    upload_intent = {"task": "T83", "pack": pack, **binding, "input_hashes": checked["hashes"],
        "account_sha256": train.account_hash(settings), "delete_by": lifecycle["delete_by"]}
    train.write_once(PUBLIC / "uploads" / pack / "intent.json", upload_intent)
    files = {}
    with train.client_for(settings) as client:
        for split in ("train", "val"):
            check(settings, cid, binding)
            path = ROOT / "data/packs" / pack / "round3" / (split + ".jsonl")
            if hash_file(path) != checked["hashes"][split + ".jsonl"]: raise ValueError("Recovery input changed before upload")
            def uploaded(response, split=split):
                train.write_once(PUBLIC / "uploads" / pack / (split + ".json"), {**upload_intent, "split": split, "response": response}, settings)
                train.register(response["id"], "file", lifecycle["delete_by"])
            files[split] = jobs.upload_file(settings, path, client=client,
                journal_path=LOCAL / "uploads" / pack / (split + ".json"), on_created=uploaded)
        parent = train.candidate_id(pack, epoch)
        intent = {"task": "T83", "attempt_id": cid, "candidate_id": cid, "original_candidate_id": parent,
            "pack": pack, **binding, "account_sha256": train.account_hash(settings), "model": "gpt-oss-20b",
            "training_type": "global", "hyperparameters": {"batch_size": 1, "n_epochs": epoch, "learning_rate_multiplier": .3},
            "input_hashes": checked["hashes"], "schema_hashes": checked["schemas"],
            "training_file": files["train"]["id"], "validation_file": files["val"]["id"],
            "suffix": "fsi-r3-" + parent + "-bs1-83r1", "created_epoch": lifecycle["created_epoch"],
            "delete_by_epoch": lifecycle["delete_by_epoch"], "delete_by": lifecycle["delete_by"],
            "guard_scope_hash": lifecycle["scope_hash"]}
        recovery_validation.validate_admission(intent, validation)
        public, local = PUBLIC / "training" / cid, LOCAL / "training" / cid
        train.write_once(public / "intent.json", intent)
        latest = check(settings, cid, binding)
        if latest["scope_hash"] != lifecycle["scope_hash"]: raise ValueError("Recovery guard changed")
        for name, sha in checked["hashes"].items():
            if hash_file(ROOT / "data/packs" / pack / "round3" / name) != sha: raise ValueError("Recovery data changed before POST")
        def admitted(response):
            train.write_once(public / "submit.json", {**intent, "response": response}, settings)
            train.register(response["id"], "job", lifecycle["delete_by"])
        return jobs.submit_sft(settings, files["train"]["id"], model="gpt-oss-20b", validation_file=files["val"]["id"],
            training_type="global", hyperparameters=intent["hyperparameters"], suffix=intent["suffix"], client=client,
            journal_path=local / "job.json", on_created=admitted)


def checked_admission(settings, cid):
    pack, epoch = candidate(cid)
    public, local = PUBLIC / "training" / cid, LOCAL / "training" / cid
    intent, admission, journal = train.read(public / "intent.json"), train.read(public / "submit.json"), train.read(local / "job.json")
    response = admission.get("response", {})
    expected = {"api_version": jobs.API_VERSION, "endpoint_sha256": __import__("hashlib").sha256(settings.openai_endpoint.encode()).hexdigest(),
        "extra_body": {"trainingType": "GlobalStandard"}, "model": "gpt-oss-20b", "suffix": intent["suffix"],
        "training_file": intent["training_file"], "validation_file": intent["validation_file"],
        "method": {"type": "supervised", "supervised": {"hyperparameters": intent["hyperparameters"]}}}
    if (intent.get("task") != "T83" or intent.get("attempt_id") != cid or intent.get("pack") != pack
            or intent.get("original_candidate_id") != train.candidate_id(pack, epoch)
            or intent.get("hyperparameters") != {"batch_size": 1, "n_epochs": epoch, "learning_rate_multiplier": .3}
            or intent.get("account_sha256") != train.account_hash(settings)
            or admission != {**intent, "response": response} or journal.get("status") != "recorded"
            or journal.get("response") != response or journal.get("contract") != expected
            or not re.fullmatch(r"ftjob-[A-Za-z0-9_-]+", str(response.get("id", "")))
            or any(response.get(k) != intent[k] for k in ("training_file", "validation_file", "suffix"))
            or not training_model_matches("gpt-oss-20b", response.get("model"), response.get("model"))):
        raise ValueError("Recovery admission differs from its exact one-POST journal")
    return admission


def mark_terminal(admission):
    registry = ROOT / "evidence/RESOURCES.md"
    with train.resource_lock():
        rows = [row for row in train.read_registry(registry) if row.name == admission["response"]["id"] and row.type == "job"]
        if len(rows) != 1 or rows[0].owner_task != "T83" or rows[0].delete_by != admission["delete_by"]:
            raise ValueError("Recovery job registry owner or deadline differs")
        if rows[0].status not in train.DONE: train._mark(registry, rows[0], "terminal")


def collect(settings, pack, *, seconds=MAX_SECONDS):
    if type(seconds) not in (int, float) or not 0 < seconds <= MAX_SECONDS: raise ValueError("Collection window must be <=four hours")
    end, last, terminal = time.monotonic() + seconds, {}, set()
    with train.client_for(settings) as client:
        while time.monotonic() < end:
            train.enabled(ROOT)
            for epoch in (1, 2, 3):
                cid = candidate_id(pack, epoch)
                public = PUBLIC / "training" / cid
                if cid in terminal or not (public / "submit.json").exists(): continue
                admission = checked_admission(settings, cid)
                if (public / "summary.json").exists():
                    summary = train.read(public / "summary.json")
                    saved = train.read(public / "status.json")
                    original = admission["response"]
                    expected_summary = {"task": "T83", "attempt_id": cid,
                        "original_candidate_id": admission["original_candidate_id"], "job_id": original["id"],
                        "status": saved.get("status"), "model": saved.get("model"),
                        "fine_tuned_model": saved.get("fine_tuned_model"),
                        "requested_hyperparameters": admission["hyperparameters"],
                        "observed_hyperparameters": saved.get("hyperparameters"),
                        "original_preregistration_sha256": admission["original_preregistration_sha256"],
                        "amendment_sha256": admission["amendment_sha256"]}
                    if (saved.get("status") not in jobs.TERMINAL_STATES
                            or any(saved.get(k) != original.get(k) for k in ("id", "training_file", "validation_file", "created_at", "suffix"))
                            or not training_model_matches("gpt-oss-20b", original.get("model"), saved.get("model"))
                            or any(summary.get(k) != value for k, value in expected_summary.items())):
                        raise ValueError("Cached recovery summary or terminal lineage differs from its admission")
                    spend(cid, summary["cost_estimate_usd"], admission, summary=summary)
                    if summary.get("fine_tuned_model"): train.register(summary["fine_tuned_model"], "fine-tuned model", admission["delete_by"])
                    mark_terminal(admission)
                    last[cid] = summary["status"]; terminal.add(cid); continue
                observed = jobs.get_job(settings, admission["response"]["id"], client=client.with_options(timeout=min(30, max(.1, end-time.monotonic())), max_retries=0))
                if (any(observed.get(k) != admission["response"].get(k) for k in ("id", "training_file", "validation_file", "created_at", "suffix"))
                        or not training_model_matches("gpt-oss-20b", admission["response"].get("model"), observed.get("model"))):
                    raise ValueError("Recovery GET returned another training identity")
                train.save(LOCAL / "training" / cid / "status.json", observed, settings)
                last[cid] = observed["status"]
                if observed["status"] in jobs.TERMINAL_STATES:
                    train.write_once(public / "status.json", observed, settings)
                    events = jobs.list_events(settings, observed["id"], client=client)
                    train.write_once(public / "events.json", events, settings)
                    train.write_once(public / "checkpoints.json", jobs.list_checkpoints(settings, observed["id"], client=client), settings)
                    results = []
                    for path in jobs.download_results(settings, observed["id"], LOCAL / "training" / cid / "results", client=client):
                        target = public / "results" / path.name
                        content = safe(path.read_text(encoding="utf-8-sig"), settings).encode("utf-8")
                        if target.exists() and target.read_bytes() != content: raise ValueError("Recovery result changed")
                        target.parent.mkdir(parents=True, exist_ok=True)
                        if not target.exists(): target.write_bytes(content)
                        results.append({"path": target.relative_to(ROOT).as_posix(), "sha256": hash_file(target)})
                        train.register(path.stem, "file", admission["delete_by"])
                    tokens = [int(m.group(1)) for e in events if (m := re.search(r"Training tokens billed:\s*(\d+)", str(e.get("message", ""))))]
                    billed = tokens[-1] if tokens else observed.get("trained_tokens")
                    amount = billed / 1e6 * train.RATE_USD_PER_MILLION if type(billed) is int else None
                    summary = {"task": "T83", "attempt_id": cid, "original_candidate_id": admission["original_candidate_id"],
                        "job_id": observed["id"], "status": observed["status"], "model": observed["model"],
                        "fine_tuned_model": observed.get("fine_tuned_model"), "requested_hyperparameters": admission["hyperparameters"],
                        "observed_hyperparameters": observed.get("hyperparameters"), "amendment_sha256": admission["amendment_sha256"],
                        "original_preregistration_sha256": admission["original_preregistration_sha256"],
                        "billed_training_tokens": billed, "cost_estimate_usd": amount, "results": results}
                    train.write_once(public / "summary.json", summary)
                    spend(cid, amount, admission, summary=summary)
                    if observed.get("fine_tuned_model"): train.register(observed["fine_tuned_model"], "fine-tuned model", admission["delete_by"])
                    mark_terminal(admission)
                    terminal.add(cid)
            train.save(LOCAL / (pack + "-status.json"), {"task": "T83", "candidates": last})
            if len(terminal) == 3: break
            time.sleep(min(30, max(0, end-time.monotonic())))
    return last


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "collect"))
    parser.add_argument("--pack", choices=train.PACKS, required=True)
    parser.add_argument("--seconds", type=float, default=MAX_SECONDS)
    args = parser.parse_args()
    try:
        train.enabled(ROOT)
        settings = Settings.load(ROOT / ".env")
        with lock(args.pack):
            if args.action == "run":
                for epoch in (1, 2, 3): submit(settings, args.pack, epoch)
            result = collect(settings, args.pack, seconds=args.seconds)
        print(json.dumps({"task": "T83", "candidates": result}), flush=True)
    except BaseException as error:
        print(json.dumps({"task": "T83", "status": "failed", "error_type": type(error).__name__}), flush=True)
        raise SystemExit(1) from None


if __name__ == "__main__":
    main()
