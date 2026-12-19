"""Real SDK/httpx boundary checks using MockTransport, without cloud access.

Most tests substitute the original R1 registration boundary with the runtime
fixture. The final integration uses the real payload and registration verifiers.
The SDK, serialization, request hooks, journal and byte proofs are real. These
tests do not claim a live service result, live lease or durable worker.
"""
import base64
from copy import deepcopy
from datetime import UTC, datetime, timedelta
from email import policy
from email.parser import BytesParser
import json
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest

from fsi_ft.clients import RequestNotSentError
from labs.hc4 import r0, training_journal as journal, training_mutations as mutations
from labs.hc4.tests.test_training_runtime import work, seal, write
from labs.hc4.tests.test_training_payload import prepared_input


def jwt(tenant="fixture"):
    payload = base64.urlsafe_b64encode(json.dumps({"tid": tenant}).encode()).decode().rstrip("=")
    return "fixture." + payload + ".signature"


@pytest.fixture
def wire(work):
    source = work.root / mutations.SOURCE
    source.write_bytes(Path(mutations.__file__).read_bytes())
    work.reg["source_sha256"][mutations.SOURCE] = r0.sha(source)
    work.reg["coordination_root"] = str(work.root)
    seal(work.reg, "registration_sha256")
    write(work.folder / "registration.json", work.reg)
    work.runner = work.instance()
    work.route = work.runner.actual_transport()
    work.checks["actual_transport"] = work.route
    work.http_calls, work.token_calls, work.responses = [], [], []
    work.settings = SimpleNamespace(account_resource_id="/FIXTURE/secondary/", account_name="secondary",
        project_name="test", tenant_id="fixture", project_endpoint="https://" + "secondary.services.ai.azure.com/api/projects/test")
    def provider():
        work.token_calls.append(1)
        return jwt()
    def handler(request):
        work.http_calls.append({"method": request.method, "url": str(request.url), "body": request.read()})
        if work.responses:
            return work.responses.pop(0)
        if request.url.path.endswith("/files"):
            media = request.headers["Content-Type"]
            mime = BytesParser(policy=policy.default).parsebytes(
                ("Content-Type: " + media + "\r\n\r\n").encode() + request.read())
            parts = {part.get_param("name", header="content-disposition"): part for part in mime.iter_parts()}
            part = parts["file"]
            filename = part.get_filename()
            split = "validation" if filename.startswith("validation") else "train"
            assert part.get_payload(decode=True) == work.raw[split]
            return httpx.Response(200, json={"id": "file-" + split, "filename": filename,
                "bytes": len(work.raw[split]), "purpose": "fine-tune", "created_at": work.now.timestamp(), "object": "file"})
        body = json.loads(request.read())
        work.job = {**body, "id": "ftjob-owned", "status": "queued", "created_at": work.now.timestamp(),
                    "estimated_finish": None, "finished_at": None, "seed": None, "object": "fine_tuning.job"}
        return httpx.Response(200, json=work.job)
    def build(**kwargs):
        values = {"root": work.root, "execute": True, "approve_billable": True, "verify_registration": work.verifier,
                  "settings": work.settings, "token_provider": provider, "http_transport": httpx.MockTransport(handler),
                  "enabled": lambda: work.enabled, **kwargs}
        return mutations.make_mutations(work.folder / "registration.json", **values)
    work.build = build
    work.transport = build()
    def upload(split):
        accepted = work.runner.upload(split, work.transport.upload, **work.checks)
        raw = accepted["response"]
        observed = {"method": "GET", "transport": work.route, "object_id": raw["id"], "response": raw,
            "response_sha256": journal.digest(raw), "observed_at": work.now.isoformat(),
            "download": {"method": "GET", "transport": work.route, "object_id": raw["id"],
                "observed_at": work.now.isoformat(), "content": work.raw[split]}}
        work.runner.verify_upload(split, observed)
        return accepted
    work.live_upload = upload
    def create():
        return work.runner.create(work.transport.create, queues=work.queues(), **work.checks)
    work.live_create = create
    yield work
    if not work.transport._closed:
        work.transport.close()


def test_actual_sdk_upload_and_create_use_exact_registered_project_route(wire):
    wire.authorize()
    assert wire.transport.actual_transport == wire.route
    wire.live_upload("train")
    wire.live_upload("validation")
    accepted = wire.live_create()
    assert accepted["object_id"] == "ftjob-owned"
    assert len(wire.http_calls) == 3 and len(wire.token_calls) == 3
    assert [call["method"] for call in wire.http_calls] == ["POST", "POST", "POST"]
    assert all("/api/projects/test/openai/v1/" in call["url"] for call in wire.http_calls)
    body = json.loads(wire.http_calls[-1]["body"])
    assert body == {"model": "gpt-oss-120b", "suffix": "fsi-hc4-fixture", "trainingType": "GlobalStandard",
        "method": {"type": "supervised", "supervised": {"hyperparameters": {"batch_size": 1, "n_epochs": 1, "learning_rate_multiplier": .3}}},
        "training_file": "file-train", "validation_file": "file-validation"}
    assert wire.transport.client.max_retries == 0 and wire.transport._http.follow_redirects is False


@pytest.mark.parametrize("execute,approve", [(False, False), (True, False), (False, True)])
def test_billable_flags_are_required_before_constructing_mutation_client(wire, execute, approve):
    before = wire.verifies
    with pytest.raises(Exception):
        wire.build(execute=execute, approve_billable=approve)
    assert wire.verifies == before and not wire.http_calls and not wire.token_calls


def test_current_frozen_registration_cannot_use_unregistered_mutation_source(wire):
    wire.reg["source_sha256"].pop(mutations.SOURCE)
    seal(wire.reg, "registration_sha256")
    write(wire.folder / "registration.json", wire.reg)
    with pytest.raises(ValueError, match="not bound"):
        wire.build()
    assert not wire.http_calls


def test_direct_callback_without_runtime_intent_never_authenticates_or_posts(wire):
    entry = wire.manifest["files"]["train"]
    request = {"filename": Path(entry["path"]).name, "purpose": "fine-tune", "bytes": len(wire.raw["train"]), "content_sha256": entry["sha256"]}
    with pytest.raises(FileNotFoundError):
        wire.transport.upload(request, wire.raw["train"], lambda: None)
    assert not wire.http_calls and not wire.token_calls


def test_sdk_http_outside_callback_context_is_refused_before_network(wire):
    with pytest.raises(ValueError, match="owning mutation"):
        wire.transport.client.files.create(file=("unsafe.jsonl", b"{}\n"), purpose="fine-tune")
    assert not wire.http_calls and not wire.token_calls


def test_delayed_authentication_checks_deadline_at_actual_http_send(wire):
    wire.authorize()
    def delayed():
        wire.advance(1200)
        return jwt()
    wire.transport._provider = delayed
    with pytest.raises(ValueError, match="expired"):
        wire.live_upload("train")
    assert not wire.http_calls
    assert journal._read(wire.folder / "journal/upload_train/error.json")["status"] == "unknown"
    assert wire.transport._operation is None


def test_pre_send_callback_runs_after_token_before_mock_transport(wire):
    wire.authorize()
    events = []
    def provider():
        events.append("token")
        return jwt()
    wire.transport._provider = provider
    original = wire.transport.upload
    def upload(request, raw, before_send):
        def checked():
            events.append("before_send")
            assert len(wire.http_calls) == 0
            before_send()
        return original(request, raw, checked)
    wire.runner.upload("train", upload, **wire.checks)
    assert events == ["token", "before_send"] and len(wire.http_calls) == 1


@pytest.mark.parametrize("defect", ["foreign-route", "account-route", "retries", "redirects", "hooks", "resource", "disabled"])
def test_route_resource_or_client_policy_drift_refuses_actual_post(wire, defect):
    wire.authorize()
    if defect == "foreign-route":
        wire.transport.client.base_url = "https://foreign.example.invalid/openai/v1/"
    elif defect == "account-route":
        wire.transport.client.base_url = "https://" + "secondary.services.ai.azure.com/openai/v1/"
    elif defect == "retries":
        wire.transport.client.max_retries = 1
    elif defect == "redirects":
        wire.transport._http.follow_redirects = True
    elif defect == "hooks":
        wire.transport._http.event_hooks["request"] = []
    elif defect == "resource":
        wire.settings.tenant_id = "wrong-tenant"
    else:
        wire.enabled = False
    with pytest.raises(ValueError):
        wire.live_upload("train")
    assert not wire.http_calls


@pytest.mark.parametrize("replacement", ["not-a-jwt", jwt("wrong-tenant"), None])
def test_credential_shape_and_tenant_are_checked_without_exposing_token(wire, replacement):
    wire.authorize()
    wire.transport._provider = lambda: replacement
    with pytest.raises(RequestNotSentError) as caught:
        wire.live_upload("train")
    if replacement:
        assert replacement not in str(caught.value)
    assert not wire.http_calls


def test_provider_error_is_sanitized_before_any_post(wire):
    wire.authorize()
    def failed():
        raise RuntimeError("PRIVATE_TOKEN_SENTINEL")
    wire.transport._provider = failed
    with pytest.raises(RequestNotSentError) as caught:
        wire.live_upload("train")
    assert "PRIVATE_TOKEN_SENTINEL" not in str(caught.value) and not wire.http_calls


@pytest.mark.parametrize("field,value", [("bytes", 1), ("purpose", "assistants"), ("filename", "other.jsonl"), ("content_sha256", "a" * 64)])
def test_upload_metadata_drift_or_unregistered_file_is_refused(wire, field, value):
    wire.authorize()
    original = wire.transport.upload
    def changed(request, raw, callback):
        return original({**request, field: value}, raw, callback)
    with pytest.raises(ValueError):
        wire.runner.upload("train", changed, **wire.checks)
    assert not wire.http_calls and not wire.token_calls


def test_in_memory_upload_change_cannot_pass_registered_file_check(wire):
    wire.authorize()
    def altered(request, raw, callback):
        changed = raw + b"extra"
        request = {**request, "bytes": len(changed), "content_sha256": mutations._sha_bytes(changed)}
        return wire.transport.upload(request, changed, callback)
    with pytest.raises(ValueError, match="registered"):
        wire.runner.upload("train", altered, **wire.checks)
    assert not wire.http_calls


@pytest.mark.parametrize("field,value", [("training_file", "file-foreign"), ("suffix", "fsi-hc4-other"), ("seed", 42)])
def test_create_requires_exact_verified_uploads_and_template(wire, field, value):
    wire.authorize()
    wire.live_upload("train")
    wire.live_upload("validation")
    before = len(wire.http_calls)
    def altered(request, callback):
        return wire.transport.create({**request, field: value}, callback)
    with pytest.raises(ValueError):
        wire.runner.create(altered, queues=wire.queues(), **wire.checks)
    assert len(wire.http_calls) == before


@pytest.mark.parametrize("status", [429, 500, 307])
def test_http_error_or_redirect_never_retries_and_preserves_safe_status(wire, status):
    wire.authorize()
    wire.responses.append(httpx.Response(status, headers={"Location": "https://redirect.example.invalid/"},
        json={"error": {"message": "PRIVATE_SERVICE_SENTINEL", "type": "fixture"}}))
    with pytest.raises(mutations.MutationServiceError) as caught:
        wire.live_upload("train")
    assert caught.value.status_code == status
    assert "PRIVATE_SERVICE_SENTINEL" not in str(caught.value) and "redirect.example.invalid" not in str(caught.value)
    assert len(wire.http_calls) == 1


def test_actual_wrong_http_method_is_rejected_by_send_hook(wire, monkeypatch):
    wire.authorize()
    raw_files = wire.transport.client.files.with_raw_response
    monkeypatch.setattr(raw_files, "create", lambda **kwargs: wire.transport.client.get("files", cast_to=dict))
    with pytest.raises(ValueError, match="HTTP method"):
        wire.live_upload("train")
    assert not wire.http_calls


def test_parallel_or_nested_callback_cannot_mix_operation_context(wire):
    wire.authorize()
    original = wire.transport.upload
    nested = []
    def wrapped(request, raw, before_send):
        def provider():
            with pytest.raises(mutations.MutationBusy):
                original(request, raw, before_send)
            nested.append(1)
            return jwt()
        wire.transport._provider = provider
        return original(request, raw, before_send)
    wire.runner.upload("train", wrapped, **wire.checks)
    assert nested == [1] and len(wire.http_calls) == 1


def test_prior_journal_acknowledgment_or_error_prevents_direct_replay(wire):
    wire.authorize()
    wire.live_upload("train")
    request = wire.runner._read("upload_train-request.json")["request"]
    with pytest.raises(ValueError, match="Prior acknowledgment"):
        wire.transport.upload(request, wire.raw["train"], lambda: None)
    assert len(wire.http_calls) == 1


def test_transport_fingerprint_contains_no_clear_resource_id_or_endpoint(wire):
    value = json.dumps(wire.transport.actual_transport)
    assert "/fixture/secondary" not in value.lower() and ".services.ai.azure.com" not in value


def test_final_pre_send_check_has_no_filesystem_hashing_after_it(wire, monkeypatch):
    wire.authorize()
    after = []
    original_sha = r0.sha
    def checked_sha(path):
        assert not after, "Filesystem hashing ran after final admission"
        return original_sha(path)
    monkeypatch.setattr(r0, "sha", checked_sha)
    def upload(request, raw, callback):
        def last_check():
            callback()
            after.append(1)
        return wire.transport.upload(request, raw, last_check)
    wire.runner.upload("train", upload, **wire.checks)
    assert after == [1] and len(wire.http_calls) == 1


def test_slow_wire_validation_still_faces_final_deadline_check(wire, monkeypatch):
    wire.authorize()
    original = wire.transport._wire
    def slow(request, context):
        original(request, context)
        wire.advance(1200)
    monkeypatch.setattr(wire.transport, "_wire", slow)
    with pytest.raises(ValueError, match="expired"):
        wire.live_upload("train")
    assert not wire.http_calls


def test_actual_multipart_bytes_are_checked_after_sdk_serialization(wire, monkeypatch):
    wire.authorize()
    raw_files = wire.transport.client.files.with_raw_response
    original = raw_files.create
    def swapped(**kwargs):
        filename, content, media = kwargs["file"]
        return original(**{**kwargs, "file": (filename, content + b"unregistered", media)})
    monkeypatch.setattr(raw_files, "create", swapped)
    with pytest.raises(ValueError, match="Actual multipart"):
        wire.live_upload("train")
    assert not wire.http_calls


def test_actual_job_json_is_checked_after_sdk_transformation(wire, monkeypatch):
    wire.authorize()
    wire.live_upload("train")
    wire.live_upload("validation")
    before = len(wire.http_calls)
    raw_jobs = wire.transport.client.fine_tuning.jobs.with_raw_response
    original = raw_jobs.create
    def swapped(**kwargs):
        modified = deepcopy(kwargs)
        modified["method"]["supervised"]["hyperparameters"]["n_epochs"] = 2
        return original(**modified)
    monkeypatch.setattr(raw_jobs, "create", swapped)
    with pytest.raises(ValueError, match="Actual job JSON"):
        wire.live_create()
    assert len(wire.http_calls) == before


def test_unknown_network_timeout_sends_once_and_exposes_no_service_message(wire):
    wire.authorize()
    attempts = []
    def timeout(request):
        attempts.append(1)
        raise httpx.ReadTimeout("PRIVATE_NETWORK_SENTINEL", request=request)
    wire.transport.close()
    wire.transport = wire.build(http_transport=httpx.MockTransport(timeout))
    with pytest.raises(mutations.MutationServiceError) as caught:
        wire.live_upload("train")
    assert attempts == [1] and caught.value.status_code is None
    assert "PRIVATE_NETWORK_SENTINEL" not in str(caught.value)
    assert journal._read(wire.folder / "journal/upload_train/error.json")["status"] == "unknown"


def test_real_registration_verifier_constructs_transport_and_guards_mocked_upload(tmp_path, monkeypatch, prepared_input):
    """Real verifier stack; R1 admission/Settings and service replies are fixtures.

    Guard/lease callbacks supply explicit offline receipts to the real runtime
    validators. They establish no live process supervision or resource lease.
    """
    from labs.hc4 import training_payload as payload, training_registration as registration
    from labs.hc4 import training_runtime as runtime, training_transport as transport
    from labs.hc4.tests.test_training_transport import settings
    original_root = Path(registration.__file__).resolve().parents[2]
    assert mutations.SOURCE in registration.SOURCES
    for relative in registration.SOURCES:
        destination = tmp_path / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((original_root / relative).read_bytes())
    price = tmp_path / registration.PRICE_PATH
    price.parent.mkdir(parents=True, exist_ok=True)
    price.write_bytes((original_root / registration.PRICE_PATH).read_bytes())
    def configured(path):
        alias = {".env": "primary", ".env.round3-secondary": "secondary"}[Path(path).name]
        return settings(alias)
    monkeypatch.setattr(transport.Settings, "load", configured)
    resources = {alias: transport.bind_resource(alias, settings(alias)) for alias in ("primary", "secondary")}
    admission, _, _, admission_calls = prepared_input(pack="banking77", rung="sft")
    prepared = tmp_path / "outputs/real-prepared"
    manifest = payload.prepare(admission, prepared,
        resource_hashes={alias: value["account_sha256"] for alias, value in resources.items()}, root=tmp_path)
    assert payload.verify(prepared / "payload-manifest.json", root=tmp_path) == manifest
    operation = tmp_path / "outputs/real-runtime"
    reg = registration.prepare(prepared / "payload-manifest.json", operation,
        attempt_id="mutation-integration-90a", suffix="fsi-hc4-mutation-integration", root=tmp_path)
    assert registration.verify(operation / "registration.json", root=tmp_path) == reg
    assert reg["source_sha256"][mutations.SOURCE] == r0.sha(mutations.__file__)
    clock = datetime(2030, 1, 1, tzinfo=UTC)
    runner = runtime.TrainingRuntime(operation, root=tmp_path, verify_registration=registration.verify,
        enabled=lambda: True, now=lambda: clock, monotonic=lambda: 0.0)
    arm = runner.arm()
    ready = runner.guard_ready(process_identity={"pid": 456, "started_at": clock.isoformat()})
    def guard(receipt):
        return receipt == ready and receipt["armed_sha256"] == arm["receipt_sha256"]
    def lease(resource, current_registration):
        return {"held": True, "resource": resource, "attempt_id": reg["attempt_id"],
            "registration_sha256": current_registration["registration_sha256"], "observed_at": clock.isoformat(),
            "valid_until": (clock + timedelta(minutes=5)).isoformat()}
    queue = seal({"schema_version": 1, "task": "T90", "started_at": clock.isoformat(), "finished_at": clock.isoformat(),
        "source_sha256": r0.sha(transport.__file__), "queues": {alias: {"resource": resource, "complete": True,
            "started_at": clock.isoformat(), "finished_at": clock.isoformat(), "page_counts": [0], "jobs": []}
            for alias, resource in resources.items()}}, "snapshot_sha256")
    runner.authorize(lambda: queue, check_guard=guard, check_lease=lease, execute=True, approve_billable=True)
    raw = (tmp_path / manifest["files"]["train"]["path"]).read_bytes()
    calls = []
    def service(request):
        assert request.method == "POST" and request.url.path.endswith("/api/projects/project-fixture/openai/v1/files")
        assert (operation / "journal/upload_train/intent.json").exists()
        media = request.headers["Content-Type"]
        mime = BytesParser(policy=policy.default).parsebytes(("Content-Type: " + media + "\r\n\r\n").encode() + request.read())
        parts = {part.get_param("name", header="content-disposition"): part for part in mime.iter_parts()}
        assert parts["file"].get_payload(decode=True) == raw
        calls.append(1)
        return httpx.Response(200, json={"id": "file-real-integration", "filename": parts["file"].get_filename(),
            "purpose": "fine-tune", "bytes": len(raw), "created_at": clock.timestamp(), "object": "file"})
    client = mutations.make_mutations(operation / "registration.json", root=tmp_path,
        execute=True, approve_billable=True, enabled=lambda: True, token_provider=lambda: jwt("fixture-tenant"),
        http_transport=httpx.MockTransport(service))
    try:
        result = runner.upload("train", client.upload, actual_transport=client.actual_transport,
                               check_lease=lease, check_guard=guard)
    finally:
        client.close()
    assert result["object_id"] == "file-real-integration" and calls == [1]
    assert client.actual_transport == runner.actual_transport()
    assert len(admission_calls) >= 7
    assert not (operation / "journal/create_job").exists()
