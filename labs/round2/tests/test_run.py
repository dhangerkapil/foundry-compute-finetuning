"""Paid-admission tests with an in-memory service and temporary journals only."""
from copy import deepcopy
import hashlib
import json
from types import SimpleNamespace

import pytest

from labs.round2 import run


class Service:
    def __init__(self):
        self.uploads, self.submissions = [], []
        self.submit_error = None
        self.files = SimpleNamespace(create=self.upload, retrieve=self.file_status)
        self.fine_tuning = SimpleNamespace(jobs=SimpleNamespace(create=self.submit))

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def with_options(self, **kwargs):
        assert kwargs.get("max_retries", 0) == 0
        return self

    def upload(self, **kwargs):
        self.uploads.append(kwargs)
        return {"id": f"file-{len(self.uploads)}", "status": "processed"}

    def file_status(self, file_id):
        return {"id": file_id, "status": "processed"}

    def submit(self, **kwargs):
        self.submissions.append(kwargs)
        if self.submit_error:
            raise self.submit_error
        return {"id": f"ftjob-{len(self.submissions)}", "status": "pending", "created_at": 123,
                "training_file": kwargs["training_file"], "validation_file": kwargs["validation_file"]}


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "ROOT", tmp_path)
    monkeypatch.setattr(run, "PUBLIC", tmp_path / "evidence/round2")
    monkeypatch.setattr(run, "LOCAL", tmp_path / "outputs/round2")
    monkeypatch.setattr(run, "enabled", lambda: None)
    monkeypatch.setattr(run, "register", lambda *args, **kwargs: None)
    monkeypatch.setattr(run, "check_guard", lambda *args, **kwargs: None)
    service = Service()
    monkeypatch.setattr(run, "client_for", lambda _: service)
    settings = SimpleNamespace(
        account_resource_id="fixture-account-resource", project_endpoint="https://fixture-project.invalid",
        openai_endpoint="https://fixture-inference.invalid", subscription_id="fixture-subscription",
        tenant_id="fixture-tenant", resource_group="fixture-resource-group",
        account_name="fixture-account", project_name="fixture-project")
    inputs = {}
    for pack in run.PACKS:
        folder = tmp_path / "data/packs" / pack / "round2"
        folder.mkdir(parents=True)
        hashes = {}
        for split in ("train", "val"):
            content = f"{pack} {split} fixture\n".encode()
            (folder / (split + ".jsonl")).write_bytes(content)
            hashes[split + ".jsonl"] = hashlib.sha256(content).hexdigest()
        inputs[pack] = {"pack": pack, "variant": "round2", "hashes": hashes,
                        "estimated_usd_per_epoch": 2.0, "estimated_tokens_per_epoch": 555555}
    monkeypatch.setattr(run, "inputs", lambda pack, variant="round2": deepcopy(inputs[pack]))
    spec = run.prepare()
    run.save(run.PUBLIC / "allowance.json", {"task": "T78", "training_usd": 400,
             "recipe_sha256": run.hash_file(run.PUBLIC / "recipe.json")})
    return SimpleNamespace(root=tmp_path, settings=settings, service=service, inputs=inputs, spec=spec)


@pytest.mark.parametrize("epochs", [True, False, 0, 4, 1.0, "1"])
def test_candidate_rejects_noninteger_epoch_and_bool(epochs):
    with pytest.raises(ValueError):
        run.candidate_id("a-extract", epochs)


def test_recipe_rejects_changed_input_binding(world):
    world.inputs["a-code"]["hashes"]["train.jsonl"] = "changed"
    with pytest.raises(ValueError, match="input binding changed"):
        run.submit(world.settings, "a-extract", 1)
    assert not world.service.uploads and not world.service.submissions


def test_prepare_refuses_to_overwrite_frozen_recipe(world):
    world.inputs["a-extract"]["estimated_usd_per_epoch"] = 3.0
    with pytest.raises(ValueError, match="Recipe already frozen"):
        run.prepare()
    assert run.read(run.PUBLIC / "recipe.json") == world.spec


def test_prepare_records_overbudget_estimate_and_does_not_freeze(world):
    (run.PUBLIC / "recipe.json").unlink()
    for item in world.inputs.values():
        item["estimated_usd_per_epoch"] = 100.0
    with pytest.raises(ValueError, match="exceeds.*allowance"):
        run.prepare()
    assert run.read(run.PUBLIC / "preparation-estimate.json")["training_estimate_usd"] > 400
    assert not (run.PUBLIC / "recipe.json").exists()
    assert not world.service.uploads


def test_nonpilot_cannot_submit_before_validation_selection(world):
    with pytest.raises((FileNotFoundError, ValueError)):
        run.submit(world.settings, "a-code", 1)
    assert not world.service.uploads and not world.service.submissions


def test_nonpilot_refuses_selection_for_different_recipe(world):
    run.save(run.PUBLIC / "selection.json", {"recipe_sha256": "wrong", "tracks": {"a": {"epochs": 1}}})
    with pytest.raises(ValueError):
        run.submit(world.settings, "a-code", 1)
    assert not world.service.uploads


def test_recipe_change_invalidates_allowance_before_upload(world):
    spec = deepcopy(world.spec)
    spec["learning_rate_multiplier"] = .5
    run.save(run.PUBLIC / "recipe.json", spec)
    with pytest.raises(ValueError, match="recipe.*experiment|allowance.*recipe"):
        run.submit(world.settings, "a-extract", 1)
    assert not world.service.uploads


def test_missing_allowance_stops_before_upload(world):
    (run.PUBLIC / "allowance.json").unlink()
    with pytest.raises(ValueError, match="allowance"):
        run.submit(world.settings, "a-extract", 1)
    assert not world.service.uploads


@pytest.mark.parametrize("value", [0, -1, 1, float("nan"), "400"])
def test_allowance_must_cover_recipe_with_finite_numeric_reservation(world, value):
    path = run.PUBLIC / "allowance.json"
    allowance = run.read(path)
    allowance["training_usd"] = value
    run.save(path, allowance)
    with pytest.raises(ValueError, match="allowance|reservation"):
        run.submit(world.settings, "a-extract", 1)
    assert not world.service.uploads


def test_o6_single_operation_estimate_stops_before_upload(world, monkeypatch):
    spec = deepcopy(world.spec)
    spec["inputs"]["a-extract"]["estimated_usd_per_epoch"] = 301
    monkeypatch.setattr(run, "recipe", lambda: spec)
    with pytest.raises(ValueError, match="Single-operation"):
        run.submit(world.settings, "a-extract", 1)
    assert not world.service.uploads


def test_epochs_share_uploads_and_resubmission_reuses_job_journal(world):
    first = run.submit(world.settings, "a-extract", 1)
    second = run.submit(world.settings, "a-extract", 2)
    repeat = run.submit(world.settings, "a-extract", 1)
    assert repeat == first and second["id"] != first["id"]
    assert len(world.service.uploads) == 2
    assert len(world.service.submissions) == 2
    assert {s["training_file"] for s in world.service.submissions} == {"file-1"}
    assert {s["validation_file"] for s in world.service.submissions} == {"file-2"}
    assert [s["method"]["supervised"]["hyperparameters"]["n_epochs"]
            for s in world.service.submissions] == [1, 2]


def test_uncertain_training_post_cannot_be_replayed(world):
    world.service.submit_error = ConnectionError("synthetic dropped connection after send")
    with pytest.raises(ConnectionError):
        run.submit(world.settings, "a-extract", 1)
    world.service.submit_error = None
    with pytest.raises(RuntimeError, match="unknown outcome"):
        run.submit(world.settings, "a-extract", 1)
    assert len(world.service.submissions) == 1
    journal = run.LOCAL / "training/a-extract-e1-lr03/job.json"
    assert run.read(journal)["status"] == "pending"


@pytest.fixture
def recorded_pilots(world, monkeypatch):
    rows, paths = {}, []
    for pack in run.PILOTS:
        for epochs in (1, 2, 3):
            cid = run.candidate_id(pack, epochs)
            hp = {"n_epochs": epochs, "learning_rate_multiplier": .3}
            intent = {"candidate_id": cid, "pack": pack, "recipe_sha256": run.hash_file(run.PUBLIC / "recipe.json"),
                      "account_sha256": run.account_hash(world.settings), "hyperparameters": hp,
                      "training_file": "file-" + pack + "-train", "validation_file": "file-" + pack + "-val"}
            response = {"id": "ftjob-" + cid, "created_at": 123, "status": "running",
                        "model": "gpt-oss-20b-11", "suffix": "fsi-r2-" + cid + "-78a1",
                        "training_file": intent["training_file"], "validation_file": intent["validation_file"]}
            contract = {"api_version": run.jobs.API_VERSION,
                        "endpoint_sha256": hashlib.sha256(world.settings.openai_endpoint.encode()).hexdigest(),
                        "extra_body": {"trainingType": "GlobalStandard"}, "model": world.spec["model"],
                        "suffix": response["suffix"], "training_file": intent["training_file"],
                        "validation_file": intent["validation_file"],
                        "method": {"type": "supervised", "supervised": {"hyperparameters": hp}}}
            folder = run.PUBLIC / "training" / cid
            values = {folder / "intent.json": intent, folder / "submit.json": {**intent, "response": response},
                      run.LOCAL / "training" / cid / "job.json": {"status": "recorded", "contract": contract, "response": response}}
            for path, value in values.items():
                run.save(path, value)
                paths.append(path)
            rows[response["id"]] = response
    calls = []
    def get_job(_settings, job_id, *, client):
        calls.append(job_id)
        return deepcopy(rows[job_id])
    monkeypatch.setattr(run.jobs, "get_job", get_job)
    def forbidden(*args, **kwargs):
        pytest.fail("Collection entered an input-validation or paid-admission path")
    for name in ("inputs", "submit", "reserve_training", "await_guard", "register", "register_lifecycle"):
        monkeypatch.setattr(run, name, forbidden)
    monkeypatch.setattr(run.jobs, "upload_file", forbidden)
    monkeypatch.setattr(run.jobs, "submit_sft", forbidden)
    monkeypatch.setattr(run.training_deadline, "freeze", forbidden)
    return rows, paths, calls


def test_collect_pilots_only_gets_six_saved_jobs_and_preserves_journals(world, recorded_pilots):
    rows, paths, calls = recorded_pilots
    before = {path: path.read_bytes() for path in paths}
    result = run.collect_pilots(world.settings, monitor=False)
    assert result == {row["id"].removeprefix("ftjob-"): "running" for row in rows.values()}
    assert calls == list(rows)
    assert {path: path.read_bytes() for path in paths} == before
    assert not (run.PUBLIC / "training-reservations.json").exists()
    assert not world.service.uploads and not world.service.submissions


@pytest.mark.parametrize("problem", ["missing", "account", "recipe", "candidate", "pack", "epochs",
    "pending", "response", "endpoint", "contract_model", "file", "model", "created_at", "duplicate"])
def test_collect_pilots_rejects_bad_saved_admissions_before_any_get(world, recorded_pilots, problem):
    _, _, calls = recorded_pilots
    cid = run.candidate_id("b-code", 3)  # Validate even the last candidate before any GET.
    folder = run.PUBLIC / "training" / cid
    path = folder / "submit.json"
    value = run.read(path)
    if problem == "missing":
        path.unlink()
    elif problem in {"account", "recipe", "candidate", "pack", "epochs"}:
        key = {"account": "account_sha256", "recipe": "recipe_sha256", "candidate": "candidate_id",
               "pack": "pack", "epochs": "hyperparameters"}[problem]
        value[key] = "changed"
        run.save(path, value)
    elif problem in {"pending", "response", "endpoint", "contract_model"}:
        path = run.LOCAL / "training" / cid / "job.json"
        value = run.read(path)
        if problem == "pending": value["status"] = "pending"
        elif problem == "response": value["response"]["id"] = "ftjob-other"
        else: value["contract"]["endpoint_sha256" if problem == "endpoint" else "model"] = "changed"
        run.save(path, value)
    else:
        key = {"file": "validation_file", "model": "model", "created_at": "created_at", "duplicate": "id"}[problem]
        value["response"][key] = {"file": "file-other", "model": "gpt-oss-120b", "created_at": True,
                                   "duplicate": "ftjob-a-extract-e1-lr03"}[problem]
        run.save(path, value)
        journal_path = run.LOCAL / "training" / cid / "job.json"
        journal = run.read(journal_path)
        journal["response"] = value["response"]
        run.save(journal_path, journal)
    with pytest.raises((ValueError, FileNotFoundError)):
        run.collect_pilots(world.settings, monitor=False)
    assert calls == []


@pytest.mark.parametrize("field,value", [("validation_file", "file-other"), ("created_at", 124),
    ("suffix", "other"), ("model", "gpt-oss-20b")])
def test_collect_pilots_rejects_changed_live_identity_before_saving(world, recorded_pilots, field, value):
    rows, _, calls = recorded_pilots
    rows["ftjob-a-extract-e1-lr03"][field] = value
    with pytest.raises(ValueError, match="pinned admission"):
        run.collect_pilots(world.settings, monitor=False)
    assert calls == ["ftjob-a-extract-e1-lr03"]
    assert not (run.PUBLIC / "training/a-extract-e1-lr03/status.json").exists()


def test_collect_pilots_cli_does_not_dispatch_submission(world, monkeypatch):
    import sys
    from fsi_ft.config import Settings
    monkeypatch.chdir(world.root)
    monkeypatch.setattr(sys, "argv", ["run", "collect-pilots"])
    monkeypatch.setattr(Settings, "load", lambda: world.settings)
    calls = []
    monkeypatch.setattr(run, "collect_pilots", lambda settings: calls.append(settings) or {})
    run.main()
    assert calls == [world.settings]
