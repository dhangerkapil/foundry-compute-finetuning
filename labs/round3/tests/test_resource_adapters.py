"""Resource adapter routing/account isolation; resource contracts have separate tests."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from labs.round3 import candidate_lineage, capture, evaluate, recovery_select, recovery_validation, validate_one
from labs.round3.tests.test_recovery_select import world
from labs.round3.tests.test_candidate_lineage import make_world, put


@pytest.fixture
def resource_lineage(tmp_path, monkeypatch):
    """Real Q80 validation on a fixture filesystem; only Git reads are replaced."""
    from labs.round3 import resource_recovery as resource
    value = make_world(tmp_path, monkeypatch, pack="b-code")
    # make_world replaces committed-byte and commit-id reads. Retrospective
    # source verification is the same Git boundary, with exact fixture checks.
    def historical_source(root, relative, digest, commit):
        allowed = set(candidate_lineage.FROZEN_RECOVERY_SOURCES) | set(resource.ADMISSION_SOURCES)
        if Path(root) != tmp_path or relative not in allowed or commit != "c" * 40:
            raise ValueError("Historical training source fixture has a different path or commit")
        raw = (tmp_path / relative).read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("Historical training source bytes differ from the admitted hash")
        return raw
    monkeypatch.setattr(candidate_lineage, "historical_training_source", historical_source)
    original_status_path = value.original_folder / "status.json"
    original_status = json.loads(original_status_path.read_bytes())
    original_status["hyperparameters"] = {"n_epochs": 1, "learning_rate_multiplier": .3}
    put(original_status_path, original_status)
    primary = value.settings
    target = SimpleNamespace(account_resource_id="fixture-secondary-account",
                             openai_endpoint="https://secondary.example/openai/v1")
    sources = {}
    for name in resource.ADMISSION_SOURCES:
        path = tmp_path / name
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("unchanged resource fixture " + name, encoding="utf-8")
        sources[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    amendment = {"schema_version": 1, "task": "T83", "kind": resource.KIND,
        "authority_question": "Q80", "created_at": "2026-12-13T19:30:00+00:00",
        "delete_by": resource.FINAL_HORIZON, "primary": resource._binding(primary),
        "cancel_margin_seconds": 1800, "terminal_receipt_drain_seconds": 900,
        "target": resource._binding(target), "packs": list(resource.PACKS), "epochs": [1, 2, 3],
        "hyperparameters": {"batch_size": 1, "learning_rate_multiplier": .3},
        "expected_candidate_ids": [resource._cid(p, e) for e in (1, 2, 3) for p in resource.PACKS],
        "source_hashes": sources, "source_commits": {name: "c" * 40 for name in sources},
        "input_hashes": {p: value.contract["input_hashes"] for p in resource.PACKS},
        "original_preregistration_sha256": value.contract["original_preregistration_sha256"],
        "q79_amendment_sha256": value.contract["amendment_sha256"]}
    sha = put(resource.amendment_path(root=tmp_path), amendment)
    trigger = candidate_lineage._oom_trigger(tmp_path, "b-code", resource._date(amendment["created_at"]) + 100)
    # make_world supplies a primary-resource Q79 admission. Replace its target
    # binding before Q80 derives the cutoff from already-admitted candidates.
    # A real Q79 admission in this namespace must remain a hard rejection.
    admission = deepcopy(value.admission)
    admission.update(account_sha256=amendment["target"]["account_sha256"],
        target_endpoint_sha256=amendment["target"]["endpoint_sha256"],
        resource_amendment_sha256=sha, resource_amendment_commit="c" * 40,
        created_epoch=resource._date(amendment["created_at"]), delete_by_epoch=resource._date(amendment["delete_by"]),
        source_hashes=sources, source_commits=amendment["source_commits"])
    admission["response"]["created_at"] = int(admission["created_epoch"] + 100)
    put(value.folder / "intent.json", {k: v for k, v in admission.items() if k != "response"})
    put(value.folder / "submit.json", admission)
    contract = resource.load_contract("b-code", root=tmp_path, oom_trigger=trigger)
    status = deepcopy(value.status)
    status["created_at"] = admission["response"]["created_at"]
    status["finished_at"] = status["created_at"] + 100
    journal = deepcopy(value.journal)
    journal["response"] = deepcopy(admission["response"])
    journal["contract"]["endpoint_sha256"] = amendment["target"]["endpoint_sha256"]
    put(value.folder / "status.json", status)
    put(value.paths["training_local"] / "job.json", journal)
    value.admission, value.status, value.contract = admission, status, contract
    value.primary, value.settings, value.amendment = primary, target, amendment
    return value


def test_resource_lineage_validates_both_resources_and_endpoint_hash_conventions(resource_lineage):
    value = resource_lineage
    checked = candidate_lineage.checked_training(value.cid, root=value.root, settings=value.settings)
    lineage = checked["lineage"]
    assert lineage["training_account_sha256"] == value.amendment["target"]["account_sha256"]
    assert lineage["training_account_sha256"] != value.original["account_sha256"]
    assert lineage["training_endpoint_sha256"] != lineage["training_endpoint_identity_sha256"]
    assert lineage["training_endpoint_sha256"] == value.amendment["target"]["endpoint_sha256"]
    assert lineage["training_endpoint_identity_sha256"] == value.amendment["target"]["serving_endpoint_sha256"]
    assert candidate_lineage.recheck_training(value.cid, lineage, root=value.root, settings=value.settings) == lineage


@pytest.mark.parametrize("change", ["account", "endpoint", "admission_endpoint", "amendment", "source"])
def test_resource_lineage_rejects_target_or_authority_drift(resource_lineage, change):
    from labs.round3 import resource_recovery as resource
    value = resource_lineage
    if change == "account":
        value.settings.account_resource_id = value.primary.account_resource_id
    elif change == "endpoint":
        value.settings.openai_endpoint = value.primary.openai_endpoint
    elif change == "admission_endpoint":
        admission = deepcopy(value.admission)
        admission["target_endpoint_sha256"] = value.amendment["target"]["serving_endpoint_sha256"]
        put(value.folder / "intent.json", {k: v for k, v in admission.items() if k != "response"})
        put(value.folder / "submit.json", admission)
    elif change == "amendment":
        amendment = deepcopy(value.amendment)
        amendment["target"]["account_sha256"] = "0" * 64
        put(resource.amendment_path(root=value.root), amendment)
    else:
        (value.root / resource.ADMISSION_SOURCES[0]).write_text("changed", encoding="utf-8")
    with pytest.raises(ValueError):
        candidate_lineage.checked_training(value.cid, root=value.root, settings=value.settings)


def test_resource_lineage_cannot_drop_resource_binding_after_host_admission(resource_lineage):
    value = resource_lineage
    lineage = candidate_lineage.checked_training(value.cid, root=value.root, settings=value.settings)["lineage"]
    original_only = {k: v for k, v in lineage.items() if k not in candidate_lineage.RESOURCE_LINEAGE_KEYS}
    with pytest.raises(ValueError, match="cannot drop"):
        candidate_lineage.recheck_training(value.cid, original_only, root=value.root, settings=value.settings)


@pytest.mark.parametrize("change", [None, "account", "endpoint", "raw_endpoint", "resource_metadata"])
def test_capture_plan_binds_authorized_resource_with_serving_endpoint_hash(resource_lineage, monkeypatch, change):
    value = resource_lineage
    proof = candidate_lineage.checked_training(value.cid, root=value.root, settings=value.settings)
    lineage, refs = proof["lineage"], proof["training_references"]
    # Training proof is independently exercised above; isolate its capture binding.
    monkeypatch.setattr(candidate_lineage, "checked_training", lambda *a, **k: proof)
    monkeypatch.setattr(evaluate, "_training_evidence", lambda *a, **k: (refs, value.admission, value.status))
    hashes = {}
    for name in evaluate.RESOURCE_CAPTURE_SOURCES:
        path = value.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists(): path.write_text("capture source " + name, encoding="utf-8")
        hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
    records = [{"binding_sha256": "a" * 64}]
    plan = {"task": "T83", "candidate_id": value.cid, "pack": "b-code", "split": "round3/val",
        "job_id": lineage["job_id"], "model": lineage["model"], "options": {},
        "preregistration_sha256": lineage["preregistration_sha256"],
        "preregistration_commit": lineage["preregistration_commit"],
        "records_sha256": evaluate.canonical_hash([r["binding_sha256"] for r in records]),
        "identity": {"model": {"name": lineage["model"]}, "deployment": "fixture-deployment",
                     "account_sha256": lineage["training_account_sha256"],
                     "endpoint_sha256": lineage["training_endpoint_identity_sha256"]},
        "source_hashes": hashes, "training_admission_sha256": refs["admission"]["sha256"],
        "training_status_sha256": refs["status"]["sha256"], "training_summary_sha256": refs["summary"]["sha256"],
        **{key: lineage[key] for key in ("batch_size", "amendment_sha256", "recovery_contract_sha256",
                                       *candidate_lineage.RESOURCE_LINEAGE_KEYS)}}
    if change == "account": plan["identity"]["account_sha256"] = value.amendment["primary"]["account_sha256"]
    elif change == "endpoint": plan["identity"]["endpoint_sha256"] = "0" * 64
    elif change == "raw_endpoint": plan["identity"]["endpoint_sha256"] = lineage["training_endpoint_sha256"]
    elif change == "resource_metadata":
        for key in candidate_lineage.RESOURCE_LINEAGE_KEYS: plan.pop(key)
        plan["source_hashes"] = {k: v for k, v in hashes.items() if k in evaluate.RECOVERY_CAPTURE_SOURCES}
    path = value.paths["validation_public"] / "plan.json"
    sha = put(path, plan)
    reference = {"path": path.relative_to(value.root).as_posix(), "sha256": sha}
    args = dict(root=value.root, cid=value.cid, pack="b-code", epochs=1, job_id=lineage["job_id"],
        model=lineage["model"], records=records, spec={"request_options": {"b-code": {}}},
        prereg_sha=lineage["preregistration_sha256"])
    if change is None:
        assert evaluate._capture_plan(reference, **args)[0] == plan
    else:
        with pytest.raises(ValueError, match="resource differs"):
            evaluate._capture_plan(reference, **args)


@pytest.fixture
def resource_pool(monkeypatch):
    """Stub only the resource module's separately tested contract normalization."""
    base, originals, recoveries = world("b-code")
    contract = {**deepcopy(base), "kind": "round3-recovery-resource-q80", "q79_contract": deepcopy(base),
        "primary_account_sha256": "1" * 64, "target_account_sha256": "2" * 64,
        "target_endpoint_sha256": "3" * 64, "target_serving_endpoint_sha256": "4" * 64,
        "resource_amendment_sha256": "5" * 64}
    contract["contract_sha256"] = recovery_select.canonical_hash({k: v for k, v in contract.items() if k != "contract_sha256"})
    for entry in recoveries.values():
        entry["admission"].update(account_sha256="2" * 64, resource_amendment_sha256="5" * 64)
    original_adapter = recovery_select._adapter
    class Adapter:
        @staticmethod
        def validate_original_schemas(original, value):
            return recovery_validation.validate_original_schemas(original, base)
        @staticmethod
        def checked_terminal(admission, terminal, value):
            result = recovery_validation.checked_terminal(admission, terminal, base)
            return {**result, "contract_sha256": value["contract_sha256"]}
    monkeypatch.setattr(recovery_select, "_adapter", lambda value: Adapter if value["kind"] == contract["kind"] else original_adapter(value))
    return contract, originals, recoveries, base


def test_explicit_resource_pool_keeps_originals_primary_and_recovery_one_target(resource_pool):
    contract, originals, recoveries, _ = resource_pool
    value = recovery_select.validate_terminal_pool(originals, recoveries, contract)
    assert value["training_account_sha256"] == "2" * 64
    assert value["resource_amendment_sha256"] == "5" * 64
    assert all(row["role"] == "supplementary" for row in value["originals"])
    assert not value["heldout_eligible"]


@pytest.mark.parametrize("change", ["primary", "one_recovery", "whole_recovery", "no_amendment"])
def test_resource_pool_rejects_swaps_and_unapproved_account_mix(resource_pool, change):
    contract, originals, recoveries, base = resource_pool
    if change == "primary":
        for entry in originals.values(): entry["admission"]["account_sha256"] = "2" * 64
    elif change == "one_recovery": next(iter(recoveries.values()))["admission"]["account_sha256"] = "3" * 64
    elif change == "whole_recovery":
        for entry in recoveries.values(): entry["admission"]["account_sha256"] = "3" * 64
    else: contract = base
    with pytest.raises(ValueError, match="account"):
        recovery_select.validate_terminal_pool(originals, recoveries, contract)


def test_source_scope_adds_resource_code_only_for_an_explicit_resource_admission(tmp_path):
    cid = "b-code-e1-lr03-bs1-r1"
    assert capture.sources_for(cid, root=tmp_path) == capture.RECOVERY_SOURCES
    folder = candidate_lineage.paths(cid, root=tmp_path)["training"]
    folder.mkdir(parents=True)
    (folder / "submit.json").write_text(json.dumps({"resource_amendment_sha256": "a" * 64}))
    assert capture.sources_for(cid, root=tmp_path) == capture.RESOURCE_SOURCES
    assert "labs/round3/resource_recovery.py" in validate_one.sources_for(cid, root=tmp_path)
    assert capture.sources_for("b-code-e1-lr03", root=tmp_path) == capture.SOURCES


def test_partial_resource_lineage_cannot_silently_become_primary():
    assert candidate_lineage.resource_keys({"batch_size": 1}) == ()
    for key in candidate_lineage.RESOURCE_LINEAGE_KEYS:
        with pytest.raises(ValueError, match="every exact resource binding"):
            candidate_lineage.resource_keys({key: "a" * 64})
    value = {key: "a" * 64 for key in candidate_lineage.RESOURCE_LINEAGE_KEYS}
    assert candidate_lineage.resource_keys(value) == candidate_lineage.RESOURCE_LINEAGE_KEYS


@pytest.mark.parametrize("name", [".env", ".env.round3-secondary"])
def test_validation_env_file_route_is_repo_scoped(tmp_path, name):
    assert capture.env_file_path(name, root=tmp_path) == tmp_path / name


@pytest.mark.parametrize("name", ["../.env", ".env.some-other-project", "sub/.env"])
def test_validation_env_file_rejects_unmapped_files(tmp_path, name):
    with pytest.raises(ValueError, match="primary or round-3 secondary"):
        capture.env_file_path(name, root=tmp_path)


def test_capture_cli_passes_selected_environment_settings(tmp_path, monkeypatch):
    seen, settings = {}, object()
    monkeypatch.setattr(capture, "ROOT", tmp_path)
    monkeypatch.setattr(capture.Settings, "load", lambda path: seen.setdefault("env", path) and settings)
    monkeypatch.setattr("sys.argv", ["capture", "--candidate", "b-code-e1-lr03-bs1-r1", "--env-file", ".env.round3-secondary"])
    def run(cid, **kwargs):
        seen.update(cid=cid, settings=kwargs["settings"])
        return {"n": 300}
    monkeypatch.setattr(capture, "capture", run)
    capture.main()
    assert seen["env"] == tmp_path / ".env.round3-secondary" and seen["settings"] is settings


def test_validation_cli_passes_secondary_settings_into_owned_lifecycle(tmp_path, monkeypatch):
    seen, settings = {}, object()
    monkeypatch.setattr(validate_one, "ROOT", tmp_path)
    monkeypatch.setattr(validate_one.Settings, "load", lambda path: seen.setdefault("env", path) and settings)
    monkeypatch.setattr("sys.argv", ["validate", "--candidate", "b-code-e1-lr03-bs1-r1", "--env-file", ".env.round3-secondary"])
    def run(actual, cid, **kwargs):
        seen.update(settings=actual, cid=cid)
        return {"candidate_id": cid, "status": "complete", "receipt": {}, "failures": [], "cleanup": {}}
    monkeypatch.setattr(validate_one, "run", run)
    with pytest.raises(SystemExit) as result: validate_one.main()
    assert result.value.code == 0
    assert seen["env"] == tmp_path / ".env.round3-secondary" and seen["settings"] is settings
