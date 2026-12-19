"""Restricted project-route POST callbacks for the HC4 finite runtime.

This module is not a training entrypoint. It requires a newly verified
registration that includes this source, the runtime's already-written intent,
and the caller's live admission callback. There is no CLI, guard launcher,
resource lease or automatic retry. Read and known-job cancellation use the
separate training_transport module. Responses remain raw service JSON.
"""
from __future__ import annotations

import base64
from contextlib import contextmanager
from copy import deepcopy
from email import policy
from email.parser import BytesParser
import hashlib
import json
import os
from pathlib import Path
import threading

import httpx
from openai import OpenAI

from fsi_ft.clients import RequestNotSentError, _TenantBoundCredential
from fsi_ft.config import Settings
from fsi_ft.gates import require_billable
from labs.hc4 import grader_project_probe as probe, r0, training, training_journal as journal
from labs.hc4 import training_registration, training_runtime, training_transport


SOURCE = "labs/hc4/training_mutations.py"
TIMEOUT_SECONDS = 90


class MutationBusy(RuntimeError):
    """One callback already owns this client's operation context."""


class MutationServiceError(RuntimeError):
    """A sanitized service error retaining the status needed by the journal."""
    def __init__(self, kind, status_code=None):
        self.status_code = status_code if type(status_code) is int else None
        super().__init__("HC4 mutation failed (" + kind + ")" +
                         ("; HTTP " + str(self.status_code) if self.status_code is not None else ""))


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _sha_bytes(value):
    return hashlib.sha256(value).hexdigest()


class MutationTransport:
    """One exact upload or create POST at a time, through a real SDK client.

    ``http_transport`` accepts only httpx.MockTransport for offline checks.
    Live construction uses HTTPTransport(retries=0). ``token_provider`` and
    ``verify_registration`` are explicit injection boundaries for tests; their
    live defaults use the mapped tenant and the independent registration proof.
    ``before_send`` always runs after token retrieval, at the httpx request
    hook immediately before transport.send, and its error prevents the POST.
    The external worker must additionally bound total callback wall time.
    """

    def __init__(self, registration_path, *, root, execute=False, approve_billable=False,
                 verify_registration=training_registration.verify, settings=None,
                 token_provider=None, http_transport=None, enabled=None):
        require_billable(execute=execute, approve_billable=approve_billable)
        self.root = Path(root).resolve()
        self.registration_path = (self.root / registration_path).resolve()
        _require(self.registration_path.is_relative_to(self.root / "outputs")
                 and self.registration_path.name == "registration.json", "Use the original runtime registration under outputs")
        self.registration_file_sha256 = r0.sha(self.registration_path)
        self.registration = training_runtime.validate_registration(verify_registration(self.registration_path, root=self.root))
        _require(self.registration.get("source_sha256", {}).get(SOURCE) == r0.sha(__file__)
                 and r0.sha(self.root / SOURCE) == r0.sha(__file__), "Mutation source is not bound by this prospective registration")
        self.coordination = Path(self.registration["coordination_root"]).resolve()
        _require(self.root.is_relative_to(self.coordination), "Coordination root must contain this source snapshot")
        self.enabled = enabled or (lambda: r0.enabled(root=self.coordination))
        self.alias = self.registration["resource_alias"]
        self.settings = settings or Settings.load(self.coordination / training.RESOURCE_ENV_FILES[self.alias])
        self.resource = self.registration["resources"][self.alias]
        _require(training_transport.bind_resource(self.alias, self.settings) == self.resource,
                 "Actual settings differ from the registered project resource")
        self.runtime = training_runtime.TrainingRuntime(self.registration_path.parent, root=self.root,
            verify_registration=verify_registration, enabled=self.enabled)
        _require(self.runtime.reg == self.registration and r0.sha(self.registration_path) == self.registration_file_sha256,
                 "Runtime registration changed during transport construction")
        self._lock = threading.Lock()
        self._operation = None
        self._spent = set()
        self._closed = False
        self._base_url = probe.project_url(self.settings)
        if token_provider is None:
            from azure.identity import get_bearer_token_provider
            from labs.round2.scoped_host import ScopedCliCredential
            token_provider = get_bearer_token_provider(
                _TenantBoundCredential(ScopedCliCredential(self.settings), self.settings.tenant_id), probe.SCOPE)
        _require(callable(token_provider), "A tenant-bound token provider is required")
        self._provider = token_provider
        _require(http_transport is None or isinstance(http_transport, httpx.MockTransport),
                 "Only MockTransport may replace the non-retrying live HTTP transport")
        self._hook = self._before_http
        self._http = httpx.Client(timeout=TIMEOUT_SECONDS, follow_redirects=False,
            transport=http_transport or httpx.HTTPTransport(retries=0), event_hooks={"request": [self._hook]})
        self.client = OpenAI(base_url=self._base_url, api_key=self._token, timeout=TIMEOUT_SECONDS,
                             max_retries=0, http_client=self._http)
        self._identity()

    @property
    def actual_transport(self):
        """Derive from the actual SDK URL and normalized configured account ID."""
        return journal.transport(self.settings.account_resource_id.rstrip("/").casefold(), str(self.client.base_url),
                                 route="project", scope=probe.SCOPE, api_version="v1")

    def _identity(self):
        _require(not self._closed and self.enabled() is True, "Coordinator disabled or mutation client closed")
        _require(training_transport.bind_resource(self.alias, self.settings) == self.resource
                 and str(self.client.base_url) == self._base_url == probe.project_url(self.settings)
                 and self.actual_transport == self.runtime.actual_transport(), "Actual mutation resource or SDK project route changed")
        _require(self.client.max_retries == 0 and self.client._client is self._http
                 and self._http.follow_redirects is False
                 and self._http.event_hooks.get("request") == [self._hook],
                 "Mutation HTTP client, no-retry policy or admission hook changed")
        _require(r0.sha(self.registration_path) == self.registration_file_sha256
                 and r0.sha(__file__) == self.registration["source_sha256"][SOURCE]
                 and r0.sha(self.root / SOURCE) == self.registration["source_sha256"][SOURCE],
                 "Registered mutation source or operation changed")

    def _context(self):
        context = self._operation
        _require(context is not None and context["thread"] == threading.get_ident(),
                 "HTTP requests require the owning mutation callback context")
        return context

    def _intent(self, kind, request):
        binding = self.runtime._binding(kind, request)
        _require(journal.read_binding(self.runtime.journal, kind) == binding,
                 "Mutation lacks the exact runtime operation intent")
        intent = journal._stored_intent(self.runtime.journal, kind)
        _require(intent.get("pid") == os.getpid(), "Mutation intent belongs to another process")
        directory = self.runtime.journal / kind
        _require(not any((directory / name).exists() for name in ("accepted.json", "resolution.json", "error.json")),
                 "Prior acknowledgment or failure forbids another mutation dispatch")
        return binding

    @contextmanager
    def _action(self, kind, request, before_send, *, raw=None):
        _require(callable(before_send), "The finite runtime's live pre-send callback is required")
        if not self._lock.acquire(blocking=False):
            raise MutationBusy("Another mutation callback owns this client")
        try:
            self._identity()
            self.runtime._bindings()
            binding = self._intent(kind, request)
            _require(binding["binding_sha256"] not in self._spent, "This client already consumed the operation intent")
            self._spent.add(binding["binding_sha256"])
            self._operation = {"kind": kind, "request": deepcopy(request), "binding": binding, "raw": raw,
                "before_send": before_send, "thread": threading.get_ident(), "sends": 0, "auth_sha256": None,
                "pre_send_error": None}
            yield self._operation
        finally:
            self._operation = None
            self._lock.release()

    def _token(self):
        context = self._context()
        try:
            self._identity()
            token = self._provider()
            _require(isinstance(token, str) and bool(token), "Token provider returned no bearer token")
            pieces = token.split(".")
            _require(len(pieces) == 3, "The project route requires an Entra JWT")
            claims = json.loads(base64.urlsafe_b64decode(pieces[1] + "=" * (-len(pieces[1]) % 4)))
            _require(isinstance(claims, dict) and isinstance(claims.get("tid"), str)
                     and claims["tid"].casefold() == self.settings.tenant_id.casefold(), "Bearer token names another tenant")
            self._identity()
        except Exception as error:
            safe = RequestNotSentError("HC4 credential refused before HTTP send (" + type(error).__name__ + ")")
            context["pre_send_error"] = safe
            raise safe from None
        context["auth_sha256"] = _sha_bytes(("Bearer " + token).encode("utf-8"))
        return token

    def _upload_request(self, request, raw):
        _require(isinstance(request, dict) and set(request) == {"filename", "purpose", "bytes", "content_sha256"}
                 and type(raw) is bytes and request.get("purpose") == "fine-tune"
                 and type(request.get("bytes")) is int and request["bytes"] == len(raw) > 0
                 and request.get("content_sha256") == _sha_bytes(raw), "Upload request differs from its actual bytes")
        journal._id(request["filename"])
        manifest = self.runtime._bindings()
        matches = [split for split, entry in manifest["files"].items()
                   if Path(entry["path"]).name == request["filename"] and entry["sha256"] == request["content_sha256"]]
        _require(len(matches) == 1, "Upload is not one exact registered train or validation file")
        return "upload_" + matches[0]

    def _create_request(self, request):
        _require(isinstance(request, dict) and set(request) == set(self.registration["request_template"]) | {"training_file", "validation_file"},
                 "Create request includes unregistered or missing fields")
        expected = {**deepcopy(self.registration["request_template"]),
                    "training_file": self.runtime._file_id("train"), "validation_file": self.runtime._file_id("validation")}
        _require(journal.digest(request) == journal.digest(expected), "Create recipe, suffix or verified upload IDs changed")
        return expected

    def _wire(self, request, context):
        path = "files" if context["kind"].startswith("upload_") else "fine_tuning/jobs"
        _require(request.method == "POST" and str(request.url) == self._base_url + path,
                 "Mutation transport refuses this HTTP method or exact route")
        authorization = request.headers.get("Authorization", "")
        _require(context["auth_sha256"] is not None and _sha_bytes(authorization.encode("utf-8")) == context["auth_sha256"],
                 "Actual request authorization differs from its tenant-bound token")
        content = request.read()
        if path == "fine_tuning/jobs":
            body = json.loads(content, object_pairs_hook=journal._unique)
            expected = deepcopy(context["request"])
            expected.update(expected.pop("extra_body"))
            _require(journal.digest(body) == journal.digest(expected), "Actual job JSON differs from the registered request")
        else:
            media = request.headers.get("Content-Type", "")
            _require(media.startswith("multipart/form-data;"), "Upload requires the exact multipart form")
            mime = BytesParser(policy=policy.default).parsebytes(
                ("Content-Type: " + media + "\r\nMIME-Version: 1.0\r\n\r\n").encode("ascii") + content)
            parts = list(mime.iter_parts())
            _require(len(parts) == 2 and not mime.defects, "Upload form is incomplete or contains extra fields")
            fields = {}
            for part in parts:
                name = part.get_param("name", header="content-disposition")
                _require(part.get_content_disposition() == "form-data" and name in {"purpose", "file"}
                         and name not in fields and not part.defects, "Upload contains duplicate or unsupported fields")
                fields[name] = part
            _require(set(fields) == {"purpose", "file"}
                     and fields["purpose"].get_filename() is None
                     and fields["purpose"].get_payload(decode=True) == b"fine-tune"
                     and fields["file"].get_filename() == context["request"]["filename"]
                     and fields["file"].get_payload(decode=True) == context["raw"], "Actual multipart upload differs from registered bytes")

    def _before_http(self, request):
        context = self._context()
        try:
            self._identity()
            _require(context["sends"] == 0, "A mutation callback may send only one HTTP request")
            self._intent(context["kind"], context["request"])
            self._wire(request, context)
            # The SDK already obtained the token before it entered this hook.
            # Keep this LAST: no file hashing or request parsing may consume
            # the finite admission window after its final runtime check.
            context["before_send"]()
            request.extensions["timeout"] = {part: TIMEOUT_SECONDS for part in ("connect", "read", "write", "pool")}
            context["sends"] = 1
        except Exception as error:
            context["pre_send_error"] = error
            raise

    def _invoke(self, context, operation):
        try:
            response = operation()
            _require(context["sends"] == 1, "Mutation returned without its guarded HTTP send")
            value = response.http_response.json(object_pairs_hook=journal._unique)
            _require(isinstance(value, dict), "Mutation service returned no JSON object")
            journal._id(value.get("id"))
            journal.digest(value)
            return value
        except Exception as error:
            if context["pre_send_error"] is not None:
                raise context["pre_send_error"] from None
            raise MutationServiceError(type(error).__name__, getattr(error, "status_code", None)) from None

    def upload(self, request, raw, before_send):
        kind = self._upload_request(request, raw)
        with self._action(kind, request, before_send, raw=raw) as context:
            return self._invoke(context, lambda: self.client.files.with_raw_response.create(
                file=(request["filename"], raw, "application/jsonl"), purpose="fine-tune"))

    def create(self, request, before_send):
        expected = self._create_request(request)
        with self._action("create_job", expected, before_send) as context:
            return self._invoke(context, lambda: self.client.fine_tuning.jobs.with_raw_response.create(**expected))

    def close(self):
        if not self._lock.acquire(blocking=False):
            raise MutationBusy("An active mutation callback cannot close its client")
        try:
            if not self._closed:
                self.client.close()
                self._closed = True
        finally:
            self._lock.release()


def make_mutations(registration_path, **kwargs):
    return MutationTransport(registration_path, **kwargs)
