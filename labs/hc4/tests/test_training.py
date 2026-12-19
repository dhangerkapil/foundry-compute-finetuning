"""Offline guards for HC4 evidence integrity, split choice and preparation."""
from contextlib import contextmanager
import json
from pathlib import Path

import pytest

from fsi_ft.hillclimb import _save_measurement
from fsi_ft.ledger import ExperimentLedger
from labs.hc4 import r0, training


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(value,sort_keys=True,ensure_ascii=False) + "\n").encode())


@contextmanager
def changed(path, mutate):
    original = path.read_bytes()
    value = json.loads(original)
    mutate(value)
    write(path,value)
    try:
        yield
    finally:
        path.write_bytes(original)


@pytest.fixture(scope="module")
def capture(tmp_path_factory):
    root = training.ROOT
    folder = tmp_path_factory.mktemp("hc4-headroom")
    pack = "banking77"
    records = r0.load_records(pack,root=root)
    contract,digest = training._contract(pack,root)
    policy = {"quality_target":1,"pass_threshold":1,"seed":42,"n_resamples":1000}
    policy["policy_sha256"] = r0.canonical_hash(policy)
    prompt_hash = r0.canonical_hash(sorted({m["content"] for record in records for m in record["messages"] if m["role"] == "system"}))
    package = {"model":"gpt-oss-120b","version":"7","prompt_hash":prompt_hash,
               "reasoning_setting":"low","adapter_id":None,"job_id":None,
               "hyperparameters":r0.SETTINGS,"grader_version":r0.sha(root / "labs/hc4/r0.py")}
    plan = {"target":"fsi-hc4-offline-fixture","base_model":r0.BASE,"template":r0.TEMPLATE,"adapters":[]}
    write(folder / "serving-plan.json",plan)
    spec = {"contract":r0.contract_path(pack),"contract_sha256":digest,
            "contract_file_sha256":r0.sha(root/r0.contract_path(pack)),"n":300,"repeats":2,
            "records_sha256":r0.canonical_hash(records),"policy_sha256":policy["policy_sha256"],
            "prompt_hash":package["prompt_hash"]}
    reg = {"task":"T90","stage":"calibration-R0-development-only","request_settings":r0.SETTINGS,
           "source_sha256":{p:r0.sha(root/p) for p in r0.SOURCES},
           "plan_sha256":r0.sha(folder / "serving-plan.json"),"packs":{pack:spec}}
    write(folder / "registration.json",reg)
    observations = []
    first = None
    for index,record in enumerate(records):
        for repeat in (1,2):
            binding = {"case_id":record["case_id"],"repeat_id":str(repeat),
                       "record_sha256":record["binding_sha256"],"model_requested":plan["target"],"settings":r0.SETTINGS}
            output = record["gold"] if index % 3 else "invalid_label"
            row = {**binding,**r0.grade(output,record,pack),"error":None,"output":output,
                   "response_diagnostics":{"finish_reason":"stop"}}
            row["row_sha256"] = r0.canonical_hash(row)
            path = folder / pack / "captures" / f"{record['case_id']}-{repeat}.json"
            write(path,row)
            write(path.with_name(path.stem + ".intent.json"),{"binding":binding})
            first = first or path
            observations.append({k:row[k] for k in ("case_id","repeat_id","score")})
    binding = {"split_contract_sha256":digest,"policy":policy,"incumbent_package":package,"rft":False}
    snapshot = {"split_contract":contract,"incumbent":{"package":package,"observations":observations,
        "metric":r0.metric(pack),"split":"development","split_sha256":contract["splits"]["development"]["sha256"]},"configuration":binding}
    gate = training.gate1(observations,**{k:policy[k] for k in ("quality_target","pass_threshold","seed","n_resamples")})
    write(folder / pack / "evaluation-policy.json",policy)
    head = {"attempt_id":"calibration-R0-sft-headroom","kind":"baseline","package":package,
            "configuration":binding,"split_hashes":{k:contract["splits"].get(k,{}).get("sha256") for k in ("train","optimizer","validation","development","sealed_final")},
            "metrics":{},"cost":{},"latency":{},"gates":{"G1":gate},"decision":"baseline","reason":"Offline fixture",
            "measurement_source":_save_measurement(snapshot,folder / pack)}
    ExperimentLedger(folder / pack).append(head)
    return folder,first,head


def test_complete_headroom_is_independently_regraded(capture):
    folder,_,_ = capture
    proof = training.validate_r0_headroom(folder,"banking77","sft")
    assert proof["G1"]["passed"] is True
    assert proof["G1"]["details"]["n_cases"] == 300
    assert proof["G1"]["details"]["n_observations"] == 600


@pytest.mark.parametrize("defect",["error","empty","length","score","identity"])
def test_invalid_capture_never_authorizes_training_even_with_updated_digest(capture,defect):
    folder,path,_ = capture
    def mutate(row):
        if defect == "error":
            row["error"] = "TimeoutError"
        elif defect == "empty":
            row["output"] = ""
        elif defect == "length":
            row["response_diagnostics"]["finish_reason"] = "length"
        elif defect == "score":
            row["score"] = 1 - row["score"]
        else:
            row["repeat_id"] = "3"
        row["row_sha256"] = r0.canonical_hash({k:v for k,v in row.items() if k != "row_sha256"})
    with changed(path,mutate),pytest.raises(ValueError):
        training.validate_r0_headroom(folder,"banking77","sft")


def test_missing_result_is_not_replaced_by_an_intent(capture):
    folder,path,_ = capture
    raw = path.read_bytes()
    path.unlink()
    try:
        with pytest.raises(FileNotFoundError):
            training.validate_r0_headroom(folder,"banking77","sft")
    finally:
        path.write_bytes(raw)


@pytest.mark.parametrize("diagnostics", [
    None, {}, {"finish_reason":None}, {"finish_reason":""},
    {"finish_reason":"content_filter"}, {"finish_reason":"tool_calls"},
    {"finish_reason":"function_call"}, {"finish_reason":"length"},
])
def test_nonstop_completion_cannot_authorize_training_with_nonempty_output(capture,diagnostics):
    folder,path,_ = capture
    def mutate(row):
        assert row["output"].strip()
        row["response_diagnostics"] = diagnostics
        row["row_sha256"] = r0.canonical_hash({k:v for k,v in row.items() if k != "row_sha256"})
    with changed(path,mutate),pytest.raises(ValueError,match="Operationally invalid capture"):
        training.validate_r0_headroom(folder,"banking77","sft")


def test_model_pin_drift_stops_headroom(capture):
    folder,_,_ = capture
    with changed(folder / "serving-plan.json",lambda p:p.update(base_model=r0.BASE.replace("/7","/8"))),pytest.raises(ValueError,match="pins changed"):
        training.validate_r0_headroom(folder,"banking77","sft")


def test_native_training_inputs_never_open_sealed_files(monkeypatch):
    original = Path.open
    def safe_open(path,*args,**kwargs):
        if any(part.startswith("sealed") for part in path.parts):
            raise AssertionError("Training opened a sealed file")
        return original(path,*args,**kwargs)
    monkeypatch.setattr(Path,"open",safe_open)
    data = training.load_inputs("a-code")
    assert len(data["payloads"]["train"]) == len(data["records"]["train"]) == 2400
    assert len(data["payloads"]["validation"]) == 300
    record = data["records"]["train"][0]
    ref = training.rft_grader.reference_for_record(record)
    assert training.rft_grader.grade({"output_text":json.dumps(record["gold"])},{"reference_coding":ref}) == 1


def test_preparation_refuses_missing_g1_before_writing_payloads(tmp_path):
    out = tmp_path / "outputs/candidate"
    with pytest.raises(FileNotFoundError):
        training.prepare_registration(tmp_path / "calibration",out,"banking77","sft",
            resource_hashes={"primary":"a"*64,"secondary":"b"*64},cancel_after_seconds=600,root=tmp_path)
    assert not out.exists()


@pytest.fixture
def preparation(tmp_path,monkeypatch):
    record = {"case_id":"case","messages":[{"role":"user","content":"input"}],"gold":{"code":["A"]},
              "schema":{"type":"object","properties":{"code":{"type":"array","items":{"type":"string","enum":["A"]}}},"required":["code"],"additionalProperties":False},"schema_sha256":"a"*64}
    record["binding_sha256"] = r0.canonical_hash(record)
    data = {"bindings":{"train-source":"a"*64},"payloads":{s:[{"messages":record["messages"] + [{"role":"assistant","content":"{\"code\":[\"A\"]}"}]}] for s in ("train","validation")},
            "records":{s:[record] for s in ("train","validation")}}
    monkeypatch.setattr(training,"validate_r0_headroom",lambda *a,**k:{"G1":{"passed":True}})
    monkeypatch.setattr(training,"load_inputs",lambda *a,**k:data)
    for relative in ("labs/hc4/training.py","labs/hc4/rft_grader.py"):
        path = tmp_path / relative
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text("offline fixture")
    return tmp_path,{"resource_hashes":{"primary":"a"*64,"secondary":"b"*64},"cancel_after_seconds":600,"root":tmp_path}


def test_sft_recipe_and_resource_slots_are_frozen(preparation):
    root,kwargs = preparation
    first = training.prepare_registration(root / "calibration",root / "outputs/slot1","banking77","sft",**kwargs)
    second = training.prepare_registration(root / "calibration",root / "outputs/slot2","a-extract","sft",**kwargs)
    assert first["hyperparameters"] == {"batch_size":1,"learning_rate_multiplier":0.3,"n_epochs":1}
    assert first["resource_alias"] == "primary"
    assert second["resource_alias"] == "secondary"
    assert first["execution_enabled"] is False
    assert first["selection_split"] == "validation"


def test_rft_payload_has_no_gold_assistant_and_has_native_reference(preparation):
    root,kwargs = preparation
    reg = training.prepare_registration(root / "calibration",root / "outputs/rft","a-code","rft",
        rft_hyperparameters={"batch_size":1,"n_epochs":1,"compute_multiplier":1},**kwargs)
    row = json.loads((root / reg["files"]["train"]["path"]).read_text())
    assert all(m["role"] != "assistant" for m in row["messages"])
    assert "reference_coding" in row
    assert reg["grader"] == training.rft_grader.grader_config()
    assert "service grader validation" in reg["missing_live_requirements"]


@pytest.mark.parametrize("bad",[0,-1,float("inf"),True])
def test_nonfinite_or_missing_job_horizon_is_rejected(preparation,bad):
    root,kwargs = preparation
    kwargs["cancel_after_seconds"] = bad
    with pytest.raises(ValueError,match="horizon"):
        training.prepare_registration(root / "calibration",root / "outputs/bad","a-code","sft",**kwargs)


def candidate(identity,score,epochs=1,split="validation"):
    return {"candidate_id":identity,"score":score,"epochs":epochs,"split":split,
            "split_sha256":"a"*64,"case_ids":["case1","case2"],"complete":True}


def test_checkpoint_selection_uses_validation_and_stable_tie_break():
    rows = [candidate("later",0.8,2),candidate("z",0.8),candidate("a",0.8),candidate("lower",0.7)]
    assert training.select_checkpoint(rows,expected_validation_sha256="a"*64,expected_case_ids=["case1","case2"])["candidate_id"] == "a"


@pytest.mark.parametrize("split",["optimizer","development","sealed_final"])
def test_checkpoint_selection_rejects_other_splits(split):
    with pytest.raises(ValueError,match="frozen validation"):
        training.select_checkpoint([candidate("bad",1,split=split)],expected_validation_sha256="a"*64,expected_case_ids=["case1","case2"])


def test_checkpoint_selection_rejects_same_incomplete_subset():
    rows = [candidate("a",0.9),candidate("b",1)]
    for row in rows:
        row["case_ids"] = ["case1"]
    with pytest.raises(ValueError,match="Malformed"):
        training.select_checkpoint(rows,expected_validation_sha256="a"*64,expected_case_ids=["case1","case2"])
