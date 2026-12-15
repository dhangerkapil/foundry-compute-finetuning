"""MAI-2: Fine-tune MAI-Code-1.1-Flash with RFT (offline companion to the notebook).

Every function here reads committed evidence from the T79 run (main2) and the
frozen code-repair pack. Nothing signs in, calls a model or costs money. The
one billable step, submitting an RFT job, is shown as the committed request
only; the facilitator submits with labs/lab04/r2/run_r2.py.

    import mai02 as m
    rows = m.load_test_rows()
    base, tuned = m.regrade(0), m.regrade(19)
    m.paired_result(base, tuned)
"""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
R2 = ROOT / "labs" / "lab04" / "r2"
for path in (R2, ROOT / "harness"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import repo_grader  # noqa: E402
from calibrate import wilson  # noqa: E402
from fsi_ft.stats import mcnemar, paired_bootstrap  # noqa: E402

PACK = ROOT / "data" / "packs" / "mai-code-repair-r2"
EVIDENCE = ROOT / "evidence" / "lab04" / "t79"
MAIN2 = EVIDENCE / "main2"
REPLAY = EVIDENCE / "replay" / "main2"
FINAL_STEP = 19
MAX_COMPLETION_TOKENS = 16000


def _json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def load_test_rows():
    """The 40 frozen test tasks, checked byte for byte against the pack manifest's frozen hash."""
    raw = (REPLAY / "test.jsonl").read_bytes()
    expected = _json(PACK / "manifest.json")["frozen"]["files"]["test.jsonl"]
    if sha256(raw) != expected:
        raise ValueError("test.jsonl does not match the frozen hash " + expected)
    return [json.loads(line) for line in raw.decode("utf-8").splitlines()]


def _rows_by_id(rows=None):
    return {r["id"]: r for r in (rows or load_test_rows())}


def ticket(row):
    """The incident ticket: the part of the user message before the repository files."""
    user = next(m["content"] for m in row["messages"] if m["role"] == "user")
    return user.split("### FILE:")[0].strip()


def task_summary(row):
    return {"id": row["id"], "codebase": row["codebase"], "defects": int(row["n_bugs"]),
            "not_in_ticket": len(row.get("unreported_bug_ids") or []),
            "defect_classes": row["bug_classes"], "files": sorted(row["repo_files"]),
            "files_to_fix": row["files_touched"], "hidden_tests": len(row["hidden_tests"]),
            "failing_before_fix": int(row["failing_tests_before_fix"])}


def answer_text(files):
    """Files in the answer format the grader reads: '### FILE: path' and one fenced Python block each."""
    return "\n\n".join("### FILE: " + path + "\n```python\n" + body.rstrip("\n") + "\n```" for path, body in files.items())


def reference_answer(row):
    return answer_text(row["reference_patch"])


def unchanged_answer(row):
    """Return the files as they are: the defects stay, so hidden tests fail."""
    return answer_text({p: row["repo_files"][p] for p in row["files_touched"]})


def grade(text, row):
    """Grade one answer with the same bounded-interpreter grader the RFT job used (revision 2.0.0)."""
    result = repo_grader.evaluate(text, row)
    return {k: result.get(k) for k in ("outcome", "reward", "passed", "total", "files_changed", "error")}


def _answers(step):
    name = "step%d-outputs.jsonl" % step
    rows = [json.loads(line) for line in (REPLAY / name).read_text(encoding="utf-8").splitlines()]
    for r in rows:
        text = "\n".join(o.get("content") for o in (r["sample_output"] or [])
                         if isinstance(o, dict) and isinstance(o.get("content"), str))
        if sha256(text.encode("utf-8")) != r["answer_sha256"]:
            raise ValueError("answer hash mismatch in %s for %s" % (name, r["task_id"]))
        r["text"] = text
    return rows


def regrade(step, rows=None):
    """Grade the service's saved answers for one step (0 = base, 19 = final) on the frozen test tasks.

    Returns {task_id: result}, each result with the local reward, the service's own score and whether they match.
    """
    by_id = _rows_by_id(rows)
    answers = {a["task_id"]: a for a in _answers(step)}
    if set(answers) != set(by_id):
        raise ValueError("the saved answers do not cover exactly the frozen test tasks")
    out = {}
    for task_id in by_id:  # frozen file order, the order the committed scorecard used
        a = answers[task_id]
        local = grade(a["text"], by_id[task_id])
        service = a["service_score"]
        local["service_score"] = service
        local["match"] = service is not None and abs((local["reward"] or 0.0) - service) < 1e-6
        out[task_id] = local
    return out


def summary(results):
    passed = sum(r["outcome"] == "passed" for r in results.values())
    n = len(results)
    return {"passed": passed, "tasks": n, "pass_at_1": passed / n, "wilson95": wilson(passed, n),
            "outcomes": dict(Counter(r["outcome"] for r in results.values())),
            "mismatches_with_service": [t for t, r in results.items() if not r["match"]]}


def paired_result(base, tuned):
    """Paired comparison on the same tasks: bootstrap interval of tuned minus base pass@1, and exact McNemar."""
    if set(base) != set(tuned):
        raise ValueError("base and tuned must cover the same tasks")
    ids = list(base)  # the bootstrap resamples positions, so keep the frozen file order to reproduce the scorecard
    b = [int(base[i]["outcome"] == "passed") for i in ids]
    t = [int(tuned[i]["outcome"] == "passed") for i in ids]
    boot = paired_bootstrap(b, t)
    return {"difference": round(boot["difference"], 4), "ci95": [round(boot["ci_low"], 4), round(boot["ci_high"], 4)],
            "conclusion": boot["conclusion"], "mcnemar": mcnemar(b, t),
            "method": "%s, %d resamples, seed %d" % (boot["method"], boot["n_resamples"], boot["seed"])}


def reward_curve():
    """Mean validation reward per training step, as the service reported it (descriptive; no step is chosen)."""
    steps = _json(MAIN2 / "scorecard.json")["service"]["reward_by_step"]
    return {int(k): round(v, 4) for k, v in sorted(steps.items(), key=lambda kv: int(kv[0]))}


def plot_reward_curve(curve=None, path=None):
    import matplotlib
    if path:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    curve = curve or reward_curve()
    fig, ax = plt.subplots(figsize=(7, 3.2))
    ax.plot(list(curve), list(curve.values()), marker="o", color="#2b6cb0")
    ax.axhline(curve[0], color="#718096", linestyle="--", linewidth=1, label="Step 0 (base)")
    ax.set_xlabel("Training step")
    ax.set_ylabel("Mean reward, 40 test tasks")
    ax.set_ylim(0, 1)
    ax.legend(loc="upper right")
    ax.set_title("Service validation reward per step (main2)")
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=120)
        plt.close(fig)
    return fig


def serving_lessons():
    """How the deployed tuned model scored under each calling setting, read from the committed receipts."""
    card = _json(MAIN2 / "scorecard.json")
    parity = _json(MAIN2 / "parity" / "scorecard.json")
    calibrated = _json(MAIN2 / "parity" / "scorecard-calibrated.json")
    diagnosis = _json(MAIN2 / "parity" / "calibration-diagnosis.json")
    deployed = card["deployed"]["tuned"]
    return [
        {"setting": "role system, reasoning effort not sent", "split": "test", "passed": deployed["passed"],
         "tasks": deployed["items"], "outcomes": deployed["outcomes"], "use": "pre-registered deployed score (rule 6)"},
        {"setting": "role system, effort medium", "split": "test", "passed": parity["deployed"]["passed"],
         "tasks": parity["deployed"]["items"], "outcomes": parity["deployed"].get("outcomes"),
         "use": "post-hoc parity check, labelled"},
        {"setting": "2x2 grid of role and effort", "split": "calibration (5 tasks)", "decision": diagnosis["decision"],
         "use": "chooses the calling setting; never reads a test task"},
        {"setting": "role %s, effort %s" % (calibrated["message_role"], calibrated["reasoning_effort"]), "split": "test",
         "passed": calibrated["deployed"]["passed"], "tasks": calibrated["deployed"]["items"],
         "outcomes": calibrated["deployed"].get("outcomes"),
         "use": "one labelled rescoring; a different harness, so not a gain"},
    ]


def tuned_request(row, deployment, effort="low"):
    """The Chat Completions body for a tuned MAI-Code model: developer role, explicit effort, a token cap.

    Always check the response's finish_reason: 'length' with empty content means the model ran out of
    tokens while reasoning, not that it wrote a wrong repair.
    """
    messages = [dict(m, role="developer") if m["role"] == "system" else dict(m) for m in row["messages"]]
    return {"model": deployment, "messages": messages, "reasoning_effort": effort,
            "max_completion_tokens": MAX_COMPLETION_TOKENS}


def rft_request():
    """The committed main2 RFT request (dry run: nothing is submitted), with the grader it used."""
    request = _json(MAIN2 / "training-request.json")
    collect = _json(MAIN2 / "collect.json")
    return {"model": request["model"], "training_type": request["training_type"],
            "hyperparameters": request["hyperparameters"], "grader": "python (labs/lab04/r2/repo_grader.py)",
            "grader_source_sha256": request["grader_source_sha256"], "pass_threshold": request["pass_threshold"],
            "rows": {k: v["rows"] for k, v in request["preparation"].items()},
            "billed_hours": _billed_hours(collect)}


def _billed_hours(collect):
    text = json.dumps(collect)
    marker = "Training hours billed: "
    if marker not in text:
        return None
    return float(text.split(marker, 1)[1].split('"', 1)[0].rstrip("\\n. "))
