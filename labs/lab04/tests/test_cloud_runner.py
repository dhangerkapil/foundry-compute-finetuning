"""Offline behavioral regressions; all service boundaries deny real networking."""
from dataclasses import replace
import copy
import importlib.util
import json
from pathlib import Path
import shutil
import socket
import sys
from types import SimpleNamespace

import pytest

import fsi_ft.clients
import fsi_ft.jobs
from fsi_ft.clients import ChatResult
from fsi_ft.config import Settings

ROOT=Path(__file__).resolve().parents[3]
SPEC=importlib.util.spec_from_file_location("mai_cloud_runner",ROOT/"labs/lab04/run_cloud.py")
RUNNER=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)


@pytest.fixture
def stub(tmp_path,monkeypatch):
    root=tmp_path/"repo"
    root.mkdir()
    monkeypatch.chdir(root)
    shutil.copytree(ROOT/"data/packs/mai-code-repair",root/"data/packs/mai-code-repair")
    (root/"labs/lab04").mkdir(parents=True)
    shutil.copyfile(ROOT/"labs/lab04/grader.py",root/"labs/lab04/grader.py")
    for key,value in {"ROOT":root,"DATA":root/"data/packs/mai-code-repair",
                      "LOCAL":root/"outputs/lab04","EVIDENCE":root/"evidence/lab04"}.items():
        monkeypatch.setattr(RUNNER,key,value)
    monkeypatch.setattr(RUNNER,"enabled",lambda:None)
    monkeypatch.setattr(RUNNER,"read_agentbus_status",lambda:{"state":"enabled"})
    settings=Settings(project_endpoint="https://example.services.ai.azure.com/api/projects/example-project",
                      openai_endpoint="https://example.openai.azure.com",subscription_id="test-subscription",
                      tenant_id="test-tenant",resource_group="test-rg",account_name="example",
                      project_name="example-project",location="eastus2",frontier_deployment="frontier-test")
    calls=[]
    clients=[]
    def forbidden(*args,**kwargs):
        raise AssertionError("Offline tests must not connect to a service")
    monkeypatch.setattr(socket.socket,"connect",forbidden)
    monkeypatch.setattr(socket,"create_connection",forbidden)
    class Client:
        def __init__(self):
            self.base_url=settings.openai_endpoint+"/openai/v1/"
            self.closed=False
        def with_options(self,**kwargs):
            self.base_url=kwargs.get("base_url",self.base_url)
            return self
        def close(self):
            self.closed=True
        def __enter__(self):
            return self
        def __exit__(self,*args):
            self.close()
    def client(*args,**kwargs):
        value=Client()
        clients.append(value)
        return value
    monkeypatch.setattr(fsi_ft.clients,"make_client",client)
    records=[json.loads(line) for line in (RUNNER.DATA/"test.jsonl").read_text().splitlines()]
    by_messages={RUNNER.digest(row["messages"]):row for row in records}
    def chat(settings,deployment,messages,**kwargs):
        calls.append({"deployment":deployment,"messages":messages,"kwargs":kwargs})
        row=by_messages[RUNNER.digest(messages)]
        return ChatResult(row["reference_code"],0.1,50,30,80,f"request-{len(calls)}")
    monkeypatch.setattr(fsi_ft.clients,"chat",chat)
    def args(**updates):
        values=dict(action="evaluate",key="base",name="fsi-lab04-base-test",model=RUNNER.MODEL,
                    version=RUNNER.VERSION,route="openai",limit=None,grader="python",score_model=None,attempt=1)
        values.update(updates)
        return SimpleNamespace(**values)
    return SimpleNamespace(root=root,settings=settings,calls=calls,clients=clients,args=args,
                           records=records,monkeypatch=monkeypatch,client=Client())


def test_smoke_then_full_preserves_first_response(stub):
    RUNNER.evaluate_live(stub.settings,None,stub.args(limit=2))
    smoke=json.loads((RUNNER.EVIDENCE/"base-smoke.json").read_text())
    RUNNER.evaluate_live(stub.settings,None,stub.args())
    full=json.loads((RUNNER.EVIDENCE/"base.json").read_text())
    assert len(stub.calls)==20
    assert [row["request_id"] for row in full["rows"][:2]]==[row["request_id"] for row in smoke["rows"]]
    assert full["complete"] is True
    assert len(full["rows"])==20


def test_repeat_scoring_and_grader_revision_reuse_raw_response(stub):
    RUNNER.evaluate_live(stub.settings,None,stub.args(limit=2))
    RUNNER.evaluate_live(stub.settings,None,stub.args(limit=2))
    assert len(stub.calls)==2
    grader=RUNNER.ROOT/"labs/lab04/grader.py"
    grader.write_text(grader.read_text()+"\n# grading revision\n")
    RUNNER.evaluate_live(stub.settings,None,stub.args(limit=2))
    assert len(stub.calls)==2
    saved=json.loads((RUNNER.EVIDENCE/"base-smoke.json").read_text())
    assert saved["grader_sha256"]==RUNNER.sha(grader)


@pytest.mark.parametrize("change",["model","version","deployment","route","endpoint","tenant","options"])
def test_cache_separates_model_serving_and_sampling_context(stub,change):
    RUNNER.evaluate_live(stub.settings,None,stub.args(limit=1))
    args=stub.args(limit=1)
    settings=stub.settings
    if change=="model":args.model="different-model"
    elif change=="version":args.version="different-version"
    elif change=="deployment":args.name="fsi-lab04-other-test"
    elif change=="route":args.route="mai"
    elif change=="endpoint":settings=replace(settings,openai_endpoint="https://second.openai.azure.com")
    elif change=="tenant":settings=replace(settings,tenant_id="other-tenant")
    else:stub.monkeypatch.setattr(RUNNER,"OPTIONS",{"max_completion_tokens":2048})
    RUNNER.evaluate_live(settings,None,args)
    assert len(stub.calls)==2


def test_changed_frozen_data_stops_before_inference(stub):
    path=RUNNER.DATA/"test.jsonl"
    path.write_text(path.read_text()+"\n")
    with pytest.raises(ValueError,match="hash mismatch"):
        RUNNER.evaluate_live(stub.settings,None,stub.args())
    assert stub.calls==[]


def test_service_failure_keeps_only_successful_first_responses_for_restart(stub):
    original=fsi_ft.clients.chat
    attempts=[]
    def failing(*args,**kwargs):
        attempts.append(1)
        if len(attempts)==2:
            raise TimeoutError("inference unavailable")
        return original(*args,**kwargs)
    stub.monkeypatch.setattr(fsi_ft.clients,"chat",failing)
    with pytest.raises(TimeoutError):
        RUNNER.evaluate_live(stub.settings,None,stub.args())
    assert not (RUNNER.EVIDENCE/"base.json").exists()
    partial=json.loads((RUNNER.EVIDENCE/"base-partial.json").read_text())
    assert partial["complete"] is False and len(partial["rows"])==1
    assert stub.clients[-1].closed
    stub.monkeypatch.setattr(fsi_ft.clients,"chat",original)
    RUNNER.evaluate_live(stub.settings,None,stub.args())
    assert len(stub.calls)==20


@pytest.mark.parametrize("field,value",[
    ("complete",False),("dataset_sha256","wrong"),("model","wrong"),
    ("version","wrong"),("prompt_sha256","wrong"),("grader_sha256","wrong"),
    ("options",{"max_completion_tokens":1}),("sample_count",19),
])
def test_incompatible_baseline_prevents_any_training_upload(stub,field,value):
    RUNNER.evaluate_live(stub.settings,None,stub.args())
    path=RUNNER.EVIDENCE/"base.json"
    baseline=json.loads(path.read_text())
    baseline[field]=value
    path.write_text(json.dumps(baseline))
    def forbidden_upload(*args,**kwargs):
        raise AssertionError("invalid baseline reached paid work")
    stub.monkeypatch.setattr(fsi_ft.jobs,"upload_file",forbidden_upload)
    with pytest.raises(ValueError):
        RUNNER.submit_live(stub.settings,None,stub.args(action="train"))


def test_missing_baseline_prevents_any_training_upload(stub):
    stub.monkeypatch.setattr(fsi_ft.jobs,"upload_file",lambda *a,**kw:pytest.fail("upload before baseline"))
    with pytest.raises((ValueError,FileNotFoundError)):
        RUNNER.submit_live(stub.settings,None,stub.args(action="train"))


def test_score_grader_has_contract_and_current_sdk_fields():
    from openai.types.graders.score_model_grader_param import ScoreModelGraderParam
    grader=RUNNER.score_grader("verified-model")
    assert set(grader)<=set(ScoreModelGraderParam.__annotations__)
    prompt="\n".join(item["content"] for item in grader["input"])
    assert "{{item.contract}}" in prompt
    assert "{{item.hidden_tests}}" in prompt
    assert "{{sample.output_text}}" in prompt
    assert "{{item.reference_code}}" in prompt
    with pytest.raises(ValueError):
        RUNNER.score_grader("")


class Clock:
    def __init__(self,now=20000):
        self.now=now
        self.sleeps=[]
    def time(self):return self.now
    def monotonic(self):return self.now
    def sleep(self,seconds):
        self.sleeps.append(seconds)
        self.now+=seconds


def status_failure(kind):
    if kind == "timeout":
        return TimeoutError("status GET unavailable")
    import httpx
    from openai import APIStatusError
    return APIStatusError("status GET unavailable", response=httpx.Response(
        int(kind), request=httpx.Request("GET", "https://example.invalid/jobs/owned")), body={})


def monitor_sequence(stub, clock, sequence):
    """Run only fake lookups/cancellation; fail if the sequence is over-polled."""
    stub.monkeypatch.setattr(RUNNER,"time",clock)
    values=iter(sequence)
    calls=[]
    def get(*args,**kwargs):
        calls.append(("get",clock.time()))
        value=next(values)
        if isinstance(value,BaseException):raise value
        return copy.deepcopy(value)
    def cancel(settings,job_id,**kwargs):
        calls.append(("cancel",clock.time()))
        return {"id":job_id,"status":"cancelled"}
    stub.monkeypatch.setattr(fsi_ft.jobs,"get_job",get)
    stub.monkeypatch.setattr(fsi_ft.jobs,"cancel_job",cancel)
    stub.monkeypatch.setattr(fsi_ft.jobs,"list_events",lambda *a,**kw:[])
    stub.monkeypatch.setattr(fsi_ft.jobs,"list_checkpoints",lambda *a,**kw:[])
    return calls


@pytest.mark.parametrize("kind",["timeout","429","503"])
@pytest.mark.parametrize("initial",[True,False])
def test_monitor_recovers_from_one_transient_status_failure_without_cancelling(stub,kind,initial):
    running={"id":"ftjob-owned","status":"running","created_at":20000}
    terminal={**running,"status":"succeeded"}
    sequence=([status_failure(kind),running,terminal] if initial else
              [running,status_failure(kind),terminal])
    clock=Clock()
    calls=monitor_sequence(stub,clock,sequence)
    assert RUNNER.monitor_live(stub.settings,stub.client,"ftjob-owned")["status"]=="succeeded"
    assert all(op=="get" for op,_ in calls)
    assert clock.sleeps==([5,30] if initial else [30,5])
    errors=json.loads((RUNNER.EVIDENCE/"training-status-errors.json").read_text())["errors"]
    assert len(errors)==1 and errors[0]["consecutive_failures"]==1


def test_monitor_cancels_after_five_consecutive_transient_lookup_failures(stub):
    clock=Clock()
    calls=monitor_sequence(stub,clock,[status_failure("timeout") for _ in range(5)])
    with pytest.raises(RuntimeError,match="5 consecutive"):
        RUNNER.monitor_live(stub.settings,stub.client,"ftjob-owned")
    assert [op for op,_ in calls]==["get"]*5+["cancel"]
    assert clock.sleeps==[5,10,20,40]
    errors=json.loads((RUNNER.EVIDENCE/"training-status-errors.json").read_text())["errors"]
    assert [row["consecutive_failures"] for row in errors]==[1,2,3,4,5]


def test_successful_lookup_resets_the_transient_failure_threshold(stub):
    running={"id":"ftjob-owned","status":"running","created_at":20000}
    failures=lambda:[status_failure("429") for _ in range(4)]
    calls=monitor_sequence(stub,Clock(),failures()+[running]+failures()+[{**running,"status":"succeeded"}])
    assert RUNNER.monitor_live(stub.settings,stub.client,"ftjob-owned")["status"]=="succeeded"
    assert all(op=="get" for op,_ in calls)
    errors=json.loads((RUNNER.EVIDENCE/"training-status-errors.json").read_text())["errors"]
    assert [row["consecutive_failures"] for row in errors]==[1,2,3,4]*2


def test_monitor_retry_backoff_cannot_extend_the_original_deadline(stub):
    clock=Clock(now=10460)
    calls=monitor_sequence(stub,clock,[{"id":"ftjob-owned","status":"running","created_at":0},
        status_failure("timeout"),status_failure("503")])
    assert RUNNER.monitor_live(stub.settings,stub.client,"ftjob-owned")["status"]=="cancelled"
    assert clock.sleeps==[30,5,5]
    assert calls[-1]==("cancel",10500)


@pytest.mark.parametrize("returncode,output,expected",[
    (0,"enabled\n","enabled"),(1,"not enabled\n","disabled"),
    (1,"Traceback: runtime error","unknown"),(2,"not enabled","unknown"),
    (0,"not enabled","unknown"),(0,"unexpected output","unknown"),
])
def test_agentbus_status_distinguishes_disable_from_cli_failure(monkeypatch,tmp_path,returncode,output,expected):
    (tmp_path/".agents/coord").mkdir(parents=True)
    monkeypatch.setattr(RUNNER,"ROOT",tmp_path)
    monkeypatch.setattr(RUNNER,"agentbus_command",lambda:"coordinator-stub")
    monkeypatch.setattr(RUNNER.subprocess,"run",lambda *a,**kw:SimpleNamespace(returncode=returncode,stdout=output))
    assert RUNNER.read_agentbus_status()["state"]==expected


@pytest.mark.parametrize("failure",[OSError("CLI unavailable"),RUNNER.subprocess.TimeoutExpired("coordinator",10)])
def test_agentbus_cli_exceptions_are_unknown_not_disabled(monkeypatch,tmp_path,failure):
    (tmp_path/".agents/coord").mkdir(parents=True)
    monkeypatch.setattr(RUNNER,"ROOT",tmp_path)
    monkeypatch.setattr(RUNNER,"agentbus_command",lambda:"coordinator-stub")
    def fail(*args,**kwargs):raise failure
    monkeypatch.setattr(RUNNER.subprocess,"run",fail)
    assert RUNNER.read_agentbus_status()=={"state":"unknown","error_type":type(failure).__name__}


def disable_receipt(action):
    """The published tests can have different tool labels from a hash-bound runner."""
    path, = RUNNER.EVIDENCE.glob(f"{action}-*-checks.json")
    receipt = json.loads(path.read_text(encoding="utf-8"))
    assert receipt["observations"]
    return receipt


def test_disable_confirmation_requires_two_consecutive_known_disabled_checks(stub):
    statuses=iter(["disabled","unknown","disabled","enabled","disabled","disabled"])
    stub.monkeypatch.setattr(RUNNER,"read_agentbus_status",lambda:{"state":next(statuses)})
    check=RUNNER.AgentBusDisableCheck(stub.settings,"test","ftjob-owned")
    assert [check() for _ in range(6)]==[False]*5+[True]
    receipt=disable_receipt("test")
    assert receipt["job_id"]=="ftjob-owned"
    assert [row["consecutive_disabled"] for row in receipt["observations"]]==[1,0,1,1,2]


@pytest.mark.parametrize("state",["unknown","disabled"])
def test_one_failed_or_disabled_cli_check_does_not_cancel_monitor(stub,state):
    running={"id":"ftjob-owned","status":"running","created_at":20000}
    calls=monitor_sequence(stub,Clock(),[running,{**running,"status":"succeeded"}])
    statuses=iter([state,"enabled"])
    stub.monkeypatch.setattr(RUNNER,"read_agentbus_status",lambda:{"state":next(statuses)})
    assert RUNNER.monitor_live(stub.settings,stub.client,"ftjob-owned")["status"]=="succeeded"
    assert all(op=="get" for op,_ in calls)
    assert [row["state"] for row in disable_receipt("monitor")["observations"]]==[state]


def watchdog_journal(stub, *, state=None, started=20000, deadline=30500, previous_attempt=0):
    folder=RUNNER.LOCAL/"submissions/test"
    folder.mkdir(parents=True)
    journal=folder/"job.json"
    if state is not None:journal.write_text(json.dumps(state))
    (folder/"watchdog-intent.json").write_text(json.dumps({"generation":"new-generation",
        "started":started,"deadline":deadline,"previous_attempt":previous_attempt}))
    stub.monkeypatch.setattr(RUNNER,"live_client",lambda *a,**kw:stub.client)
    return journal


@pytest.mark.parametrize("action",["monitor","watchdog"])
def test_confirmed_agentbus_disable_cancels_the_owned_job(stub,action):
    running={"id":"ftjob-owned","status":"running","created_at":20000}
    calls=monitor_sequence(stub,Clock(),[running])
    stub.monkeypatch.setattr(RUNNER,"read_agentbus_status",lambda:{"state":"disabled"})
    if action=="monitor":
        result=RUNNER.monitor_live(stub.settings,stub.client,"ftjob-owned")
    else:
        journal=watchdog_journal(stub,state={"status":"recorded","response":running})
        result=RUNNER.watchdog_live(stub.settings,None,journal,"openai")
    assert result["status"]=="cancelled"
    assert [op for op,_ in calls]==["get","cancel"]
    receipt=json.loads((RUNNER.EVIDENCE/"training-cap-cancel.json").read_text())
    assert "confirmed twice" in receipt["reason"]
    checks=disable_receipt(action)
    assert [row["consecutive_disabled"] for row in checks["observations"]]==[1,2]


@pytest.mark.parametrize("action",["monitor","watchdog"])
def test_persistent_agentbus_cli_failure_still_enforces_the_deadline(stub,action):
    running={"id":"ftjob-owned","status":"running","created_at":0}
    clock=Clock(now=10490)
    calls=monitor_sequence(stub,clock,[running])
    stub.monkeypatch.setattr(RUNNER,"read_agentbus_status",lambda:{"state":"unknown","returncode":2})
    if action=="monitor":
        result=RUNNER.monitor_live(stub.settings,stub.client,"ftjob-owned")
    else:
        journal=watchdog_journal(stub,state={"status":"recorded","response":running},started=10400,deadline=10500)
        result=RUNNER.watchdog_live(stub.settings,None,journal,"openai")
    assert result["status"]=="cancelled"
    assert [op for op,_ in calls]==["get","cancel"]
    assert 10500<=calls[-1][1]<=10505
    assert all(row["state"]=="unknown" for row in disable_receipt(action)["observations"])


@pytest.mark.parametrize("failure",["missing_timestamp","interrupted"])
def test_monitor_failure_attempts_cancellation_before_propagating(stub,failure):
    clock=Clock()
    stub.monkeypatch.setattr(RUNNER,"time",clock)
    calls=[]
    def get(*args,**kwargs):
        if failure=="interrupted":raise KeyboardInterrupt()
        return {"id":"ftjob-owned","status":"running"}
    def cancel(settings,job_id,**kwargs):
        calls.append(job_id)
        return {"id":job_id,"status":"cancelled"}
    stub.monkeypatch.setattr(fsi_ft.jobs,"get_job",get)
    stub.monkeypatch.setattr(fsi_ft.jobs,"cancel_job",cancel)
    with pytest.raises((ValueError,KeyboardInterrupt)):
        RUNNER.monitor_live(stub.settings,stub.client,"ftjob-owned")
    assert calls==["ftjob-owned"]
    assert json.loads((RUNNER.EVIDENCE/"training-cap-cancel.json").read_text())["reason"]=="monitor interrupted or failed"


def test_restarted_monitor_enforces_original_creation_deadline(stub):
    clock=Clock(now=20000)
    stub.monkeypatch.setattr(RUNNER,"time",clock)
    state={"id":"ftjob-owned","status":"running","created_at":1000}
    cancelled=[]
    stub.monkeypatch.setattr(fsi_ft.jobs,"get_job",lambda *a,**kw:copy.deepcopy(state))
    def cancel(settings,job_id,**kwargs):
        cancelled.append(clock.time())
        state["status"]="cancelled"
        return copy.deepcopy(state)
    stub.monkeypatch.setattr(fsi_ft.jobs,"cancel_job",cancel)
    stub.monkeypatch.setattr(fsi_ft.jobs,"list_events",lambda *a,**kw:[])
    stub.monkeypatch.setattr(fsi_ft.jobs,"list_checkpoints",lambda *a,**kw:[])
    assert RUNNER.monitor_live(stub.settings,stub.client,"ftjob-owned")["status"]=="cancelled"
    assert cancelled==[20000]
    assert clock.sleeps==[]


def test_terminal_telemetry_failure_does_not_restart_or_cancel_training(stub):
    stub.monkeypatch.setattr(fsi_ft.jobs,"get_job",lambda *a,**kw:{"id":"ftjob-owned","status":"succeeded","created_at":1000})
    def fail(*args,**kwargs):raise TimeoutError("event download unavailable")
    stub.monkeypatch.setattr(fsi_ft.jobs,"list_events",fail)
    stub.monkeypatch.setattr(fsi_ft.jobs,"cancel_job",lambda *a,**kw:pytest.fail("completed training cancelled"))
    assert RUNNER.monitor_live(stub.settings,stub.client,"ftjob-owned")["status"]=="succeeded"


def test_cancellation_attempts_are_bounded_and_uncertainty_is_reported(stub):
    clock=Clock()
    stub.monkeypatch.setattr(RUNNER,"time",clock)
    calls=[]
    def fail(settings,job_id,**kwargs):
        calls.append(("cancel",job_id))
        raise TimeoutError("cancel response unavailable")
    def get(settings,job_id,**kwargs):
        calls.append(("get",job_id))
        raise TimeoutError("status response unavailable")
    stub.monkeypatch.setattr(fsi_ft.jobs,"cancel_job",fail)
    stub.monkeypatch.setattr(fsi_ft.jobs,"get_job",get)
    with pytest.raises(RuntimeError,match="unconfirmed"):
        RUNNER.cancellation(stub.settings,stub.client,"ftjob-owned","test deadline")
    assert 1<=len(calls)<=12
    assert set(job for op,job in calls)=={"ftjob-owned"}
    assert sum(op=="cancel" for op,job in calls)<=3
    receipt=json.loads((RUNNER.EVIDENCE/"training-cap-cancel.json").read_text())
    assert len(receipt["attempts"])==len(calls)
    assert all(item["type"]=="TimeoutError" for item in receipt["attempts"])
    assert sum(clock.sleeps)<=180


def test_watchdog_cancels_known_job_at_deadline_even_when_status_get_is_down(stub):
    clock=Clock(now=100)
    stub.monkeypatch.setattr(RUNNER,"time",clock)
    folder=RUNNER.LOCAL/"submissions/test"
    folder.mkdir(parents=True)
    journal=folder/"job.json"
    journal.write_text(json.dumps({"status":"recorded","response":{"id":"ftjob-owned"}}))
    (folder/"watchdog-intent.json").write_text(json.dumps({"generation":"test-generation","started":0,"deadline":50}))
    stub.monkeypatch.setattr(RUNNER,"live_client",lambda *a,**kw:stub.client)
    lookups=[]
    def get(*args,**kwargs):
        lookups.append(1)
        raise TimeoutError("status endpoint unavailable")
    cancels=[]
    def cancel(settings,client,job_id,reason):
        cancels.append(job_id)
        return {"id":job_id,"status":"cancelled"}
    stub.monkeypatch.setattr(fsi_ft.jobs,"get_job",get)
    stub.monkeypatch.setattr(RUNNER,"cancellation",cancel)
    assert RUNNER.watchdog_live(stub.settings,None,journal,"openai")["status"]=="cancelled"
    assert cancels==["ftjob-owned"]
    assert lookups==[]


def test_watchdog_rejects_journal_outside_own_submission_folder(stub):
    with pytest.raises(ValueError,match="this lab"):
        RUNNER.watchdog_live(stub.settings,None,stub.root/"other/job.json","openai")


@pytest.mark.parametrize("lookup_fails",[False,True])
def test_restarted_watchdog_uses_old_service_creation_deadline(stub,lookup_fails):
    clock=Clock(now=20000)
    stub.monkeypatch.setattr(RUNNER,"time",clock)
    folder=RUNNER.LOCAL/"submissions/test"
    folder.mkdir(parents=True)
    journal=folder/"job.json"
    journal.write_text(json.dumps({"status":"recorded","response":{"id":"ftjob-owned","created_at":1000}}))
    (folder/"watchdog-intent.json").write_text(json.dumps({"generation":"new-generation","started":19900,"deadline":30400}))
    stub.monkeypatch.setattr(RUNNER,"live_client",lambda *a,**kw:stub.client)
    def get(*args,**kwargs):
        if lookup_fails:raise TimeoutError("status GET unavailable")
        return {"id":"ftjob-owned","status":"running","created_at":1000}
    stub.monkeypatch.setattr(fsi_ft.jobs,"get_job",get)
    cancels=[]
    def cancel(settings,client,job_id,reason):
        cancels.append((job_id,clock.time()))
        return {"id":job_id,"status":"cancelled"}
    stub.monkeypatch.setattr(RUNNER,"cancellation",cancel)
    assert RUNNER.watchdog_live(stub.settings,None,journal,"openai")["status"]=="cancelled"
    assert cancels==[("ftjob-owned",20000)]
    assert clock.sleeps==[]


def test_monitor_command_uses_requested_service_route(stub):
    import azure.identity
    stub.monkeypatch.setattr(Settings,"load",classmethod(lambda cls:stub.settings))
    stub.monkeypatch.setattr(azure.identity,"AzureCliCredential",lambda **kw:object())
    stub.monkeypatch.setattr(sys,"argv",["run_cloud.py","monitor","--job-id","ftjob-owned","--route","project"])
    routes=[]
    def client(settings,credential,route="openai",**kwargs):
        routes.append(route)
        return stub.client
    stub.monkeypatch.setattr(RUNNER,"live_client",client)
    stub.monkeypatch.setattr(RUNNER,"monitor_live",lambda *a,**kw:{"status":"cancelled"})
    assert RUNNER.main()==0
    assert routes==["project"]


def test_watchdog_is_ready_before_full_training_post(stub):
    RUNNER.evaluate_live(stub.settings,None,stub.args())
    sequence=[]
    def upload(settings,path,**kwargs):
        sequence.append("upload")
        return {"id":"file-"+Path(path).stem}
    def guard(folder,route):
        sequence.append("watchdog-ready")
        return {"generation":"test","heartbeat":1}
    def submit(*args,**kwargs):
        assert "watchdog-ready" in sequence
        sequence.append("paid-post")
        return {"id":"ftjob-owned","status":"pending"}
    stub.monkeypatch.setattr(fsi_ft.jobs,"upload_file",upload)
    stub.monkeypatch.setattr(RUNNER,"start_watchdog",guard)
    stub.monkeypatch.setattr(fsi_ft.jobs,"submit_rft",submit)
    stub.monkeypatch.setattr(RUNNER,"monitor_live",lambda *a,**kw:{"status":"cancelled"})
    RUNNER.submit_live(stub.settings,None,stub.args(action="train"))
    assert sequence==["upload","upload","watchdog-ready","paid-post"]


def test_unready_watchdog_prevents_paid_training_post(stub):
    RUNNER.evaluate_live(stub.settings,None,stub.args())
    stub.monkeypatch.setattr(fsi_ft.jobs,"upload_file",lambda settings,path,**kw:{"id":"file-"+Path(path).stem})
    def unready(*args,**kwargs):raise TimeoutError("watchdog readiness unavailable")
    stub.monkeypatch.setattr(RUNNER,"start_watchdog",unready)
    stub.monkeypatch.setattr(fsi_ft.jobs,"submit_rft",lambda *a,**kw:pytest.fail("unprotected paid POST"))
    with pytest.raises(TimeoutError):
        RUNNER.submit_live(stub.settings,None,stub.args(action="train"))


def test_stale_watchdog_ready_receipt_does_not_authorize_new_post(stub):
    clock=Clock(now=100)
    stub.monkeypatch.setattr(RUNNER,"time",clock)
    stub.monkeypatch.setenv("LOCALAPPDATA",str(stub.root/"none"))
    stub.monkeypatch.setattr(RUNNER.shutil,"which",lambda name:"coordinator-stub")
    stub.monkeypatch.setattr(RUNNER.subprocess,"run",lambda *a,**kw:SimpleNamespace(stdout="registered J-stub"))
    folder=RUNNER.LOCAL/"submissions/test"
    folder.mkdir(parents=True)
    (folder/"watchdog-ready.json").write_text(json.dumps({"generation":"old-generation","heartbeat":100}))
    with pytest.raises(TimeoutError,match="readiness|confirm"):
        RUNNER.start_watchdog(folder,"openai")
    intent=json.loads((folder/"watchdog-intent.json").read_text())
    assert intent["generation"]!="old-generation"


@pytest.mark.parametrize("status",["rejected","not_sent"])
@pytest.mark.parametrize("legacy",[False,True])
def test_new_watchdog_generation_waits_past_stale_rejection_and_monitors_retry(stub,status,legacy):
    clock=Clock()
    stub.monkeypatch.setattr(RUNNER,"time",clock)
    previous={"status":status,**({} if legacy else {"attempt":3})}
    prior_attempt=0 if legacy else 3
    journal=watchdog_journal(stub,state=previous,previous_attempt=prior_attempt)
    ready=journal.with_name("watchdog-ready.json")
    observed=[]
    def sleep(seconds):
        state=json.loads(ready.read_text())
        observed.append(state)
        assert state["generation"]=="new-generation" and state["state"]=="watching"
        # Model the paid retry only after the readiness seen by its caller.
        journal.write_text(json.dumps({"status":"recorded","attempt":prior_attempt+1,
            "response":{"id":"ftjob-retry","created_at":20000}}))
        clock.now+=seconds
    stub.monkeypatch.setattr(clock,"sleep",sleep)
    lookups=[]
    def get(settings,job_id,**kwargs):
        lookups.append(job_id)
        return {"id":job_id,"status":"succeeded","created_at":20000}
    stub.monkeypatch.setattr(fsi_ft.jobs,"get_job",get)
    result=RUNNER.watchdog_live(stub.settings,None,journal,"openai")
    assert result["status"]=="succeeded"
    assert len(observed)==1 and lookups==["ftjob-retry"]
    assert json.loads(ready.read_text())["state"]=="stopped"


def test_stale_rejected_journal_without_new_attempt_waits_for_submission_timeout(stub):
    clock=Clock()
    stub.monkeypatch.setattr(RUNNER,"time",clock)
    journal=watchdog_journal(stub,state={"status":"rejected","attempt":1},previous_attempt=1)
    stub.monkeypatch.setattr(fsi_ft.jobs,"get_job",lambda *a,**kw:pytest.fail("no job to poll"))
    assert RUNNER.watchdog_live(stub.settings,None,journal,"openai")["status"]=="no submission appeared"
    assert sum(clock.sleeps)==600
    assert json.loads(journal.with_name("watchdog-ready.json").read_text())["state"]=="stopped"


@pytest.mark.parametrize("status",["rejected","not_sent"])
def test_watchdog_exits_only_on_rejection_from_a_new_attempt(stub,status):
    clock=Clock()
    stub.monkeypatch.setattr(RUNNER,"time",clock)
    journal=watchdog_journal(stub,state={"status":status,"attempt":2},previous_attempt=1)
    ready=journal.with_name("watchdog-ready.json")
    ready.write_text(json.dumps({"generation":"new-generation","state":"watching","heartbeat":clock.time()}))
    assert RUNNER.watchdog_live(stub.settings,None,journal,"openai")["status"]=="no accepted job"
    assert clock.sleeps==[]
    assert json.loads(ready.read_text())["state"]=="stopped"


@pytest.mark.parametrize("ready_state",["watching","stopped"])
def test_watchdog_start_records_prior_attempt_and_requires_active_readiness(stub,ready_state):
    clock=Clock()
    stub.monkeypatch.setattr(RUNNER,"time",clock)
    stub.monkeypatch.setattr(RUNNER,"agentbus_command",lambda:"coordinator-stub")
    folder=RUNNER.LOCAL/"submissions/test"
    folder.mkdir(parents=True)
    (folder/"job.json").write_text(json.dumps({"status":"rejected","attempt":7}))
    def launch(*args,**kwargs):
        intent=json.loads((folder/"watchdog-intent.json").read_text())
        assert intent["previous_attempt"]==7
        (folder/"watchdog-ready.json").write_text(json.dumps({"generation":intent["generation"],
            "state":ready_state,"heartbeat":clock.time()}))
        return SimpleNamespace(stdout="registered J-stub")
    stub.monkeypatch.setattr(RUNNER.subprocess,"run",launch)
    if ready_state=="watching":
        assert RUNNER.start_watchdog(folder,"openai")["state"]=="watching"
        assert clock.sleeps==[]
    else:
        with pytest.raises(TimeoutError,match="readiness"):
            RUNNER.start_watchdog(folder,"openai")


def cleanup_fixture(stub,routes=("openai","project"),job_status="rejected",file_status="recorded"):
    import hashlib
    import fsi_ft.cleanup
    ownership=[]
    operations=[]
    for index,route in enumerate(routes):
        folder=RUNNER.LOCAL/f"submissions/probe-{index}-{route}"
        folder.mkdir(parents=True)
        (folder/"context.json").write_text(json.dumps({"route":route}))
        (folder/"job.json").write_text(json.dumps({"status":job_status,"response":{"id":f"job-{index}"}}))
        (folder/"training.json").write_text(json.dumps({"status":file_status,
            "contract":{"endpoint_sha256":hashlib.sha256(stub.settings.openai_endpoint.encode()).hexdigest()},
            "response":{"id":f"file-{index}"}}))
        ownership.append(SimpleNamespace(name=f"file-{index}",type="file",owner_task="T5",status="created"))
    def client(settings,credential,route="openai",**kwargs):
        class ScopedClient:
            def __init__(self):
                self.files=SimpleNamespace(delete=self.delete)
            def delete(self,file_id):
                operations.append((route,file_id))
                return {"id":file_id,"deleted":True}
            def __enter__(self):return self
            def __exit__(self,*args):pass
        return ScopedClient()
    stub.monkeypatch.setattr(RUNNER,"live_client",client)
    stub.monkeypatch.setattr(fsi_ft.cleanup,"read_registry",lambda *a:ownership)
    stub.monkeypatch.setattr(fsi_ft.cleanup,"_mark",lambda path,item,status:setattr(item,"status",status))
    return ownership,operations


def test_input_cleanup_uses_original_route_for_each_file_and_marks_only_confirmed_deletion(stub):
    ownership,operations=cleanup_fixture(stub)
    result=RUNNER.cleanup_inputs(stub.settings,None)
    assert operations==[("openai","file-0"),("project","file-1")]
    assert [item["route"] for item in result["files"]]==["openai","project"]
    assert all(item.status=="deleted" for item in ownership)


@pytest.mark.parametrize("uncertainty",["pending-job","active-job","pending-upload","wrong-endpoint","not-owned"])
def test_input_cleanup_preserves_files_when_ownership_or_job_outcome_is_uncertain(stub,uncertainty):
    ownership,operations=cleanup_fixture(stub,routes=("project",),
        job_status="pending" if uncertainty=="pending-job" else "recorded" if uncertainty=="active-job" else "rejected",
        file_status="pending" if uncertainty=="pending-upload" else "recorded")
    if uncertainty=="active-job":
        stub.monkeypatch.setattr(fsi_ft.jobs,"get_job",lambda *a,**kw:{"id":"job-0","status":"running"})
    if uncertainty=="wrong-endpoint":
        path=RUNNER.LOCAL/"submissions/probe-0-project/training.json"
        document=json.loads(path.read_text())
        document["contract"]["endpoint_sha256"]="wrong-endpoint"
        path.write_text(json.dumps(document))
    if uncertainty=="not-owned":ownership.clear()
    with pytest.raises(RuntimeError):
        RUNNER.cleanup_inputs(stub.settings,None)
    assert operations==[]
    assert all(item.status=="created" for item in ownership)
