"""Offline checks of the MAI-1 deployment lifecycle. ARM is stubbed; nothing reaches Azure."""
import importlib.util
import sys
from pathlib import Path

import pytest
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mai01 as m  # noqa: E402


class Resp:
    def __init__(self, status, body=None, text=""):
        self.status_code, self._body, self.text = status, body, text
        self.ok, self.content = status < 400, b"x"

    def json(self):
        if self._body is None:
            raise ValueError("not JSON")
        return self._body

    def raise_for_status(self):
        if not self.ok:
            raise RuntimeError(self.status_code)


@pytest.fixture
def arm(monkeypatch, tmp_path):
    """A fake ARM holding deployments by full resource path (so accounts are distinct); records every call."""
    state = {"res": {}, "calls": [], "fail": {}, "put_status": None}

    def fake(method, path, body=None, api=None):
        name = path.rsplit("/", 1)[-1]
        state["calls"].append((method, path))
        if (method, name) in state["fail"]:
            raise state["fail"][(method, name)]
        if method == "GET" and "/deployments/" not in path and path.rsplit("/", 2)[-2] == "accounts":
            return Resp(200, {"location": "East US 2", "properties": {"customSubDomainName": "sub"}})
        if method == "GET" and path.endswith("/deployments"):
            return Resp(200, {"value": [{"name": p.rsplit("/", 1)[-1], "sku": {"name": "GlobalStandard"}, **d}
                                        for p, d in state["res"].items()]})
        if method == "GET":
            return Resp(200, state["res"][path]) if path in state["res"] else Resp(404, {})
        if method == "PUT":
            state["res"][path] = {"tags": body["tags"], "properties": {
                "model": body["properties"]["model"], "provisioningState": "Succeeded"}}
            if state["put_status"]:
                return state["put_status"]
            return Resp(201, {"properties": {"provisioningState": "Succeeded"}})
        if method == "DELETE":
            state["res"].pop(path, None)
            return Resp(200, {})
        raise AssertionError(method)

    state["fake"], state["dir"], state["kernels"] = fake, tmp_path / "receipts", []
    monkeypatch.setattr(m, "_arm", fake)
    monkeypatch.setattr(m, "_owned", {})
    monkeypatch.setattr(m, "_session", {"run_id": None, "lock": None})
    monkeypatch.setattr(m, "_RECEIPT_DIR", state["dir"])
    yield state
    for k in [m, *state["kernels"]]:
        if k._session["lock"]:
            k._session["lock"].close()
        if k is not m:
            sys.modules.pop(k.__name__, None)


def kernel(arm):
    """A second, independent copy of the helper module: another notebook kernel on the same checkout."""
    spec = importlib.util.spec_from_file_location(f"mai01_k{len(arm['kernels'])}", Path(m.__file__))
    k = sys.modules[spec.name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(k)
    k._arm, k._RECEIPT_DIR = arm["fake"], arm["dir"]
    arm["kernels"].append(k)
    return k


def exit_kernel(k):
    k._session["lock"].close()  # the OS releases the lock when a kernel process exits
    k._session["lock"] = None


S = m.Settings("sub-id", "rg", "acct", "westus")
S_B = m.Settings("sub-id", "rg", "acct-b", "westus")


def foreign(model="MAI-Thinking-1"):
    return {"tags": {"workshop": "fsi-ft"}, "properties": {"model": {"name": model}, "provisioningState": "Succeeded"}}


def path(s, name):
    return f"{s.account_id}/deployments/{name}"


def deletes(arm):
    return [p for meth, p in arm["calls"] if meth == "DELETE"]


def test_existing_name_is_never_overwritten_or_deleted(arm):
    arm["res"][path(S, "x")] = foreign()
    assert m.deploy(S, "x", "MAI-Thinking-1", "1")["status"] == "name_in_use"
    assert m.cleanup(S, ["x"])[0]["status"] == "not_owned"
    assert not any(meth in ("PUT", "DELETE") for meth, _ in arm["calls"])


def test_receipt_in_one_account_never_authorises_delete_in_another(arm):
    assert m.deploy(S, "n", "MAI-Thinking-1", "1")["status"] == "Succeeded"
    arm["res"][path(S_B, "n")] = foreign()
    assert m.deploy(S_B, "n", "MAI-Thinking-1", "1")["status"] == "name_in_use"
    assert m.cleanup(S_B, ["n"])[0]["status"] == "not_owned"
    assert path(S_B, "n") in arm["res"] and deletes(arm) == []


def test_replaced_deployment_is_left_in_place(arm):
    m.deploy(S, "n", "MAI-Thinking-1", "1")
    arm["res"][path(S, "n")] = foreign()
    assert m.cleanup(S, ["n"])[0]["status"] == "identity_mismatch"
    assert deletes(arm) == []


def test_foreign_resource_after_lost_put_is_left_in_place(arm):
    arm["fail"][("PUT", "n")] = requests.Timeout("no ack")
    assert m.deploy(S, "n", "MAI-Thinking-1", "1")["status"] == "transport_error"
    arm["res"][path(S, "n")] = foreign()
    assert m.cleanup(S, ["n"])[0]["status"] == "identity_mismatch"
    assert deletes(arm) == []


def test_gateway_error_on_put_is_checked_and_cleaned(arm):
    arm["put_status"] = Resp(504, None, "<html>gateway timeout</html>")
    dep = m.deploy(S, "n", "MAI-Thinking-1", "1")
    assert dep["status"] == "outcome_unknown" and dep["http"] == 504
    assert m.cleanup(S, ["n"])[0]["status"] == "deleted"
    assert arm["res"] == {}


def test_refused_deploy_reports_never_created(arm):
    arm["put_status"] = Resp(400, {"error": {"code": "SpecialFeatureOrQuotaIdRequired"}})
    dep = m.deploy(S, "c", "MAI-Code-1.1-Flash", "1")
    arm["res"].clear()  # the fake stores every PUT; a real refusal creates nothing
    assert dep["status"] == "refused" and dep["code"] == "SpecialFeatureOrQuotaIdRequired"
    assert m.delete_deployment(S, "c")["status"] == "never_created"


def test_rerunning_deploy_cell_waits_for_own_deployment(arm):
    assert m.deploy(S, "n", "MAI-Thinking-1", "1")["status"] == "Succeeded"
    again = m.deploy(S, "n", "MAI-Thinking-1", "1")
    assert again["status"] == "Succeeded" and again["rerun"] is True
    assert [meth for meth, _ in arm["calls"]].count("PUT") == 1


def test_setup_rerun_in_same_kernel_keeps_receipts(arm):
    m.start_session("R1")
    m.deploy(S, "fsi-mai01-decision-R1", "Microsoft-Decision-1.1", "1")
    m.start_session("R2")
    assert m.owned_names(S) == ["fsi-mai01-decision-R1"]
    assert sorted(p.name for p in arm["dir"].glob("*.json")) == ["R2.json"]
    assert m.cleanup(S, m.owned_names(S))[0]["status"] == "deleted"


def test_closed_kernel_is_recovered_only_on_request(arm):
    a = kernel(arm)
    a.start_session("OLD")
    a.deploy(S, "fsi-mai01-decision-OLD", "Microsoft-Decision-1.1", "1")
    exit_kernel(a)
    m.start_session("NEW")
    assert m.owned_names(S) == []
    arm["res"][path(S, "fsi-mai01-other-X")] = foreign()
    report = {r["name"]: r["whose"] for r in m.leftover_report(S, "NEW")}
    assert report["fsi-mai01-decision-OLD"].startswith("earlier run OLD, kernel closed")
    assert report["fsi-mai01-other-X"] == "not created by this notebook"
    assert m.recover_receipts("OLD") == 1
    assert m.cleanup(S, m.owned_names(S))[0]["status"] == "deleted"
    assert m.owned_names(S) == [] and not (arm["dir"] / "OLD.json").exists()


def test_open_kernel_deployments_are_never_adopted_or_deleted(arm):
    a = kernel(arm)
    a.start_session("A")
    m.start_session("B")
    a.deploy(S, "fsi-mai01-thinking-A", "MAI-Thinking-1", "1")
    m.deploy(S, "fsi-mai01-thinking-B", "MAI-Thinking-1", "1")
    with pytest.raises(RuntimeError, match="still open"):
        m.recover_receipts("A")
    assert m.leftover_report(S, "B")[0]["whose"].startswith("earlier run A, kernel still open")
    m.cleanup(S, dict.fromkeys(["fsi-mai01-thinking-B", *m.owned_names(S)]))
    assert deletes(arm) == [path(S, "fsi-mai01-thinking-B")]
    assert a.owned_names(S) == ["fsi-mai01-thinking-A"]
    exit_kernel(a)
    b2 = kernel(arm)  # kernel A restarted
    b2.start_session("A2")
    assert b2.recover_receipts("A") == 1 and b2.owned_names(S) == ["fsi-mai01-thinking-A"]


def test_closed_kernel_with_nothing_left_is_pruned(arm):
    a = kernel(arm)
    a.start_session("DONE")
    exit_kernel(a)
    m.start_session("NEW")
    assert m.earlier_receipts() == [] and not (arm["dir"] / "DONE.json").exists()


def test_tagged_deployment_without_receipt_is_labelled_as_this_notebooks(arm):
    m.start_session("R")
    m.deploy(S, "fsi-mai01-decision-GONE", "Microsoft-Decision-1.1", "1")
    m._owned.clear()
    (arm["dir"] / "R.json").unlink()  # receipt file deleted
    whose = m.leftover_report(S, "NEW")[0]["whose"]
    assert whose.startswith("made by this notebook, no receipt here")


def test_run_ids_do_not_collide_within_a_minute():
    assert len({m.new_run_id() for _ in range(50)}) == 50


def test_transport_failure_is_returned_and_cleanup_tries_every_name(arm, monkeypatch):
    for n in ("a", "b"):
        assert m.deploy(S, n, "M", "1")["status"] == "Succeeded"
    monkeypatch.setattr(m, "_post", lambda *a, **k: (_ for _ in ()).throw(requests.Timeout("slow")))
    assert m.chat("https://e", "a", "hi") == {"ok": False, "error": "Timeout: slow"}
    arm["fail"][("GET", "a")] = requests.ConnectionError("down")
    res = {r["deployment"]: r["status"] for r in m.cleanup(S, ["a", "b"])}
    assert res == {"a": "transport_error", "b": "deleted"}
    assert list(arm["res"]) == [path(S, "a")]


def test_region_comes_from_the_resource(arm):
    s = m.Settings("sub-id", "rg", "acct", "westus")
    m.services_endpoint(s)
    assert s.location == "eastus2"
