"""Validation-only serverless calibration with admission at every dispatch.

This library does not deploy models or unlock held-out evaluation. Its explicit
plan pins the recipe, reproducible validation selection, model incarnation and
request settings before loading exactly 200 round2 validation items. It emits
the existing validation capture/envelope format consumed by freeze_eval.

The calibration budget binds an explicit calibration digest and the 400 exact
legacy request hashes in its sidecar. It never invents a held-out freeze. The
owning lifecycle callback remains mandatory, including after budget waits.
Requests run serially; the owning workload plan must account for that.
"""
from __future__ import annotations

from contextlib import ExitStack
from copy import deepcopy
import hashlib
import math
import os
from pathlib import Path
import re

from jsonschema import Draft202012Validator

from fsi_ft.evaluate import canonical_hash, summarize_telemetry
from labs.lab00.run_cloud import enabled, stamp
from labs.round2 import capture, evaluate, evaluation_budget, freeze_eval, infer, select
from labs.round2.evaluation_budget import EvaluationBudget, UncertainDispatch


def _implementations():
    return {**freeze_eval.source_hashes(),
            "capture": infer.source_hash(Path(capture.__file__)),
            "calibration": infer.source_hash(Path(__file__)),
            "evaluation_budget": infer.source_hash(Path(evaluation_budget.__file__))}


class ServerlessCalibrationCapture(capture.FrozenServerlessCapture):
    """Run the validation-only phase; no held-out split argument is accepted.

    Plan fields: schema_version=1, task=T78, pack, role, recipe and selection
    exact path/SHA-256 references, identity, request_options. Twenty-billion
    parameter roles must use the options selected for their track. Comparator
    options are declared in the plan. All roles require independent lifecycle
    admission; this class cannot manufacture cleanup or hosting permission.
    """

    def __init__(self, *, root, plan, settings, maximum_usd, admit_dispatch,
                 client=None, pacer=None):
        required = {"schema_version", "task", "pack", "role", "recipe", "selection",
                    "identity", "request_options"}
        if (not isinstance(plan, dict) or set(plan) != required
                or plan["schema_version"] != 1 or plan["task"] != "T78"
                or plan["pack"] not in evaluate.PACKS
                or plan["role"] not in set(freeze_eval.ROLES) - {"base20b"}):
            raise ValueError("Use a complete serverless validation-only calibration plan")
        if not callable(admit_dispatch):
            raise ValueError("An independent owning-lifecycle admission check is required")
        if (type(maximum_usd) not in (int, float) or not math.isfinite(maximum_usd)
                or maximum_usd <= 0):
            raise ValueError("A positive finite calibration allowance is required")
        Draft202012Validator(freeze_eval.IDENTITY).validate(plan["identity"])
        Draft202012Validator(freeze_eval.OPTIONS).validate(plan["request_options"])
        for field in ("recipe", "selection"):
            Draft202012Validator(freeze_eval.REF).validate(plan[field])
            if plan[field]["path"] != f"evidence/round2/{field}.json":
                raise ValueError("Calibration must pin the canonical T78 recipe and selection")
        self.root = Path(root).resolve()
        self.plan = deepcopy(plan)
        self.plan_sha = canonical_hash(self.plan)
        self.pack, self.role, self.split = plan["pack"], plan["role"], "val"
        self.identity, self.options = self.plan["identity"], self.plan["request_options"]
        self.settings, self.maximum = settings, maximum_usd
        self.admit_dispatch, self.client, self.pacer = admit_dispatch, client, pacer
        self.stack, self.failed = None, False

    def __enter__(self):
        if self.stack is not None:
            raise ValueError("Calibration context is already open")
        enabled()
        if self.settings.azure_config_dir:
            os.environ["AZURE_CONFIG_DIR"] = self.settings.azure_config_dir
        self.sources = freeze_eval.Sources(self.root)
        recipe = self.sources.read(self.plan["recipe"])
        self.selection = self.sources.read(self.plan["selection"])
        if recipe.get("task") != "T78" or recipe.get("variant") != "round2":
            raise ValueError("Calibration requires the pinned round2 recipe")
        select.check(self.selection, root=self.root)
        chosen = self.selection["tracks"][self.pack[0]]
        if self.role in {"round1", "round2"} and self.options != chosen["request_options"]:
            raise ValueError("Calibration settings differ from validation-selected options")
        for relative, digest in self.selection["validation_inputs"].items():
            self.sources.read({"path": relative, "sha256": digest})
        if (self.identity.get("sku", {}).get("name") not in
                {"GlobalStandard", "DataZoneStandard", "Developer"}
                or "managed_compute" in self.identity):
            raise ValueError("Calibration cannot substitute a Managed Compute route")
        model = self.identity["model"]["name"]
        if ((self.role in {"round1", "round2"}
             and not re.fullmatch(r"gpt-oss-20b-\d+\.ft-[A-Za-z0-9_.-]+", model))
                or (self.role == "oss120b" and model != "gpt-oss-120b")
                or (self.role == "frontier" and model != "gpt-6-astra")):
            raise ValueError("Calibration model does not match its declared role")
        environment = {
            "account_sha256": hashlib.sha256(self.settings.account_resource_id.encode()).hexdigest(),
            "endpoint_sha256": canonical_hash(self.settings.openai_endpoint),
            "tenant_sha256": canonical_hash(self.settings.tenant_id)}
        if any(self.identity.get(k) != v for k, v in environment.items()):
            raise ValueError("Calibration model is outside the configured mapped environment")
        self.price_key, self.price = infer.price_for(self.identity, self.root / "evidence/lab00/prices.json")
        self.implementation = _implementations()
        self.records = evaluate.load_records(self.pack, "val", variant="round2", root=self.root)
        if (len(self.records) != 200 or len({r["id"] for r in self.records}) != 200
                or any(r["pack"] != self.pack or r["split"] != "val" or r["variant"] != "round2"
                       for r in self.records)
                or len({r["source_sha256"] for r in self.records}) != 1):
            raise ValueError("Calibration needs all 200 unique round2 validation records")
        self.record_digests = {r["id"]: canonical_hash(r) for r in self.records}
        self.key = f"calibration-{self.role}-{self.plan_sha[:16]}"
        self.directory = self.root / "outputs/round2" / self.pack / "validation" / self.key
        self.destination = self.root / "evidence/round2" / self.pack / "validation" / (self.key + ".json")
        self.archive_destination = self.directory / "response-archive.json"
        self.contract = {
            "schema_version": 1, "task": "T78", "pack": self.pack, "split": "val",
            "variant": "round2", "role": self.role, "key": self.key,
            "identity": self.identity, "options": self.options, "samples_per_item": 2,
            "limit": None, "n": 200, "source_sha256": self.records[0]["source_sha256"],
            "records_sha256": canonical_hash(self.records), "price_key": self.price_key,
            "price": self.price, "implementation_sha256": self.implementation,
            "calibration_plan": self.plan,
            "sample_policy": "one dispatch per independent sample; first final answer scored; no content retries",
            "sdk_max_retries": 0}
        self.contract_sha = canonical_hash(self.contract)
        request_hashes = [canonical_hash(self._request(record, index))
                          for record in self.records for index in (0, 1)]
        if len(set(request_hashes)) != 400:
            raise ValueError("Calibration must declare exactly 400 unique requests")
        path = self.directory / "contract.json"
        if path.exists():
            if infer.read(path) != self.contract:
                raise ValueError("Calibration key belongs to another immutable contract")
        else:
            infer.write_once(path, self.contract)
        self.stack = ExitStack()
        try:
            self.budget = self.stack.enter_context(EvaluationBudget(
                self.root, self.directory, f"calibration/{self.pack}/{self.key}",
                calibration_sha256=self.contract_sha, request_sha256s=request_hashes,
                incarnation_sha256=canonical_hash(self.identity), price=self.price,
                maximum=self.maximum))
            self._check_snapshot()
            self._preflight_receipts()
        except BaseException:
            self.__exit__(None, None, None)
            raise
        return self

    def _check_snapshot(self):
        if self.stack is None:
            raise ValueError("Calibration context must be open")
        if self.failed:
            raise UncertainDispatch("Interrupted calibration must be reconciled before continuing")
        if (canonical_hash(self.plan) != self.plan_sha
                or self.identity != self.plan["identity"] or self.options != self.plan["request_options"]
                or canonical_hash(self.contract) != self.contract_sha
                or _implementations() != self.implementation):
            raise ValueError("Calibration plan or implementation changed")
        for relative, digest in self.sources.files.items():
            if hashlib.sha256(self.sources.path(relative).read_bytes()).hexdigest() != digest:
                raise ValueError("Pinned calibration source changed")

    def _request(self, record, sample_index):
        if self.record_digests.get(record.get("id")) != canonical_hash(record):
            raise ValueError("Record is not an unchanged member of the complete validation split")
        # The freeze verifier reconstructs this exact legacy request. The
        # calibration identity belongs in the budget sidecar, not the envelope.
        return infer.request_contract(record, self.identity, self.options, sample_index)

    def run(self):
        self._check_snapshot()
        kind = self.pack.split("-", 1)[1]
        rows = [evaluate.score_samples(record, [self.sample_once(record, i) for i in (0, 1)], kind)
                for record in self.records]
        if canonical_hash(self.records) != self.contract["records_sha256"]:
            raise ValueError("Calibration records changed during capture")
        self._check_snapshot()
        select.check(self.selection, root=self.root)
        summary = evaluate.summarize(rows, kind)
        samples = [s for row in rows for s in row["samples"]]
        summary.update(sample_count=len(samples),
            sample_error_n=sum(s.get("error") is not None for s in samples),
            sample_empty_n=sum(s.get("error") is None and not s["output"].strip() for s in samples),
            telemetry=summarize_telemetry(samples, self.price),
            telemetry_unit="independent requests; two requests per validation item",
            gate=evaluate.calibrate_gate(rows, expected_validation_ids=[r["id"] for r in self.records]))
        result = {"schema_version": 1, "created_at": stamp(), "contract": self.contract,
            "contract_sha256": self.contract_sha, "complete": True, "selection_eligible": True,
            "summary": summary, "rows": rows, "rows_sha256": canonical_hash(rows),
            "budget": self.budget.complete(), "scope": "validation only; no held-out data read"}
        self._publish_archive()
        if self.destination.exists():
            previous = infer.read(self.destination)
            if (previous.get("contract_sha256") != result["contract_sha256"]
                    or previous.get("rows_sha256") != result["rows_sha256"]):
                raise ValueError("Refusing to overwrite published calibration evidence")
            return previous
        infer.write_once(self.destination, result)
        return result
