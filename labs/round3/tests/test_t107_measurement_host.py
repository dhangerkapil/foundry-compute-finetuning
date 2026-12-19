"""T107 reuses the existing measurement owner with exact deployment identity."""
from copy import deepcopy

import pytest

from labs.round3 import measurement_host as h
from labs.round3.tests.test_measurement_host import world, run, stop_on_ready
from labs.round3.tests.test_measurement_validation_host import continuation, prepare as validation_prepare


OP = "a-extract-e3-t107"
T107_NAMES = (OP, "b-code-e1-t107", "b-extract-e1-t107", "b-extract-e2-t107", "a-code-e3-t107")


def prepare(world, **kwargs):
    return h.prepare(world.settings, "a-extract", "round3", operation_id=OP,
        workload=world.workload, owner_task="T107", sku="DeveloperTier", capacity=200,
        root=world.root, **kwargs)


@pytest.fixture
def t107(world, monkeypatch):
    # Keep the existing fake GET, clocks, locks and artifact dependencies;
    # the PUT checks the new owner before admitting a fake cloud resource.
    def request(settings, method, path, *, body=None, **kwargs):
        assert settings.azure_config_dir == ""
        name = path.rsplit("/", 1)[-1]
        world.calls.append((method, name))
        if method == "PUT":
            local, public = h.paths(OP, root=world.root)
            intent, state = h.read(public / "intent.json"), h.read(local / "state.json")
            assert intent["execution_owner"] == "T107" and intent["task"] == "T83"
            assert state["put_dispatched"] and state["intent_sha256"] == h.canonical_hash(intent)
            assert body["sku"] == {"name": "DeveloperTier", "capacity": 200}
            assert body["tags"] == {"workshop": "fsi-ft", "owner-task": "T107",
                h.TAG: h.canonical_hash(intent)}
            rows = h.read_registry(world.root / "evidence/RESOURCES.md")
            assert any(row.name == name and row.owner_task == "T107" for row in rows)
            assert "T107 measurement hosting" in (world.root / "evidence/SPEND.md").read_text()
            world.resources[name] = {"name": name, "id": path, **deepcopy(body),
                "systemData": {"createdAt": h.date(world.ticks[0])}}
            world.resources[name]["properties"].update(provisioningState="Succeeded",
                rateLimits=deepcopy(world.workload["rate_limits"]))
        elif method == "DELETE":
            world.resources.pop(name, None)
        else:
            raise AssertionError(method)
        return deepcopy(world.resources.get(name, {}))
    monkeypatch.setattr(h.deploy, "arm_request", request)
    return world


def test_legacy_measurement_spec_and_identity_options_keep_default_shape(world):
    assert "execution_owner" not in world.spec
    assert h.hosting_options(world.spec) == h.host.hosting_options()
    assert h.load_spec(world.settings, world.reference, root=world.root) == world.spec
    assert h.prepare(world.settings, "a-extract", "round3", operation_id=world.spec["operation_id"],
        workload=world.workload, owner_task="T83", sku="GlobalStandard", root=world.root) == world.spec


def test_t107_spec_reproduces_owner_sku_and_original_lifetime(world):
    spec = prepare(world)
    reference = h.publish(spec, root=world.root)
    assert spec["task"] == "T83" and spec["execution_owner"] == "T107"
    assert spec["sku"] == {"name": "DeveloperTier", "capacity": 200}
    assert spec["name"] == "fsi-r3-measure-" + OP
    assert spec["lifetime_seconds"] == 4 * 3600
    assert h.load_spec(world.settings, reference, root=world.root) == spec
    assert world.calls == []


def test_validation_registration_owner_must_match_requested_host_owner(continuation):
    with pytest.raises(ValueError, match="owner differs"):
        validation_prepare(continuation, owner_task="T107", sku="DeveloperTier")
    continuation.continuation_candidate["execution_owner"] = "T107"
    with pytest.raises(ValueError, match="owner differs"):
        validation_prepare(continuation)
    spec = validation_prepare(continuation, owner_task="T107", sku="DeveloperTier")
    reference = h.publish(spec, root=continuation.root)
    assert h.load_spec(continuation.settings, reference, root=continuation.root) == spec
    continuation.continuation_candidate["execution_owner"] = "T83"
    with pytest.raises(ValueError, match="owner differs"):
        h.load_spec(continuation.settings, reference, root=continuation.root)
    assert continuation.calls == []


def test_validation_registration_grace_must_match_requested_host(continuation):
    continuation.continuation_candidate.update(execution_owner="T107", startup_grace_seconds=900)
    with pytest.raises(ValueError, match="startup grace differs"):
        validation_prepare(continuation, owner_task="T107", sku="DeveloperTier")
    assert continuation.calls == []


@pytest.mark.parametrize("operation", T107_NAMES)
def test_t107_900_second_grace_requires_exact_name_owner_and_validation_role(operation):
    spec = {"operation_id": operation, "role": "validation", "execution_owner": "T107"}
    assert h.startup_grace(spec) == 300
    spec["startup_grace_seconds"] = 900
    assert h.startup_grace(spec) == 900
    for changed in ({"execution_owner": "T83"}, {"role": "round3"},
                    {"operation_id": operation + "-extra"}):
        with pytest.raises(ValueError, match="Startup grace"):
            h.startup_grace({**spec, **changed})


def test_t107_owner_put_identity_and_cleanup_use_one_bound_lifecycle(t107):
    reference = h.publish(prepare(t107), root=t107.root)
    observations = []
    def check():
        identity = h.identity(t107.settings, OP, root=t107.root)
        assert identity["execution_owner"] == "T107"
        assert identity["sku"] == {"name": "DeveloperTier", "capacity": 200}
        observations.append(identity)
    result = run(t107, stop_on_ready(t107, check, operation=OP), reference=reference)
    assert result["status"] == "deleted" and result["execution_owner"] == "T107"
    assert result["delete_by_epoch"] == result["requested_epoch"] + 4 * 3600
    assert len(observations) == 1 and not t107.resources
    rows = h.read_registry(t107.root / "evidence/RESOURCES.md")
    assert len(rows) == 1 and rows[0].owner_task == "T107" and rows[0].status == "deleted"
    spend = (t107.root / "evidence/SPEND.md").read_text()
    assert spend.count("<!-- T107 measurement hosting") == 1
    assert "Terminal receipt: `deleted`" in spend and "DeveloperTier hourly rate is UNVERIFIED" in spend
    assert [method for method, _ in t107.calls].count("PUT") == 1
    assert [method for method, _ in t107.calls].count("DELETE") == 1
    with pytest.raises(ValueError, match="cannot be reused"):
        run(t107, reference=reference)


@pytest.mark.parametrize("field", ["owner", "sku", "capacity", "intent_tag"])
def test_t107_refuses_changed_live_identity_before_delete(t107, field):
    reference = h.publish(prepare(t107), root=t107.root)
    def replace():
        value = t107.resources["fsi-r3-measure-" + OP]
        if field == "owner": value["tags"]["owner-task"] = "T83"
        elif field == "sku": value["sku"]["name"] = "GlobalStandard"
        elif field == "capacity": value["sku"]["capacity"] = 100
        else: value["tags"][h.TAG] = "foreign"
        with pytest.raises(ValueError, match="exact owned incarnation"):
            h.identity(t107.settings, OP, root=t107.root)
    with pytest.raises(ValueError, match="exact owned incarnation"):
        run(t107, stop_on_ready(t107, replace, operation=OP), reference=reference)
    assert t107.resources
    assert not any(method == "DELETE" for method, _ in t107.calls)
    state = h.read(h.paths(OP, root=t107.root)[1] / "state.json")
    assert state["status"] == "cleanup_unconfirmed"
