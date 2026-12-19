"""Offline admission tests: real graders, optimizer ranking, HC-3 ledgers and G1.

The small simulated capture uses a stub for the already tested R1 registration
boundary. Its downstream files and gates are real, with no network calls.
"""
from contextlib import contextmanager
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from labs.hc4 import r0, r1, prompt_search, training_admission as admission
from fsi_ft import hillclimb, ledger, managed, splits


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8"))


@contextmanager
def changed(path, mutate):
    before = path.read_bytes()
    value = json.loads(before)
    mutate(value)
    write(path, value)
    try:
        yield
    finally:
        path.write_bytes(before)


@pytest.fixture
def fixture(tmp_path, monkeypatch):
    """Generate a complete small R1 with genuine proposal and gate receipts."""
    def create(pack="banking77", promote=True, perfect=False):
        root, out = tmp_path, tmp_path / "outputs/r1"
        directory, search_dir = out / pack, out / pack / "search"
        native_root = r0.ROOT
        entries, sources = {}, {}
        for split in ("optimizer", "development"):
            actual = json.loads((native_root / r0.contract_path(pack)).read_text())["splits"][split]["path"]
            rows = r0.read_lines(native_root / actual)[:20]
            path = root / actual
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("".join(json.dumps(row) + "\n" for row in rows))
            entries[split] = {"path":actual, "rows":20, "sha256":r0.sha(path), "seed":42}
            if pack != "banking77":
                meta = actual.replace(".jsonl", ".meta.jsonl")
                metadata = r0.read_lines(native_root / meta)[:20]
                (root / meta).write_text("".join(json.dumps(row) + "\n" for row in metadata))
                sources[meta] = r0.sha(root / meta)
                for row in metadata:
                    schema = f"data/schemas/round3/{pack}.{row['subtask']}.schema.json"
                    (root / schema).parent.mkdir(parents=True, exist_ok=True)
                    (root / schema).write_bytes((native_root / schema).read_bytes())
                    sources[schema] = r0.sha(root / schema)
        if pack == "banking77":
            for name in ("prompt.txt", "labels.json"):
                (root / "data/lab00" / name).write_bytes((native_root / "data/lab00" / name).read_bytes())
        contract = {"schema_version":1, "status":"incomplete", "splits":entries, "source_sha256":sources,
                    "missing_splits":["train","validation","sealed_final"],
                    "provenance":{"development_dataset_type":"synthetic"}}
        contract["contract_sha256"] = r0.canonical_hash(contract)
        write(root / r0.contract_path(pack), contract)
        records = r0.load_records(pack, root=root)
        optimizer = r0.load_records(pack, split="optimizer", root=root)
        repeats = 3 if pack.endswith("code") else 2
        ticks = [datetime(2026, 1, 1, tzinfo=UTC)]
        def stamp():
            return ticks[0].isoformat()
        def advance():
            ticks[0] += timedelta(seconds=1)
            return stamp()
        class FrozenTime(datetime):
            @classmethod
            def now(cls, *args, **kwargs):
                return ticks[0]
        monkeypatch.setattr(ledger, "datetime", FrozenTime)
        monkeypatch.setattr(r0, "stamp", stamp)
        plan = managed.ServingPlan.from_dict({"target":"fsi-hc4-admission-test", "base_model":r0.BASE,
            "template":r0.TEMPLATE, "adapters":[], "owner_task":"T90", "lifetime_minutes":240,
            "max_usd":64, "usd_per_gpu_hour":7.91, "reasoning":{"fsi-hc4-admission-test":"low"}})
        proposer = {"mode":"owned", "deployment":"fsi-hc4-proposer-test", "model":"gpt-5.4", "version":"test",
                    "sku":{"name":"GlobalStandard","capacity":200}, "settings":r1.PROPOSER_SETTINGS}
        reg = {"stage":"R1-calibration", "task":"T90", "proposer":proposer,
               "source_sha256":{"labs/hc4/r0.py":r0.sha(native_root / "labs/hc4/r0.py")},
               "proposer_create_request":r1.proposer_body(proposer), "optimizer_error_rule":prompt_search.OPTIMIZER_ERROR_RULE}
        properties={"name":r0.TEMPLATE.split('/deploymenttemplates/')[1].split('/')[0],"version":"5",
                    "lora":{"enabled":True},"acceleratorMaps":[{"acceleratorType":"H100_80GB","numberOfAcceleratorsPerModelInstance":2}],
                    "environmentVariables":{"AZ_VLLM_ENABLE_LORA":"true"}}
        def template_observation(at):
            def transport(url):
                return (200,{"primaryRegion":"westus","subscriptionId":"00000000-0000-0000-0000-000000000000",
                             "resourceGroup":"fixture"}) if 'registrymanagement' in url else (200,{"properties":properties})
            value=r0.template_identity.resolve_label(transport,location="eastus2",template_uri=r0.TEMPLATE,expected_version="5")
            value["checked_at"]=at
            value["receipt_sha256"]=r0.canonical_hash({k:v for k,v in value.items() if k!="receipt_sha256"})
            return value
        frozen=template_observation((ticks[0]-timedelta(minutes=1)).isoformat())
        write(out / "template-observation.json",frozen)
        reg["template_identity"]={"template_uri":r0.TEMPLATE,"expected_version":"5","server_enforced_pin":False,
            "limitation":r0.template_identity.LIMITATION,"observation_file":"template-observation.json",
            "observation_sha256":r0.sha(out / "template-observation.json"),"properties_sha256":frozen["properties_sha256"]}
        policy = splits.freeze_evaluation_policy(contract, root=root, output=directory, policy={
            "metric":r0.metric(pack), "minimum_gain":0, "pass_threshold":1, "agent":False, "quality_target":1,
            "fixture":True, "slice_cases":{"even":[r["case_id"] for r in records[::2]],"odd":[r["case_id"] for r in records[1::2]]},
            "seed":42, "n_resamples":1000, "sla":{"max_cost_per_accepted_usd":10, "max_latency_p95_seconds":60},
            "escalation_flags":{"applicable":False,"reason":"Offline fixture has no flags"}})
        reg["policies"] = {pack:r0.sha(directory / "evaluation-policy.json")}
        reg["registration_sha256"] = r0.canonical_hash(reg)
        write(out / "registration.json", reg)
        scheduled = {"schedule":{"selected_packs":[pack], "optimizer_repeats":2, "cleanup_reserve_seconds":1200},
                     "assessment":{"packs":{pack:{"development_repeats":repeats}}}}
        def registered(folder, evidence):
            loaded = evidence.read(folder / "registration.json")
            assert loaded == reg
            return deepcopy(reg), deepcopy(scheduled), plan
        monkeypatch.setattr(admission, "_registered", registered)
        # The production loader requires all 300 cases; this controlled fixture
        # changes only that size check, preserving real native source verification.
        monkeypatch.setattr(admission.references, "_development", lambda *args: (records, {
            "path":entries["development"]["path"], "sha256":entries["development"]["sha256"],
            "native_source_sha256":sources}))
        write(out / "guard-claim.json", {"at":stamp(),"pid":1,"registration_sha256":reg["registration_sha256"]})
        write(out / "capture-claim.json", {"at":advance(),"pid":2,"registration_sha256":reg["registration_sha256"]})
        created = advance()
        accepted, ready = advance(), advance()
        deadline = (r1.timestamp(created) + timedelta(hours=4)).isoformat()
        live_observations={}
        for phase,at in (("preflight",r1.timestamp(created)-timedelta(milliseconds=500)),
                         ("postflight",r1.timestamp(ready)+timedelta(milliseconds=500))):
            value=template_observation(at.isoformat())
            live_observations[phase]=value
            write(out / f"template-{phase}.json",value)
            write(out / f"template-{phase}-raw.json",{"status":200,"body":{"properties":properties}})
            write(out / f"template-{phase}-evidence.json",{
                "observation_sha256":r0.sha(out / f"template-{phase}.json"),
                "raw_registry_sha256":r0.sha(out / f"template-{phase}-raw.json"),"properties_sha256":value["properties_sha256"]})
        write(out / "template-postflight-comparison.json",r0.template_identity.compare(
            live_observations["preflight"],live_observations["postflight"],served_template=r0.TEMPLATE))
        proposer_requested, proposer_accepted = advance(), advance()
        proposer_created = proposer_requested
        observation = {"schema_version":1, "checked_at":stamp(), "deployment":proposer["deployment"],
            "model_name":proposer["model"], "model_version":proposer["version"], "model_format":"OpenAI",
            "sku":proposer["sku"], "provisioning_state":"Succeeded", "account_sha256":"a"*64,
            "resource_id_sha256":"b"*64, "created_at":proposer_created}
        observation["observation_sha256"] = r0.canonical_hash(observation)
        def captures(stage, inputs, rounds, correct):
            rows=[]
            for repeat in range(1,rounds+1):
                for index, record in enumerate(inputs):
                    key=f"{record['case_id']}-{repeat}"
                    binding={"case_id":record["case_id"], "repeat_id":str(repeat), "record_sha256":record["binding_sha256"],
                             "model_requested":plan.target,"settings":r0.SETTINGS}
                    output=(record["gold"] if pack=="banking77" else json.dumps(record["gold"])) if index < correct else (
                        next(x for x in record["schema"]["enum"] if x != record["gold"]) if pack=="banking77" else '{"code": [], "primary_code": null}')
                    write(directory / stage / "captures" / (key+".intent.json"), {"binding":binding,"at":advance()})
                    row={**binding,"started_at":stamp(),"finished_at":stamp(),"output":output,"error":None,
                        **r0.grade(output,record,pack),"latency_seconds":.1,"input_safety":{"passed":True},"output_safety":{"passed":True},
                        "response_diagnostics":{"finish_reason":"stop"}}
                    row["row_sha256"]=r0.canonical_hash(row)
                    write(directory / stage / "captures" / (key+".json"),row)
                    rows.append(row)
            write(directory / stage / "capture-summary.json", {"rows":len(rows),"operational_failures":0,"rows_sha256":r0.canonical_hash(rows)})
            return rows
        prompt_search.register(search_dir,pack,model=plan.target,version="7",root=root,
            repeat_ids=["1","2"],proposer={k:proposer[k] for k in ("model","version","deployment","settings")})
        baseline=captures("optimizer_incumbent",optimizer,2,10)
        request=prompt_search.prepare_proposer_request(search_dir,baseline,root=root)
        observation["checked_at"]=advance()
        observation["observation_sha256"]=r0.canonical_hash({k:v for k,v in observation.items() if k!="observation_sha256"})
        write(search_dir / "proposer-before.json",observation)
        intent={"at":advance(),"request_sha256":r0.sha(search_dir / "proposer-request.json"),
                "deployment_identity_sha256":observation["observation_sha256"],"proposer":request["proposer"]}
        write(search_dir / "proposer.intent.json",intent)
        candidates=[{"id":name,"suffix":"Choose carefully " + name} for name in prompt_search.CANDIDATE_IDS]
        response={"started_at":advance(),"finished_at":stamp(),"model_requested":proposer["deployment"],"settings":proposer["settings"],
                  "request_sha256":intent["request_sha256"],"output":json.dumps({"candidates":candidates}),"error":None,
                  "response_diagnostics":{"finish_reason":"stop"}}
        write(search_dir / "proposer-response.json",response)
        observation["checked_at"]=advance()
        observation["observation_sha256"]=r0.canonical_hash({k:v for k,v in observation.items() if k!="observation_sha256"})
        write(search_dir / "proposer-after.json",observation)
        prompt_search.freeze_candidates(search_dir,response,root=root)
        candidate_rows={c["id"]:captures("optimizer_"+c["id"],prompt_search.candidate_records(search_dir,c["id"],root=root),2,14-i)
                        for i,c in enumerate(candidates)}
        selected=prompt_search.select(search_dir,candidate_rows,root=root)
        r1.record_search_outcomes(search_dir,pack,selected,reg,root=root)
        challenger=r1.with_suffix(records,selected["winner"]["suffix"])
        left=captures("development_incumbent",records,repeats,10)
        right=captures("development_selected_candidate",challenger,repeats,14 if promote else 8)
        common={"split_contract":contract,"evaluation_policy":str(directory / "evaluation-policy.json")}
        arm_left=r1.arm(pack,records,left,reg,contract)
        arm_right=r1.arm(pack,challenger,right,reg,contract)
        hillclimb.evaluate_baseline({**common,"attempt_id":"calibration-R1-incumbent","incumbent":arm_left},directory,root=root)
        development=hillclimb.evaluate_attempt({**common,"attempt_id":"calibration-R1-prompt","rung":"prompt",
            "incumbent":arm_left,"candidate":arm_right,**r1.comparison_measurements(left,right,plan)},directory,root=root)["attempt"]
        assert (development["decision"]=="promote") == promote
        current=challenger if promote else records
        fresh=captures("fresh_training_admission_G1",current,repeats,20 if perfect else 14)
        heads=[]
        for rft in ([False,True] if pack.endswith("code") else [False]):
            head=hillclimb.evaluate_baseline({**common,"attempt_id":"calibration-R1-fresh-"+("rft" if rft else "sft"),
                "incumbent":r1.arm(pack,current,fresh,reg,contract),"rft":rft},directory,root=root)
            heads.append({"rft":rft,"event_id":head["event_id"],"G1":head["gates"]["G1"]})
        disposition={"status":"complete","optimizer_winner":selected["winner"]["id"],"development_decision":development["decision"],
                     "fresh_G1":heads,"fresh_G1_operational_failures":0,"training_authorized":False}
        write(directory / "disposition.json",disposition)
        write(out / "summary.json",{"status":"complete","final_comparison":False,"training_submissions":0,
              "packs":{pack:disposition},"registration_sha256":reg["registration_sha256"]})
        absent=advance()
        target_created=(r1.timestamp(created)+timedelta(milliseconds=250)).isoformat()
        target_state={"model":r0.BASE,"deploymentTemplate":r0.TEMPLATE,"provisioningState":"Succeeded",
                      "versionUpgradeOption":"NoAutoUpgrade","acceleratorType":"H100_80GB","acceleratorsPerInstance":2}
        write(out / "target-ready-raw.json",{"name":plan.target,"systemData":{"createdAt":target_created},"properties":target_state})
        write(out / "lifecycle.json",{"status":"deleted","target":plan.target,"owner_task":"T90","request":plan.target_body(),
            "adapters":{},"account_sha256":"a"*64,"create_requested_at":created,"create_accepted_at":accepted,"target_ready_at":ready,
            "delete_by":deadline,"target_created_at":target_created,"target_state":target_state,
            "teardown":{"adapters":{},"target":{"confirmed_absent_at":absent}}})
        write(out / "proposer-lifecycle.json",{"mode":"owned","deployment":proposer["deployment"],"request":r1.proposer_body(proposer),
            "status":"deleted","account_sha256":"a"*64,"created_at":proposer_created,"requested_at":proposer_requested,
            "accepted_at":proposer_accepted,"confirmed_absent_at":absent,"delete_by":deadline})
        cleanup={"complete":True,"errors":[],"at":advance()}
        write(out / "cleanup.json",cleanup)
        write(out / "cleanup-attempt-001.json",cleanup)
        return SimpleNamespace(root=root,out=out,pack=pack,directory=directory,search=search_dir,
                               fresh=next((directory / "fresh_training_admission_G1/captures").glob('*.intent.json')))
    return create


@pytest.mark.parametrize("promote", [True,False])
def test_complete_sft_reproduces_current_incumbent_and_receipt(fixture,promote):
    f=fixture(promote=promote)
    proof=admission.validate_r1_headroom(f.out,f.pack,"sft",root=f.root)
    assert proof["execution_enabled"] is False
    assert proof["G1"]["passed"] is True
    assert bool(proof["prompt_suffix"]) == promote
    assert len(proof["evidence_sha256"]) > 600
    assert admission.verify_receipt(proof,root=f.root) == proof


def test_coding_rft_reproduces_distinct_fresh_gate(fixture):
    f=fixture(pack="b-code",promote=False)
    proof=admission.validate_r1_headroom(f.out,f.pack,"rft",root=f.root)
    assert proof["G1"]["details"]["rft"] is True
    assert proof["G1"]["details"]["n_observations"] == 60
    assert len(proof["fresh_G1_all_rungs"]) == 2


def test_perfect_fresh_incumbent_cannot_admit_training(fixture):
    f=fixture(perfect=True)
    with pytest.raises(ValueError,match="Fresh G1 fails"):
        admission.validate_r1_headroom(f.out,f.pack,"sft",root=f.root)


@pytest.mark.parametrize("defect",["error","empty","length","score","model","settings","stale","wrong_prompt"])
def test_fresh_raw_defect_fails_even_after_rehash(fixture,defect):
    f=fixture()
    row_path=f.fresh.with_name(f.fresh.name.replace('.intent.json','.json'))
    def mutate(row):
        if defect=="error": row["error"]="TimeoutError"
        if defect=="empty": row["output"]=""
        if defect=="length": row["response_diagnostics"]["finish_reason"]="length"
        if defect=="score": row["score"]=.5
        if defect=="model": row["model_requested"]="different"
        if defect=="settings": row["settings"]={"reasoning_effort":"medium"}
        if defect=="stale": row["started_at"]="2025-01-01T00:00:00+00:00"
        if defect=="wrong_prompt": row["record_sha256"]="0"*64
        row["row_sha256"]=r0.canonical_hash({k:v for k,v in row.items() if k!="row_sha256"})
    with changed(row_path,mutate), pytest.raises(ValueError):
        admission.validate_r1_headroom(f.out,f.pack,"sft",root=f.root)


@pytest.mark.parametrize("defect",["missing","extra","intent"])
def test_capture_coverage_and_intents_are_exact(fixture,defect):
    f=fixture()
    if defect=="missing":
        f.fresh.unlink()
    elif defect=="extra":
        write(f.fresh.parent / "foreign.json",{})
    else:
        value=json.loads(f.fresh.read_text()); value["binding"]["model_requested"]="foreign"; write(f.fresh,value)
    with pytest.raises(ValueError):
        admission.validate_r1_headroom(f.out,f.pack,"sft",root=f.root)


@pytest.mark.parametrize("name,mutate",[
    ("cleanup.json",lambda x:x.update(complete=False)),
    ("lifecycle.json",lambda x:x.update(status="manual_cleanup_required")),
    ("lifecycle.json",lambda x:x["target_state"].update(model="wrong-base")),
    ("lifecycle.json",lambda x:x.update(delete_by="2026-01-02T00:00:00+00:00")),
    ("proposer-lifecycle.json",lambda x:x.update(status="create_outcome_unknown")),
    ("proposer-lifecycle.json",lambda x:x.pop("confirmed_absent_at")),
    ("summary.json",lambda x:x.update(status="incomplete")),
    ("guard-claim.json",lambda x:x.update(pid=2)),
])
def test_incomplete_cleanup_or_run_never_admits(fixture,name,mutate):
    f=fixture()
    with changed(f.out / name,mutate), pytest.raises((ValueError,KeyError)):
        admission.validate_r1_headroom(f.out,f.pack,"sft",root=f.root)


@pytest.mark.parametrize("which",["development","optimizer"])
def test_exported_ledgers_cannot_admit(fixture,which):
    f=fixture()
    write((f.directory if which=="development" else f.search) / "ledger-snapshot.json",{})
    with pytest.raises(ValueError,match="Exported"):
        admission.validate_r1_headroom(f.out,f.pack,"sft",root=f.root)


def test_selection_tamper_cannot_choose_another_suffix(fixture):
    f=fixture()
    with changed(f.search / "optimizer-selection.json",lambda x:x["winner"].update(id="p03")), pytest.raises(ValueError):
        admission.validate_r1_headroom(f.out,f.pack,"sft",root=f.root)


def test_proposer_suffix_limit_counts_unstripped_text(fixture):
    f=fixture()
    def mutate(response):
        value=json.loads(response["output"])
        value["candidates"][0]["suffix"]=" "*4096+"x"
        response["output"]=json.dumps(value)
    with changed(f.search / "proposer-response.json",mutate),pytest.raises(ValueError,match="Frozen proposer batch is invalid"):
        admission.validate_r1_headroom(f.out,f.pack,"sft",root=f.root)


def test_ledger_hash_tamper_is_rejected(fixture):
    f=fixture()
    path=f.directory / "ledger.jsonl"
    text=path.read_text().replace('"decision":"promote"','"decision":"reject"')
    path.write_text(text)
    with pytest.raises(ValueError):
        admission.validate_r1_headroom(f.out,f.pack,"sft",root=f.root)


def test_revalidation_binds_cleanup_and_validator(fixture):
    f=fixture()
    proof=admission.validate_r1_headroom(f.out,f.pack,"sft",root=f.root)
    proof["prompt_suffix"]="tampered"
    with pytest.raises(ValueError,match="receipt hash"):
        admission.verify_receipt(proof,root=f.root)


def test_policy_verification_never_calls_whole_contract_walker(fixture,monkeypatch):
    f=fixture()
    monkeypatch.setattr(splits,"verify_contract",lambda *a,**k: (_ for _ in ()).throw(AssertionError("sealed walk")))
    monkeypatch.setattr(splits,"verify_evaluation_policy",lambda *a,**k: (_ for _ in ()).throw(AssertionError("sealed walk")))
    assert admission.validate_r1_headroom(f.out,f.pack,"sft",root=f.root)["G1"]["passed"]


def test_root_escape_is_rejected(tmp_path):
    with pytest.raises(ValueError,match="left"):
        admission.validate_r1_headroom(tmp_path.parent / "outside","banking77","sft",root=tmp_path)


def test_registration_failures_are_not_bypassed(tmp_path,monkeypatch):
    write(tmp_path / "outputs/r1/registration.json",{"source_sha256":{p:r0.sha(r0.ROOT/p) for p in r1.SOURCES}})
    monkeypatch.setattr(r1,"verify",lambda *a,**k: (_ for _ in ()).throw(ValueError("frozen sources changed")))
    with pytest.raises(ValueError,match="frozen sources"):
        admission.validate_r1_headroom(tmp_path / "outputs/r1","banking77","sft",root=tmp_path)


@pytest.mark.parametrize("module",["fsi_ft.managed","labs.hc4.template_identity", "labs.hc4.r1_startup"])
def test_executing_helper_mismatch_blocks_before_registration_verify(tmp_path,monkeypatch,module):
    reg={"source_sha256":{p:r0.sha(r0.ROOT/p) for p in r1.SOURCES}}
    relative=("harness/" if module.startswith("fsi_ft.") else "")+module.replace('.','/')+'.py'
    reg["source_sha256"][relative]='0'*64
    write(tmp_path / "outputs/r1/registration.json",reg)
    monkeypatch.setattr(r1,"verify",lambda *a,**k: (_ for _ in ()).throw(AssertionError("unverified helper called")))
    with pytest.raises(ValueError,match="Loaded offline helper"):
        admission.validate_r1_headroom(tmp_path / "outputs/r1","banking77","sft",root=tmp_path)


@pytest.mark.parametrize("name,mutate",[
    ("lifecycle.json",lambda x:x.update(target_created_at="2025-01-01T00:00:00+00:00")),
    ("lifecycle.json",lambda x:x.update(possible_orphans={"target":"unknown"})),
    ("lifecycle.json",lambda x:x.update(create_rejected=True)),
    ("lifecycle.json",lambda x:x.update(create_outcome_unknown=True)),
    ("lifecycle.json",lambda x:x.update(teardown_refused={"reason":"foreign incarnation"})),
    ("proposer-lifecycle.json",lambda x:x.update(created_at="2025-01-01T00:00:00+00:00")),
    ("target-ready-raw.json",lambda x:x["systemData"].update(createdAt="2025-01-01T00:00:00+00:00")),
    ("target-ready-raw.json",lambda x:x["properties"].update(versionUpgradeOption="OnceNewDefaultVersionAvailable")),
    ("template-postflight-raw.json",lambda x:x["body"]["properties"].update(version="6")),
    ("template-preflight-raw.json",lambda x:x["body"]["properties"].update(environmentVariables={"changed":True})),
    ("template-postflight-evidence.json",lambda x:x.update(raw_registry_sha256="0"*64)),
    ("template-postflight-comparison.json",lambda x:x.update(target_applied_version="6")),
])
def test_live_controls_and_incarnation_tamper_fail(fixture,name,mutate):
    f=fixture()
    with changed(f.out/name,mutate),pytest.raises(ValueError):
        admission.validate_r1_headroom(f.out,f.pack,"sft",root=f.root)


def test_missing_live_template_receipt_fails(fixture):
    f=fixture()
    (f.out / "template-preflight-raw.json").unlink()
    with pytest.raises(FileNotFoundError):
        admission.validate_r1_headroom(f.out,f.pack,"sft",root=f.root)


def test_already_absent_owned_target_is_valid(fixture):
    f=fixture()
    def mutate(life):
        target=life["teardown"]["target"]
        target["already_absent_at"]=target.pop("confirmed_absent_at")
    with changed(f.out/"lifecycle.json",mutate):
        assert admission.validate_r1_headroom(f.out,f.pack,"sft",root=f.root)["G1"]["passed"]


def test_contradictory_absence_receipts_fail(fixture):
    f=fixture()
    with changed(f.out/"lifecycle.json",lambda x:x["teardown"]["target"].update(already_absent_at="2027-01-01T00:00:00+00:00")),pytest.raises(ValueError,match="contradictory"):
        admission.validate_r1_headroom(f.out,f.pack,"sft",root=f.root)
