"""Independent packet-relationship checks for the prospective HC-4 grader."""

from copy import deepcopy
from datetime import UTC, datetime, timedelta
import json
from types import SimpleNamespace

import pytest

from labs.hc4 import r0


def template_body():
    return {"version": "5", "lora": {"enabled": True},
            "acceleratorMaps": [{"acceleratorType": "H100_80GB", "numberOfAcceleratorsPerModelInstance": 2}],
            "environmentVariables": {"AZ_VLLM_ENABLE_LORA": "true"}}


def template_observation(checked_at="2029-01-01T00:00:00+00:00"):
    def get(url):
        if "/discovery?" in url:
            return 200, {"primaryRegion": "eastus2", "subscriptionId": "00000000-0000-0000-0000-000000000000",
                         "resourceGroup": "fixture"}
        return 200, template_body()
    value = r0.template_identity.resolve_label(get, location="eastus2", template_uri=r0.TEMPLATE,
        expected_version=r0.EXPECTED_TEMPLATE_VERSION)
    value["checked_at"] = checked_at
    value["receipt_sha256"] = r0.canonical_hash({k: v for k, v in value.items() if k != "receipt_sha256"})
    return value


def bind_template(out, reg):
    value = template_observation()
    r0.freeze(out / "template-observation.json", value)
    reg["template_identity"] = {"template_uri": r0.TEMPLATE, "expected_version": r0.EXPECTED_TEMPLATE_VERSION,
        "observation_file": "template-observation.json", "observation_sha256": r0.sha(out / "template-observation.json"),
        "properties_sha256": value["properties_sha256"], "server_enforced_pin": False,
        "limitation": r0.template_identity.LIMITATION}
    return value


def bind_create(out, reg):
    body = {"properties": {"model": r0.BASE, "deploymentTemplate": r0.TEMPLATE, "versionUpgradeOption": "NoAutoUpgrade"}}
    r0.freeze(out / "target-create-request.json", body)
    reg["create_request"] = {"file": "target-create-request.json",
        "file_sha256": r0.sha(out / "target-create-request.json"), "body_sha256": r0.canonical_hash(body)}
    return SimpleNamespace(target="fixture-target", target_body=lambda: deepcopy(body))


def extraction_record():
    value_schema = {
        "type": "object",
        "properties": {"value": {"type": "string"}, "source_document": {"type": "integer"}},
        "required": ["value", "source_document"],
        "additionalProperties": False,
    }
    schema = {
        "type": "object",
        "properties": {
            "transactions": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {"reference": {"type": "string"}, "amount": value_schema},
                    "required": ["reference", "amount"],
                    "additionalProperties": False,
                },
            }
        },
        "required": ["transactions"],
        "additionalProperties": False,
    }
    gold = {"transactions": [
        {"reference": "TX-1", "amount": {"value": "10.00", "source_document": 1}},
        {"reference": "TX-2", "amount": {"value": "20.00", "source_document": 2}},
    ]}
    return {"gold": gold, "schema": schema}


def graded(prediction, record):
    return r0.grade(json.dumps(prediction), record, "a-extract")


def test_swapped_amounts_do_not_get_perfect_packet_extraction_credit():
    record = extraction_record()
    prediction = deepcopy(record["gold"])
    first, second = prediction["transactions"]
    first["amount"], second["amount"] = second["amount"], first["amount"]
    result = graded(prediction, record)
    assert result["schema_valid"] is True
    # The old leaf-only score misses this relation defect; keep it supplementary.
    assert result["details"]["field_f1"] == 1
    assert result["details"]["record_exact"] == 0
    assert result["details"]["rows_f1"]["transactions"] == 0
    assert result["score"] == 0


def test_complete_transaction_row_reordering_keeps_full_credit():
    record = extraction_record()
    prediction = {"transactions": list(reversed(deepcopy(record["gold"]["transactions"])))}
    result = graded(prediction, record)
    assert result["schema_valid"] is True
    assert result["score"] == 1


def test_wrong_field_invalidates_only_its_complete_transaction_row():
    record = extraction_record()
    prediction = deepcopy(record["gold"])
    prediction["transactions"][0]["amount"]["value"] = "99.00"
    result = graded(prediction, record)
    assert result["schema_valid"] is True
    assert result["score"] == pytest.approx(.5)


def test_empty_list_must_be_explicit_to_receive_credit():
    record = extraction_record()
    record["gold"] = {"transactions": []}
    assert graded({"transactions": []}, record)["score"] == 1
    assert graded({}, record)["score"] == 0


def test_repeating_one_transaction_cannot_replace_a_missing_distinct_row():
    record = extraction_record()
    prediction = {"transactions": [deepcopy(record["gold"]["transactions"][0])] * 2}
    result = graded(prediction, record)
    assert result["schema_valid"] is True
    assert result["score"] == pytest.approx(.5)


def test_profile_covers_every_family_and_ignores_input_order_and_answers():
    records = [
        {"case_id": f"{family}-{number:03d}", "subtask": family}
        for family, count in (("short", 3), ("long", 8), ("rare", 2))
        for number in range(count)
    ]
    groups = r0.profile_groups(records)
    assert set(groups) == {"short", "long", "rare"}
    assert {name: len(rows) for name, rows in groups.items()} == {"short": 3, "long": 5, "rare": 2}
    selected = {name: [row["case_id"] for row in rows] for name, rows in groups.items()}
    changed = [dict(row, output="irrelevant answer") for row in reversed(records)]
    assert selected == {
        name: [row["case_id"] for row in rows]
        for name, rows in r0.profile_groups(changed).items()
    }
    for name, rows in groups.items():
        assert all(row["subtask"] == name for row in rows)
        assert len({row["case_id"] for row in rows}) == len(rows)


def test_forecast_uses_request_occupancy_instead_of_partial_sample_waves():
    # Five 10-second model calls need two waves on four workers. Extrapolating
    # the 20-second sample wall time would wrongly forecast 400 rather than 250.
    profile = r0.forecast_profile([{"latency_seconds": 10}] * 5, [14] * 5, workers=4, pending=100)
    assert profile["sample_count"] == 5
    assert profile["pending_observations"] == 100
    assert profile["observed_model_seconds"] == 50
    assert profile["observed_overhead_seconds"] == 20
    assert profile["model_forecast_seconds"] == 250
    assert profile["overhead_forecast_seconds"] == 100
    assert profile["forecast_seconds"] == 350
    assert profile["forecast_seconds"] * r0.FORECAST_MARGIN == 437.5


def test_forecast_weights_unequal_captures_by_their_measured_work():
    profile = r0.forecast_profile([{"latency_seconds": value} for value in (2, 4, 8)],
                                  [3, 5, 10], workers=4, pending=12)
    assert profile["model_forecast_seconds"] == 14
    assert profile["overhead_forecast_seconds"] == 4
    assert profile["forecast_seconds"] == 18


def test_fully_profiled_family_has_no_remaining_forecast():
    profile = r0.forecast_profile([{"latency_seconds": 10}], [14], workers=4, pending=0)
    assert profile["forecast_seconds"] == 0


@pytest.mark.parametrize("invalid", [None, float("nan"), float("inf"), -1, "10", True])
@pytest.mark.parametrize("field", ["model", "capture"])
def test_forecast_rejects_unmeasured_or_invalid_timings(invalid, field):
    with pytest.raises(ValueError, match="finite, nonnegative"):
        r0.forecast_profile([{"latency_seconds": invalid if field == "model" else 10}],
                            [invalid if field == "capture" else 14], workers=4, pending=100)


@pytest.mark.parametrize("remaining, fits", [(437.49, False), (437.5, True)])
def test_capture_enforces_forecast_margin_and_always_cleans_up(tmp_path, monkeypatch, remaining, fits):
    import azure.identity
    from fsi_ft import clients, content_safety
    from fsi_ft.config import Settings
    from labs.lab05 import hc2_dry_run

    out = tmp_path / "outputs/run"
    out.mkdir(parents=True)
    (out / "registration.json").write_text("{}", encoding="utf-8")
    reg = {"workers": 4, "timeout_seconds": 120, "packs": {"banking77": {"repeats": 1}}}
    frozen = bind_template(out, reg)
    plan = bind_create(out, reg)
    records = [{"case_id": str(number), "subtask": "fixture"} for number in range(105)]
    events, calls, summaries = [], [], []
    now = datetime(2030, 1, 1, tzinfo=UTC)

    class FixedDatetime(datetime):
        @classmethod
        def now(cls, tz=None):
            return now

    class InlinePool:
        def __init__(self, max_workers):
            assert max_workers == 4

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def map(self, function, items):
            return map(function, items)

    def ready():
        events.append("ready")
        return {"properties": {"deploymentTemplate": r0.TEMPLATE}}

    def observer(*args, **kwargs):
        assert kwargs["expected_sha256"] == frozen["properties_sha256"]
        stage = "postflight" if "create" in events else "preflight"
        events.append(stage)
        kwargs["on_registry_response"]({"status": 200, "body": template_body()})
        return template_observation("2030-01-01T00:00:0" + ("2" if stage == "postflight" else "1") + "+00:00")

    serving = SimpleNamespace(
        receipt={"delete_by": (now + timedelta(minutes=20, seconds=remaining)).isoformat()},
        create_target=lambda: events.append("create"), wait_target=ready,
        check_deadline=lambda: None)
    client = SimpleNamespace(close=lambda: events.append("close"))

    def capture_one(record, pack, repeat, *args, **kwargs):
        calls.append((record["case_id"], repeat))
        return {"latency_seconds": 10}

    def teardown(current):
        assert current is serving
        events.append("cleanup")
        return True

    # Replay a four-worker sample schedule without sleeps: four captures occupy
    # [0, 14], and the fifth occupies [14, 28]. The wall time remains evidence,
    # but must not inflate the forecast by the sample's partially filled wave.
    ticks = iter([0, 0, 14, 0, 14, 0, 14, 0, 14, 14, 28, 28])
    monkeypatch.setattr(r0, "time", SimpleNamespace(perf_counter=lambda: next(ticks)))
    monkeypatch.setattr(r0, "datetime", FixedDatetime)
    monkeypatch.setattr(r0, "ThreadPoolExecutor", InlinePool)
    monkeypatch.setattr(r0, "PACKS", ("banking77",))
    monkeypatch.setattr(r0, "verify", lambda *a, **k: reg)
    monkeypatch.setattr(r0, "enabled", lambda *a, **k: True)
    monkeypatch.setattr(r0, "load_records", lambda *a, **k: records)
    monkeypatch.setattr(r0, "capture_one", capture_one)
    monkeypatch.setattr(r0, "record_baseline", lambda out, pack, rows, *a, **k: summaries.append(len(rows)))
    monkeypatch.setattr(r0, "observe_template", observer)
    monkeypatch.setattr(Settings, "load", lambda *a, **k: SimpleNamespace(openai_endpoint="https://example.invalid"))
    monkeypatch.setattr(r0.managed, "_credential", lambda *a, **k: object())
    monkeypatch.setattr(r0.managed.ServingPlan, "load", lambda *a, **k: plan)
    monkeypatch.setattr(r0.managed, "make_backend", lambda *a, **k: object())
    monkeypatch.setattr(r0.managed, "ManagedServing", lambda *a, **k: serving)
    monkeypatch.setattr(r0.managed, "write_serving_md", lambda *a, **k: events.append("receipt"))
    monkeypatch.setattr(clients, "make_client", lambda *a, **k: client)
    monkeypatch.setattr(clients, "chat", lambda *a, **k: pytest.fail("No cloud calls in timing test"))
    monkeypatch.setattr(content_safety, "ContentSafety", lambda *a, **k: object())
    monkeypatch.setattr(azure.identity, "get_bearer_token_provider", lambda *a, **k: object())
    monkeypatch.setattr(hc2_dry_run, "teardown", teardown)

    if fits:
        r0.capture(out, root=tmp_path, execute=True, approve_billable=True)
    else:
        with pytest.raises(RuntimeError, match="throughput does not fit fixed lifetime"):
            r0.capture(out, root=tmp_path, execute=True, approve_billable=True)
    throughput = json.loads((out / "throughput-plan.json").read_text())
    family = throughput["profiles"]["banking77"]["families"]["fixture"]
    assert family["elapsed_seconds"] == 28
    assert family["model_forecast_seconds"] == 250
    assert family["overhead_forecast_seconds"] == 100
    assert throughput["forecast_seconds"] == 350
    assert throughput["forecast_with_margin_seconds"] == 437.5
    assert throughput["remaining_seconds"] == remaining
    assert throughput["fits_with_25_percent_margin"] is fits
    assert len(calls) == (110 if fits else 5)
    assert summaries == ([105] if fits else [])
    assert events == ["preflight", "create", "ready", "postflight", "close", "cleanup", "receipt"]
    identity = json.loads((out / "template-postflight-comparison.json").read_text())
    assert identity["target_applied_version"] == "unreported"
    assert identity["server_enforced_pin"] is False
    assert json.loads((out / "target-ready-raw.json").read_text()) == {"properties": {"deploymentTemplate": r0.TEMPLATE}}
    assert json.loads((out / "template-postflight-raw.json").read_text())["body"] == template_body()
    links = json.loads((out / "template-postflight-evidence.json").read_text())
    assert links["raw_registry_sha256"] == r0.sha(out / "template-postflight-raw.json")


@pytest.mark.parametrize("prior", ["claim", "lifecycle", "intent"])
def test_existing_capture_state_is_refused_before_cloud_configuration(tmp_path, monkeypatch, prior):
    from fsi_ft.config import Settings

    out = tmp_path / "outputs/run"
    out.mkdir(parents=True)
    (out / "registration.json").write_text("{}", encoding="utf-8")
    monkeypatch.setattr(r0, "verify", lambda *a, **k: {})
    monkeypatch.setattr(Settings, "load", lambda *a, **k: pytest.fail("Existing operation must not load cloud configuration"))
    monkeypatch.setattr(r0.managed, "make_backend", lambda *a, **k: pytest.fail("Existing operation must not create a cloud backend"))
    if prior == "claim":
        (out / "capture-claim.json").write_text("{}", encoding="utf-8")
        expected_error = FileExistsError
    elif prior == "lifecycle":
        (out / "lifecycle.json").write_text("{}", encoding="utf-8")
        expected_error = ValueError
    else:
        folder = out / "banking77/captures"
        folder.mkdir(parents=True)
        (folder / "case-1.intent.json").write_text("{}", encoding="utf-8")
        expected_error = ValueError
    with pytest.raises(expected_error):
        r0.capture(out, root=tmp_path, execute=True, approve_billable=True)


@pytest.mark.parametrize("defect", ["preflight_drift", "postflight_drift", "preflight_http", "postflight_http",
                                    "replayed_postflight", "target_version", "target_missing", "missing_raw"])
def test_template_checks_precede_scoring_and_always_clean_up(tmp_path, monkeypatch, defect):
    import azure.identity
    from fsi_ft import clients, content_safety
    from fsi_ft.config import Settings
    from labs.lab05 import hc2_dry_run

    out = tmp_path / "outputs/run"
    out.mkdir(parents=True)
    (out / "registration.json").write_text("{}", encoding="utf-8")
    reg = {"workers": 4, "timeout_seconds": 120, "packs": {"banking77": {"repeats": 1}}}
    frozen = bind_template(out, reg)
    plan = bind_create(out, reg)
    events, calls = [], []
    target_template = r0.TEMPLATE
    if defect == "target_version":
        target_template = r0.TEMPLATE.replace("/labels/latest", "/versions/6")
    elif defect == "target_missing":
        target_template = None

    def ready():
        events.append("ready")
        return {"properties": {"deploymentTemplate": target_template}, "id": "raw-target-identity"}

    serving = SimpleNamespace(receipt={}, create_target=lambda: events.append("create"), wait_target=ready)
    before = template_observation("2030-01-01T00:00:01+00:00")
    after = template_observation("2030-01-01T00:00:02+00:00")

    def observer(*args, **kwargs):
        stage = "postflight" if "create" in events else "preflight"
        events.append(stage)
        current = deepcopy(before if stage == "preflight" else after)
        if defect == "replayed_postflight" and stage == "postflight":
            current = deepcopy(before)
        if defect == stage + "_http":
            kwargs["on_registry_response"]({"status": 400, "body": {"error": "raw-service-error"}})
            raise r0.template_identity.TemplateIdentityError("label_unavailable", {"label_status": 400})
        if defect != "missing_raw":
            kwargs["on_registry_response"]({"status": 200, "body": template_body()})
        if defect == stage + "_drift":
            current["properties_sha256"] = "d" * 64
            current["receipt_sha256"] = r0.canonical_hash({k: v for k, v in current.items() if k != "receipt_sha256"})
        return current

    def no_model(*args, **kwargs):
        calls.append(True)
        pytest.fail("Template mismatch must precede every model call")

    monkeypatch.setattr(r0, "verify", lambda *a, **k: reg)
    monkeypatch.setattr(r0, "PACKS", ("banking77",))
    monkeypatch.setattr(r0, "load_records", lambda *a, **k: [{"case_id": "one", "subtask": "fixture"}])
    monkeypatch.setattr(r0, "capture_one", no_model)
    monkeypatch.setattr(Settings, "load", lambda *a, **k: SimpleNamespace(openai_endpoint="https://example.invalid"))
    monkeypatch.setattr(r0.managed, "_credential", lambda *a, **k: object())
    monkeypatch.setattr(r0.managed.ServingPlan, "load", lambda *a, **k: plan)
    monkeypatch.setattr(r0.managed, "make_backend", lambda *a, **k: object())
    monkeypatch.setattr(r0.managed, "ManagedServing", lambda *a, **k: serving)
    monkeypatch.setattr(r0.managed, "write_serving_md", lambda *a, **k: events.append("receipt"))
    monkeypatch.setattr(clients, "make_client", lambda *a, **k: SimpleNamespace(close=lambda: events.append("close")))
    monkeypatch.setattr(content_safety, "ContentSafety", lambda *a, **k: object())
    monkeypatch.setattr(azure.identity, "get_bearer_token_provider", lambda *a, **k: object())
    monkeypatch.setattr(hc2_dry_run, "teardown", lambda *a: events.append("cleanup") or True)
    with pytest.raises((RuntimeError, r0.template_identity.TemplateIdentityError)):
        r0.capture(out, root=tmp_path, execute=True, approve_billable=True, template_observer=observer)
    assert calls == []
    preflight_failure = defect in {"preflight_drift", "preflight_http", "missing_raw"}
    assert events == (["preflight", "close", "cleanup", "receipt"] if preflight_failure
                      else ["preflight", "create", "ready", "postflight", "close", "cleanup", "receipt"])
    assert (out / "capture-claim.json").exists()
    assert not (out / "throughput-plan.json").exists()
    if not preflight_failure:
        assert json.loads((out / "target-ready-raw.json").read_text())["id"] == "raw-target-identity"
    if defect in {"preflight_drift", "postflight_drift", "preflight_http", "postflight_http", "missing_raw"}:
        phase = "postflight" if defect.startswith("postflight") else "preflight"
        receipt = json.loads((out / f"template-{phase}.json").read_text())
        assert receipt["status"] == "unverified"
    else:
        receipt = json.loads((out / "template-postflight-comparison.json").read_text())
        assert receipt["status"] == "unverified"


def test_live_observer_uses_scoped_arm_token_and_retains_only_registry_raw_body(monkeypatch):
    import httpx
    urls, scopes, raw = [], [], []

    def get_token(scope):
        scopes.append(scope)
        return SimpleNamespace(token="fixture-token")

    def get(url, *, headers, timeout, follow_redirects):
        assert headers == {"Authorization": "Bearer fixture-token"}
        assert timeout == 60 and follow_redirects is False
        urls.append(url)
        body = ({"primaryRegion": "eastus2", "subscriptionId": "00000000-0000-0000-0000-000000000000",
                 "resourceGroup": "fixture"} if "/discovery?" in url else template_body())
        return SimpleNamespace(status_code=200, json=lambda: body)

    monkeypatch.setattr(httpx, "get", get)
    receipt = r0.observe_template(SimpleNamespace(location="eastus2"), SimpleNamespace(get_token=get_token),
        expected_sha256=template_observation()["properties_sha256"], on_registry_response=raw.append)
    assert len(urls) == 2 and "/deploymenttemplates/" in urls[1]
    assert scopes == ["https://management.azure.com/.default"]
    assert len(raw) == 1 and raw[0]["body"] == template_body()
    assert "fixture-token" not in json.dumps(raw) + json.dumps(receipt)
