"""Offline safeguards for paid lifecycle steps; every cloud boundary is replaced."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from fsi_ft.clients import ChatResult
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.lab00 import managed_base
from labs.lab01 import evaluate, live


def settings(**changes):
    values = dict(account_resource_id="/subscriptions/test-sub/resourceGroups/test-rg/providers/Microsoft.CognitiveServices/accounts/test-account",
                  openai_endpoint="https://example.services.ai.azure.com/", azure_config_dir="",
                  tenant_id="test-tenant", subscription_id="test-sub", resource_group="test-rg",
                  account_name="test-account", project_name="test-project",
                  project_endpoint="https://example.services.ai.azure.com/api/projects/test-project")
    return SimpleNamespace(**(values | changes))


@pytest.fixture
def frozen(tmp_path, monkeypatch):
    monkeypatch.setattr(live, "ROOT", tmp_path)
    monkeypatch.setattr(evaluate, "ROOT", tmp_path)
    data = tmp_path / "data/packs/a-extract"
    data.mkdir(parents=True)
    schema = tmp_path / "data/schemas/a-extract.sample.schema.json"
    schema.parent.mkdir(parents=True)
    schema.write_text(json.dumps({"type": "object", "properties": {"value": {"type": "string"}},
                                  "required": ["value"], "additionalProperties": False}), encoding="utf-8")
    counts = {}
    for split in ("train", "val", "test", "realistic"):
        gold = {"value": split}
        row = {"messages": [{"role": "system", "content": "Return the supplied value as JSON."},
                            {"role": "user", "content": f"Value: {split}"},
                            {"role": "assistant", "content": json.dumps(gold)}]}
        meta = {"id": f"a-extract-{split}-0000", "subtask": "sample", "target": gold, "difficulty": "clean"}
        (data / f"{split}.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
        (data / f"{split}.meta.jsonl").write_text(json.dumps(meta) + "\n", encoding="utf-8")
        counts[split] = {"total": 1}
    manifest = {"pack": "a-extract", "kind": "extract", "taxonomies": {}, "counts": counts,
                "sha256": {p.name: hash_file(p) for p in data.glob("*.jsonl")}}
    manifest["sha256"]["../../schemas/a-extract.sample.schema.json"] = hash_file(schema)
    (data / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return tmp_path


def baseline(cfg=None):
    cfg = cfg or settings()
    manifest = evaluate.verify_pack("a-extract")
    records = evaluate.load_records("a-extract")
    contract = {"pack": "a-extract", "deployment": "fsi-lab01-base-test", "model_id": "gpt-oss-20b",
                "model_version": "10", "serving": "managed", "incarnation_sha256": "creation-digest",
                "endpoint_sha256": canonical_hash(cfg.openai_endpoint), "options": {"max_completion_tokens": 4096},
                "frozen_hashes": manifest["sha256"], "taxonomy_hashes": {}}
    rows = []
    for record in records:
        request = evaluate.request_contract(record, endpoint=cfg.openai_endpoint, deployment=contract["deployment"],
            model_id=contract["model_id"], model_version=contract["model_version"],
            incarnation=contract["incarnation_sha256"], options=contract["options"])
        rows.append({**record, "output": "", "request_sha256": canonical_hash(request)})
    # Empty output is a real bad model answer, never a reason to select away the case.
    value = {"complete": True, "key": "base", "kind": "extract", "contract": contract,
             "rows": rows, "data_sha256": canonical_hash(records)}
    save_baseline(value)
    return value


def save_baseline(value):
    path = live.paths("a-extract")[1] / "runs/base.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")


def submit_receipt(cfg=None):
    cfg = cfg or settings()
    data, evidence, _, _ = live.paths("a-extract")
    evidence.mkdir(parents=True, exist_ok=True)
    value = {"pack": "a-extract", "account_sha256": live.account_hash(cfg),
             "data_manifest_sha256": hash_file(data / "manifest.json"), "response": {"id": "ftjob-test"}}
    (evidence / "training-submit.json").write_text(json.dumps(value), encoding="utf-8")
    return value


def test_frozen_validation_writes_only_relative_public_paths(frozen):
    result = live.validate("a-extract")
    assert result["valid"]
    assert all(not Path(p).is_absolute() for p in result["isolation"]["splits"].values())
    assert all(not Path(r["path"]).is_absolute() for r in result["splits"].values())


def test_guide_validation_keeps_historical_admission_receipt(frozen, monkeypatch, capsys):
    _, evidence, local, _ = live.paths("a-extract")
    evidence.mkdir(parents=True)
    historical = b'{"at":"before-training","valid":true}\n'
    (evidence / "validation.json").write_bytes(historical)
    monkeypatch.setattr("sys.argv", ["live", "validate", "--pack", "a-extract"])
    monkeypatch.setattr(live, "enabled", lambda: pytest.fail("offline validation checked cloud enablement"))
    monkeypatch.chdir(frozen)
    live.main()
    result = json.loads(capsys.readouterr().out)
    assert result["valid"]
    assert json.loads((local / "validation.json").read_text()) == result
    assert (evidence / "validation.json").read_bytes() == historical


def test_changed_training_file_is_refused_before_cloud(frozen, monkeypatch):
    baseline()
    data = live.paths("a-extract")[0]
    (data / "train.jsonl").write_text("{}\n", encoding="utf-8")
    monkeypatch.setattr(live, "client_for", lambda _: pytest.fail("created a cloud client"))
    with pytest.raises(ValueError, match="Frozen file changed"):
        live.submit(settings(), "a-extract")


def test_split_leakage_rejected_even_if_manifest_hash_is_updated(frozen):
    data = live.paths("a-extract")[0]
    (data / "test.jsonl").write_bytes((data / "train.jsonl").read_bytes())
    path = data / "manifest.json"
    value = json.loads(path.read_text())
    value["sha256"]["test.jsonl"] = hash_file(data / "test.jsonl")
    path.write_text(json.dumps(value))
    with pytest.raises(ValueError, match="contamination"):
        live.validate("a-extract")


def test_baseline_accepts_complete_frozen_bad_answers(frozen):
    baseline()
    assert live.checked_baseline(settings(), "a-extract")["complete"]


@pytest.mark.parametrize("change", ["empty", "partial", "wrong-model", "wrong-endpoint", "missing-row", "changed-prompt", "changed-request"])
def test_baseline_preflight_refuses_invalid_evidence_before_upload(frozen, monkeypatch, change):
    value = baseline()
    if change == "empty":
        value = {}
    elif change == "partial":
        value["complete"] = False
    elif change == "wrong-model":
        value["contract"]["model_id"] = "gpt-oss-120b"
    elif change == "wrong-endpoint":
        value["contract"]["endpoint_sha256"] = "foreign"
    elif change == "missing-row":
        value["rows"].pop()
    elif change == "changed-prompt":
        value["rows"][0]["messages"][0]["content"] = "Changed instructions"
    else:
        value["rows"][0]["request_sha256"] = "unbound"
    save_baseline(value)
    monkeypatch.setattr(live, "client_for", lambda _: pytest.fail("created a cloud client"))
    with pytest.raises(ValueError):
        live.submit(settings(), "a-extract")


@pytest.mark.parametrize("field,value", [("account_sha256", "foreign"), ("pack", "b-extract"),
                                         ("data_manifest_sha256", "stale"), ("response", {"id": ""})])
def test_monitor_receipt_cannot_cross_environment_pack_or_freeze(frozen, field, value):
    receipt = submit_receipt()
    receipt[field] = value
    (live.paths("a-extract")[1] / "training-submit.json").write_text(json.dumps(receipt))
    with pytest.raises(ValueError):
        live.checked_submit(settings(), "a-extract")


class FakeClient:
    def __init__(self, *, unknown_job=False):
        self.uploads = self.jobs = 0
        self.unknown_job = unknown_job
        self.files = SimpleNamespace(create=self.upload, retrieve=lambda fid: {"id": fid, "status": "processed"})
        self.fine_tuning = SimpleNamespace(jobs=SimpleNamespace(create=self.submit))

    def with_options(self, **kwargs):
        return self

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def upload(self, **kwargs):
        self.uploads += 1
        return {"id": f"file-{self.uploads}"}

    def submit(self, **kwargs):
        self.jobs += 1
        if self.unknown_job:
            raise TimeoutError("response lost after request")
        return {"id": "ftjob-test", **kwargs}


def test_submission_replay_reuses_file_and_job_journals(frozen, monkeypatch):
    baseline()
    sdk = FakeClient()
    monkeypatch.setattr(live, "client_for", lambda _: sdk)
    monkeypatch.setattr("fsi_ft.cleanup.record_resource", lambda *a, **kw: None)
    first = live.submit(settings(), "a-extract")
    again = live.submit(settings(), "a-extract")
    assert first["response"]["id"] == again["response"]["id"]
    assert (sdk.uploads, sdk.jobs) == (2, 1)
    assert live.checked_submit(settings(), "a-extract")["response"]["id"] == "ftjob-test"
    validation = json.loads((live.paths("a-extract")[1] / "validation.json").read_text())
    assert validation["valid"]
    assert validation["frozen_manifest_sha256"] == first["data_manifest_sha256"]


def test_unknown_paid_submission_outcome_never_posts_twice(frozen, monkeypatch):
    baseline()
    sdk = FakeClient(unknown_job=True)
    monkeypatch.setattr(live, "client_for", lambda _: sdk)
    monkeypatch.setattr("fsi_ft.cleanup.record_resource", lambda *a, **kw: None)
    with pytest.raises(TimeoutError):
        live.submit(settings(), "a-extract")
    with pytest.raises(RuntimeError, match="unknown outcome"):
        live.submit(settings(), "a-extract")
    assert (sdk.uploads, sdk.jobs) == (2, 1)


def test_deployment_readiness_serializes_chatresult(frozen, monkeypatch):
    submit_receipt()
    sdk = FakeClient()
    monkeypatch.setattr(live, "client_for", lambda _: sdk)
    monkeypatch.setattr(live, "status", lambda *a: {"status": "succeeded", "id": "ftjob-test", "fine_tuned_model": "ft:gpt-oss-20b:test"})
    monkeypatch.setattr("azure.identity.AzureCliCredential", lambda **kw: SimpleNamespace(get_token=lambda _: SimpleNamespace(token="unused")))
    monkeypatch.setattr("fsi_ft.cleanup.record_resource", lambda *a, **kw: None)
    def create(*a, on_created, **kw):
        result = {"properties": {"provisioningState": "Succeeded"}}
        on_created(result)
        return result
    monkeypatch.setattr("fsi_ft.deploy.create_deployment", create)
    monkeypatch.setattr("fsi_ft.clients.chat", lambda *a, **kw: ChatResult("READY", .1, 2, 1, 3))
    result = live.deploy(settings(), "a-extract")
    saved = json.loads((live.paths("a-extract")[1] / "deployment-readiness.json").read_text())
    assert result["state"] == "Succeeded"
    assert saved["smoke"]["output"] == "READY"
    assert saved["smoke"]["total_tokens"] == 3


def test_custom_managed_name_requires_distinct_public_receipt(monkeypatch):
    monkeypatch.setattr(managed_base, "enabled", lambda: True)
    monkeypatch.setattr("sys.argv", ["managed_base", "body", "--name", "fsi-lab01-base-test"])
    with pytest.raises(SystemExit) as caught:
        managed_base.main()
    assert caught.value.code == 2


def test_public_receipt_outside_evidence_is_a_cli_error(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(managed_base, "enabled", lambda: True)
    monkeypatch.setattr("sys.argv", ["managed_base", "body", "--public-receipt", str(tmp_path / "outside.json")])
    with pytest.raises(SystemExit) as caught:
        managed_base.main()
    assert caught.value.code == 2
    assert "must be inside" in capsys.readouterr().err


def test_public_receipt_publish_creates_selected_directory_and_keeps_other_receipt(tmp_path, monkeypatch):
    cfg = settings()
    original = tmp_path / "evidence/lab00/managed-base-deployment.json"
    original.parent.mkdir(parents=True)
    original.write_text('{"status":"deleted"}')
    public = tmp_path / "evidence/lab01/nested/managed-base.json"
    monkeypatch.setattr(managed_base, "PUBLIC_RECEIPT", public)
    monkeypatch.setattr(managed_base, "NAME", "fsi-lab01-base-test")
    receipt = tmp_path / "outputs/base.json"
    first = managed_base.prepare_receipt(receipt, cfg)
    managed_base.publish(receipt, cfg, {"status": "accepted"})
    assert json.loads(public.read_text())["name"] == "fsi-lab01-base-test"
    assert original.read_text() == '{"status":"deleted"}'
    resumed = managed_base.prepare_receipt(receipt, cfg, now=datetime.now(UTC) + timedelta(hours=1))
    assert resumed["delete_by"] == first["delete_by"]
