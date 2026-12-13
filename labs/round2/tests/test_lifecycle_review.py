"""Independent offline checks of the T78 lifecycle's admission/replay boundaries."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import hashlib
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from fsi_ft.config import Settings
from labs.round2 import run
from labs.round2 import guard, training_deadline


def cfg():
    return Settings(project_endpoint="https://review-project.invalid/api/projects/review-project",
        openai_endpoint="https://review-account.invalid", subscription_id="review-subscription-id",
        tenant_id="review-tenant-id", resource_group="review-resource-group",
        account_name="review-account-name", project_name="review-project-name", location="review-region")


def input_receipt(pack, variant="round2"):
    return {"pack": pack, "variant": variant, "manifest_sha256": "a" * 64,
            "hashes": {"train.jsonl": "b" * 64, "val.jsonl": "c" * 64},
            "estimated_usd_per_epoch": 1., "estimated_tokens_per_epoch": 277778}


def valid_guard_receipt():
    source = run.ROOT / "labs/round2/guard.py"
    source.parent.mkdir(parents=True, exist_ok=True)
    source.write_bytes(__import__("pathlib").Path(guard.__file__).read_bytes())
    deadline_source = source.with_name("training_deadline.py")
    deadline_source.write_bytes(__import__("pathlib").Path(training_deadline.__file__).read_bytes())
    now = datetime.now(UTC)
    value = {"task": "T78", "status": "running", "ready_for_admission": True,
             "recipe_sha256": run.hash_file(run.PUBLIC / "recipe.json"),
             "account_sha256": run.account_hash(cfg()), "at": now.isoformat(),
             "started_at_epoch": now.timestamp(),
             "deadline_epoch": now.timestamp() + 49 * 3600,
             "source_sha256": run.hash_file(source),
             "deadline_source_sha256": run.hash_file(deadline_source)}
    run.save(run.LOCAL / "guard.json", value)
    return value


@pytest.fixture
def isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "ROOT", tmp_path)
    monkeypatch.setattr(run, "PUBLIC", tmp_path / "evidence/round2")
    monkeypatch.setattr(run, "LOCAL", tmp_path / "outputs/round2")
    monkeypatch.setattr(run, "enabled", lambda: None)
    monkeypatch.setattr(run, "inputs", input_receipt)
    return tmp_path


@pytest.mark.parametrize("pack", run.PACKS)
@pytest.mark.parametrize("epochs", [1, 2, 3])
def test_only_predeclared_candidate_epochs(pack, epochs):
    assert run.candidate_id(pack, epochs) == f"{pack}-e{epochs}-lr03"


@pytest.mark.parametrize("epochs", [0, 4, True, 1., "1", None])
def test_other_epoch_values_are_rejected(epochs):
    with pytest.raises(ValueError):
        run.candidate_id("a-extract", epochs)


def test_prepare_freezes_recipe_and_refuses_changed_variant(isolated):
    first = run.prepare()
    before = (run.PUBLIC / "recipe.json").read_bytes()
    assert run.prepare() == first
    with pytest.raises(ValueError, match="already frozen"):
        run.prepare("round2-c")
    assert (run.PUBLIC / "recipe.json").read_bytes() == before


def test_recipe_refuses_changed_approved_input(isolated, monkeypatch):
    run.prepare()
    def changed(pack, variant="round2"):
        result = deepcopy(input_receipt(pack, variant))
        if pack == "a-extract":
            result["hashes"]["train.jsonl"] = "d" * 64
        return result
    monkeypatch.setattr(run, "inputs", changed)
    with pytest.raises(ValueError, match="input binding changed"):
        run.recipe()


def test_missing_or_changed_allowance_blocks_before_upload(isolated, monkeypatch):
    run.prepare()
    upload = Mock()
    monkeypatch.setattr(run.jobs, "upload_file", upload)
    with pytest.raises(ValueError, match="spend allowance"):
        run.submit(cfg(), "a-extract", 1)
    (run.PUBLIC / "allowance.json").write_text('{"recipe_sha256":"changed"}', encoding="utf-8")
    with pytest.raises(ValueError, match="does not bind"):
        run.submit(cfg(), "a-extract", 1)
    upload.assert_not_called()


def test_actual_harness_unknown_post_is_never_repeated(isolated, monkeypatch):
    monkeypatch.setattr(run, "check_guard", lambda *args, **kwargs: None)
    run.prepare()
    digest = hashlib.sha256((run.PUBLIC / "recipe.json").read_bytes()).hexdigest()
    (run.PUBLIC / "allowance.json").write_text(json.dumps({"task": "T78", "recipe_sha256": digest,
                                                         "training_usd": 400}), encoding="utf-8")
    valid_guard_receipt()
    create = Mock(side_effect=RuntimeError("connection dropped after request was sent"))
    class Client:
        fine_tuning = SimpleNamespace(jobs=SimpleNamespace(create=create))
        def __enter__(self):
            return self
        def __exit__(self, *_):
            pass
        def with_options(self, **kwargs):
            assert kwargs == {"max_retries": 0}
            return self
    monkeypatch.setattr(run, "client_for", lambda settings: Client())
    monkeypatch.setattr(run, "register", lambda *args, **kwargs: None)
    monkeypatch.setattr(run.jobs, "upload_file", lambda settings, path, **kwargs:
                        {"id": "file-train" if path.name == "train.jsonl" else "file-val"})
    with pytest.raises(RuntimeError, match="connection dropped"):
        run.submit(cfg(), "a-extract", 1)
    journal = run.LOCAL / "training/a-extract-e1-lr03/job.json"
    assert json.loads(journal.read_text(encoding="utf-8"))["status"] == "pending"
    with pytest.raises(RuntimeError, match="unknown outcome"):
        run.submit(cfg(), "a-extract", 1)
    assert create.call_count == 1


def test_collect_refuses_foreign_account_before_get(isolated, monkeypatch):
    public = run.PUBLIC / "training/a-extract-e1-lr03"
    public.mkdir(parents=True)
    (public / "submit.json").write_text(json.dumps({"account_sha256": "foreign"}), encoding="utf-8")
    get = Mock()
    monkeypatch.setattr(run.jobs, "get_job", get)
    with pytest.raises(ValueError, match="another account"):
        run.collect(cfg(), "a-extract-e1-lr03", object())
    get.assert_not_called()


def test_guard_admission_accepts_current_bound_receipt(isolated):
    run.prepare()
    valid_guard_receipt()
    run.check_guard(cfg(), required_seconds=8 * 3600)


@pytest.mark.parametrize("change", [
    {"source_sha256": "wrong-source"}, {"account_sha256": "foreign-account"},
    {"recipe_sha256": "different-recipe"}, {"ready_for_admission": False}, {"status": "stopped"},
    pytest.param(lambda now: {"at": (now - timedelta(minutes=2)).isoformat()}, id="stale"),
    pytest.param(lambda now: {"at": (now + timedelta(minutes=2)).isoformat()}, id="future"),
    pytest.param(lambda now: {"deadline_epoch": now.timestamp() + 7 * 3600}, id="short-deadline"),
])
def test_guard_admission_rejects_stale_or_mismatched_receipt(isolated, change):
    run.prepare()
    receipt = valid_guard_receipt()
    if callable(change):
        change = change(datetime.now(UTC))
    run.save(run.LOCAL / "guard.json", {**receipt, **change})
    with pytest.raises(ValueError):
        run.check_guard(cfg(), required_seconds=8 * 3600)


def test_loaded_guard_source_hash_matches_actual_file_bytes():
    assert guard.SOURCE_SHA256 == run.hash_file(__import__("pathlib").Path(guard.__file__))
