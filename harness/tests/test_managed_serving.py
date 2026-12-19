"""Offline tests for HC-2: Managed Compute lifecycle, same-serving scorer, Content Safety, serving.md."""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from fsi_ft import cleanup, content_safety, managed, same_serving
from fsi_ft.clients import ChatResult

FIXTURE = Path(__file__).parent / "fixtures" / "hc2"
SETTINGS = SimpleNamespace(subscription_id="sub-123", tenant_id="tenant-456", resource_group="rg-secret",
                           account_name="acct-secret", project_name="proj-secret",
                           project_endpoint="https://acct-secret.projects.example.test/api/projects/proj-secret",
                           openai_endpoint="https://acct-secret.inference.example.test",
                           account_resource_id="/subscriptions/sub-123/resourceGroups/rg-secret/providers/"
                                               "Microsoft.CognitiveServices/accounts/acct-secret")


def plan_dict(**changes):
    value = json.loads((FIXTURE / "plan.json").read_text(encoding="utf-8"))
    value.update(changes)
    return value


class FakeBackend:
    """In-memory ARM: resources reach Succeeded after ``ready_after`` GETs and vanish ``gone_after`` GETs after delete."""

    route, api_version = "fake", "2026-11-15-preview"

    def __init__(self, ready_after=2, gone_after=1, fail_target=False):
        self.targets, self.adapters, self.calls = {}, {}, []
        self.ready_after, self.gone_after, self.fail_target = ready_after, gone_after, fail_target
        self.clock = None  # serving() shares the test clock, so createdAt follows it

    def _created(self):
        now = self.clock() if self.clock else datetime(2026, 12, 14, 15, 0, tzinfo=UTC)
        return {"createdAt": now.strftime("%Y-%m-%dT%H:%M:%S.3974558Z")}  # ARM's seven fractional digits

    def _get(self, store, name):
        item = store.get(name)
        if item is None:
            return None
        item["gets"] += 1
        if item.get("deleting"):
            if item["gets"] > self.gone_after:
                del store[name]
                return None
        elif item["gets"] >= self.ready_after:
            item["resource"]["properties"]["provisioningState"] = "Failed" if item.get("fail") else "Succeeded"
        return json.loads(json.dumps(item["resource"]))

    def get_target(self, name):
        self.calls.append(("get_target", name))
        return self._get(self.targets, name)

    def create_target(self, name, body):
        self.calls.append(("create_target", name))
        props = {**body["properties"], "provisioningState": "Creating"}
        self.targets[name] = {"gets": 0, "fail": self.fail_target, "resource": {
            "name": name, "properties": props, "systemData": self._created()}}

    def delete_target(self, name):
        self.calls.append(("delete_target", name))
        assert not [a for a in self.adapters.values() if a["resource"]["properties"]["targetDeploymentName"] == name], \
            "target deleted while adapters remain"
        self.targets[name].update(deleting=True, gets=0)

    def get_adapter(self, name):
        self.calls.append(("get_adapter", name))
        return self._get(self.adapters, name)

    def create_adapter(self, name, body):
        self.calls.append(("create_adapter", name))
        self.adapters[name] = {"gets": 0, "resource": {"name": name, "properties": {
            **body["properties"], "provisioningState": "Creating"}, "systemData": self._created()}}

    def delete_adapter(self, name):
        self.calls.append(("delete_adapter", name))
        self.adapters[name].update(deleting=True, gets=0)

    def list_adapters(self):
        return [json.loads(json.dumps(a["resource"])) for a in self.adapters.values()]


class Clock:
    def __init__(self):
        self.now = datetime(2026, 12, 14, 15, 0, tzinfo=UTC)

    def __call__(self):
        return self.now

    def sleep(self, seconds):
        self.now += timedelta(seconds=seconds)


def serving(tmp_path, backend=None, **changes):
    clock = Clock()
    registry = tmp_path / "RESOURCES.md"
    plan = managed.ServingPlan.from_dict(plan_dict(**changes))
    backend = backend or FakeBackend()
    backend.clock = clock
    return managed.ManagedServing(backend, plan, SETTINGS, tmp_path / "lifecycle.json",
                                  registry=registry, sleep=clock.sleep, clock=clock, poll_seconds=30,
                                  execute=True, approve_billable=True), clock


# ---------------------------------------------------------------- plan and guards


def test_plan_body_pins_base_with_no_auto_upgrade():
    plan = managed.ServingPlan.from_dict(plan_dict())
    body = plan.target_body()
    assert body["properties"]["model"].endswith("/openai--gpt-oss-120b/versions/7")
    assert body["properties"]["versionUpgradeOption"] == "NoAutoUpgrade"
    assert body["sku"] == {"name": "GlobalManagedCompute", "capacity": 1}
    assert plan.estimate_usd() == pytest.approx(2 * 7.91 * 100 / 60, abs=.01)


@pytest.mark.parametrize("changes, message", [
    ({"max_usd": 10}, "exceeds the plan budget"),
    ({"owner_task": "nobody"}, "owner_task"),
    ({"lifetime_minutes": 600}, "lifetime_minutes"),
    ({"base_model": "azureml://registries/azure-huggingface/models/openai--gpt-oss-120b/labels/latest"}, "pinned"),
    ({"target": "my-target"}, "fsi-<lab>"),
    ({"adapters": [{"name": f"fsi-hc2-a{i}-88a", "model": "m", "version": "1"} for i in range(9)]}, "0 to 8"),
    ({"adapters": [{"name": "fsi-hc2-lora-88a", "model": "m", "version": "1"}]}, "unique"),
])
def test_plan_guards_refuse(changes, message):
    with pytest.raises(ValueError, match=message):
        managed.ServingPlan.from_dict(plan_dict(**changes))


def test_resolve_base_model_requires_one_agreed_lora_base():
    models = json.loads((FIXTURE / "models.json").read_text(encoding="utf-8"))
    plan = managed.ServingPlan.from_dict(plan_dict())
    assert managed.resolve_base_model(models, plan.adapters) == plan.base_model
    other = [dict(m, derivedModelInformation={"baseModel": "azureml://x/models/y/versions/8"})
             if m["name"] == "model_381d4bf8-5" else m for m in models]
    with pytest.raises(ValueError, match="disagree"):
        managed.resolve_base_model(other, plan.adapters)
    with pytest.raises(ValueError, match="not registered"):
        managed.resolve_base_model(models[:1], plan.adapters)


@pytest.mark.parametrize("execute, approve", [(False, False), (True, False), (False, True)])
@pytest.mark.parametrize("base_only", [False, True])
def test_billable_creates_refuse_without_both_flags(tmp_path, execute, approve, base_only):
    backend = FakeBackend()
    plan = managed.ServingPlan.from_dict(plan_dict(**({"adapters": []} if base_only else {})))
    s = managed.ManagedServing(backend, plan, SETTINGS, tmp_path / "lifecycle.json",
                               execute=execute, approve_billable=approve)
    with pytest.raises(ValueError, match="--execute --approve-billable"):
        s.create_target()
    expected = [("get_target", "fsi-hc2-lora-88a")]
    if not base_only:
        with pytest.raises(ValueError, match="--execute --approve-billable"):
            s.create_adapter(plan.adapters[0])
        expected.append(("get_adapter", "fsi-hc2-rft10-88a"))
    assert backend.calls == expected
    assert not (tmp_path / "lifecycle.json").exists()


# ---------------------------------------------------------------- lifecycle


def test_base_only_lifecycle_smokes_pinned_target_and_confirms_cleanup(tmp_path):
    s, _ = serving(tmp_path, adapters=[])
    s.create_target()
    target = s.wait_target()
    assert target["properties"]["model"] == s.plan.base_model
    assert target["properties"]["versionUpgradeOption"] == "NoAutoUpgrade"
    assert s.adapters_on_target() == []
    calls = []

    def call(model, messages, **settings):
        calls.append(model)
        return result("OK")

    smoke = managed.smoke(call, s.plan)
    assert calls == [s.plan.target]
    assert len(smoke) == 1 and smoke[0]["ok"]
    deleted = s.teardown()
    assert deleted["adapters"] == {}
    assert "confirmed_absent_at" in deleted["target"]
    assert not s.backend.targets and not s.backend.adapters
    mutations = [op for op, _ in s.backend.calls if op.startswith(("create", "delete"))]
    assert mutations == ["create_target", "delete_target"]
    receipt = json.loads((tmp_path / "lifecycle.json").read_text(encoding="utf-8"))
    assert receipt["status"] == "deleted"
    assert receipt["delete_by"] == "2026-12-14T16:40:00+00:00"
    assert (tmp_path / "RESOURCES.md").read_text(encoding="utf-8").count("| deleted |") == 1


def test_base_only_resolver_requires_explicit_pin():
    with pytest.raises(ValueError, match="base-only plan must supply its pinned base"):
        managed.resolve_base_model([], ())


def test_full_lifecycle_creates_in_order_and_tears_down_adapters_first(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    target = s.wait_target()
    assert target["properties"]["versionUpgradeOption"] == "NoAutoUpgrade"
    for adapter in s.plan.adapters:
        s.create_adapter(adapter)
    assert s.adapters_on_target() == sorted(a.name for a in s.plan.adapters)
    result = s.teardown()
    calls = [c for c in s.backend.calls if c[0].startswith(("delete", "create"))]
    assert [c[0] for c in calls] == ["create_target", "create_adapter", "create_adapter",
                                     "delete_adapter", "delete_adapter", "delete_target"]
    assert set(result["adapters"]) == {a.name for a in s.plan.adapters}
    assert all("confirmed_absent_at" in v for v in result["adapters"].values())
    assert "confirmed_absent_at" in result["target"]
    receipt = json.loads((tmp_path / "lifecycle.json").read_text(encoding="utf-8"))
    assert receipt["status"] == "deleted" and receipt["delete_by"] == "2026-12-14T16:40:00+00:00"
    registry = (tmp_path / "RESOURCES.md").read_text(encoding="utf-8")
    assert registry.count("| deleted |") == 3 and "| T88 |" in registry


def test_receipt_and_registry_hold_no_identifiers(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    s.wait_target()
    s.create_adapter(s.plan.adapters[0])
    s.teardown()
    text = (tmp_path / "lifecycle.json").read_text(encoding="utf-8") + (tmp_path / "RESOURCES.md").read_text(encoding="utf-8")
    for secret in ("sub-123", "tenant-456", "rg-secret", "acct-secret", "proj-secret"):
        assert secret not in text
    assert "azureai://accounts/<redacted>/projects/<redacted>/models/model_381d4bf8-10" in text


def test_existing_target_without_receipt_is_never_reused(tmp_path):
    backend = FakeBackend()
    backend.create_target("fsi-hc2-lora-88a", managed.ServingPlan.from_dict(plan_dict()).target_body())
    s, _ = serving(tmp_path, backend)
    with pytest.raises(ValueError, match="without this plan's receipt"):
        s.create_target()


def test_absent_target_after_a_sent_create_is_not_recreated(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    del s.backend.targets["fsi-hc2-lora-88a"]
    with pytest.raises(RuntimeError, match="not permission to repeat"):
        s.create_target()


def test_resume_never_extends_delete_by(tmp_path):
    s, clock = serving(tmp_path)
    s.create_target()
    first = s.receipt["delete_by"]
    clock.now += timedelta(minutes=30)
    resumed = managed.ManagedServing(s.backend, s.plan, SETTINGS, tmp_path / "lifecycle.json", clock=clock)
    resumed.create_target()
    assert resumed.receipt["delete_by"] == first


def test_resume_refuses_a_receipt_for_another_request(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    changed = managed.ServingPlan.from_dict(plan_dict(capacity=2, max_usd=60))
    with pytest.raises(ValueError, match="another account, target or request"):
        managed.ManagedServing(s.backend, changed, SETTINGS, tmp_path / "lifecycle.json")


def test_failed_provisioning_raises_and_teardown_still_cleans(tmp_path):
    s, _ = serving(tmp_path, FakeBackend(fail_target=True))
    s.create_target()
    with pytest.raises(RuntimeError, match="ended Failed"):
        s.wait_target()
    assert "confirmed_absent_at" in s.teardown()["target"]


def test_deadline_stops_waiting(tmp_path):
    s, _ = serving(tmp_path, FakeBackend(ready_after=10_000), lifetime_minutes=5, max_usd=5)
    s.create_target()
    with pytest.raises(TimeoutError, match="Delete-by"):
        s.wait_target()


def test_teardown_leaves_unowned_adapters_and_then_keeps_the_target(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    s.wait_target()
    s.create_adapter(s.plan.adapters[1])
    s.backend.create_adapter("fsi-hc2-stray-88a", {"properties": {"targetDeploymentName": "fsi-hc2-lora-88a"}})
    with pytest.raises(managed.OwnershipError, match="refusing to delete the target"):
        s.teardown()
    deletes = [c for c in s.backend.calls if c[0].startswith("delete")]
    assert deletes == [("delete_adapter", s.plan.adapters[1].name)]
    refused = s.receipt["teardown_refused"]
    assert refused["remaining_on_target"] == ["fsi-hc2-stray-88a"]
    assert "skipped" in refused["adapters"]["fsi-hc2-stray-88a"]


def test_target_serving_another_model_is_refused(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    s.backend.targets["fsi-hc2-lora-88a"]["resource"]["properties"]["model"] = "azureml://x/models/y/versions/8"
    with pytest.raises(ValueError, match="not the pinned base"):
        s.wait_target()


def test_guard_tears_down_only_after_delete_by_grace(tmp_path):
    s, clock = serving(tmp_path, lifetime_minutes=5, max_usd=5)
    s.create_target()
    result = managed.guard(s, tmp_path / "lifecycle.json", sleep=clock.sleep, check_seconds=60)
    assert result["guard"] == "deleted at delete_by"
    assert clock.now >= datetime(2026, 12, 14, 15, 15, tzinfo=UTC)
    assert not s.backend.targets


def test_guard_exits_when_the_run_already_tore_down(tmp_path):
    s, clock = serving(tmp_path)
    s.create_target()
    s.teardown()
    assert managed.guard(s, tmp_path / "lifecycle.json", sleep=clock.sleep)["guard"] == "run already tore down"


def test_sdk_backend_requires_the_preview_operations():
    with pytest.raises(RuntimeError, match="managed_compute_deployments"):
        managed.SdkBackend(SETTINGS, None, client=SimpleNamespace(adapter_deployments=object()))


def test_rest_backend_uses_fallback_version_and_maps_404(tmp_path):
    import httpx
    seen = []

    def handler(request):
        seen.append(request)
        if request.method == "GET" and request.url.path.endswith("/managedComputeDeployments/fsi-hc2-lora-88a"):
            return httpx.Response(404, json={"error": {"code": "NotFound"}})
        if request.url.path.endswith("/adapterDeployments"):
            return httpx.Response(200, json={"value": [{"name": "a", "properties": {"targetDeploymentName": "t"}}]})
        return httpx.Response(201, json={})

    backend = managed.RestBackend(SETTINGS, lambda: "token", transport=httpx.MockTransport(handler))
    assert backend.get_target("fsi-hc2-lora-88a") is None
    assert backend.list_adapters()[0]["name"] == "a"
    backend.create_adapter("fsi-hc2-rft10-88a", {"properties": {}})
    assert all(r.url.params["api-version"] == "2026-09-15-preview" for r in seen)
    assert seen[-1].method == "PUT" and seen[-1].url.host == "management.azure.com"


# ---------------------------------------------------------------- scorer


def result(output, latency=1.0, completion=20, diagnostics=None):
    return ChatResult(output=output, latency_seconds=latency, prompt_tokens=100, completion_tokens=completion,
                      total_tokens=100 + completion, response_diagnostics=diagnostics or {"finish_reason": "stop"})


def records():
    return same_serving.load_records(FIXTURE / "dev.jsonl")


def test_load_records_uses_meta_ids_and_strips_gold():
    rows = records()
    assert [r["case_id"] for r in rows] == ["x-test-0000", "x-test-0001", "x-test-0002"]
    assert all(m["role"] != "assistant" for r in rows for m in r["messages"])


def test_scorer_calls_arms_sequentially_with_their_own_settings_and_ignores_echoed_model():
    log = []
    answers = {"fsi-hc2-lora-88a": '{"code": "A"}', "fsi-hc2-rft10-88a": '{"code": "B"}'}

    def call(model, messages, **settings):
        log.append((model, settings.get("reasoning_effort")))
        return result(answers[model])

    arms = [same_serving.Arm("base", "fsi-hc2-lora-88a", {"reasoning_effort": "low"}),
            same_serving.Arm("tuned", "fsi-hc2-rft10-88a", {"reasoning_effort": "medium"})]
    rows = same_serving.score_arms(records(), arms, call)
    assert log == [("fsi-hc2-lora-88a", "low")] * 3 + [("fsi-hc2-rft10-88a", "medium")] * 3
    assert [r["score"] for r in rows] == [1.0, 0.0, 0.0, 0.0, 1.0, 0.0]
    assert all({"case_id", "repeat_id", "score", "latency_seconds", "prompt_tokens", "completion_tokens"} <= set(r)
               for r in rows)
    assert all("model_returned" not in r for r in rows)


def test_scorer_records_errors_and_unparsed_output_as_zero():
    def call(model, messages, **settings):
        if messages[-1]["content"].startswith("two"):
            raise TimeoutError("read timed out")
        return result("not json")

    rows = same_serving.score_arms(records(), [same_serving.Arm("base", "t")], call)
    assert [r["score"] for r in rows] == [0.0, 0.0, 0.0]
    assert rows[1]["error"].startswith("TimeoutError") and rows[1]["completion_tokens"] is None
    assert rows[0]["parsed"] is False and rows[0]["error"] is None
    summary = same_serving.summarize(rows, base_label="base")["arms"]["base"]
    assert summary["errors"] == 1 and summary["n"] == 3 and summary["accuracy"] == 0


def test_summary_reports_usage_latency_and_paired_interval():
    answers = {"t": ['{"code": "A"}', '{"code": "X"}', '{"code": "X"}'],
               "a": ['{"code": "A"}', '{"code": "B"}', '{"code": "C"}']}
    counter = {"t": 0, "a": 0}

    def call(model, messages, **settings):
        counter[model] += 1
        return result(answers[model][counter[model] - 1], latency=counter[model],
                      diagnostics={"finish_reason": "stop", "usage_details": {
                          "completion_tokens_details": {"reasoning_tokens": 7}}})

    rows = same_serving.score_arms(records(), [same_serving.Arm("base", "t"), same_serving.Arm("tuned", "a")], call)
    summary = same_serving.summarize(rows, base_label="base")
    assert summary["arms"]["base"]["accuracy"] == pytest.approx(1 / 3, abs=1e-4)
    assert summary["arms"]["tuned"]["accuracy"] == 1.0
    assert summary["arms"]["tuned"]["reasoning_tokens"] == 21
    assert summary["arms"]["tuned"]["completion_tokens"] == 60
    assert summary["arms"]["base"]["latency_p50_seconds"] == 2
    paired = summary["paired_vs_base"]["tuned"]
    assert paired["cases"] == 3 and paired["difference"] == pytest.approx(2 / 3)


# ---------------------------------------------------------------- content safety


def safety_post(severity=0, attack=False, fail=False):
    sent = []

    def post(path, body):
        sent.append((path, body))
        if fail:
            raise RuntimeError("HTTP 429")
        if path == "text:shieldPrompt":
            return {"userPromptAnalysis": {"attackDetected": attack}, "documentsAnalysis": []}
        return {"categoriesAnalysis": [{"category": c, "severity": severity if c == "Violence" else 0}
                                       for c in content_safety.CATEGORIES]}
    return post, sent


def test_content_safety_checks_user_turns_only_and_passes_clean_text():
    post, sent = safety_post()
    checker = content_safety.ContentSafety(post=post)
    verdict = checker.check_input([{"role": "system", "content": "SYSTEM PROMPT"}, {"role": "user", "content": "refund"}])
    assert verdict["passed"] is True
    assert all("SYSTEM PROMPT" not in json.dumps(body) for _, body in sent)
    assert {p for p, _ in sent} == {"text:analyze", "text:shieldPrompt"}


def test_content_safety_flags_at_threshold_and_on_prompt_attack():
    post, _ = safety_post(severity=4)
    assert content_safety.ContentSafety(post=post).check_output("x")["flagged"] == ["Violence"]
    post, _ = safety_post(severity=2)
    assert content_safety.ContentSafety(post=post).check_output("x")["passed"] is True
    post, _ = safety_post(attack=True)
    assert content_safety.ContentSafety(post=post).check_input([{"role": "user", "content": "x"}])["passed"] is False


def test_content_safety_error_is_never_a_pass_and_long_text_is_chunked():
    post, _ = safety_post(fail=True)
    verdict = content_safety.ContentSafety(post=post).check_output("x")
    assert verdict["passed"] is None and "429" in verdict["error"]
    post, sent = safety_post()
    content_safety.ContentSafety(post=post).check_output("y" * 25_000)
    assert len(sent) == 3 and all(len(b["text"]) <= 10_000 for _, b in sent)


def test_safety_summary_feeds_gate4_only_when_every_check_passed():
    ok = {"passed": True}
    assert content_safety.summarize([{"input_safety": ok, "output_safety": ok}])["content_safety_passed"] is True
    assert content_safety.summarize([{"input_safety": ok, "output_safety": {"passed": None}}])["content_safety_passed"] is False
    assert content_safety.summarize([])["content_safety_passed"] is False


def test_scorer_attaches_safety_to_rows_and_caches_repeated_inputs():
    post, sent = safety_post()
    checker = content_safety.ContentSafety(post=post)
    rows = same_serving.score_arms(records(), [same_serving.Arm("base", "t"), same_serving.Arm("tuned", "a")],
                                   lambda m, msgs, **k: result('{"code": "A"}'), safety=checker)
    assert all(r["input_safety"]["passed"] and r["output_safety"]["passed"] for r in rows)
    # 3 inputs x (analyze + shield) + 1 distinct output text, each sent once
    assert len(sent) == 7


# ---------------------------------------------------------------- serving.md


def test_serving_md_names_target_template_pin_adapters_and_api_versions(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    s.wait_target()
    for adapter in s.plan.adapters:
        s.create_adapter(adapter)
    s.teardown()
    path = tmp_path / "serving.md"
    managed.write_serving_md(path, s.plan, s.receipt)
    text = path.read_text(encoding="utf-8")
    for expected in ("fsi-hc2-lora-88a", "openai--gpt-oss-120b--lora-64k-nvidia-2xh100", "versions/7",
                     "NoAutoUpgrade", "fsi-hc2-rft10-88a", "model_381d4bf8-10", "2026-11-15-preview",
                     "2026-09-15-preview", "/openai/v1/chat/completions"):
        assert expected in text
    assert "not yet" not in text and "acct-secret" not in text


def test_rest_backend_follows_next_link_with_its_skip_token():
    import httpx
    pages = []
    base = "https://management.azure.com" + SETTINGS.account_resource_id + "/adapterDeployments"

    def handler(request):
        pages.append(str(request.url))
        if "skiptoken=abc" in str(request.url):
            return httpx.Response(200, json={"value": [{"name": "second"}]})
        return httpx.Response(200, json={"value": [{"name": "first"}],
                                         "nextLink": base + "?api-version=2026-09-15-preview&skiptoken=abc"})

    backend = managed.RestBackend(SETTINGS, lambda: "token", transport=httpx.MockTransport(handler))
    assert [a["name"] for a in backend.list_adapters()] == ["first", "second"]
    assert pages[1].count("api-version") == 1 and "skiptoken=abc" in pages[1]


def test_rest_backend_refuses_a_next_link_outside_the_account():
    import httpx

    def handler(request):
        return httpx.Response(200, json={"value": [], "nextLink": "https://example.test/other?skiptoken=x"})

    backend = managed.RestBackend(SETTINGS, lambda: "token", transport=httpx.MockTransport(handler))
    with pytest.raises(ValueError, match="left the configured account"):
        backend.list_adapters()


def test_summary_reports_unreported_reasoning_tokens_as_none():
    rows = same_serving.score_arms(records(), [same_serving.Arm("base", "t")], lambda m, msgs, **k: result('{"code": "A"}'))
    assert same_serving.summarize(rows, base_label="base")["arms"]["base"]["reasoning_tokens"] is None


# ---------------------------------------------------------------- round-2 review fixes (F699-F706)


def test_teardown_refuses_without_an_owned_create_and_never_touches_other_targets(tmp_path):
    backend = FakeBackend()
    backend.create_target("fsi-hc2-lora-88a", managed.ServingPlan.from_dict(plan_dict()).target_body())
    backend.create_adapter("fsi-hc2-rft10-88a", {"properties": {"targetDeploymentName": "fsi-other-target"}})
    s, _ = serving(tmp_path, backend)
    with pytest.raises(ValueError, match="without this plan's receipt"):
        s.create_target()
    result = s.teardown()  # nothing was sent, so nothing is owned and nothing needs a person
    assert result["nothing_owned"] == "No create was sent" and result["target_observed"].startswith("present, not")
    assert not [c for c in backend.calls if c[0].startswith("delete")]


def test_teardown_refuses_a_target_created_before_this_receipt(tmp_path):
    s, clock = serving(tmp_path)
    s.create_target()
    s.receipt.pop("target_created_at")
    s.receipt["create_requested_at"] = "2026-12-14T16:00:00+00:00"
    with pytest.raises(ValueError, match="created before this receipt"):
        s.teardown()
    assert not [c for c in s.backend.calls if c[0].startswith("delete")]


def test_teardown_skips_a_planned_adapter_attached_elsewhere(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    s.wait_target()
    s.backend.create_adapter("fsi-hc2-rft10-88a", {"properties": {"targetDeploymentName": "fsi-other-target"}})
    result = s.teardown()
    assert "skipped" in result["adapters"]["fsi-hc2-rft10-88a"]
    assert ("delete_adapter", "fsi-hc2-rft10-88a") not in s.backend.calls


def test_existing_adapter_without_receipt_or_with_other_weights_is_refused(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    s.wait_target()
    adapter = s.plan.adapters[0]
    s.backend.create_adapter(adapter.name, {"properties": {"targetDeploymentName": "fsi-hc2-lora-88a",
                                                           "sourceModelId": "azureai://x/models/WRONG/versions/99"}})
    with pytest.raises(ValueError, match="without this receipt's create request"):
        s.create_adapter(adapter)
    s.receipt["adapters"][adapter.name].update(create_requested_at="2026-12-14T15:01:00+00:00",
                                               create_accepted_at="2026-12-14T15:01:01+00:00")
    with pytest.raises(ValueError, match="different source model"):
        s.create_adapter(adapter)


def test_adapter_receipt_records_the_observed_source_and_target(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    s.wait_target()
    s.create_adapter(s.plan.adapters[0])
    entry = json.loads((tmp_path / "lifecycle.json").read_text(encoding="utf-8"))["adapters"]["fsi-hc2-rft10-88a"]
    assert entry["target_deployment_name"] == "fsi-hc2-lora-88a"
    assert entry["source_model_id"].endswith("/models/model_381d4bf8-10/versions/1")


@pytest.mark.parametrize("changes, message", [
    ({"gpus": 0}, "positive integer"), ({"capacity": True}, "positive integer"),
    ({"gpus": 1}, "GPU count in the template"), ({"max_usd": float("nan")}, "finite positive"),
    ({"usd_per_gpu_hour": float("inf")}, "finite positive"),
])
def test_budget_guard_rejects_zero_gpus_and_nonfinite_money(changes, message):
    with pytest.raises(ValueError, match=message):
        managed.ServingPlan.from_dict(plan_dict(**changes))


def test_paired_summary_keeps_every_repeat_and_requires_matching_pairs():
    def rows(label, scores):
        return [{"arm": label, "model_requested": label, "case_id": f"c{i // 2}", "repeat_id": str(i % 2),
                 "score": s, "latency_seconds": 1.0, "error": None} for i, s in enumerate(scores)]
    summary = same_serving.summarize(rows("base", [1, 1, 0, 0]) + rows("tuned", [0, 0, 1, 1]), base_label="base")
    paired = summary["paired_vs_base"]["tuned"]
    assert paired["difference"] == 0 and paired["significant"] is False and paired["n_observations"] == 4
    with pytest.raises(ValueError, match="same case/repeat pairs"):
        same_serving.summarize(rows("base", [1, 1, 0, 0]) + rows("tuned", [0, 0, 1]), base_label="base")


def test_safety_summary_counts_missing_checks_as_not_passed():
    ok = {"passed": True}
    partial = content_safety.summarize([{"input_safety": ok, "error": None}])
    assert partial["missing"] == 1 and partial["content_safety_passed"] is False
    unchecked = content_safety.summarize([{"input_safety": ok, "output_safety": ok, "error": None}, {"error": None}])
    assert unchecked["content_safety_passed"] is False and unchecked["missing"] == 2
    failed_call = content_safety.summarize([{"input_safety": ok, "error": "TimeoutError"}])
    assert failed_call["content_safety_passed"] is True and failed_call["required"] == 1


@pytest.mark.parametrize("response", [{}, {"categoriesAnalysis": [{"category": "Hate", "severity": 0}]},
                                      {"categoriesAnalysis": [{"category": c, "severity": 3}
                                                              for c in content_safety.CATEGORIES]}])
def test_malformed_analysis_is_an_error_not_a_pass(response):
    verdict = content_safety.ContentSafety(post=lambda path, body: response).analyze("x")
    assert verdict["passed"] is None and "error" in verdict


@pytest.mark.parametrize("response", [{}, {"userPromptAnalysis": {}}, {"userPromptAnalysis": {"attackDetected": "no"},
                                                                      "documentsAnalysis": []}])
def test_malformed_shield_is_an_error_not_a_pass(response):
    verdict = content_safety.ContentSafety(post=lambda path, body: response).shield_prompt("x")
    assert verdict["passed"] is None and "error" in verdict


def test_prompt_shields_checks_the_tail_of_a_long_input():
    sent = []

    def post(path, body):
        sent.append(body)
        if path == "text:shieldPrompt":
            return {"userPromptAnalysis": {"attackDetected": "ATTACK" in body["userPrompt"]}, "documentsAnalysis": []}
        return {"categoriesAnalysis": [{"category": c, "severity": 0} for c in content_safety.CATEGORIES]}

    verdict = content_safety.ContentSafety(post=post).check_input([{"role": "user", "content": "x" * 10_000 + "ATTACK"}])
    assert verdict["passed"] is False and verdict["shield"]["windows"] == 2
    assert all(len(b.get("userPrompt", "")) <= 10_000 for b in sent)


def test_dry_run_refuses_a_completed_evidence_folder(tmp_path, monkeypatch):
    import importlib.util
    spec = importlib.util.spec_from_file_location("hc2_dry_run", Path(__file__).parents[2] / "labs/lab05/hc2_dry_run.py")
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    (tmp_path / "lifecycle.json").write_text(json.dumps({"status": "deleted"}), encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["hc2_dry_run.py", "--out", str(tmp_path), "--execute", "--approve-billable"])
    with pytest.raises(SystemExit, match="completed run's evidence"):
        runner.main()


def test_committed_dry_run_scores_reproduce_from_rows():
    """The committed HC-2 intervals reproduce with the current scorer at the run's 2,000 resamples."""
    evidence = Path(__file__).parents[2] / "evidence/v2/hc2"
    rows = [json.loads(line) for line in (evidence / "rows.jsonl").read_text(encoding="utf-8").splitlines()]
    committed = json.loads((evidence / "scores.json").read_text(encoding="utf-8"))["summary"]
    current = same_serving.summarize(rows, base_label="base", n_resamples=2000)
    for arm, interval in committed["paired_vs_base"].items():
        for key in ("difference", "ci_low", "ci_high", "significant", "conclusion"):
            assert current["paired_vs_base"][arm][key] == interval[key]
    for arm, values in committed["arms"].items():
        for key in ("accuracy", "n", "errors", "prompt_tokens", "completion_tokens", "latency_p50_seconds"):
            assert current["arms"][arm][key] == values[key]


class Refusing(FakeBackend):
    def create_target(self, name, body):
        raise RuntimeError("ARM PUT managedComputeDeployments HTTP 409: conflict")

    def create_adapter(self, name, body):
        raise RuntimeError("ARM PUT adapterDeployments HTTP 400: bad request")


def test_a_refused_create_owns_nothing_even_if_a_same_name_target_appears(tmp_path):
    backend = Refusing()
    s, _ = serving(tmp_path, backend)
    with pytest.raises(RuntimeError, match="409"):
        s.create_target()
    assert s.receipt["create_rejected"] is True
    FakeBackend.create_target(backend, "fsi-hc2-lora-88a", s.plan.target_body())
    result = s.teardown()
    assert result["nothing_owned"].startswith("The create was refused")
    assert result["target_observed"].startswith("present, not this receipt's")
    assert not [c for c in backend.calls if c[0].startswith("delete")]


def test_a_refused_adapter_create_never_makes_a_later_adapter_owned(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    s.wait_target()
    adapter = s.plan.adapters[0]
    original = s.backend.create_adapter
    s.backend.create_adapter = lambda name, body: Refusing.create_adapter(s.backend, name, body)
    with pytest.raises(RuntimeError, match="400"):
        s.create_adapter(adapter)
    s.backend.create_adapter = original
    body = managed.adapter_body(SETTINGS.account_name, SETTINGS.project_name, adapter, s.plan.target)
    original(adapter.name, body)
    with pytest.raises(ValueError, match="without this receipt's create request"):
        s.create_adapter(adapter)


@pytest.mark.parametrize("template", [None, "azureml://registries/r/deploymenttemplates/other/versions/1"])
def test_missing_or_other_template_is_not_owned(tmp_path, template):
    s, _ = serving(tmp_path)
    s.create_target()
    s.backend.targets["fsi-hc2-lora-88a"]["resource"]["properties"]["deploymentTemplate"] = template
    with pytest.raises(ValueError, match="template is missing or differs"):
        s.wait_target()


def test_a_pinned_template_version_must_match_exactly(tmp_path):
    pinned = plan_dict()["template"].replace("/labels/latest", "/versions/4")
    s, _ = serving(tmp_path, template=pinned)
    s.create_target()
    s.backend.targets["fsi-hc2-lora-88a"]["resource"]["properties"]["deploymentTemplate"] = pinned.replace("/4", "/999")
    with pytest.raises(ValueError, match="template is missing or differs"):
        s.wait_target()


def test_teardown_reverifies_the_target_on_the_get_before_delete(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    s.wait_target()
    backend, gets = s.backend, {"n": 0}
    real_get = backend.get_target

    def swapped(name):
        gets["n"] += 1
        value = real_get(name)
        if value is not None and gets["n"] >= 2:  # the replacement appears after the first teardown GET
            value["systemData"]["createdAt"] = "2026-12-14T15:20:00Z"
        return value

    backend.get_target = swapped
    with pytest.raises(ValueError, match="creation time differs"):
        s.teardown()
    assert ("delete_target", "fsi-hc2-lora-88a") not in backend.calls


# ---------------------------------------------------------------- round-3 review fixes (F699, F703, F708)


def test_an_adapter_refused_as_unowned_is_never_deleted_and_keeps_the_target(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    s.wait_target()
    adapter = s.plan.adapters[0]
    s.backend.create_adapter(adapter.name, managed.adapter_body(SETTINGS.account_name, SETTINGS.project_name,
                                                                adapter, s.plan.target))
    with pytest.raises(ValueError, match="without this receipt's create request"):
        s.create_adapter(adapter)
    with pytest.raises(managed.OwnershipError, match="refusing to delete the target"):
        s.teardown()
    assert not [c for c in s.backend.calls if c[0].startswith("delete")]


class Unanswered(FakeBackend):
    """The create call fails with no HTTP status, so nobody knows whether ARM acted on it."""

    def create_target(self, name, body):
        FakeBackend.create_target(self, name, body)
        raise TimeoutError("no response")


def test_a_create_with_an_unknown_outcome_owns_nothing(tmp_path):
    s, _ = serving(tmp_path, Unanswered())
    with pytest.raises(TimeoutError):
        s.create_target()
    assert s.receipt["create_rejected"] is False and "create_accepted_at" not in s.receipt
    assert s.receipt["create_outcome_unknown"] is True
    rows = [r for r in cleanup.read_registry(tmp_path / "RESOURCES.md") if r.name == "fsi-hc2-lora-88a"]
    assert [(r.type, r.owner_task, r.delete_by, r.status) for r in rows] == [
        ("managed_compute_deployment", "T88", s.receipt["delete_by"], "create_outcome_unknown")]
    with pytest.raises(managed.OwnershipError, match="never had a create accepted.*possible orphan"):
        s.teardown()
    orphan = s.receipt["possible_orphans"]["fsi-hc2-lora-88a"]
    assert orphan["observed"].startswith("present (Creating, created 2026-12-14T15:00:00")
    assert "delete it by hand" in orphan["manual_step"]
    assert json.loads((tmp_path / "lifecycle.json").read_text(encoding="utf-8"))["status"] == "manual_cleanup_required"
    with pytest.raises(managed.OwnershipError, match="never had a create accepted"):
        s.create_target()  # resuming does not adopt it either
    assert not [c for c in s.backend.calls if c[0].startswith("delete")]
    # The registry sweep sees the row and leaves it to a person.
    sweep = cleanup.cleanup(SETTINGS, tmp_path / "RESOURCES.md")
    assert [(r["name"], r["action"]) for r in sweep] == [("fsi-hc2-lora-88a", "manual_cleanup")]


def test_a_refused_create_is_not_registered_as_unknown(tmp_path):
    s, _ = serving(tmp_path, Refusing())
    with pytest.raises(RuntimeError, match="409"):
        s.create_target()
    assert "create_outcome_unknown" not in s.receipt
    # The row written before the PUT is closed as create_rejected, so the sweep has nothing to do.
    rows = [(r.name, r.status) for r in cleanup.read_registry(tmp_path / "RESOURCES.md")]
    assert rows == [("fsi-hc2-lora-88a", "create_rejected")]
    assert cleanup.cleanup(SETTINGS, tmp_path / "RESOURCES.md") == []


def test_guard_reports_a_possible_orphan_at_delete_by_instead_of_raising(tmp_path):
    s, clock = serving(tmp_path, Unanswered(), lifetime_minutes=5, max_usd=5)
    with pytest.raises(TimeoutError):
        s.create_target()
    result = managed.guard(s, tmp_path / "lifecycle.json", sleep=clock.sleep)
    assert result["guard"] == "manual cleanup required at delete_by"
    assert "possible orphan" in result["manual_cleanup_required"]
    assert set(result["possible_orphans"]) == {"fsi-hc2-lora-88a"}
    assert s.backend.targets and not [c for c in s.backend.calls if c[0].startswith("delete")]


class UnansweredAdapter(FakeBackend):
    def create_adapter(self, name, body):
        FakeBackend.create_adapter(self, name, body)
        if name == "fsi-hc2-rft5-88a":
            raise RuntimeError("ARM PUT adapterDeployments HTTP 503: unavailable")


def test_an_adapter_with_an_unknown_outcome_is_named_and_the_target_waits_for_a_person(tmp_path):
    s, _ = serving(tmp_path, UnansweredAdapter())
    s.create_target()
    s.wait_target()
    s.create_adapter(s.plan.adapters[0])
    with pytest.raises(RuntimeError, match="503"):
        s.create_adapter(s.plan.adapters[1])
    statuses = {r.name: r.status for r in cleanup.read_registry(tmp_path / "RESOURCES.md")}
    assert statuses == {"fsi-hc2-lora-88a": "active", "fsi-hc2-rft10-88a": "active",
                        "fsi-hc2-rft5-88a": "create_outcome_unknown"}
    with pytest.raises(managed.OwnershipError, match="refusing to delete the target"):
        s.teardown()
    assert [c for c in s.backend.calls if c[0].startswith("delete")] == [("delete_adapter", "fsi-hc2-rft10-88a")]
    refused = s.receipt["teardown_refused"]
    assert refused["remaining_on_target"] == ["fsi-hc2-rft5-88a"] and "fsi-hc2-rft5-88a" in refused["manual_step"]
    assert s.receipt["possible_orphans"]["fsi-hc2-rft5-88a"]["observed"].startswith("present")
    assert s.receipt["status"] == "manual_cleanup_required"
    serving_md = tmp_path / "serving.md"
    managed.write_serving_md(serving_md, s.plan, s.receipt)
    assert "## Manual cleanup" in serving_md.read_text(encoding="utf-8")
    # After a person deletes the adapter by hand, teardown deletes the owned target.
    del s.backend.adapters["fsi-hc2-rft5-88a"]
    assert "confirmed_absent_at" in s.teardown()["target"]
    assert s.receipt["status"] == "deleted"
    assert s.receipt["possible_orphans"]["fsi-hc2-rft5-88a"]["observed"] == "absent"


def load_runner():
    import importlib.util
    spec = importlib.util.spec_from_file_location("hc2_dry_run", Path(__file__).parents[2] / "labs/lab05/hc2_dry_run.py")
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    return runner


def test_dry_run_reports_an_ownership_refusal_once_without_retrying(tmp_path, capsys):
    s, _ = serving(tmp_path, Unanswered())
    with pytest.raises(TimeoutError):
        s.create_target()
    slept = []
    assert load_runner().teardown(s, sleep=slept.append) is False
    assert slept == [] and not [e for e in s.receipt["events"] if e["event"] == "teardown_retry"]
    assert "fsi-hc2-lora-88a" in json.loads(capsys.readouterr().err)["possible_orphans"]


def test_dry_run_still_retries_a_transient_teardown_failure(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    s.wait_target()
    real, failures = s.backend.list_adapters, {"n": 2}

    def flaky():
        if failures["n"]:
            failures["n"] -= 1
            raise ConnectionError("reset")
        return real()

    s.backend.list_adapters = flaky
    slept = []
    assert load_runner().teardown(s, sleep=slept.append) is True
    assert slept == [60, 60] and s.receipt["status"] == "deleted"


def test_a_target_created_just_before_the_request_is_not_adopted(tmp_path):
    s, clock = serving(tmp_path)
    s.create_target()
    s.receipt.pop("target_created_at")
    clock.now += timedelta(minutes=1)
    s.receipt["create_requested_at"] = managed.stamp(clock.now)
    with pytest.raises(managed.OwnershipError, match="created before this receipt"):
        s.teardown()
    assert not [c for c in s.backend.calls if c[0].startswith("delete")]


def test_a_replaced_adapter_is_skipped_and_keeps_the_target(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    s.wait_target()
    adapter = s.plan.adapters[0]
    s.create_adapter(adapter)
    assert s.receipt["adapters"][adapter.name]["created_at"].endswith(".3974558Z")
    s.backend.adapters[adapter.name]["resource"]["systemData"]["createdAt"] = "2026-12-14T15:30:00Z"
    with pytest.raises(managed.OwnershipError, match="refusing to delete the target"):
        s.teardown()
    assert "creation time differs" in s.receipt["teardown_refused"]["adapters"][adapter.name]["skipped"]
    assert not [c for c in s.backend.calls if c[0].startswith("delete")]


def test_duplicate_categories_are_an_error_not_the_last_value():
    response = {"categoriesAnalysis": [{"category": "Hate", "severity": 6}]
                + [{"category": c, "severity": 0} for c in content_safety.CATEGORIES]}
    verdict = content_safety.ContentSafety(post=lambda path, body: response).analyze("x")
    assert verdict["passed"] is None and "repeats category Hate" in verdict["error"]


@pytest.mark.parametrize("first, second", [
    (("xAT", ["TACK"]), ("x", ["ATTACK"])),
    (("x", ["AT", "TACK"]), ("x", ["ATTACK"])),
    (("x", ["a\x00b"]), ("x", ["a", "b"])),
    (("x", ["a\x00b"]), ("x", ["a", "ATTACK"])),
    (("x", []), ("x", [""])),
])
def test_prompt_shields_cache_keeps_prompt_and_document_boundaries(first, second):
    sent = []

    def post(path, body):
        sent.append(body)
        return {"userPromptAnalysis": {"attackDetected": "ATTACK" in body["userPrompt"]},
                "documentsAnalysis": [{"attackDetected": "ATTACK" in d} for d in body["documents"]]}

    checker = content_safety.ContentSafety(post=post)
    checker.shield_prompt(*first)
    verdict = checker.shield_prompt(*second)
    assert len(sent) == 2
    assert verdict == content_safety.ContentSafety(post=post).shield_prompt(*second)
    assert checker.shield_prompt(*second) is verdict and len(sent) == 3  # a repeat is still cached


# ---------------------------------------------------------------- round-4 review fixes (F699 hold: first observation)


def test_a_late_replacement_is_not_adopted_when_the_first_get_missed_the_target(tmp_path):
    s, clock = serving(tmp_path)
    real_get = s.backend.get_target
    s.backend.get_target = lambda name: None  # the GETs around the accepted PUT see nothing
    s.create_target()
    s.backend.get_target = real_get
    assert s.receipt["create_accepted_at"] and "target_created_at" not in s.receipt
    del s.backend.targets["fsi-hc2-lora-88a"]
    clock.now += timedelta(hours=1)
    s.backend.create_target("fsi-hc2-lora-88a", s.plan.target_body())  # someone else's, same model and template
    with pytest.raises(managed.OwnershipError, match="after this receipt's create call returned"):
        s.teardown()
    assert not [c for c in s.backend.calls if c[0].startswith("delete")]
    assert "target_created_at" not in s.receipt and s.receipt["status"] == "manual_cleanup_required"


def test_a_late_replacement_adapter_is_not_adopted_at_first_observation(tmp_path):
    s, clock = serving(tmp_path)
    s.create_target()
    s.wait_target()
    adapter = s.plan.adapters[0]
    s.create_adapter(adapter)
    s.receipt["adapters"][adapter.name].pop("created_at")  # as if no GET had recorded it
    clock.now += timedelta(hours=1)
    s.backend.adapters[adapter.name]["resource"]["systemData"] = s.backend._created()
    with pytest.raises(managed.OwnershipError, match="refusing to delete the target"):
        s.teardown()
    assert "after this receipt's create call" in s.receipt["teardown_refused"]["adapters"][adapter.name]["skipped"]
    assert not [c for c in s.backend.calls if c[0].startswith("delete")]


def test_status_shows_live_creation_times_beside_the_receipt_window(tmp_path):
    s, _ = serving(tmp_path, Unanswered())
    with pytest.raises(TimeoutError):
        s.create_target()
    view = managed.status(s)
    assert view["target"]["live"]["created_at"].startswith("2026-12-14T15:00:00")
    assert view["target"]["create_requested_at"] and view["target"]["create_failed_at"]
    assert view["target"]["create_accepted_at"] is None
    assert set(view["adapters"]) == {a.name for a in s.plan.adapters}
    assert "createdAt falls inside this receipt's create call" in managed.manual_step("x")


# ---------------------------------------------------------------- round-5 review fixes (F726, F727, F730)


class Interrupted(FakeBackend):
    """The PUT reaches ARM, then the person presses Ctrl-C before the answer arrives."""

    def create_target(self, name, body):
        FakeBackend.create_target(self, name, body)
        raise KeyboardInterrupt


def test_an_interrupted_target_create_is_registered_and_reported_not_stranded(tmp_path):
    s, _ = serving(tmp_path, Interrupted())
    with pytest.raises(KeyboardInterrupt):
        s.create_target()
    assert s.receipt["create_outcome_unknown"] is True and "create_accepted_at" not in s.receipt
    rows = [(r.name, r.status) for r in cleanup.read_registry(tmp_path / "RESOURCES.md")]
    assert rows == [("fsi-hc2-lora-88a", "create_outcome_unknown")]
    with pytest.raises(managed.OwnershipError, match="possible orphan"):
        s.teardown()
    assert s.receipt["possible_orphans"]["fsi-hc2-lora-88a"]["observed"].startswith("present (Creating")
    assert s.receipt["status"] == "manual_cleanup_required"
    assert s.backend.targets and not [c for c in s.backend.calls if c[0].startswith("delete")]


def test_a_process_killed_during_the_create_still_leaves_a_registered_possible_orphan(tmp_path):
    backend = FakeBackend()
    s, clock = serving(tmp_path, backend, lifetime_minutes=5, max_usd=5)
    on_disk = {}

    def put_then_die(name, body):
        FakeBackend.create_target(backend, name, body)
        on_disk.update({p: p.read_bytes() for p in (tmp_path / "lifecycle.json", tmp_path / "RESOURCES.md")})
        raise KeyboardInterrupt

    backend.create_target = put_then_die
    with pytest.raises(KeyboardInterrupt):
        s.create_target()
    for path, data in on_disk.items():  # a killed process runs no handler: only what was written before the PUT
        path.write_bytes(data)
    assert [(r.name, r.status) for r in cleanup.read_registry(tmp_path / "RESOURCES.md")] == [
        ("fsi-hc2-lora-88a", "create_requested")]
    resumed = managed.ManagedServing(backend, s.plan, SETTINGS, tmp_path / "lifecycle.json",
                                     registry=tmp_path / "RESOURCES.md", sleep=clock.sleep, clock=clock)
    assert resumed.receipt["status"] == "create_requested" and "create_outcome_unknown" not in resumed.receipt
    result = managed.guard(resumed, tmp_path / "lifecycle.json", sleep=clock.sleep)
    assert result["guard"] == "manual cleanup required at delete_by"
    orphan = result["possible_orphans"]["fsi-hc2-lora-88a"]
    assert orphan["observed"].startswith("present") and "process stopped" in orphan["manual_step"]
    assert backend.targets and not [c for c in backend.calls if c[0].startswith("delete")]
    sweep = cleanup.cleanup(SETTINGS, tmp_path / "RESOURCES.md")
    assert [(r["name"], r["action"]) for r in sweep] == [("fsi-hc2-lora-88a", "manual_cleanup")]


def test_an_interrupted_adapter_create_is_a_possible_orphan_that_keeps_the_target(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    s.wait_target()
    adapter = s.plan.adapters[0]
    real = s.backend.create_adapter

    def put_then_interrupt(name, body):
        real(name, body)
        raise KeyboardInterrupt

    s.backend.create_adapter = put_then_interrupt
    with pytest.raises(KeyboardInterrupt):
        s.create_adapter(adapter)
    assert {r.name: r.status for r in cleanup.read_registry(tmp_path / "RESOURCES.md")}[adapter.name] == \
        "create_outcome_unknown"
    with pytest.raises(managed.OwnershipError, match="refusing to delete the target"):
        s.teardown()
    assert set(s.receipt["possible_orphans"]) == {adapter.name}
    assert not [c for c in s.backend.calls if c[0].startswith("delete")]


def test_a_refused_create_reports_nothing_owned_not_manual_cleanup(tmp_path, monkeypatch, capsys):
    s, clock = serving(tmp_path, Refusing(), lifetime_minutes=5, max_usd=5)
    with pytest.raises(RuntimeError, match="409"):
        s.create_target()
    result = managed.guard(s, tmp_path / "lifecycle.json", sleep=clock.sleep)
    assert result["guard"] == "nothing owned at delete_by" and "manual_cleanup_required" not in result
    assert result["teardown"]["nothing_owned"].startswith("The create was refused")
    assert s.receipt["status"] == "nothing_owned" and "possible_orphans" not in s.receipt
    assert managed.guard(s, tmp_path / "lifecycle.json", sleep=clock.sleep)["guard"].startswith("nothing owned")
    assert load_runner().teardown(s, sleep=[].append) is True and capsys.readouterr().err == ""
    # The CLI exits 0: there is nothing for a person to clean.
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(json.dumps(plan_dict(lifetime_minutes=5, max_usd=5)), encoding="utf-8")
    monkeypatch.setattr(managed, "_settings", lambda: SETTINGS)
    monkeypatch.setattr(managed, "_credential", lambda settings: None)
    monkeypatch.setattr(managed, "make_backend", lambda *args: s.backend)
    monkeypatch.setattr(managed, "ROOT", tmp_path)
    assert managed.main(["teardown", "--plan", str(plan_path), "--receipt", str(tmp_path / "lifecycle.json")]) == 0
    assert "nothing_owned" in json.loads(capsys.readouterr().out)
    assert not [c for c in s.backend.calls if c[0].startswith("delete")]


def test_an_adapter_create_is_not_sent_again_after_an_unknown_outcome(tmp_path):
    s, clock = serving(tmp_path, UnansweredAdapter())
    s.create_target()
    s.wait_target()
    adapter = s.plan.adapters[1]  # fsi-hc2-rft5-88a: its PUT gets a 503
    with pytest.raises(RuntimeError, match="503"):
        s.create_adapter(adapter)
    first = json.loads(json.dumps(s.receipt["adapters"][adapter.name]))
    del s.backend.adapters[adapter.name]  # the next GET finds nothing
    clock.now += timedelta(minutes=2)
    with pytest.raises(RuntimeError, match="not permission to repeat"):
        s.create_adapter(adapter)
    assert s.backend.calls.count(("create_adapter", adapter.name)) == 1
    assert s.receipt["adapters"][adapter.name] == first  # the original request window is kept
    assert not managed.accepted(first) and adapter.name in s.possible_orphans()


def test_an_accepted_adapter_that_disappears_is_not_recreated_and_the_target_is_still_freed(tmp_path):
    s, clock = serving(tmp_path)
    s.create_target()
    s.wait_target()
    adapter = s.plan.adapters[0]
    s.create_adapter(adapter)
    first = json.loads(json.dumps(s.receipt["adapters"][adapter.name]))
    del s.backend.adapters[adapter.name]
    clock.now += timedelta(minutes=2)
    with pytest.raises(RuntimeError, match="not permission to repeat"):
        s.create_adapter(adapter)
    assert s.backend.calls.count(("create_adapter", adapter.name)) == 1
    assert s.receipt["adapters"][adapter.name] == first
    result = s.teardown()
    assert "already_absent_at" in result["adapters"][adapter.name]
    assert "confirmed_absent_at" in result["target"] and s.receipt["status"] == "deleted"
    statuses = {r.name: r.status for r in cleanup.read_registry(tmp_path / "RESOURCES.md")}
    assert statuses == {"fsi-hc2-lora-88a": "deleted", adapter.name: "already_absent"}


# ---------------------------------------------------------------- round-7 review fixes (F731, F732)


def foreign_row(tmp_path, name="fsi-hc2-lora-88a", kind="managed_compute_deployment", status="create_outcome_unknown"):
    """Another operation's unresolved row: same name and type, written by some other receipt."""
    cleanup.record_resource(name, kind, owner_task="T77", registry=tmp_path / "RESOURCES.md", status=status,
                            delete_by="2026-12-14T18:00:00+00:00")


@pytest.mark.parametrize("backend", [Refusing, FakeBackend])
def test_a_fresh_create_never_relabels_another_operations_open_row(tmp_path, backend):
    foreign_row(tmp_path)
    s, _ = serving(tmp_path, backend())
    with pytest.raises(managed.OwnershipError, match="did not write.*owner T77.*No create was sent"):
        s.create_target()
    assert ("create_target", "fsi-hc2-lora-88a") not in s.backend.calls
    assert "create_requested_at" not in s.receipt and "registry_row" not in s.receipt
    rows = [(r.owner_task, r.status) for r in cleanup.read_registry(tmp_path / "RESOURCES.md")]
    assert rows == [("T77", "create_outcome_unknown")]
    sweep = cleanup.cleanup(SETTINGS, tmp_path / "RESOURCES.md")
    assert [(r["name"], r["owner_task"], r["action"]) for r in sweep] == [("fsi-hc2-lora-88a", "T77", "manual_cleanup")]
    assert s.teardown()["nothing_owned"] == "No create was sent"
    assert [(r.owner_task, r.status) for r in cleanup.read_registry(tmp_path / "RESOURCES.md")] == rows


def test_a_same_name_target_in_another_account_sharing_the_registry_is_refused(tmp_path):
    first, _ = serving(tmp_path)
    first.create_target()
    other = SimpleNamespace(**{**vars(SETTINGS), "account_resource_id": SETTINGS.account_resource_id + "-other"})
    second = managed.ManagedServing(FakeBackend(), first.plan, other, tmp_path / "other.json",
                                    registry=tmp_path / "RESOURCES.md", execute=True, approve_billable=True)
    with pytest.raises(managed.OwnershipError, match="did not write"):
        second.create_target()
    assert second.backend.calls == [("get_target", "fsi-hc2-lora-88a")]
    assert [r.status for r in cleanup.read_registry(tmp_path / "RESOURCES.md")] == ["active"]


def test_an_adapter_create_never_relabels_another_operations_open_row(tmp_path):
    s, _ = serving(tmp_path, Refusing())
    s.receipt.update(create_requested_at="2026-12-14T15:00:00+00:00", create_accepted_at="2026-12-14T15:00:01+00:00",
                     delete_by="2026-12-14T16:40:00+00:00")
    adapter = s.plan.adapters[0]
    foreign_row(tmp_path, adapter.name, "adapter_deployment")
    with pytest.raises(managed.OwnershipError, match="did not write"):
        s.create_adapter(adapter)
    assert ("create_adapter", adapter.name) not in s.backend.calls
    assert [(r.owner_task, r.status) for r in cleanup.read_registry(tmp_path / "RESOURCES.md")] == [
        ("T77", "create_outcome_unknown")]


def test_transitions_touch_only_this_receipts_row(tmp_path):
    s, _ = serving(tmp_path)
    s.create_target()
    s.wait_target()
    # Another operation's open row for the same name appears beside this receipt's own row.
    with (tmp_path / "RESOURCES.md").open("a", encoding="utf-8") as registry:
        registry.write("| fsi-hc2-lora-88a | managed_compute_deployment | 2026-12-14T14:00:00+00:00 | T77 | "
                       "2026-12-14T18:00:00+00:00 | create_outcome_unknown |\n")
    s.teardown()
    rows = [(r.owner_task, r.status) for r in cleanup.read_registry(tmp_path / "RESOURCES.md")]
    assert rows == [("T88", "deleted"), ("T77", "create_outcome_unknown")]
    sweep = cleanup.cleanup(SETTINGS, tmp_path / "RESOURCES.md")
    assert [(r["owner_task"], r["action"]) for r in sweep] == [("T77", "manual_cleanup")]


def kill_after_the_row(monkeypatch, tmp_path):
    """The row is written, then the process dies before create_requested_at is saved."""
    real = cleanup.record_resource

    def write_then_die(*args, **kwargs):
        real(*args, **kwargs)
        raise KeyboardInterrupt

    monkeypatch.setattr(cleanup, "record_resource", write_then_die)
    return lambda: monkeypatch.setattr(cleanup, "record_resource", real)


def test_a_stop_before_the_target_create_left_closes_its_row_at_teardown(tmp_path, monkeypatch):
    s, clock = serving(tmp_path)
    restore = kill_after_the_row(monkeypatch, tmp_path)
    with pytest.raises(KeyboardInterrupt):
        s.create_target()
    restore()
    resumed = managed.ManagedServing(s.backend, s.plan, SETTINGS, tmp_path / "lifecycle.json",
                                     registry=tmp_path / "RESOURCES.md", sleep=clock.sleep, clock=clock)
    assert "registry_row" in resumed.receipt and "create_requested_at" not in resumed.receipt
    assert [r.status for r in cleanup.read_registry(tmp_path / "RESOURCES.md")] == ["create_requested"]
    assert resumed.teardown()["nothing_owned"] == "No create was sent"
    assert [r.status for r in cleanup.read_registry(tmp_path / "RESOURCES.md")] == ["not_sent"]
    assert cleanup.cleanup(SETTINGS, tmp_path / "RESOURCES.md") == []
    assert not [c for c in s.backend.calls if c[0].startswith(("create", "delete"))]


def test_a_retry_after_that_stop_reuses_its_own_row(tmp_path, monkeypatch):
    s, clock = serving(tmp_path)
    restore = kill_after_the_row(monkeypatch, tmp_path)
    with pytest.raises(KeyboardInterrupt):
        s.create_target()
    restore()
    resumed = managed.ManagedServing(s.backend, s.plan, SETTINGS, tmp_path / "lifecycle.json",
                                     registry=tmp_path / "RESOURCES.md", sleep=clock.sleep, clock=clock,
                                     execute=True, approve_billable=True)
    resumed.create_target()
    assert [r.status for r in cleanup.read_registry(tmp_path / "RESOURCES.md")] == ["active"]
    assert s.backend.calls.count(("create_target", "fsi-hc2-lora-88a")) == 1


def test_a_stop_before_an_adapter_create_left_closes_its_row_and_frees_the_target(tmp_path, monkeypatch):
    s, _ = serving(tmp_path)
    s.create_target()
    s.wait_target()
    adapter = s.plan.adapters[0]
    restore = kill_after_the_row(monkeypatch, tmp_path)
    with pytest.raises(KeyboardInterrupt):
        s.create_adapter(adapter)
    restore()
    assert "create_requested_at" not in s.receipt["adapters"][adapter.name]
    result = s.teardown()
    assert "confirmed_absent_at" in result["target"] and adapter.name not in s.receipt.get("possible_orphans", {})
    statuses = {r.name: r.status for r in cleanup.read_registry(tmp_path / "RESOURCES.md")}
    assert statuses == {"fsi-hc2-lora-88a": "deleted", adapter.name: "not_sent"}
    assert cleanup.cleanup(SETTINGS, tmp_path / "RESOURCES.md") == []
