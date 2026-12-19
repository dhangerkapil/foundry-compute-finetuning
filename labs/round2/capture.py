"""Frozen serverless held-out capture with the shared evaluation budget.

This is a library adapter, not an admission CLI. The owning deployment runner
must supply ``admit_dispatch(identity, request)``. It must independently check
the resource's original lifetime, cleanup coverage and hosting allowance, and
raise before dispatch when any check fails. There is deliberately no default
no-op admission and no Managed Compute route here. This module does not create
or extend deployments. Existing validation inference is unchanged.

Only after freeze_eval.check succeeds does this adapter load a held-out set.
It pins that complete set, selected options, exact deployment incarnation,
gate and prices. The same EvaluationBudget surrounds the real _capture call,
with a durable per-request reservation before dispatch and an immutable saved
response before settlement. Unknown dispatches are never repeated.
Completion publishes capture.json and response-archive.json; the
archive retains the original request/response envelopes for offline reporting.
"""
from __future__ import annotations

from contextlib import ExitStack
import hashlib
import math
import os
from pathlib import Path

from fsi_ft.clients import make_client, TOKEN_SCOPE
from fsi_ft.evaluate import canonical_hash, summarize_telemetry
from labs.lab00.run_cloud import enabled, stamp
from labs.lab01.evaluate import SerialTokenCredential
from labs.round2 import evaluate, evaluation_budget, freeze_eval, infer
from labs.round2.evaluation_budget import EvaluationBudget, UncertainDispatch


class FrozenServerlessCapture:
    """Capture exactly two first-attempt samples for one frozen pack/role/set.

    ``admit_dispatch`` is an additional required lifecycle check, not a way to
    override this adapter's freeze, live identity or cumulative budget checks.
    Cached responses can replay without an active deployment. New dispatches
    always recheck the live identity after quota pacing and lifecycle admission.
    Use as a context manager, then call ``run``. Offline tests inject a fake
    client and monkeypatch the read-only admission functions; live callers may
    omit the client to create a zero-retry authenticated OpenAI client.
    """

    def __init__(self, *, root, freeze_path, pack, role, split, settings,
                 maximum_usd, admit_dispatch, client=None, pacer=None):
        if pack not in evaluate.PACKS or role not in freeze_eval.ROLES:
            raise ValueError("Unknown evaluation pack or model role")
        if role == "base20b":
            raise ValueError("Managed Compute capture needs its own reviewed lifecycle integration")
        if split not in {"test", "realistic", "sealed-v2"}:
            raise ValueError("This adapter accepts only a complete frozen held-out set")
        if not callable(admit_dispatch):
            raise ValueError("An independent owning-lifecycle admission check is required")
        if (type(maximum_usd) not in (int, float) or not math.isfinite(maximum_usd)
                or maximum_usd <= 0):
            raise ValueError("A positive finite run allowance is required")
        self.root = Path(root).resolve()
        self.freeze_path = freeze_eval.Sources(self.root).path(str(freeze_path))
        self.freeze_relative = self.freeze_path.relative_to(self.root).as_posix()
        self.pack, self.role, self.split = pack, role, split
        self.settings, self.maximum = settings, maximum_usd
        self.admit_dispatch, self.client, self.pacer = admit_dispatch, client, pacer
        self.stack = None
        self.failed = False

    def __enter__(self):
        if self.stack is not None:
            raise ValueError("Capture context is already open")
        enabled()
        if self.settings.azure_config_dir:
            os.environ["AZURE_CONFIG_DIR"] = self.settings.azure_config_dir
        # This audit reads validation/receipt evidence only. Nothing below may
        # load test, realistic or sealed items until it has succeeded.
        self.freeze = freeze_eval.check(self.freeze_relative, root=self.root)
        self.freeze_bytes = self.freeze_path.read_bytes()
        if infer.read(self.freeze_path) != self.freeze:
            raise ValueError("Freeze changed while opening the capture")
        self.frozen_role = self.freeze["packs"][self.pack]["roles"][self.role]
        self.frozen_role_sha = canonical_hash(self.frozen_role)
        self.identity = self.frozen_role["identity"]
        self.options = self.frozen_role["request_options"]
        if (self.identity.get("sku", {}).get("name") not in
                {"GlobalStandard", "DataZoneStandard", "Developer"}
                or "managed_compute" in self.identity):
            raise ValueError("Serverless capture cannot substitute a different serving route")
        expected_environment = {
            "account_sha256": hashlib.sha256(self.settings.account_resource_id.encode()).hexdigest(),
            "endpoint_sha256": canonical_hash(self.settings.openai_endpoint),
            "tenant_sha256": canonical_hash(self.settings.tenant_id),
        }
        if any(self.identity.get(k) != v for k, v in expected_environment.items()):
            raise ValueError("Frozen model is outside the configured mapped environment")
        self.price_key, self.price = infer.price_for(self.identity, self.root / "evidence/lab00/prices.json")
        self.implementation = {
            **freeze_eval.source_hashes(),
            "capture": infer.source_hash(Path(__file__)),
            "evaluation_budget": infer.source_hash(Path(evaluation_budget.__file__)),
        }
        self.records = evaluate.load_records(self.pack, self.split, root=self.root)
        n = evaluate.SIZES[self.split]
        if (len(self.records) != n or len({r["id"] for r in self.records}) != n
                or any(r["pack"] != self.pack or r["split"] != self.split for r in self.records)
                or len({r["source_sha256"] for r in self.records}) != 1):
            raise ValueError("Capture needs the complete unique frozen split")
        self.record_digests = {r["id"]: canonical_hash(r) for r in self.records}
        key = f"{self.pack}/{self.split}/{self.role}/{self.freeze['freeze_sha256']}"
        self.directory = self.root / "outputs/round2/heldout" / key
        self.destination = self.root / "evidence/round2/heldout" / key / "capture.json"
        self.archive_destination = self.destination.with_name("response-archive.json")
        self.contract = {
            "schema_version": 1, "task": "T78", "pack": self.pack, "split": self.split,
            "role": self.role, "freeze_sha256": self.freeze["freeze_sha256"],
            "identity": self.identity, "options": self.options, "samples_per_item": 2,
            "n": n, "source_sha256": self.records[0]["source_sha256"],
            "records_sha256": canonical_hash(self.records), "price_key": self.price_key,
            "price": self.price, "implementation_sha256": self.implementation,
            "gate_sha256": self.frozen_role["gate"]["sha256"],
            "sample_policy": "one dispatch per independent sample; first final answer scored; no content retries",
            "sdk_max_retries": 0,
        }
        self.contract_sha = canonical_hash(self.contract)
        contract_path = self.directory / "contract.json"
        if contract_path.exists():
            if infer.read(contract_path) != self.contract:
                raise ValueError("Held-out run belongs to another immutable capture contract")
        else:
            infer.write_once(contract_path, self.contract)
        self.stack = ExitStack()
        try:
            self.budget = self.stack.enter_context(EvaluationBudget(
                self.root, self.directory, key,
                freeze_sha256=self.freeze["freeze_sha256"],
                incarnation_sha256=canonical_hash(self.identity), price=self.price,
                maximum=self.maximum))
            self._preflight_receipts()
        except BaseException:
            self.__exit__(None, None, None)
            raise
        return self

    def _preflight_receipts(self):
        """Reconcile only known durable answers; a missing outcome stays closed."""
        expected = {}
        for record in self.records:
            for index in (0, 1):
                contract = self._request(record, index)
                expected[canonical_hash(contract)] = contract
        attempts = {a["request_sha256"]: a for a in self.budget.local.state["attempts"]}
        if not set(attempts).issubset(expected):
            raise UncertainDispatch("Dispatch ledger contains a request outside the frozen set")
        for path in (self.directory / "pending").glob("*.json"):
            intent = infer.read(path)
            digest = path.stem
            if (digest not in attempts or intent.get("contract") != expected.get(digest)
                    or intent.get("request_sha256") != digest
                    or intent.get("budget_attempt_id") != attempts[digest]["id"]):
                raise UncertainDispatch("Orphan or changed dispatch intent requires reconciliation")
        for digest in list(self.budget.uncertain):
            path = self.directory / "responses" / (digest + ".json")
            if path.exists():
                self._saved_response(path, expected[digest], digest)
                self.budget.settle(digest)
        if self.budget.uncertain:
            raise UncertainDispatch("Unresolved historical dispatch is never retried")
        for digest in attempts:
            path = self.directory / "responses" / (digest + ".json")
            if not path.exists():
                raise UncertainDispatch("Previously completed dispatch has lost its saved response")
            self._saved_response(path, expected[digest], digest)
            if not self.budget.reserve(expected[digest]).replay:
                raise UncertainDispatch("Saved response has lost its dispatch reservation")

    def __exit__(self, *args):
        if self.stack is not None:
            self.stack.__exit__(*args)
            self.stack = None

    def _check_snapshot(self):
        if self.stack is None:
            raise ValueError("Capture context must be open")
        if self.failed:
            raise UncertainDispatch("Interrupted capture must be reconciled before continuing")
        if (self.freeze_path.read_bytes() != self.freeze_bytes or
                canonical_hash(self.frozen_role) != self.frozen_role_sha or
                self.identity != self.frozen_role["identity"] or
                self.options != self.frozen_role["request_options"] or
                canonical_hash(self.contract) != self.contract_sha or
                {**freeze_eval.source_hashes(),
                 "capture": infer.source_hash(Path(__file__)),
                 "evaluation_budget": infer.source_hash(Path(evaluation_budget.__file__))} != self.implementation):
            raise ValueError("Frozen receipt or capture implementation changed")

    def _request(self, record, sample_index):
        if self.record_digests.get(record.get("id")) != canonical_hash(record):
            raise ValueError("Record is not an unchanged member of the complete frozen split")
        return {**infer.request_contract(record, self.identity, self.options, sample_index),
                **self.budget.binding}

    def _client(self):
        if self.client is None:
            from azure.identity import AzureCliCredential
            credential = SerialTokenCredential(
                AzureCliCredential(tenant_id=self.settings.tenant_id, process_timeout=120),
                self.settings.tenant_id, TOKEN_SCOPE)
            credential.get_token(TOKEN_SCOPE, tenant_id=self.settings.tenant_id)
            self.client = self.stack.enter_context(make_client(
                self.settings, timeout=120, max_retries=0, credential=credential))
        if type(getattr(self.client, "max_retries", None)) is not int or self.client.max_retries != 0:
            raise ValueError("Capture requires a client with SDK retries explicitly disabled")
        return self.client

    def sample_once(self, record, sample_index):
        self._check_snapshot()
        contract = self._request(record, sample_index)
        digest = canonical_hash(contract)
        target = self.directory / "responses" / (digest + ".json")
        pending = self.directory / "pending" / (digest + ".json")
        if target.exists():
            # A durable response is safe to settle; unlike a missing response it
            # proves the exact call's outcome. Settlement never dispatches.
            self._saved_response(target, contract, digest)
            self.budget.settle(digest)
            ticket = self.budget.reserve(contract)
            if not ticket.replay:
                raise UncertainDispatch("Saved response lost its original dispatch reservation")
        else:
            if pending.exists():
                raise UncertainDispatch("Unresolved held-out dispatch is never retried")
            client = self._client()
            if self.pacer is None:
                self.pacer = infer.QuotaPacer(self.identity["rate_limits"],
                    self.root / "outputs/round2/pacing" / (canonical_hash(self.identity) + ".json"))
            pacing = self.pacer.acquire(contract)
            self._check_snapshot()
            enabled()
            # Check after pacing, then let the lifecycle owner check its current
            # deadline immediately before the reservation and possible call.
            live = infer.deployment_identity(self.settings, self.identity["deployment"],
                                            expected_model=self.identity["model"]["name"])
            if live != self.identity:
                raise ValueError("Live model, route or deployment incarnation differs from the freeze")
            self.admit_dispatch(self.identity, contract)
            self._check_snapshot()
            ticket = self.budget.reserve(contract)
            if ticket.replay:
                raise UncertainDispatch("Completed reservation has lost its saved response")
            try:
                infer.write_once(pending, {"contract": contract, "request_sha256": digest,
                    "budget_attempt_id": ticket.attempt_id, "created_at": stamp(),
                    "status": "dispatch_may_have_been_sent", "pacing": pacing})
                # Shared budget acquisition can wait. The lifecycle must still
                # leave the full response and cleanup windows after that wait.
                # A refusal retains the reservation for explicit reconciliation.
                self.admit_dispatch(self.identity, contract)
                response = infer._capture(client, contract, settings=self.settings)
                response["_budget_attempt_id"] = ticket.attempt_id
                infer.write_once(target, {"contract": contract, "request_sha256": digest,
                    "captured_at": stamp(), "response": response,
                    "response_sha256": canonical_hash(response)})
                self.budget.settle(digest)
            except BaseException:
                self.failed = True
                raise
        envelope = self._saved_response(target, contract, digest)
        return {**envelope["response"], "sample_id": digest, "sample_index": sample_index,
                "request_sha256": digest, "captured_at": envelope["captured_at"]}

    @staticmethod
    def _saved_response(target, contract, digest):
        envelope = infer.read(target)
        response = envelope.get("response", {})
        if (envelope.get("contract") != contract or envelope.get("request_sha256") != digest
                or envelope.get("response_sha256") != canonical_hash(response)
                or not isinstance(response.get("output"), str)
                or type(response.get("attempts")) is not int or response["attempts"] != 1
                or type(response.get("sdk_max_retries")) is not int or response["sdk_max_retries"] != 0):
            raise ValueError("Saved first-attempt response differs from its frozen contract")
        freeze_eval.timestamp(envelope["captured_at"])
        return envelope

    def run(self):
        """Capture and publish full coverage, retaining all errors and failures."""
        self._check_snapshot()
        kind = self.pack.split("-", 1)[1]
        rows = [evaluate.score_samples(record, [self.sample_once(record, i) for i in (0, 1)], kind)
                for record in self.records]
        if canonical_hash(self.records) != self.contract["records_sha256"]:
            raise ValueError("Frozen held-out records changed during capture")
        if freeze_eval.check(self.freeze_relative, root=self.root) != self.freeze:
            raise ValueError("Freeze source evidence changed during capture")
        summary = evaluate.summarize(rows, kind)
        samples = [s for row in rows for s in row["samples"]]
        summary["telemetry"] = summarize_telemetry(samples, self.price)
        summary["telemetry_unit"] = "independent requests; two requests per item"
        summary["gate"] = evaluate.gate_metrics(rows, self.frozen_role["gate"])
        result = {"schema_version": 1, "created_at": stamp(), "contract": self.contract,
                  "contract_sha256": canonical_hash(self.contract), "complete": True,
                  "selection_eligible": False, "summary": summary, "rows": rows,
                  "rows_sha256": canonical_hash(rows), "budget": self.budget.complete()}
        self._publish_archive()
        if self.destination.exists():
            previous = infer.read(self.destination)
            if (previous.get("contract_sha256") != result["contract_sha256"] or
                    previous.get("rows_sha256") != result["rows_sha256"]):
                raise ValueError("Refusing to overwrite published held-out evidence")
            return previous
        infer.write_once(self.destination, result)
        return result

    def _publish_archive(self):
        """Publish exact saved envelopes for this adapter's complete contract."""
        envelopes = []
        for record in self.records:
            for index in (0, 1):
                request = self._request(record, index)
                digest = canonical_hash(request)
                envelopes.append(self._saved_response(
                    self.directory / "responses" / (digest + ".json"), request, digest))
        archive = {"schema_version": 1, "capture_contract_sha256": self.contract_sha,
                   "envelopes": envelopes}
        # Publish the archive first. A crash before capture.json is safe to
        # resume from the same settled responses without another service call.
        if self.archive_destination.exists():
            if infer.read(self.archive_destination) != archive:
                raise ValueError("Refusing to overwrite published held-out response archive")
        else:
            infer.write_once(self.archive_destination, archive)
