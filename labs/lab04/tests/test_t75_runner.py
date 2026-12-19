"""Offline safety checks for the single authorized MAI training run.

Service-shaped fixtures include the normalization seen in the earlier MAI job.
No live credentials, training submissions or real cancellation calls are used.
"""
from __future__ import annotations

from copy import deepcopy
from contextlib import nullcontext
from datetime import UTC, datetime
import hashlib
import json
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
import httpx
from openai import OpenAI

from fsi_ft import jobs
from labs.lab04 import run_t75 as runner


def fixture_contract():
    return {
        "model": "MAI-Code-1.1-Flash-2026-09-15",
        "training_file": "file-training-owned",
        "validation_file": "file-validation-owned",
        "suffix": "fsi-lab04-rft-t75a",
        "extra_body": {"trainingType": "developerTier"},
        "method": {"type": "reinforcement", "reinforcement": {
            "grader": {"type": "python", "name": "finance_repair",
                       "source": "def grade(sample, item):\n    return 1.0\n"},
            "hyperparameters": deepcopy(runner.HYPERPARAMETERS),
        }},
    }


def service_job(contract=None, **updates):
    contract = contract or fixture_contract()
    value = {k: deepcopy(contract[k]) for k in
             ("model", "training_file", "validation_file", "suffix", "method")}
    value.update(id="ftjob-owned", created_at=1_797_000_000, status="running",
                 trainingType=contract["extra_body"]["trainingType"])
    # The observed service fills in unused fields and drops the Python name.
    value["method"]["reinforcement"]["grader"].update(
        name=None, input=None, operation=None, reference=None, image_tag="2025-05-08")
    value.update(updates)
    return value


@pytest.fixture
def settings():
    return SimpleNamespace(
        account_resource_id="/subscriptions/test-sub/resourceGroups/test-rg/providers/Microsoft.CognitiveServices/accounts/test-account",
        project_endpoint="https://test-account.services.ai.azure.com/api/projects/test-project",
        openai_endpoint="https://test-account.openai.azure.com",
        tenant_id="test-tenant", subscription_id="test-sub", resource_group="test-rg",
        account_name="test-account", project_name="test-project",
    )


@pytest.fixture
def isolated(monkeypatch, tmp_path):
    monkeypatch.setattr(runner, "LOCAL", tmp_path / "private")
    monkeypatch.setattr(runner, "PUBLIC", tmp_path / "public")
    runner.LOCAL.mkdir()
    runner.PUBLIC.mkdir()
    return tmp_path


def test_observed_service_grader_normalization_is_not_an_ownership_failure():
    runner.validate_remote(service_job(), fixture_contract())


@pytest.mark.parametrize("field,replacement", [
    ("model", "different-model"),
    ("training_file", "file-other-training"),
    ("validation_file", "file-other-validation"),
    ("suffix", "some-other-experiment"),
    ("trainingType", "globalStandard"),
])
def test_remote_identity_mismatch_is_rejected(field, replacement):
    value = service_job()
    value[field] = replacement
    with pytest.raises(ValueError):
        runner.validate_remote(value, fixture_contract())


@pytest.mark.parametrize("field,replacement", [
    ("source", "def grade(sample, item):\n    return 0.0\n"),
    ("type", "score_model"),
])
def test_remote_grader_behavior_mismatch_is_rejected(field, replacement):
    value = service_job()
    value["method"]["reinforcement"]["grader"][field] = replacement
    with pytest.raises(ValueError):
        runner.validate_remote(value, fixture_contract())


def test_other_training_method_is_rejected():
    value = service_job()
    value["method"] = {"type": "supervised", "supervised": {}}
    with pytest.raises(ValueError):
        runner.validate_remote(value, fixture_contract())


@pytest.mark.parametrize("created_at", [None, True, float("nan"), float("inf"), -1])
def test_nonfinite_or_invalid_creation_time_cannot_authorize_a_guard(created_at):
    with pytest.raises(ValueError):
        runner.validate_remote(service_job(created_at=created_at), fixture_contract())


@pytest.mark.parametrize("status,age,expected_calls", [
    ("running", runner.CANCEL_SECONDS - 1, 0),
    ("running", runner.CANCEL_SECONDS, 1),
    ("running", runner.ABSOLUTE_SECONDS + 1, 1),
    ("succeeded", runner.ABSOLUTE_SECONDS + 1, 0),
    ("cancelled", runner.ABSOLUTE_SECONDS + 1, 0),
    ("failed", runner.ABSOLUTE_SECONDS + 1, 0),
])
def test_guard_cancels_only_active_owned_work_at_original_deadline(
        monkeypatch, isolated, settings, status, age, expected_calls):
    runner.save(runner.LOCAL / "spec.json", {"test": "immutable"})
    job = service_job(status=status)
    now = job["created_at"] + age
    monkeypatch.setattr(runner.time, "time", lambda: now)
    monkeypatch.setattr(runner, "exact_job", lambda *_: job)
    client = MagicMock()
    client.__enter__.return_value = client
    monkeypatch.setattr(runner, "live_client", lambda *_args, **_kwargs: client)
    cancel = MagicMock(return_value={**job, "status": "cancelled"})
    monkeypatch.setattr(jobs, "cancel_job", cancel)
    monkeypatch.setattr(runner, "collect", lambda *_: None)

    state = runner.guard_once(settings, object())

    assert cancel.call_count == expected_calls
    assert state["cancel_at"] == job["created_at"] + runner.CANCEL_SECONDS
    assert state["absolute_cap"] == job["created_at"] + runner.ABSOLUTE_SECONDS
    if expected_calls:
        assert cancel.call_args.args[:2] == (settings, "ftjob-owned")


def test_failed_ownership_check_never_calls_cancel(monkeypatch, isolated, settings):
    runner.save(runner.LOCAL / "spec.json", {"test": "immutable"})
    def fail(*_):
        raise ValueError("Wrong immutable binding")
    monkeypatch.setattr(runner, "exact_job", fail)
    client = MagicMock()
    client.__enter__.return_value = client
    monkeypatch.setattr(runner, "live_client", lambda *_args, **_kwargs: client)
    cancel = MagicMock()
    monkeypatch.setattr(jobs, "cancel_job", cancel)

    with pytest.raises(ValueError, match="binding"):
        runner.guard_once(settings, object(), cancel=True)
    cancel.assert_not_called()


def test_other_environment_cannot_be_adopted(monkeypatch, isolated, settings):
    runner.save(runner.LOCAL / "spec.json", {"context_sha256": "another-environment"})
    with pytest.raises(ValueError, match="environment"):
        runner.exact_job(settings, MagicMock())


def test_pending_post_reconciliation_refuses_zero_or_multiple_matches(monkeypatch, isolated, settings):
    spec = {"context_sha256": runner.context(settings)}
    contract = fixture_contract()
    pending = {"status": "pending", "contract": contract,
               "created_at": datetime.fromtimestamp(1_797_000_000, UTC).isoformat()}
    runner.save(runner.LOCAL / "spec.json", spec)
    runner.save(runner.LOCAL / "job.json", pending)
    # Contract binding is independently tested below; here exercise ambiguity.
    if hasattr(runner, "validate_contract"):
        monkeypatch.setattr(runner, "validate_contract", lambda *_: {
            "started": 1_797_000_000, "admit_before": 1_797_000_000 + 2700})
    for matches in ([], [service_job(), service_job(id="ftjob-second")]):
        monkeypatch.setattr(jobs, "_all_pages", lambda _page, items=matches: items)
        with pytest.raises(RuntimeError, match="no replay"):
            runner.exact_job(settings, MagicMock())
        assert runner.read(runner.LOCAL / "job.json")["status"] == "pending"


@pytest.fixture
def authorized_journal(isolated, settings):
    spec = runner.prepare(settings)
    endpoint_hash = hashlib.sha256(settings.openai_endpoint.encode()).hexdigest()
    contract = fixture_contract()
    contract["model"] = spec["training_model"]
    contract["endpoint_sha256"] = endpoint_hash
    contract["method"]["reinforcement"] = {
        "grader": runner.configured_grader(), "hyperparameters": deepcopy(spec["hyperparameters"])}
    for filename, split, identifier in (
        ("training.json", "train.jsonl", contract["training_file"]),
        ("validation.json", "validation.jsonl", contract["validation_file"]),
    ):
        runner.save(runner.LOCAL / filename, {
            "status": "recorded", "response": {"id": identifier},
            "contract": {"sha256": runner.sha(runner.LOCAL / split),
                         "endpoint_sha256": endpoint_hash}})
    journal = {"status": "pending", "contract": contract,
               "created_at": datetime.now(UTC).isoformat()}
    return spec, journal


def test_unchanged_submission_is_bound_to_owned_inputs(settings, authorized_journal):
    spec, journal = authorized_journal
    intent = runner.validate_contract(settings, spec, journal)
    assert intent["spec_sha256"] == runner.sha(runner.LOCAL / "spec.json")


@pytest.mark.parametrize("field,replacement", [
    ("model", "different-model"),
    ("training_file", "file-other-training"),
    ("validation_file", "file-other-validation"),
    ("suffix", "unrelated-job"),
    ("endpoint_sha256", "different-endpoint"),
    ("extra_body", {"trainingType": "globalStandard"}),
])
def test_swapped_submission_contract_is_not_adopted(settings, authorized_journal, field, replacement):
    spec, journal = authorized_journal
    journal["contract"][field] = replacement
    with pytest.raises(ValueError):
        runner.validate_contract(settings, spec, journal)


def test_modified_upload_receipt_is_not_adopted(settings, authorized_journal):
    spec, journal = authorized_journal
    path = runner.LOCAL / "training.json"
    upload = runner.read(path)
    upload["contract"]["sha256"] = "different-data"
    runner.save(path, upload)
    with pytest.raises(ValueError, match="upload"):
        runner.validate_contract(settings, spec, journal)


def test_changed_training_recipe_is_not_adopted(settings, authorized_journal):
    spec, journal = authorized_journal
    journal["contract"]["method"]["reinforcement"]["hyperparameters"]["n_epochs"] = 999
    with pytest.raises(ValueError, match="hyperparameters"):
        runner.validate_contract(settings, spec, journal)


def test_changed_grader_is_not_adopted(settings, authorized_journal):
    spec, journal = authorized_journal
    journal["contract"]["method"]["reinforcement"]["grader"]["source"] += "\n# changed\n"
    with pytest.raises(ValueError, match="grader"):
        runner.validate_contract(settings, spec, journal)


def test_job_from_outside_generation_window_is_not_adopted(settings, authorized_journal):
    spec, journal = authorized_journal
    journal["created_at"] = "2000-01-01T00:00:00+00:00"
    with pytest.raises(ValueError, match="admission window"):
        runner.validate_contract(settings, spec, journal)


@pytest.mark.parametrize("source,age", [("watch", 75), ("scheduled", 360)])
def test_both_guards_need_fresh_bound_readiness(monkeypatch, isolated, source, age):
    runner.save(runner.LOCAL / "spec.json", {"test": "immutable"})
    now = 1_797_000_000
    monkeypatch.setattr(runner.time, "time", lambda: now)
    for name in ("watch", "scheduled"):
        runner.save(runner.LOCAL / ("guard-" + name + ".json"), {
            "heartbeat": now - age if name == source else now,
            "spec_sha256": runner.sha(runner.LOCAL / "spec.json")})
    with pytest.raises(ValueError, match="stale"):
        runner.verify_readiness()


def test_preparation_changes_only_training_and_validation_roles(settings, isolated):
    before = {name: (runner.DATA / name).read_bytes()
              for name in ("train.jsonl", "validation.jsonl", "test.jsonl")}
    runner.prepare(settings)
    for split in ("train.jsonl", "validation.jsonl"):
        original = [json.loads(line) for line in before[split].decode().splitlines()]
        prepared = [json.loads(line) for line in (runner.LOCAL / split).read_text(encoding="utf-8").splitlines()]
        expected = deepcopy(original)
        for row in expected:
            for message in row["messages"]:
                if message["role"] == "system":
                    message["role"] = "developer"
        assert prepared == expected
        assert all(row["messages"][-1]["role"] == "user" for row in prepared)
    assert not (runner.LOCAL / "test.jsonl").exists()
    assert before == {name: (runner.DATA / name).read_bytes() for name in before}


def test_upload_wait_cannot_use_previously_fresh_watchdog_to_authorize_post(
        monkeypatch, isolated, settings):
    spec = runner.prepare(settings)
    now = [runner.time.time()]
    monkeypatch.setattr(runner.time, "time", lambda: now[0])
    monkeypatch.setattr(runner, "prepare", lambda _: spec)
    monkeypatch.setattr(runner, "preflight", lambda *_: {})
    monkeypatch.setattr(runner, "resource_lock", lambda *_: nullcontext())
    runner.save(runner.PUBLIC / "guard-monitor-registration.json", {
        "enabled": True, "always": True, "interval_seconds": 300})
    for source in ("watch", "scheduled"):
        runner.save(runner.LOCAL / ("guard-" + source + ".json"), {
            "heartbeat": now[0], "spec_sha256": runner.sha(runner.LOCAL / "spec.json")})
    client = MagicMock()
    client.__enter__.return_value = client
    monkeypatch.setattr(runner, "live_client", lambda *_args, **_kwargs: client)
    monkeypatch.setattr(runner, "register", lambda *_args, **_kwargs: lambda _: None)
    def upload(_settings, path, **_kwargs):
        now[0] += 80
        return {"id": "file-" + path.stem}
    upload_spy = MagicMock(side_effect=upload)
    monkeypatch.setattr(jobs, "upload_file", upload_spy)
    submit = MagicMock()
    monkeypatch.setattr(jobs, "submit_rft", submit)

    with pytest.raises(ValueError, match="stale"):
        runner.submit(settings, object(), 1)

    assert upload_spy.call_count == 2
    submit.assert_not_called()


def test_cached_credential_reuses_fresh_token_for_identical_scope_and_options(monkeypatch):
    monkeypatch.setattr(runner.time, "time", lambda: 1000)
    token = SimpleNamespace(token="offline-fixture-token", expires_on=1600)
    underlying = MagicMock()
    underlying.get_token.return_value = token
    cached = runner.CachedCredential(underlying)

    first = cached.get_token("scope-one", tenant_id="fixture-tenant", claims="fixture-claims")
    second = cached.get_token("scope-one", claims="fixture-claims", tenant_id="fixture-tenant")

    assert first is token
    assert second is token
    underlying.get_token.assert_called_once_with(
        "scope-one", tenant_id="fixture-tenant", claims="fixture-claims")


def test_cached_credential_keeps_scopes_and_tenant_options_isolated(monkeypatch):
    monkeypatch.setattr(runner.time, "time", lambda: 1000)
    tokens = [SimpleNamespace(token=f"offline-fixture-{i}", expires_on=1600) for i in range(3)]
    underlying = MagicMock()
    underlying.get_token.side_effect = tokens
    cached = runner.CachedCredential(underlying)

    assert cached.get_token("scope-one", tenant_id="fixture-a") is tokens[0]
    assert cached.get_token("scope-two", tenant_id="fixture-a") is tokens[1]
    assert cached.get_token("scope-one", tenant_id="fixture-b") is tokens[2]
    assert cached.get_token("scope-one", tenant_id="fixture-a") is tokens[0]
    assert underlying.get_token.call_count == 3


def test_cached_credential_refreshes_inside_expiry_margin(monkeypatch):
    clock = [1000]
    monkeypatch.setattr(runner.time, "time", lambda: clock[0])
    old = SimpleNamespace(token="offline-fixture-old", expires_on=1300)
    fresh = SimpleNamespace(token="offline-fixture-fresh", expires_on=2000)
    underlying = MagicMock()
    underlying.get_token.side_effect = [old, fresh]
    cached = runner.CachedCredential(underlying)

    assert cached.get_token("scope-one") is old
    clock[0] = 1180
    assert cached.get_token("scope-one") is old
    clock[0] = 1181
    assert cached.get_token("scope-one") is fresh
    assert cached.get_token("scope-one") is fresh
    assert underlying.get_token.call_count == 2


def test_configured_grader_adds_only_threshold_metadata():
    from labs.lab04.grader import python_grader
    original = python_grader()
    configured = runner.configured_grader()
    assert configured == {**original, "pass_threshold": 0.5}
    assert configured["source"] == original["source"]
    assert "pass_threshold" not in original
    # The formula's failure/success ranges are 0 and [0.95, 1], respectively.
    # No dataset scores are inspected to choose this metadata value.
    assert 0 < configured["pass_threshold"] < 0.95


def test_original_thresholdless_guard_uses_saved_contract_without_preparing(
        monkeypatch, settings, authorized_journal):
    from labs.lab04.grader import python_grader
    spec, journal = authorized_journal
    original = python_grader()
    spec["grader_sha256"] = runner.digest(original)
    journal["contract"]["method"]["reinforcement"]["grader"] = original
    runner.save(runner.LOCAL / "spec.json", spec)
    intent = runner.read(runner.LOCAL / "intent.json")
    intent["spec_sha256"] = runner.sha(runner.LOCAL / "spec.json")
    runner.save(runner.LOCAL / "intent.json", intent)
    remote = service_job(journal["contract"], created_at=int(intent["started"]), status="failed")
    journal.update(status="recorded", response=remote)
    runner.save(runner.LOCAL / "job.json", journal)
    paths = [runner.LOCAL / name for name in
             ("spec.json", "intent.json", "job.json", "training.json", "validation.json")]
    original_bytes = {path: path.read_bytes() for path in paths}

    with pytest.raises(ValueError, match="immutable contract"):
        runner.prepare(settings)
    monkeypatch.setattr(runner, "prepare", lambda *_: pytest.fail("Guard must not reprepare an existing run"))
    monkeypatch.setattr(runner, "configured_grader", lambda: pytest.fail("Guard must use the original grader contract"))
    monkeypatch.setattr(runner, "live_client", lambda *_a, **_k: nullcontext(MagicMock()))
    monkeypatch.setattr(jobs, "get_job", lambda *_a, **_k: deepcopy(remote))
    monkeypatch.setattr(jobs, "cancel_job", lambda *_a, **_k: pytest.fail("Terminal job cannot be cancelled"))
    monkeypatch.setattr(runner, "collect", lambda *_: None)

    state = runner.guard_once(settings, object())
    assert state["status"] == "failed"
    assert state["spec_sha256"] == intent["spec_sha256"]
    assert original_bytes == {path: path.read_bytes() for path in paths}


@pytest.mark.parametrize("run_key", ["t75-retry2", "t75-other", "mai2-future"])
def test_other_run_keys_require_base_before_any_cloud_call(monkeypatch, isolated, settings, run_key):
    monkeypatch.setattr(runner, "RUN_KEY", run_key)
    monkeypatch.setattr(runner, "resource_lock", lambda *_: nullcontext())
    monkeypatch.setattr(runner, "preflight", lambda *_: pytest.fail("Cloud access before successor base admission"))
    monkeypatch.setattr(runner, "live_client", lambda *_a, **_k: pytest.fail("SDK access before successor base admission"))
    with pytest.raises(FileNotFoundError):
        runner.submit(settings, object(), 1)
    assert not (runner.LOCAL / "job.json").exists()


def test_submission_serializes_threshold_and_binds_its_hash(monkeypatch, isolated, settings):
    """Exercise the actual OpenAI serializer through an in-memory HTTP transport."""
    from labs.lab04.grader import python_grader
    requests = []
    now = int(runner.time.time())
    def transport(request):
        assert request.method == "POST"
        assert request.url.path == "/openai/v1/fine_tuning/jobs"
        payload = json.loads(request.content)
        requests.append(payload)
        journal = runner.read(runner.LOCAL / "job.json")
        assert journal["status"] == "pending"
        assert journal["contract"]["method"] == payload["method"]
        return httpx.Response(200, json={
            "id": "ftjob-offline-threshold", "object": "fine_tuning.job", "created_at": now,
            "status": "pending", "model": payload["model"], "training_file": payload["training_file"],
            "validation_file": payload["validation_file"], "method": payload["method"],
            "trainingType": payload["trainingType"], "suffix": payload["suffix"],
            "fine_tuned_model": None, "result_files": [], "trained_tokens": None, "error": None,
        })
    monkeypatch.setattr(runner, "resource_lock", lambda *_: nullcontext())
    monkeypatch.setattr(runner, "preflight", lambda *_: {})
    monkeypatch.setattr(runner, "verify_readiness", lambda: None)
    monkeypatch.setattr(runner, "register", lambda *_a, **_k: lambda _: None)
    monkeypatch.setattr(jobs, "upload_file", lambda _settings, path, **_kwargs: {"id": "file-" + path.stem})
    runner.save(runner.PUBLIC / "guard-monitor-registration.json", {
        "enabled": True, "always": True, "interval_seconds": 300})
    with httpx.Client(transport=httpx.MockTransport(transport)) as http_client:
        client = OpenAI(base_url="https://fixture.invalid/openai/v1/", api_key="offline-fixture",
                        max_retries=0, http_client=http_client)
        monkeypatch.setattr(runner, "live_client", lambda *_a, **_k: client)
        result = runner.submit(settings, object(), 1)

    assert result["id"] == "ftjob-offline-threshold"
    assert len(requests) == 1
    grader = requests[0]["method"]["reinforcement"]["grader"]
    assert grader == {**python_grader(), "pass_threshold": 0.5}
    assert runner.read(runner.LOCAL / "spec.json")["grader_sha256"] == runner.digest(grader)
    assert runner.read(runner.LOCAL / "job.json")["contract"]["method"]["reinforcement"]["grader"] == grader
    assert requests[0]["trainingType"] == "developerTier"


@pytest.fixture
def authorized_retry(monkeypatch, settings, authorized_journal):
    from labs.lab04.grader import python_grader
    spec, journal = authorized_journal
    source_local = runner.LOCAL.parent / "original-private"
    source_public = runner.PUBLIC.parent / "original-public"
    monkeypatch.setattr(runner, "ORIGINAL_LOCAL", source_local)
    monkeypatch.setattr(runner, "ORIGINAL_PUBLIC", source_public)
    original_spec = {**spec, "grader_sha256": runner.digest(python_grader())}
    original_contract = deepcopy(journal["contract"])
    original_contract["api_version"] = jobs.API_VERSION
    original_contract["method"]["reinforcement"]["grader"] = python_grader()
    original_job = service_job(original_contract, status="failed", fine_tuned_model=None)
    runner.save(source_local / "spec.json", original_spec)
    runner.save(source_local / "job.json", {"status": "recorded", "contract": original_contract,
        "response": original_job})
    intent = runner.read(runner.LOCAL / "intent.json")
    runner.save(source_local / "intent.json", {**intent, "generation": "original-generation",
        "started": intent["started"] - 3600, "spec_sha256": runner.sha(source_local / "spec.json")})
    runner.save(source_public / "training-status.json", original_job)
    monkeypatch.setattr(runner, "RUN_KEY", runner.RETRY_RUN_KEY)
    authorization = {"question_id": "Q34", "authorized": True, "owner_task": "T75",
        "run_key": runner.RETRY_RUN_KEY, "source_job_id": original_job["id"],
        "source_spec_sha256": runner.sha(source_local / "spec.json"), "pass_threshold": 0.5,
        "training_allowance_usd": 120, "allowed_changes": list(runner.RETRY_ALLOWED_CHANGES)}
    runner.save(runner.PUBLIC / "retry-authorization.json", authorization)
    return spec, original_contract, authorization


def test_q34_admits_only_exact_retry_and_retains_original_files(settings, authorized_retry):
    spec, original, _ = authorized_retry
    before = {path: path.read_bytes() for path in runner.ORIGINAL_LOCAL.glob("*.json")}
    admitted = runner.retry_authorization(settings, spec)
    assert admitted["source_contract"] == original
    outgoing = runner.record_retry_payload_diff(settings, spec, "file-fresh-training", "file-fresh-validation",
        runner.configured_grader(), deepcopy(spec["hyperparameters"]))
    receipt = runner.read(runner.PUBLIC / "retry-payload-diff.json")
    assert receipt["authorized_changes_only"] is True
    assert set(receipt["changes"]) == set(runner.RETRY_ALLOWED_CHANGES)
    assert receipt["retry_contract_sha256"] == runner.digest(outgoing)
    assert receipt["changes"]["method.reinforcement.grader.pass_threshold"] == {"before": None, "after": 0.5}
    assert outgoing["suffix"] == "fsi-lab04-rft-t75-retry1"
    assert before == {path: path.read_bytes() for path in before}


@pytest.mark.parametrize("field,value", [
    ("question_id", "Q35"), ("authorized", False), ("source_job_id", "ftjob-other"),
    ("source_spec_sha256", "changed"), ("pass_threshold", 0.6),
    ("training_allowance_usd", 121), ("allowed_changes", ["anything"]),
])
def test_q34_rejects_mismatched_authority(settings, authorized_retry, field, value):
    spec, _, authorization = authorized_retry
    authorization[field] = value
    runner.save(runner.PUBLIC / "retry-authorization.json", authorization)
    with pytest.raises(ValueError, match="authorization"):
        runner.retry_authorization(settings, spec)


@pytest.mark.parametrize("field", ["model", "data_sha256", "prepared_sha256", "grader_source_sha256", "hyperparameters", "training_allowance_usd"])
def test_q34_rejects_any_recipe_change(settings, authorized_retry, field):
    spec, _, _ = authorized_retry
    changed = deepcopy(spec)
    changed[field] = "unauthorized change"
    with pytest.raises(ValueError, match="only pass_threshold"):
        runner.retry_authorization(settings, changed)


def test_q34_requires_fresh_generation(settings, authorized_retry):
    spec, _, _ = authorized_retry
    path = runner.LOCAL / "intent.json"
    intent = runner.read(path)
    intent["generation"] = runner.read(runner.ORIGINAL_LOCAL / "intent.json")["generation"]
    runner.save(path, intent)
    with pytest.raises(ValueError, match="fresh generation"):
        runner.retry_authorization(settings, spec)


@pytest.mark.parametrize("change", ["reused_file", "changed_threshold", "changed_hyperparameter"])
def test_q34_payload_diff_refuses_unapproved_outgoing_changes(settings, authorized_retry, change):
    spec, original, _ = authorized_retry
    training = original["training_file"] if change == "reused_file" else "file-fresh-training"
    grader, hyperparameters = runner.configured_grader(), deepcopy(spec["hyperparameters"])
    if change == "changed_threshold":
        grader["pass_threshold"] = 0.6
    if change == "changed_hyperparameter":
        hyperparameters["n_epochs"] = 2
    with pytest.raises(ValueError, match="fresh uploads|more than Q34"):
        runner.record_retry_payload_diff(settings, spec, training, "file-fresh-validation", grader, hyperparameters)
    assert not (runner.PUBLIC / "retry-payload-diff.json").exists()


def test_q34_missing_authority_prevents_any_cloud_call(monkeypatch, isolated, settings):
    monkeypatch.setattr(runner, "RUN_KEY", runner.RETRY_RUN_KEY)
    monkeypatch.setattr(runner, "resource_lock", lambda *_: nullcontext())
    monkeypatch.setattr(runner, "preflight", lambda *_: pytest.fail("Cloud access before Q34 admission"))
    with pytest.raises(FileNotFoundError):
        runner.submit(settings, object(), 1)
    assert not (runner.LOCAL / "job.json").exists()


def test_q34_submission_publishes_exact_diff_before_paid_create(monkeypatch, settings, authorized_retry):
    spec, _, _ = authorized_retry
    monkeypatch.setattr(runner, "prepare", lambda *_: spec)
    monkeypatch.setattr(runner, "resource_lock", lambda *_: nullcontext())
    monkeypatch.setattr(runner, "preflight", lambda *_: {})
    monkeypatch.setattr(runner, "verify_readiness", lambda: None)
    monkeypatch.setattr(runner, "live_client", lambda *_a, **_k: nullcontext(MagicMock()))
    monkeypatch.setattr(runner, "register", lambda *_a, **_k: lambda _: None)
    monkeypatch.setattr(jobs, "upload_file", lambda _settings, path, **_kwargs: {"id": "file-fresh-" + path.stem})
    runner.save(runner.PUBLIC / "guard-monitor-registration.json", {
        "enabled": True, "always": True, "interval_seconds": 300})
    created = []
    def create(_settings, training_file, **kwargs):
        diff = runner.read(runner.PUBLIC / "retry-payload-diff.json")
        outgoing = diff["outgoing_contract"]
        assert diff["authorized_changes_only"] is True
        assert outgoing["training_file"] == training_file
        assert outgoing["validation_file"] == kwargs["validation_file"]
        assert outgoing["suffix"] == kwargs["suffix"]
        assert outgoing["method"]["reinforcement"] == {
            "grader": kwargs["grader"], "hyperparameters": kwargs["hyperparameters"]}
        created.append(training_file)
        return {"id": "ftjob-q34-fixture", "status": "pending", "created_at": int(runner.time.time())}
    monkeypatch.setattr(jobs, "submit_rft", create)
    assert not (runner.PUBLIC / "base.json").exists()
    result = runner.submit(settings, object(), 1)
    assert result["id"] == "ftjob-q34-fixture"
    assert created == ["file-fresh-train"]


@pytest.mark.parametrize("mismatch", [None, "job", "spec", "context"])
def test_terminal_guard_preserves_only_exact_completed_publication(monkeypatch, isolated, settings, mismatch):
    from labs.lab04 import finish_t75
    runner.save(runner.LOCAL / "spec.json", {"immutable": "fixture"})
    job = service_job(status="failed")
    identity = {"run_key": runner.RUN_KEY, "context_sha256": runner.context(settings),
                "spec_sha256": runner.sha(runner.LOCAL / "spec.json")}
    completion = {"status": "complete", "identity": identity, "job_id": job["id"], "created_at": job["created_at"]}
    if mismatch == "job":
        completion["job_id"] = "ftjob-other"
    elif mismatch == "spec":
        identity["spec_sha256"] = "other-spec"
    elif mismatch == "context":
        identity["context_sha256"] = "other-context"
    runner.save(runner.LOCAL / "completion.json", completion)
    runner.save(runner.LOCAL / "deployments.json", {"rows": []})
    runner.save(runner.PUBLIC / "training-status.json", {"published_snapshot": "retain"})
    before = (runner.PUBLIC / "training-status.json").read_bytes()
    calls = []
    monkeypatch.setattr(runner, "live_client", lambda *_a, **_k: nullcontext(MagicMock()))
    monkeypatch.setattr(runner, "exact_job", lambda *_: deepcopy(job))
    monkeypatch.setattr(runner, "collect", lambda *_: calls.append("collect"))
    monkeypatch.setattr(finish_t75, "guard_deployments", lambda *_: calls.append("deployment_guard"))
    monkeypatch.setattr(jobs, "cancel_job", lambda *_a, **_k: pytest.fail("Terminal training cannot be cancelled"))
    state = runner.guard_once(settings, object())
    assert calls[0] == "deployment_guard"
    assert state["job_id"] == job["id"]
    if mismatch is None:
        assert calls == ["deployment_guard"]
        assert state["terminal_evidence_preserved"] is True
        assert (runner.PUBLIC / "training-status.json").read_bytes() == before
    else:
        assert calls == ["deployment_guard", "collect"]
        assert not state.get("terminal_evidence_preserved")


@pytest.mark.parametrize("mismatch", [None, "job", "created_at", "run_key", "spec", "context",
    "status", "preserved_name", "preserved_hash", "preserved_missing", "preserved_bytes",
    "current_context", "current_spec", "current_run_key"])
def test_terminal_guard_preserves_only_exact_j648_recovery(monkeypatch, isolated, settings, mismatch):
    from labs.lab04 import finish_t75
    evidence = runner.ROOT / "evidence/lab04/t75-retry1"
    recovery = runner.read(evidence / "recovery-completion.json")
    preserved = runner.read(evidence / "completion-attempt-J648.json")
    identity = deepcopy(recovery["identity"])
    job = service_job(id=preserved["job_id"], created_at=preserved["created_at"], status="succeeded")
    monkeypatch.setattr(runner, "RUN_KEY", identity["run_key"])
    monkeypatch.setattr(runner, "context", lambda _: identity["context_sha256"])
    spec_path = runner.LOCAL / "spec.json"
    original_sha = runner.sha
    monkeypatch.setattr(runner, "sha", lambda path: identity["spec_sha256"] if path == spec_path else original_sha(path))
    preserved_path = runner.PUBLIC / "completion-attempt-J648.json"
    preserved_path.write_bytes((evidence / preserved_path.name).read_bytes())
    if mismatch in {"job", "created_at"}:
        job["id" if mismatch == "job" else "created_at"] = "ftjob-other" if mismatch == "job" else 1797019728
    elif mismatch in {"run_key", "spec", "context"}:
        key = mismatch if mismatch == "run_key" else mismatch + "_sha256"
        recovery["identity"][key] = "other"
    elif mismatch == "status":
        recovery["status"] = "needs_reconciliation"
    elif mismatch == "preserved_name":
        recovery["preserved_completion"] = "completion-other.json"
    elif mismatch == "preserved_hash":
        recovery["preserved_completion_sha256"] = "0" * 64
    elif mismatch == "preserved_missing":
        preserved_path.unlink()
    elif mismatch == "preserved_bytes":
        preserved_path.write_bytes(preserved_path.read_bytes() + b"\n")
    elif mismatch == "current_context":
        identity["context_sha256"] = recovery["identity"]["context_sha256"] = "other"
    elif mismatch == "current_spec":
        identity["spec_sha256"] = recovery["identity"]["spec_sha256"] = "other"
    elif mismatch == "current_run_key":
        monkeypatch.setattr(runner, "RUN_KEY", "other")
        recovery["identity"]["run_key"] = "other"
    runner.save(runner.LOCAL / "recovery-completion.json", recovery)
    runner.save(runner.LOCAL / "deployments.json", {"rows": []})
    snapshots = {}
    for name in ("training-status.json", "training-events.json", "accounting.json"):
        runner.save(runner.PUBLIC / name, {"published_snapshot": name})
        snapshots[name] = (runner.PUBLIC / name).read_bytes()
    calls = []
    monkeypatch.setattr(runner, "live_client", lambda *_a, **_k: nullcontext(MagicMock()))
    monkeypatch.setattr(runner, "exact_job", lambda *_: deepcopy(job))
    monkeypatch.setattr(runner, "collect", lambda *_: calls.append("collect"))
    monkeypatch.setattr(finish_t75, "guard_deployments", lambda *_: calls.append("deployment_guard"))
    monkeypatch.setattr(jobs, "cancel_job", lambda *_a, **_k: pytest.fail("Terminal training cannot be cancelled"))
    state = runner.guard_once(settings, object())
    assert calls[0] == "deployment_guard"
    if mismatch is None:
        assert calls == ["deployment_guard"]
        assert state["terminal_evidence_preserved"] is True
        assert {name: (runner.PUBLIC / name).read_bytes() for name in snapshots} == snapshots
    else:
        assert calls == ["deployment_guard", "collect"]
        assert not state.get("terminal_evidence_preserved")
