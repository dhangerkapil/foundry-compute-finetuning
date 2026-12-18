"""R1 for the MAI-3 hill-climb (T92): one Agent Optimizer candidate against the incumbent, on development.

A candidate is a file of instructions from an Agent Optimizer job, and
optionally its tool definitions. `serving.py baseline --instructions <file>
[--tools <tools.json>] --repeats 3` scores it on development with the same
deployment, settings, tool code and grader as R0; only the system prompt and
the tool descriptions can change. This module pairs that summary with the R0 summary and records the
attempt with `evaluate_attempt` (G1 to G5, rung `prompt`). G6 and G7 are not
evaluated here ([HILLCLIMB_API.md](../../docs/HILLCLIMB_API.md), step 4).

Measurements, from the two summaries only:
- G4. Schema validity is the share of graded episodes whose answer is in the
  required format (the grader found `### FILE:` blocks it could parse, so the
  outcome is not `no_files` or `unsupported_syntax`). Unhandled errors are
  request and harness errors in either arm. Content safety passes when no
  episode in either arm ended with `finish_reason` `content_filter` or a
  request refused by the content filter; that is the signal Chat Completions
  returns. Whether the MAI deployment ever sets it is UNVERIFIED. Escalation
  flags do not apply (frozen policy).
- G5. Cost per accepted repair is the candidate arm's tokens at the MAI rates,
  plus hosting for its episodes' time at the fixed 3 workers, divided by its
  full passes. Latency is the p95 episode time of each arm, as in the
  calibration.

    python labs/mai03/r1.py --incumbent evidence/v2/hc6/r0/development-<package>.json \
        --candidate evidence/v2/hc6/r1/development-<package>.json --instructions <file> [--tools <tools.json>]         --attempt-id r1-<name> \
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

import baseline  # noqa: E402
import charts  # noqa: E402
import serving  # noqa: E402
from fsi_ft.splits import input_identity  # noqa: E402

# MAI-Code-1.1-Flash fine-tuned, Global Standard, as recorded in evidence/SPEND.md from the Microsoft models price page
# (https://azure.microsoft.com/en-us/pricing/details/ai-foundry-models/microsoft/).
INPUT_USD, OUTPUT_USD, HOSTING_USD_PER_HOUR = 0.20 / 1e6, 1.20 / 1e6, 0.36
WORKERS = 3  # serving.py's fixed concurrency for R0 and every candidate
FORMAT_ERRORS = ("no_files", "unsupported_syntax")
FILTERED = ("content_filter", "ResponsibleAIPolicyViolation")


def candidate_observations(summary, rows, instructions, repeats=baseline.REPEATS, tools=None):
    """The candidate arm's observations, keyed by the frozen development row's input identity (the engine pairs
    arms by it). Each episode must have been scored on that row with only the system prompt replaced."""
    serving.use_instructions(instructions)
    serving.use_tools(tools)
    try:
        if summary.get("split") != "development":
            raise ValueError("R1 needs a development summary, not " + str(summary.get("split")))
        if summary.get("package_sha256") != serving.digest(serving.package()):
            raise ValueError("The summary was scored with other instructions or another package")
        changed = {row["id"]: {**row, "messages": [{**row["messages"][0], "content": instructions}] + row["messages"][1:]}
                   for row in rows}
        content = {case: serving.digest(row) for case, row in changed.items()}
    finally:
        serving.use_instructions(None)
        serving.use_tools(None)
    identity = {row["id"]: input_identity(row) for row in rows}
    episodes = summary["episodes_detail"]
    wrong_row = sorted({e["case_id"] for e in episodes if e.get("row_sha256") != content.get(e["case_id"])})
    if wrong_row:
        raise ValueError(f"{len(wrong_row)} cases were not scored on the contract's development rows with these "
                         f"instructions (first: {wrong_row[0]})")
    ungraded = [e for e in episodes if e.get("outcome") in baseline.UNGRADED]
    if ungraded:
        raise ValueError(f"{len(ungraded)} episodes have no grade; rerun them before recording R1")
    counts = {case: sorted(e["repeat_id"] for e in episodes if e["case_id"] == case) for case in identity}
    if any(seen != list(range(repeats)) for seen in counts.values()):
        raise ValueError(f"Every development case needs rollouts 0 to {repeats - 1} once")
    return [{"case_id": identity[e["case_id"]], "repeat_id": e["repeat_id"], "score": e["score"]} for e in episodes]


def candidate_package(instructions, tools=None):
    """The incumbent's package identity with the candidate's instructions and tools in its prompt hash."""
    serving.use_instructions(instructions)
    serving.use_tools(tools)
    try:
        return baseline.incumbent_package()
    finally:
        serving.use_instructions(None)
        serving.use_tools(None)


def _p95(summary):
    return summary.get("p95_episode_seconds")


def _filtered(episode):
    return episode.get("finish_reason") == "content_filter" or any(m in str(episode.get("error") or "") for m in FILTERED)


def measurements(incumbent, candidate):
    """G4 and G5 evidence from the two summaries (see the module docstring)."""
    def validity(summary):
        graded = [e for e in summary["episodes_detail"] if e.get("outcome") not in baseline.UNGRADED]
        return sum(e.get("outcome") not in FORMAT_ERRORS for e in graded) / len(graded)
    episodes = incumbent["episodes_detail"] + candidate["episodes_detail"]
    errors = sum(s.get("request_errors", 0) + s.get("harness_errors", 0) for s in (incumbent, candidate))
    accepted = candidate.get("full_passes") or 0
    seconds = sum(e.get("seconds") or 0 for e in candidate["episodes_detail"])
    cost = (candidate["prompt_tokens"] * INPUT_USD + candidate["completion_tokens"] * OUTPUT_USD
            + HOSTING_USD_PER_HOUR * seconds / WORKERS / 3600)
    return {"fsi": {"incumbent_schema_validity": validity(incumbent), "candidate_schema_validity": validity(candidate),
                    "unhandled_errors": errors, "content_safety_passed": not any(_filtered(e) for e in episodes)},
            "sla": {"cost_per_accepted_usd": round(cost / accepted, 4) if accepted else None,
                    "latency_p95_seconds": _p95(candidate), "incumbent_latency_p95_seconds": _p95(incumbent)}}


def record(incumbent_path, candidate_path, instructions_path, attempt_id, contract_path, policy_path, output, *,
           root=ROOT, tools_path=None):
    """Record one R1 attempt in the ledger at output. Returns the ledger row."""
    from fsi_ft.hillclimb import evaluate_attempt
    from fsi_ft.splits import verify_evaluation_policy
    root = Path(root)
    contract = json.loads(Path(contract_path).read_text(encoding="utf-8"))
    policy = verify_evaluation_policy(Path(policy_path).resolve(), contract, root=root)
    entry = contract["splits"]["development"]
    rows = [json.loads(line) for line in (root / entry["path"]).read_text(encoding="utf-8").splitlines() if line.strip()]
    incumbent = json.loads(Path(incumbent_path).read_text(encoding="utf-8"))
    candidate = json.loads(Path(candidate_path).read_text(encoding="utf-8"))
    instructions = Path(instructions_path).read_text(encoding="utf-8")
    tools = json.loads(Path(tools_path).read_text(encoding="utf-8")) if tools_path else None
    config = {"attempt_id": attempt_id, "split_contract": contract, "evaluation_policy": str(Path(policy_path).resolve()),
              "incumbent": baseline.arm(incumbent, rows, entry["sha256"], policy["metric"]),
              "candidate": {"package": candidate_package(instructions, tools), "metric": policy["metric"],
                            "split": "development", "split_sha256": entry["sha256"],
                            "observations": candidate_observations(candidate, rows, instructions, tools=tools)},
              "rung": "prompt", **measurements(incumbent, candidate)}
    row = evaluate_attempt(config, output, root=root)["attempt"]
    charts.render(output)  # F1021: this lane's labels on the engine's charts
    return row


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    for name in ("incumbent", "candidate", "instructions", "contract", "policy", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--tools", type=Path, help="the candidate's tools.json, if it rewrote tool descriptions")
    parser.add_argument("--attempt-id", required=True)
    args = parser.parse_args(argv)
    row = record(args.incumbent, args.candidate, args.instructions, args.attempt_id, args.contract, args.policy,
                 args.output, tools_path=args.tools)
    print(json.dumps({"attempt_id": row.get("attempt_id"), "decision": row.get("decision"),
                      "gates": {k: v.get("passed") for k, v in (row.get("gates") or {}).items()}}))


if __name__ == "__main__":
    main()
