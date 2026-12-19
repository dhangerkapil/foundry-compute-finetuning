"""Offline reference identity, deadline, split and descriptive-score checks."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from fsi_ft.clients import ChatResult
from labs.hc4 import references as ref, r0


def records_for(pack):
    gold = "label" if pack == "banking77" else {"code":["A"]} if pack.endswith("code") else {"amount":"10"}
    schema = ({"type":"string","enum":["label"]} if pack == "banking77" else
              {"type":"object","properties":{"code":{"type":"array","items":{"enum":["A"]}}},"required":["code"],"additionalProperties":False} if pack.endswith("code") else
              {"type":"object","properties":{"amount":{"type":"string"}},"required":["amount"],"additionalProperties":False})
    records = []
    for i in range(300):
        row = {"case_id":f"{pack}-{i:03}","gold":gold,"schema":schema,"subtask":"fixture",
               "messages":[{"role":"system","content":"Return the exact native answer."},
                           {"role":"user","content":f"{pack}-{i:03}"}]}
        row["binding_sha256"] = r0.canonical_hash(row)
        records.append(row)
    return records


@pytest.fixture
def workspace(tmp_path,monkeypatch):
    settings = SimpleNamespace(frontier_deployment="frontier-fixture",account_resource_id="/example/account",
        tenant_id="example-tenant",arm_api_version="2025-06-01",openai_endpoint="https://example.openai.azure.com")
    resource = {"name":settings.frontier_deployment,"id":settings.account_resource_id + "/deployments/" + settings.frontier_deployment,
                "properties":{"provisioningState":"Succeeded","model":{"name":"gpt-6-astra","version":"2026-09-03","format":"OpenAI"}},
                "sku":{"name":"GlobalStandard","capacity":1000},"systemData":{"createdAt":"2026-12-01T00:00:00Z"}}
    now = datetime(2026,12,15,0,0,tzinfo=UTC)
    observation = ref.identity_from_resource(resource,settings,checked_at=(now-timedelta(minutes=1)).isoformat())
    data = {pack:records_for(pack) for pack in r0.PACKS}
    def development(pack,root):
        rows = data[pack]
        return rows,{"rows":300,"records_sha256":r0.canonical_hash(rows),"split":"development","metric":r0.metric(pack)}
    monkeypatch.setattr(ref,"_development",development)
    monkeypatch.setattr(r0,"enabled",lambda *args:True)
    pricepath = tmp_path / "evidence/lab00/prices.json"
    pricepath.parent.mkdir(parents=True)
    pricepath.write_bytes((ref.ROOT / "evidence/lab00/prices.json").read_bytes())
    out = tmp_path / "outputs/reference"
    reg = ref.prepare(out,settings=settings,observation=observation,max_duration_seconds=600,workers=1,root=tmp_path)
    safety = SimpleNamespace(check_input=lambda messages:{"passed":True},check_output=lambda output:{"passed":True})
    current_time = [now]
    return SimpleNamespace(root=tmp_path,out=out,settings=settings,resource=resource,now=now,data=data,reg=reg,safety=safety,
                           time=current_time,clock=lambda:current_time[0])


def observer(work,when=None,resource=None):
    def observe(settings,credential):
        if when is None:
            work.time[0] += timedelta(microseconds=1)
        return ref.identity_from_resource(resource or work.resource,settings,
            checked_at=(when or work.time[0]).isoformat())
    return observe


def captured_row(record,pack,reg):
    output = record["gold"] if pack == "banking77" else json.dumps(record["gold"])
    row = {"case_id":record["case_id"],"repeat_id":"1","record_sha256":record["binding_sha256"],
           "settings":ref.SETTINGS,"model_requested":reg["deployment_observation"]["deployment"],
           "output":output,"error":None,"response_diagnostics":{"finish_reason":"stop"},
           "input_safety":{"passed":True},"output_safety":{"passed":True},**r0.grade(output,record,pack)}
    row["row_sha256"] = r0.canonical_hash(row)
    return row


def rehash(row):
    row["row_sha256"] = r0.canonical_hash({k:v for k,v in row.items() if k != "row_sha256"})


def test_registration_has_exact_protocol_and_labelled_cost_bound(workspace):
    work = workspace
    reg = ref.verify(work.out,settings=work.settings,root=work.root)
    assert reg["observations"] == 1500 and reg["repeats"] == 1
    assert set(reg["packs"]) == set(r0.PACKS)
    assert reg["settings"] == {"reasoning_effort":"low","max_completion_tokens":8192}
    assert reg["sdk_retries"] == 0 and reg["redispatch_unknown_outcomes"] is False
    assert reg["maximum_output_tokens"] == 1500*8192
    assert reg["planning_estimate_usd"] > 614.4
    assert "not measured usage or an invoice" in reg["estimate_basis"]
    assert reg["microsoft_decision"]["status"] == "pending"
    assert "Banking77 only" in reg["microsoft_decision"]["applicability"]
    assert reg["registration_sha256"] == r0.canonical_hash({k:v for k,v in reg.items() if k != "registration_sha256"})


@pytest.mark.parametrize("field",["rate","planning_estimate_usd","estimated_input_tokens","maximum_output_tokens"])
@pytest.mark.parametrize("rehash_registration",[False,True])
def test_registration_rejects_changed_price_or_estimate_even_when_rehashed(workspace,field,rehash_registration):
    work = workspace
    changed = deepcopy(work.reg)
    if field == "rate":
        changed["rate"]["input_per_million"] = changed["rate"]["output_per_million"] = 0
    else:
        changed[field] = 0
    if rehash_registration:
        changed["registration_sha256"] = r0.canonical_hash({k:v for k,v in changed.items() if k != "registration_sha256"})
    (work.out / "reference-registration.json").write_text(json.dumps(changed),encoding="utf-8")
    with pytest.raises(ValueError,match="protocol|price binding"):
        ref.verify(work.out,settings=work.settings,root=work.root)


@pytest.mark.parametrize("field",["name","id","state","version"])
def test_live_identity_extraction_rejects_incomplete_or_foreign_resource(workspace,field):
    work = workspace
    raw = deepcopy(work.resource)
    if field == "state":
        raw["properties"]["provisioningState"] = "Failed"
    elif field == "version":
        raw["properties"]["model"].pop("version")
    else:
        raw[field] = "another-resource"
    with pytest.raises(ValueError,match="unexpected identity"):
        ref.identity_from_resource(raw,work.settings)


@pytest.mark.parametrize("flags",[{}, {"execute":True}, {"approve_billable":True}])
def test_billable_flags_stop_before_configuration_or_network(tmp_path,flags):
    with pytest.raises(ValueError):
        ref.capture(tmp_path / "missing",**flags)
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("mismatch",["version","stale"])
def test_capture_rechecks_live_identity_before_first_paid_dispatch(workspace,mismatch):
    work = workspace
    raw = deepcopy(work.resource)
    if mismatch == "version":
        raw["properties"]["model"]["version"] = "different-version"
    when = work.now-timedelta(seconds=1) if mismatch == "stale" else work.now
    calls = []
    result = ref.capture(work.out,settings=work.settings,execute=True,approve_billable=True,
        observer=observer(work,when,raw),call=lambda *a,**k:calls.append(a),safety=work.safety,clock=work.clock,root=work.root)
    assert calls == [] and result["status"] == "incomplete"
    assert result["error_type"] == "ValueError"
    assert all(report["quality_mean"] is None for report in result["packs"].values())


def test_deadline_preserves_one_attempt_and_never_dispatches_successor(workspace):
    work = workspace
    clock = [work.now]
    calls = []
    def one_call(model,messages,**kwargs):
        case = messages[1]["content"]
        assert (work.out / "banking77/captures" / (case + "-1.intent.json")).is_file()
        calls.append(case)
        clock[0] += timedelta(seconds=601)
        return ChatResult("label",1.,1,1,2,response_diagnostics={"finish_reason":"stop"})
    def observe(settings,credential):
        clock[0] += timedelta(microseconds=1)
        return ref.identity_from_resource(work.resource,settings,checked_at=clock[0].isoformat())
    result = ref.capture(work.out,settings=work.settings,execute=True,approve_billable=True,
        observer=observe,
        call=one_call,safety=work.safety,clock=lambda:clock[0],root=work.root)
    assert len(calls) == 1 and result["status"] == "incomplete"
    assert result["packs"]["banking77"]["retained_observations"] == 1
    assert len(result["packs"]["banking77"]["missing_cases"]) == 299
    assert result["packs"]["banking77"]["quality_mean"] is None
    with pytest.raises(FileExistsError):
        ref.capture(work.out,settings=work.settings,execute=True,approve_billable=True,
            observer=observer(work),call=one_call,safety=work.safety,clock=lambda:clock[0],root=work.root)
    assert len(calls) == 1


def test_existing_intent_blocks_fresh_capture_before_observer(workspace):
    work = workspace
    folder = work.out / "banking77/captures"
    folder.mkdir(parents=True)
    (folder / "old.intent.json").write_text("{}")
    def forbidden(*args):
        raise AssertionError("Observer reached after existing intent")
    with pytest.raises(ValueError,match="fresh-run-only"):
        ref.capture(work.out,settings=work.settings,execute=True,approve_billable=True,
            observer=forbidden,call=forbidden,safety=work.safety,clock=work.clock,root=work.root)


@pytest.mark.parametrize("defect",["transport","empty","truncation","filtered","missing_finish"])
def test_descriptive_summary_zeroes_failures_without_changing_raw_score(workspace,defect):
    work = workspace
    records = work.data["banking77"]
    rows = [captured_row(record,"banking77",work.reg) for record in records]
    row = rows[0]
    if defect == "transport":
        row["error"] = "TimeoutError"
    elif defect == "empty":
        row["output"] = " "
    else:
        row["response_diagnostics"]["finish_reason"] = {"truncation":"length","filtered":"content_filter","missing_finish":None}[defect]
    rehash(row)
    original = deepcopy(rows)
    report = ref.summarize("banking77",records,rows,work.reg)
    assert report["quality_mean"] == 299/300 and report["operational_failure_observations"] == 1
    assert report["gate_authorization"] is report["promotion_authorized"] is False
    assert rows == original and rows[0]["score"] == 1
    assert "Single-pass descriptive" in report["scope"]


def test_partial_summary_never_presents_complete_reference_mean(workspace):
    work = workspace
    records = work.data["banking77"]
    rows = [captured_row(record,"banking77",work.reg) for record in records[:-1]]
    report = ref.summarize("banking77",records,rows,work.reg)
    assert report["status"] == "incomplete" and report["quality_mean"] is None
    assert report["planned_denominator_lower_bound"] == 299/300


def test_full_offline_capture_is_one_pass_on_every_pack(workspace):
    work = workspace
    calls = []
    def one_call(model,messages,**kwargs):
        case = messages[1]["content"]
        pack = case.rsplit("-",1)[0]
        calls.append(case)
        gold = work.data[pack][0]["gold"]
        output = gold if isinstance(gold,str) else json.dumps(gold)
        return ChatResult(output,0.01,1,1,2,response_diagnostics={"finish_reason":"stop"})
    result = ref.capture(work.out,settings=work.settings,execute=True,approve_billable=True,
        observer=observer(work),call=one_call,safety=work.safety,clock=work.clock,root=work.root)
    assert result["status"] == "complete" and len(calls) == len(set(calls)) == 1500
    assert result["resource_mutations"] is False
    assert all(report["quality_mean"] == 1 and report["deployment_identity_verified"] for report in result["packs"].values())
    assert len(list(work.out.glob("*/captures/*.intent.json"))) == 1500
    assert result["frozen_protocol_verified_at_completion"]
    checks = [json.loads(path.read_text()) for path in work.out.glob("*-identity-check.json")]
    assert len(checks) == len({check["observation_sha256"] for check in checks}) == 11


@pytest.mark.parametrize("timing",["reused","future","before_check"])
def test_identity_requires_a_new_observation_from_each_actual_check(workspace,timing):
    work = workspace
    calls = []
    count = 0
    def observe(settings,credential):
        nonlocal count
        count += 1
        when = work.time[0]
        if timing == "future":
            when += timedelta(seconds=1)
        elif timing == "before_check":
            when -= timedelta(microseconds=1)
        return ref.identity_from_resource(work.resource,settings,checked_at=when.isoformat())
    result = ref.capture(work.out,settings=work.settings,execute=True,approve_billable=True,
        observer=observe,call=lambda *a,**k:calls.append(a),safety=work.safety,clock=work.clock,root=work.root)
    assert not calls and result["status"] == "incomplete"
    assert count == (2 if timing == "reused" else 1)
    assert not any(report["deployment_identity_verified"] for report in result["packs"].values())


@pytest.mark.parametrize("mutation",["later_pack","finished_pack","source","price","registration"])
def test_midrun_frozen_drift_never_publishes_complete_scores(workspace,monkeypatch,mutation):
    work = workspace
    calls = []
    def one_call(model,messages,**kwargs):
        calls.append(messages[1]["content"])
        if len(calls) == 1:
            if mutation in {"later_pack","finished_pack"}:
                pack = "b-code" if mutation == "later_pack" else "banking77"
                changed = work.data[pack][0]
                changed["messages"][1]["content"] += " changed after registration"
                changed["binding_sha256"] = r0.canonical_hash({k:v for k,v in changed.items() if k != "binding_sha256"})
            elif mutation == "source":
                frozen_sources = ref._sources()
                monkeypatch.setattr(ref,"_sources",lambda:{**frozen_sources,"labs/hc4/references.py":"changed"})
            elif mutation == "price":
                path = work.root / "evidence/lab00/prices.json"
                price = json.loads(path.read_text())
                price["prices"]["frontier"]["input_per_million"] = 0
                path.write_text(json.dumps(price),encoding="utf-8")
            else:
                path = work.out / "reference-registration.json"
                changed = json.loads(path.read_text())
                changed["workers"] = 2
                changed["registration_sha256"] = r0.canonical_hash({k:v for k,v in changed.items() if k != "registration_sha256"})
                path.write_text(json.dumps(changed),encoding="utf-8")
        pack = messages[1]["content"].rsplit("-",1)[0]
        gold = work.data[pack][0]["gold"]
        output = gold if isinstance(gold,str) else json.dumps(gold)
        return ChatResult(output,0.01,1,1,2,response_diagnostics={"finish_reason":"stop"})
    result = ref.capture(work.out,settings=work.settings,execute=True,approve_billable=True,
        observer=observer(work),call=one_call,safety=work.safety,clock=work.clock,root=work.root)
    assert result["status"] == "incomplete" and not result["frozen_protocol_verified_at_completion"]
    assert all(report["quality_mean"] is None and report["planned_denominator_lower_bound"] is None
               for report in result["packs"].values())
    assert (work.out / "banking77/captures/banking77-000-1.json").is_file()
    if mutation == "later_pack":
        assert not any(case.startswith("b-code-") for case in calls)


@pytest.mark.parametrize("pack",r0.PACKS)
def test_actual_frozen_development_loader_never_opens_other_split(pack,monkeypatch):
    original = Path.open
    def guarded(path,*args,**kwargs):
        name = str(path).replace("\\","/")
        assert not any(part in name for part in ("/sealed-v2/","/sealed-v3/","/train.","/val.","/optimizer.")),name
        return original(path,*args,**kwargs)
    monkeypatch.setattr(Path,"open",guarded)
    records,dataset = ref._development(pack,ref.ROOT)
    assert len(records) == dataset["rows"] == 300 and dataset["split"] == "development"
