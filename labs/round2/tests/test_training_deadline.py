"""Size, migration and retention boundaries, with no service access."""
from contextlib import nullcontext
from datetime import UTC, datetime
import hashlib
import json

import pytest

from labs.round2 import training_deadline as deadline, run
from fsi_ft.cleanup import read_registry


def fixture(tmp_path, tokens=7_106_407, epochs=3):
    spec = {"learning_rate_multiplier": .3, "inputs": {"b-code": {"estimated_tokens_per_epoch": tokens}}}
    public = tmp_path / "evidence/round2"; public.mkdir(parents=True)
    (public / "recipe.json").write_text(json.dumps(spec), encoding="utf-8")
    cid = f"b-code-e{epochs}-lr03"
    intent = {"pack": "b-code", "candidate_id": cid, "recipe_sha256": hashlib.sha256((public / "recipe.json").read_bytes()).hexdigest(),
              "account_sha256": "fixture-account", "hyperparameters": {"n_epochs": epochs, "learning_rate_multiplier": .3},
              "training_file": "file-train", "validation_file": "file-val"}
    response = {"id": "ftjob-test", "created_at": 1000, "training_file": "file-train", "validation_file": "file-val"}
    folder = public / "training" / cid; folder.mkdir(parents=True)
    (folder / "intent.json").write_bytes((json.dumps(intent, separators=(",", ":")) + "\r\n").encode())
    (folder / "submit.json").write_text(json.dumps({**intent, "response": response}), encoding="utf-8")
    return spec, cid, intent, response, folder


@pytest.mark.parametrize("tokens,epochs,hours", [(4_459_426, 1, 29), (4_459_426, 2, 33),
    (4_459_426, 3, 38), (7_106_407, 1, 32), (7_106_407, 2, 39), (7_106_407, 3, 46),
    (7_679_620, 3, 48), (100_000_000, 3, 48), (1_000_000, 1, 25), (1_000_001, 1, 26)])
def test_size_deadline_rounds_up_and_caps(tokens, epochs, hours):
    spec = {"inputs": {"b-code": {"estimated_tokens_per_epoch": tokens}}}
    assert deadline.policy(spec, "b-code", epochs)["lifetime_seconds"] == hours * 3600


@pytest.mark.parametrize("tokens", [True, 0, -1, 1., "1000000", None])
def test_invalid_estimate_fails_closed(tokens):
    with pytest.raises(ValueError):
        deadline.policy({"inputs": {"b-code": {"estimated_tokens_per_epoch": tokens}}}, "b-code", 3)


def test_migration_preserves_journals_and_creation_anchor(tmp_path):
    spec, cid, intent, response, folder = fixture(tmp_path)
    original = {p.name: p.read_bytes() for p in folder.iterdir()}
    first = deadline.freeze(tmp_path, cid, intent, response, spec)
    before = (folder / "lifecycle.json").read_bytes()
    again = deadline.freeze(tmp_path, cid, intent, response, spec)
    assert first == again and (folder / "lifecycle.json").read_bytes() == before
    assert first["cancel_at_epoch"] == 1000 + 46 * 3600
    assert first["previous_implementation_cancel_at_epoch"] == 1000 + 8 * 3600
    assert first["file_delete_after_epoch"] == first["cancel_at_epoch"] + 3600
    assert all((folder / name).read_bytes() == content for name, content in original.items())


def test_changed_sidecar_and_recipe_are_refused(tmp_path):
    spec, cid, intent, response, folder = fixture(tmp_path)
    deadline.freeze(tmp_path, cid, intent, response, spec)
    with pytest.raises(ValueError, match="Immutable"):
        deadline.freeze(tmp_path, cid, intent, {**response, "created_at": 2000}, spec)
    with pytest.raises(ValueError, match="recipe binding"):
        deadline.freeze(tmp_path, cid, intent, response, {**spec, "changed": True})


def test_shared_file_retention_only_extends_to_latest_anchored_deadline(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "ROOT", tmp_path)
    monkeypatch.setattr(run, "resource_lock", nullcontext)
    run.register("file-shared", "file", delete_by_epoch=200000)
    run.register("file-shared", "file", delete_by_epoch=300000)
    run.register("file-shared", "file", delete_by_epoch=250000)
    run.register("file-shared", "file", hours=49)  # Cached upload cannot roll retention forward.
    rows = read_registry(tmp_path / "evidence/RESOURCES.md")
    assert len(rows) == 1
    assert datetime.fromisoformat(rows[0].delete_by).timestamp() == 300000


def test_replay_retains_terminal_resource_without_new_active_row(tmp_path, monkeypatch):
    from fsi_ft.cleanup import _mark
    monkeypatch.setattr(run, "ROOT", tmp_path)
    monkeypatch.setattr(run, "resource_lock", nullcontext)
    run.register("ftjob-done", "job", delete_by_epoch=200000)
    registry = tmp_path / "evidence/RESOURCES.md"
    _mark(registry, read_registry(registry)[0], "terminal")
    before = registry.read_bytes()
    receipt = run.register("ftjob-done", "job", delete_by_epoch=300000)
    assert receipt["status"] == "terminal" and not receipt["changed"]
    assert registry.read_bytes() == before
    assert len(read_registry(registry)) == 1
