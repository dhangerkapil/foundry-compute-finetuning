"""Offline tests for the T91 serverless lifecycle: intent before the create, owned deletion, the sweep."""
from datetime import UTC, datetime, timedelta
import json
import subprocess

import pytest

from fsi_ft import cleanup, deploy as d
from labs.lab03_agents import serving

# A creation time after any PUT a test sends (proof needs createdAt after the intent and the PUT), in ARM's
# seven-digit format.
NOW = (datetime.now(UTC) + timedelta(hours=1)).isoformat(timespec="seconds").replace("+00:00", ".1234567Z")
PUT = ["az", "rest", "--method", "PUT"]
HEADER = "| Name | Type | Created | Owner task | Delete by | Status |\n|---|---|---|---|---|---|\n"


@pytest.fixture
def lane(tmp_path, monkeypatch):
    registry = tmp_path / "RESOURCES.md"
    registry.write_text("# Workshop resources\n\n" + HEADER, encoding="utf-8")
    monkeypatch.setattr(serving, "SERVING", tmp_path / "serving")
    monkeypatch.setattr(serving, "REGISTRY", registry)
    monkeypatch.setattr(serving, "settings", lambda: object())
    monkeypatch.setattr(serving, "RUN", lambda command, **kwargs: None)
    live = {}

    def create(conf, name, **spec):
        assert serving.pending("specialist")["intent_at"]  # the intent is on disk before the PUT
        value = {"name": name, "systemData": {"createdAt": NOW}, "tags": {"workshop": "fsi-ft"},
                 "properties": {"provisioningState": "Succeeded", "model": {"name": spec["model"]}}}
        spec["runner"](PUT)
        spec["on_created"](value)
        live[name] = value
        return value

    def delete(conf, name, owned=None):
        if name not in live:
            return {"name": name, "status": "already_absent"}
        if owned and not owned(live[name]):
            return {"name": name, "status": "not_owned"}
        del live[name]
        return {"name": name, "status": "deleted"}

    def get(conf, name, **kwargs):
        if name not in live:
            raise d.ArmError("not found", not_found=True)
        return live[name]
    monkeypatch.setattr(d, "create_deployment", create)
    monkeypatch.setattr(d, "delete_deployment", delete)
    monkeypatch.setattr(d, "get_deployment", get)
    monkeypatch.setattr(serving, "write_events", lambda name, start, end: [])  # no write recorded by default
    monkeypatch.setattr(serving, "signed_in", lambda: "us@example.test")
    return registry, live


def test_deploy_writes_intent_row_and_outcome_then_release_closes_them(lane):
    registry, live = lane
    intent = serving.deploy("specialist", 2)
    assert intent["create"]["outcome"] == "created" and intent["create"]["created_at"] == NOW
    row, = [r for r in cleanup.read_registry(registry) if r.name == "fsi-lab03-oss120b-91a"]
    assert (row.owner_task, row.status, row.created) == ("T91", "active", intent["intent_at"])
    with pytest.raises(SystemExit):
        serving.deploy("specialist", 2)  # one lifecycle at a time
    assert serving.release("specialist")["status"] == "deleted"
    assert cleanup.read_registry(registry)[-1].status == "deleted" and not live
    assert serving.pending("specialist") is None and serving.release("specialist") is None


def test_release_leaves_a_deployment_created_by_someone_else(lane):
    registry, live = lane
    serving.deploy("specialist", 2)
    live["fsi-lab03-oss120b-91a"]["systemData"]["createdAt"] = "2026-12-16T01:00:00Z"  # replaced since
    assert serving.release("specialist")["status"] == "not_owned"
    assert "fsi-lab03-oss120b-91a" in live


def test_sweep_releases_only_past_delete_by(lane):
    registry, live = lane
    intent = serving.deploy("specialist", 2)
    notes = []
    before = datetime.fromisoformat(intent["delete_by"]) - timedelta(minutes=1)
    assert serving.sweep(clock=lambda: before, note=notes.append) == [] and live
    after = datetime.fromisoformat(intent["delete_by"]) + timedelta(minutes=1)
    assert serving.sweep(clock=lambda: after, note=notes.append)[0]["status"] == "deleted" and not live
    assert "kept until" in notes[0] and notes[-1].startswith("released")


def test_sweep_with_nothing_pending_signs_in_to_nothing(lane, monkeypatch):
    monkeypatch.setattr(serving, "settings", lambda: pytest.fail("signed in with nothing pending"))
    notes = []
    assert serving.sweep(clock=lambda: datetime.now(UTC), note=notes.append) == []
    assert notes == ["nothing pending"]


def test_an_unknown_create_outcome_is_recorded_and_still_released(lane, monkeypatch):
    registry, live = lane

    def fails(conf, name, **spec):
        raise TimeoutError("not ready")
    monkeypatch.setattr(d, "create_deployment", fails)
    with pytest.raises(TimeoutError):
        serving.deploy("specialist", 2)
    assert serving.pending("specialist")["create"]["outcome"] == "unknown"
    assert serving.release("specialist")["status"] == "already_absent"


OLDER = {"name": "fsi-lab03-oss120b-91a", "systemData": {"createdAt": "2020-01-01T00:00:00Z"},
         "tags": {"workshop": "fsi-ft"}, "properties": {"model": {"name": "unrelated"}}}


def test_a_timeout_before_the_put_never_deletes_an_older_same_name_deployment(lane, monkeypatch):
    registry, live = lane

    def times_out(conf, name, **spec):
        live[name] = dict(OLDER)          # someone else's deployment appears under the name
        raise TimeoutError("GET timed out")
    monkeypatch.setattr(d, "create_deployment", times_out)
    with pytest.raises(TimeoutError):
        serving.deploy("specialist", 2)
    value = serving.release("specialist")
    assert value["status"] == "ownership_unknown" and "fsi-lab03-oss120b-91a" in live
    assert serving.pending("specialist")["release_checks"][0]["status"] == "ownership_unknown"


def test_a_pre_existing_deployment_adopted_by_the_create_is_not_deleted(lane, monkeypatch):
    registry, live = lane

    def adopts(conf, name, **spec):
        live[name] = dict(OLDER, properties={"model": {"name": spec["model"]}})
        spec["on_created"](live[name])     # the helper's same-spec path reports the existing deployment
        return live[name]
    monkeypatch.setattr(d, "create_deployment", adopts)
    serving.deploy("specialist", 2)
    assert serving.release("specialist")["status"] == "ownership_unknown" and "fsi-lab03-oss120b-91a" in live


def test_a_timeout_after_the_put_keeps_the_identity_and_deletes_only_that_deployment(lane, monkeypatch):
    registry, live = lane

    def put_then_timeout(conf, name, **spec):
        live[name] = {"name": name, "systemData": {"createdAt": NOW}, "tags": {"workshop": "fsi-ft"},
                      "properties": {"model": {"name": spec["model"]}}}
        spec["runner"](PUT)
        spec["on_created"](live[name])
        raise TimeoutError("not ready")
    monkeypatch.setattr(d, "create_deployment", put_then_timeout)
    with pytest.raises(TimeoutError):
        serving.deploy("specialist", 2)
    latest = serving.pending("specialist")
    assert latest["create"]["outcome"] == "created" and latest["create_identity"]["created_at"] == NOW
    live["fsi-lab03-oss120b-91a"]["systemData"]["createdAt"] = "2026-12-31T00:00:00Z"   # replaced since
    assert serving.release("specialist")["status"] == "not_owned" and live


def test_a_cli_timeout_leaves_no_account_identifiers_in_the_receipt(lane, monkeypatch):
    registry, live = lane
    secret = ("/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-private/providers/"
              "Microsoft.CognitiveServices/accounts/private-account-name/deployments/fsi-lab03-oss120b-91a")

    def cli_timeout(conf, name, **spec):
        raise subprocess.TimeoutExpired(["az", "rest", "--method", "GET", "--url", secret], 60)
    monkeypatch.setattr(d, "create_deployment", cli_timeout)
    with pytest.raises(subprocess.TimeoutExpired):
        serving.deploy("specialist", 2)
    text = serving.receipt_path("specialist").read_text(encoding="utf-8")
    assert "/subscriptions/" not in text and "private-account-name" not in text and "rg-private" not in text
    assert json.loads(text)["lifecycles"][-1]["create"]["error"] == {"type": "TimeoutExpired"}


def test_an_adopted_deployment_created_just_before_the_intent_is_never_deleted(lane, monkeypatch):
    registry, live = lane
    minute_before = (datetime.now(UTC) - timedelta(seconds=60)).isoformat(timespec="seconds").replace("+00:00", "Z")

    def adopts(conf, name, **spec):
        live[name] = {"name": name, "systemData": {"createdAt": minute_before}, "tags": {"workshop": "fsi-ft"},
                      "properties": {"model": {"name": spec["model"]}}}
        spec["on_created"](live[name])     # the helper's same-spec path: on_created with no PUT
        return live[name]
    monkeypatch.setattr(d, "create_deployment", adopts)
    serving.deploy("specialist", 2)
    assert serving.pending("specialist")["create_identity"]["put_sent"] is False
    assert serving.release("specialist")["status"] == "ownership_unknown" and live


def test_a_replacement_seen_while_polling_never_replaces_the_proven_identity(lane, monkeypatch):
    registry, live = lane

    def replaced(conf, name, **spec):
        first = {"name": name, "systemData": {"createdAt": NOW}, "properties": {"model": {"name": spec["model"]}}}
        spec["runner"](PUT)
        spec["on_created"](first)
        live[name] = {"name": name, "systemData": {"createdAt": "2026-12-31T00:00:00Z"}, "tags": {"workshop": "fsi-ft"},
                      "properties": {"provisioningState": "Succeeded", "model": {"name": spec["model"]}}}
        return live[name]                  # the poll returns another deployment of the same model
    monkeypatch.setattr(d, "create_deployment", replaced)
    serving.deploy("specialist", 2)
    assert serving.release("specialist")["status"] == "ownership_unknown" and live


def test_a_put_that_returns_an_identity_older_than_the_intent_is_never_proof(lane, monkeypatch):
    registry, live = lane

    def put_returns_older(conf, name, **spec):
        # The lookup reported absence, but PUT is create-or-update: it returned a matching deployment created in
        # 2020, and every poll returns the same identity.
        live[name] = dict(OLDER, properties={"provisioningState": "Succeeded", "model": {"name": spec["model"]}})
        spec["runner"](PUT)
        spec["on_created"](live[name])
        return live[name]
    monkeypatch.setattr(d, "create_deployment", put_returns_older)
    serving.deploy("specialist", 2)
    latest = serving.pending("specialist")
    assert latest["create_identity"]["put_sent"] is True and latest["create_identity"]["put_at"]
    assert serving.proof(latest) is None
    assert serving.release("specialist")["status"] == "ownership_unknown" and "fsi-lab03-oss120b-91a" in live


def test_an_identity_created_before_the_put_was_sent_is_never_proof():
    latest = {"intent_at": "2026-12-15T22:05:00+00:00", "create": {"created_at": "2026-12-15T22:05:03.5Z"},
              "create_identity": {"created_at": "2026-12-15T22:05:03.5Z", "put_sent": True,
                                  "put_at": "2026-12-15T22:05:09+00:00", "model": "gpt-oss-120b"}}
    assert serving.proof(latest) is None                    # after the intent, but before this PUT
    latest["create_identity"]["put_at"] = "2026-12-15T22:05:02+00:00"
    assert serving.proof(latest) == "2026-12-15T22:05:03.5Z"
    latest["create_identity"]["created_at"] = latest["create"]["created_at"] = "2026-12-15T22:05:00Z"
    assert serving.proof(latest) is None                    # not strictly after the intent


# F952: the receipt of fsi-lab03-optmodel-91a as written on 15 December. The local clock ran about 5 seconds
# ahead of the service, so the PUT stamp (23:16:25) falls after the service's createdAt (23:16:22.07).
SKEWED = {"intent_at": "2026-12-15T23:16:21+00:00", "name": "fsi-lab03-optmodel-91a", "model": "gpt-5.4",
          "create": {"at": "2026-12-15T23:16:31+00:00", "outcome": "created",
                     "created_at": "2026-12-15T23:16:22.0730967Z"},
          "create_identity": {"created_at": "2026-12-15T23:16:22.0730967Z", "model": "gpt-5.4", "put_sent": True,
                              "put_at": "2026-12-15T23:16:25+00:00"}}


def _write(t_start, t_done, substatus="Created", caller="us@example.test", operation="op-1"):
    return [{"t": t_start, "status": "Started", "substatus": "", "caller": caller, "operation": operation},
            {"t": t_done, "status": "Succeeded", "substatus": substatus, "caller": caller, "operation": operation}]


def _reconciled(monkeypatch, events):
    latest = json.loads(json.dumps(SKEWED))
    monkeypatch.setattr(serving, "write_events", lambda name, start, end: events)
    monkeypatch.setattr(serving, "signed_in", lambda: "us@example.test")
    monkeypatch.setattr(serving, "settings", lambda: object())
    return latest, serving.reconcile(latest)


def test_a_clock_ahead_of_the_service_is_proven_only_by_the_single_creating_write(monkeypatch):
    assert serving.proof(json.loads(json.dumps(SKEWED))) is None        # the local stamps alone cannot prove it
    latest, check = _reconciled(monkeypatch, _write("2026-12-15T23:16:21.9949647Z", "2026-12-15T23:16:24.0419102Z"))
    assert check["result"] == "proven" and check["writes"] == 1 and check["substatus"] == "Created"
    assert serving.proof(latest) == SKEWED["create_identity"]["created_at"]
    assert latest["create_identity"] == SKEWED["create_identity"]      # the original stamps are kept
    assert "us@example.test" not in json.dumps(check)                  # the caller is compared, never kept


def test_a_second_write_an_update_or_a_time_outside_the_write_is_never_proof(monkeypatch):
    created = _write("2026-12-15T23:16:21.99Z", "2026-12-15T23:16:24.04Z")
    for events in (created + _write("2026-12-15T23:16:26Z", "2026-12-15T23:16:28Z", operation="op-2"),   # two writes
                   _write("2026-12-15T23:16:21.99Z", "2026-12-15T23:16:24.04Z", substatus="OK"),          # an update
                   _write("2026-12-15T23:16:22.5Z", "2026-12-15T23:16:24.04Z"),                           # made before
                   _write("2026-12-15T23:16:21.99Z", "2026-12-15T23:16:24.04Z", caller="someone@else"),  # not us
                   []):                                                                                    # no record
        latest, check = _reconciled(monkeypatch, events)
        assert check["result"] == "not_proven" and serving.proof(latest) is None


def test_release_reconciles_a_skewed_lifecycle_once_and_deletes_only_that_identity(lane, monkeypatch):
    registry, live = lane
    lane_role = "optimizer"
    name = serving.ROLES[lane_role]["name"]
    live[name] = {"name": name, "systemData": {"createdAt": SKEWED["create_identity"]["created_at"]},
                  "properties": {"model": {"name": "gpt-5.4"}}}
    serving.save(lane_role, [json.loads(json.dumps(SKEWED))])
    cleanup.record_resource(name, "deployment", owner_task="T91", delete_by="2026-12-17T11:16:21+00:00",
                            created=SKEWED["intent_at"], registry=registry)
    calls = []

    def events(n, start, end):
        calls.append((start, end))
        return _write("2026-12-15T23:16:21.9949647Z", "2026-12-15T23:16:24.0419102Z")
    monkeypatch.setattr(serving, "write_events", events)
    assert serving.release(lane_role)["status"] == "deleted" and name not in live and len(calls) == 1
    saved = serving.lifecycles(lane_role)[-1]
    assert saved["ownership_reconciliation"]["result"] == "proven" and saved["deleted"]["status"] == "deleted"
    row, = [r for r in cleanup.read_registry(registry) if r.name == name]
    assert row.status == "deleted"


def test_release_keeps_an_unproven_skewed_lifecycle_and_its_deployment(lane, monkeypatch):
    registry, live = lane
    name = serving.ROLES["optimizer"]["name"]
    live[name] = {"name": name, "systemData": {"createdAt": SKEWED["create_identity"]["created_at"]},
                  "properties": {"model": {"name": "gpt-5.4"}}}
    serving.save("optimizer", [json.loads(json.dumps(SKEWED))])
    monkeypatch.setattr(serving, "write_events", lambda n, s, e: _write("2026-12-15T23:16:21.99Z",
                                                                         "2026-12-15T23:16:24.04Z", substatus="OK"))
    assert serving.release("optimizer")["status"] == "ownership_unknown" and name in live
    assert serving.lifecycles("optimizer")[-1]["ownership_reconciliation"]["result"] == "not_proven"


def test_write_events_counts_only_this_accounts_deployment(monkeypatch):
    """A same-name deployment under another account in the resource group is never a write on ours."""
    class Conf:
        subscription_id, resource_group = "sub", "rg"
        account_resource_id = "/subscriptions/sub/resourceGroups/rg/providers/Microsoft.CognitiveServices/accounts/ours"
    sent = []

    def run(command, **kwargs):
        sent.append(command)
        item = {"eventTimestamp": "2026-12-15T23:16:21Z", "status": {"value": "Succeeded"},
                "subStatus": {"value": "Created"}, "caller": "us@example.test", "correlationId": "op"}
        other = Conf.account_resource_id.replace("/ours", "/theirs")
        return subprocess.CompletedProcess(command, 0, json.dumps([
            {**item, "resourceId": f"{Conf.account_resource_id}/deployments/fsi-lab03-optmodel-91a"},
            {**item, "resourceId": f"{other}/deployments/fsi-lab03-optmodel-91a", "correlationId": "theirs"}]), "")
    monkeypatch.setattr(serving, "settings", Conf)
    monkeypatch.setattr(serving, "RUN", run)
    now = datetime.now(UTC)
    events = serving.write_events("fsi-lab03-optmodel-91a", now, now)
    assert [e["operation"] for e in events] == ["op"]
    command = sent[0]
    assert command[command.index("--resource-id") + 1] == f"{Conf.account_resource_id}/deployments/fsi-lab03-optmodel-91a"
    assert "--resource-group" not in command
