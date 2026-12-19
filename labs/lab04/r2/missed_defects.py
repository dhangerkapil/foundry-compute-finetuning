"""Which seeded defects a probe's Step 0 answers left unfixed (calibration only).

For each calibration task the base model failed, this regrades the service's
own Step 0 answer and attributes every still-failing hidden test to the
seeded defects that break it on their own (each defect applied alone to the
reference code). A defect counts as missed when any test it breaks still
fails. Rows record whether the ticket reported the defect, so a report can
say whether failures come from reported or unreported defects.

Calibration split only (O8): never run this on the test split.

A live run saves the Step 0 answers to the run's replay bundle; --offline
rebuilds the report from that bundle with no client and no git.

    missed_defects.py --run probe3 --pack-commit f657394
    missed_defects.py --run probe3 --offline evidence/lab04/t79/replay/probe3
"""
import argparse
import json
import os
import sys
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "harness"))
import build_pack  # noqa: E402
import repo_grader  # noqa: E402
from regrade_steps import (EVIDENCE, LOCAL, answer_text, fetch_outputs, load_outputs, pack_text,  # noqa: E402
                           parse_rows, report_pack_commit, save_outputs, save_rows)


def breaks_alone(codebase, item):
    """Hidden-test indices each defect of the task breaks on its own."""
    files, tests, bugs = build_pack.load_codebase(build_pack.CODEBASES / codebase)
    by_id = {b["id"]: b for b in bugs}
    out = {}
    for bug_id in item["bug_ids"]:
        broken = build_pack.apply_edits(files, [by_id[bug_id]])
        py = {p: s for p, s in broken.items() if p.endswith(".py")}
        out[bug_id] = [i for i, o in enumerate(repo_grader.run_suite(py, item["hidden_tests"])) if o != "pass"]
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True)
    parser.add_argument("--pack-commit", help="commit of the pack the run uploaded (required live; "
                        "with --offline only a label, default: the replay manifest's)")
    parser.add_argument("--offline", help="replay bundle folder: use saved answers, no client and no git")
    parser.add_argument("--out", help="report path (default: <run>/missed-defects.json live, outputs/ offline)")
    args = parser.parse_args()
    os.chdir(ROOT)
    folder = EVIDENCE / args.run
    per_task = json.loads((folder / "per-task.json").read_text(encoding="utf-8"))
    step = per_task["steps"]["Step 0"]
    if args.offline:
        label = args.pack_commit or report_pack_commit(args.run)
        rows = parse_rows((Path(args.offline) / "validation.jsonl").read_bytes())
        outputs = load_outputs(args.offline, "Step 0")
        out = Path(args.out) if args.out else LOCAL / args.run / "missed-defects.json"
    else:
        if not args.pack_commit:
            parser.error("--pack-commit is required without --offline")
        from fsi_ft.config import Settings
        import run_r2
        label = args.pack_commit
        raw = pack_text("validation", args.pack_commit)
        rows = parse_rows(raw)
        save_rows(args.run, "validation", raw)
        with run_r2.clients(Settings.load()) as client:
            outputs = fetch_outputs(client, per_task["eval"], step["run_id"])
        save_outputs(args.run, "Step 0", outputs)
        out = Path(args.out) if args.out else folder / "missed-defects.json"
    tasks = []
    for answer in outputs:
        task = answer["task_id"]
        row = rows[task]
        text = answer_text({"output": answer["sample_output"]})
        result = repo_grader.evaluate(text, row)
        entry = {"task_id": task, "codebase": row["codebase"], "outcome": result["outcome"],
                 "passed_tests": result["passed"], "total_tests": result["total"], "defects": []}
        if result["outcome"] == "incorrect":
            merged = dict(row["repo_files"])
            merged.update(repo_grader.parse_files(text, [p for p in row["repo_files"] if p.endswith(".py")]))
            still = {i for i, o in enumerate(repo_grader.run_suite(merged, row["hidden_tests"])) if o != "pass"}
            alone = breaks_alone(row["codebase"], row)
            for bug_id, broken in alone.items():
                entry["defects"].append({"id": bug_id, "reported": bug_id not in row.get("unreported_bug_ids", []),
                                         "tests_broken_alone": len(broken),
                                         "still_failing": len(still & set(broken)),
                                         "missed": bool(still & set(broken))})
            explained = set().union(*alone.values()) if alone else set()
            entry["unattributed_failing_tests"] = len(still - explained)
        tasks.append(entry)
    tasks.sort(key=lambda t: t["task_id"])
    defects = [x for t in tasks for x in t["defects"]]
    value = {"at": datetime.now(UTC).isoformat(timespec="seconds"), "run": args.run, "split": "validation",
             "pack_commit": label, "grader_revision": repo_grader.GRADER_REVISION,
             "summary": {"failed_tasks": sum(1 for t in tasks if t["outcome"] != "passed"),
                         "missed_reported": sum(1 for x in defects if x["missed"] and x["reported"]),
                         "missed_unreported": sum(1 for x in defects if x["missed"] and not x["reported"]),
                         "fixed_in_failed_tasks": sum(1 for x in defects if not x["missed"]),
                         "missed_by_id": sorted({x["id"] for x in defects if x["missed"]})},
             "tasks": tasks}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(value["summary"], indent=2))


if __name__ == "__main__":
    main()
