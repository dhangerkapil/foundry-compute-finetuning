"""AC10 comparators: the incumbent's agent with only the model changed, compared with R0 on development.

A comparator summary (`serving.py baseline --model code2|thinking1`) is paired with the R0 summary by development
case and rollout and compared with the engine's case-clustered paired bootstrap (`gates.paired_case_bootstrap`, the
interval the gates use). The comparison is descriptive: never a gate record, and the comparator's answers are never
training data (O1 rule 6). A difference counts only when its 95% interval excludes zero; otherwise it is "no
significant difference" (O1 rule 5).

It refuses a pair that is not like for like: another split, a package that differs in anything but the model (the
settings, tools and the prompt, tool and grader code must match R0's), different rows or rollouts, or an episode
without a grade.

    python labs/mai03/comparators.py --r0 evidence/v2/hc6/r0/development-48f5163fae6c78ca.json \\
        --summary evidence/v2/hc6/comparators/code2/development-<package>.json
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

import serving  # noqa: E402

SAME = ("settings", "tools", "sources")  # the package parts a comparator must share with R0: only the model changes
KEEP = ("model", "deployment", "label", "failure_rate", "full_passes", "outcomes", "finish_reasons", "tool_calls",
        "mean_turns", "prompt_tokens", "completion_tokens", "p95_episode_seconds", "request_errors", "episodes")


def observations(summary):
    """One engine observation per episode, keyed by the row's content hash and rollout; refuses ungraded episodes."""
    if summary.get("split") != "development":
        raise ValueError("a comparison needs development summaries, not " + str(summary.get("split")))
    ungraded = [e for e in summary["episodes_detail"]
                if e.get("outcome") in ("request_error", "stopped") + serving.DEFECTS]
    if ungraded:
        raise ValueError(f"{len(ungraded)} episodes have no grade (first: {ungraded[0]['case_id']} "
                         f"{ungraded[0]['outcome']}); rerun them first (cached episodes are reused)")
    return [{"case_id": e["row_sha256"], "repeat_id": e["repeat_id"], "score": e["score"]}
            for e in summary["episodes_detail"]]


def compare(r0, comparator, *, seed=42, n_resamples=10000):
    """The descriptive comparison of a comparator summary with R0 (both loaded JSON)."""
    from fsi_ft.gates import paired_case_bootstrap
    if comparator.get("model") == r0.get("model"):
        raise ValueError("the comparator runs R0's own model")
    changed = [k for k in SAME if (comparator.get("package") or {}).get(k) != (r0.get("package") or {}).get(k)]
    if changed:
        raise ValueError("the comparator's package differs from R0's in more than the model: " + ", ".join(changed))
    base, other = observations(r0), observations(comparator)
    interval = paired_case_bootstrap(base, other, seed=seed, n_resamples=n_resamples)
    verdict = ("higher than R0" if interval["ci_low"] > 0 else "lower than R0" if interval["ci_high"] < 0
               else "no significant difference")
    return {"kind": "descriptive comparator on development; never a gate record or training data",
            "r0": {k: r0.get(k) for k in KEEP}, "comparator": {k: comparator.get(k) for k in KEEP},
            "r0_package_sha256": r0.get("package_sha256"), "comparator_package_sha256": comparator.get("package_sha256"),
            "metric": "repair_reward (case mean over rollouts)", "paired_interval": interval, "verdict": verdict}


def row(result):
    """One markdown table row: model, mean and interval, difference and interval, verdict, failure rate, tokens."""
    i, c = result["paired_interval"], result["comparator"]
    return ("| %s | %.3f (%.3f to %.3f) | %+.3f (%+.3f to %+.3f) | %s | %.2f | %s / %s |"
            % (c["model"], i["candidate"]["mean"], i["candidate"]["ci_low"], i["candidate"]["ci_high"],
               i["difference"], i["ci_low"], i["ci_high"], result["verdict"], c["failure_rate"],
               format(c["prompt_tokens"], ","), format(c["completion_tokens"], ",")))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--r0", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--out", type=Path, help="default: comparison.json beside the comparator summary")
    args = parser.parse_args(argv)
    load = lambda path: json.loads(path.read_text(encoding="utf-8"))
    result = compare(load(args.r0), load(args.summary))
    result.update(r0_summary=args.r0.as_posix(), comparator_summary=args.summary.as_posix())
    out = args.out or args.summary.with_name("comparison.json")
    out.write_bytes((json.dumps(result, indent=1, ensure_ascii=False) + "\n").encode("utf-8"))
    print(row(result))


if __name__ == "__main__":
    main()
