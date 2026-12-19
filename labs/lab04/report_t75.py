"""Publish observed T75 results without implying a deployed base comparison."""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import hashlib
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "evidence/lab04"
DATA = ROOT / "data/packs/mai-code-repair"
AUTHORIZED_RUN_KEYS = {"t75", "t75-retry1"}


def read(path, default=None):
    return json.loads(Path(path).read_text(encoding="utf-8")) if Path(path).exists() else default


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write(path, text):
    Path(path).write_text(text, encoding="utf-8")


def wilson(passed, n):
    if n <= 0 or not 0 <= passed <= n:
        raise ValueError("Invalid binomial counts")
    z = 1.959963984540054
    p = passed / n
    center = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [max(0, center - half), min(1, center + half)]


def evaluations(run_folder):
    records = [json.loads(line) for line in (DATA / "test.jsonl").read_text(encoding="utf-8").splitlines()]
    result = {}
    for key in ("tuned", "frontier"):
        value = read(run_folder / (key + ".json"))
        if value is None:
            continue
        if (not value.get("complete") or value.get("dataset_sha256") != sha(DATA / "test.jsonl") or
                [row["id"] for row in value.get("rows", [])] != [row["id"] for row in records]):
            raise ValueError("Incomplete or mismatched frozen evaluation: " + key)
        cohorts = {}
        for cohort in ("all", "synthetic", "realistic"):
            rows = [row for row in value["rows"] if cohort == "all" or row["cohort"] == cohort]
            passed = sum(bool(row["pass_at_1"]) for row in rows)
            cohorts[cohort] = {"n": len(rows), "passed": passed, "pass_at_1": passed / len(rows),
                               "wilson_ci95": wilson(passed, len(rows)),
                               "request_errors": sum(row["status"] == "error" for row in rows)}
        result[key] = {"model": value["model"], "version": value.get("version"), "deployment": value["deployment"],
                       "cohorts": cohorts, "source": run_folder.name + "/" + key + ".json"}
    return result


def metric_row(label, value, cohort):
    if not value:
        return f"| {label} | {20 if cohort == 'all' else 10} | unavailable | unavailable | unavailable |"
    m = value["cohorts"][cohort]
    ci = " to ".join(f"{x:.1%}" for x in m["wilson_ci95"])
    return f"| {label} | {m['n']} | {m['passed']}/{m['n']} ({m['pass_at_1']:.1%}) | {ci} | {m['request_errors']} |"


def display_number(value, suffix="", places=4):
    return "UNREPORTED" if value is None else f"{value:.{places}f}{suffix}"


def build(run_key="t75"):
    if not isinstance(run_key, str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,24}", run_key):
        raise ValueError("Run key must be a short lowercase directory/name component")
    if run_key not in AUTHORIZED_RUN_KEYS:
        raise ValueError("The telemetry-only report is authorized only for t75 and t75-retry1")
    RUN = EVIDENCE / run_key
    now = datetime.now(UTC).isoformat(timespec="seconds")
    accepted = read(RUN / "training-submit.json", {}).get("response", {})
    job = read(RUN / "training-status.json", accepted)
    if not accepted.get("id") or not job.get("id"):
        raise ValueError("No accepted run to report")
    if job.get("id") != accepted.get("id") or job.get("created_at") != accepted.get("created_at"):
        raise ValueError("Status belongs to a different accepted job")
    write(RUN / "report-status.json", json.dumps(job, indent=2) + "\n")
    request = read(RUN / "training-request.json")
    if request.get("model", {}).get("model_id") != "MAI-Code-1.1-Flash":
        raise ValueError("The two-run no-base exception does not authorize a successor model report")
    telemetry = read(RUN / "telemetry.json", {})
    accounting = read(RUN / "accounting-summary.json", {})
    serving_accounting = read(RUN / "serving-accounting.json", {})
    serving = read(RUN / "serving-outcome.json", {"status": "pending_training", "job_id": job["id"]})
    for record in (telemetry, accounting, serving_accounting, serving):
        if record and record.get("job_id") != job["id"]:
            raise ValueError("Report evidence belongs to a different accepted job")
    if not (RUN / "serving-outcome.json").exists():
        write(RUN / "serving-outcome.json", json.dumps(serving, indent=2) + "\n")
    measured = evaluations(RUN)
    first = telemetry.get("first_validation")
    last = telemetry.get("final_observed_validation")
    latest = telemetry.get("last_observed_validation", last)
    first_label = f"{first['reward']:.6f}, step {first['step']}" if first else "not reported"
    last_label = f"{last['reward']:.6f}, step {last['step']}" if last else "not available: job or reward data incomplete"
    step0 = ("reported" if telemetry.get("step_zero_validation_reported") else
             "not reported in saved observations")
    billing = accounting.get("service_billing", {})
    billed_hours = billing.get("billed_job_hours")
    proxy_hours = accounting.get("training_timeline_estimate_job_hours")
    proxy_cost = accounting.get("training_timeline_estimate_usd")
    reported_cost = accounting.get("service_reported_duration_cost_estimate_usd")
    terminal = job["status"] in {"succeeded", "failed", "cancelled"}
    outcome_note = ""
    if job["status"] == "failed" and not job.get("fine_tuned_model"):
        error = str((job.get("error") or {}).get("message") or "No error message was returned.")
        error = " ".join(error.replace("`", "'").split())
        outcome_note = ("**This training attempt failed and returned no final model.** "
            f"Service error: `{error}` ([returned error]({run_key}/report-status.json), "
            f"[terminal events]({run_key}/training-events.json)). "
            "Any observed telemetry remains below. This is an unsuccessful run, not a completed quality comparison.")
    attempts = []
    for key in (["t75"] if run_key == "t75" else ["t75", run_key]):
        folder = EVIDENCE / key
        earlier_job = job if key == run_key else read(folder / "training-status.json", {})
        earlier_accounting = accounting if key == run_key else read(folder / "accounting-summary.json", {})
        if not earlier_job.get("id"):
            raise ValueError("The original T75 attempt must remain available beside its retry")
        if earlier_accounting and earlier_accounting.get("job_id") != earlier_job["id"]:
            raise ValueError("Attempt accounting belongs to a different job")
        attempts.append({"run_key": key, "job_id": earlier_job["id"], "status": earlier_job["status"],
                         "billed_job_hours": earlier_accounting.get("service_billing", {}).get("billed_job_hours"),
                         "fine_tuned_model": earlier_job.get("fine_tuned_model"),
                         "status_source": key + ("/report-status.json" if key == run_key else "/training-status.json"),
                         "accounting_source": key + "/accounting-summary.json"})
    attempt_rows = []
    for attempt in attempts:
        label = "First attempt" if attempt["run_key"] == "t75" else "Q34 corrected retry"
        model_result = "Returned" if attempt["fine_tuned_model"] else (
            "No final model" if attempt["status"] in {"succeeded", "failed", "cancelled"} else "Not yet reported")
        attempt_rows.append(f"| [{label}]({attempt['status_source']}) | `{attempt['job_id']}` | "
            f"{attempt['status']} | {display_number(attempt['billed_job_hours'], places=3)} | {model_result} |")
    attempt_history = ("## Attempts kept separately\n\n"
        "| Attempt | Job | Status | Service-reported billed hours | Final model |\n"
        "|---|---|---|---:|---|\n" + "\n".join(attempt_rows) +
        "\n\nReported hours are service usage evidence, not invoices. A failed attempt cannot establish completion cost.\n")
    correction_note = ""
    if run_key == "t75-retry1":
        original_request = read(EVIDENCE / "t75/training-request.json", {})
        payload_diff = read(RUN / "retry-payload-diff.json", {})
        retry_grader = (((payload_diff.get("outgoing_contract") or {}).get("method") or {})
                        .get("reinforcement") or {}).get("grader") or {}
        if retry_grader.get("pass_threshold") != 0.5:
            raise ValueError("Q34 retry needs the recorded outgoing pass_threshold of 0.5")
        if (not request.get("grader_source_sha256") or
                request["grader_source_sha256"] != original_request.get("grader_source_sha256")):
            raise ValueError("Q34 retry must preserve the first attempt's executable grader source")
        if any(request.get(field) != original_request.get(field)
               for field in ("model", "hyperparameters", "data_sha256", "prepared_sha256")):
            raise ValueError("Q34 retry must preserve the first attempt's model, settings and frozen data")
        correction_note = ("Q34 authorizes this one corrected retry with `pass_threshold = 0.5`. "
            "The executable revision 1.2.0 grader source is unchanged; the request hashes confirm that "
            f"([first request](t75/training-request.json), [retry request]({run_key}/training-request.json)). "
            "Training settings and frozen datasets remain fixed. This is a configuration correction, "
            f"not selection on frozen-test results ([exact payload difference]({run_key}/retry-payload-diff.json)).\n")
    cleanup = read(RUN / "artifact-cleanup.json", {})
    if cleanup and cleanup.get("job_id") != job["id"]:
        raise ValueError("Cleanup evidence belongs to a different accepted job")
    cleanup_note = (f"This run's uploaded files are archived and deleted ([cleanup]({run_key}/artifact-cleanup.json))."
                    if cleanup.get("status") == "complete" else
                    "This run's archive and cleanup are not yet recorded as complete.")
    serving_cost_note = (f"The [serving accounting]({run_key}/serving-accounting.json) distinguishes zero attempted "
                         "operations from missing token or hosting measurements."
                         if serving_accounting else "Serving accounting is not yet available for this run.")
    status = "measured_after_only" if serving.get("status") == "scored" else (
             "terminal_serving_unavailable" if terminal and serving.get("status") != "pending_training" else "in_progress")
    tables = []
    for cohort, title in (("all", "All 20 frozen tasks"), ("synthetic", "10 ordinary synthetic tasks"),
                          ("realistic", "10 realistic-style synthetic tasks")):
        tables.append(f"### {title}\n\n| Deployment result | n | Pass@1 | Wilson 95% interval | Request errors |\n|---|---:|---:|---|---:|\n" +
            metric_row("Final tuned model (after)", measured.get("tuned"), cohort) + "\n" +
            metric_row("Frontier reference (different model)", measured.get("frontier"), cohort))
    chart = f"\n![Observed service reward points]({run_key}/training.png)\n" if (RUN / "training.png").exists() else "\nNo reward chart is drawn without observed reward points.\n"
    scorecard = f"""# Lab 4: observed MAI results

Snapshot: {now}. Training status: **{job['status']}**. Serving: **{serving.get('status')}**.
[Accepted job]({run_key}/training-submit.json) · [status snapshot]({run_key}/report-status.json) · [serving receipt]({run_key}/serving-outcome.json).

{outcome_note}

{attempt_history}
{correction_note}

The base has **no deployed score**. Earlier serving attempts were rejected
([Global Standard response](base-arm-error.json), [Developer response](base-developer-arm-error.json)).
Only the two authorized T75 MAI1 attempts use first and final service validation telemetry in place of a deployed-base comparison.
It does not supply a paired base-versus-tuned test or a fine-tuning improvement claim.

## Service validation telemetry

Mean grader reward on **10 validation tasks**, including the edit penalty,
**not pass@1**. These tasks are separate from the 20 frozen deployed-model tests.
[Grader](../../labs/lab04/grader.py) · [saved telemetry]({run_key}/telemetry.json).

| Observation | Reported value |
|---|---|
| First validation reward | {first_label} |
| Final validation reward | {last_label} |
| Validation at service step 0 | {step0} |
| Paired 95% interval | Unavailable from aggregate rewards |
| Significance | No significance test possible from these aggregates |

The final job model is chosen without selecting on validation or frozen test scores.
No deployed untuned score is inferred even if a service step 0 is reported.
{chart}
## Frozen deployed-model results

The frontier is a different model used as a reference. Each result uses one
first response per case, the same frozen prompt and the hidden tests. Request
errors remain failed cases. Individual Wilson intervals describe each model's
pass rate; they are not paired fine-tuning-effect intervals.

{chr(10).join(tables)}

All cases, including the realistic-style subset, are synthetic and not human
gold ([data provenance](../../data/packs/mai-code-repair/README.md)). This small
workshop set does not establish an MVP quality bar.

Frozen test SHA-256: `{sha(DATA / 'test.jsonl')}`.

## Training cost and elapsed time

| Quantity for this 40-task run | Value |
|---|---|
| Training / validation / frozen test tasks | 40 / 10 / 20 |
| Service-reported trained tokens | {job.get('trained_tokens') if job.get('trained_tokens') is not None else 'UNREPORTED'} |
| Billed job-hours | {display_number(billed_hours)} |
| Training charge estimate from service-reported hours | {display_number(reported_cost, ' USD')} |
| Observed training-event interval, after explicit paired pauses | {display_number(proxy_hours, ' hours')} |
| Timeline-based estimate, not billing | {display_number(proxy_cost, ' USD') if billed_hours is None else 'Not used: service-reported billed hours are available'} |
| Actual invoice cost | UNVERIFIED |
| Authorized training allowance | USD 120; not a charge |
| Tuned hosting and test inference estimate | {display_number(serving_accounting.get('serving_estimate_usd'), ' USD')} |

RFT uses job-hours, not training tokens. Developer is USD 40/job-hour and Global
USD 80/job-hour in the [fresh retail receipt]({run_key}/pricing.json). Queue and
preprocessing are separate from billed training; see the
[billing guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management).
The [accounting summary]({run_key}/accounting-summary.json) retains actual event bounds,
missing billing fields and uncertainty. Use the [customer cost method](../../docs/labs/lab04-cost-model.md)
for larger datasets, including the added work from interval-1 validation.
{serving_cost_note} {cleanup_note}

## Sources

- [RFT guide](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Immutable request]({run_key}/training-request.json)
- [Telemetry and source hashes]({run_key}/telemetry.json)
- [Accounting and source hashes]({run_key}/accounting-summary.json)
- [Current MAI2 access check](t75/mai-code-2-probe.json)
"""
    write(EVIDENCE / "scorecard.md", scorecard)
    import mistune
    body = mistune.create_markdown(escape=True, plugins=["table"])(scorecard)
    page = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lab 4 observed MAI results</title><style>
body{font:17px/1.6 system-ui,sans-serif;color:#14273d;background:#f4f7fb;margin:0}
main{max-width:1100px;margin:30px auto;padding:36px 44px;background:white;border-radius:14px}
h1{font-size:34px;line-height:1.2}h2{margin-top:2em;border-bottom:2px solid #e1e9f3;padding-bottom:6px}h3{font-size:21px}
a{color:#075cab}table{border-collapse:collapse;width:100%;margin:18px 0;font-size:15px}th,td{padding:10px 12px;border:1px solid #d9e2ed;text-align:left}
th{background:#eaf1fa}img{max-width:100%;height:auto}code{overflow-wrap:anywhere}p,li{max-width:1000px}
@media(max-width:700px){main{padding:20px;margin:0}table{font-size:13px}th,td{padding:6px}}
</style><main>""" + body + "</main></html>"
    write(EVIDENCE / "scorecard.html", page)
    readme = f"""# Lab 4 evidence: MAI RFT and successor access

Current snapshot {now}: **{job['status']} training**, **{serving.get('status')} serving**.
Read the [scorecard](scorecard.md), [rendered report](scorecard.html) and
[manifest](manifest.json). Only `t75` and its Q34-authorized `t75-retry1` use the
exception to the unavailable deployed-base comparison. No base score or
fine-tuning improvement is implied.

{outcome_note}

{attempt_history}
{correction_note}

The accepted Developer job `{job['id']}` uses 40 training tasks and 10 validation
tasks, current grader revision 1.2.0, one epoch and evaluation interval 1.
All requested hyperparameters are in the [admission receipt]({run_key}/training-submit.json).
The prepared training messages use developer instead of system roles, following
the pinned MAI example; text, grader metadata and original corpus remain unchanged
([transformation and hashes]({run_key}/preparation.json)). The 20 frozen test tasks were
not uploaded. Ten of those are a realistic-style synthetic subset, not additional
examples and not human gold ([data pack](../../data/packs/mai-code-repair/README.md)).

## Read the three evidence sources separately

1. [Service validation rewards]({run_key}/telemetry.json): first and final mean grader
   reward on the 10 training-validation tasks, including the edit penalty.
   Record the actual step labels and whether step 0 exists. Aggregate rewards
   are not pass@1 and permit no paired significance test.
2. Final tuned deployment: frozen 20-task pass@1, when serving succeeds.
3. Frontier deployment: a different-model reference on those same 20 tasks.

The [serving outcome]({run_key}/serving-outcome.json) records GlobalStandard first and
any further advertised tuned SKU attempted. Owned serving must be removed after
scoring, with an independent expiry bound. See [resources](../RESOURCES.md) and
[spend](../SPEND.md). Billing fields remain unreported when the service omits them;
wall time is not substituted for billed job-hours
([accounting]({run_key}/accounting-summary.json), [billing guidance](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).
{cleanup_note}

The lead accepted the conservative bound in Q33: cancellation is requested at
service creation plus **170 minutes**, within an absolute **three-hour** limit.
The remaining ten minutes are a confirmation margin. Queue or preemption time
can consume this wall-clock allowance, leaving less actual training time; this
is not a measurement of billed job-hours ([execution guide](../../docs/labs/lab04.md),
[guard deadlines]({run_key}/guard-watch.json)). If the cap ends the job without a usable
model, tuned serving and its comparison remain unavailable. That outcome is not
a completed comparison or completed training result. Q34 authorizes one corrected
retry only; it does not authorize automatic repeats or a further attempt.

## What changed since T5

T5's admission job was immediately cancelled and its input files deleted.
The [historical V3 receipt](v3-developer-tier-wire.json) used an older grader;
the [current revision's runtime receipt](python-runtime-revision-1-2-0-grader-check.json)
is separate. Neither is a model quality result. Original deployment failures,
runtime checks and split audit remain available at their existing paths.
The historical [blocker](blocker.json) is superseded for training by T75's explicit
authorization, not by a claim that deployed-base access was granted.

The new account catalog reports MAI1 inference deprecation **2027-02-09**,
where the earlier snapshot reported **2026-12-09**. These are dated catalog
observations, not a proven reason for the older feature rejection
([current catalog](t75/catalog.json), [earlier catalog](base-catalog.json)).

## MAI-Code-2 switch

The six-hour, GET-only BuildCoordinator monitor is registered and running with `always`
enabled ([registration](t75/access-monitor-registration.json)). The current
[our test subscription probe](t75/mai-code-2-probe.json) and [secondary check](t75/secondary-access.json)
find no MAI-Code-2-Flash catalog entry. MAI feature-registration changes also
trigger a notice; quota and catalog visibility never prove deployment admission.
The monitor never deploys or requests access.

Change model ID, version and SFT/RFT in
[`model-config.json`](../../labs/lab04/model-config.json) only after the exact
method is verified. Use a fresh `--run-key` and preserve this run's evidence.
Restore the same-model baseline and full paired evidence requirement when a
successor base is deployable. Follow the concrete
[switch steps](../../docs/labs/lab04.md#switch-when-mai-code-2-flash-access-arrives).

## Sources

- [RFT guide](https://learn.microsoft.com/azure/foundry/openai/how-to/reinforcement-fine-tuning)
- [Cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
- [Customer cost method](../../docs/labs/lab04-cost-model.md)
- [Lab 4 execution guide](../../docs/labs/lab04.md)
- [Current scorecard](scorecard.md)
"""
    write(EVIDENCE / "README.md", readme)
    write(RUN / "README.md", f"# {run_key} run receipts\n\nRead the [current Lab 4 report](../scorecard.md) and [evidence index](../README.md).\n\n" +
          f"Accepted job: `{job['id']}`. Snapshot status: **{job['status']}** at {now}.\n" +
          "Service reward telemetry, deployed pass@1 and billing estimates are separate evidence sources.\n")
    old = read(EVIDENCE / "manifest.json", {})
    expected = old.get("expected_evaluation_contract")
    if not expected:
        raise ValueError("Preserve the existing frozen evaluation contract")
    inputs = {"test.jsonl": sha(DATA / "test.jsonl")}
    names = ["prices.json", "t75/catalog.json", "t75/mai-code-2-probe.json", "t75/secondary-access.json",
             "t75/access-monitor-registration.json"]
    for attempt in attempts:
        names.extend(attempt["run_key"] + "/" + name for name in (
            "report-status.json", "training-submit.json", "training-request.json",
            "training-events.json", "preparation.json", "telemetry.json", "accounting-summary.json", "pricing.json",
            "serving-accounting.json", "artifact-cleanup.json", "artifact-archive.json",
            "serving-outcome.json", "tuned.json", "frontier.json", "retry-payload-diff.json"))
        # The current status is rewritten by the independent guard. The report
        # already captured exactly the status it used in report-status.json.
        if attempt["run_key"] != run_key:
            names.append(attempt["run_key"] + "/training-status.json")
    for name in names:
        if (EVIDENCE / name).exists():
            inputs[name] = sha(EVIDENCE / name)
    manifest = {"schema_version": 2, "generated_at": now, "status": status, "task": "T75",
        "run_key": run_key, "attempts": attempts, "authorized_no_base_run_keys": sorted(AUTHORIZED_RUN_KEYS),
        "fixture": False, "human_gold": False, "n": 20, "cohorts": {"synthetic": 10, "realistic": 10},
        "expected_evaluation_contract": expected, "training_job": job["id"], "training_status": job["status"],
        "model_config": request["model"], "requested_hyperparameters": request["hyperparameters"],
        "data_sha256": request["data_sha256"], "prepared_sha256": request["prepared_sha256"],
        "grader_sha256": request["grader_sha256"], "service_telemetry": run_key + "/telemetry.json",
        "base": {"deployed": False, "score": None, "reason": "Earlier admitted-serving attempts rejected; only t75 and the Q34 corrected t75-retry1 authorize a telemetry-only reference."},
        "evaluations": measured, "paired_comparisons": None,
        "significance": "No paired base-versus-tuned significance test is possible.",
        "serving": serving, "accounting": accounting, "historical_admission": "v3-developer-tier-wire.json",
        "input_sha256": inputs, "artifacts_sha256": {name: sha(EVIDENCE / name) for name in
            ("README.md", "scorecard.md", "scorecard.html")}}
    write(EVIDENCE / "manifest.json", json.dumps(manifest, indent=2) + "\n")
    return {"run_key": run_key, "status": status, "job_status": job["status"], "evaluations": list(measured)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-key", default="t75", help="Authorized T75 attempt to publish")
    print(json.dumps(build(parser.parse_args().run_key)))
