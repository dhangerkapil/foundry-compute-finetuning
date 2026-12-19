"""Dependency-free checks; real cookbook imports require the native preflight."""
import json
from types import SimpleNamespace

import pytest

from labs.preview import programmed_native as native
from labs.preview import programmed_smoke as smoke


def test_native_fsi_data_has_exact_code_labels_and_disjoint_sets():
    manifest = native.data_manifest()
    assert manifest == native.data_manifest()
    train, held = manifest["sets"]["train"], manifest["sets"]["held_out"]
    assert len(train) == len(held) == 4
    assert {r["id"] for r in train}.isdisjoint(r["id"] for r in held)
    assert {r["source"] for r in train}.isdisjoint(r["source"] for r in held)
    for row in train + held:
        assert {label for _, _, label in row["gold"]} == {"TAXNUM", "DATE", "EMAIL"}
        for start, end, label in row["gold"]:
            value = row["source"][start:end]
            assert value
            if label == "EMAIL":
                assert value.endswith("@example.invalid")
            if label == "TAXNUM":
                assert value.startswith("DEMO-TAX-")


def test_native_counts_actual_rendered_tokens_and_rejects_images():
    assert native.token_count(SimpleNamespace(chunks=[SimpleNamespace(tokens=[1, 2]), SimpleNamespace(tokens=[3])])) == 3
    with pytest.raises(ValueError, match="text-token"):
        native.token_count(SimpleNamespace(chunks=[SimpleNamespace(expected_tokens=123)]))


def test_native_admission_is_bound_to_exact_mode_and_tier():
    endpoint = "https://example.test/api/projects/demo"
    metadata = {"run_nonce": "same"}
    body = {"base_model": smoke.MODEL, "training_type": "GlobalStandard", "user_metadata": metadata}
    request = SimpleNamespace(method="POST", url=endpoint + "/fine_tuning/sessions", body=json.dumps(body))
    response = SimpleNamespace(http_request=request, http_response=SimpleNamespace(status_code=200,
        json=lambda: {"session_id": "abc", "request_id": "request"}))
    assert smoke.accepted_session(response, endpoint, metadata, text_only=False, training_type="GlobalStandard") == ("abc", "request")
    assert smoke.accepted_session(response, endpoint, metadata, text_only=True, training_type="GlobalStandard") is None
    assert smoke.accepted_session(response, endpoint, metadata, text_only=False, training_type="DeveloperTier") is None


def test_native_missing_dependencies_prevent_cloud_creation(monkeypatch, tmp_path):
    import sys
    called = []
    monkeypatch.setattr(sys, "argv", ["native", "--output", str(tmp_path / "run"), "--execute", "--watchdog-state",
                                     str(tmp_path / "watchdog.json"), "--cumulative-before-usd", "1"])
    def missing():
        raise ModuleNotFoundError("torch")
    monkeypatch.setattr(native, "preflight", missing)
    monkeypatch.setattr(native.lifecycle, "run_live", lambda *_a, **_kw: called.append(True))
    with pytest.raises(ModuleNotFoundError, match="torch"):
        native.main()
    assert not called
    assert not (tmp_path / "run").exists()


def test_actual_sdk_serializes_complete_native_sample_and_adam_requests(monkeypatch):
    """Intercept the real SDK dispatch before HTTP to verify complete bodies."""
    from threading import BoundedSemaphore
    from azure.ai.finetuningsessions import FineTuningSession
    from azure.ai.finetuningsessions.models import ModelInput, ModelInputChunk

    monkeypatch.setattr(FineTuningSession, "_start_heartbeat", lambda self: None)
    requests = []
    monkeypatch.setattr(FineTuningSession, "_post_and_poll",
        lambda self, path, body, **kw: requests.append((path, body.as_dict(), kw)))
    client = SimpleNamespace(_sample_semaphore=BoundedSemaphore(1), _completion_feed_enabled={})
    session = FineTuningSession(client, "session_fixture")
    session.sample(ModelInput(chunks=[ModelInputChunk(tokens=[1, 2, 3])]),
                   smoke.sampling_parameters([99]), checkpoint_id="checkpoint-fixture", num_samples=1)
    session.optim_step(smoke.optimizer_parameters())
    sample, optimizer = requests
    assert sample[0].endswith("/sample")
    assert sample[1]["sampling_params"] == {
        "max_tokens": 512, "temperature": 1.0, "top_p": 1.0, "top_k": -1, "stop_criteria": [99]}
    assert sample[1]["prompt"]["chunks"][0]["tokens"] == [1, 2, 3]
    assert sample[2]["extra_params"]["checkpoint_id"] == "checkpoint-fixture"
    assert optimizer[0].endswith("/optim_step")
    assert optimizer[1]["adam_params"] == {
        "learning_rate": 1e-5, "beta1": 0.9, "beta2": 0.999, "eps": 1e-8, "weight_decay": 0.0}
