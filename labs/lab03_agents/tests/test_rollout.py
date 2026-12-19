"""Rollout runner with a fake hosted agent: retries, resume, run manifests and scoring of whole cases. No network."""
import json

import pytest

from labs.lab03_agents import gold, rollout

AGENT = {"name": "fsi-lab03a-agent-91a", "version": "3", "version_created_at": "2026-12-15T20:31:38+00:00",
         "content_hash": "c0de", "environment_variables": {"AZURE_AI_MODEL_DEPLOYMENT_NAME": "orch-x",
                                                           "SPECIALIST_EXTRACT_DEPLOYMENT": "spec-x"},
         "routing": [{"type": "FixedRatio", "agent_version": "@latest", "traffic_percentage": 100}]}


def identity():
    return json.loads(json.dumps(AGENT))


def lane(tmp_path, monkeypatch, cases):
    monkeypatch.setattr(rollout, "ROOT", tmp_path)
    monkeypatch.setattr(rollout, "EVIDENCE", tmp_path / "evidence")
    monkeypatch.setattr(rollout, "RUNS", tmp_path / "evidence")
    (tmp_path / "evidence" / "3A").mkdir(parents=True)
    folds = {c["case_id"]: i % 4 for i, c in enumerate(cases)}
    (tmp_path / "evidence" / "3A" / "folds.json").write_text(json.dumps({"folds": folds}), encoding="utf-8")
    by_id = {c["case_id"]: c for c in cases}
    calls = []

    def call(text):
        case = by_id[json.loads(text)["case_id"]]
        calls.append(case["case_id"])
        return {"answer": {"case_id": case["case_id"], "eligible": True, "ticket": case["ticket_gold"]},
                "orchestrator_usage": {"input_tokens": 1}, "response_id": "r", "session_start": "warm"}
    return call, calls


class Reply:
    def __init__(self, status, body=None, text=""):
        self.status_code, self._body, self.text, self.headers = status, body, text, {}

    def json(self):
        return self._body


def answer_body(case, ticket):
    text = json.dumps({"case_id": case["case_id"], "eligible": True, "ticket": ticket, "specialist_usage": {}})
    return {"status": "completed", "id": "resp-1", "usage": {"input_tokens": 5, "output_tokens": 1},
            "output": [{"type": "message", "content": [{"type": "output_text", "text": text}]}]}


def test_hosted_caller_reads_the_one_text_output_and_reports_http_errors():
    case = gold.cases("3A", "optimizer", limit=1)[0]
    replies = iter([Reply(200, answer_body(case, case["ticket_gold"])), Reply(429, text="slow down")])
    seen = []

    def post(url, **kwargs):
        seen.append((url, kwargs["json"]))
        return next(replies)
    call = rollout.hosted_caller("https://example.test/api/projects/p", "agent-x", lambda: "t", post=post)
    first = call("{}")
    assert first["answer"]["case_id"] == case["case_id"] and first["orchestrator_usage"]["input_tokens"] == 5
    assert seen[0][0].endswith("/agents/agent-x/endpoint/protocols/openai/responses?api-version=v1")
    assert call("{}") == {"http_status": 429, "error": "slow down"}


def test_throttling_is_retried_but_a_bad_request_is_not():
    case = gold.cases("3A", "optimizer", limit=1)[0]
    good = {"answer": {"case_id": case["case_id"], "eligible": True, "ticket": {}}, "orchestrator_usage": {},
            "response_id": "r", "session_start": "cold"}
    replies = iter([{"http_status": 429, "error": "x"}, good])
    row = rollout.rollout(lambda text: next(replies), case, 0, sleep=lambda s: None)
    assert row["ok"] and len(row["failed_attempts"]) == 1
    calls = []
    row = rollout.rollout(lambda text: calls.append(1) or {"http_status": 400, "error": "bad"}, case, 0,
                          sleep=lambda s: None)
    assert not row["ok"] and len(calls) == 1


def test_a_rerun_skips_answered_rollouts_and_scoring_keeps_whole_cases(tmp_path, monkeypatch):
    monkeypatch.setattr(rollout, "ROOT", tmp_path)
    monkeypatch.setattr(rollout, "EVIDENCE", tmp_path / "evidence")
    monkeypatch.setattr(rollout, "RUNS", tmp_path / "evidence")
    cases = gold.cases("3A", "optimizer", limit=4)
    by_id = {c["case_id"]: c for c in cases}
    calls = []

    def call(text):
        case = by_id[json.loads(text)["case_id"]]
        calls.append(case["case_id"])
        if case["case_id"] == cases[0]["case_id"] and calls.count(case["case_id"]) >= 2:
            return {"http_status": 400, "error": "refused"}    # case 0 fails every later rollout
        return {"answer": {"case_id": case["case_id"], "eligible": True, "ticket": case["ticket_gold"]},
                "orchestrator_usage": {"input_tokens": 1}, "response_id": "r", "session_start": "warm"}
    rollout.run("3A", "optimizer", 2, 2, "RT", call=call, identify=identity, limit=4, note=lambda s: None)
    assert len(calls) == 2 * len(cases)
    rollout.run("3A", "optimizer", 2, 2, "RT", call=call, identify=identity, limit=4, note=lambda s: None)
    assert len(calls) == 2 * len(cases) + 1                    # only the failed rollout runs again
    monkeypatch.setattr(rollout.gold, "cases", lambda lab, split, limit=None: cases)
    rows, raw, gaps = rollout.scored("3A", "optimizer", "RT", 2)
    assert gaps["incomplete_cases"] == [cases[0]["case_id"]] and gaps["failed_rollouts"] == 1
    assert len(rows) == 2 * (len(cases) - 1) and all(r["correct"] for r in rows)


def test_every_row_is_bound_to_the_run_manifest_and_the_receipt_carries_it(tmp_path, monkeypatch):
    cases = gold.cases("3A", "development", limit=4)
    call, calls = lane(tmp_path, monkeypatch, cases)
    retried = iter([{"http_status": 500, "error": "boom"}, {"http_status": None, "error": "ReadError: [WinError 10054] x"}])

    def flaky(text):
        return next(retried, None) or call(text)
    rollout.run("3A", "development", 1, 1, "RT", call=flaky, identify=identity, limit=4, note=lambda s: None)
    frozen = json.loads(rollout.manifest_path("RT", "3A", "development").read_text(encoding="utf-8"))
    rows = rollout.read_lines(rollout.out_path("RT", "3A", "development"))
    assert {r["manifest_sha256"] for r in rows} == {frozen["manifest_sha256"]}
    assert frozen["identity"]["agent"]["version"] == "3" and [c["event"] for c in frozen["checks"]] == ["start", "end"]
    assert frozen["identity"]["inputs"] == rollout.input_identity(cases)
    monkeypatch.setattr(rollout.gold, "cases", lambda lab, split, limit=None: cases)
    value = rollout.report("3A", "development", "RT", 1)
    assert value["capture"]["status"] == "bound" and value["capture"]["manifest_sha256"] == frozen["manifest_sha256"]
    assert value["retries"] == {"answered_after_retry": 1, "failed_attempts": 2,
                                "failed_attempts_by_type": {"HTTP 500": 1, "ReadError": 1}}
    assert "WinError" not in json.dumps(value["retries"]) and "not observable from the client" in value["usage_scope"]
    assert set(value["differing_fields"]["dispute"]) == {"scored_gold", "business_gold"}


def test_a_resume_after_a_redeploy_or_an_input_change_is_refused(tmp_path, monkeypatch):
    cases = gold.cases("3A", "development", limit=4)
    call, calls = lane(tmp_path, monkeypatch, cases)
    rollout.run("3A", "development", 1, 1, "RT", call=call, identify=identity, limit=2, note=lambda s: None)
    before = len(calls)
    redeployed = lambda: {**identity(), "version": "4", "content_hash": "beef"}  # noqa: E731
    with pytest.raises(SystemExit, match="agent"):
        rollout.run("3A", "development", 2, 1, "RT", call=call, identify=redeployed, limit=2, note=lambda s: None)
    changed = [dict(c, context={**c["context"], "raw_text": c["context"]["raw_text"] + " "}) for c in cases]
    monkeypatch.setattr(rollout.gold, "cases", lambda lab, split, limit=None: changed[:limit])
    with pytest.raises(SystemExit, match="inputs"):
        rollout.run("3A", "development", 1, 1, "RT", call=call, identify=identity, limit=2, note=lambda s: None)
    assert len(calls) == before                                 # nothing was sent on a refused resume
    with pytest.raises(SystemExit, match="inputs differ"):
        rollout.report("3A", "development", "RT", 1)              # and the old captures are not scored on new inputs


def test_unbound_rows_are_never_resumed_or_scored_outside_the_qualified_captures(tmp_path, monkeypatch):
    cases = gold.cases("3A", "development", limit=2)
    call, calls = lane(tmp_path, monkeypatch, cases)
    old = {"case_id": cases[0]["case_id"], "repeat_id": "0", "ok": True, "failed_attempts": [], "at": "x",
           "answer": {"case_id": cases[0]["case_id"], "eligible": True, "ticket": {}}}
    path = rollout.out_path("RT", "3A", "development")
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(old) + "\n", encoding="utf-8")
    with pytest.raises(SystemExit, match="no run manifest"):
        rollout.run("3A", "development", 1, 1, "RT", call=call, identify=identity, limit=2, note=lambda s: None)
    assert calls == [] and not rollout.manifest_path("RT", "3A", "development").exists()
    with pytest.raises(SystemExit, match="unbound"):
        rollout.report("3A", "development", "RT", 1)
    with pytest.raises(SystemExit, match="pre-F942"):
        rollout.qualify("3A", "development", "RT", identify=identity)


def test_an_agent_that_changes_during_a_run_is_recorded_and_its_rows_are_not_scored(tmp_path, monkeypatch):
    cases = gold.cases("3A", "development", limit=2)
    call, calls = lane(tmp_path, monkeypatch, cases)
    versions = iter([identity(), {**identity(), "version": "4"}])
    with pytest.raises(SystemExit, match="end check"):
        rollout.run("3A", "development", 1, 1, "RT", call=call, identify=lambda: next(versions), limit=2,
                    note=lambda s: None)
    monkeypatch.setattr(rollout.gold, "cases", lambda lab, split, limit=None: cases[:limit] if limit else cases)
    with pytest.raises(SystemExit, match="changed during a run"):
        rollout.report("3A", "development", "RT", 1)


def test_the_pre_f942_capture_is_scored_only_with_its_post_hoc_check(tmp_path, monkeypatch):
    cases = gold.cases("3A", "development", limit=2)
    call, calls = lane(tmp_path, monkeypatch, cases)
    monkeypatch.setattr(rollout, "UNBOUND", {("RT", "3A", "development")})
    monkeypatch.setattr(rollout.gold, "cases", lambda lab, split, limit=None: cases)
    path = rollout.out_path("RT", "3A", "development")
    path.parent.mkdir(parents=True)
    path.write_text("".join(json.dumps({"case_id": c["case_id"], "repeat_id": "0", "ok": True, "seconds": 1.0,
                                        "failed_attempts": [], "at": "2026-12-15T21:14:50+00:00",
                                        "orchestrator_usage": {}, "answer": {"case_id": c["case_id"], "eligible": True,
                                                                             "ticket": c["ticket_gold"]}}) + "\n"
                            for c in cases), encoding="utf-8")
    with pytest.raises(SystemExit, match="qualify"):
        rollout.report("3A", "development", "RT", 1)
    check = rollout.qualify("3A", "development", "RT", identify=identity)
    assert check["status"] == "unbound" and check["post_hoc_check"]["latest_version_created_before_first_row"]
    value = rollout.report("3A", "development", "RT", 1)
    assert value["capture"]["status"] == "unbound" and value["summary"]


def test_a_route_pinned_to_another_version_is_refused_before_any_call(tmp_path, monkeypatch):
    cases = gold.cases("3A", "development", limit=2)
    call, calls = lane(tmp_path, monkeypatch, cases)
    pinned = lambda: {**identity(), "routing": [{"type": "FixedRatio", "agent_version": "2",  # noqa: E731
                                                 "traffic_percentage": 100}]}
    with pytest.raises(SystemExit, match="@latest"):
        rollout.run("3A", "development", 1, 1, "RT", call=call, identify=pinned, limit=2, note=lambda s: None)
    split = lambda: {**identity(), "routing": identity()["routing"] + [  # noqa: E731
        {"type": "FixedRatio", "agent_version": "2", "traffic_percentage": 0}]}
    with pytest.raises(SystemExit, match="@latest"):
        rollout.run("3A", "development", 1, 1, "RT", call=call, identify=split, limit=2, note=lambda s: None)
    assert calls == [] and not rollout.manifest_path("RT", "3A", "development").exists()


def test_a_failed_end_check_leaves_the_rows_unscored_until_a_later_run_resolves_it(tmp_path, monkeypatch):
    cases = gold.cases("3A", "development", limit=2)
    call, calls = lane(tmp_path, monkeypatch, cases)
    lookups = iter([identity()])

    def times_out_at_the_end():
        value = next(lookups, None)
        if value is None:
            raise TimeoutError("GET agent timed out")
        return value
    with pytest.raises(SystemExit, match="end check"):
        rollout.run("3A", "development", 1, 1, "RT", call=call, identify=times_out_at_the_end, limit=2,
                    note=lambda s: None)
    frozen = json.loads(rollout.manifest_path("RT", "3A", "development").read_text(encoding="utf-8"))
    assert frozen["checks"][-1] == {**frozen["checks"][-1], "event": "end", "matches": None, "error": "TimeoutError"}
    monkeypatch.setattr(rollout.gold, "cases", lambda lab, split, limit=None: cases[:limit] if limit else cases)
    with pytest.raises(SystemExit, match="successful end check"):
        rollout.report("3A", "development", "RT", 1)              # rows were answered, but they are not bound yet
    sent = len(calls)
    rollout.run("3A", "development", 1, 1, "RT", call=call, identify=identity, limit=2, note=lambda s: None)
    assert len(calls) == sent                                  # nothing left to run: the rerun only checks
    assert rollout.report("3A", "development", "RT", 1)["capture"]["status"] == "bound"


def test_checks_resolve_only_with_a_successful_end():
    start, end = {"event": "start", "matches": True}, {"event": "end", "matches": True}
    failed, changed = {"event": "end", "matches": None}, {"event": "end", "matches": False}
    assert rollout.resolved([start, end]) and rollout.resolved([start, start, end])
    assert rollout.resolved([start, failed, start, end])
    assert not rollout.resolved([start]) and not rollout.resolved([start, failed])
    assert not rollout.resolved([start, end, start]) and not rollout.resolved([start, changed, start, end])


def test_a_deployment_recreated_during_a_run_leaves_its_rows_unscored(tmp_path, monkeypatch):
    cases = gold.cases("3A", "development", limit=2)
    call, calls = lane(tmp_path, monkeypatch, cases)
    serving = tmp_path / "evidence" / "serving"
    serving.mkdir(parents=True)

    def lifecycle(intent, created):
        (serving / "spec-x.json").write_text(json.dumps({"lifecycles": [
            {"intent_at": intent, "create": {"created_at": created}}]}), encoding="utf-8")
    lifecycle("2026-12-15T20:00:00+00:00", "2026-12-15T20:00:01Z")

    def recreated(text):
        lifecycle("2026-12-15T21:00:00+00:00", "2026-12-15T21:00:01Z")   # deleted and redeployed mid-run
        return call(text)
    with pytest.raises(SystemExit, match="end check"):
        rollout.run("3A", "development", 1, 1, "RT", call=recreated, identify=identity, limit=2, note=lambda s: None)
    frozen = json.loads(rollout.manifest_path("RT", "3A", "development").read_text(encoding="utf-8"))
    assert frozen["identity"]["serving"]["spec-x"]["intent_at"].startswith("2026-12-15T20")
    assert frozen["checks"][-1]["matches"] is False and frozen["checks"][-1]["serving"]["spec-x"]["intent_at"]         .startswith("2026-12-15T21")
    monkeypatch.setattr(rollout.gold, "cases", lambda lab, split, limit=None: cases[:limit] if limit else cases)
    with pytest.raises(SystemExit, match="changed during a run"):
        rollout.report("3A", "development", "RT", 1)


def test_usage_reports_the_scored_subset_and_every_answered_rollout(tmp_path, monkeypatch):
    cases = gold.cases("3A", "development", limit=2)
    call, calls = lane(tmp_path, monkeypatch, cases)
    seen = []

    def second_case_fails_once(text):
        case_id = json.loads(text)["case_id"]
        seen.append(case_id)
        if case_id == cases[1]["case_id"] and seen.count(case_id) == 2:
            return {"http_status": 400, "error": "refused"}
        return call(text)
    rollout.run("3A", "development", 3, 1, "RT", call=second_case_fails_once, identify=identity, limit=2,
                note=lambda s: None)
    monkeypatch.setattr(rollout.gold, "cases", lambda lab, split, limit=None: cases[:limit] if limit else cases)
    value = rollout.report("3A", "development", "RT", 3)
    assert value["incomplete_cases"] == [cases[1]["case_id"]]
    assert value["usage"]["orchestrator"]["input_tokens"] == 3            # case 0's three repeats are scored
    assert value["usage_observed"]["orchestrator"]["input_tokens"] == 5   # plus case 1's two answered repeats
    assert "usage_observed" in value["usage_scope"]


def test_scoring_is_for_the_development_split_only(tmp_path, monkeypatch):
    with pytest.raises(SystemExit, match="development"):
        rollout.report("3A", "optimizer", "R0", 3)
    with pytest.raises(SystemExit):
        rollout.main(["score", "--lab", "3A", "--split", "optimizer", "--rung", "R0"])


def test_timings_report_a_nearest_rank_p95():
    """F1051: 20 rollouts of 1..20 seconds give p95 19 (the 19th of 20)."""
    rows = [{"seconds": float(n)} for n in range(20, 0, -1)]
    assert rollout.timings(rows) == {"median": 11.0, "p95": 19.0, "max": 20.0}
    assert rollout.timings([]) == {"median": None, "p95": None, "max": None}


def test_latency_recovers_p95_from_the_scored_rows_and_refuses_other_rollouts(tmp_path, monkeypatch):
    monkeypatch.setattr(rollout, "RUNS", tmp_path)
    monkeypatch.setattr(rollout, "ROOT", tmp_path)
    rows = [{"case_id": f"c{c}", "repeat_id": str(r), "ok": True, "seconds": float(10 * c + r)}
            for c in range(3) for r in range(2)]
    rows.append({"case_id": "c9", "repeat_id": "0", "ok": True, "seconds": 999.0})  # incomplete case: not scored
    path = rollout.out_path("R1", "3A", "development")
    path.parent.mkdir(parents=True)
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    (tmp_path / "3A").mkdir()
    receipt = {"seconds": {"median": 11.0, "max": 21.0}, "tickets": [{}] * 6}
    (tmp_path / "3A" / "R1-development.json").write_text(json.dumps(receipt), encoding="utf-8")
    value = rollout.latency("3A", "development", "R1", 2)
    assert (value["p95"], value["rollouts"]) == (21.0, 6)
    assert json.loads((tmp_path / "3A" / "R1-development.latency.json").read_text())["p95"] == 21.0
    receipt["seconds"]["median"] = 12.0
    (tmp_path / "3A" / "R1-development.json").write_text(json.dumps(receipt), encoding="utf-8")
    with pytest.raises(SystemExit, match="not the receipt's"):
        rollout.latency("3A", "development", "R1", 2)


def test_an_applied_candidates_orchestrator_joins_the_serving_check(tmp_path, monkeypatch):
    """F1045: the deployment a candidate's metadata.yaml names is checked like the ones the environment names."""
    (tmp_path / "3B" / "cand_x").mkdir(parents=True)
    (tmp_path / "3B" / "cand_x" / "metadata.yaml").write_text("model: big\n", encoding="utf-8")
    monkeypatch.setattr(rollout, "CONFIGS", [tmp_path])
    env = {"AZURE_AI_MODEL_DEPLOYMENT_NAME": "mini", "SPECIALIST_EXTRACT_DEPLOYMENT": "oss",
           "OPTIMIZATION_CANDIDATE_ID": "cand_x"}
    assert rollout.candidate_deployment("3B", env) == "big"
    assert sorted(rollout.serving_identity(env, rollout._extra("3B", {"environment_variables": env}))) == \
        ["big", "mini", "oss"]
    with pytest.raises(SystemExit, match="--configs"):
        rollout.candidate_deployment("3B", {**env, "OPTIMIZATION_CANDIDATE_ID": "cand_missing"})


def test_score_and_latency_refuse_a_run_dir_at_or_below_the_published_evidence(tmp_path, monkeypatch):
    """F1047: the exact published root and a folder inside it are refused before anything is scored or written."""
    published = tmp_path / "evidence"
    published.mkdir()
    monkeypatch.setattr(rollout, "EVIDENCE", published)
    monkeypatch.setattr(rollout, "RUNS", published)
    monkeypatch.setattr(rollout, "CONFIGS", list(rollout.CONFIGS))
    monkeypatch.setattr(rollout, "report", lambda *a: pytest.fail("report() ran"))
    monkeypatch.setattr(rollout, "latency", lambda *a: pytest.fail("latency() ran"))
    for command in ("score", "latency"):
        for folder in (published, published / "3B", published / ".." / "evidence" / "x"):
            with pytest.raises(SystemExit, match="published evidence"):
                rollout.main([command, "--lab", "3B", "--split", "development", "--rung", "R1",
                              "--run-dir", str(folder)])
            assert rollout.RUNS == published
    assert list(published.iterdir()) == []


def test_the_lab_3a_r1_command_finds_an_applied_candidate_through_configs(tmp_path, monkeypatch):
    """F1081: the guide's step 14.5 'rollout run' line, as written, resolves a participant's applied candidate."""
    guide = (rollout.ROOT / "docs" / "labs" / "lab03a.md").read_text(encoding="utf-8")
    line = next(x for x in guide.splitlines() if "rollout run --lab 3A --split development --rung R1" in x)
    project = tmp_path / "lab03-agents"
    (project / "lab3a" / ".agent_configs" / "cand_opt_abc_0001").mkdir(parents=True)
    (project / "lab3a" / ".agent_configs" / "cand_opt_abc_0001" / "metadata.yaml").write_text("model: team-big\n")
    argv = line.split("-m labs.lab03_agents.rollout ", 1)[1].replace("$p", str(project)).replace("\\", "/").split()
    original = list(rollout.CONFIGS)
    seen = []
    monkeypatch.setattr(rollout, "CONFIGS", list(original))
    monkeypatch.setattr(rollout, "run", lambda lab, *a, **k: seen.append(
        rollout.candidate_deployment(lab, {"OPTIMIZATION_CANDIDATE_ID": "cand_opt_abc_0001"})))
    rollout.main(argv)
    assert seen == ["team-big"]
    # The same line without --configs stops before anything is sent.
    monkeypatch.setattr(rollout, "CONFIGS", list(original))
    with pytest.raises(SystemExit, match="pass --configs"):
        rollout.main(argv[:argv.index("--configs")])
