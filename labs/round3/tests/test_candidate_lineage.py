"""Recovery hosting proof and namespace isolation; no cloud or real datasets."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from labs.round3 import candidate_lineage as c
from labs.round3 import recovery_validation as r
from labs.round3.tests.test_recovery_validation import setup, admission, terminal

CID = "a-extract-e1-lr03-bs1-r1"


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def make_world(tmp_path, monkeypatch, pack="a-extract"):
    spec, amendment, args = setup()
    settings = SimpleNamespace(account_resource_id="fixture-account", openai_endpoint="https://fixture.example/openai/v1")
    account = hashlib.sha256(settings.account_resource_id.encode()).hexdigest()
    prereg_hash = put(tmp_path / r.REGISTRATION, spec)
    source_hashes = {}
    for name in c.FROZEN_RECOVERY_SOURCES:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("unchanged fixture " + name, encoding="utf-8")
        source_hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    amendment["original_preregistration_sha256"] = prereg_hash
    amendment["versioned_validation_contract"]["sha256"] = source_hashes[r.SOURCE]
    amendment_hash = put(tmp_path / r.AMENDMENT, amendment)
    args.update(pack=pack, original_preregistration_sha256=prereg_hash, amendment_sha256=amendment_hash,
                schema_hashes={f"data/schemas/round3/{pack}.fixture.schema.json": "f" * 64})
    original_id = f"{pack}-e1-lr03"
    original_folder = c.paths(original_id, root=tmp_path)["training"]
    original_intent = {"task": "T83", "candidate_id": original_id, "pack": pack,
        "model": "gpt-oss-20b", "training_type": "global", "account_sha256": account,
        "hyperparameters": {"n_epochs": 1, "learning_rate_multiplier": .3},
        "input_hashes": deepcopy(spec["inputs"][pack]["hashes"]), "schema_hashes": deepcopy(args["schema_hashes"]),
        "preregistration_sha256": prereg_hash, "preregistration_commit": "c" * 40,
        "training_file": "file-originaltrain", "validation_file": "file-originalval", "suffix": "fsi-original"}
    original_response = {"id": "ftjob-original", "model": "gpt-oss-20b-11", "created_at": 1797180000,
        **{k: original_intent[k] for k in ("training_file", "validation_file", "suffix")}}
    original = {**original_intent, "response": original_response}
    put(original_folder / "intent.json", original_intent)
    put(original_folder / "submit.json", original)
    trigger = None
    if pack != "a-extract":
        value = {**original_response, "status": "failed", "finished_at": 1797181000,
                 "fine_tuned_model": None, "error": {"message": "Out Of Memory!"}}
        sha = put(original_folder / "status.json", value)
        trigger = {"candidate_id": original_id, "job_id": value["id"], "status": "failed",
                   "error_message": value["error"]["message"], "status_sha256": sha}
    contract = r.build_contract(spec, amendment, **args, oom_trigger=trigger)
    cid = contract["candidate_ids"][0]
    value = admission(contract)
    value.update(candidate_id=cid, training_type="global", account_sha256=account,
        original_guard_plan_sha256=contract["original_guard_plan_sha256"],
        source_hashes=source_hashes, source_commits={name: "c" * 40 for name in c.FROZEN_RECOVERY_SOURCES},
        amendment_commit="c" * 40)
    value["response"]["created_at"] = int(contract["created_epoch"] + 100)
    value["response"]["hyperparameters"] = deepcopy(value["hyperparameters"])
    status = terminal(value)
    status["trained_tokens"] = 100
    summary = {"task": "T83", "attempt_id": cid, "original_candidate_id": original_id,
        "job_id": status["id"], "status": status["status"], "model": status["model"],
        "fine_tuned_model": status["fine_tuned_model"], "requested_hyperparameters": deepcopy(value["hyperparameters"]),
        "observed_hyperparameters": deepcopy(status["hyperparameters"]),
        "original_preregistration_sha256": prereg_hash, "amendment_sha256": amendment_hash}
    layout = c.paths(cid, root=tmp_path)
    folder = layout["training"]
    put(folder / "intent.json", {k: v for k, v in value.items() if k != "response"})
    put(folder / "submit.json", value)
    put(folder / "status.json", status)
    put(folder / "summary.json", summary)
    journal = {"status": "recorded", "response": deepcopy(value["response"]),
        "contract": {"api_version": c.jobs.API_VERSION,
        "endpoint_sha256": hashlib.sha256(settings.openai_endpoint.encode()).hexdigest(),
        "extra_body": {"trainingType": "GlobalStandard"}, "model": "gpt-oss-20b",
        "suffix": value["suffix"], "training_file": value["training_file"], "validation_file": value["validation_file"],
        "method": {"type": "supervised", "supervised": {"hyperparameters": deepcopy(value["hyperparameters"])}}}}
    put(layout["training_local"] / "job.json", journal)
    committed_reads = []
    def committed(root, relative):
        committed_reads.append(relative)
        return (root / relative).read_bytes()
    def contract_loader(requested_pack, *, root, oom_trigger=None):
        assert requested_pack == pack and Path(root) == tmp_path
        return r.build_contract(spec, amendment, **args, oom_trigger=oom_trigger)
    monkeypatch.setattr(r, "_committed", committed)
    monkeypatch.setattr(r, "load_contract", contract_loader)
    monkeypatch.setattr(c, "_commit", lambda root, path: "c" * 40)
    return SimpleNamespace(cid=cid, folder=folder, root=tmp_path, admission=value, status=status,
        summary=summary, contract=contract, settings=settings, journal=journal, paths=layout,
        original=original, original_folder=original_folder, committed_reads=committed_reads)


@pytest.fixture
def world(tmp_path, monkeypatch):
    return make_world(tmp_path, monkeypatch)


def checked(world, **kwargs):
    return c.checked_training(world.cid, root=world.root, **kwargs)


def test_distinct_original_and_recovery_namespaces(tmp_path):
    original, recovery = c.paths("a-extract-e1-lr03", root=tmp_path), c.paths(CID, root=tmp_path)
    assert original["validation_public"] == tmp_path / "evidence/round3/validation/a-extract-e1-lr03"
    assert recovery["validation_public"] == tmp_path / "evidence/round3/recovery/bs1-r1/validation" / CID
    assert not set(original.values()) & set(recovery.values())
    assert c.parse(CID)["batch_size"] == 1
    assert c.parse(CID)["original_candidate_id"] == "a-extract-e1-lr03"


@pytest.mark.parametrize("cid", ["../" + CID, CID + "/x", CID + "-bs1-r1", "a-extract-e4-lr03-bs1-r1", "a-extract-e1-lr01-bs1-r1"])
def test_only_exact_frozen_id_spellings(cid):
    with pytest.raises(ValueError): c.parse(cid)


def test_successful_individual_recovery_needs_no_other_epoch_terminals(world):
    result = checked(world, settings=world.settings)
    lineage = result["lineage"]
    assert lineage["candidate_id"] == world.cid and lineage["batch_size"] == 1
    assert lineage["recovery_contract_sha256"] == result["contract"]["contract_sha256"]
    assert lineage["preregistration_commit"] == "c" * 40
    assert set(lineage["training_bindings"]) == {"intent.json", "submit.json", "status.json", "summary.json"}
    assert all(ref["path"].startswith("evidence/round3/recovery/bs1-r1/training/") for ref in result["training_references"].values())
    assert not any("e2-" in name or "e3-" in name for name in world.committed_reads)


@pytest.mark.parametrize("field", ["model", "job_id", "attempt_id", "observed_hyperparameters", "amendment_sha256"])
def test_summary_cannot_relabel_model_or_recipe(world, field):
    value = deepcopy(world.summary); value[field] = "changed"
    put(world.folder / "summary.json", value)
    with pytest.raises(ValueError, match="summary"): checked(world)


@pytest.mark.parametrize("state", ["running", "pending", "cancelled", "canceled"])
def test_interrupted_recovery_never_authorizes_host_or_failed_candidate(world, state):
    value = deepcopy(world.status); value.update(status=state, fine_tuned_model=None)
    put(world.folder / "status.json", value)
    with pytest.raises(ValueError, match="not completed"): checked(world, require_success=False)


def test_failed_training_is_metadata_only(world):
    value = deepcopy(world.status); value.update(status="failed", fine_tuned_model=None)
    summary = deepcopy(world.summary); summary.update(status="failed", fine_tuned_model=None)
    put(world.folder / "status.json", value); put(world.folder / "summary.json", summary)
    assert checked(world, require_success=False)["lineage"]["model"] is None
    with pytest.raises(ValueError, match="successful"): checked(world)


@pytest.mark.parametrize("change", ["account", "journal_response", "journal_contract", "source", "original_schema", "original_account", "intent"])
def test_recovery_exact_admission_and_sources_cannot_drift(world, change):
    if change == "account":
        world.settings.account_resource_id = "another-account"
    elif change.startswith("journal"):
        value = deepcopy(world.journal)
        if change == "journal_response": value["response"]["id"] = "ftjob-other"
        else: value["contract"]["model"] = "other-model"
        put(world.paths["training_local"] / "job.json", value)
    elif change == "source":
        (world.root / c.FROZEN_RECOVERY_SOURCES[0]).write_bytes(b"changed")
    elif change.startswith("original"):
        value = deepcopy(world.original)
        if change == "original_schema": value["schema_hashes"] = {}
        else: value["account_sha256"] = "9" * 64
        put(world.original_folder / "intent.json", {k: v for k, v in value.items() if k != "response"})
        put(world.original_folder / "submit.json", value)
    else:
        value = json.loads((world.folder / "intent.json").read_bytes()); value["suffix"] = "other"
        put(world.folder / "intent.json", value)
    with pytest.raises(ValueError): checked(world, settings=world.settings)


def test_conditional_pack_has_independent_oom_before_admission(tmp_path, monkeypatch):
    world = make_world(tmp_path, monkeypatch, pack="a-code")
    assert checked(world)["contract"]["oom_trigger"]["candidate_id"] == "a-code-e1-lr03"
    path = world.original_folder / "status.json"
    value = json.loads(path.read_bytes()); value["finished_at"] = world.admission["response"]["created_at"] + 1
    put(path, value)
    with pytest.raises(ValueError, match="before admission"): checked(world)


def test_conditional_trigger_uses_earliest_valid_finish_not_epoch_order(tmp_path, monkeypatch):
    world = make_world(tmp_path, monkeypatch, pack="a-code")
    later = json.loads((world.original_folder / "status.json").read_bytes())
    later["finished_at"] = world.admission["response"]["created_at"] + 1
    put(world.original_folder / "status.json", later)
    original = deepcopy(world.original)
    original.update(candidate_id="a-code-e2-lr03", hyperparameters={"n_epochs": 2, "learning_rate_multiplier": .3})
    original["response"]["id"] = "ftjob-original2"
    folder = c.paths("a-code-e2-lr03", root=tmp_path)["training"]
    put(folder / "intent.json", {k: v for k, v in original.items() if k != "response"})
    put(folder / "submit.json", original)
    before = {**original["response"], "status": "failed", "finished_at": 1797181000,
              "fine_tuned_model": None, "error": {"message": "Out Of Memory!"}}
    put(folder / "status.json", before)
    assert checked(world)["contract"]["oom_trigger"]["candidate_id"] == "a-code-e2-lr03"


def test_ongoing_host_rechecks_immutable_receipts_without_dataset_or_git_reads(world, monkeypatch):
    lineage = checked(world, settings=world.settings)["lineage"]
    monkeypatch.setattr(r, "_committed", lambda *a: pytest.fail("repeated committed-data read"))
    monkeypatch.setattr(r, "load_contract", lambda *a, **k: pytest.fail("repeated full contract read"))
    assert c.recheck_training(world.cid, lineage, root=world.root, settings=world.settings) == lineage
    put(world.folder / "summary.json", {**world.summary, "extra": "changed bytes"})
    with pytest.raises(ValueError, match="receipt changed"):
        c.recheck_training(world.cid, lineage, root=world.root, settings=world.settings)


def test_original_ids_never_enter_recovery_contract(world):
    with pytest.raises(ValueError, match="unchanged original"):
        c.checked_training("a-extract-e1-lr03", root=world.root)
