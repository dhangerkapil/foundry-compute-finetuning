"""Recover archive/accounting after J648's unchanged stage-start deadline.

No training submission, deployment creation, scoring call or serving replay.
The existing cleanup module verifies archives and exact ownership before deletion.
"""
from pathlib import Path
import json
import os
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from labs.lab00.run_cloud import enabled, save, stamp
enabled()

from azure.identity import AzureCliCredential
from fsi_ft.config import Settings
from labs.lab04 import run_t75 as run
from labs.lab04 import cleanup_t75, finish_t75, summarize_t75, account_serving_t75, report_t75
from labs.lab04.run_cloud import resource_lock, sha

run.configure_run("t75-retry1")
os.chdir(ROOT)
settings = Settings.load()
if settings.azure_config_dir:
    os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
credential = run.CachedCredential(AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=45))

with resource_lock("recover-t75-retry1.lock"):
    enabled()
    previous = run.read(run.LOCAL / "completion.json")
    expected = {"run_key": run.RUN_KEY, "context_sha256": run.context(settings),
                "spec_sha256": sha(run.LOCAL / "spec.json")}
    assert previous["identity"] == expected
    assert previous["job_id"] == "ftjob-e2c79e98a86149efbf52a1795260b782"
    assert previous["status"] == "needs_reconciliation"
    assert previous["error"]["type"] == "NeedsReconciliation"
    assert set(previous["stages"]) == {"serving"}
    assert previous["stages"]["serving"]["status"] == "done"
    assert time.time() >= previous["finalization_deadline_epoch"]
    assert previous["exit_deployment_guard"]["status"] == "confirmed"
    assert not (ROOT / "outputs/lab04/complete-t75-retry1.lock").exists()
    outcome = run.read(run.PUBLIC / "serving-outcome.json")
    assert outcome["job_id"] == previous["job_id"] and outcome["status"] == "scored"
    assert outcome["tuned"]["items"] == outcome["frontier"]["items"] == 20
    assert all(row["status"] in {"deleted", "already_absent", "rejected"}
               for row in finish_t75.deployment_journal()["rows"])

    snapshot = run.PUBLIC / "completion-attempt-J648.json"
    original = (run.PUBLIC / "completion.json").read_bytes()
    if snapshot.exists():
        assert snapshot.read_bytes() == original
    else:
        snapshot.write_bytes(original)
    journal = run.LOCAL / "recovery-completion.json"
    state = run.read(journal) if journal.exists() else {
        "identity": expected, "job_id": previous["job_id"], "started_at": stamp(),
        "status": "in_progress", "stages": {},
        "preserved_completion": "completion-attempt-J648.json",
        "preserved_completion_sha256": sha(snapshot),
        "reason": "J648 completed serving and owned deployment deletion after its original stage-start deadline; later archive stages had not started.",
        "scope": "Archive and delete exact owned uploads and result file, then offline telemetry/accounting/report; no training, deployment creation or inference.",
        "deadline_policy": "Original completion journal and deadlines are unchanged. Late input cleanup is reported explicitly.",
    }
    assert state["identity"] == expected and state["preserved_completion_sha256"] == sha(snapshot)

    def persist():
        save(journal, state)
        run.receipt("recovery-completion.json", state, settings)

    def stage(name, operation):
        old = state["stages"].get(name)
        if old and old["status"] == "done":
            return
        if old:
            raise RuntimeError("Prior recovery stage requires reconciliation before replay: " + name)
        enabled()
        state["stages"][name] = {"status": "pending", "started_at": stamp()}
        persist()
        value = operation()
        if name == "artifacts":
            assert value["status"] == "complete"
        state["stages"][name].update(status="done", finished_at=stamp(),
                                    result_status=value.get("status", value.get("job_status")))
        persist()

    try:
        stage("artifacts", lambda: cleanup_t75.cleanup(settings, credential, execute=True))
        stage("telemetry", lambda: summarize_t75.summarize(run.PUBLIC))
        def accounting():
            value = account_serving_t75.build(ROOT, run.RUN_KEY)
            save(run.PUBLIC / "serving-accounting.json", value)
            return value
        stage("accounting", accounting)
        stage("report", lambda: report_t75.build(run_key=run.RUN_KEY))
        state.update(status="complete", completed_at=stamp())
    except (Exception, SystemExit) as exc:
        state.update(status="needs_reconciliation", error={"type": type(exc).__name__}, stopped_at=stamp())
        raise
    finally:
        persist()
    print(json.dumps({"status": state["status"], "job_id": state["job_id"], "stages": state["stages"]}))
