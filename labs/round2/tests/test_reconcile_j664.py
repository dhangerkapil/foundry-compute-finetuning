"""Forensic reconciliation tests use only invented validation requests."""
from copy import deepcopy
import json

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.lab01.evaluate import CostBudget
from labs.round2 import infer, reconcile_j664 as r
from labs.round2.tests.test_infer import client_with, identity, records


@pytest.fixture
def case(tmp_path, monkeypatch):
    rows = records()
    for row in rows:
        row["pack"] = "b-code"
    for kind, filename in r.ARCHIVES.items():
        target = tmp_path / "evidence/round2/reconciliation" / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((r.ROOT / "evidence/round2/reconciliation" / filename).read_bytes())
        target = tmp_path / "labs/round2" / (kind + ".py")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((r.ROOT / "labs/round2" / (kind + ".py")).read_bytes())
    directory, _, allowance_path = r.paths(tmp_path)
    options = {"reasoning_effort": "medium", "max_completion_tokens": 4096, "temperature": 1.0}
    provenance = identity()
    price = {"input_per_million": .07, "output_per_million": .3}
    contract = {"schema_version": 1, "pack": r.PACK, "key": r.KEY, "split": "val", "variant": "round2",
                "n": 200, "limit": None, "samples_per_item": 1, "sdk_max_retries": 0,
                "source_sha256": rows[0]["source_sha256"], "records_sha256": canonical_hash(rows),
                "options": options, "identity": provenance, "price": price,
                "implementation_sha256": deepcopy(r.OLD_SOURCES)}
    client = client_with(['{"code":"A"}'] * 11)
    with CostBudget(directory, price, 1.) as budget:
        for row in rows[:11]:
            infer.sample_once(row, 0, provenance, options, directory, client, budget)
        target = infer.request_contract(rows[11], provenance, options, 0)
        attempt = budget.reserve(target)
    monkeypatch.setattr(r, "ATTEMPT", attempt)
    monkeypatch.setattr(r, "REQUEST", canonical_hash(target))
    (directory / "contract.json").write_bytes(r.json_bytes(contract))
    allowance_path.write_bytes(r.json_bytes({"task": "T78", "runs": {
        r.RUN: {"contract_sha256": canonical_hash(contract), "status": "reserved", "reserved_or_charged_usd": 1., "at": "fixture"},
        "a-extract/ongoing": {"contract_sha256": "untouched", "reserved_or_charged_usd": .5, "status": "reserved"}}}))
    monkeypatch.setattr(infer, "enabled", lambda: None)
    return tmp_path, rows, directory, allowance_path


def all_bytes(root):
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


def test_audit_is_read_only_and_preserves_every_capture(case):
    root, rows, _, _ = case
    before = all_bytes(root)
    plan = r.build_plan(root, records=rows)[0]
    assert plan["response_n"] == 11 and plan["not_sent_attempt_id"] == r.ATTEMPT
    assert all_bytes(root) == before


def test_apply_changes_only_approved_fields_preserves_other_run_and_is_idempotent(case):
    root, rows, directory, allowance_path = case
    old_contract = infer.read(directory / "contract.json")
    old_budget = infer.read(directory / "budget.json")
    captures = {p.as_posix(): p.read_bytes() for area in ("responses", "pending") for p in (directory / area).glob("*.json")}
    plan = r.build_plan(root, records=rows)[0]
    # An independent run may settle between our audit and apply.
    allowance = infer.read(allowance_path)
    allowance["runs"]["a-extract/ongoing"].update(status="complete", reserved_or_charged_usd=.1)
    allowance_path.write_bytes(r.json_bytes(allowance))
    reviewed = canonical_hash(plan)
    assert r.apply(reviewed, root, records=rows)["response_n_preserved"] == 11
    current = infer.read(directory / "contract.json")
    assert {k: v for k, v in current.items() if k != "implementation_sha256"} == {
        k: v for k, v in old_contract.items() if k != "implementation_sha256"}
    budget = infer.read(directory / "budget.json")
    changed = [a for a, b in zip(budget["attempts"], old_budget["attempts"], strict=True) if a != b]
    assert len(changed) == 1 and changed[0]["id"] == r.ATTEMPT and changed[0]["status"] == "not_sent"
    assert changed[0]["charged_usd"] == 0
    assert infer.read(allowance_path)["runs"]["a-extract/ongoing"] == allowance["runs"]["a-extract/ongoing"]
    assert all(__import__("pathlib").Path(p).read_bytes() == value for p, value in captures.items())
    after = all_bytes(root)
    r.apply(reviewed, root, records=rows)
    assert all_bytes(root) == after


def test_apply_refuses_unreviewed_digest_without_mutating_receipts(case):
    root, rows, directory, _ = case
    before = (directory / "budget.json").read_bytes(), (directory / "contract.json").read_bytes()
    with pytest.raises(ValueError, match="explicitly reviewed digest"):
        r.apply("not-reviewed", root, records=rows)
    assert ((directory / "budget.json").read_bytes(), (directory / "contract.json").read_bytes()) == before
    assert not r.paths(root)[1].exists()


def test_pending_unknown_dispatch_is_never_released(case):
    root, rows, directory, _ = case
    (directory / "pending" / (r.REQUEST + ".json")).write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="no unresolved pending"):
        r.build_plan(root, records=rows)


def test_changed_output_is_not_accepted_even_if_request_is_unchanged(case):
    root, rows, directory, _ = case
    path = next((directory / "responses").glob("*.json"))
    envelope = infer.read(path)
    envelope["response"]["output"] = '{"code":"B"}'
    path.write_bytes(r.json_bytes(envelope))
    with pytest.raises(ValueError, match="Saved response bytes"):
        r.build_plan(root, records=rows)


def test_changed_options_or_source_refuses_reconciliation(case):
    root, rows, directory, _ = case
    path = directory / "contract.json"
    contract = infer.read(path)
    contract["options"]["max_completion_tokens"] = 8192
    path.write_bytes(r.json_bytes(contract))
    with pytest.raises(ValueError, match="Request options changed"):
        r.build_plan(root, records=rows)


def test_interrupted_apply_can_finish_only_its_exact_prepared_transition(case, monkeypatch):
    root, rows, directory, _ = case
    reviewed = canonical_hash(r.build_plan(root, records=rows)[0])
    original = r.replace_json
    def interrupt(path, value):
        if path.name == "contract.json":
            raise RuntimeError("simulated interruption after budget and allowance")
        original(path, value)
    monkeypatch.setattr(r, "replace_json", interrupt)
    with pytest.raises(RuntimeError, match="simulated interruption"):
        r.apply(reviewed, root, records=rows)
    assert infer.read(directory / "budget.json")["attempts"][-1]["status"] == "not_sent"
    assert infer.read(directory / "contract.json")["implementation_sha256"] == r.OLD_SOURCES
    monkeypatch.setattr(r, "replace_json", original)
    assert r.apply(reviewed, root, records=rows)["status"] == "applied"
