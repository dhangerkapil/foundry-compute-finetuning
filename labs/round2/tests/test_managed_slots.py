"""Q38 tests use only invented receipts, metadata and validation records."""
from copy import deepcopy
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round2 import evaluate, freeze_eval as f, infer, managed_slots as m
from labs.round2.tests.test_freeze_eval import matrix, encoded


@pytest.fixture(scope="module")
def prepared(matrix):
    root, spec = matrix.root, deepcopy(matrix.spec)
    original = {}
    def put(relative, value):
        path = root / relative
        original.setdefault(path, path.read_bytes() if path.exists() else None)
        path.parent.mkdir(parents=True, exist_ok=True)
        raw = encoded(value)
        path.write_bytes(raw)
        return {"path": relative, "sha256": hashlib.sha256(raw).hexdigest()}
    controls = {}
    for pack in sorted(evaluate.PACKS):
        item = spec["packs"][pack]["base20b"]
        identity = item["identity"]
        identity["deployment"] = "fsi-r2-cal-" + pack + "-fixture"
        receipt = infer.read(root / item["deployment_receipt"]["path"])
        receipt.update(name=identity["deployment"], owner_task="T78", accelerators_per_instance=1)
        receipt["deployment"]["name"] = identity["deployment"]
        receipt["deployment"]["properties"]["acceleratorsPerInstance"] = 1
        item["deployment_receipt"] = put(item["deployment_receipt"]["path"], receipt)
        item["model_receipt"] = deepcopy(item["deployment_receipt"])
        capture = infer.read(root / item["capture"]["path"])
        capture["contract"]["identity"] = deepcopy(identity)
        capture["contract_sha256"] = canonical_hash(capture["contract"])
        archive = infer.read(root / item["response_archive"]["path"])
        samples = {}
        for record in matrix.records[pack]:
            for index in (0, 1):
                old = next(e for e in archive["envelopes"] if e["contract"]["record_id"] == record["id"]
                           and e["contract"]["sample_index"] == index)
                request = infer.request_contract(record, identity, item["request_options"], index)
                sha = canonical_hash(request)
                old.update(contract=request, request_sha256=sha)
                samples[record["id"], index] = {**old["response"], "sample_id": sha, "sample_index": index,
                    "request_sha256": sha, "captured_at": old["captured_at"]}
        capture["rows"] = [evaluate.score_samples(r, [samples[r["id"], i] for i in (0, 1)], pack.split("-", 1)[1])
                           for r in matrix.records[pack]]
        capture["rows_sha256"] = canonical_hash(capture["rows"])
        archive["capture_contract_sha256"] = capture["contract_sha256"]
        item["capture"] = put(item["capture"]["path"], capture)
        item["response_archive"] = put(item["response_archive"]["path"], archive)
        proof = {"owner_task": "T78", "status": "active", "incarnation_sha256": canonical_hash(identity),
                 "checked_at": receipt["accepted_at"], "expires_at": receipt["delete_by"]}
        controls[pack] = put(f"evidence/round2/calibration-controls-{pack}.json", {
            "owner_task": "T78", "pack": pack, "incarnation_sha256": canonical_hash(identity),
            "delete_by": receipt["delete_by"], "reserved_hosting_usd": 7.9,
            "lease": {**proof, "resource": "gpu-fixture"}, "cleanup": proof,
            "resource_entry_sha256": "d" * 64, "spend_entry_sha256": "e" * 64})
        # No dataset file exists. Metadata must be sufficient to freeze order.
        hashes = {f"{split}{suffix}": canonical_hash([pack, split, suffix])
                  for split in ("test", "realistic") for suffix in (".jsonl", ".meta.jsonl")}
        hashes.update({f"../../{area}/{pack}.invented.{suffix}": canonical_hash([pack, area])
                       for area, suffix in (("prompts", "system.txt"), ("schemas", "schema.json"))})
        put(f"data/packs/{pack}/manifest.json", {"pack": pack, "sha256": hashes,
            "counts": {s: {"total": evaluate.SIZES[s]} for s in ("test", "realistic")}, "taxonomies": {}})
    index = root / "data/packs/SEALED-V2.sha256"
    original.setdefault(index, index.read_bytes() if index.exists() else None)
    index.write_text("".join(f"{canonical_hash([pack, name])}  data/packs/{pack}/sealed-v2/{name}\n"
        for pack in sorted(evaluate.PACKS) for name in ("src.jsonl", "sealed.jsonl", "sealed.meta.jsonl")), encoding="utf-8")
    slots = {"schema_version": 1, "task": "T78", "owner_task": "T78", "lifetime_seconds": 7200,
        "capture_slots_per_pack": {p: 2 for p in evaluate.PACKS}, "probe_ordinals": list(range(20)),
        "price": {"hosting_per_hour": 3.95, "source": "synthetic fixture price", "as_of": "2026-12-12"},
        "allowance": {}, "prior_hosting": {}, "calibration_controls": controls}
    cost = m.costing(slots, spec["recipe"]["sha256"])
    forecast = put("evidence/round2/prior-forecast-fixture.json", {"task": "T78",
        "sources_sha256": {"evidence/round2/recipe.json": spec["recipe"]["sha256"]},
        "recommendation": {"proposed_total_task_reserve_usd": 635,
                           "admission_project_envelope_usd": 1388.03}})
    previous_allowance = put("evidence/round2/prior-allowance-fixture.json", {"task": "T78",
        "recipe_sha256": spec["recipe"]["sha256"], "training_usd": 400, "inference_usd": 200,
        "hosting_usd": 35, "total_reserve_usd": 635,
        "forecast_path": forecast["path"], "forecast_sha256": forecast["sha256"]})
    slots["allowance"] = put("evidence/round2/managed-allowance-fixture.json", {"task": "T78",
        "recipe_sha256": spec["recipe"]["sha256"], "hosting_usd": 100., "managed_compute_usd": cost["maximum_usd"],
        "training_usd": 400, "inference_usd": 200, "total_reserve_usd": 700,
        "previous_allowance": previous_allowance, "forecast": forecast,
        "prior_project_commitments_usd": {"prior_envelope": 597.03, "retained_t75_reserve": 126, "later_work": 30},
        "managed_compute_costing_sha256": canonical_hash(cost), "project_envelope_usd": 1453.03})
    slots["prior_hosting"] = put("evidence/round2/prior-hosting-fixture.json", {
        "recipe_sha256": spec["recipe"]["sha256"], "candidates": {"earlier_pilot": 3.6}})
    spec["schema_version"] = 2
    spec["managed_slots"] = put("evidence/round2/managed-slot-spec-fixture.json", slots)
    spec_path = "evidence/round2/evaluation-v2-spec-fixture.json"
    put(spec_path, spec)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(evaluate, "load_records", lambda pack, split, variant="round2", **kw:
            deepcopy(matrix.records[pack]) if split == "val" else pytest.fail("No held-out load"))
        patch.setattr(f.select, "check", lambda *a, **kw: None)
        frozen = f.build(spec_path, root=root)
    yield SimpleNamespace(root=root, spec=spec, slots=slots, records=matrix.records, frozen=frozen,
        plan=frozen["managed_slots"]["plan"], put=put, matrix=matrix)
    for path, raw in original.items():
        if raw is None:
            path.unlink(missing_ok=True)
        else:
            path.write_bytes(raw)


@pytest.fixture
def world(prepared, tmp_path, monkeypatch):
    plan = deepcopy(prepared.plan)
    pack = "a-code"
    records = deepcopy(prepared.records[pack][:20])
    def live(ordinal=1, *, time_offset=0):
        slot = m.slot_spec(plan, pack, ordinal)
        old = prepared.spec["packs"][pack]["base20b"]
        receipt = infer.read(prepared.root / old["deployment_receipt"]["path"])
        identity = deepcopy(old["identity"])
        base = datetime(2026, 12, 12, 3 + 2 * (ordinal - 1), tzinfo=timezone.utc) + timedelta(seconds=time_offset)
        ts = lambda seconds: (base + timedelta(seconds=seconds)).isoformat()
        name = "fsi-r2-slot-" + slot["slot_id"] + "-fixture"
        receipt.update(name=name, created_at=ts(0), create_requested_at=ts(10), accepted_at=ts(60),
                       delete_by=ts(7200), owner_task="T78", lifetime_seconds=7200)
        receipt["deployment"]["name"] = name
        receipt["deployment"]["systemData"]["createdAt"] = ts(20)
        identity.update(deployment=name, created_at=ts(0), managed_compute={
            "create_requested_at": ts(10), "accepted_at": ts(60), "delete_by": ts(7200),
            "deployment_created_at": ts(20), "request_sha256": canonical_hash(receipt["request"])})
        proof = {"owner_task": "T78", "slot_id": slot["slot_id"], "plan_sha256": plan["plan_sha256"],
            "incarnation_sha256": canonical_hash(identity), "status": "active", "checked_at": ts(120), "expires_at": ts(7200)}
        args = {"lease": {**proof, "resource": "gpu-fixture"}, "cleanup": deepcopy(proof),
            "reservation": {"owner_task": "T78", "slot_id": slot["slot_id"], "plan_sha256": plan["plan_sha256"],
                "status": "reserved", "maximum_usd": 7.9, "costing_sha256": plan["costing_sha256"]},
            "ledgers": {"owner_task": "T78", "slot_id": slot["slot_id"],
                "resource_entry_sha256": "d" * 64, "spend_entry_sha256": "e" * 64}, "now": base.timestamp() + 120}
        admission = m.validate_slot(plan, pack, ordinal, receipt, identity, **args)
        archive = {"plan_sha256": plan["plan_sha256"], "slot_id": slot["slot_id"], "split": "val",
            "gate_sha256": plan["packs"][pack]["gate"]["sha256"],
            "request_options": plan["packs"][pack]["request_options"], "envelopes": []}
        for record in records:
            request = infer.request_contract(record, identity, plan["packs"][pack]["request_options"], 0)
            response = {"output": '{"code":"A"}', "error": None, "attempts": 1, "sdk_max_retries": 0}
            archive["envelopes"].append({"contract": request, "request_sha256": canonical_hash(request),
                "response": response, "response_sha256": canonical_hash(response), "captured_at": ts(100)})
        probe = m.verify_probe(plan, admission, archive, records)
        return SimpleNamespace(admission=admission, probe=probe, archive=archive, identity=identity, receipt=receipt,
                               kwargs=args, now=args["now"], ts=ts)
    def heldout(ordinal):
        row = deepcopy(prepared.records[pack][ordinal % 200])
        unit = plan["packs"][pack]["item_order"][ordinal]
        row.update(split=unit["split"], variant=None, id="heldout-fixture-" + str(ordinal),
                   source_sha256=plan["packs"][pack]["heldout"][unit["split"]]["source_sha256"])
        return row
    for relative in plan["metadata_files_sha256"]:
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((prepared.root / relative).read_bytes())
    frozen = deepcopy(prepared.frozen)
    frozen.update(frozen_at="2026-12-12T02:00:00Z")
    frozen["freeze_sha256"] = canonical_hash(frozen)
    freeze_path = "evidence/round2/managed-test-freeze.json"
    (tmp_path / freeze_path).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / freeze_path).write_bytes(encoded(frozen))
    calls = []
    def load(given_pack, split, variant="round2", **kwargs):
        calls.append((given_pack, split))
        assert given_pack == pack
        if split == "val":
            return deepcopy(prepared.records[pack])
        return [heldout(i) for i, item in enumerate(plan["packs"][pack]["item_order"]) if item["split"] == split]
    monkeypatch.setattr(f, "check", lambda *a, **kw: deepcopy(frozen))
    monkeypatch.setattr(evaluate, "load_records", load)
    m.bind_ordered_records(tmp_path, freeze_path, pack)
    return SimpleNamespace(root=tmp_path, plan=plan, pack=pack, records=records, live=live, heldout=heldout)


def test_v2_has_four_immutable_calibration_identities_and_predeclared_slots(prepared):
    value = prepared.frozen
    assert value["schema_version"] == 2
    plan = value["managed_slots"]["plan"]
    assert len({p["calibration"]["identity_sha256"] for p in plan["packs"].values()}) == 4
    assert plan["costing"]["maximum_usd"] == pytest.approx(94.8)
    assert plan["costing"]["calibration_windows"] == 4
    assert plan["heldout_items_read"] == plan["cloud_calls"] == 0
    for p in plan["packs"].values():
        assert len(p["item_order"]) == 420 and len(p["probe_ordinals"]) == 20
        assert p["pacing"]["minimum_dispatch_interval_seconds"] == 1
        assert p["slots"][1]["ordinal"] == 2 and p["slots"][1]["lifetime_seconds"] == 7200


def test_old35_dollar_allowance_and_missing_amendment_fail_closed(prepared):
    controls = {}
    for pack in evaluate.PACKS:
        item = prepared.spec["packs"][pack]["base20b"]
        controls[pack] = {"receipt": infer.read(prepared.root / item["deployment_receipt"]["path"]),
            "identity": item["identity"], "records": prepared.records[pack],
            **{k: item[k] for k in ("deployment_receipt", "capture", "response_archive", "request_options")},
            "gate": prepared.frozen["packs"][pack]["roles"]["base20b"]["gate"]}
    class Sources(f.Sources):
        def read(self, reference):
            value = deepcopy(super().read(reference))
            if reference == prepared.slots["allowance"]:
                value["hosting_usd"] = 35
            return value
    with pytest.raises(ValueError, match="do not fit"):
        m.build_plan(prepared.slots, controls, sources=Sources(prepared.root),
            recipe_sha256=prepared.spec["recipe"]["sha256"], selection_sha256=prepared.spec["selection"]["sha256"])


def calibration_inputs(prepared):
    values = {}
    for pack in evaluate.PACKS:
        item = prepared.spec["packs"][pack]["base20b"]
        values[pack] = {"receipt": infer.read(prepared.root / item["deployment_receipt"]["path"]),
            "identity": item["identity"], "records": prepared.records[pack],
            **{k: item[k] for k in ("deployment_receipt", "capture", "response_archive", "request_options")},
            "gate": prepared.frozen["packs"][pack]["roles"]["base20b"]["gate"]}
    return values


def test_calibration_duration_cannot_be_underpriced_by_shorter_slot_spec(prepared):
    spec = deepcopy(prepared.slots)
    spec["lifetime_seconds"] = 3600
    cost = m.costing(spec, prepared.spec["recipe"]["sha256"])
    class Sources(f.Sources):
        def read(self, reference):
            value = deepcopy(super().read(reference))
            if reference == spec["allowance"]:
                value["managed_compute_costing_sha256"] = canonical_hash(cost)
                value["managed_compute_usd"] = cost["maximum_usd"]
            return value
    with pytest.raises(ValueError, match="original lifetime must exactly match"):
        m.build_plan(spec, calibration_inputs(prepared), sources=Sources(prepared.root),
            recipe_sha256=prepared.spec["recipe"]["sha256"], selection_sha256=prepared.spec["selection"]["sha256"])


def test_amendment_records_complete_sourced_project_arithmetic(prepared):
    funding = prepared.plan["funding"]
    assert funding["prior_project_total_usd"] == pytest.approx(753.03)
    assert funding["previous_task_reserve_usd"] == 635
    assert funding["previous_project_envelope_usd"] == pytest.approx(1388.03)
    assert funding["total_reserve_usd"] == sum(funding["categories_usd"].values()) == 700
    assert funding["project_envelope_usd"] == pytest.approx(1453.03)


@pytest.mark.parametrize("amount", [300.01, 500, 500.01, 10000])
def test_o19_has_no_single_window_approval_threshold(prepared, amount):
    spec = deepcopy(prepared.slots)
    spec["price"]["hosting_per_hour"] = amount / (spec["lifetime_seconds"] / 3600)
    result = m.costing(spec, prepared.spec["recipe"]["sha256"])
    assert result["per_window_max_usd"] == pytest.approx(amount)


@pytest.mark.parametrize("hourly_rate", [1e307, 1e308])
def test_unbounded_approval_does_not_allow_nonfinite_cost_arithmetic(prepared, hourly_rate):
    spec = deepcopy(prepared.slots)
    spec["price"]["hosting_per_hour"] = hourly_rate
    with pytest.raises(ValueError, match="finite nonnegative"):
        m.costing(spec, prepared.spec["recipe"]["sha256"])


@pytest.mark.parametrize("envelope,accepted", [(1500.01, True), (3000, True), (3000.01, False)])
def test_o18_project_envelope_threshold(prepared, envelope, accepted):
    allowance = infer.read(prepared.root / prepared.slots["allowance"]["path"])
    allowance["project_envelope_usd"] = envelope
    allowance["total_reserve_usd"] = envelope - sum(allowance["prior_project_commitments_usd"].values())
    allowance["hosting_usd"] = allowance["total_reserve_usd"] - allowance["training_usd"] - allowance["inference_usd"]
    if accepted:
        result = m.funding_context(allowance, sources=f.Sources(prepared.root),
            recipe_sha256=prepared.spec["recipe"]["sha256"])
        assert result["project_envelope_usd"] == pytest.approx(envelope)
    else:
        with pytest.raises(ValueError, match="exceeds the current O18 limit"):
            m.funding_context(allowance, sources=f.Sources(prepared.root),
                recipe_sha256=prepared.spec["recipe"]["sha256"])


@pytest.mark.parametrize("field,value", [("training_usd", float("nan")), ("inference_usd", float("inf")),
    ("hosting_usd", -1), ("total_reserve_usd", True), ("project_envelope_usd", float("nan")),
    ("prior_commitment", float("inf")), ("prior_commitment", -1), ("prior_commitment", False)])
def test_invalid_amendment_amounts_are_rejected(prepared, field, value):
    allowance = infer.read(prepared.root / prepared.slots["allowance"]["path"])
    if field == "prior_commitment":
        allowance["prior_project_commitments_usd"]["later_work"] = value
    else:
        allowance[field] = value
    with pytest.raises(ValueError, match="finite nonnegative"):
        m.funding_context(allowance, sources=f.Sources(prepared.root), recipe_sha256=prepared.spec["recipe"]["sha256"])


@pytest.mark.parametrize("mutation,match", [("understated", "Project envelope must equal"),
    ("task_total", "category amounts"), ("lower_prior", "conservative project envelope"),
    ("wrong_prior_hash", "Pinned source changed"), ("wrong_prior_recipe", "same frozen T78 recipe"),
    ("wrong_forecast_recipe", "same frozen T78 recipe"), ("wrong_forecast_binding", "exact forecast source"),
    ("over_cap", "exceeds the current O18 limit")])
def test_amendment_requires_sourced_consistent_under_cap_arithmetic(prepared, mutation, match):
    allowance = infer.read(prepared.root / prepared.slots["allowance"]["path"])
    if mutation == "understated":
        allowance["project_envelope_usd"] = 100
    elif mutation == "task_total":
        allowance["total_reserve_usd"] -= 1
    elif mutation == "lower_prior":
        allowance["prior_project_commitments_usd"]["retained_t75_reserve"] = 0
        allowance["project_envelope_usd"] -= 126
    elif mutation == "wrong_prior_hash":
        allowance["previous_allowance"]["sha256"] = "0" * 64
    elif mutation == "over_cap":
        allowance["hosting_usd"] = 1700
        allowance["total_reserve_usd"] = 2300
        allowance["project_envelope_usd"] = 3053.03
    class Sources(f.Sources):
        def read(self, reference):
            value = deepcopy(super().read(reference))
            if reference == allowance["previous_allowance"]:
                if mutation == "wrong_prior_recipe":
                    value["recipe_sha256"] = "0" * 64
                elif mutation == "wrong_forecast_binding":
                    value["forecast_sha256"] = "0" * 64
            if reference == allowance["forecast"] and mutation == "wrong_forecast_recipe":
                value["sources_sha256"]["evidence/round2/recipe.json"] = "0" * 64
            return value
    with pytest.raises(ValueError, match=match):
        m.funding_context(allowance, sources=Sources(prepared.root), recipe_sha256=prepared.spec["recipe"]["sha256"])


def test_many_affordable_windows_cannot_hide_unfunded_project_total(prepared):
    spec = deepcopy(prepared.slots)
    spec["capture_slots_per_pack"] = {pack: 8 for pack in evaluate.PACKS}
    spec["price"]["hosting_per_hour"] = 100
    cost = m.costing(spec, prepared.spec["recipe"]["sha256"])
    assert cost["total_windows"] == 36 and cost["per_window_max_usd"] == 200 and cost["maximum_usd"] == 7200
    class Sources(f.Sources):
        def read(self, reference):
            value = deepcopy(super().read(reference))
            if reference == spec["allowance"]:
                value.update(managed_compute_costing_sha256=canonical_hash(cost), managed_compute_usd=7200,
                    hosting_usd=7203.6, total_reserve_usd=7803.6, project_envelope_usd=3000)
            return value
    with pytest.raises(ValueError, match="Project envelope must equal"):
        m.build_plan(spec, calibration_inputs(prepared), sources=Sources(prepared.root),
            recipe_sha256=prepared.spec["recipe"]["sha256"], selection_sha256=prepared.spec["selection"]["sha256"])


def test_full_managed_reserve_must_fit_inside_hosting_after_prior_commitments(prepared):
    spec = deepcopy(prepared.slots)
    spec["capture_slots_per_pack"] = {pack: 1 for pack in evaluate.PACKS}
    cost = m.costing(spec, prepared.spec["recipe"]["sha256"])
    assert cost["maximum_usd"] == pytest.approx(63.2)
    class Sources(f.Sources):
        def read(self, reference):
            value = deepcopy(super().read(reference))
            if reference == spec["allowance"]:
                value.update(managed_compute_costing_sha256=canonical_hash(cost), managed_compute_usd=100,
                    hosting_usd=80, total_reserve_usd=680, project_envelope_usd=1433.03)
            return value
    with pytest.raises(ValueError, match="do not fit"):
        m.build_plan(spec, calibration_inputs(prepared), sources=Sources(prepared.root),
            recipe_sha256=prepared.spec["recipe"]["sha256"], selection_sha256=prepared.spec["selection"]["sha256"])


@pytest.mark.parametrize("field", ["asset", "template", "accelerator", "sku", "latest"])
def test_mismatched_model_or_runtime_is_refused(world, field):
    live = world.live()
    if field == "asset":
        live.receipt["request"]["properties"]["model"] = m.ASSET_PREFIX + "11"
    elif field in {"template", "latest"}:
        live.receipt["request"]["properties"]["deploymentTemplate"] = m.TEMPLATE_PREFIX + "2" if field == "template" else m.TEMPLATE_PREFIX.replace("versions/", "labels/") + "latest"
    elif field == "accelerator":
        live.receipt["request"]["properties"]["acceleratorType"] = "different"
    else:
        live.identity["sku"]["capacity"] = 2
    with pytest.raises(ValueError):
        m.validate_slot(world.plan, world.pack, 1, live.receipt, live.identity, **live.kwargs)


@pytest.mark.parametrize("failure", ["expired", "renewed", "owner", "lease", "cleanup", "allowance", "ledger"])
def test_original_ttl_ownership_lease_cleanup_and_accounting_are_mandatory(world, failure):
    live = world.live()
    if failure == "expired":
        live.kwargs["now"] += 7200
    elif failure == "renewed":
        live.receipt["delete_by"] = live.ts(10800)
        live.receipt["lifetime_seconds"] = 10800
    elif failure == "owner":
        live.receipt["owner_task"] = "different"
    elif failure in {"lease", "cleanup"}:
        live.kwargs[failure]["expires_at"] = live.ts(1000)
    elif failure == "allowance":
        live.kwargs["reservation"]["maximum_usd"] = 0
    else:
        live.kwargs["ledgers"]["resource_entry_sha256"] = None
    with pytest.raises(ValueError):
        m.validate_slot(world.plan, world.pack, 1, live.receipt, live.identity, **live.kwargs)


def test_probe_loader_reads_exact_validation_only(world, monkeypatch):
    calls = []
    full = deepcopy(world.records)
    # Use the original200 validation records pinned by prepared's plan.
    def load(pack, split, variant, **kwargs):
        calls.append((pack, split, variant))
        return full
    monkeypatch.setattr(evaluate, "load_records", load)
    with pytest.raises(ValueError, match="changed after calibration"):
        m.load_probe_records(world.plan, world.pack, root=world.root)
    assert calls == [("a-code", "val", "round2")]


def test_health_probe_can_abort_but_cannot_recalibrate_or_change_settings(world):
    live = world.live()
    gate = deepcopy(world.plan["packs"][world.pack]["gate"])
    first = live.archive["envelopes"][0]
    first["response"]["output"] = ""
    first["response_sha256"] = canonical_hash(first["response"])
    failed = m.verify_probe(world.plan, live.admission, live.archive, world.records)
    assert failed["status"] == "aborted" and failed["invalid_n"] == 1 and failed["gold_labels_used"] is False
    assert world.plan["packs"][world.pack]["gate"] == gate
    journal = m.ItemJournal(world.root, world.plan, world.pack)
    with pytest.raises(ValueError, match="passing abort-only probe"):
        journal.activate(live.admission, failed)
    live.archive["request_options"] = {"temperature": 0}
    with pytest.raises(ValueError, match="cannot change"):
        m.verify_probe(world.plan, live.admission, live.archive, world.records)


def response_for(pair, index, at, *, output="", error=None):
    sample = pair["samples"][index]
    response = {"output": output, "error": error, "attempts": 1, "sdk_max_retries": 0}
    return {"contract": sample["request"], "request_sha256": sample["request_sha256"],
        "response": response, "response_sha256": canonical_hash(response), "captured_at": at}


def test_only_never_dispatched_suffix_can_continue_to_next_slot(world):
    one, two = world.live(1), world.live(2)
    journal = m.ItemJournal(world.root, world.plan, world.pack)
    journal.activate(one.admission, one.probe)
    pair = journal.reserve_pair(one.admission, 0, world.heldout(0), now=one.now)
    assert journal.path.is_file() and infer.read(journal.path)["items"]["0"]["status"] == "pair_pending"
    with pytest.raises(ValueError, match="cannot migrate"):
        journal.activate(two.admission, two.probe)
    journal.record_response(0, 0, response_for(pair, 0, one.ts(130), error={"type": "APIError"}))
    with pytest.raises(ValueError, match="cannot migrate"):
        journal.activate(two.admission, two.probe)
    journal.record_response(0, 1, response_for(pair, 1, one.ts(140), output='{"code":"A"}'))
    journal.activate(two.admission, two.probe)
    assert journal.next_ordinal() == 1
    with pytest.raises(ValueError, match="never be dispatched again"):
        journal.reserve_pair(two.admission, 0, world.heldout(0), now=two.now)
    with pytest.raises(ValueError, match="Cannot reorder"):
        journal.reserve_pair(two.admission, 2, world.heldout(2), now=two.now)
    next_pair = journal.reserve_pair(two.admission, 1, world.heldout(1), now=two.now)
    assert next_pair["slot_id"] == two.admission["slot"]["slot_id"]


def test_restart_preserves_unknown_intents_and_never_treats_them_as_unsent(world):
    one, two = world.live(1), world.live(2)
    journal = m.ItemJournal(world.root, world.plan, world.pack)
    journal.activate(one.admission, one.probe)
    journal.reserve_pair(one.admission, 0, world.heldout(0), now=one.now)
    resumed = m.ItemJournal(world.root, world.plan, world.pack)
    with pytest.raises(ValueError, match="Pending global item"):
        resumed.next_ordinal()
    with pytest.raises(ValueError, match="cannot migrate"):
        resumed.activate(two.admission, two.probe)
    with pytest.raises(ValueError, match="never be dispatched again"):
        resumed.reserve_pair(one.admission, 0, world.heldout(0), now=one.now)


def test_slot_cannot_be_replaced_or_skip_a_declared_ordinal(world):
    one, two = world.live(1), world.live(2)
    journal = m.ItemJournal(world.root, world.plan, world.pack)
    with pytest.raises(ValueError, match="original ordinal order"):
        journal.activate(two.admission, two.probe)
    journal.activate(one.admission, one.probe)
    replacement = world.live(1, time_offset=10)
    with pytest.raises(ValueError, match="cannot be replaced"):
        journal.activate(replacement.admission, replacement.probe)


def test_pair_checks_frozen_prompt_source_and_remaining_time(world):
    live = world.live()
    journal = m.ItemJournal(world.root, world.plan, world.pack)
    journal.activate(live.admission, live.probe)
    row = world.heldout(0)
    row["messages"][0]["content"] = "changed"
    with pytest.raises(ValueError, match="prompt identity"):
        journal.reserve_pair(live.admission, 0, row, now=live.now)
    with pytest.raises(ValueError, match="stale, expired"):
        journal.reserve_pair(live.admission, 0, world.heldout(0), now=live.now + 7000)


@pytest.mark.parametrize("delay_at", ["lock", "ordered_binding"])
@pytest.mark.parametrize("limit", ["admission_age", "pair_headroom"])
def test_elapsed_lock_and_binding_work_is_rechecked_before_durable_pair(world, monkeypatch, delay_at, limit):
    live = world.live()
    if limit == "admission_age":
        now = live.now + 160
    else:
        pacing = world.plan["packs"][world.pack]["pacing"]["minimum_dispatch_interval_seconds"]
        required = 2 * (m.REQUEST_TIMEOUT + pacing) + m.MARGIN
        now = m.instant(live.receipt["delete_by"]) - required - 1
        live.kwargs["now"] = now
        for name in ("lease", "cleanup"):
            live.kwargs[name]["checked_at"] = datetime.fromtimestamp(now, timezone.utc).isoformat()
        live.admission = m.validate_slot(world.plan, world.pack, 1, live.receipt, live.identity, **live.kwargs)
    journal = m.ItemJournal(world.root, world.plan, world.pack)
    journal.activate(live.admission, live.probe)
    before = journal.path.read_bytes()
    clock = [0.]
    monkeypatch.setattr(m, "monotonic", lambda: clock[0])
    if delay_at == "lock":
        original = m.file_lock
        @contextmanager
        def delayed_lock(path, **kwargs):
            # Keep the real OS lock; advance elapsed time while it is held.
            with original(path, **kwargs):
                clock[0] += 30
                yield
        monkeypatch.setattr(m, "file_lock", delayed_lock)
    else:
        original = journal._ordered
        def delayed_binding():
            value = original()
            clock[0] += 30
            return value
        monkeypatch.setattr(journal, "_ordered", delayed_binding)
    with pytest.raises(ValueError, match="stale, expired"):
        journal.reserve_pair(live.admission, 0, world.heldout(0), now=now)
    assert journal.path.read_bytes() == before
    assert infer.read(journal.path)["items"] == {}


@pytest.mark.parametrize("where,count", [("arm", None), ("arm", 8), ("receipt", None), ("receipt", 8), ("arm", True)])
def test_single_a100_cost_scope_requires_both_verified_counts(world, where, count):
    live = world.live()
    if where == "arm":
        live.receipt["deployment"]["properties"]["acceleratorsPerInstance"] = count
    else:
        live.receipt["accelerators_per_instance"] = count
    with pytest.raises(ValueError, match="one-A100 cost scope"):
        m.validate_slot(world.plan, world.pack, 1, live.receipt, live.identity, **live.kwargs)


@pytest.mark.parametrize("saved", [False, True])
def test_lost_global_journal_never_manufactures_empty_dispatch_history(world, saved):
    live = world.live()
    journal = m.ItemJournal(world.root, world.plan, world.pack)
    journal.activate(live.admission, live.probe)
    pair = journal.reserve_pair(live.admission, 0, world.heldout(0), now=live.now)
    if saved:
        journal.record_response(0, 0, response_for(pair, 0, live.ts(130), output='{"code":"A"}'))
    journal.path.unlink()
    for _ in range(2):
        resumed = m.ItemJournal(world.root, world.plan, world.pack)
        with pytest.raises(ValueError, match="Missing global item history"):
            resumed.activate(live.admission, live.probe)
        with pytest.raises(ValueError, match="Missing global item history"):
            resumed.reserve_pair(live.admission, 0, world.heldout(0), now=live.now)
        assert not resumed.path.exists()


def test_same_source_row99_is_refused_at_original_ordinal0(world):
    live = world.live()
    journal = m.ItemJournal(world.root, world.plan, world.pack)
    journal.activate(live.admission, live.probe)
    with pytest.raises(ValueError, match="audited original row ordinal"):
        journal.reserve_pair(live.admission, 0, world.heldout(99), now=live.now)
    assert infer.read(journal.path)["items"] == {}


@pytest.mark.parametrize("change", ["missing", "changed", "reordered", "incomplete"])
def test_missing_changed_or_reordered_binding_disables_dispatch(world, change):
    live = world.live()
    journal = m.ItemJournal(world.root, world.plan, world.pack)
    journal.activate(live.admission, live.probe)
    path = journal.directory / "order-binding.json"
    if change == "missing":
        path.unlink()
    else:
        value = infer.read(path)
        if change == "changed":
            value["records"][0]["record_sha256"] = "a" * 64
        elif change == "reordered":
            value["records"][0], value["records"][1] = value["records"][1], value["records"][0]
        else:
            value["records"].pop()
        # Even a rehashed replacement cannot change the original seal.
        value = m.seal({k: v for k, v in value.items() if k != "binding_sha256"}, "binding_sha256")
        path.write_bytes(encoded(value))
    with pytest.raises(ValueError, match="binding"):
        journal.reserve_pair(live.admission, 0, world.heldout(0), now=live.now)
    assert infer.read(journal.path)["items"] == {}


def test_audited_loader_checks_freeze_before_any_heldout_load(world, monkeypatch):
    calls = []
    monkeypatch.setattr(evaluate, "load_records", lambda *a, **kw: calls.append(a))
    def reject(*args, **kwargs):
        raise ValueError("freeze is incomplete")
    monkeypatch.setattr(f, "check", reject)
    with pytest.raises(ValueError, match="freeze is incomplete"):
        m.bind_ordered_records(world.root, "evidence/round2/managed-test-freeze.json", world.pack)
    assert calls == []


@pytest.mark.parametrize("field,value", [("attempts", True), ("sdk_max_retries", False)])
def test_probe_and_response_require_integer_retry_fields(world, field, value):
    live = world.live()
    first = live.archive["envelopes"][0]
    first["response"][field] = value
    first["response_sha256"] = canonical_hash(first["response"])
    with pytest.raises(ValueError, match="Probe response"):
        m.verify_probe(world.plan, live.admission, live.archive, world.records)
    journal = m.ItemJournal(world.root, world.plan, world.pack)
    journal.activate(live.admission, live.probe)
    pair = journal.reserve_pair(live.admission, 0, world.heldout(0), now=live.now)
    envelope = response_for(pair, 0, live.ts(130))
    envelope["response"][field] = value
    envelope["response_sha256"] = canonical_hash(envelope["response"])
    with pytest.raises(ValueError, match="original first-attempt dispatch"):
        journal.record_response(0, 0, envelope)
