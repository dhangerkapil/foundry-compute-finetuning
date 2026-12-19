"""Offline adversarial registration checks with real payload reconstruction.

The original R1 admission boundary uses the small payload fixture. Resources
use fictional Settings; the source bundle is one exact copied helper file.
RFT proof checks use the real fifteen-operation verifier with synthetic raw
service receipts. These tests establish no live service or complete-source
execution result.
"""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

import pytest

from labs.hc4 import grader_project_probe as probe, r0, training_payload as payload
from labs.hc4 import training_registration as registration, training_transport as transport
from labs.hc4.tests.test_training_payload import prepared_input, write
from labs.hc4.tests.test_training_transport import grader_evidence, reseal, settings, work


@pytest.fixture
def registered_input(tmp_path, monkeypatch, prepared_input, work, grader_evidence):
    source = tmp_path / "labs/hc4/training_registration.py"
    source.parent.mkdir(parents=True)
    source.write_bytes(Path(registration.__file__).read_bytes())
    monkeypatch.setattr(registration, "SOURCES", (source.relative_to(tmp_path).as_posix(),))
    price = tmp_path / registration.PRICE_PATH
    write(price, {"fixture": "price-source", "sft_global_per_million": 6, "rft_global_per_hour": 80})
    loaded = []
    def configured(path):
        path = Path(path)
        assert path.parent == tmp_path
        alias = {".env": "primary", ".env.round3-secondary": "secondary"}[path.name]
        loaded.append(alias)
        return settings(alias)
    monkeypatch.setattr(transport.Settings, "load", configured)
    monkeypatch.setattr(transport, "make_transport", lambda *a, **k: pytest.fail("Offline registration built a cloud client"))
    hashes = {alias: value["account_sha256"] for alias, value in work.resources.items()}
    state = SimpleNamespace(root=tmp_path, source=source, price=price, resources=work.resources,
                            hashes=hashes, grader=grader_evidence, loaded=loaded)
    def build_payload(pack="b-code", rung="sft", *, recipe=None, resources=None, suffix="Use exact codes. Café."):
        admission, receipt, original, admission_calls = prepared_input(pack=pack, rung=rung, suffix=suffix)
        manifest = payload.prepare(admission, tmp_path / "outputs/prepared",
            resource_hashes=resources or hashes,
            rft_hyperparameters=(recipe or registration.RFT_RECIPE) if rung == "rft" else None, root=tmp_path)
        state.manifest_path = tmp_path / "outputs/prepared/payload-manifest.json"
        state.manifest, state.admission, state.admission_calls = manifest, admission, admission_calls
        return manifest
    def prepare(pack="b-code", rung="sft", **kwargs):
        build_payload(pack, rung, **kwargs)
        state.registration_path = tmp_path / "outputs/training-attempt/registration.json"
        state.value = registration.prepare(state.manifest_path, state.registration_path.parent,
            attempt_id="fixture-90a", suffix="fsi-hc4-fixture-90a", root=tmp_path,
            grader_folder=grader_evidence.folder if rung == "rft" else None)
        return state.value
    state.build_payload, state.prepare = build_payload, prepare
    return state


def save_registration(state, value):
    reseal(value, "registration_sha256")
    write(state.registration_path, value)


@pytest.mark.parametrize("pack,rung,slot,alias", [
    ("banking77", "sft", 1, "secondary"), ("b-code", "sft", 5, "primary"), ("b-code", "rft", 7, "primary")])
def test_full_offline_registration_reproduces_without_writes_or_cloud(registered_input, pack, rung, slot, alias):
    state = registered_input
    value = state.prepare(pack, rung)
    files = [path for path in state.root.rglob("*") if path.is_file()]
    before = {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in files}
    assert registration.verify(state.registration_path, root=state.root) == value
    assert before == {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in files}
    assert set(files) == {path for path in state.root.rglob("*") if path.is_file()}
    assert value["adapter_slot"] == slot and value["resource_alias"] == alias
    assert value["resources"] == state.resources and value["execution_enabled"] is False
    assert value["policy"] == {"lifetime_seconds": 1375 * 60,
                               "cancel_reserve_seconds": 30 * 60, "admission_seconds": 20 * 60}
    assert value["request_template"]["extra_body"] == {"trainingType": "GlobalStandard"}
    assert len(state.admission_calls) == 3
    if rung == "rft":
        assert value["grader_proof"]["operations"] == 15
        assert value["grader_proof"]["resource"] == state.resources["primary"]


def test_registration_independently_anchors_self_consistent_payload_resource_hashes(registered_input):
    state = registered_input
    state.build_payload(resources={"primary": "a" * 64, "secondary": "b" * 64})
    assert payload.verify(state.manifest_path, root=state.root) == state.manifest
    with pytest.raises(ValueError, match="actual configured resources"):
        registration.prepare(state.manifest_path, state.root / "outputs/training-attempt",
            attempt_id="fixture-90a", suffix="fsi-hc4-fixture-90a", root=state.root)
    assert not (state.root / "outputs/training-attempt").exists()


@pytest.mark.parametrize("recipe", [
    {"batch_size": 2, "n_epochs": 1, "compute_multiplier": 1, "eval_samples": 1},
    {"batch_size": 1, "n_epochs": 2, "compute_multiplier": 1, "eval_samples": 1},
    {"batch_size": 1, "n_epochs": 1, "compute_multiplier": 2, "eval_samples": 1},
    {"batch_size": 1, "n_epochs": 1, "compute_multiplier": 1, "eval_samples": 2},
    {"batch_size": 1, "n_epochs": 1, "compute_multiplier": 1, "eval_samples": 1, "learning_rate_multiplier": 0.3},
])
def test_registration_independently_anchors_valid_payload_rft_recipe(registered_input, recipe):
    state = registered_input
    state.build_payload(rung="rft", recipe=recipe)
    assert payload.verify(state.manifest_path, root=state.root)["hyperparameters"] == recipe
    with pytest.raises(ValueError, match="explicit Q113 recipe"):
        registration.prepare(state.manifest_path, state.root / "outputs/training-attempt",
            attempt_id="fixture-90a", suffix="fsi-hc4-fixture-90a", root=state.root,
            grader_folder=state.grader.folder)
    assert not (state.root / "outputs/training-attempt").exists()


def test_sft_cost_is_recomputed_from_prepared_messages_including_utf8_suffix(registered_input):
    state = registered_input
    value = state.prepare(suffix="Read café and 日本語 exactly.")
    entry = state.manifest["files"]["train"]
    rows = [json.loads(line) for line in (state.root / entry["path"]).read_bytes().splitlines()]
    byte_count = sum(len(message["content"].encode("utf-8")) for row in rows for message in row["messages"])
    character_count = sum(len(message["content"]) for row in rows for message in row["messages"])
    assert byte_count > character_count
    estimate = value["cost_estimate"]
    assert estimate["message_utf8_bytes"] == byte_count
    assert estimate["planning_tokens"] == byte_count + 32 * len(rows)
    assert estimate["estimate_usd"] == round((byte_count + 32 * len(rows)) * 6 / 1_000_000, 6)
    assert estimate["training_file_sha256"] == r0.sha(state.root / entry["path"])
    assert estimate["price_source"]["sha256"] == r0.sha(state.price)


def test_rft_maximum_uses_fixed_48_hours_with_original_price_source_binding(registered_input):
    state = registered_input
    value = state.prepare(rung="rft")
    estimate = value["cost_estimate"]
    assert estimate["maximum_hours"] == 48 and estimate["rate_per_hour"] == 80
    assert estimate["estimate_usd"] == 48 * 80
    assert estimate["price_source"] == {"path": registration.PRICE_PATH, "sha256": r0.sha(state.price)}


@pytest.mark.parametrize("change", [
    lambda value: value["policy"].update(lifetime_seconds=72 * 60 * 60),
    lambda value: value["cost_estimate"].update(estimate_usd=0),
    lambda value: value["request_template"]["method"]["supervised"]["hyperparameters"].update(batch_size=8),
    lambda value: value["resources"]["primary"].update(actual_base_url_sha256="c" * 64),
    lambda value: value["payload"].update(file_sha256="c" * 64),
    lambda value: value["source_sha256"].update({"labs/hc4/training_registration.py": "c" * 64}),
    lambda value: value.update(execution_enabled=True),
])
def test_registration_rehash_does_not_bypass_independent_reconstruction(registered_input, change):
    state = registered_input
    value = deepcopy(state.prepare())
    change(value)
    save_registration(state, value)
    with pytest.raises(ValueError, match="independently reproduced"):
        registration.verify(state.registration_path, root=state.root)


@pytest.mark.parametrize("what", ["source", "price", "manifest"])
def test_registration_refuses_bound_file_drift(registered_input, what):
    state = registered_input
    state.prepare()
    path = {"source": state.source, "price": state.price, "manifest": state.manifest_path}[what]
    path.write_bytes(path.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="loaded helper" if what == "source" else "independently reproduced"):
        registration.verify(state.registration_path, root=state.root)


@pytest.mark.parametrize("defect", ["raw-reward", "account-route", "secondary", "missing-result"])
def test_rft_registration_rechecks_original_exact_route_raw_grader_evidence(registered_input, defect):
    state = registered_input
    state.prepare(rung="rft")
    result = state.grader.folder / "primary-native-0.result.json"
    if defect == "raw-reward":
        value = probe._read(result)
        value["response"]["reward"] = 1.0
        write(result, value)
    elif defect == "missing-result":
        result.unlink()
    else:
        path = state.grader.folder / "registration.json"
        value = probe._read(path)
        if defect == "account-route":
            value["resource"]["route"] = "account"
        else:
            value["resource"] = state.resources["secondary"]
        reseal(value, "registration_sha256")
        write(path, value)
    with pytest.raises((ValueError, FileNotFoundError)):
        registration.verify(state.registration_path, root=state.root)


def test_verify_hashes_registration_before_parsing_to_detect_a_read_time_swap(registered_input, monkeypatch):
    state = registered_input
    state.prepare()
    read = registration._read
    def swapped(path):
        value = read(path)
        if path == state.registration_path:
            changed = deepcopy(value)
            changed["cost_estimate"]["estimate_usd"] = 0
            save_registration(state, changed)
        return value
    monkeypatch.setattr(registration, "_read", swapped)
    with pytest.raises(ValueError, match="changed|reproduced"):
        registration.verify(state.registration_path, root=state.root)


@pytest.mark.parametrize("artifact", ["validation", "validation-map", "train-map"])
def test_registration_rechecks_prepared_artifacts_after_resource_observation(registered_input, monkeypatch, artifact):
    state = registered_input
    state.build_payload()
    split = "train" if artifact == "train-map" else "validation"
    entry = state.manifest["files"][split]
    if artifact.endswith("-map"):
        entry = entry["row_map"]
    path = state.root / entry["path"]
    expected_resource = transport.expected_resource
    changed = []
    def observe(alias, coordination):
        value = expected_resource(alias, coordination)
        if not changed:
            path.write_bytes(path.read_bytes() + b"\n")
            changed.append(True)
        return value
    monkeypatch.setattr(transport, "expected_resource", observe)
    with pytest.raises(ValueError, match="changed|differ"):
        registration.prepare(state.manifest_path, state.root / "outputs/training-attempt",
            attempt_id="fixture-90a", suffix="fsi-hc4-fixture-90a", root=state.root)
    assert not (state.root / "outputs/training-attempt").exists()


def test_source_bindings_must_match_executing_copy_at_a_distinct_data_root(registered_input):
    state = registered_input
    assert registration._sources(state.root) == {
        "labs/hc4/training_registration.py": r0.sha(Path(registration.__file__))}
    state.source.write_bytes(state.source.read_bytes() + b"\n# A different prospective helper.\n")
    with pytest.raises(ValueError, match="loaded helper bundle"):
        registration._sources(state.root)


@pytest.mark.parametrize("changed_file", ["admission", "original-r1"])
def test_registration_retains_original_admission_bindings_after_payload_verification(
        registered_input, monkeypatch, changed_file):
    state = registered_input
    state.build_payload()
    path = (state.admission if changed_file == "admission"
            else state.root / "outputs/original-r1/proof.json")
    original = transport.expected_resource
    changed = []
    def observe(alias, coordination):
        value = original(alias, coordination)
        if not changed:
            path.write_bytes(path.read_bytes() + b"\n")
            changed.append(True)
        return value
    monkeypatch.setattr(transport, "expected_resource", observe)
    with pytest.raises(ValueError, match="evidence changed"):
        registration.prepare(state.manifest_path, state.root / "outputs/training-attempt",
            attempt_id="fixture-90a", suffix="fsi-hc4-fixture-90a", root=state.root)
    assert not (state.root / "outputs/training-attempt").exists()


def test_registration_rechecks_raw_grader_evidence_after_its_verifier_returns(registered_input, monkeypatch):
    state = registered_input
    state.build_payload(rung="rft")
    verifier = transport.verify_primary_grader_proof
    result = state.grader.folder / "primary-native-0.result.json"
    def after_verification(folder, resources):
        proof = verifier(folder, resources)
        result.write_bytes(result.read_bytes() + b"\n")
        return proof
    monkeypatch.setattr(transport, "verify_primary_grader_proof", after_verification)
    with pytest.raises(ValueError, match="evidence changed"):
        registration.prepare(state.manifest_path, state.root / "outputs/training-attempt",
            attempt_id="fixture-90a", suffix="fsi-hc4-fixture-90a", root=state.root,
            grader_folder=state.grader.folder)
    assert not (state.root / "outputs/training-attempt").exists()


def test_registration_rechecks_configured_resources_at_return(registered_input, monkeypatch):
    state = registered_input
    state.build_payload()
    original = transport.expected_resource
    calls = []
    def observe(alias, coordination):
        value = original(alias, coordination)
        calls.append(alias)
        if len(calls) > 2:
            value["account_sha256"] = "c" * 64
        return value
    monkeypatch.setattr(transport, "expected_resource", observe)
    with pytest.raises(ValueError, match="Configured training resources changed"):
        registration.prepare(state.manifest_path, state.root / "outputs/training-attempt",
            attempt_id="fixture-90a", suffix="fsi-hc4-fixture-90a", root=state.root)
    assert not (state.root / "outputs/training-attempt").exists()


@pytest.mark.parametrize("relative", ["harness/fsi_ft/__init__.py", "labs/hc4/__init__.py",
                                    "labs/round2/__init__.py", "labs/round3/__init__.py"])
def test_registered_package_initializers_are_pinned_and_refuse_drift(tmp_path, monkeypatch, relative):
    assert relative in registration.SOURCES
    loaded_root = Path(registration.__file__).resolve().parents[2]
    target = tmp_path / relative
    target.parent.mkdir(parents=True)
    target.write_bytes((loaded_root / relative).read_bytes())
    monkeypatch.setattr(registration, "SOURCES", (relative,))
    assert registration._sources(tmp_path) == {relative: r0.sha(loaded_root / relative)}
    target.write_bytes(target.read_bytes() + b"\n# Changed package import.\n")
    with pytest.raises(ValueError, match="loaded helper bundle"):
        registration._sources(tmp_path)


def test_real_live_credential_import_closure_is_fully_source_registered():
    """Import actual live boundaries in a fresh process; no auth or service calls."""
    root = Path(registration.__file__).resolve().parents[2]
    code = r'''
import json, os, sys
from pathlib import Path
root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root), str(root / "harness"), str(root / ".venv/Lib/site-packages")]
def offline(event, args):
    if event.startswith("socket.") or event == "subprocess.Popen":
        raise PermissionError("Import closure must not authenticate or call a service")
sys.addaudithook(offline)
from labs.hc4 import training_registration as registration
from labs.hc4 import training_driver, training_runtime, training_mutations, training_continuation
from labs.round2 import scoped_host
loaded = {}
prefix = os.path.normcase(os.path.normpath(str(root))) + os.sep
venv_prefix = os.path.normcase(os.path.normpath(str(root / ".venv"))) + os.sep
def local_absolute(filename):
    # This filter is lexical. Resolving every stdlib/site-package path can
    # dominate this check on Windows; only real local paths need filesystem IO.
    if not os.path.isabs(filename):
        return False
    candidate = os.path.normcase(os.path.normpath(filename))
    return candidate.startswith(prefix) and not candidate.startswith(venv_prefix)
for name, module in sorted(sys.modules.items()):
    filename = getattr(module, "__file__", None)
    project_module = name in {"labs", "fsi_ft"} or name.startswith(("labs.", "fsi_ft."))
    if name == "__main__":
        continue
    if not filename:
        if project_module:
            paths = list(getattr(module, "__path__", []))
            assert paths and all(local_absolute(path) for path in paths), (name, paths)
            assert all(Path(path).resolve().is_relative_to(root) for path in paths), (name, paths)
        continue
    if not local_absolute(filename):
        assert not project_module, (name, filename)
        continue
    path = Path(filename).resolve()
    assert path.is_relative_to(root) and not path.is_relative_to(root / ".venv"), (name, path)
    loaded[name] = path.relative_to(root).as_posix()
missing = {name: path for name, path in loaded.items() if path not in registration.SOURCES}
print(json.dumps({"missing": missing, "loaded": len(loaded)}, sort_keys=True))
'''
    result = subprocess.run([str(Path(sys._base_executable).resolve()), "-I", "-S", "-B", "-c", code, str(root)],
        capture_output=True, text=True, timeout=60, check=False)
    assert result.returncode == 0, result.stderr
    observed = json.loads(result.stdout)
    assert observed["loaded"] >= 50 and observed["missing"] == {}
