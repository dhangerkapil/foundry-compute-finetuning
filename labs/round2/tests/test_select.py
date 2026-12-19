"""Selection/admission checks use invented validation records and no cloud calls."""
from copy import deepcopy
import inspect
import json
from types import SimpleNamespace

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round2 import evaluate, run, select
from labs.round2.tests.test_run import world  # Reuse the isolated in-memory service fixture.


@pytest.fixture
def grid(world, monkeypatch):
    records = {}
    loads = []
    for pack in run.PILOTS:
        records[pack] = [{
            "id": f"{pack}-val-{i:03}", "pack": pack, "split": "val", "variant": "round2",
            "source_sha256": f"fixture-source-{pack}", "subtask": "fixture", "difficulty": "fixture",
            "messages": [{"role": "system", "content": "Return a JSON code."},
                         {"role": "user", "content": f"Invented validation document {i}."}],
            "input": f"Invented validation document {i}.", "gold": {"code": "A"},
            "schema": {"type": "object", "properties": {"code": {"enum": ["A", "B"]}},
                       "required": ["code"], "additionalProperties": False},
        } for i in range(200)]

    def load_records(pack, split, variant="round2", *, root):
        assert root == world.root and split == "val" and variant == "round2"
        assert pack in run.PILOTS
        loads.append((pack, split, variant))
        return deepcopy(records[pack])

    monkeypatch.setattr(evaluate, "load_records", load_records)
    production_build = select.build
    assert inspect.signature(production_build).parameters["resamples"].default == 2000

    def fast_build(*, root=world.root):
        return production_build(root=root, resamples=20)

    # Exercise the real writer/check/submit chain, with only bootstrap work reduced.
    monkeypatch.setattr(select, "build", fast_build)
    captures = {}
    for pack in run.PILOTS:
        for epochs in world.spec["epochs"]:
            cid = run.candidate_id(pack, epochs)
            folder = run.PUBLIC / "training" / cid
            admission = {
                "candidate_id": cid, "pack": pack,
                "recipe_sha256": run.hash_file(run.PUBLIC / "recipe.json"),
                "account_sha256": run.account_hash(world.settings),
                "hyperparameters": {"n_epochs": epochs, "learning_rate_multiplier": .3},
                "training_file": f"train-{pack}", "validation_file": f"val-{pack}",
                "response": {"id": f"job-{cid}", "model": "gpt-oss-20b-11"},
            }
            run.save(folder / "submit.json", admission)
            run.save(folder / "status.json", {
                "id": f"job-{cid}", "status": "succeeded", "model": "gpt-oss-20b-11", "training_file": f"train-{pack}",
                "validation_file": f"val-{pack}", "fine_tuned_model": f"model-{cid}",
            })
            for options in world.spec["request_candidates"]:
                key = f"{cid}-{options['reasoning_effort']}-8192"
                contract = {
                    "schema_version": 1, "key": key, "pack": pack, "split": "val", "variant": "round2",
                    "options": options, "samples_per_item": 1, "limit": None, "n": 200,
                    "source_sha256": records[pack][0]["source_sha256"],
                    "records_sha256": canonical_hash(records[pack]),
                    "identity": {"model": {"name": f"model-{cid}"},
                                 "account_sha256": run.account_hash(world.settings)},
                }
                rows = [{**deepcopy(record), "samples": [{"sample_id": f"{key}-{record['id']}",
                          "output": json.dumps(record["gold"])}]} for record in records[pack]]
                path = run.PUBLIC / pack / "validation" / (key + ".json")
                run.save(path, {"contract": contract, "contract_sha256": canonical_hash(contract),
                               "complete": True, "selection_eligible": True,
                               "rows": rows, "rows_sha256": canonical_hash(rows)})
                captures[(pack, epochs, options["reasoning_effort"])] = path
    return SimpleNamespace(**vars(world), records=records, loads=loads, captures=captures)


def first_capture(grid):
    return grid.captures[("a-extract", 1, "medium")]


def test_complete_grid_writes_exact_two_tracks_and_all_runs(grid):
    result = select.write(root=grid.root)
    assert result["status"] == "selected"
    assert set(result["tracks"]) == {"a", "b"}
    assert set(result["reports"]) == set(run.PILOTS)
    assert len(result["validation_inputs"]) == 12
    for track, pilot in (("a", "a-extract"), ("b", "b-code")):
        chosen = result["tracks"][track]
        assert chosen["pack"] == pilot and chosen["epochs"] == 1
        assert chosen["request_options"]["reasoning_effort"] == "medium"
        assert chosen["validation_n"] == 200 and chosen["invalid_n"] == 0
        assert len(result["reports"][pilot]["runs"]) == 6
        assert {(r["epochs"], r["request_options"]["reasoning_effort"])
                for r in result["reports"][pilot]["runs"]} == {
                    (ep, effort) for ep in (1, 2, 3) for effort in ("medium", "high")}
    select.check(result, root=grid.root)
    assert select.write(root=grid.root) == result
    assert grid.loads and all(split == "val" for _, split, _ in grid.loads)


@pytest.mark.parametrize("pack", ["a-code", "b-extract"])
def test_writer_receipt_is_accepted_by_actual_final_admission(grid, pack):
    selection = select.write(root=grid.root)
    chosen = selection["tracks"][pack[0]]
    result = run.submit(grid.settings, pack, chosen["epochs"])
    assert result["id"] == "ftjob-1"
    assert len(grid.service.uploads) == 2 and len(grid.service.submissions) == 1
    assert grid.service.submissions[0]["method"]["supervised"]["hyperparameters"] == {
        "n_epochs": chosen["epochs"], "learning_rate_multiplier": chosen["learning_rate_multiplier"]}


@pytest.mark.parametrize("field,value", [
    ("epochs", 2), ("learning_rate_multiplier", .1), ("validation_n", 199),
    ("invalid_n", 2), ("eligible", False), ("validation_file_sha256", "changed"),
    ("validation_path", "outside/validation.json"),
    ("request_options", {"reasoning_effort": "low", "max_completion_tokens": 8192, "temperature": 1}),
])
def test_hand_edited_selection_is_rejected_before_upload_even_if_rehashed(grid, field, value):
    selection = select.write(root=grid.root)
    selection["tracks"]["a"][field] = value
    selection["selection_sha256"] = canonical_hash({k: v for k, v in selection.items() if k != "selection_sha256"})
    run.save(run.PUBLIC / "selection.json", selection)
    with pytest.raises(ValueError, match="reproducible validation-only writer"):
        run.submit(grid.settings, "a-code", 1)
    assert not grid.service.uploads and not grid.service.submissions


@pytest.mark.parametrize("field,value", [
    ("pack", "b-code"), ("split", "test"), ("variant", "round2-c"),
    ("key", "another-candidate"), ("n", 199), ("source_sha256", "another-source"),
    ("records_sha256", "another-data-hash"), ("samples_per_item", 2), ("limit", 200),
    ("options", {"reasoning_effort": "high", "max_completion_tokens": 8192, "temperature": 1}),
    ("identity", {"model": {"name": "another-model"}, "account_sha256": "another-account"}),
])
def test_rehashed_contract_mismatches_are_rejected(grid, field, value):
    path = first_capture(grid)
    captured = run.read(path)
    captured["contract"][field] = value
    captured["contract_sha256"] = canonical_hash(captured["contract"])
    run.save(path, captured)
    with pytest.raises(ValueError, match="incomplete, changed, or belongs"):
        select.build(root=grid.root)


@pytest.mark.parametrize("field,value", [
    ("complete", False), ("selection_eligible", False),
    ("contract_sha256", "wrong"), ("rows_sha256", "wrong"),
])
def test_capture_header_and_artifact_hashes_are_enforced(grid, field, value):
    path = first_capture(grid)
    captured = run.read(path)
    captured[field] = value
    run.save(path, captured)
    with pytest.raises(ValueError, match="incomplete, changed, or belongs"):
        select.build(root=grid.root)


@pytest.mark.parametrize("field,value", [
    ("input", "altered document"), ("gold", {"code": "B"}),
    ("messages", [{"role": "user", "content": "altered prompt"}]),
    ("schema", {"type": "object"}), ("source_sha256", "altered-source"),
])
def test_rehashed_row_cannot_change_validation_data(grid, field, value):
    path = first_capture(grid)
    captured = run.read(path)
    captured["rows"][0][field] = value
    captured["rows_sha256"] = canonical_hash(captured["rows"])
    run.save(path, captured)
    with pytest.raises(ValueError, match="approved validation record"):
        select.build(root=grid.root)


@pytest.mark.parametrize("change", ["duplicate", "missing", "unknown", "extra_sample"])
def test_row_coverage_and_first_attempt_sample_count_are_enforced(grid, change):
    path = first_capture(grid)
    captured = run.read(path)
    if change == "duplicate":
        captured["rows"][0] = deepcopy(captured["rows"][1])
    elif change == "missing":
        captured["rows"].pop()
    elif change == "unknown":
        captured["rows"][0]["id"] = "unknown-validation-id"
    else:
        captured["rows"][0]["samples"].append({"sample_id": "second", "output": '{"code":"A"}'})
    captured["rows_sha256"] = canonical_hash(captured["rows"])
    run.save(path, captured)
    with pytest.raises(ValueError, match="exactly once|exactly one first-attempt"):
        select.build(root=grid.root)


@pytest.mark.parametrize("filename,field,value", [
    ("submit.json", "candidate_id", "a-extract-e2-lr03"),
    ("submit.json", "pack", "b-code"),
    ("submit.json", "hyperparameters", {"n_epochs": 2, "learning_rate_multiplier": .3}),
    ("submit.json", "recipe_sha256", "another-recipe"),
    ("status.json", "id", "another-job"),
    ("status.json", "model", "gpt-oss-20b"),
    ("status.json", "model", "gpt-oss-120b"),
    ("status.json", "training_file", "another-training-file"),
    ("status.json", "validation_file", "another-validation-file"),
])
def test_job_admission_identity_is_bound_to_declared_candidate(grid, filename, field, value):
    path = run.PUBLIC / "training/a-extract-e1-lr03" / filename
    receipt = run.read(path)
    receipt[field] = value
    run.save(path, receipt)
    with pytest.raises(ValueError, match="exact recipe/admission"):
        select.build(root=grid.root)


@pytest.mark.parametrize("model", [None, "gpt-oss-20b-12", "gpt-oss-120b"])
def test_matching_admission_and_status_cannot_admit_another_base_model(grid, model):
    folder = run.PUBLIC / "training/a-extract-e1-lr03"
    admission, status = run.read(folder / "submit.json"), run.read(folder / "status.json")
    admission["response"]["model"] = status["model"] = model
    run.save(folder / "submit.json", admission)
    run.save(folder / "status.json", status)
    with pytest.raises(ValueError, match="exact recipe/admission"):
        select.build(root=grid.root)


@pytest.mark.parametrize("status", ["cancelled", "canceled"])
def test_cancelled_training_is_an_operational_interruption_not_a_failed_candidate(grid, status):
    path = run.PUBLIC / "training/a-extract-e1-lr03/status.json"
    value = run.read(path)
    value["status"] = status
    run.save(path, value)
    with pytest.raises(ValueError, match="Operational training interruption"):
        select.build(root=grid.root)


@pytest.mark.parametrize("status", ["succeeded", "failed"])
def test_operational_cancellation_intent_blocks_selection_even_in_success_race(grid, status):
    folder = run.PUBLIC / "training/a-extract-e1-lr03"
    value = run.read(folder / "status.json")
    value["status"] = status
    run.save(folder / "status.json", value)
    run.save(folder / "operational-cancellation.json", {"kind": "training_deadline",
        "candidate_id": "a-extract-e1-lr03", "status": "dispatch_may_have_been_sent"})
    with pytest.raises(ValueError, match="Operational training cancellation"):
        select.build(root=grid.root)


def test_writer_refuses_to_replace_frozen_selection(grid):
    selection = select.write(root=grid.root)
    selection["status"] = "hand-edited"
    run.save(run.PUBLIC / "selection.json", selection)
    with pytest.raises(ValueError, match="overwrite frozen selection"):
        select.write(root=grid.root)
    assert run.read(run.PUBLIC / "selection.json") == selection


def test_changed_raw_capture_invalidates_final_admission_before_upload(grid):
    select.write(root=grid.root)
    path = first_capture(grid)
    captured = run.read(path)
    captured["rows"][0]["samples"][0]["output"] = ""
    captured["rows_sha256"] = canonical_hash(captured["rows"])
    run.save(path, captured)
    with pytest.raises(ValueError, match="reproducible validation-only writer"):
        run.submit(grid.settings, "a-code", 1)
    assert not grid.service.uploads and not grid.service.submissions


def test_selection_waits_for_complete_grid_and_retains_failed_runs(grid):
    path = run.PUBLIC / "training/a-extract-e1-lr03/status.json"
    receipt = run.read(path)
    receipt["status"] = "running"
    run.save(path, receipt)
    with pytest.raises(ValueError, match="waits for every predeclared"):
        select.build(root=grid.root)
    receipt["status"] = "failed"
    run.save(path, receipt)
    selection = select.build(root=grid.root)
    reports = selection["reports"]["a-extract"]["runs"]
    assert len(reports) == 6
    assert len([r for r in reports if r["status"] == "failed" and not r["eligible"]]) == 2
    assert selection["tracks"]["a"]["epochs"] == 2
