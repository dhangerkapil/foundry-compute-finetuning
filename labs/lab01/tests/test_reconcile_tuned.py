"""Offline integrity and accounting checks. Fixtures never contact a service."""
from copy import deepcopy
from decimal import Decimal
import hashlib
import json

import pytest

from fsi_ft.evaluate import canonical_hash, summarize_telemetry
from labs.lab01 import reconcile_tuned as rt


PRICE = {"input_per_million": .07, "output_per_million": .30, "training_per_million": 3.6,
         "hosting_per_hour": .30, "source": "https://azure.microsoft.com/en-us/pricing/details/azure-openai/",
         "as_of": "2026-12-10"}


@pytest.fixture
def bundle():
    contract = {"deployment": "fsi-fixture", "model_id": "fixture-tuned", "model_version": "UNREPORTED",
                "incarnation_sha256": "fixture-incarnation", "endpoint_sha256": "fixture-endpoint",
                "options": {"max_completion_tokens": 4096}}
    rows, envelopes, attempts = [], {}, []
    for index, category in enumerate(("known", "error", "unknown")):
        messages = [{"role": "user", "content": f"Fixture {index}"}]
        request = {**deepcopy(contract), "messages": messages, "route": "openai/v1"}
        digest = canonical_hash(request)
        response = {"output": "{}", "prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 150,
                    "latency_seconds": .1, "_budget_attempt_id": f"attempt-{index}"}
        if category in {"error", "unknown"}:
            response.update(prompt_tokens=None, completion_tokens=None, total_tokens=None)
        if category == "error":
            response.update(output="", error={"kind": "generated_output_parser_error"}, latency_seconds=None)
        envelopes[digest] = {"contract": request, "response": response, "captured_at": "fixture-at"}
        rows.append({"id": category, "split": "test" if index < 2 else "realistic", "messages": messages,
                     "request_sha256": digest, "captured_at": "fixture-at", **response})
        ceiling = rt.reservation(request, PRICE)
        known = rt.usage_cost(response, PRICE)
        attempts.append({"id": response["_budget_attempt_id"], "request_sha256": digest,
                         "reserved_usd": float(ceiling), "charged_usd": float(known if known is not None else ceiling),
                         "status": "error_response_saved" if category == "error" else "response_saved"})
    # A previous attempt has no saved usage. Its later successful request is
    # represented separately, so the earlier full ceiling cannot disappear.
    attempts.append({**attempts[0], "id": "earlier-429", "status": "reserved_before_dispatch",
                     "charged_usd": attempts[0]["reserved_usd"]})
    return rows, envelopes, {"rates": {key: PRICE[key] for key in ("input_per_million", "output_per_million")},
                              "limit_usd": 2.5, "attempts": attempts}, contract


def reconcile(bundle):
    rows, envelopes, ledger, contract = bundle
    return rt.reconcile_ledger(rows, envelopes, ledger, PRICE, contract)


def test_known_error_unknown_and_unresolved_costs_stay_separate(bundle):
    result = reconcile(bundle)
    attempts = bundle[2]["attempts"]
    assert result["successful_inference_estimate_usd"] == pytest.approx(.000022)
    assert result["saved_error_reservations_usd"] == attempts[1]["reserved_usd"]
    assert result["saved_unknown_usage_reservations_usd"] == attempts[2]["reserved_usd"]
    assert result["unresolved_attempt_reservations_usd"] == attempts[3]["reserved_usd"]
    assert result["charged_or_reserved_usd"] == pytest.approx(sum(a["charged_usd"] for a in attempts))
    assert result["attempts"] == 4
    assert result["by_split"]["test"]["rows"] == 2
    assert result["by_split"]["test"]["prompt_tokens"] == 100
    assert result["by_split"]["test"]["successful_usage_observations"] == 1
    assert result["by_split"]["test"]["saved_errors"] == 1
    assert result["by_split"]["realistic"]["saved_unknown_usage"] == 1


def test_reconciliation_does_not_mutate_inputs(bundle):
    before = deepcopy(bundle)
    reconcile(bundle)
    assert bundle == before


def test_reconstructed_errors_are_disclosed_with_hashed_basis(bundle):
    row = bundle[0][1]
    digest = row["request_sha256"]
    bundle[1][digest]["reconstruction"] = {"basis": "fixture unmatched durable reservation", "source_sha256": "fixture-sha"}
    result = reconcile(bundle)
    assert result["reconstructed_saved_responses"] == 1
    assert result["by_split"]["test"]["reconstructed_responses"] == 1
    assert result["reconstruction_basis_sha256"][digest] == canonical_hash({
        "envelope": bundle[1][digest]["reconstruction"], "response": None})
    assert result["saved_error_reservations_usd"] == bundle[2]["attempts"][1]["reserved_usd"]


@pytest.mark.parametrize("status", ["response_saved", "error_response_saved"])
def test_duplicate_settlement_rejected_even_with_unique_attempt_id(bundle, status):
    index = 0 if status == "response_saved" else 1
    duplicate = {**bundle[2]["attempts"][index], "id": "duplicate"}
    bundle[2]["attempts"].append(duplicate)
    with pytest.raises(ValueError, match="duplicate settled"):
        reconcile(bundle)


def test_duplicate_attempt_ids_rejected(bundle):
    bundle[2]["attempts"][3]["id"] = bundle[2]["attempts"][0]["id"]
    with pytest.raises(ValueError, match="IDs must be unique"):
        reconcile(bundle)


def test_swapped_request_attempt_ids_rejected(bundle):
    bundle[2]["attempts"][0]["id"], bundle[2]["attempts"][1]["id"] = "attempt-1", "attempt-0"
    with pytest.raises(ValueError, match="attempt identities"):
        reconcile(bundle)


@pytest.mark.parametrize("index", [1, 2, 3])
def test_unknown_usage_and_error_reservations_cannot_be_released(bundle, index):
    bundle[2]["attempts"][index]["charged_usd"] = 0
    with pytest.raises(ValueError, match="retain"):
        reconcile(bundle)


def test_error_with_accidental_zero_usage_still_retains_ceiling(bundle):
    row = bundle[0][1]
    envelope = bundle[1][row["request_sha256"]]
    for key in rt.USAGE_KEYS:
        row[key] = envelope["response"][key] = 0
    result = reconcile(bundle)
    assert result["saved_error_reservations_usd"] == bundle[2]["attempts"][1]["reserved_usd"]
    assert result["by_split"]["test"]["successful_usage_observations"] == 1


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -.01, True, "0.01"])
def test_invalid_charges_rejected(bundle, value):
    bundle[2]["attempts"][0]["charged_usd"] = value
    with pytest.raises(ValueError, match="Invalid"):
        reconcile(bundle)


def test_rate_drift_rejected(bundle):
    bundle[2]["rates"]["input_per_million"] = .08
    with pytest.raises(ValueError, match="rate card differ"):
        reconcile(bundle)


def test_original_reservation_recomputed_from_request(bundle):
    bundle[2]["attempts"][1]["reserved_usd"] *= 2
    with pytest.raises(ValueError, match="changed request reservation"):
        reconcile(bundle)


def test_response_not_in_run_rejected(bundle):
    bundle[0].pop()
    with pytest.raises(ValueError, match="match exactly"):
        reconcile(bundle)


def test_row_cannot_change_output_or_usage(bundle):
    bundle[0][0]["output"] = '{"changed":true}'
    with pytest.raises(ValueError, match="differs from its saved response"):
        reconcile(bundle)


def test_saved_response_cannot_remain_unsettled(bundle):
    bundle[2]["attempts"][0]["status"] = "reserved_before_dispatch"
    bundle[2]["attempts"][0]["charged_usd"] = bundle[2]["attempts"][0]["reserved_usd"]
    with pytest.raises(ValueError, match="cannot own a saved response"):
        reconcile(bundle)


def test_unknown_usage_cannot_claim_settled_measured_cost(bundle):
    bundle[2]["attempts"][2]["charged_usd"] = .0001
    with pytest.raises(ValueError, match="full reservation"):
        reconcile(bundle)


def test_missing_settled_attempt_rejected(bundle):
    bundle[2]["attempts"].pop(1)
    with pytest.raises(ValueError, match="exactly one settled"):
        reconcile(bundle)


def test_usage_total_must_match():
    with pytest.raises(ValueError, match="Total usage"):
        rt.usage_cost({"prompt_tokens": 1, "completion_tokens": 2, "total_tokens": 4}, PRICE)


def test_partial_usage_is_unknown_and_invalid_values_rejected():
    assert rt.usage_cost({"prompt_tokens": 1, "completion_tokens": None, "total_tokens": None}, PRICE) is None
    with pytest.raises(ValueError, match="nonnegative integers"):
        rt.usage_cost({"prompt_tokens": True, "completion_tokens": 2, "total_tokens": 3}, PRICE)


def test_known_usage_with_absent_total_is_priced_and_total_is_labelled_derived(bundle):
    row = bundle[0][0]
    row["total_tokens"] = bundle[1][row["request_sha256"]]["response"]["total_tokens"] = None
    result = reconcile(bundle)
    assert result["successful_inference_estimate_usd"] == pytest.approx(.000022)
    assert result["by_split"]["test"]["total_tokens"] == 150
    assert result["by_split"]["test"]["derived_total_observations"] == 1
    assert result["by_split"]["test"]["successful_usage_observations"] == 1


@pytest.mark.parametrize("content", ["Short", "Unicode: \u20ac\u2603", "\\\"quoted\\\"\\n" * 500])
def test_independent_ceiling_matches_current_guard_without_ledger_mutation(tmp_path, content):
    request = {"messages": [{"role": "user", "content": content}], "options": {"max_completion_tokens": 4096}}
    budget = rt.ev.CostBudget(tmp_path, PRICE, 2.5)
    assert float(rt.reservation(request, PRICE)) == pytest.approx(budget.ceiling(request), abs=1e-12)
    assert list(tmp_path.iterdir()) == []


def test_source_snapshot_rejects_changed_bytes_and_membership(tmp_path):
    path = tmp_path / "responses" / "one.json"
    path.parent.mkdir()
    path.write_text('{"a":1}', encoding="utf-8")
    sources = rt.Sources(tmp_path)
    assert sources.responses(path.parent) == {"one": {"a": 1}}
    assert sources.hashes["responses/one.json"] == hashlib.sha256(path.read_bytes()).hexdigest()
    sources.verify()
    path.write_text('{"a":2}', encoding="utf-8")
    with pytest.raises(ValueError, match="Source changed"):
        sources.verify()
    path.write_text('{"a":1}', encoding="utf-8")
    (path.parent / "two.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="membership changed"):
        sources.verify()


@pytest.fixture
def proof():
    job, model, account = "ftjob-fixture", "fixture-tuned", "account-sha"
    submit = {"pack": "a-extract", "account_sha256": account, "data_manifest_sha256": "manifest-sha",
              "training_file": "train", "validation_file": "val", "requested_training_type": "global",
              "requested_hyperparameters": {"n_epochs": 1},
              "response": {"id": job, "model": "base-11", "training_file": "train", "validation_file": "val"}}
    status = {"id": job, "status": "succeeded", "fine_tuned_model": model, "model": "base-11",
              "training_file": "train", "validation_file": "val", "trained_tokens": 900,
              "metadata": {"base_model": "gpt-oss-20b", "model_version": "11"},
              "trainingType": "globalStandard", "hyperparameters": {"n_epochs": 1}}
    summary = {"job_id": job, "status": "succeeded", "model": "base-11", "fine_tuned_model": model,
               "model_id": model, "model_version": "UNREPORTED", "base_model_version": "11",
               "billed_training_tokens": 1000, "trained_tokens": 900,
               "requested_training_type": "global", "requested_hyperparameters": {"n_epochs": 1},
               "training_type": "globalStandard", "hyperparameters": {"n_epochs": 1},
               "rate_as_of": PRICE["as_of"], "price_source": PRICE["source"], "rate_usd_per_million": 3.6,
               "training_cost_estimate_usd": .0036}
    deployment = {"name": "fsi-fixture", "job_id": job, "account_sha256": account,
                  "deployment": {"name": "fsi-fixture", "properties": {"model": {"name": model}, "provisioningState": "Succeeded"},
                                 "systemData": {"createdAt": "2026-12-11T12:00:00Z"}, "sku": {"name": "GlobalStandard", "capacity": 100}}}
    readiness = {"name": "fsi-fixture", "job_id": job, "fine_tuned_model": model, "at": "2026-12-11T12:01:00Z",
                 "smoke": {"output": "READY.", "prompt_tokens": 71, "completion_tokens": 44, "total_tokens": 115}}
    contract = {"pack": "a-extract", "serving": "serverless", "deployment": "fsi-fixture", "model_id": model,
                "model_version": "UNREPORTED", "base_model_id": "gpt-oss-20b", "base_model_version": "11",
                "endpoint_sha256": "endpoint-sha", "incarnation_sha256": canonical_hash(account + ":2026-12-11T12:00:00Z")}
    return [submit, status, summary, [{"message": "Training tokens billed: 1000"}], deployment, readiness, contract]


def reconcile_proof(proof):
    return rt.provenance(*proof, PRICE, pack="a-extract", account_sha256="account-sha",
                         endpoint_sha256="endpoint-sha", manifest_sha256="manifest-sha")


def test_training_smoke_and_hosting_are_distinct(proof):
    result = reconcile_proof(proof)
    assert result["training"]["estimate_usd"] == .0036
    assert result["training"]["billed_tokens"] == 1000
    assert result["training"]["trained_tokens"] == 900
    assert result["readiness_smoke"]["estimate_usd"] == pytest.approx(.00001817)
    assert result["hosting_scenario"]["estimate_usd"] == 7.2
    assert result["hosting_scenario"]["status"] == "PLANNED_WINDOW_NOT_OBSERVED_SPEND"


@pytest.mark.parametrize("mutation,match", [
    (lambda p: p[3].clear(), "billed-token event"),
    (lambda p: p[3].append(p[3][0].copy()), "billed-token event"),
    (lambda p: p[2].update(billed_training_tokens=900), "billed-token event"),
    (lambda p: p[2].update(rate_as_of="2026-12-09"), "rates, estimate"),
    (lambda p: p[4]["deployment"]["systemData"].update(createdAt="2026-12-11T11:59:00Z"), "incarnation"),
    (lambda p: p[5].update(job_id="other-job"), "one successful job"),
    (lambda p: p[5].update(fine_tuned_model="other-model"), "artifact identities"),
    (lambda p: p[5].update(at="2026-12-11T11:59:00Z"), "predates"),
    (lambda p: p[5]["smoke"].update(prompt_tokens=None), "known usage"),
    (lambda p: p[0].update(account_sha256="other-account"), "another account"),
    (lambda p: p[0].update(data_manifest_sha256="changed"), "frozen pack"),
    (lambda p: p[1].update(training_file="other-file"), "file identities"),
    (lambda p: p[1]["hyperparameters"].update(n_epochs=2), "predeclared"),
])
def test_provenance_drift_rejected(proof, mutation, match):
    mutation(proof)
    with pytest.raises(ValueError, match=match):
        reconcile_proof(proof)


def test_partial_coding_sweep_rejected(monkeypatch):
    monkeypatch.setattr(rt.ev, "validate_frozen_run", lambda *args: None)
    records = [{"id": "main", "split": "test"}, {"id": "sweep", "split": "sweep/full"}]
    monkeypatch.setattr(rt.ev, "load_records", lambda *args, **kwargs: records)
    run = {"rows": records[:1]}
    with pytest.raises(ValueError, match="every coding sweep"):
        rt.validate_run(run, "a-code")


def test_stale_scoring_rejected(monkeypatch):
    monkeypatch.setattr(rt.ev, "validate_frozen_run", lambda *args: None)
    records = [{"id": "main", "split": "test"}]
    monkeypatch.setattr(rt.ev, "load_records", lambda *args, **kwargs: records)
    run = {"rows": records, "key": "tuned", "scoring_code_sha256": "old"}
    with pytest.raises(ValueError, match="scoring version is stale"):
        rt.validate_run(run, "a-extract")


def test_inference_allowance_cannot_be_silently_increased(bundle):
    bundle[2]["limit_usd"] = 3
    with pytest.raises(ValueError, match="existing USD 2.50"):
        reconcile(bundle)


def test_many_unresolved_attempts_cannot_exceed_allowance(bundle):
    attempts = bundle[2]["attempts"]
    attempts.extend({**attempts[3], "id": f"pending-{i}"} for i in range(2000))
    with pytest.raises(ValueError, match="exceeds its inference allowance"):
        reconcile(bundle)


def test_pack_reconciliation_binds_all_source_receipts_and_is_read_only(tmp_path, monkeypatch, bundle, proof):
    """Exercise the filesystem wiring around the independently tested checks."""
    monkeypatch.setattr(rt, "ROOT", tmp_path)
    data, evidence = tmp_path / "data/packs/a-extract", tmp_path / "evidence/lab01/trackA"
    local = tmp_path / "outputs/pattern-evaluation/a-extract/tuned"
    monkeypatch.setattr(rt.ev, "locations", lambda pack: (data, evidence))
    monkeypatch.setattr(rt, "validate_run", lambda run, pack: None)
    contract = {**bundle[3], **proof[-1], "frozen_hashes": {}, "taxonomy_hashes": {}}
    rows, envelopes, ledger, _ = bundle
    replacement = {}
    for row in rows:
        old = row["request_sha256"]
        envelope = envelopes[old]
        envelope["contract"].update({key: contract[key] for key in rt.IDENTITY_KEYS})
        digest = canonical_hash(envelope["contract"])
        row["request_sha256"] = digest
        replacement[digest] = envelope
        for attempt in ledger["attempts"]:
            if attempt["request_sha256"] == old:
                attempt["request_sha256"] = digest
    envelopes = replacement
    # Exercise honest partial telemetry: this response has one reported field,
    # but still lacks sufficient usage for a measured cost.
    rows[-1]["prompt_tokens"] = envelopes[rows[-1]["request_sha256"]]["response"]["prompt_tokens"] = 12
    def write(path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf-8")
    manifest = {"sha256": {}, "taxonomies": {}}
    write(data / "manifest.json", manifest)
    proof[0]["data_manifest_sha256"] = hashlib.sha256((data / "manifest.json").read_bytes()).hexdigest()
    for name, value in zip(("training-submit.json", "training-status.json", "training-summary.json",
                            "training-events.json", "deployment.json", "deployment-readiness.json"), proof[:6]):
        write(evidence / name, value)
    write(local / "contract.json", contract)
    write(local / "budget.json", ledger)
    for digest, envelope in envelopes.items():
        write(local / "responses" / (digest + ".json"), envelope)
    run = {"contract": contract, "rows": rows, "data_sha256": "fixture-data", "scoring_code_sha256": "fixture-scorer",
           "telemetry": {split: summarize_telemetry([row for row in rows if row["split"] == split], PRICE)
                         for split in {row["split"] for row in rows}},
           "inference_allowance": {"limit_usd": 2.5, "attempts": 4,
                                   "charged_or_reserved_usd": sum(attempt["charged_usd"] for attempt in ledger["attempts"])}}
    write(evidence / "runs/tuned.json", run)
    before = {path: path.read_bytes() for path in tmp_path.rglob("*.json")}
    sources = rt.Sources(tmp_path)
    result = rt.reconcile_pack("a-extract", PRICE, sources, account_sha256="account-sha", endpoint_sha256="endpoint-sha")
    sources.verify()
    assert result["cost"]["saved_error_reservations_usd"] > 0
    assert result["cost"]["saved_unknown_usage_reservations_usd"] > 0
    assert len(sources.hashes) == 13
    assert before == {path: path.read_bytes() for path in tmp_path.rglob("*.json")}
