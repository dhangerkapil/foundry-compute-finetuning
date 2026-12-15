"""Offline fault injection for HC4 route, queue, ownership and grader proof."""
from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from labs.hc4 import grader_project_probe as probe, r0, training_transport as runtime


def settings(alias):
    return SimpleNamespace(account_resource_id="/fixture/" + alias, account_name=alias,
        project_name="project-fixture", tenant_id="fixture-tenant",
        project_endpoint="https://" + alias + ".services.ai.azure.com/api/projects/project-fixture")


def fixture_url(account, path):
    return "https://" + account + ".services.ai.azure.com" + path


def request(kind="supervised"):
    body = {"hyperparameters": {"batch_size": 1, "n_epochs": 1, "learning_rate_multiplier": 0.3}}
    if kind == "reinforcement":
        body = {"hyperparameters": {"batch_size": 1, "n_epochs": 1, "compute_multiplier": 1, "eval_samples": 1},
                "grader": {"type": "python", "source": "def grade(sample,item): return 1.0", "name": "fixture"}}
    return {"model": "gpt-oss-120b", "training_file": "file-training", "validation_file": "file-validation",
            "suffix": "fsi-hc4-fixture", "method": {"type": kind, kind: body},
            "extra_body": {"trainingType": "GlobalStandard"}}


def job(*, job_id="ftjob-fixture", kind="supervised", status="running"):
    result = request(kind)
    result.update(id=job_id, status=status, created_at=1000, finished_at=None, seed=None, estimated_finish=2000)
    result["trainingType"] = result.pop("extra_body")["trainingType"]
    return result


class Page:
    def __init__(self, data, next_page=None):
        self.data, self.next_page, self.followed = data, next_page, 0
    def model_dump(self, **kwargs):
        return {"data": deepcopy(self.data), "has_more": self.next_page is not None}
    def get_next_page(self):
        self.followed += 1
        assert self.next_page is not None
        return self.next_page


@pytest.fixture
def work(tmp_path, monkeypatch):
    state = SimpleNamespace(root=tmp_path, now=datetime(2030, 1, 1, tzinfo=UTC), enabled=True, calls=[])
    state.resources = {alias: runtime.bind_resource(alias, settings(alias)) for alias in ("primary", "secondary")}
    monkeypatch.setattr(runtime, "ROOT", tmp_path)
    monkeypatch.setattr(r0, "enabled", lambda *, root: state.enabled and root == tmp_path)
    def transport(alias, page=None, **kwargs):
        client = SimpleNamespace(base_url=probe.project_url(settings(alias)))
        def options(**values):
            assert values["max_retries"] == 0 and 0 < values["timeout"] <= 90
            state.calls.append((alias, "options"))
            return client
        def list_jobs(**values):
            assert values == {"limit": 100}
            state.calls.append((alias, "list"))
            return Page([]) if page is None else page
        client.with_options = options
        client.fine_tuning = SimpleNamespace(jobs=SimpleNamespace(list=list_jobs))
        args = {"coordination_root": tmp_path, "admission_deadline": state.now + timedelta(minutes=20),
                "settings": settings(alias), "client": client, "now": lambda: state.now, **kwargs}
        return runtime.make_transport(alias, **args)
    state.transport = transport
    def snapshot(primary=None, secondary=None):
        transports = {"primary": transport("primary", primary), "secondary": transport("secondary", secondary)}
        return runtime.capture_queues(transports, now=lambda: state.now)
    state.snapshot = snapshot
    return state


def reseal(value, field):
    value.pop(field, None)
    value[field] = r0.canonical_hash(value)
    return value


def owned(work, observed, slot):
    alias = runtime.SLOT_RESOURCES[slot]
    payload = request(observed["method"]["type"])
    return {"task": "T90", "adapter_slot": slot, "resource": work.resources[alias],
            "registration_sha256": "a" * 64, "request": payload, "request_sha256": r0.canonical_hash(payload),
            "job_id": observed["id"], "created_at": observed["created_at"]}


def admit(work, slot, snapshot, **kwargs):
    return runtime.admit_slot(slot, snapshot, work.resources, now=work.now, max_age_seconds=60, **kwargs)


def test_resources_and_actual_sdk_route_are_bound(work):
    for alias in ("primary", "secondary"):
        transport = work.transport(alias)
        assert transport.resource == work.resources[alias]
        assert transport.resource["route"] == "project"
        assert transport.resource["token_scope"] == "https://ai.azure.com/.default"
        transport.client.base_url = "https://wrong.example.invalid/openai/v1/"
        with pytest.raises(ValueError, match="actual project route"):
            transport.check()
    assert work.resources["primary"]["account_sha256"] != work.resources["secondary"]["account_sha256"]
    assert runtime.SLOT_RESOURCES == {1: "secondary", 5: "primary", 7: "primary"}


@pytest.mark.parametrize("endpoint", [
    fixture_url("primary", "/openai/v1"),
    fixture_url("secondary", "/api/projects/project-fixture"),
    fixture_url("primary", "/api/projects/other"),
    fixture_url("primary", "/api/projects/project-fixture?api-version=v1"),
])
def test_wrong_or_account_routes_are_refused(endpoint):
    configured = settings("primary")
    configured.project_endpoint = endpoint
    with pytest.raises(ValueError, match="exact project route"):
        runtime.bind_resource("primary", configured)


def test_read_mode_refuses_disable_expiry_and_clock_rollback(work, monkeypatch):
    transport = work.transport("primary")
    work.enabled = False
    with pytest.raises(ValueError, match="disabled"):
        transport.check()
    work.enabled = True
    work.now += timedelta(minutes=21)
    with pytest.raises(TimeoutError):
        transport.check()
    work.now -= timedelta(hours=3)
    monkeypatch.setattr(runtime.time, "monotonic", lambda: transport.monotonic_deadline + 1)
    with pytest.raises(TimeoutError):
        transport.check()


@pytest.mark.parametrize("kwargs", [{"admission_deadline": None}, {"cleanup_job_id": "ftjob-fixture"},
                                     {"cleanup": True}, {"cleanup": True, "cleanup_job_id": "../foreign"}])
def test_transport_modes_require_explicit_valid_bounds(work, kwargs):
    with pytest.raises((ValueError, TypeError)):
        work.transport("primary", **kwargs)


def real_constructor(work, monkeypatch, *, cleanup=False, token=None):
    import azure.identity
    import httpx
    import openai
    from labs.round2 import scoped_host
    observed = {}
    monkeypatch.setattr(scoped_host, "ScopedCliCredential", lambda configured: observed.setdefault("settings", configured) or object())
    def provider(credential, scope):
        observed["scope"] = scope
        return token or (lambda: "fixture-token")
    monkeypatch.setattr(azure.identity, "get_bearer_token_provider", provider)
    monkeypatch.setattr(httpx, "Client", lambda **kwargs: SimpleNamespace(**kwargs))
    monkeypatch.setattr(openai, "OpenAI", lambda **kwargs: SimpleNamespace(**kwargs))
    transport = runtime.make_transport("primary", coordination_root=work.root,
        settings=settings("primary"), admission_deadline=work.now + timedelta(minutes=20),
        cleanup=cleanup, cleanup_job_id="ftjob-owned" if cleanup else None, now=lambda: work.now)
    return transport, observed


@pytest.mark.parametrize("cleanup", [False, True])
def test_http_hook_allows_only_get_or_exact_cleanup_cancel(work, monkeypatch, cleanup):
    transport, observed = real_constructor(work, monkeypatch, cleanup=cleanup)
    client = transport.client
    assert observed["scope"] == probe.SCOPE and client.max_retries == 0
    assert client.http_client.follow_redirects is False
    assert client.api_key() == "fixture-token"
    hook = client.http_client.event_hooks["request"][0]
    def send(method, path, *, full=False):
        req = SimpleNamespace(method=method, url=path if full else client.base_url + path, extensions={})
        hook(req)
        assert all(0 < n <= 90 for n in req.extensions["timeout"].values())
    send("GET", "fine_tuning/jobs")
    for method, path in [("POST", "files"), ("POST", "fine_tuning/jobs"),
                         ("POST", "fine_tuning/jobs/foreign/cancel"), ("DELETE", "files/file-owned")]:
        with pytest.raises(ValueError, match="refuses"):
            send(method, path)
    with pytest.raises(ValueError, match="refuses"):
        send("GET", "https://other.example.invalid/", full=True)
    if cleanup:
        work.enabled = False
        work.now += timedelta(days=3)
        send("GET", "fine_tuning/jobs/ftjob-owned")
        send("POST", "fine_tuning/jobs/ftjob-owned/cancel")
        assert client.api_key() == "fixture-token"
    else:
        with pytest.raises(ValueError, match="refuses"):
            send("POST", "fine_tuning/jobs/ftjob-owned/cancel")
        work.enabled = False
        with pytest.raises(ValueError, match="disabled"):
            send("GET", "fine_tuning/jobs")
        with pytest.raises(ValueError, match="disabled"):
            client.api_key()


def test_provider_error_is_sanitized_and_late_token_is_refused(work, monkeypatch):
    from fsi_ft.clients import RequestNotSentError
    sentinel = "SENTINEL_CREDENTIAL_MUST_NOT_ESCAPE"
    def failed_token():
        raise RuntimeError(sentinel)
    transport, _ = real_constructor(work, monkeypatch, token=failed_token)
    with pytest.raises(RequestNotSentError) as caught:
        transport.client.api_key()
    assert sentinel not in str(caught.value) and "RuntimeError" in str(caught.value)
    def late_token():
        work.now += timedelta(minutes=21)
        return sentinel
    transport, _ = real_constructor(work, monkeypatch, token=late_token)
    with pytest.raises(TimeoutError) as caught:
        transport.client.api_key()
    assert sentinel not in str(caught.value)


def test_queue_capture_follows_every_page_and_checks_two_resources(work):
    first = Page([job(job_id="ftjob-one", status="succeeded")], Page([job(job_id="ftjob-two")]))
    snapshot = work.snapshot(primary=first)
    assert first.followed == 1 and snapshot["queues"]["primary"]["page_counts"] == [1, 1]
    assert work.calls == [("primary", "options"), ("primary", "list"), ("secondary", "options"), ("secondary", "list")]
    assert runtime.verify_queue_snapshot(snapshot, work.resources, now=work.now, max_age_seconds=60) == snapshot
    with pytest.raises(ValueError, match="active work"):
        admit(work, 5, snapshot)


@pytest.mark.parametrize("page", [
    {"data": [], "has_more": True}, {"data": []}, {"data": [], "has_more": None},
    {"data": [job(status="unknown-service-state")], "has_more": False},
    {"data": [{"id": "ftjob-no-time", "status": "running"}], "has_more": False},
    Page([job()], Page([job()])),
])
def test_queue_capture_refuses_incomplete_unknown_and_duplicate_pages(work, page):
    with pytest.raises(ValueError, match="Complete queue capture failed"):
        work.snapshot(primary=page)


def test_queue_capture_bounds_pages_and_sanitizes_service_errors(work):
    primary = work.transport("primary", Page([job()], Page([job(job_id="ftjob-next")])))
    transports = {"primary": primary, "secondary": work.transport("secondary")}
    with pytest.raises(ValueError, match="Complete queue capture failed"):
        runtime.capture_queues(transports, now=lambda: work.now, max_pages=1)
    sentinel = "SENTINEL_SERVICE_BODY_MUST_NOT_ESCAPE"
    def failed(**kwargs):
        raise RuntimeError(sentinel)
    primary.client.fine_tuning.jobs.list = failed
    with pytest.raises(ValueError) as caught:
        runtime.capture_queues(transports, now=lambda: work.now)
    assert sentinel not in str(caught.value) and "RuntimeError" in str(caught.value)


def test_terminal_pilot_response_shape_does_not_block_complete_queue(work):
    # Shape of the retained public pilot response, with fixture identities/source.
    historical = job(kind="reinforcement", status="cancelled")
    historical["method"].update(supervised=None, dpo=None)
    historical["method"]["reinforcement"]["grader"]["name"] = None
    historical["method"]["reinforcement"]["hyperparameters"] = {
        "batch_size": 4, "compute_multiplier": None, "eval_interval": 5, "eval_samples": 1,
        "learning_rate_multiplier": 1.0, "n_epochs": 1, "reasoning_effort": None}
    historical.update(trainingType="globalStandard", finished_at=1500)
    snapshot = work.snapshot(primary=Page([historical]))
    assert admit(work, 5, snapshot)["queue_admissible"] is True
    preserved = snapshot["queues"]["primary"]["jobs"][0]["method"]["reinforcement"]["hyperparameters"]
    assert preserved == historical["method"]["reinforcement"]["hyperparameters"]


@pytest.mark.parametrize("effort", [None, "default", "low", "medium", "high"])
def test_service_reasoning_effort_enum_is_preserved_in_accepted_identity(effort):
    actual = job(kind="reinforcement")
    actual["method"]["reinforcement"]["hyperparameters"]["reasoning_effort"] = effort
    accepted = runtime.accepted_job_identity(actual)
    assert accepted["job"]["method"]["reinforcement"]["hyperparameters"]["reasoning_effort"] == effort
    runtime.verify_job_identity(actual, request("reinforcement"), job_id=actual["id"])
    actual["method"]["reinforcement"]["hyperparameters"]["reasoning_effort"] = "low" if effort != "low" else "high"
    with pytest.raises(ValueError, match="accepted owned identity"):
        runtime.assert_owned_job(actual, accepted)


@pytest.mark.parametrize("effort", ["auto", "maximum", "", 1, True, {}, ["low"]])
def test_service_reasoning_effort_rejects_unknown_or_arbitrary_values(effort):
    actual = job(kind="reinforcement")
    actual["method"]["reinforcement"]["hyperparameters"]["reasoning_effort"] = effort
    with pytest.raises(ValueError, match="Malformed job hyperparameters"):
        runtime.job_view(actual)


def test_service_reasoning_effort_does_not_expand_numeric_request_recipe():
    actual, payload = job(kind="reinforcement"), request("reinforcement")
    for value in (actual, payload):
        value["method"]["reinforcement"]["hyperparameters"]["reasoning_effort"] = "low"
    with pytest.raises(ValueError, match="Unsupported method settings"):
        runtime.verify_job_identity(actual, payload, job_id=actual["id"])


@pytest.mark.parametrize("defect", ["legacy-hp", "direct-type", "conflicting-type", "top-extra", "extra-body", "method-union", "method-body", "grader-semantic"])
def test_identity_refuses_unsupported_or_conflicting_explicit_settings(defect):
    actual, payload = job(kind="reinforcement"), request("reinforcement")
    if defect == "legacy-hp":
        payload["hyperparameters"] = {"n_epochs": 9}
    elif defect in {"direct-type", "conflicting-type"}:
        payload["trainingType"] = "DeveloperTier"
        if defect == "direct-type":
            del payload["extra_body"]
    elif defect == "top-extra":
        payload["integrations"] = [{"type": "unsupported"}]
    elif defect == "extra-body":
        payload["extra_body"]["unknown"] = "ignored-before"
    elif defect == "method-union":
        payload["method"]["supervised"] = {"hyperparameters": {"n_epochs": 9}}
    elif defect == "method-body":
        payload["method"]["reinforcement"]["unknown"] = "ignored-before"
    else:
        payload["method"]["reinforcement"]["grader"]["image_tag"] = "unsupported"
    with pytest.raises(ValueError, match="Unsupported"):
        runtime.verify_job_identity(actual, payload, job_id=actual["id"])


def test_identity_allows_descriptive_grader_name_difference():
    actual, payload = job(kind="reinforcement"), request("reinforcement")
    actual["method"]["reinforcement"]["grader"]["name"] = None
    proof = runtime.verify_job_identity(actual, payload, job_id=actual["id"])
    assert "name" not in proof["job"]["method"]["reinforcement"]["grader"]


@pytest.mark.parametrize("defect", ["stale", "future", "incomplete", "wrong-resource", "same-resource", "bad-count", "missing-resource", "source", "unknown-status"])
def test_queue_admission_rechecks_freshness_resource_and_completeness(work, defect):
    snapshot = work.snapshot(primary=Page([job(status="succeeded")]))
    expected = deepcopy(work.resources)
    if defect == "stale":
        work.now += timedelta(seconds=61)
    elif defect == "future":
        snapshot["finished_at"] = (work.now + timedelta(seconds=1)).isoformat()
    elif defect == "incomplete":
        snapshot["queues"]["primary"]["complete"] = False
    elif defect == "wrong-resource":
        snapshot["queues"]["primary"]["resource"]["route"] = "account"
    elif defect == "same-resource":
        expected["secondary"]["account_sha256"] = expected["primary"]["account_sha256"]
    elif defect == "bad-count":
        snapshot["queues"]["primary"]["page_counts"] = [2]
    elif defect == "missing-resource":
        del snapshot["queues"]["secondary"]
    elif defect == "source":
        snapshot["source_sha256"] = "a" * 64
    elif defect == "unknown-status":
        snapshot["queues"]["primary"]["jobs"][0]["status"] = "unknown"
    reseal(snapshot, "snapshot_sha256")
    with pytest.raises(ValueError):
        runtime.admit_slot(5, snapshot, expected, now=work.now, max_age_seconds=60)


def test_selected_empty_and_one_exact_owned_peer_allows_overlap(work):
    peer = job()
    snapshot = work.snapshot(secondary=Page([peer]))
    result = admit(work, 5, snapshot, owned_jobs={"secondary": owned(work, peer, 1)})
    assert result["queue_admissible"] is True and result["execution_enabled"] is False
    assert admit(work, 1, work.snapshot(primary=Page([peer])), owned_jobs={"primary": owned(work, peer, 5)})["queue_admissible"]


@pytest.mark.parametrize("defect", ["unowned", "multiple", "wrong-job", "wrong-created", "wrong-request", "wrong-slot", "bad-registration", "selected-busy"])
def test_unowned_mismatched_multiple_or_selected_active_work_refuses(work, defect):
    peer = job()
    contract = owned(work, peer, 1)
    rows, primary, contracts = [peer], Page([]), {"secondary": contract}
    if defect == "unowned":
        contracts = {}
    elif defect == "multiple":
        rows.append(job(job_id="ftjob-another"))
    elif defect == "wrong-job":
        contract["job_id"] = "ftjob-wrong"
    elif defect == "wrong-created":
        contract["created_at"] = 999
    elif defect == "wrong-request":
        contract["request"]["suffix"] = "different"
        contract["request_sha256"] = r0.canonical_hash(contract["request"])
    elif defect == "wrong-slot":
        contract["adapter_slot"] = 5
    elif defect == "bad-registration":
        contract["registration_sha256"] = None
    elif defect == "selected-busy":
        primary = Page([job(job_id="ftjob-primary")])
    with pytest.raises(ValueError):
        admit(work, 5, work.snapshot(primary=primary, secondary=Page(rows)), owned_jobs=contracts)


@pytest.mark.parametrize("status", ["succeeded", "failed", "cancelled"])
def test_slot_seven_requires_exact_terminal_slot_five_in_fresh_queue(work, status):
    preceding = job(status=status)
    contract = owned(work, preceding, 5)
    assert admit(work, 7, work.snapshot(primary=Page([preceding])), slot5_terminal=contract)["queue_admissible"]
    with pytest.raises(ValueError, match="Slot 5"):
        admit(work, 7, work.snapshot(), slot5_terminal=contract)
    contract["adapter_slot"] = 7
    with pytest.raises(ValueError, match="Slot 7"):
        admit(work, 7, work.snapshot(primary=Page([preceding])), slot5_terminal=contract)


@pytest.mark.parametrize("field", ["model", "training_file", "validation_file", "suffix", "trainingType", "created_at", "id", "seed"])
def test_request_identity_rejects_each_changed_identity_field(field):
    actual, payload = job(), request()
    actual["seed"], payload["seed"] = 123, 123
    runtime.verify_job_identity(actual, payload, job_id="ftjob-fixture", expected_created_at=1000)
    actual[field] = 999 if field in {"created_at", "seed"} else "wrong"
    with pytest.raises(ValueError):
        runtime.verify_job_identity(actual, payload, job_id="ftjob-fixture", expected_created_at=1000)


@pytest.mark.parametrize("field,bad", [("batch_size", 2), ("n_epochs", 2), ("compute_multiplier", None),
                                        ("compute_multiplier", "auto"), ("compute_multiplier", True), ("eval_samples", 2)])
def test_request_identity_requires_every_explicit_hyperparameter(field, bad):
    actual, payload = job(kind="reinforcement"), request("reinforcement")
    actual["method"]["reinforcement"]["hyperparameters"][field] = bad
    with pytest.raises(ValueError):
        runtime.verify_job_identity(actual, payload, job_id=actual["id"])


@pytest.mark.parametrize("defect", ["kind", "grader-type", "grader-source", "format"])
def test_request_identity_rejects_method_grader_and_format_drift(defect):
    actual, payload = job(kind="reinforcement"), request("reinforcement")
    for value in (actual, payload):
        value["method"]["reinforcement"]["response_format"] = {"type": "json_object"}
    runtime.verify_job_identity(runtime.job_view(actual), payload, job_id=actual["id"])
    if defect == "kind":
        actual["method"] = request()["method"]
    elif defect == "grader-type":
        actual["method"]["reinforcement"]["grader"]["type"] = "score_model"
    elif defect == "grader-source":
        actual["method"]["reinforcement"]["grader"]["source"] += "\n# changed"
    else:
        actual["method"]["reinforcement"]["response_format"] = {"type": "text"}
    with pytest.raises(ValueError):
        runtime.verify_job_identity(actual, payload, job_id=actual["id"])


def test_owned_cleanup_preserves_null_hyperparameters_but_not_status_or_forecast():
    actual = job(kind="reinforcement")
    actual["method"]["reinforcement"]["hyperparameters"]["compute_multiplier"] = None
    accepted = runtime.accepted_job_identity(actual)
    with pytest.raises(ValueError, match="explicit hyperparameter"):
        runtime.verify_job_identity(actual, request("reinforcement"), job_id=actual["id"])
    actual.update(status="cancelled", finished_at=2500, estimated_finish=4000, trainingType="globalStandard")
    assert runtime.assert_owned_job(actual, accepted) == accepted
    assert runtime.job_view(actual)["estimated_finish"] == 4000
    actual["method"]["reinforcement"]["hyperparameters"]["compute_multiplier"] = 1
    with pytest.raises(ValueError, match="accepted owned identity"):
        runtime.assert_owned_job(actual, accepted)


@pytest.mark.parametrize("field", ["model", "training_file", "validation_file", "suffix", "trainingType", "created_at", "id", "seed", "grader-source"])
def test_cleanup_authority_requires_all_stable_accepted_fields(field):
    actual = job(kind="reinforcement")
    accepted = runtime.accepted_job_identity(actual)
    if field == "grader-source":
        actual["method"]["reinforcement"]["grader"]["source"] = "changed"
    else:
        actual[field] = 1100 if field in {"created_at", "seed"} else "wrong"
    with pytest.raises(ValueError):
        runtime.assert_owned_job(actual, accepted)


def test_safe_projection_omits_service_metadata_and_grader_text():
    actual = job(kind="reinforcement")
    sentinel = "SENTINEL_PRIVATE_SERVICE_DATA"
    actual["metadata"] = {"token": sentinel}
    actual["error"] = {"message": sentinel}
    actual["method"]["reinforcement"]["grader"].update(name=sentinel, source=sentinel)
    assert sentinel not in json.dumps(runtime.job_view(actual))
    actual["method"]["reinforcement"]["hyperparameters"]["unexpected"] = sentinel
    with pytest.raises(ValueError) as caught:
        runtime.job_view(actual)
    assert sentinel not in str(caught.value)


@pytest.fixture(params=[None, probe.Q115_TIMEOUT_POLICY])
def grader_evidence(work, monkeypatch, request):
    monkeypatch.setattr(probe, "ROOT", work.root)
    monkeypatch.setattr(probe, "SOURCES", ())
    cases = [{"id": f"native-{i}", "item": {"reference_coding": {"fixture": i}},
              "model_sample": "{}", "expected_reward": float(i % 2)} for i in range(14)]
    monkeypatch.setattr(probe.grader_probe, "samples", lambda: (deepcopy(cases), {}))
    monkeypatch.setattr(probe.Settings, "load", lambda path: settings("primary"))
    folder = work.root / "outputs/grader-proof"
    reg = probe.prepare(folder, execute=True, approve_billable=True, timeout_policy=request.param)
    start, finish = work.now, work.now + timedelta(seconds=31)
    deadline = start + timedelta(seconds=probe.registered_limits(reg)[1])
    r0.freeze(folder / "capture-claim.json", {"registration_sha256": reg["registration_sha256"], "pid": 123,
        "started_at": start.isoformat(), "deadline": deadline.isoformat()})
    checks = []
    for index, operation in enumerate([{"id": "validate"}] + cases):
        key = "primary-" + operation["id"]
        r0.freeze(folder / (key + ".intent.json"), {"at": (start + timedelta(seconds=index * 2)).isoformat(),
            "registration_sha256": reg["registration_sha256"], "operation_sha256": r0.canonical_hash(operation),
            "resource": reg["resource"]})
        response = {"grader": reg["grader"]} if index == 0 else {"reward": operation["expected_reward"], "metadata": {"errors": {}}}
        row = {"id": key, "passed": True, "response": response,
               "finished_at": (start + timedelta(seconds=index * 2 + 1)).isoformat()}
        r0.freeze(folder / (key + ".result.json"), row)
        checks.append({key: value for key, value in row.items() if key != "response"})
    summary = {"stage": reg["stage"], "status": "passed", "registration_sha256": reg["registration_sha256"],
        "grader_source_sha256": reg["grader_source_sha256"], "resource": reg["resource"],
        "started_at": start.isoformat(), "deadline": deadline.isoformat(), "finished_at": finish.isoformat(),
        "expected_requests": 15, "attempted_requests": 15, "checks": checks, "stop_error_type": None,
        "training_authorized": False, "model_inference_calls": 0, "resource_mutations": 0}
    r0.freeze(folder / "summary.json", summary)
    return SimpleNamespace(folder=folder, reg=reg, summary=summary)


def test_primary_native_grader_proof_reproduces_all_fifteen_operations(work, grader_evidence):
    proof = runtime.verify_primary_grader_proof(grader_evidence.folder, work.resources["primary"])
    assert proof["operations"] == 15 and proof["status"] == "verified_primary_project_grader"
    assert proof["training_authorized"] is False and len(proof["evidence_sha256"]) == 33


@pytest.mark.parametrize("defect", ["missing", "reward", "errors", "wrong-intent", "wrong-resource", "future-summary", "early-result", "account-route", "secondary", "missing-check"])
def test_grader_proof_refuses_missing_tampered_wrong_route_and_wrong_resource(work, grader_evidence, defect):
    folder, resource = grader_evidence.folder, deepcopy(work.resources["primary"])
    path = folder / "primary-native-0.result.json"
    result = probe._read(path)
    if defect == "missing":
        path.unlink()
    elif defect == "reward":
        result["response"]["reward"] = 1.0
        path.write_text(json.dumps(result), encoding="utf-8")
    elif defect == "errors":
        result["response"]["metadata"]["errors"] = {"runtime": "bad"}
        path.write_text(json.dumps(result), encoding="utf-8")
    elif defect in {"wrong-intent", "wrong-resource"}:
        path = folder / "primary-native-0.intent.json"
        value = probe._read(path)
        if defect == "wrong-intent":
            value["operation_sha256"] = "a" * 64
        else:
            value["resource"] = work.resources["secondary"]
        path.write_text(json.dumps(value), encoding="utf-8")
    elif defect in {"future-summary", "missing-check"}:
        value = deepcopy(grader_evidence.summary)
        if defect == "future-summary":
            value["finished_at"] = (work.now + timedelta(days=1)).isoformat()
        else:
            value["checks"].pop()
        (folder / "summary.json").write_text(json.dumps(value), encoding="utf-8")
    elif defect == "early-result":
        result["finished_at"] = (work.now - timedelta(seconds=1)).isoformat()
        path.write_text(json.dumps(result), encoding="utf-8")
    elif defect == "account-route":
        resource["route"] = "account"
    else:
        resource = work.resources["secondary"]
    with pytest.raises((ValueError, FileNotFoundError)):
        runtime.verify_primary_grader_proof(folder, resource)


def test_rehashed_grader_proof_cannot_open_sealed_or_foreign_input(work, grader_evidence, monkeypatch):
    path = grader_evidence.folder / "registration.json"
    reg = probe._read(path)
    forbidden = "data/packs/b-code/sealed-v3/items.jsonl"
    reg["inputs_sha256"] = {forbidden: "a" * 64}
    reseal(reg, "registration_sha256")
    path.write_text(json.dumps(reg), encoding="utf-8")
    original = r0.sha
    def guarded(value):
        assert forbidden not in Path(value).as_posix(), "Verifier opened a sealed input"
        return original(value)
    monkeypatch.setattr(r0, "sha", guarded)
    with pytest.raises(ValueError, match="samples changed"):
        runtime.verify_primary_grader_proof(grader_evidence.folder, work.resources["primary"])
