"""Report fixtures are invented; these tests never open workshop datasets."""
from copy import deepcopy
import hashlib
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.lab01.evaluate import CostBudget
from labs.round2 import capture, evaluate, infer, report
from labs.round2.tests.test_evaluate import cohort, record
from labs.round2.tests.test_infer import client_with, settings


def put(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")
    return {"path": path.as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


@pytest.fixture
def world(tmp_path, monkeypatch):
    gate = evaluate.calibrate_gate(cohort())
    models = {"base20b": "gpt-oss-20b", "round1": "gpt-oss-20b-11.ft-round1",
              "round2": "gpt-oss-20b-11.ft-round2", "oss120b": "gpt-oss-120b", "frontier": "gpt-6-astra"}
    frozen = {"schema_version": 1, "task": "T78", "freeze_sha256": "f" * 64,
        "frozen_at": "2026-12-11T00:10:00Z", "packs": {"a-code": {"roles": {}}},
        "implementation_sha256": {"infer": infer.source_hash(infer.ROOT / "labs/round2/infer.py"),
                                  "evaluate": infer.source_hash(infer.ROOT / "labs/round2/evaluate.py")}}
    for role in report.ROLES:
        identity = {"deployment": "fsi-fixture-" + role, "model": {"name": models[role], "version": "fixture"},
            "created_at": "2026-12-11T00:00:00Z", "sku": {"name": "GlobalManagedCompute" if role == "base20b" else "GlobalStandard", "capacity": 1},
            "account_sha256": "a" * 64, "endpoint_sha256": "b" * 64, "tenant_sha256": "c" * 64}
        if role == "base20b":
            identity["managed_compute"] = {"accepted_at": "2026-12-11T00:01:00Z", "delete_by": "2026-12-11T02:00:00Z"}
        frozen["packs"]["a-code"]["roles"][role] = {"identity": identity,
            "request_options": {"max_completion_tokens": 8192, "temperature": 1, "reasoning_effort": "medium"},
            "gate": deepcopy(gate)}
    spec = {"schema_version": 1, "task": "T78", "pack": "a-code", "fixture": True,
            "captures": {r: {} for r in report.ROLES}}
    def save(relative, value):
        ref = put(tmp_path / relative, value)
        ref["path"] = relative
        return ref
    spec["freeze"] = save("evidence/round2/report-fixture-freeze.json", frozen)
    price = {"input_per_million": 1., "output_per_million": 2., "hosting_per_hour": .30,
             "source": "synthetic fixture rate; not a current tariff", "as_of": "2026-12-11", "status": "fixture"}
    def cell(role, split, *, source=None, empty_first=False, missing_usage=False):
        identity = frozen["packs"]["a-code"]["roles"][role]["identity"]
        options = frozen["packs"]["a-code"]["roles"][role]["request_options"]
        records, rows, envelopes = [], [], []
        count = evaluate.SIZES[split]
        charge = 0.
        accountant = CostBudget(tmp_path / "unused", price, 2.)
        for i in range(count):
            value = record(i, split=split)
            value["source_sha256"] = source or canonical_hash(split)
            value["id"] = split + "-" + value["id"]
            records.append(value)
            correct = role in {"oss120b", "frontier"} or (role == "round2" and split != "sealed-v2") or (role in {"round1", "round2"} and i % 2 == 0)
            samples = []
            for index in (0, 1):
                request = {**infer.request_contract(value, identity, options, index),
                    "freeze_sha256": frozen["freeze_sha256"], "incarnation_sha256": canonical_hash(identity),
                    "price_sha256": canonical_hash(price)}
                digest = canonical_hash(request)
                response = {"output": "" if empty_first and i == 0 and index == 0 else json.dumps({"code": "A" if correct else "B"}),
                    "error": None, "attempts": 1, "sdk_max_retries": 0, "_budget_attempt_id": "attempt-" + digest,
                    "prompt_tokens": None if missing_usage and i == 0 else 20, "completion_tokens": 10,
                    "total_tokens": None if missing_usage and i == 0 else 30, "latency_seconds": 1 + index,
                    "finish_reason": "stop", "request_id": "request-" + digest}
                envelope = {"contract": request, "request_sha256": digest, "response": response,
                    "response_sha256": canonical_hash(response), "captured_at": "2026-12-11T00:30:00Z"}
                envelopes.append(envelope)
                charge += accountant.actual(response, accountant.ceiling(request))
                samples.append({**response, "sample_id": digest, "sample_index": index,
                    "request_sha256": digest, "captured_at": envelope["captured_at"]})
            rows.append(evaluate.score_samples(value, samples, "code"))
        contract = {"schema_version": 1, "task": "T78", "pack": "a-code", "role": role, "split": split,
            "fixture": spec["fixture"], "freeze_sha256": frozen["freeze_sha256"], "identity": identity, "options": options,
            "gate_sha256": gate["sha256"], "n": count, "samples_per_item": 2, "sdk_max_retries": 0,
            "implementation_sha256": frozen["implementation_sha256"], "source_sha256": records[0]["source_sha256"],
            "records_sha256": canonical_hash(records), "price": price}
        saved = {"complete": True, "selection_eligible": False, "contract": contract,
            "contract_sha256": canonical_hash(contract), "rows": rows, "rows_sha256": canonical_hash(rows),
            "summary": {"intentionally_untrusted": True}, "budget": {"limit_usd": 2., "charged_or_reserved_usd": charge,
                "attempts": 2 * count, "sdk_max_retries": 0, "pending_reservations": 0}}
        prefix = f"outputs/round2/report-fixture/{role}/{split}"
        spec["captures"][role][split] = {
            "capture": save(prefix + "/capture.json", saved),
            "response_archive": save(prefix + "/archive.json", {"schema_version": 1,
                "capture_contract_sha256": canonical_hash(contract), "envelopes": envelopes})}
    for role in report.ROLES:
        for split in report.SPLITS:
            cell(role, split)
    spec_path = "evidence/round2/report-fixture-spec.json"
    def refresh():
        save(spec_path, spec)
    refresh()
    monkeypatch.setattr(report.freeze_eval, "check", lambda *a, **k: deepcopy(frozen))
    monkeypatch.setattr(report.evaluate, "load_records", lambda *a, **k: pytest.fail("Report must not read a dataset"))
    def mutate(role, split, part, fn):
        ref = spec["captures"][role][split][part]
        value = json.loads((tmp_path / ref["path"]).read_text())
        fn(value)
        spec["captures"][role][split][part] = save(ref["path"], value)
        refresh()
    return SimpleNamespace(root=tmp_path, spec=spec, spec_path=spec_path, frozen=frozen,
        refresh=refresh, save=save, cell=cell, mutate=mutate, price=price)


def build(world):
    return report.build(world.spec_path, root=world.root, resamples=30)


def test_rescores_all15_cells_and_does_not_headline_synthetic_gain(world):
    result = build(world)
    assert len(result["runs"]) == 5
    assert all(set(runs) == set(report.SPLITS) for runs in result["runs"].values())
    assert result["comparisons"]["round1"]["test"]["accuracy"]["conclusion"] == "improvement"
    assert result["sealed_round2_vs_round1_conclusion"] == "no significant difference"
    assert "tuning effect not isolated" in result["comparisons"]["base20b"]["test"]["accuracy"]["conclusion"]
    text = report.markdown(result)
    assert "SYNTHETIC FIXTURE" in text
    assert "Round 2 versus round 1 on sealed-v2: **no significant difference**" in text
    assert "| Synthetic test (300) | Realistic (20) | Sealed-v2 (100) |" in text
    assert result["runs"]["round2"]["test"]["summary"]["accuracy"] == 1.
    assert set(result["comparisons"]) == set(report.REFERENCES)
    for reference in report.REFERENCES:
        for split in report.SPLITS:
            assert all(x["confidence"] == .95 for x in result["comparisons"][reference][split].values())
    for reference in ("oss120b", "frontier"):
        interval = result["comparisons"][reference]["sealed-v2"]["accuracy"]
        assert interval["difference"] == -.5
        assert interval["ci_high"] < 0
        assert interval["statistical_conclusion"] == "regression"
        assert interval["comparison_scope"] == "different-model observation"
        assert "tuning effect not isolated" in interval["conclusion"]
        assert "| " + report.NAMES[reference] + ": accuracy |" in text


def test_reports_token_cost_per_item_not_per_sample_and_latency(world):
    result = build(world)
    value = result["runs"]["round2"]["realistic"]["summary"]["telemetry"]
    assert value["items"] == 20 and value["requests"] == 40
    assert value["token_usd_per_1000_items"] == pytest.approx(.08)
    assert value["latency_p50_seconds"] == 1.5 and value["latency_p95_seconds"] == 2
    assert value["total_cost_status"].startswith("unavailable")
    cost = value["cost"]
    assert cost["status"] == "partial"
    assert cost["token_usd"] == pytest.approx(.0016)
    assert cost["token_usd_per_1000_items"] == pytest.approx(.08)
    assert all(cost[key] is None for key in (
        "hosting_usd", "hosting_hours", "hosting_amortization_items", "total_usd", "per_1000_items_usd"))


def test_empty_first_answer_remains_invalid_and_missing_usage_stays_unknown(world):
    world.cell("round2", "realistic", empty_first=True, missing_usage=True)
    world.refresh()
    value = build(world)["runs"]["round2"]["realistic"]["summary"]
    assert value["empty_n"] == value["invalid_n"] == 1
    assert value["accuracy"] == .95
    assert value["telemetry"]["token_usd_per_1000_items"] is None
    assert value["telemetry"]["cost"]["status"] == "unavailable"
    assert value["telemetry"]["cost"]["token_usd_per_1000_items"] is None
    assert value["telemetry"]["cost"]["total_usd"] is None
    assert value["telemetry"]["recorded_charge_or_retained_ceiling_usd"] > .0016


def test_real_capture_archive_feeds_complete_report_with_fake_client_only(world, monkeypatch):
    """Offline interface test, not live freeze/admission or model evidence.

    One full 20-item cell uses the actual capture, budget, archive and report
    code with a fake client. The other 14 required cells remain invented. The
    unmodified capture contract has no fixture flag, so the complete spec uses
    the measured schema and 2,000 draws inside this disposable test directory.
    Nothing is rendered or published as workshop results.
    """
    config = settings()
    role = world.frozen["packs"]["a-code"]["roles"]["round2"]
    role["identity"].update(
        account_sha256=hashlib.sha256(config.account_resource_id.encode()).hexdigest(),
        endpoint_sha256=canonical_hash(config.openai_endpoint),
        tenant_sha256=canonical_hash(config.tenant_id))
    world.spec["fixture"] = False
    world.spec["freeze"] = world.save(world.spec["freeze"]["path"], world.frozen)
    for name in report.ROLES:
        for split in report.SPLITS:
            world.cell(name, split)
    records = []
    for index in range(evaluate.SIZES["realistic"]):
        row = record(index, split="realistic")
        row.update(id="realistic-" + row["id"], source_sha256=canonical_hash("realistic"))
        records.append(row)
    recipe = world.save("evidence/round2/recipe.json", {"task": "T78", "held_out_unlock": False})
    world.save("evidence/round2/allowance.json", {
        "task": "T78", "inference_usd": 200, "recipe_sha256": recipe["sha256"]})
    world.save("outputs/round2/validation-allowance.json", {"task": "T78", "runs": {}})
    world.save("evidence/lab00/prices.json", {"prices": {"tuned": world.price}})
    monkeypatch.setattr(capture, "enabled", lambda: None)
    monkeypatch.setattr(capture.infer, "deployment_identity", lambda *a, **k: deepcopy(role["identity"]))
    monkeypatch.setattr(capture.evaluate, "load_records", lambda *a, **k: deepcopy(records))
    admitted = Mock()  # Unit-only no-op. Actual lifecycle admission is not under test.
    client = client_with(['{"code":"A"}'] * 40)
    client.max_retries = 0
    adapter = capture.FrozenServerlessCapture(
        root=world.root, freeze_path=world.spec["freeze"]["path"], pack="a-code",
        role="round2", split="realistic", settings=config, maximum_usd=2.,
        admit_dispatch=admitted, client=client,
        pacer=SimpleNamespace(acquire=Mock(return_value={"fixture": True})))
    with adapter:
        saved = adapter.run()
    assert saved["budget"]["attempts"] == 40 and saved["budget"]["pending_reservations"] == 0
    assert client.chat.completions.create.call_count == 40 and admitted.call_count == 80
    def reference(path):
        return {"path": path.relative_to(world.root).as_posix(),
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    world.spec["captures"]["round2"]["realistic"] = {
        "capture": reference(adapter.destination),
        "response_archive": reference(adapter.archive_destination)}
    world.refresh()
    monkeypatch.setattr(capture.evaluate, "load_records", lambda *a, **k: pytest.fail("Report must not read datasets"))
    result = report.build(world.spec_path, root=world.root, resamples=2000)
    assert sum(len(cells) for cells in result["runs"].values()) == 15
    measured_shape = result["runs"]["round2"]["realistic"]
    assert measured_shape["rows_sha256"] == saved["rows_sha256"]
    assert measured_shape["summary"]["accuracy"] == 1.
    assert measured_shape["summary"]["telemetry"]["recorded_charge_or_retained_ceiling_usd"] == pytest.approx(
        saved["budget"]["charged_or_reserved_usd"])
    assert set(result["comparisons"]) == set(report.REFERENCES)


def test_missing_comparator_cell_refuses_partial_report(world):
    del world.spec["captures"]["frontier"]["sealed-v2"]
    world.refresh()
    with pytest.raises(ValueError, match="all three"):
        build(world)


def test_changed_capture_bytes_fail_the_pinned_reference(world):
    path = world.root / world.spec["captures"]["round2"]["test"]["capture"]["path"]
    path.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="evidence bytes changed"):
        build(world)


def test_forged_score_fails_even_with_updated_file_and_rows_hash(world):
    def change(value):
        value["rows"][0]["correct"] = False
        value["rows_sha256"] = canonical_hash(value["rows"])
    world.mutate("round2", "realistic", "capture", change)
    with pytest.raises(ValueError, match="independent first-attempt rescoring"):
        build(world)


def test_altered_response_body_fails_archive_hash_check(world):
    def change(value):
        value["envelopes"][0]["response"]["output"] = ""
    world.mutate("round2", "realistic", "response_archive", change)
    with pytest.raises(ValueError, match="Saved response"):
        build(world)


def test_missing_sample_refuses_smaller_denominator(world):
    world.mutate("round2", "realistic", "response_archive", lambda v: v["envelopes"].pop())
    with pytest.raises(ValueError, match="archive is incomplete"):
        build(world)


def test_self_consistent_different_source_still_fails_pairing(world):
    world.cell("round1", "realistic", source="d" * 64)
    world.refresh()
    with pytest.raises(ValueError, match="Paired item, prompt, gold or source differs"):
        build(world)


def test_unfrozen_request_options_fail_before_comparison(world):
    def change(value):
        value["contract"]["options"]["max_completion_tokens"] = 4096
        value["contract_sha256"] = canonical_hash(value["contract"])
    world.mutate("round2", "realistic", "capture", change)
    with pytest.raises(ValueError, match="frozen model, settings or gate"):
        build(world)


def test_pending_or_falsified_cost_cannot_be_reported_as_complete(world):
    world.mutate("round2", "realistic", "capture", lambda v: v["budget"].update(charged_or_reserved_usd=0))
    with pytest.raises(ValueError, match="Recorded cost"):
        build(world)


def test_private_and_dataset_paths_are_never_read(world):
    world.spec["captures"]["round2"]["realistic"]["capture"]["path"] = "data/packs/a-code/realistic.json"
    world.refresh()
    with pytest.raises(ValueError, match="never dataset paths"):
        build(world)


def test_render_is_fixture_labelled_preserves_round1_and_is_idempotent(world):
    old = world.root / "evidence/lab02/trackA/scorecard.md"
    old.parent.mkdir(parents=True)
    old.write_text("Original round1 unchanged", encoding="utf-8")
    receipt = report.render(world.spec_path, root=world.root, resamples=30)
    output = world.root / receipt["output"]
    assert receipt["fixture"] and receipt["output"] == "outputs/round2/report-fixtures/a-code"
    assert (output / "charts/primary.png").read_bytes().startswith(b"\x89PNG")
    page = (output / "scorecard.html").read_text(encoding="utf-8")
    assert "SYNTHETIC FIXTURE" in page and "<table>" in page and "lang='en'" in page
    assert "alt=\"All five model scores on all three sets\"" in page
    assert old.read_text() == "Original round1 unchanged"
    before = {p.relative_to(output).as_posix(): p.read_bytes() for p in output.rglob("*") if p.is_file()}
    assert report.render(world.spec_path, root=world.root, resamples=30) == receipt
    assert before == {p.relative_to(output).as_posix(): p.read_bytes() for p in output.rglob("*") if p.is_file()}
    print("Synthetic report fixture:", output, flush=True)
