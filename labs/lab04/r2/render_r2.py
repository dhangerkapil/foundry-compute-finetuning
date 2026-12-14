"""Render the T79 scorecard as Markdown (read-only; no client).

Reads <run>/scorecard.json (score_r2.py report) and <run>/regrade.json and
writes <run>/scorecard.md. The primary result is the pre-registered paired
comparison of the service's Step 0 and final-step answers on the frozen test
tasks; deployed pass@1 and the frontier reference sit beside it, and T75's
round-1 result stays beside both, unchanged.

    render_r2.py --run main1
"""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
EVIDENCE = ROOT / "evidence" / "lab04" / "t79"


def pct(k, n):
    return str(k) + "/" + str(n) + " (" + format(100 * k / n, ".1f") + "%)" if n else "n/a"


def interval(pair):
    return format(100 * pair[0], ".1f") + "% to " + format(100 * pair[1], ".1f") + "%"


def points(value):
    return ("+" if value > 0 else "") + format(100 * value, ".1f") + " points"


def verdict(boot):
    if boot["significant"] and boot["difference"] > 0:
        return "**Improvement**: the 95% interval excludes zero."
    if boot["significant"]:
        return "**Regression**: the 95% interval excludes zero, below zero."
    return "**No significant difference**: the 95% interval includes zero."


def render(run, folder=None, out=None):
    folder = Path(folder) if folder else EVIDENCE / run
    card = json.loads((folder / "scorecard.json").read_text(encoding="utf-8"))
    regrade_path = folder / "regrade.json"
    regrade = json.loads(regrade_path.read_text(encoding="utf-8")) if regrade_path.exists() else None
    s, n = card["service"], card["items"]
    if not s.get("primary", True):
        raise SystemExit("scorecard is descriptive only (job " + str(s.get("job_status")) + "); no before/after page is rendered")
    boot, mc = s["paired_bootstrap"], s["mcnemar"]
    last = "Step " + str(s["final_step"])
    lines = [
        "# Lab 4 round 2: MAI-Code-1.1-Flash RFT on repository code repair (`" + run + "`)", "",
        "Snapshot: " + card["at"] + ". Generator " + card["generator_version"] + ", frozen test split of "
        + str(n) + " tasks (`test.jsonl` SHA-256 `" + card["test_sha256"][:16] + "...`). Rules fixed before "
        "training: [pre-registration](../" + run + "-preregistration.md).", "",
        "## Primary result: the same tasks before and after training", "",
        "The frozen test tasks are the RFT validation file, so the service answers each one with the base model "
        "at Step 0, before any training update, and with the tuned model at the final step. The same grader scores "
        "both. The final step is the evaluated model, chosen before training; no step was selected on these scores.", "",
        "| Model state | Tasks | Pass | Wilson 95% interval |", "|---|---:|---:|---|",
        "| Base, Step 0 (before training) | " + str(n) + " | " + pct(*s["step0_pass"]) + " | "
        + interval(s["step0_wilson95"]) + " |",
        "| Tuned, " + last + " (after training) | " + str(n) + " | " + pct(*s["final_pass"]) + " | "
        + interval(s["final_wilson95"]) + " |", "",
        "Paired difference (tuned minus base): " + points(boot["difference"]) + ", 95% paired bootstrap interval "
        + points(boot["ci_low"]) + " to " + points(boot["ci_high"]) + " (" + str(boot["n_resamples"])
        + " resamples, seed " + str(boot["seed"]) + "). Exact McNemar test: " + str(mc["tuned_only_correct"])
        + " tasks pass only after training, " + str(mc["base_only_correct"]) + " only before, p = "
        + format(mc["p_value"], ".3g") + ".", "",
        verdict(boot), "",
        "## Service mean reward (not pass@1)", "",
        "Mean grader reward on the same tasks, including the edit penalty. Descriptive only; no decision used it.", "",
        "| Step | Mean reward |", "|---|---:|"]
    for step, reward in sorted(((int(k), v) for k, v in s["reward_by_step"].items())):
        lines.append("| " + str(step) + " | " + format(reward, ".3f") + " |")
    lines += ["", "## Deployed models on the same tasks", "",
              "Each deployed result is one first response per task with the same prompt and hidden tests. Request "
              "errors count as failures. The frontier is a different model, shown as a reference.", "",
              "| Deployment | Pass@1 | Wilson 95% interval | Request errors |", "|---|---:|---|---:|"]
    for role, label in (("tuned", "Tuned model, deployed"), ("frontier", "Frontier reference (different model)")):
        d = card["deployed"].get(role)
        if d:
            lines.append("| " + label + " (`" + d["deployment"] + "`) | " + pct(d["passed"], d["items"]) + " | "
                         + interval(d["wilson95"]) + " | " + str(d.get("request_errors", 0)) + " |")
        else:
            lines.append("| " + label + " | not scored | | |")
    cross = card["deployed"].get("tuned_against_service_step0")
    if cross:
        b = cross["paired_bootstrap"]
        lines += ["", "Cross-harness check (deployed tuned answers against the service's Step 0 base answers, same "
                  "tasks and grader, different serving path): " + points(b["difference"]) + ", 95% interval "
                  + points(b["ci_low"]) + " to " + points(b["ci_high"]) + ". Secondary to the primary result."]
    if regrade:
        lines += ["", "## Why answers failed", "",
                  "A local regrade of the service's own answers splits failures into wrong repairs and answers "
                  "outside the stated Python subset ([regrade](regrade.json)).", "",
                  "| Step | Passed | Wrong repair | Outside the Python subset | Score mismatches |",
                  "|---|---:|---:|---:|---:|"]
        for name, step in regrade["steps"].items():
            o = step["outcomes"]
            lines.append("| " + name + " | " + str(o.get("passed", 0)) + " | " + str(o.get("incorrect", 0)) + " | "
                         + str(o.get("unsupported_syntax", 0)) + " | " + str(len(step["mismatches"])) + " |")
    lines += ["", "## By codebase and number of defects", "",
              "| Group | Base, Step 0 | Tuned, " + last + " |", "|---|---:|---:|"]
    for key, title in (("by_codebase", "Codebase "), ("by_n_bugs", "Defects: ")):
        for group, (k0, t0) in s["step0"][key].items():
            k1, _ = s["final"][key][group]
            lines.append("| " + title + group + " | " + str(k0) + "/" + str(t0) + " | " + str(k1) + "/" + str(t0) + " |")
    lines += ["", "## Round 1 beside it (T75, unchanged)", "",
              "Round 1 used single-function tasks. The base model already solved them: the service's validation "
              "reward was 0.896 at Step 0 and 0.799 after training, and both the tuned model and the frontier "
              "passed all 20 frozen tasks. When the base already solves the task, fine-tuning cannot show a gain "
              "and can even lower the reward ([round-1 scorecard](../../scorecard.md)).", "",
              "## Limits", "",
              "- The base side is the service's Step 0 answers, because MAI base inference is deprecated in this "
              "subscription ([catalog](../../base-catalog.json)).",
              "- " + str(n) + " tasks give wide intervals. Treat the result as a measured smoke test, not an MVP "
              "decision.",
              "- The test tasks were the RFT validation file, as the brief asks. Validation data is evaluated, not "
              "trained on, and no choice was made on it.",
              "- Synthetic codebases written for the workshop; see the [pack README](../../../../data/packs/"
              "mai-code-repair-r2/README.md).", "",
              "## Sources", "",
              "- [RFT guidance](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)",
              "- [Scorer](../../../../labs/lab04/r2/score_r2.py), [regrade](../../../../labs/lab04/r2/regrade_steps.py), "
              "[this renderer](../../../../labs/lab04/r2/render_r2.py)", ""]
    target = Path(out) if out else folder / "scorecard.md"
    target.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", default="main1")
    parser.add_argument("--folder", help="folder with scorecard.json (default evidence/lab04/t79/<run>)")
    parser.add_argument("--out")
    args = parser.parse_args()
    print(render(args.run, args.folder, args.out))


if __name__ == "__main__":
    main()
