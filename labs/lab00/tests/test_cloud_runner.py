"""Offline regressions for the Lab 0 resumable cloud runner.

Every service boundary is replaced. These checks issue no Azure requests.
"""

from dataclasses import replace
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import socket
import sys
from types import SimpleNamespace

import pytest

import fsi_ft.clients
import fsi_ft.jobs
from fsi_ft.clients import ChatResult
from fsi_ft.config import Settings

ROOT = Path(__file__).resolve().parents[3]
SPEC = importlib.util.spec_from_file_location("lab00_cloud_runner", ROOT / "labs/lab00/run_cloud.py")
RUNNER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(RUNNER)


@pytest.fixture
def live_stub(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    root.mkdir()
    shutil.copytree(ROOT / "data/lab00", root / "data/lab00")
    monkeypatch.chdir(root)
    monkeypatch.setattr(RUNNER, "ROOT", root)
    monkeypatch.setattr(RUNNER, "DATA", root / "data/lab00")
    monkeypatch.setattr(RUNNER, "EVIDENCE", root / "evidence/lab00")
    monkeypatch.setattr(RUNNER, "LOCAL", root / "outputs/lab00")
    monkeypatch.setattr(RUNNER, "enabled", lambda: None)
    current = {"settings": Settings(
        project_endpoint="https://example.services.ai.azure.com/api/projects/example-project",
        openai_endpoint="https://example.openai.azure.com",
        subscription_id="test-subscription", tenant_id="test-tenant",
        resource_group="test-resource-group", account_name="example",
        project_name="example-project", location="eastus2", frontier_deployment="frontier-test")}
    monkeypatch.setattr(Settings, "load", classmethod(lambda cls, *a, **kw: current["settings"]))
    calls = []

    def network_blocked(*args, **kwargs):
        raise AssertionError("Cloud runner tests must not make network connections")
    monkeypatch.setattr(socket.socket, "connect", network_blocked)
    monkeypatch.setattr(socket, "create_connection", network_blocked)

    class FakeClient:
        base_url = "https://example.openai.azure.com/openai/v1/"

        def with_options(self, **kwargs):
            self.base_url = kwargs.get("base_url", self.base_url)
            return self

        def close(self):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            self.close()

    monkeypatch.setattr(fsi_ft.clients, "make_client", lambda *a, **kw: FakeClient())

    def chat(settings, deployment, messages, **kwargs):
        calls.append({"deployment": deployment, "messages": messages, "kwargs": kwargs})
        return ChatResult("card_arrival", 0.5, 10, 2, 12, f"request-{len(calls)}")

    monkeypatch.setattr(fsi_ft.clients, "chat", chat)

    def invoke(*extra):
        monkeypatch.setattr(sys, "argv", ["run_cloud.py", "evaluate", "--name", "fsi-lab00-base-test",
                                          "--model", "gpt-oss-20b", "--version", "11", "--limit", "2", *extra])
        return RUNNER.main()

    return {"root": root, "calls": calls, "current": current, "invoke": invoke, "monkeypatch": monkeypatch,
            "client": FakeClient()}


def test_completed_responses_are_reused_after_restart(live_stub):
    assert live_stub["invoke"]() == 0
    assert len(live_stub["calls"]) == 2
    assert live_stub["invoke"]() == 0
    assert len(live_stub["calls"]) == 2


def test_cache_is_bound_to_service_scope(live_stub):
    assert live_stub["invoke"]() == 0
    live_stub["current"]["settings"] = replace(live_stub["current"]["settings"],
        openai_endpoint="https://second.openai.azure.com")
    assert live_stub["invoke"]() == 0
    assert len(live_stub["calls"]) == 4


def test_cache_is_bound_to_mai_route(live_stub):
    assert live_stub["invoke"]() == 0
    assert live_stub["invoke"]("--mai") == 0
    assert len(live_stub["calls"]) == 4


def test_cache_is_bound_to_tenant(live_stub):
    assert live_stub["invoke"]() == 0
    live_stub["current"]["settings"] = replace(live_stub["current"]["settings"], tenant_id="second-tenant")
    assert live_stub["invoke"]() == 0
    assert len(live_stub["calls"]) == 4


def test_service_failure_is_not_a_scored_partial_run(live_stub):
    def fail(*args, **kwargs):
        raise RuntimeError("Service unavailable")
    live_stub["monkeypatch"].setattr(fsi_ft.clients, "chat", fail)
    assert live_stub["invoke"]() == 1
    assert not (live_stub["root"] / "evidence/lab00/base-smoke.json").exists()
    assert not list((live_stub["root"] / "outputs/lab00/responses").rglob("*.json"))
    assert (live_stub["root"] / "evidence/lab00/base-evaluate-error.json").is_file()


def test_smoke_receipt_points_to_its_actual_file(live_stub):
    assert live_stub["invoke"]() == 0
    receipt = json.loads((live_stub["root"] / "evidence/lab00/base-evaluate.json").read_text(encoding="utf-8"))
    assert receipt["response"]["output"].replace("\\", "/") == "evidence/lab00/base-smoke.json"


def test_changed_frozen_prompt_stops_before_inference(live_stub):
    prompt = live_stub["root"] / "data/lab00/prompt.txt"
    prompt.write_text("Unreviewed replacement prompt", encoding="utf-8")
    assert live_stub["invoke"]() == 1
    assert live_stub["calls"] == []


@pytest.mark.parametrize("limit", ["0", "-1"])
def test_nonpositive_smoke_limit_is_rejected(live_stub, limit):
    try:
        result = live_stub["invoke"]("--limit", limit)
    except SystemExit as error:
        result = error.code
    assert result != 0
    assert live_stub["calls"] == []


def test_base_and_tuned_use_the_same_inference_contract(live_stub):
    assert live_stub["invoke"]() == 0
    assert live_stub["invoke"]("--key", "tuned", "--name", "fsi-lab00-tuned-test",
                               "--model", "ft:gpt-oss-20b:test", "--version", "1", "--base-version", "11") == 0
    base = json.loads((live_stub["root"] / "evidence/lab00/base-smoke.json").read_text(encoding="utf-8"))
    tuned = json.loads((live_stub["root"] / "evidence/lab00/tuned-smoke.json").read_text(encoding="utf-8"))
    for key in ("inference_options", "prompt_sha256", "test_set_sha256", "base_model_id", "base_model_version"):
        assert base[key] == tuned[key], key
    assert len(live_stub["calls"]) == 4
    assert all(call["kwargs"]["max_completion_tokens"] == 2048 for call in live_stub["calls"])
    assert all([message["role"] for message in call["messages"]] == ["system", "user"]
               for call in live_stub["calls"])


def test_tuned_lineage_must_be_explicit(live_stub):
    try:
        result = live_stub["invoke"]("--key", "tuned", "--model", "ft:gpt-oss-20b:test", "--version", "1")
    except SystemExit as error:
        result = error.code
    assert result != 0
    assert live_stub["calls"] == []


def test_optional_dated_prices_reach_telemetry(live_stub):
    target = live_stub["root"] / "evidence/lab00/prices.json"
    target.parent.mkdir(parents=True)
    # Do not overlap the fake account name ("example"): receipts redact it.
    rate = {"input_per_million": 1.0, "output_per_million": 2.0, "hosting_per_hour": 0,
            "source": "https://rates.invalid/test-rate", "as_of": "2026-12-10"}
    target.write_text(json.dumps({"prices": {"base": rate}}), encoding="utf-8")
    assert live_stub["invoke"]() == 0
    run = json.loads((target.parent / "base-smoke.json").read_text(encoding="utf-8"))
    assert run["telemetry"]["cost"]["total_usd"] == pytest.approx(0.000028)
    assert run["telemetry"]["cost"]["rate_card"] == rate


def test_null_prices_stay_unavailable(live_stub):
    target = live_stub["root"] / "evidence/lab00/prices.json"
    target.parent.mkdir(parents=True)
    target.write_text(json.dumps({"prices": {"base": None}}), encoding="utf-8")
    assert live_stub["invoke"]() == 0
    run = json.loads((target.parent / "base-smoke.json").read_text(encoding="utf-8"))
    assert run["telemetry"]["cost"]["status"] == "unavailable"
    assert run["telemetry"]["cost"]["total_usd"] is None


def _write_hosting_rate(live_stub):
    target = live_stub["root"] / "evidence/lab00/prices.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    rate = {"input_per_million": 1.0, "output_per_million": 2.0, "hosting_per_hour": 0.30,
            "source": "https://rates.invalid/tuned", "as_of": "2026-12-10"}
    target.write_text(json.dumps({"prices": {"tuned": rate}}), encoding="utf-8")
    return rate


def _tuned_args():
    return ("--key", "tuned", "--name", "fsi-lab00-tuned-test", "--model", "ft:gpt-oss-20b:test",
            "--version", "1", "--base-version", "11")


@pytest.mark.parametrize("missing", [None, "--hosting-hours", "--amortization-items", "--hosting-basis", "--hosting-note"])
def test_positive_hosting_rate_requires_explicit_allocation_before_inference(live_stub, missing):
    _write_hosting_rate(live_stub)
    options = {"--hosting-hours": "2", "--amortization-items": "300", "--hosting-basis": "planned",
               "--hosting-note": "Planned two-hour workshop allocation"}
    args = [] if missing is None else [part for key, value in options.items() if key != missing for part in (key, value)]
    assert live_stub["invoke"](*_tuned_args(), *args) == 1
    assert live_stub["calls"] == []
    assert not (live_stub["root"] / "evidence/lab00/tuned-smoke.json").exists()


@pytest.mark.parametrize("option,value", [
    ("--hosting-hours", "0"), ("--hosting-hours", "-1"), ("--hosting-hours", "nan"),
    ("--hosting-hours", "inf"), ("--amortization-items", "0"), ("--amortization-items", "-1"),
    ("--hosting-note", " "),
])
def test_invalid_hosting_allocation_stops_before_inference(live_stub, option, value):
    _write_hosting_rate(live_stub)
    options = {"--hosting-hours": "2", "--amortization-items": "300", "--hosting-basis": "planned",
               "--hosting-note": "Planned two-hour workshop allocation"}
    options[option] = value
    args = [part for key, item in options.items() for part in (key, item)]
    assert live_stub["invoke"](*_tuned_args(), *args) == 1
    assert live_stub["calls"] == []


def test_hosting_reconciliation_reuses_responses_and_survives_report_recomputation(live_stub):
    from fsi_ft.evidence import _telemetry

    original_rate = _write_hosting_rate(live_stub)
    assert live_stub["invoke"](*_tuned_args(), "--hosting-hours", "2", "--amortization-items", "1000",
                               "--hosting-basis", "planned", "--hosting-note", "Planned two-hour retention") == 0
    target = live_stub["root"] / "evidence/lab00/tuned-smoke.json"
    planned = json.loads(target.read_text(encoding="utf-8"))
    planned_cost = planned["telemetry"]["cost"]
    assert planned_cost["hosting_usd"] == pytest.approx(0.60)
    assert planned_cost["per_1000_items_usd"] == pytest.approx(0.614)
    assert planned_cost["rate_card"]["hosting_assumptions"]["basis"] == "planned"

    proof = target.parent / "tuned-retention.json"
    proof.write_text('{"observed_hours": 1.5}\n', encoding="utf-8")
    assert live_stub["invoke"](*_tuned_args(), "--hosting-hours", "1.5", "--amortization-items", "300",
                               "--hosting-basis", "measured", "--hosting-note", "Receipt: tuned-retention.json",
                               "--hosting-receipt", "evidence/lab00/tuned-retention.json") == 0
    measured = json.loads(target.read_text(encoding="utf-8"))
    assert len(live_stub["calls"]) == 2
    assert measured["rows"] == planned["rows"]
    recomputed = _telemetry(measured)["cost"]
    assert recomputed["hosting_usd"] == pytest.approx(0.45)
    assert recomputed["per_1000_items_usd"] == pytest.approx(1.514)
    assert recomputed["rate_card"]["hosting_assumptions"] == {
        "basis": "measured", "hours": 1.5, "amortization_items": 300, "note": "Receipt: tuned-retention.json",
        "receipt": "evidence/lab00/tuned-retention.json",
        "receipt_sha256": hashlib.sha256(proof.read_bytes()).hexdigest()}
    assert "measured hosting window" in recomputed["status"]
    saved_rate = json.loads((target.parent / "prices.json").read_text(encoding="utf-8"))["prices"]["tuned"]
    assert saved_rate == original_rate


@pytest.mark.parametrize("receipt", [None, "", "evidence/lab00/missing.json", "evidence/lab00", "../outside.json"])
def test_measured_hosting_requires_existing_repo_receipt_before_inference(live_stub, receipt):
    _write_hosting_rate(live_stub)
    # Even an existing file outside the repository must not satisfy provenance.
    (live_stub["root"].parent / "outside.json").write_text("{}", encoding="utf-8")
    extra = [] if receipt is None else ["--hosting-receipt", receipt]
    assert live_stub["invoke"](*_tuned_args(), "--hosting-hours", "1.5", "--amortization-items", "300",
                               "--hosting-basis", "measured", "--hosting-note", "Observed window", *extra) == 1
    assert live_stub["calls"] == []


def test_planned_hosting_optional_receipt_is_hashed_without_changing_it(live_stub):
    rate = _write_hosting_rate(live_stub)
    proof = live_stub["root"] / "evidence/lab00/retention-plan.json"
    content = b'{"planned_hours": 24}\n'
    proof.write_bytes(content)
    priced, hours, items = RUNNER.hosting_for(rate, key="tuned", hours=24, items=300, basis="planned",
                                             note="Initial retention plan", receipt=proof)
    assumptions = priced["hosting_assumptions"]
    assert assumptions["receipt"] == "evidence/lab00/retention-plan.json"
    assert assumptions["receipt_sha256"] == hashlib.sha256(content).hexdigest()
    assert hours == 24 and items == 300 and proof.read_bytes() == content
    assert "hosting_assumptions" not in rate


@pytest.mark.parametrize("override", [{"hours": True}, {"items": True}, {"items": 2.5}, {"basis": "unknown"}])
def test_notebook_hosting_helper_validates_non_cli_inputs(live_stub, override):
    rate = _write_hosting_rate(live_stub)
    options = {"hours": 1, "items": 300, "basis": "planned", "note": "Planned retention"}
    options.update(override)
    with pytest.raises(ValueError):
        RUNNER.hosting_for(rate, key="tuned", **options)
    assert "hosting_assumptions" not in rate


def test_probe_cancel_is_first_and_accepted_id_is_already_saved(live_stub):
    receipt = live_stub["root"] / "evidence/lab00/v2-v2.json"
    operations = []

    def cancel(settings, identifier, **kwargs):
        saved = json.loads(receipt.read_text(encoding="utf-8"))["response"]
        assert saved["creation"]["id"] == identifier == "ftjob-probe"
        assert saved["status"] == "accepted, cancellation unconfirmed"
        operations.append("cancel")
        return {"id": identifier, "status": "cancelled"}

    def get(*args, **kwargs):
        operations.append("status")
        raise AssertionError("Cancelled response already confirms terminal status")

    value = RUNNER.cancel_probe(live_stub["current"]["settings"], {"id": "ftjob-probe", "status": "validating_files"},
        live_stub["client"], receipt, "test-start", SimpleNamespace(cancel_job=cancel, get_job=get))
    assert operations == ["cancel"]
    assert value["status"] == "cancelled"


def test_probe_cancel_timeout_is_reconciled_by_status(live_stub):
    operations = []

    def cancel(*args, **kwargs):
        operations.append("cancel")
        raise TimeoutError("Cancellation response lost")

    def get(*args, **kwargs):
        operations.append("status")
        return {"id": "ftjob-probe", "status": "cancelled"}

    value = RUNNER.cancel_probe(live_stub["current"]["settings"], {"id": "ftjob-probe"}, live_stub["client"],
        live_stub["root"] / "evidence/lab00/v2-v2.json", "test-start", SimpleNamespace(cancel_job=cancel, get_job=get))
    assert operations == ["cancel", "status"]
    assert value["status"] == "cancelled"
    assert value["attempts"][0]["type"] == "TimeoutError"


def test_unconfirmed_probe_is_nonzero_and_retains_accepted_id(live_stub):
    monkeypatch = live_stub["monkeypatch"]
    monkeypatch.setattr(sys, "argv", ["run_cloud.py", "v2", "--model", "gpt-4.1-mini-2025-04-14", "--key", "v2"])
    monkeypatch.setattr(fsi_ft.jobs, "upload_file", lambda *a, **kw: {"id": "file-probe"})
    monkeypatch.setattr(fsi_ft.jobs, "submit_sft", lambda *a, **kw: {"id": "ftjob-probe", "status": "validating_files"})
    attempts = []

    def fail(*args, **kwargs):
        attempts.append("request")
        raise TimeoutError("Service timed out")

    monkeypatch.setattr(fsi_ft.jobs, "cancel_job", fail)
    monkeypatch.setattr(fsi_ft.jobs, "get_job", fail)
    monkeypatch.setattr(RUNNER.time, "sleep", lambda *a: None)
    assert RUNNER.main() == 1
    assert len(attempts) == 6
    receipt = json.loads((live_stub["root"] / "evidence/lab00/v2-v2.json").read_text(encoding="utf-8"))
    assert receipt["response"]["creation"]["id"] == "ftjob-probe"
    assert receipt["response"]["status"] == "accepted, cancellation unconfirmed"
