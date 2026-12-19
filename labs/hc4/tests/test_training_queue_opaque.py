"""Queue projection tests with synthetic inputs and the installed OpenAI SDK.

Every HTTP request uses MockTransport. These tests need no saved service pages,
private captures, credentials or live resources.
"""
from contextlib import contextmanager
from copy import deepcopy
from datetime import timedelta
import json

import pytest

from labs.hc4 import r0, training_transport as runtime
from labs.hc4.tests.test_training_transport import Page, admit, job, owned, request, settings, work


def opaque_method(kind):
    if kind == "other":
        return {"type": "other"}
    return {"type": "rl_environment", "rl_environment": {
        "harness": {"private_fixture": "not-exported"},
        "model": {"fixture": "model-settings"},
        "name": "fixture-name", "rollout": {"fixture": True},
        "schema_version": "fixture-schema", "train": {"fixture": 1}, "version": "fixture-version"}}


def opaque_job(kind, *, status="running", job_id="ftjob-fixture"):
    value = job(status=status, job_id=job_id)
    value["method"] = opaque_method(kind)
    return value


@pytest.mark.parametrize("kind", ["other", "rl_environment"])
def test_exact_method_digest_is_opaque_and_projection_is_idempotent(kind):
    value = opaque_job(kind)
    first = runtime.job_view(value)
    assert first["method"] == {"type": kind, "opaque_method_sha256": runtime.r0.canonical_hash(value["method"])}
    assert runtime.job_view(first) == first
    assert runtime.job_view(runtime.job_view(first)) == first
    assert "not-exported" not in json.dumps(first)
    assert "rl_environment" not in first["method"]
    for key in ("id", "status", "created_at", "model", "training_file", "validation_file", "suffix",
                "finished_at", "seed", "estimated_finish", "trainingType"):
        assert first[key] == value[key]
    assert value["method"] == opaque_method(kind)


@pytest.mark.parametrize("key", ["harness", "model", "name", "rollout", "schema_version", "train", "version"])
def test_digest_changes_for_each_opaque_method_component(key):
    before = opaque_job("rl_environment")
    after = deepcopy(before)
    current = after["method"]["rl_environment"][key]
    if isinstance(current, dict):
        current["changed_fixture"] = 2
    else:
        after["method"]["rl_environment"][key] = current + "-changed"
    first, second = runtime.job_view(before), runtime.job_view(after)
    assert first["method"]["opaque_method_sha256"] != second["method"]["opaque_method_sha256"]
    assert {k: v for k, v in first.items() if k != "method"} == {k: v for k, v in second.items() if k != "method"}


def test_digest_is_type_sensitive_and_ignores_only_json_key_order():
    value = opaque_job("rl_environment")
    reordered = deepcopy(value)
    reordered["method"] = dict(reversed(list(value["method"].items())))
    reordered["method"]["rl_environment"] = dict(reversed(list(value["method"]["rl_environment"].items())))
    assert runtime.job_view(reordered) == runtime.job_view(value)
    changed = deepcopy(value)
    changed["method"]["rl_environment"]["train"]["fixture"] = 1.0
    assert runtime.job_view(changed)["method"] != runtime.job_view(value)["method"]


@pytest.mark.parametrize("method", [
    {"type": "future_method"},
    {"type": "future_method", "opaque_method_sha256": "a" * 64},
    {"type": "rl-environment"},
    {"type": "other", "other": {}},
    {"type": "other", "supervised": None},
    {"type": "other", "opaque_method_sha256": "a" * 64},
    {"type": "other", "opaque_method_sha256": ""},
    {"type": "rl_environment"},
    {"type": "rl_environment", "rl_environment": None},
    {"type": "rl_environment", "opaque_method_sha256": "invalid"},
    {"type": "rl_environment", "opaque_method_sha256": 123},
])
def test_only_observed_methods_and_unambiguous_projection_shapes_are_supported(method):
    value = opaque_job("other")
    value["method"] = method
    with pytest.raises((ValueError, TypeError)):
        runtime.job_view(value)


@pytest.mark.parametrize("change", [
    lambda method: method.update(supervised=None),
    lambda method: method.update(opaque_method_sha256="a" * 64),
    lambda method: method["rl_environment"].update(new_field={}),
    lambda method: method["rl_environment"].pop("rollout"),
    lambda method: method["rl_environment"].update(train=[]),
    lambda method: method["rl_environment"].update(schema_version=1),
    lambda method: method["rl_environment"]["train"].update(nonfinite=float("nan")),
    lambda method: method["rl_environment"]["train"].update(nonjson=object()),
])
def test_unknown_rl_environment_schema_does_not_become_a_permissive_escape(change):
    value = opaque_job("rl_environment")
    change(value["method"])
    with pytest.raises((ValueError, TypeError)):
        runtime.job_view(value)


@pytest.mark.parametrize("kind", ["other", "rl_environment"])
@pytest.mark.parametrize("status", sorted(runtime.ACTIVE))
def test_every_recognized_active_status_blocks_selected_and_unowned_peer_admission(work, kind, status):
    value = opaque_job(kind, status=status)
    snapshot = work.snapshot(primary=Page([value]))
    assert runtime.verify_queue_snapshot(snapshot, work.resources, now=work.now, max_age_seconds=60) == snapshot
    assert snapshot["queues"]["primary"]["jobs"][0]["status"] == status
    with pytest.raises(ValueError, match="Selected training resource has active work"):
        admit(work, 5, snapshot)
    with pytest.raises(ValueError, match="Other resource has unowned"):
        admit(work, 1, snapshot)


@pytest.mark.parametrize("kind", ["other", "rl_environment"])
@pytest.mark.parametrize("status", sorted(runtime.TERMINAL))
def test_terminal_opaque_jobs_are_retained_but_do_not_block_an_empty_resource(work, kind, status):
    value = opaque_job(kind, status=status)
    snapshot = work.snapshot(primary=Page([value]))
    assert len(snapshot["queues"]["primary"]["jobs"]) == 1
    assert snapshot["queues"]["primary"]["jobs"][0]["status"] == status
    assert admit(work, 5, snapshot)["queue_admissible"] is True


@pytest.mark.parametrize("kind", ["other", "rl_environment"])
@pytest.mark.parametrize("owned_kind", ["supervised", "reinforcement"])
def test_opaque_jobs_never_satisfy_owned_sft_or_rft_identity(kind, owned_kind):
    legitimate = job(kind=owned_kind)
    accepted = runtime.accepted_job_identity(legitimate)
    value = deepcopy(legitimate)
    value["method"] = opaque_method(kind)
    for observed in (value, runtime.job_view(value)):
        with pytest.raises(ValueError, match="Incomplete accepted HC4 method"):
            runtime.accepted_job_identity(observed)
        with pytest.raises(ValueError, match="Training method differs|Job training method differs"):
            runtime.verify_job_identity(observed, request(owned_kind), job_id=observed["id"])
        with pytest.raises(ValueError, match="Incomplete accepted HC4 method"):
            runtime.assert_owned_job(observed, accepted)


@pytest.mark.parametrize("kind", ["other", "rl_environment"])
def test_matching_suffix_id_and_claimed_peer_contract_do_not_override_foreign_method(work, kind):
    legitimate = job()
    contract = owned(work, legitimate, 5)
    value = deepcopy(legitimate)
    value["method"] = opaque_method(kind)
    snapshot = work.snapshot(primary=Page([value]))
    with pytest.raises(ValueError, match="Job training method differs"):
        admit(work, 1, snapshot, owned_jobs={"primary": contract})


@pytest.mark.parametrize("kind", ["other", "rl_environment"])
def test_unknown_status_and_changed_identity_are_still_refused(work, kind):
    value = opaque_job(kind, status="future_status")
    with pytest.raises(ValueError, match="Unknown training job status"):
        runtime.job_view(value)
    value = opaque_job(kind)
    value["created_at"] = True
    with pytest.raises(ValueError, match="creation time"):
        runtime.job_view(value)


@contextmanager
def installed_sdk_queues(work, pages):
    """Actual installed SDK parsing/pagination; every HTTP call is mocked."""
    import httpx
    from openai import OpenAI
    calls, clients, transports = [], [], {}
    try:
        for alias in ("primary", "secondary"):
            configured = settings(alias)
            base = runtime.probe.project_url(configured)
            def handler(request, alias=alias, base=base):
                assert request.method == "GET"
                assert str(request.url).split("?", 1)[0] == base + "fine_tuning/jobs"
                params = dict(request.url.params)
                assert params.get("limit") == "100" and set(params).issubset({"limit", "after"})
                calls.append((alias, params))
                if "after" not in params:
                    index = 0
                else:
                    matches = [number + 1 for number, page in enumerate(pages[alias][:-1])
                               if page["data"] and page["data"][-1]["id"] == params["after"]]
                    assert len(matches) == 1
                    index = matches[0]
                return httpx.Response(200, json=pages[alias][index])
            client = OpenAI(api_key="fixture-sdk-token", base_url=base, max_retries=0,
                            http_client=httpx.Client(transport=httpx.MockTransport(handler), trust_env=False))
            clients.append(client)
            transports[alias] = runtime.make_transport(alias, coordination_root=work.root,
                admission_deadline=work.now + timedelta(minutes=20), settings=configured,
                client=client, now=lambda: work.now)
        yield transports, calls
    finally:
        for client in clients:
            client.close()


def test_installed_sdk_paginated_capture_preserves_raw_opaque_digests_and_existing_defaults(work, monkeypatch):
    other = opaque_job("other", status="succeeded", job_id="ftjob-sdk-other")
    environment = opaque_job("rl_environment", status="running", job_id="ftjob-sdk-environment")
    supervised = job(status="succeeded", job_id="ftjob-sdk-supervised")
    supervised["method"]["supervised"]["hyperparameters"].pop("learning_rate_multiplier")
    reinforcement = job(status="succeeded", kind="reinforcement", job_id="ftjob-sdk-reinforcement")
    # These omitted fields become explicit defaults in the existing SDK dump.
    for field in ("learning_rate_multiplier", "reasoning_effort", "eval_interval"):
        assert field not in reinforcement["method"]["reinforcement"]["hyperparameters"]
    pages = {"primary": [
        {"object": "list", "data": [other, supervised], "has_more": True},
        {"object": "list", "data": [environment, reinforcement], "has_more": False}],
        "secondary": [{"object": "list", "data": [], "has_more": False}]}
    expected_known, raw_opaque, seen = {}, {row["id"]: row["method"] for row in (other, environment)}, []
    original_page = runtime._page
    def record_actual_sdk_page(page):
        assert not isinstance(page, dict) and type(page).__module__.startswith("openai.")
        default_rows = page.model_dump(mode="json")["data"]
        supplied_rows = page.model_dump(mode="json", exclude_unset=True)["data"]
        for default, supplied in zip(default_rows, supplied_rows, strict=True):
            if default["id"] in raw_opaque:
                assert {"dpo", "reinforcement", "supervised"} <= set(default["method"])
                assert all(default["method"][name] is None for name in ("dpo", "reinforcement", "supervised"))
                assert supplied["method"] == raw_opaque[default["id"]]
            else:
                expected_known[default["id"]] = runtime.job_view(default)
        seen.append(len(default_rows))
        return original_page(page)
    monkeypatch.setattr(runtime, "_page", record_actual_sdk_page)
    with installed_sdk_queues(work, pages) as (transports, calls):
        snapshot = runtime.capture_queues(transports, now=lambda: work.now)
    assert seen == [2, 2, 0]
    assert calls == [("primary", {"limit": "100"}),
                     ("primary", {"limit": "100", "after": supervised["id"]}),
                     ("secondary", {"limit": "100"})]
    rows = {row["id"]: row for row in snapshot["queues"]["primary"]["jobs"]}
    for key, method in raw_opaque.items():
        assert rows[key]["method"] == {"type": method["type"], "opaque_method_sha256": runtime.r0.canonical_hash(method)}
    for key, expected in expected_known.items():
        assert rows[key] == expected
    assert rows[supervised["id"]]["method"]["supervised"]["hyperparameters"]["learning_rate_multiplier"] is None
    for field in ("learning_rate_multiplier", "reasoning_effort", "eval_interval"):
        assert rows[reinforcement["id"]]["method"]["reinforcement"]["hyperparameters"][field] is None
    # Missing an explicit requested SFT value still fails. RFT's supplied
    # recipe remains exactly verifiable despite its unrelated nullable defaults.
    with pytest.raises(ValueError, match="Job explicit hyperparameter differs"):
        runtime.verify_job_identity(rows[supervised["id"]], request(), job_id=supervised["id"])
    verified = runtime.verify_job_identity(rows[reinforcement["id"]], request("reinforcement"),
                                           job_id=reinforcement["id"])
    assert verified["job"] == rows[reinforcement["id"]]
    assert verified["request_sha256"] == runtime.r0.canonical_hash(request("reinforcement"))
    assert runtime.verify_queue_snapshot(snapshot, work.resources, now=work.now, max_age_seconds=60) == snapshot
    with pytest.raises(ValueError, match="Selected training resource has active work"):
        admit(work, 5, snapshot)
    with pytest.raises(ValueError, match="Other resource has unowned"):
        admit(work, 1, snapshot)


@pytest.mark.parametrize("defect", ["other-explicit-null", "environment-explicit-null", "environment-extra-body", "environment-extra-union"])
def test_installed_sdk_does_not_erase_explicit_unexpected_opaque_fields(work, defect):
    kind = "other" if defect.startswith("other") else "rl_environment"
    value = opaque_job(kind, status="succeeded")
    if defect.endswith("explicit-null"):
        value["method"]["supervised"] = None
    elif defect.endswith("extra-body"):
        value["method"]["rl_environment"]["new_unobserved_field"] = {}
    else:
        value["method"]["new_unobserved_union_field"] = None
    pages = {"primary": [{"object": "list", "data": [value], "has_more": False}],
             "secondary": [{"object": "list", "data": [], "has_more": False}]}
    with installed_sdk_queues(work, pages) as (transports, calls):
        with pytest.raises(ValueError, match="Complete queue capture failed"):
            runtime.capture_queues(transports, now=lambda: work.now)
    assert calls == [("primary", {"limit": "100"})]


@pytest.mark.parametrize("defect", ["row-count", "row-order", "method-type"])
def test_supplied_field_recovery_requires_matching_sdk_rows_and_opaque_types(defect):
    rows = [opaque_job("other", job_id="ftjob-one"), opaque_job("rl_environment", job_id="ftjob-two")]
    exact = {"data": deepcopy(rows), "has_more": False}
    defaults = deepcopy(exact)
    for row in defaults["data"]:
        row["method"].update(supervised=None, reinforcement=None, dpo=None)
    if defect == "row-count":
        exact["data"].pop()
    elif defect == "row-order":
        exact["data"].reverse()
    else:
        exact["data"][0]["method"] = {"type": "supervised"}
    class FaultySdkPage:
        def model_dump(self, *, mode, exclude_unset=False):
            assert mode == "json"
            return deepcopy(exact if exclude_unset else defaults)
    with pytest.raises(ValueError, match="SDK supplied-field"):
        runtime._page(FaultySdkPage())
