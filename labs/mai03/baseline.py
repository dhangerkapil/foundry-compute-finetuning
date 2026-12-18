"""R0 and gate 1 for the MAI-3 hill-climb (T92): the incumbent agent's baseline on development, recorded once.

The episodes come from `serving.py baseline` (development, 3 rollouts, the
same lifecycle, cache and package binding as the calibration). This module
turns that summary into the hill-climb engine's incumbent arm and records it
with `evaluate_baseline` and `rft: true`, so the one ledger row is both the R0
baseline and the formal RFT G1 receipt for the incumbent
([HILLCLIMB_API.md](../../docs/HILLCLIMB_API.md), step 3).

It refuses a summary of another package or split, an episode scored on a row other than the contract's
development row (by the row's SHA-256, F834), an episode without a grade
(a request error, a lifecycle stop or a harness defect: rerun them first), and
a case without exactly the planned rollouts. It never reads a sealed row.

    python labs/mai03/baseline.py --summary evidence/v2/hc6/r0/development-<package>.json \
        --contract data/packs/mai-code-repair-r2/hillclimb/contract.json \
        --policy evidence/v2/hc6/policy/evaluation-policy.json --output evidence/v2/hc6/ledger
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for path in (HERE, ROOT / "harness"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import charts  # noqa: E402
import serving  # noqa: E402
from fsi_ft.splits import input_identity  # noqa: E402

REPEATS = 3
JOB = "ftjob-c174e6c485c24513876ac8aa07a75220"  # T79 main2, the job that made the incumbent model
UNGRADED = ("request_error", "stopped") + serving.DEFECTS


def incumbent_package():
    """The engine's package identity for the incumbent agent. prompt_hash is the whole agent package (model,
    deployment, settings, tools and the prompt, tool and grader code), because an agent's prompt is all of it."""
    value = serving.package()
    grader = value["sources"][serving.GRADER.relative_to(ROOT).as_posix()]
    return {"model": serving.MODEL, "version": "2026-09-15", "prompt_hash": serving.digest(value),
            "reasoning_setting": serving.SETTINGS["reasoning_effort"], "adapter_id": None, "job_id": JOB,
            "hyperparameters": {k: v for k, v in serving.SETTINGS.items() if k != "reasoning_effort"},
            "grader_version": "repo_grader 2.0.0 sha256:" + grader}


def observations(summary, rows, repeats=REPEATS):
    """The engine's observations: one per episode, keyed by the development row's input identity."""
    if summary.get("split") != "development":
        raise ValueError("R0 needs a development summary, not " + str(summary.get("split")))
    if summary.get("package_sha256") != serving.digest(serving.package()):
        raise ValueError("The summary was scored with another package; score the current package first")
    identity = {row["id"]: input_identity(row) for row in rows}
    episodes = summary["episodes_detail"]
    content = {row["id"]: serving.digest(row) for row in rows}  # the scored row must be the contract's row (F834)
    changed = sorted({e["case_id"] for e in episodes if e["case_id"] in content and e.get("row_sha256") != content[e["case_id"]]})
    if changed:
        raise ValueError(f"{len(changed)} cases were scored on rows other than the contract's development rows "
                         f"(first: {changed[0]}); score the contract's split")
    ungraded = [e for e in episodes if e.get("outcome") in UNGRADED]
    if ungraded:
        raise ValueError(f"{len(ungraded)} episodes have no grade (first: {ungraded[0]['case_id']} "
                         f"{ungraded[0]['outcome']}); rerun them before recording R0")
    counts = {case: sorted(e["repeat_id"] for e in episodes if e["case_id"] == case) for case in identity}
    wrong = [case for case, seen in counts.items() if seen != list(range(repeats))]
    unknown = sorted({e["case_id"] for e in episodes} - set(identity))
    if wrong or unknown:
        raise ValueError(f"Every development case needs rollouts 0 to {repeats - 1} once: "
                         f"{len(wrong)} cases differ, unknown cases {unknown[:3]}")
    return [{"case_id": identity[e["case_id"]], "repeat_id": e["repeat_id"], "score": e["score"]} for e in episodes]


def arm(summary, rows, split_sha256, metric):
    return {"package": incumbent_package(), "metric": metric, "split": "development", "split_sha256": split_sha256,
            "observations": observations(summary, rows)}


def record(summary_path, contract_path, policy_path, output, *, root=ROOT, attempt_id="r0-incumbent"):
    """Record R0 and G1 in the ledger at output. Returns the ledger row."""
    from fsi_ft.hillclimb import evaluate_baseline
    from fsi_ft.splits import verify_evaluation_policy
    root = Path(root)
    contract = json.loads(Path(contract_path).read_text(encoding="utf-8"))
    policy = verify_evaluation_policy(Path(policy_path).resolve(), contract, root=root)
    entry = contract["splits"]["development"]
    rows = [json.loads(line) for line in (root / entry["path"]).read_text(encoding="utf-8").splitlines() if line.strip()]
    summary = json.loads(Path(summary_path).read_text(encoding="utf-8"))
    config = {"attempt_id": attempt_id, "split_contract": contract, "evaluation_policy": str(Path(policy_path).resolve()),
              "incumbent": arm(summary, rows, entry["sha256"], policy["metric"]), "rft": True}
    row = evaluate_baseline(config, output, root=root)
    charts.render(output)  # F1021: this lane's labels on the engine's charts
    return row


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--contract", type=Path, required=True)
    parser.add_argument("--policy", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    row = record(args.summary, args.contract, args.policy, args.output)
    print(json.dumps({"attempt_id": row.get("attempt_id"), "G1": row.get("gates", {}).get("G1", {}).get("passed")}))


if __name__ == "__main__":
    main()
