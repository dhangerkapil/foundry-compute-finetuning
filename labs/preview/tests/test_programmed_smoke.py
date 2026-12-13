"""Offline contracts for the optional Programmed Training FSI smoke."""
from __future__ import annotations

import json
import math
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re
from types import SimpleNamespace

import pytest

from labs.preview import programmed_smoke as smoke


def _proposals(task):
    return [{"text": task.source[a:b], "label": label} for a, b, label in sorted(task.gold)]


def _entities(grounded):
    return [{"label": row["label"], "span_ids": [m["span_id"] for m in row["matches"]]}
            for row in grounded["results"]]


def test_frozen_original_data_is_disjoint_and_exact():
    train, held = smoke.tasks()
    assert len(train) == len(held) == 4
    assert {t.uid for t in train}.isdisjoint(t.uid for t in held)
    assert {t.source for t in train}.isdisjoint(t.source for t in held)
    assert smoke.data_manifest() == smoke.data_manifest()
    for task in train + held:
        assert len(task.gold) == 3
        assert all(0 <= start < end <= len(task.source) for start, end, _ in task.gold)


def test_gold_not_exposed_in_grounding_result():
    task = smoke.tasks()[0][0]
    episode = smoke.Episode(task)
    result = episode.ground([{"text": "Synthetic", "label": "DATE"}])
    assert result["results"][0]["matches"]  # Source matching does not reveal correctness.
    reward, metrics = episode.finalize(_entities(result))
    assert reward == 0
    assert metrics["valid_finalization"]


def test_reward_matches_exact_label_and_boundary():
    task = smoke.tasks()[0][0]
    episode = smoke.Episode(task)
    grounded = episode.ground(_proposals(task))
    assert episode.finalize(_entities(grounded))[0] == 1
    partial = _entities(grounded)[:1]
    assert episode.finalize(partial)[0] == 0.5
    partial[0]["label"] = next(label for label in smoke.LABELS if label != partial[0]["label"])
    assert episode.finalize(partial)[0] == 0


def test_unseen_or_other_episode_span_cannot_be_submitted():
    first, second = smoke.tasks()[0][:2]
    old = smoke.Episode(first).ground(_proposals(first))["results"][0]["matches"][0]["span_id"]
    current = smoke.Episode(second)
    with pytest.raises(ValueError, match="not grounded"):
        current.finalize([{"label": "DATE", "span_ids": [old]}])
    with pytest.raises(ValueError, match="not grounded"):
        current.finalize([{"label": "DATE", "span_ids": ["fabricated"]}])


def test_repeated_text_returns_each_occurrence():
    episode = smoke.Episode(smoke.Task("repeat", "USD 5 USD 5", frozenset({(0, 5, "AMOUNT")})))
    matches = episode.ground([{"text": "USD 5", "label": "AMOUNT"}])["results"][0]["matches"]
    assert [(x["start"], x["end"]) for x in matches] == [(0, 5), (6, 11)]
    assert len({x["span_id"] for x in matches}) == 2


@pytest.mark.parametrize("bad", [None, {}, "DATE", [{"label": "UNKNOWN", "text": "x"}], [{"label": "DATE", "text": ""}]])
def test_invalid_proposals_fail_closed(bad):
    with pytest.raises(ValueError):
        smoke.Episode(smoke.tasks()[0][0]).ground(bad)


class Session:
    def __init__(self, *, invalid=False, fail_training=False):
        self.calls = []
        self.counter = 0
        self.invalid = invalid
        self.fail_training = fail_training

    def save_weights_for_sampler(self, **kwargs):
        self.calls.append(("sampler", kwargs))
        return {"checkpoint_id": kwargs["path"]}

    def sample(self, **kwargs):
        self.calls.append(("sample", kwargs))
        self.counter += 1
        ref = f"sample-{self.counter}"
        if self.invalid:
            return {"choices": [{"index": 0, "sample_ref": ref, "outcome": "invalid_model_output", "reason": "output_token_limit"}]}
        data = kwargs["text_only_input"]
        name = data["tools"][0]["function"]["name"]
        if name == "ground_entities":
            source = data["messages"][1]["content"]
            props = [{"text": re.search(pattern, source).group(), "label": label} for pattern, label in [
                (r"DEMO-ACCT-\d+", "ACCOUNT_REFERENCE"), (r"2026-11-\d+", "DATE"), (r"USD \d+\.25", "AMOUNT")]]
            args = {"proposals": props}
        else:
            args = {"entities": _entities(json.loads(data["messages"][-1]["content"]))}
        msg = {"role": "assistant", "tool_calls": [{"id": f"call-{self.counter}", "type": "function",
               "function": {"name": name, "arguments": json.dumps(args)}}]}
        return {"choices": [{"index": 0, "sample_ref": ref, "message": msg, "finish_reason": "tool_calls"}]}

    def forward_backward(self, **kwargs):
        self.calls.append(("train", kwargs))
        if self.fail_training:
            raise RuntimeError("uncertain write")
        return {"metrics": {"loss": 0.0}}

    def optim_step(self, args):
        self.calls.append(("optimizer", args))
        return {"metrics": {}}

    def save_weights(self, path):
        self.calls.append(("checkpoint", path))
        return {"checkpoint_id": path}


def test_two_update_driver_has_fixed_heldout_and_no_gold_training(tmp_path):
    session = Session()
    summary = smoke.exercise(session, tmp_path, sampling_params={"max_tokens": 512}, adam_params={"learning_rate": 1e-5})
    assert summary["status"] == "completed"
    assert [r["id"] for r in summary["before"]] == [r["id"] for r in summary["after"]]
    assert len(summary["before"]) == len(summary["after"]) == 4
    assert len(summary["updates"]) == 2
    assert len([c for c in session.calls if c[0] == "optimizer"]) == 2
    training_ids = {r["id"] for u in summary["updates"] for g in u["groups"] for r in g}
    assert len(training_ids) == 4
    assert training_ids.isdisjoint(summary["held_out_ids"])
    assert all(u["nonzero_advantages"] == 0 for u in summary["updates"])
    for name, args in session.calls:
        if name == "sample":
            assert args["num_samples"] == 1
            assert "gold" not in json.dumps(args)
        if name == "train":
            assert set(args) == {"text_only_input"}
            refs = args["text_only_input"]["samples"]
            assert len({r["sample_ref"] for r in refs}) == len(refs)
            assert all(math.isfinite(r["advantage"]) for r in refs)


def test_invalid_model_output_is_rewarded_as_invalid_not_silently_dropped():
    result = smoke.rollout(Session(invalid=True), smoke.tasks()[0][0], "ckpt", lambda: None, {})
    assert result["reward"] == -0.1
    assert result["sample_refs"] == ["sample-1"]
    assert not result["valid_finalization"]


def test_uncertain_training_write_is_not_replayed(tmp_path):
    session = Session(fail_training=True)
    with pytest.raises(RuntimeError, match="uncertain"):
        smoke.exercise(session, tmp_path, sampling_params={}, adam_params={})
    assert len([c for c in session.calls if c[0] == "train"]) == 1
    assert not any(c[0] == "optimizer" for c in session.calls)


def test_cooperative_deadline_stops_before_next_cloud_call(tmp_path):
    values = iter([0, 601])
    session = Session()
    with pytest.raises(TimeoutError):
        smoke.exercise(session, tmp_path, sampling_params={}, adam_params={}, clock=lambda: next(values))
    assert session.calls == []


@pytest.mark.parametrize("estimate,total", [(0, 0), (301, 0), (1, 1500), (float("nan"), 0), (1, -1)])
def test_spend_gate_rejects_before_network(tmp_path, estimate, total):
    with pytest.raises(ValueError, match="300/1500"):
        smoke.run_live(tmp_path, estimate_usd=estimate, cumulative_before_usd=total)


@pytest.mark.parametrize("estimate,total", [(300, 1200), (151, 600)])
def test_approved_spend_gate_boundary_passes_to_next_guard(monkeypatch, tmp_path, estimate, total):
    from labs.lab00 import run_cloud
    (tmp_path / ".agents/coord").mkdir(parents=True)
    monkeypatch.setattr(smoke, "__file__", str(tmp_path / "labs/preview/programmed_smoke.py"))
    monkeypatch.setattr(run_cloud.shutil, "which", lambda name: "coordinator")
    monkeypatch.setattr(smoke.subprocess, "run", lambda *_a, **_kw: SimpleNamespace(returncode=1))
    with pytest.raises(RuntimeError, match="BuildCoordinator is disabled"):
        smoke.run_live(tmp_path, estimate_usd=estimate, cumulative_before_usd=total)


def test_customer_live_entrypoint_reaches_configuration_without_coordination(monkeypatch, tmp_path):
    from fsi_ft.config import Settings
    from labs.lab00 import run_cloud
    monkeypatch.setattr(smoke, "__file__", str(tmp_path / "labs/preview/programmed_smoke.py"))
    monkeypatch.setattr(run_cloud.shutil, "which", lambda name: None)
    monkeypatch.setattr(smoke.subprocess, "run", lambda *_a, **_kw: pytest.fail("Unexpected external operation"))

    def reached_configuration(*args, **kwargs):
        raise ValueError("Customer configuration reached")

    monkeypatch.setattr(Settings, "load", reached_configuration)
    with pytest.raises(ValueError, match="Customer configuration reached"):
        smoke.run_live(tmp_path, estimate_usd=1, cumulative_before_usd=0)


def test_installed_sdk_text_only_contract_without_network():
    pytest.importorskip("azure.ai.finetuningsessions")
    from azure.ai.finetuningsessions._text_only import _sample_input, _text_training_body
    task = smoke.tasks()[0][0]
    payload = {"messages": [{"role": "system", "content": smoke.SYSTEM}, {"role": "user", "content": task.source}],
               "tools": smoke.tools_for_turn(0), "reasoning_effort": "low"}
    assert _sample_input(payload) == payload
    body = _text_training_body({"samples": [{"sample_ref": "opaque-ref", "advantage": 0.5}],
                               "loss_fn": "importance_sampling"}, None, "cross_entropy", None)
    assert body["text_only_input"]["samples"][0]["advantage"] == 0.5


def test_category_budget_stops_before_sample_dispatch():
    budget = smoke.TokenBudget(100)
    session = Session()
    with pytest.raises(ValueError, match="ceiling"):
        smoke.rollout(session, smoke.tasks()[0][0], "ckpt", lambda: None, {}, budget)
    assert session.calls == []
    assert all(v == 0 for v in budget.used.values())


def _created_response(status=200, endpoint="https://example.test/api/projects/demo", metadata=None):
    metadata = metadata or {"owner_task": "T11", "run_nonce": "my-run"}
    req = SimpleNamespace(method="POST", url=endpoint + "/fine_tuning/sessions?api-version=v1",
        body=json.dumps({"base_model": smoke.MODEL, "text_only": True, "training_type": "DeveloperTier", "user_metadata": metadata}))
    res = SimpleNamespace(status_code=status, json=lambda: {"session_id": "session_owned", "request_id": "request_owned"})
    return SimpleNamespace(http_request=req, http_response=res)


def test_create_id_capture_requires_successful_owned_request():
    endpoint = "https://example.test/api/projects/demo"
    metadata = {"owner_task": "T11", "run_nonce": "my-run"}
    assert smoke.accepted_session(_created_response(), endpoint, metadata) == ("session_owned", "request_owned")
    assert smoke.accepted_session(_created_response(status=403), endpoint, metadata) is None
    assert smoke.accepted_session(_created_response(endpoint="https://foreign.test"), endpoint, metadata) is None
    assert smoke.accepted_session(_created_response(metadata={"run_nonce": "foreign"}), endpoint, metadata) is None
    response = _created_response()
    response.http_request.method = "GET"
    assert smoke.accepted_session(response, endpoint, metadata) is None


@pytest.mark.parametrize("raw,resource,canonical", [
    ("abc", "model_abc", "session_abc"), ("model_abc", "model_abc", "session_abc"),
    ("session_abc", "session_abc", "session_abc")])
def test_sdk_identifier_forms(raw, resource, canonical):
    assert smoke.session_ids(raw) == {"raw_session_id": raw, "resource_session_id": resource, "session_id": canonical}


def test_guard_refuses_internal_post_replay_but_allows_next_explicit_scope(monkeypatch, tmp_path):
    monkeypatch.setattr(smoke, "_check_watchdog", lambda *_: None)
    guard = smoke.DispatchGuard(tmp_path / "watchdog.json", tmp_path / "run")
    request = SimpleNamespace(method="POST", url="https://example.test/fine_tuning/sessions/x/sample", body=b"{}")
    guard.begin()
    guard.before_http(request)
    with pytest.raises(RuntimeError, match="replay"):
        guard.before_http(request)
    guard.begin()
    guard.before_http(request)
    Path(str(guard.output) + ".stop").touch()
    with pytest.raises(TimeoutError):
        guard.before_http(request)
    request.url = "https://example.test/fine_tuning/sessions/x/complete"
    guard.before_http(request)


@pytest.mark.parametrize("fault", ["stale", "foreign_path", "not_watching", "dead_pid"])
def test_watchdog_state_must_be_fresh_live_and_bound(tmp_path, fault):
    output = tmp_path / "run"
    state = {"status": "watching", "pid": os.getpid(), "lifecycle_path": str(output / "lifecycle.json"),
             "touched_at": datetime.now(timezone.utc).isoformat()}
    path = tmp_path / "watchdog.json"
    path.write_text(json.dumps(state))
    smoke._check_watchdog(path, output)
    if fault == "stale":
        state["touched_at"] = (datetime.now(timezone.utc) - timedelta(seconds=31)).isoformat()
    elif fault == "foreign_path":
        state["lifecycle_path"] = str(tmp_path / "different" / "lifecycle.json")
    elif fault == "not_watching":
        state["status"] = "stopped"
    else:
        state["pid"] = 2 ** 30
    path.write_text(json.dumps(state))
    with pytest.raises(RuntimeError, match="watchdog"):
        smoke._check_watchdog(path, output)


@pytest.mark.parametrize("mode,raw", [("accepted_failure", "abc"), ("accepted_failure", "model_abc"),
    ("accepted_failure", "session_abc"), ("unknown_failure", "abc"), ("ready", "abc"),
    ("close_failure", "abc"), ("foreign_ready", "abc")])
def test_live_lifecycle_ownership_and_cleanup(monkeypatch, tmp_path, mode, raw):
    from fsi_ft.config import Settings
    import azure.ai.finetuningsessions as sdk
    import azure.identity as identity
    endpoint = "https://example.test/api/projects/mapped"
    monkeypatch.setattr(Settings, "load", lambda *_: SimpleNamespace(project_endpoint=endpoint, tenant_id="test", azure_config_dir=""))
    monkeypatch.setenv("AZURE_AI_PROJECT_ENDPOINT", "https://foreign.test/api/projects/other")
    monkeypatch.setattr(smoke.subprocess, "run", lambda *_args, **_kwargs: SimpleNamespace(returncode=0))
    monkeypatch.setattr(smoke, "_check_watchdog", lambda *_: None)
    monkeypatch.setattr(identity, "AzureCliCredential", lambda **_: SimpleNamespace(close=lambda: None))
    created, closed, unloads = [], [], []
    class FakeClient:
        def __init__(self, **kwargs):
            assert kwargs["endpoint"] == endpoint
            self.hook = kwargs["raw_response_hook"]
        def close(self):
            pass
        def send_request(self, request):
            unloads.append(request.url)
            return SimpleNamespace(status_code=200)
    monkeypatch.setattr(sdk, "FineTuningSessionClient", FakeClient)
    def create(client, **kwargs):
        created.append(kwargs)
        if mode == "unknown_failure":
            raise TimeoutError("Response lost")
        response = _created_response(endpoint=endpoint, metadata=kwargs["user_metadata"])
        response.http_response.json = lambda: {"session_id": raw, "request_id": "req"}
        client.hook(response)
        if mode == "accepted_failure":
            raise TimeoutError("Model loading timed out")
        def close():
            closed.append(True)
            if mode == "close_failure":
                raise RuntimeError("Close failed")
        return SimpleNamespace(session_id="session_foreign" if mode == "foreign_ready" else smoke.session_ids(raw)["session_id"], close=close)
    monkeypatch.setattr(sdk.FineTuningSession, "create", create)
    monkeypatch.setattr(smoke, "exercise", lambda *_args, **_kwargs: {})
    output = tmp_path / "run"
    if mode in ("accepted_failure", "unknown_failure", "foreign_ready"):
        with pytest.raises((TimeoutError, RuntimeError)):
            smoke.run_live(output, estimate_usd=1, cumulative_before_usd=1, watchdog_state=tmp_path / "watchdog.json")
    else:
        smoke.run_live(output, estimate_usd=1, cumulative_before_usd=1, watchdog_state=tmp_path / "watchdog.json")
    lifecycle = json.loads((output / "lifecycle.json").read_text())
    assert len(created) == 1
    if mode == "unknown_failure":
        assert lifecycle["session_id"] is None
        assert not unloads and not closed
    elif mode in ("accepted_failure", "foreign_ready"):
        assert len(unloads) == 1 and not closed
        assert "/" + smoke.session_ids(raw)["resource_session_id"] + "/complete?" in unloads[0]
    else:
        assert len(closed) == 1 and not unloads
    if mode == "close_failure":
        assert lifecycle["cleanup"] == "failed_requires_independent_unload"
    with pytest.raises(FileExistsError):
        smoke.run_live(output, estimate_usd=1, cumulative_before_usd=1, watchdog_state=tmp_path / "watchdog.json")
    assert len(created) == 1
