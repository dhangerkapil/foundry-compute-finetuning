"""Regrade the service's own validation answers locally, per task and step.

The eval linked to an RFT job keeps each validation answer (the output
item's sample). This reads them (read-only), grades them with the same
repo_grader and records the outcome class (passed, incorrect,
unsupported_syntax), so a report can say whether failures are wrong repairs
or answers outside the Python subset. The local reward must match the
service score; any mismatch is listed.

Every live read also saves the answers to evidence/lab04/t79/replay/<run>/
(step<N>-outputs.jsonl, and the task rows when their hash matches the run's
preparation.json), so the report can be rebuilt later with --offline, with
no client, no sign-in and no git history.

    regrade_steps.py --run probe2 --pack-commit 1a0d055 --split validation
    regrade_steps.py --run main1 --split test --steps first,last
    regrade_steps.py --run probe2 --split validation --offline evidence/lab04/t79/replay/probe2
"""
import argparse
import hashlib
import json
import os
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "harness"))
import repo_grader  # noqa: E402

EVIDENCE = ROOT / "evidence" / "lab04" / "t79"
REPLAY = EVIDENCE / "replay"
LOCAL = ROOT / "outputs" / "lab04-r2" / "replay"
PACK = "data/packs/mai-code-repair-r2/"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def pack_text(split, commit):
    """Raw bytes of a pack split, from a commit (git) or the working tree."""
    if commit:
        import subprocess
        return subprocess.run(["git", "show", commit + ":" + PACK + split + ".jsonl"], capture_output=True,
                              check=True, cwd=ROOT).stdout
    return (ROOT / PACK / (split + ".jsonl")).read_bytes()


def parse_rows(raw):
    return {r["id"]: r for r in (json.loads(line) for line in raw.decode("utf-8").splitlines())}


def pack_rows(split, commit):
    return parse_rows(pack_text(split, commit))


def answer_text(sample):
    parts = [o.get("content") for o in (sample.get("output") or []) if isinstance(o, dict)]
    return "\n".join(p for p in parts if isinstance(p, str))


def step_file(name):
    return "step" + name.split()[-1] + "-outputs.jsonl"


def output_row(d):
    """One eval output item as kept in the replay bundle (no sample.input: the task rows are the inputs)."""
    sample = d.get("sample") or {}
    return {"task_id": (d.get("datasource_item") or {}).get("id"), "datasource_item_id": d.get("datasource_item_id"),
            "eval_id": d.get("eval_id"), "run_id": d.get("run_id"), "status": d.get("status"),
            "service_score": ((d.get("results") or [{}])[0]).get("score"),
            "sample_output": sample.get("output"), "answer_sha256": sha256(answer_text(sample).encode("utf-8"))}


def fetch_outputs(client, eval_id, run_id):
    from run_r2 import as_dict
    rows = [output_row(as_dict(i)) for i in client.evals.runs.output_items.list(run_id, eval_id=eval_id, limit=100)]
    return sorted(rows, key=lambda r: r["datasource_item_id"] if r["datasource_item_id"] is not None else -1)


def save_outputs(run, name, rows):
    folder = REPLAY / run
    folder.mkdir(parents=True, exist_ok=True)
    text = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    (folder / step_file(name)).write_text(text, encoding="utf-8", newline="\n")


def save_rows(run, split, raw):
    """Keep the task rows beside the answers only when they are the rows the run uploaded."""
    prep = json.loads((EVIDENCE / run / "preparation.json").read_text(encoding="utf-8"))
    source = prep.get("validation_source")
    if source == split + ".jsonl" and prep["pack_files"].get(source) == sha256(raw):
        (REPLAY / run).mkdir(parents=True, exist_ok=True)
        (REPLAY / run / source).write_bytes(raw)
        return True
    return False


def load_outputs(folder, name):
    rows = [json.loads(line) for line in (Path(folder) / step_file(name)).read_text(encoding="utf-8").splitlines()]
    for r in rows:
        if sha256(answer_text({"output": r["sample_output"]}).encode("utf-8")) != r["answer_sha256"]:
            raise SystemExit("answer hash mismatch in " + step_file(name) + " for " + str(r["task_id"]))
    return rows


def report_pack_commit(run):
    """The pack_commit label the run's committed reports carry (from the replay manifest)."""
    manifest = json.loads((REPLAY / "manifest.json").read_text(encoding="utf-8"))
    return manifest["runs"][run]["report_pack_commit"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True)
    parser.add_argument("--split", choices=["validation", "test"], required=True)
    parser.add_argument("--pack-commit", help="commit of the pack the run uploaded (default: working tree); "
                        "with --offline only a label (default: the replay manifest's)")
    parser.add_argument("--steps", default="first", help="first, last or first,last")
    parser.add_argument("--offline", help="replay bundle folder: grade saved answers, no client and no git")
    parser.add_argument("--out", help="report path (default: <run>/regrade.json live, outputs/ offline)")
    args = parser.parse_args()
    os.chdir(ROOT)
    folder = EVIDENCE / args.run
    per_task = json.loads((folder / "per-task.json").read_text(encoding="utf-8"))
    numbered = {int(n.split()[-1]): n for n in per_task["steps"] if n.startswith("Step ")}
    wanted = {"first": numbered[min(numbered)], "last": numbered[max(numbered)]}
    names = [wanted[s] for s in args.steps.split(",")]
    if args.offline:
        label = args.pack_commit or report_pack_commit(args.run)
        rows = parse_rows((Path(args.offline) / (args.split + ".jsonl")).read_bytes())
        outputs = {name: load_outputs(args.offline, name) for name in names}
        out = Path(args.out) if args.out else LOCAL / args.run / "regrade.json"
    else:
        from fsi_ft.config import Settings
        import run_r2
        label = args.pack_commit
        raw = pack_text(args.split, args.pack_commit)
        rows = parse_rows(raw)
        save_rows(args.run, args.split, raw)
        with run_r2.clients(Settings.load()) as client:
            outputs = {name: fetch_outputs(client, per_task["eval"], per_task["steps"][name]["run_id"]) for name in names}
        for name in names:
            save_outputs(args.run, name, outputs[name])
        out = Path(args.out) if args.out else folder / "regrade.json"
    value = {"at": datetime.now(UTC).isoformat(timespec="seconds"), "run": args.run, "eval": per_task["eval"],
             "split": args.split, "pack_commit": label, "grader_revision": repo_grader.GRADER_REVISION, "steps": {}}
    for name in names:
        items = []
        for o in outputs[name]:
            task = o["task_id"]
            text = answer_text({"output": o["sample_output"]})
            local = repo_grader.evaluate(text, rows[task]) if task in rows else {"outcome": "unknown_task"}
            service = o["service_score"]
            items.append({"task_id": task, "service_score": service, "outcome": local.get("outcome"),
                          "local_reward": local.get("reward"), "error": local.get("error"),
                          "files_changed": local.get("files_changed"), "answer_chars": len(text),
                          "match": service is not None and abs((local.get("reward") or 0) - service) < 1e-6})
        items.sort(key=lambda x: x["task_id"] or "")
        value["steps"][name] = {"outcomes": dict(Counter(i["outcome"] for i in items)),
                                "mismatches": [i["task_id"] for i in items if not i["match"]], "items": items}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: {"outcomes": v["outcomes"], "mismatches": v["mismatches"]} for k, v in value["steps"].items()}, indent=2))


if __name__ == "__main__":
    main()
