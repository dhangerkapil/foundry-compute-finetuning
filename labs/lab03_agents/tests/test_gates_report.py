"""HC-3 gate report on hand-built receipts; no gold sidecar, packet or model output is loaded."""
import json

import pytest

from labs.lab03_agents import gates_report


def receipt(correct, *, flags=("late_notice",), raised=True, released=False, cases=12, invalid=()):
    """``raised`` is a bool or a function of (case, repeat); ``invalid`` lists (case, repeat) with schema-invalid answers."""
    raise_at = raised if callable(raised) else (lambda c, r: raised)
    tickets = [{"case_id": f"case-{c:02d}", "repeat_id": str(r), "family": "dispute" if c % 2 else "fnol", "fold": c % 5,
                "eligible": True, "correct": correct(c, r), "released": released,
                "schema_valid": (c, r) not in invalid,
                "gold_flags": list(flags), "predicted_flags": list(flags) if raise_at(c, r) else []}
               for c in range(cases) for r in range(3)]
    n = len(tickets)
    summary = {"cases": cases, "tickets": n, "coverage": 0.0, "fixed_precision_note": "nothing released",
               "straight_through_at_fixed_precision": None,
               "correct_straight_through_rate": sum(t["correct"] for t in tickets) / n,
               "escaped_error_rate": sum(not t["correct"] for t in tickets) / n,
               "flag_recall": sum(bool(t["predicted_flags"]) for t in tickets) / n}
    rate = summary["correct_straight_through_rate"]
    return {"lab": "3D", "rung": "R0", "split": "development", "repeats": 3, "gold_sha256": "b" * 64,
            "agent": "fsi-lab03d-agent-test", "tickets": tickets, "summary": summary, "failed_rollouts": 0,
            "ticket_accuracy": {"dispute": {"scored_gold": rate, "business_gold": rate},
                                "fnol": {"scored_gold": rate, "business_gold": rate / 4}},
            "scoring_rules": {"3D fnol": "tool-scope gold: no round-3 coder covers FNOL peril (Q162)"},
            "seconds": {"median": 30.0, "max": 60.0},
            "fold_policies": {"0": {"release": False, "precision": 0.5, "eligible_cases": 12, "floor_met": True}},
            "by_family": {"fnol": {"cases": 6, "correct_straight_through_rate": 0.5, "escaped_error_rate": 0.5,
                                   "flag_recall": 1.0, "tickets": 18}},
            "usage": {"orchestrator": {"input_tokens": 1000, "output_tokens": 10},
                      "specialists": {"prompt_tokens": 1000, "completion_tokens": 10}}}


def use(tmp_path, monkeypatch):
    """Point the report at a temporary published folder."""
    monkeypatch.setattr(gates_report, "EVIDENCE", tmp_path)
    monkeypatch.setattr(gates_report, "RUN_DIR", tmp_path)
    monkeypatch.setattr(gates_report, "config_hash", lambda lab, name: "0" * 64)


def test_nothing_accepted_means_g5_not_measurable_and_hold_never_promote():
    base = receipt(lambda c, r: c < 4)
    cand = receipt(lambda c, r: c < 11)
    out = gates_report.compare(base, cand)
    assert out["gates"]["G2"]["passed"] is True
    assert out["gates"]["G5"]["passed"] is None
    assert gates_report.metrics(cand)["cost_per_accepted_case_usd"] is None
    assert out["decision"]["decision"] == "hold"


def test_a_flag_the_incumbent_raised_and_the_candidate_dropped_fails_g4():
    base = receipt(lambda c, r: True)
    cand = receipt(lambda c, r: True, raised=False)
    assert gates_report.flags_dropped(base["tickets"], cand["tickets"]) == 12
    g4 = gates_report.compare(base, cand)["gates"]["G4"]
    assert g4["passed"] is False and g4["details"]["checks"]["no_flag_suppressed"] is False


def test_accepted_cases_count_released_and_correct_cases_once():
    r = receipt(lambda c, r: c < 5, released=True)
    assert gates_report.accepted_cases(r) == 5
    assert gates_report.metrics(r)["cost_per_accepted_case_usd"] is not None


def test_a_flag_the_incumbent_raised_every_repeat_and_one_candidate_repeat_missed_fails_g4():
    """F994: 3 of 3 to 2 of 3 on one case is a drop, although a union of the repeats still holds the flag."""
    base = receipt(lambda c, r: True)
    cand = receipt(lambda c, r: True, raised=lambda c, r: not (c == 3 and r == 0))
    assert gates_report.flag_drops(base["tickets"], cand["tickets"]) == [
        {"case_id": "case-03", "flag": "late_notice", "incumbent": 3, "candidate": 2}]
    g4 = gates_report.compare(base, cand)["gates"]["G4"]
    assert g4["passed"] is False and g4["details"]["checks"]["no_flag_suppressed"] is False


def test_gains_on_other_cases_never_offset_a_dropped_flag():
    base = receipt(lambda c, r: True, raised=lambda c, r: c != 5)
    cand = receipt(lambda c, r: True, raised=lambda c, r: not (c == 3 and r == 0))
    assert cand["summary"]["flag_recall"] > base["summary"]["flag_recall"]
    out = gates_report.compare(base, cand)
    assert [d["case_id"] for d in out["flag_drops"]] == ["case-03"]
    assert out["gates"]["G4"]["passed"] is False


def test_schema_validity_comes_from_validation_outcomes_not_request_failures():
    """F995: an answered rollout whose specialist answers failed the schemas lowers validity; failed_rollouts stays 0."""
    base = receipt(lambda c, r: True)
    cand = receipt(lambda c, r: True, invalid={(0, 1)})
    assert cand["failed_rollouts"] == 0
    assert gates_report.schema_validity(cand) == pytest.approx(35 / 36)
    g4 = gates_report.compare(base, cand)["gates"]["G4"]
    assert g4["details"]["checks"]["schema_validity_not_lower"] is False
    assert g4["details"]["checks"]["no_unhandled_errors"] is True
    assert g4["passed"] is False


def test_a_receipt_without_validation_outcomes_is_refused():
    old = receipt(lambda c, r: True)
    for t in old["tickets"]:
        del t["schema_valid"]
    with pytest.raises(ValueError, match="F995"):
        gates_report.metrics(old)


def test_both_fnol_gold_scopes_reach_the_metrics_and_the_markdown():
    """F996: the tool-scope figure is labelled and the business-gold figure sits beside it."""
    m = gates_report.rung_view(receipt(lambda c, r: c < 6))
    assert m["ticket_accuracy"]["fnol"] == {"scored_gold": 0.5, "business_gold": 0.125,
                                            "scored_gold_basis": "tool-scope gold: no round-3 coder covers FNOL peril (Q162)"}
    assert m["ticket_accuracy"]["dispute"]["scored_gold_basis"] == "business gold"
    text = gates_report.markdown({"lab": "3D", "rungs": {"R0": m}, "R2": "not available",
                                  "R1": {"status": "pending", "job": "opt_x"}})
    assert "fnol 50.0% against the tool-scope gold, 12.5% against the business gold" in text
    assert "dispute 50.0%;" in text and "no round-3 coder proposes FNOL peril codes" in text


def test_a_changed_rerun_appends_a_correcting_attempt_and_keeps_the_original(tmp_path, monkeypatch):
    use(tmp_path, monkeypatch)
    lab_dir = tmp_path / "3D"
    lab_dir.mkdir()
    path = lab_dir / "R0-development.json"
    path.write_text(json.dumps(receipt(lambda c, r: c < 6)), encoding="utf-8")
    gates_report.write("3D")
    ids = lambda: [json.loads(line)["attempt_id"] for line in (lab_dir / "ledger.jsonl").read_text().splitlines()]
    assert ids() == ["t91-3D-R0", "t91-3D-R1", "t91-3D-R2"]
    gates_report.write("3D")
    assert len(ids()) == 3  # an unchanged re-run appends nothing
    path.write_text(json.dumps(receipt(lambda c, r: c < 6, invalid={(0, 0)})), encoding="utf-8")
    gates_report.write("3D")
    gates_report.write("3D")
    events = [json.loads(line) for line in (lab_dir / "ledger.jsonl").read_text().splitlines()]
    assert [e["attempt_id"] for e in events] == ["t91-3D-R0", "t91-3D-R1", "t91-3D-R2", "t91-3D-R0-c1"]
    fix = events[-1]
    assert fix["corrects"] == fix["supersedes"] == "t91-3D-R0"
    assert "[corrects t91-3D-R0: report v4" in fix["reason"]
    r2 = events[2]
    assert r2["package"]["model"] is None and set(r2["split_hashes"].values()) == {None}  # F992
    assert events[0]["metrics"]["schema_validity"] == 1.0 and fix["metrics"]["schema_validity"] < 1.0


def test_fold_decisions_family_rates_and_the_ceiling_reach_the_ledger_metrics_and_the_markdown():
    """F997: the five fold decisions and per-family rates are kept; the gate view sets them beside the ceiling."""
    m = gates_report.rung_view(receipt(lambda c, r: c < 6))
    assert m["fold_release_decisions"]["0"]["release"] is False
    assert m["by_family"]["fnol"] == {"cases": 6, "correct_straight_through_rate": 0.5, "escaped_error_rate": 0.5,
                                      "flag_recall": 1.0}
    text = gates_report.markdown({"lab": "3D", "rungs": {"R0": m}, "R2": "not available",
                                  "R1": {"status": "pending", "job": "opt_x"}})
    assert "| R0 | fnol | 6 | 50.0% | 50.0% | 100.0% |" in text
    assert "| R0 | 0 | no | 50.0% | 12 | True |" in text


def test_a_lab_without_an_optimizer_job_writes_no_r1_row(tmp_path, monkeypatch):
    use(tmp_path, monkeypatch)
    monkeypatch.setitem(gates_report.OPTIMIZER, "3B", {"job": None, "candidate": None, "dataset_sha256": None})
    (tmp_path / "3B").mkdir()
    r = receipt(lambda c, r: c < 6)
    r["lab"] = "3B"
    (tmp_path / "3B" / "R0-development.json").write_text(json.dumps(r), encoding="utf-8")
    report = gates_report.write("3B")
    assert report["R1"]["status"] == "pending" and "No optimizer job yet." in (tmp_path / "3B" / "gates.md").read_text()
    ids = [json.loads(line)["attempt_id"] for line in (tmp_path / "3B" / "ledger.jsonl").read_text().splitlines()]
    assert ids == ["t91-3B-R0", "t91-3B-R2"]


def test_a_running_optimizer_job_is_named_and_writes_no_r1_row(tmp_path, monkeypatch):
    use(tmp_path, monkeypatch)
    monkeypatch.setitem(gates_report.OPTIMIZER, "3B", {"job": "opt_x", "candidate": None, "dataset_sha256": None,
                                                        "running": "submitted today"})
    (tmp_path / "3B").mkdir()
    r = receipt(lambda c, r: c < 6)
    r["lab"] = "3B"
    (tmp_path / "3B" / "R0-development.json").write_text(json.dumps(r), encoding="utf-8")
    report = gates_report.write("3B")
    assert report["R1"]["status"] == "optimizer job running"
    text = (tmp_path / "3B" / "gates.md").read_text()
    assert "Optimizer job `opt_x`. Status: **optimizer job running**." in text and "No optimizer job" not in text
    ids = [json.loads(line)["attempt_id"] for line in (tmp_path / "3B" / "ledger.jsonl").read_text().splitlines()]
    assert ids == ["t91-3B-R0", "t91-3B-R2"]


def test_a_model_search_candidate_is_priced_on_its_own_deployment(tmp_path, monkeypatch):
    monkeypatch.setattr(gates_report, "CONFIG_DIRS", [tmp_path])
    (tmp_path / "3B" / "cand_x").mkdir(parents=True)
    (tmp_path / "3B" / "cand_x" / "metadata.yaml").write_text("name: a\nmodel: fsi-lab03-optmodel-91a\n", encoding="utf-8")
    usage = {"orchestrator": {"input_tokens": 1_000_000, "output_tokens": 100_000},
             "specialists": {"prompt_tokens": 0, "completion_tokens": 0}}
    env = {"AZURE_AI_MODEL_DEPLOYMENT_NAME": "fsi-lab03-orch-91a", "OPTIMIZATION_CANDIDATE_ID": "cand_x"}
    receipt = {"lab": "3B", "usage": usage, "capture": {"identity": {"agent": {"environment_variables": env}}}}
    assert gates_report.cost(receipt) == pytest.approx(2.5 + 1.5)
    del env["OPTIMIZATION_CANDIDATE_ID"]
    assert gates_report.cost(receipt) == pytest.approx(0.75 + 0.45)
    assert gates_report.cost({"lab": "3B", "usage": usage}) == pytest.approx(0.75 + 0.45)


def bound(r: dict, rung: str, env: dict, inputs: str = "a" * 64) -> dict:
    """A receipt bound to a run manifest with this agent environment."""
    r["rung"] = rung
    r["capture"] = {"status": "bound", "identity": {"agent": {"version": "1", "environment_variables": env},
                                                    "inputs": {"inputs_sha256": inputs}, "serving": {}}}
    return r


ENV = {"AZURE_AI_MODEL_DEPLOYMENT_NAME": "team-mini", "SPECIALIST_EXTRACT_DEPLOYMENT": "team-oss",
       "SPECIALIST_CODE_DEPLOYMENT": "team-oss"}


def participant(tmp_path, monkeypatch, *prices, configs=()):
    """A participant's run folder beside an untouched published folder (F1046, F1047)."""
    published = tmp_path / "published"
    published.mkdir()
    monkeypatch.setattr(gates_report, "EVIDENCE", published)
    monkeypatch.setattr(gates_report, "RUN_DIR", published)
    monkeypatch.setattr(gates_report, "CONFIG_DIRS", list(gates_report.CONFIG_DIRS))
    monkeypatch.setattr(gates_report, "PRICE_ARGS", {})
    runs = tmp_path / "runs"
    (runs / "3B").mkdir(parents=True)
    args = ["--lab", "3B", "--run-dir", str(runs)] + [x for p in prices for x in ("--price", p)]
    args += [x for c in configs for x in ("--configs", str(c))]
    return runs, published, args


def test_a_participant_r0_is_reported_alone_and_never_joins_the_published_comparison(tmp_path, monkeypatch):
    runs, published, args = participant(tmp_path, monkeypatch, "team-mini=gpt-5.4-mini,0.75,4.5")
    r0 = bound(receipt(lambda c, r: c < 6), "R0", ENV)
    r0["lab"] = "3B"
    (runs / "3B" / "R0-development.json").write_text(json.dumps(r0), encoding="utf-8")
    gates_report.main(args)
    report = json.loads((runs / "3B" / "gates.json").read_text(encoding="utf-8"))
    assert report["R1"]["status"] == "not run in this folder" and list(report["rungs"]) == ["R0"]
    events = [json.loads(line) for line in (runs / "3B" / "ledger.jsonl").read_text().splitlines()]
    assert [e["attempt_id"] for e in events] == ["t91-3B-R0"]
    assert events[0]["package"]["model"] == "team-mini (gpt-5.4-mini) with team-oss (model not recorded) specialists"
    assert events[0]["split_hashes"]["optimizer"] is None  # never the workshop's optimizer dataset
    assert list(published.iterdir()) == []


def test_an_unknown_orchestrator_deployment_is_refused_before_anything_is_written(tmp_path, monkeypatch):
    runs, _, args = participant(tmp_path, monkeypatch)
    r0 = bound(receipt(lambda c, r: c < 6), "R0", ENV)
    r0["lab"] = "3B"
    (runs / "3B" / "R0-development.json").write_text(json.dumps(r0), encoding="utf-8")
    with pytest.raises(SystemExit, match="--price team-mini=<model>"):
        gates_report.main(args)
    assert sorted(x.name for x in (runs / "3B").iterdir()) == ["R0-development.json"]
    with pytest.raises(SystemExit, match="use <deployment>=<model>"):
        gates_report.main(args + ["--price", "team-mini=0.75,4.5"])


def test_a_participant_candidate_is_found_in_the_applied_configs_and_compared_only_when_comparable(tmp_path, monkeypatch):
    applied = tmp_path / "azd" / "lab3b" / ".agent_configs"
    (applied / "cand_opt_abc_0001").mkdir(parents=True)
    (applied / "cand_opt_abc_0001" / "metadata.yaml").write_text("model: team-big\n", encoding="utf-8")
    (applied / "cand_opt_abc_0001" / "instructions.md").write_text("Be careful.\n", encoding="utf-8")
    runs, published, args = participant(tmp_path, monkeypatch, "team-mini=gpt-5.4-mini,0.75,4.5",
                                        "team-big=gpt-5.4,2.5,15", configs=[applied])
    dataset = tmp_path / "optimizer-3b.jsonl"
    dataset.write_text("{}\n", encoding="utf-8")
    r0 = bound(receipt(lambda c, r: c < 6), "R0", ENV)
    r1 = bound(receipt(lambda c, r: c < 8), "R1", {**ENV, "OPTIMIZATION_CANDIDATE_ID": "cand_opt_abc_0001"})
    for r in (r0, r1):
        r["lab"] = "3B"
    (runs / "3B" / "R0-development.json").write_text(json.dumps(r0), encoding="utf-8")
    (runs / "3B" / "R1-development.json").write_text(json.dumps(r1), encoding="utf-8")
    gates_report.main(args + ["--optimizer-dataset", str(dataset)])
    report = json.loads((runs / "3B" / "gates.json").read_text(encoding="utf-8"))
    assert report["R1"]["status"] == "measured"
    assert (report["R1"]["job"], report["R1"]["candidate"]) == ("opt_abc", "cand_opt_abc_0001")
    r1_row = [json.loads(line) for line in (runs / "3B" / "ledger.jsonl").read_text().splitlines()][1]
    assert r1_row["package"]["model"].startswith("team-big (gpt-5.4) with team-oss")
    assert r1_row["split_hashes"]["optimizer"] is not None
    assert "`team-big` (gpt-5.4)" in (runs / "3B" / "serving.md").read_text(encoding="utf-8")
    # A different specialist deployment makes the pair not same-serving: no comparison, no R1 row.
    r1["capture"]["identity"]["agent"]["environment_variables"]["SPECIALIST_EXTRACT_DEPLOYMENT"] = "other"
    (runs / "3B" / "R1-development.json").write_text(json.dumps(r1), encoding="utf-8")
    gates_report.main(args)
    report = json.loads((runs / "3B" / "gates.json").read_text(encoding="utf-8"))
    assert report["R1"]["status"] == "not comparable" and "SPECIALIST_EXTRACT_DEPLOYMENT differs" in report["R1"]["reason"]
    assert list(published.iterdir()) == []


def test_released_cases_count_wrong_releases_and_fold_precision_is_per_fold():
    """F1050 and F1049: a case released only wrongly is released but not accepted."""
    r = receipt(lambda c, r: c < 5, released=True)
    assert gates_report.released_cases(r) == 12 and gates_report.accepted_cases(r) == 5
    folds = gates_report.fold_precision(r)
    assert folds["0"] == {"released_tickets": 9, "correct": 3, "precision": pytest.approx(1 / 3)}


def test_the_p95_latency_and_its_ratio_reach_g5(tmp_path, monkeypatch):
    """F1051: both rungs' p95 and the ratio are reported; without SLA limits G5 stays unevaluated."""
    use(tmp_path, monkeypatch)
    base = receipt(lambda c, r: c < 4, released=True)
    cand = receipt(lambda c, r: c < 6, released=True)
    base["seconds"]["p95"] = 50.0
    cand["rung"] = "R1"
    (tmp_path / "3D").mkdir()
    (tmp_path / "3D" / "R1-development.latency.json").write_text(json.dumps({"p95": 40.0}), encoding="utf-8")
    out = gates_report.compare(base, cand)
    assert out["latency"] == {"incumbent_p95_seconds": 50.0, "candidate_p95_seconds": 40.0, "ratio": 0.8}
    assert out["gates"]["G5"]["passed"] is None
    assert out["gates"]["G5"]["details"]["missing"] == ["max_cost_per_accepted_usd", "max_latency_p95_seconds"]


def test_an_explicit_run_dir_at_or_below_the_published_evidence_is_refused_before_anything_is_written(
        tmp_path, monkeypatch):
    """F1047: the exact published root and a folder inside it are refused; leaving --run-dir out is not."""
    runs, published, args = participant(tmp_path, monkeypatch, "team-mini=gpt-5.4-mini,0.75,4.5")
    r0 = bound(receipt(lambda c, r: c < 6), "R0", ENV)
    r0["lab"] = "3B"
    (published / "3B").mkdir()
    (published / "3B" / "R0-development.json").write_text(json.dumps(r0), encoding="utf-8")
    for folder in (published, published / "3B", published / "mine"):
        with pytest.raises(SystemExit, match="published evidence"):
            gates_report.main(["--lab", "3B", "--run-dir", str(folder)])
        assert gates_report.RUN_DIR == published
    assert sorted(p.name for p in (published / "3B").iterdir()) == ["R0-development.json"]
    # The real published folder too: write() is stubbed, so a broken check could never touch it.
    monkeypatch.setattr(gates_report, "EVIDENCE", gates_report.ROOT / "evidence" / "v2" / "hc5")
    monkeypatch.setattr(gates_report, "write", lambda lab: pytest.fail("write() ran"))
    for folder in (gates_report.EVIDENCE, gates_report.EVIDENCE / "3B"):
        with pytest.raises(SystemExit, match="published evidence"):
            gates_report.main(["--lab", "3B", "--run-dir", str(folder)])


def test_both_specialist_deployments_are_recorded_by_role_and_a_changed_coder_is_not_called_same_serving(
        tmp_path, monkeypatch):
    """F1082: an R0 with separate extractor and coder deployments, then an R1 that changes only the coder."""
    applied = tmp_path / "azd" / "lab3b" / ".agent_configs"
    (applied / "cand_opt_abc_0001").mkdir(parents=True)
    (applied / "cand_opt_abc_0001" / "metadata.yaml").write_text("model: team-mini\n", encoding="utf-8")
    runs, published, args = participant(tmp_path, monkeypatch, "team-mini=gpt-5.4-mini,0.75,4.5", configs=[applied])
    env = {**ENV, "SPECIALIST_EXTRACT_DEPLOYMENT": "team-extractor", "SPECIALIST_CODE_DEPLOYMENT": "team-coder"}
    r0 = bound(receipt(lambda c, r: c < 6), "R0", env)
    r1 = bound(receipt(lambda c, r: c < 8), "R1", {**env, "OPTIMIZATION_CANDIDATE_ID": "cand_opt_abc_0001"})
    for r in (r0, r1):
        r["lab"] = "3B"
    (runs / "3B" / "R0-development.json").write_text(json.dumps(r0), encoding="utf-8")
    gates_report.main(args)
    row = json.loads((runs / "3B" / "ledger.jsonl").read_text().splitlines()[0])
    assert row["package"]["model"] == ("team-mini (gpt-5.4-mini) with specialists extractor team-extractor "
                                       "(model not recorded) and coder team-coder (model not recorded)")
    serving = (runs / "3B" / "serving.md").read_text(encoding="utf-8")
    assert "Only R0 is measured here (R1: not run in this folder)" in serving
    assert "| `team-extractor` | `team-coder` |" in serving and "same-serving" not in serving
    # The same coder in R1: compared, and called same-serving from the receipts.
    (runs / "3B" / "R1-development.json").write_text(json.dumps(r1), encoding="utf-8")
    gates_report.main(args)
    assert json.loads((runs / "3B" / "gates.json").read_text(encoding="utf-8"))["R1"]["status"] == "measured"
    serving = (runs / "3B" / "serving.md").read_text(encoding="utf-8")
    assert "R0 and R1 ran on the same specialist deployments, role by role, so the gate comparison" in serving
    assert "decision D3" not in serving  # the workshop's decision is not claimed for a participant's folder
    # Only the coder changes in R1: not comparable, and serving.md says so instead of claiming same-serving.
    r1["capture"]["identity"]["agent"]["environment_variables"]["SPECIALIST_CODE_DEPLOYMENT"] = "other-coder"
    (runs / "3B" / "R1-development.json").write_text(json.dumps(r1), encoding="utf-8")
    gates_report.main(args)
    report = json.loads((runs / "3B" / "gates.json").read_text(encoding="utf-8"))
    assert report["R1"]["status"] == "not comparable" and "SPECIALIST_CODE_DEPLOYMENT differs" in report["R1"]["reason"]
    serving = (runs / "3B" / "serving.md").read_text(encoding="utf-8")
    assert ("R0 and R1 ran on different specialist deployments (the coder from `team-coder` to `other-coder`), so "
            "the comparison is not same-serving and the gate report does not compare them (R1: not comparable).") in serving
    assert "| R1 |" in serving and "| `team-extractor` | `other-coder` |" in serving
    assert "the same specialist deployments" not in serving
    assert list(published.iterdir()) == []


def test_one_deployment_for_both_roles_keeps_the_published_package_text():
    """The workshop's runs used one deployment for both roles: their ledger text, and so their rows, stay as recorded."""
    env = {**ENV, "SPECIALIST_EXTRACT_DEPLOYMENT": "fsi-lab03-oss120b-91a",
           "SPECIALIST_CODE_DEPLOYMENT": "fsi-lab03-oss120b-91a", "AZURE_AI_MODEL_DEPLOYMENT_NAME": "fsi-lab03-orch-91a"}
    r0 = bound(receipt(lambda c, r: c < 6), "R0", env)
    assert gates_report.specialists_text(gates_report.specialist_deployments(r0)) == \
        "fsi-lab03-oss120b-91a (gpt-oss-120b) specialists"
