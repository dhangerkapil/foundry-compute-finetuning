"""Synthetic validation-only matrix; no workshop held-out inputs or cloud calls."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

from jsonschema import ValidationError
import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round2 import evaluate, freeze_eval as f, infer


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n").encode()


@pytest.fixture(scope="module")
def matrix(tmp_path_factory):
    root = tmp_path_factory.mktemp("freeze-matrix")
    def put(relative, value):
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        content = encoded(value)
        path.write_bytes(content)
        return {"path": relative, "sha256": hashlib.sha256(content).hexdigest()}
    environment = {"account_sha256": "a" * 64, "endpoint_sha256": "b" * 64, "tenant_sha256": "c" * 64}
    options = {track: {"reasoning_effort": "medium" if track == "a" else "high", "max_completion_tokens": 8192, "temperature": 1.0}
               for track in ("a", "b")}
    recipe = {"task": "T78", "variant": "round2", "model": "gpt-oss-20b", "held_out_unlock": False,
              "request_candidates": list(options.values())}
    recipe_ref = put("evidence/round2/recipe.json", recipe)
    selection = {"status": "selected", "recipe_sha256": recipe_ref["sha256"], "tracks": {
        "a": {"epochs": 1, "learning_rate_multiplier": .3, "job_id": "ftjob-round2-a-extract", "request_options": options["a"]},
        "b": {"epochs": 1, "learning_rate_multiplier": .3, "job_id": "ftjob-round2-b-code", "request_options": options["b"]}}}
    spec = {"schema_version": 1, "task": "T78", "recipe": recipe_ref,
            "selection": put("evidence/round2/selection.json", selection), "environment": environment, "packs": {}}
    records = {}
    for pack in sorted(evaluate.PACKS):
        records[pack] = [{"id": f"{pack}-val-{i}", "pack": pack, "split": "val", "variant": "round2",
            "source_sha256": hashlib.sha256(pack.encode()).hexdigest(), "subtask": "invented", "difficulty": "fixture",
            "messages": [{"role": "system", "content": "Return one JSON code A or B."},
                         {"role": "user", "content": f"Invented {pack} document {i}"}],
            "input": f"Invented {pack} document {i}", "gold": {"code": "A"},
            "schema": {"type": "object", "properties": {"code": {"enum": ["A", "B", "UNKNOWN"]}},
                       "required": ["code"], "additionalProperties": False}} for i in range(200)]
        spec["packs"][pack] = {}
        for role in f.ROLES:
            requested = deepcopy(options[pack[0]] if role in f.TWENTY_B else options["a"])
            name = "fsi-r2-" + (role if role in ("base20b", "oss120b", "frontier") else role + "-" + pack) + "-fixture"
            model = {"name": "gpt-oss-120b" if role == "oss120b" else "gpt-6-astra" if role == "frontier"
                     else f"gpt-oss-20b-11.ft-{role}-{pack}", "format": "OpenAI-OSS", "version": "fixture-v1"}
            identity = {**environment, "deployment": name, "model": model, "created_at": "2026-12-12T00:00:00Z",
                "sku": {"name": "GlobalStandard", "capacity": 100}, "rate_limits": [
                    {"key": "request", "count": 100, "renewalPeriod": 60},
                    {"key": "token", "count": 100000, "renewalPeriod": 60}]}
            arm = {"name": name, "sku": deepcopy(identity["sku"]), "systemData": {"createdAt": identity["created_at"]},
                   "properties": {"model": deepcopy(model), "provisioningState": "Succeeded", "rateLimits": deepcopy(identity["rate_limits"])},
                   "tags": {"workshop": "fsi-ft"}}
            receipt = {"account_sha256": environment["account_sha256"], "name": name, "deployment": arm}
            if role == "base20b":
                asset = "azureml://registries/azure-huggingface/models/openai--gpt-oss-20b/versions/10"
                request = {"sku": {"name": "GlobalManagedCompute", "capacity": 1}, "properties": {
                    "model": asset, "deploymentTemplate": "azureml://registries/azure-huggingface/deploymenttemplates/openai--gpt-oss-20b--128k-nvidia-a100/versions/1",
                    "acceleratorType": "A100_80GB", "versionUpgradeOption": "NoAutoUpgrade"}}
                identity["model"] = {"name": "gpt-oss-20b", "version": "10", "asset_id": asset}
                identity["sku"] = deepcopy(request["sku"])
                identity.pop("rate_limits")
                identity["managed_compute"] = {"create_requested_at": "2026-12-12T00:00:10Z", "accepted_at": "2026-12-12T00:01:00Z",
                    "delete_by": "2026-12-12T02:00:00Z", "deployment_created_at": "2026-12-12T00:00:20Z", "request_sha256": canonical_hash(request)}
                receipt.update(status="ready", request=request, created_at=identity["created_at"], lifetime_seconds=7200,
                    model_asset_version="10", weight_lineage_equivalence="UNVERIFIED: synthetic fixture",
                    **{k: identity["managed_compute"][k] for k in ("create_requested_at", "accepted_at", "delete_by")})
                receipt["deployment"] = {"name": name, "sku": deepcopy(request["sku"]),
                    "systemData": {"createdAt": identity["managed_compute"]["deployment_created_at"]},
                    "properties": {**deepcopy(request["properties"]), "provisioningState": "Succeeded"}}
            ref = put(f"evidence/round2/calibration-receipts/{pack}-{role}.json", receipt)
            item = {"identity": identity, "request_options": requested, "deployment_receipt": ref, "model_receipt": ref}
            if role in ("round1", "round2"):
                job = f"ftjob-{role}-{pack}"
                admission = {"pack": pack, "account_sha256": environment["account_sha256"], "response": {"id": job, "model": "gpt-oss-20b-11"},
                             "training_file": f"file-{role}-{pack}-train", "validation_file": f"file-{role}-{pack}-val"}
                hp = {"n_epochs": 1, "learning_rate_multiplier": .3}
                if role == "round1":
                    admission["requested_hyperparameters"] = {"n_epochs": 1}
                    folder = f"evidence/{'lab01' if pack.endswith('extract') else 'lab02'}/track{pack[0].upper()}"
                    admission_path, status_path = folder + "/training-submit.json", folder + "/training-status.json"
                else:
                    admission.update(recipe_sha256=recipe_ref["sha256"], hyperparameters=hp, candidate_id=f"{pack}-e1-lr03")
                    folder = f"evidence/round2/training/{pack}-e1-lr03"
                    admission_path, status_path = folder + "/submit.json", folder + "/status.json"
                status = {"id": job, "status": "succeeded", "fine_tuned_model": model["name"], "model": "gpt-oss-20b-11",
                          "hyperparameters": hp, "training_file": admission["training_file"], "validation_file": admission["validation_file"]}
                item["training_admission"], item["model_receipt"] = put(admission_path, admission), put(status_path, status)
            contract = {"schema_version": 1, "pack": pack, "key": role + "-calibration", "split": "val", "variant": "round2",
                        "n": 200, "limit": None, "samples_per_item": 2, "sdk_max_retries": 0,
                        "identity": identity, "options": requested, "source_sha256": records[pack][0]["source_sha256"],
                        "records_sha256": canonical_hash(records[pack]), "implementation_sha256": {
                            k: v for k, v in f.source_hashes().items() if k in ("infer", "evaluate")}}
            envelopes, scored = [], []
            for i, record in enumerate(records[pack]):
                samples = []
                for index in (0, 1):
                    request = infer.request_contract(record, identity, requested, index)
                    request_sha = canonical_hash(request)
                    output = '{"code":"B"}' if role == "frontier" and i < 3 else '{"code":"A"}'
                    if role == "round2" and i == 0 and index == 0:
                        output = ""
                    response = {"output": output, "error": None, "attempts": 1, "sdk_max_retries": 0,
                                "request_id": f"{pack}-{role}-{i}-{index}", "prompt_tokens": 20, "completion_tokens": 10,
                                "total_tokens": 30, "latency_seconds": .1}
                    envelope = {"contract": request, "request_sha256": request_sha, "response": response,
                                "response_sha256": canonical_hash(response), "captured_at": "2026-12-12T00:30:00Z"}
                    envelopes.append(envelope)
                    samples.append({**response, "sample_id": request_sha, "sample_index": index,
                                    "request_sha256": request_sha, "captured_at": envelope["captured_at"]})
                scored.append(evaluate.score_samples(record, samples, pack.split("-", 1)[1]))
            capture = {"complete": True, "selection_eligible": True, "contract": contract,
                       "contract_sha256": canonical_hash(contract), "rows": scored, "rows_sha256": canonical_hash(scored)}
            item["capture"] = put(f"evidence/round2/{pack}/validation/{role}-calibration.json", capture)
            item["response_archive"] = put(f"outputs/round2/{pack}/validation/{role}-calibration/response-archive.json",
                {"schema_version": 1, "capture_contract_sha256": canonical_hash(contract), "envelopes": envelopes})
            spec["packs"][pack][role] = item
    return SimpleNamespace(root=root, spec=spec, records=records, selection=selection)


@pytest.fixture
def case(matrix, monkeypatch):
    spec = deepcopy(matrix.spec)
    spec_path = "evidence/round2/evaluation-spec.json"
    modified = {}
    calls = {"selection": 0, "validation": []}
    def load(pack, split, variant="round2", *, root):
        assert split == "val" and variant == "round2" and root == matrix.root
        calls["validation"].append(pack)
        return deepcopy(matrix.records[pack])
    def selection_check(value, *, root):
        assert root == matrix.root and value == matrix.selection
        calls["selection"] += 1
    monkeypatch.setattr(evaluate, "load_records", load)
    monkeypatch.setattr(f.select, "check", selection_check)
    def flush():
        (matrix.root / spec_path).write_bytes(encoded(spec))
    def edit(reference, action):
        path = matrix.root / reference["path"]
        modified.setdefault(path, path.read_bytes())
        value = json.loads(path.read_bytes())
        action(value)
        content = encoded(value)
        path.write_bytes(content)
        reference["sha256"] = hashlib.sha256(content).hexdigest()
        flush()
    def build():
        flush()
        return f.build(spec_path, root=matrix.root)
    flush()
    value = SimpleNamespace(root=matrix.root, spec=spec, spec_path=spec_path, records=matrix.records,
                            calls=calls, flush=flush, edit=edit, build=build)
    yield value
    for path, content in modified.items():
        path.write_bytes(content)
    for path in (matrix.root / "evidence/round2").glob("test-freeze-*.json"):
        path.unlink()


def test_complete_matrix_has_twenty_recomputed_gates_and_no_heldout_loads(case):
    recipe_before = (case.root / "evidence/round2/recipe.json").read_bytes()
    result = case.build()
    assert case.calls["selection"] == 1 and sorted(case.calls["validation"]) == sorted(evaluate.PACKS)
    assert result["heldout_items_read"] == result["network_calls"] == 0
    for pack in evaluate.PACKS:
        roles = result["packs"][pack]["roles"]
        assert set(roles) == set(f.ROLES)
        assert roles["round2"]["summary"]["invalid_n"] == 1
        assert roles["round2"]["gate"]["threshold"] == 1
        assert roles["frontier"]["gate"]["threshold"] is None
        assert roles["frontier"]["gate"]["precision"] == .985
        assert roles["base20b"]["identity"]["managed_compute"]["delete_by"] == "2026-12-12T02:00:00Z"
    assert (case.root / "evidence/round2/recipe.json").read_bytes() == recipe_before


def test_freeze_write_is_immutable_and_check_rebuilds_all_bindings(case):
    output = "evidence/round2/test-freeze-immutable.json"
    first = f.write(case.spec_path, output, root=case.root)
    before = (case.root / output).read_bytes()
    assert f.check(output, root=case.root) == first
    assert f.write(case.spec_path, output, root=case.root) == first
    assert (case.root / output).read_bytes() == before
    case.spec["packs"]["a-code"]["base20b"]["request_options"]["reasoning_effort"] = "high"
    case.flush()
    with pytest.raises(ValueError):
        f.check(output, root=case.root)
    assert (case.root / output).read_bytes() == before


def test_selection_is_reverified_before_validation_capture_loading(case, monkeypatch):
    def reject(*_, **__):
        raise ValueError("selection no longer reproducible")
    monkeypatch.setattr(f.select, "check", reject)
    with pytest.raises(ValueError, match="selection no longer reproducible"):
        case.build()
    assert case.calls["validation"] == []


@pytest.mark.parametrize("change", ["missing_role", "seed", "recipe_unlock", "twenty_b_options"])
def test_incomplete_or_changed_experiment_is_refused(case, change):
    item = case.spec["packs"]["a-code"]["round2"]
    if change == "missing_role":
        del case.spec["packs"]["b-code"]["frontier"]
    elif change == "seed":
        item["request_options"]["seed"] = 42
    elif change == "recipe_unlock":
        case.edit(case.spec["recipe"], lambda value: value.update(held_out_unlock=True))
    else:
        item["request_options"]["reasoning_effort"] = "high"
    with pytest.raises((ValueError, ValidationError)):
        case.build()


@pytest.mark.parametrize("change", ["response_hash", "repeat_sample", "retry", "incomplete_rows"])
def test_request_response_independence_and_coverage_are_verified(case, change):
    item = case.spec["packs"]["a-code"]["round2"]
    if change == "incomplete_rows":
        def action(value):
            value["rows"].pop()
            value["rows_sha256"] = canonical_hash(value["rows"])
        case.edit(item["capture"], action)
    else:
        def action(value):
            first = value["envelopes"][0]
            if change == "response_hash":
                first["response"]["output"] = "changed"
            elif change == "repeat_sample":
                value["envelopes"][1] = deepcopy(first)
            else:
                first["response"]["attempts"] = 2
                first["response_sha256"] = canonical_hash(first["response"])
        case.edit(item["response_archive"], action)
    with pytest.raises(ValueError):
        case.build()


def test_two_invalid_round2_first_samples_block_freeze_even_after_consistent_rehash(case):
    pack, role = "a-code", "round2"
    item = case.spec["packs"][pack][role]
    def invalidate(value):
        entry = value["envelopes"][2]  # Item1/sample0, in addition to the fixture's item0 failure.
        entry["response"].update(output="", error={"type": "RateLimitError", "status_code": 429})
        entry["response_sha256"] = canonical_hash(entry["response"])
    case.edit(item["response_archive"], invalidate)
    archive = json.loads((case.root / item["response_archive"]["path"]).read_bytes())
    indexed = {row["request_sha256"]: row for row in archive["envelopes"]}
    def rescore(value):
        rows = []
        for record in case.records[pack]:
            samples = []
            for index in (0, 1):
                sha = canonical_hash(infer.request_contract(record, item["identity"], item["request_options"], index))
                envelope = indexed[sha]
                samples.append({**envelope["response"], "sample_id": sha, "sample_index": index,
                                "request_sha256": sha, "captured_at": envelope["captured_at"]})
            rows.append(evaluate.score_samples(record, samples, "code"))
        value.update(rows=rows, rows_sha256=canonical_hash(rows))
    case.edit(item["capture"], rescore)
    with pytest.raises(ValueError, match="invalid rate is not below 1%"):
        case.build()


@pytest.mark.parametrize("change", ["artifact", "returned_version", "incarnation", "managed_deadline", "account"])
def test_exact_model_deployment_and_original_lifetime_are_pinned(case, change):
    item = case.spec["packs"]["a-code"]["base20b" if change == "managed_deadline" else "round2"]
    if change == "artifact":
        case.edit(item["model_receipt"], lambda value: value.update(fine_tuned_model="gpt-oss-20b-11.ft-other"))
    elif change == "returned_version":
        case.edit(item["model_receipt"], lambda value: value.update(model="gpt-oss-20b-12"))
    elif change == "incarnation":
        item["identity"]["created_at"] = "2026-12-12T00:00:01Z"
    elif change == "managed_deadline":
        item["identity"]["managed_compute"]["delete_by"] = "2026-12-12T03:00:00Z"
        case.edit(item["deployment_receipt"], lambda value: value.update(delete_by="2026-12-12T03:00:00Z", lifetime_seconds=10800))
    else:
        item["identity"]["account_sha256"] = "d" * 64
    with pytest.raises(ValueError):
        case.build()


def test_heldout_path_is_refused_before_open(case, monkeypatch):
    item = case.spec["packs"]["a-code"]["base20b"]
    item["deployment_receipt"] = {"path": "evidence/round2/sealed-v2/forbidden.json", "sha256": "d" * 64}
    original = Path.read_bytes
    def guard(path):
        assert "sealed-v2" not in path.parts, "Held-out path was opened"
        return original(path)
    monkeypatch.setattr(Path, "read_bytes", guard)
    with pytest.raises(ValueError, match="no held-out paths"):
        case.build()


@pytest.mark.parametrize("path", ["../other.json", "C:/outside.json", "evidence/../../outside.json", "data/packs/a-code/sealed-v2/sealed.jsonl"])
def test_repository_boundary_rejects_unapproved_paths(tmp_path, path):
    with pytest.raises(ValueError):
        f.Sources(tmp_path).path(path)


@pytest.mark.parametrize("value", ["NaN", "Infinity", "-Infinity"])
def test_nonfinite_json_is_not_admitted(value):
    with pytest.raises(ValueError, match="Nonfinite JSON"):
        f.read_json('{"number":' + value + '}')
