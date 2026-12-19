"""Authoritative hosting accounting for the T78 Q38 amendment.

No held-out data, lease creation, or Managed Compute creation is exposed here.
The current allowance and shared ledger are reread under the same OS lock used
by pilot and final serving. Windows consume one canonical Managed reserve;
they are not additional top-level hosting charges. No reservation is released
by this module. A completed GPU window still needs a separate billing receipt.

``FinalDispatchAdmission`` combines this ledger with the existing concrete
serverless lifecycle/monitor/ARM checks. Managed Compute still requires its
own authoritative lease and cleanup adapter before deployment or inference.
"""
from __future__ import annotations

from copy import deepcopy
from contextlib import contextmanager
import math
from pathlib import Path
import subprocess

from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from . import final_serving as final, managed_slots, run
from .evaluation_budget import file_lock, _replace
from .freeze_eval import Sources

MANAGED_KEY = "final/managed-gpu-envelope"
LEGACY_PLACEHOLDER_USD = 15.80
ALLOWANCE_PATH = "evidence/round2/allowance.json"


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _amount(value):
    _require(type(value) in (int, float) and math.isfinite(value) and value >= 0,
             "Hosting amounts must be finite and nonnegative")
    return value


def _same_amount(left, right):
    return math.isclose(_amount(left), _amount(right), rel_tol=0, abs_tol=1e-9)


class HostingLedger:
    """Pinned funding context plus current accounting, never a cached snapshot.

    The spec is the predeclared Q38 slot spec accepted by managed_slots.costing.
    Its allowance reference must point at the current canonical allowance, so
    an unapproved side file cannot authorize a larger reserve. The allowance's
    predecessor and project envelope are checked by the existing funding audit.
    A successful return reserves funds only; it grants no cloud or data access.
    """
    def __init__(self, root, spec_reference):
        self.root = Path(root).resolve()
        self.reference = deepcopy(spec_reference)
        self.path = self.root / "evidence/round2/serving/reservations.json"
        self.lock_path = self.root / "outputs/round2/serving-reservations.lock"

    def _funding(self):
        sources = Sources(self.root)
        spec = sources.read(self.reference)
        recipe_sha = hash_file(self.root / "evidence/round2/recipe.json")
        sources.read({"path": "evidence/round2/recipe.json", "sha256": recipe_sha})
        cost = managed_slots.costing(spec, recipe_sha)
        _require(spec["allowance"].get("path") == ALLOWANCE_PATH,
                 "Managed funding must reference the current canonical allowance")
        allowance = sources.read(spec["allowance"])
        _require(allowance.get("task") == "T78" and allowance.get("recipe_sha256") == recipe_sha
                 and allowance.get("managed_compute_costing_sha256") == canonical_hash(cost),
                 "Current allowance does not bind the exact Q38 costing")
        funding = managed_slots.funding_context(allowance, sources=sources, recipe_sha256=recipe_sha)
        maximum = _amount(allowance.get("managed_compute_usd"))
        _require(maximum >= cost["maximum_usd"], "Managed reserve cannot fund every declared window")
        prior = sources.read(spec["prior_hosting"])
        _require(prior.get("recipe_sha256") == recipe_sha and isinstance(prior.get("candidates"), dict),
                 "Prior hosting snapshot belongs to another recipe")
        baseline = deepcopy(prior["candidates"])
        for name, value in baseline.items():
            _require(isinstance(name, str) and name, "Historical reservation has no name")
            _amount(value)
        if MANAGED_KEY in baseline:
            _require(_same_amount(baseline[MANAGED_KEY], LEGACY_PLACEHOLDER_USD),
                     "Only the known planning placeholder may be superseded")
            baseline.pop(MANAGED_KEY)
        _require(sum(baseline.values()) + maximum <= allowance["hosting_usd"] + 1e-9,
                 "Historical hosting and Q38 reserve exceed the current allowance")
        contract = {"schema_version": 1, "task": "T78", "recipe_sha256": recipe_sha,
                    "slot_specification": deepcopy(self.reference), "allowance": deepcopy(spec["allowance"]),
                    "costing_sha256": canonical_hash(cost), "maximum_usd": maximum,
                    "funding_sha256": canonical_hash(funding)}
        windows = {"calibration/" + pack: cost["per_window_max_usd"] for pack in run.PACKS}
        for pack, count in spec["capture_slots_per_pack"].items():
            windows.update({f"capture/{pack}/{ordinal}": cost["per_window_max_usd"]
                            for ordinal in range(1, count + 1)})
        return sources, contract, allowance, baseline, windows

    def _state(self, contract, allowance, baseline, windows):
        _require(self.path.is_file(), "Authoritative hosting ledger is missing; never reset history")
        state = run.read(self.path)
        _require(state.get("recipe_sha256") == contract["recipe_sha256"]
                 and isinstance(state.get("candidates"), dict), "Hosting ledger recipe or schema differs")
        _require(not state.get("pending_transaction") and not state.get("hosting_block"),
                 "Uncertain or blocked hosting accounting requires reconciliation")
        amounts = state["candidates"]
        for key, amount in amounts.items():
            _require(isinstance(key, str) and key, "Invalid historical hosting key")
            _amount(amount)
        for key, minimum in baseline.items():
            _require(key in amounts and amounts[key] >= minimum,
                     "Hosting ledger lost a historical reservation or actual charge")
        record = state.get("managed_compute")
        if "managed_compute" in state:
            _require(isinstance(record, dict) and record.get("contract") == contract
                     and record.get("contract_sha256") == canonical_hash(contract),
                     "Canonical Managed reserve belongs to a different funding contract")
            _require(_same_amount(amounts.get(MANAGED_KEY), contract["maximum_usd"]),
                     "Canonical Managed reserve amount changed")
            historical = record.get("preserved_candidates")
            _require(isinstance(historical, dict), "Managed migration omitted original accounting")
            for key, minimum in historical.items():
                _require(key != MANAGED_KEY and key in amounts and amounts[key] >= _amount(minimum),
                         "Managed migration lost prior hosting or actual GPU spend")
            allocated = record.get("windows")
            _require(isinstance(allocated, dict), "Managed window accounting is missing")
            for key, entry in allocated.items():
                _require(key in windows and isinstance(entry, dict)
                         and entry.get("owner_task") == "T78" and entry.get("window_id") == key
                         and entry.get("status") == "reserved"
                         and _same_amount(entry.get("maximum_usd"), windows[key])
                         and entry.get("costing_sha256") == contract["costing_sha256"]
                         and entry.get("contract_sha256") == canonical_hash(contract),
                         "Managed window reservation changed")
                managed_slots.digest(entry.get("incarnation_sha256"))
            _require(sum(v["maximum_usd"] for v in allocated.values()) <= contract["maximum_usd"] + 1e-9,
                     "Managed allocations exceed their retained reserve")
            finals = record.get("finals")
            _require(isinstance(finals, dict), "Final workload accounting is missing")
            for pack, entry in finals.items():
                _require(pack in run.PACKS and isinstance(entry, dict) and entry.get("pack") == pack
                         and _same_amount(amounts.get("final/" + pack), entry.get("hosting_usd")),
                         "Final workload reservation was removed or changed")
                managed_slots.digest(entry.get("workload_sha256"))
        _require(sum(amounts.values()) <= allowance["hosting_usd"] + 1e-9,
                 "Current hosting ledger exceeds the authoritative allowance")
        return state

    def _install(self, state, contract):
        if "managed_compute" in state:
            return
        amounts = state["candidates"]
        old = amounts.get(MANAGED_KEY)
        _require(old is None or _same_amount(old, LEGACY_PLACEHOLDER_USD),
                 "Unknown legacy Managed charge cannot be replaced as a placeholder")
        preserved = {k: v for k, v in amounts.items() if k != MANAGED_KEY}
        state["managed_compute"] = {"contract": deepcopy(contract), "contract_sha256": canonical_hash(contract),
            "preserved_candidates": preserved, "windows": {}, "finals": {},
            "migration": {"prior_ledger_sha256": hash_file(self.path),
                          "superseded_planning_placeholder_usd": old,
                          "actual_prior_charges_preserved_separately": True}}
        amounts[MANAGED_KEY] = contract["maximum_usd"]

    def _commit(self, sources, state, allowance):
        _require(sum(state["candidates"].values()) <= allowance["hosting_usd"] + 1e-9,
                 "Current reservations and Q38 reserve exceed the hosting allowance")
        # Other writers must take the same lock. This additional source check
        # rejects an amendment made outside that lock during this operation.
        _require(all(hash_file(self.root / relative) == expected for relative, expected in sources.files.items()),
                 "Funding source changed during hosting admission")
        _replace(self.path, state)
        return {"task": "T78", "ledger_sha256": hash_file(self.path),
                "managed_contract_sha256": state["managed_compute"]["contract_sha256"],
                "managed_compute_usd": state["candidates"][MANAGED_KEY],
                "total_reserved_or_charged_usd": sum(state["candidates"].values()),
                "hosting_allowance_usd": allowance["hosting_usd"], "cloud_admission": False}

    def reserve(self):
        run.enabled()
        with file_lock(self.lock_path):
            sources, contract, allowance, baseline, windows = self._funding()
            state = self._state(contract, allowance, baseline, windows)
            self._install(state, contract)
            return self._commit(sources, state, allowance)

    def reserve_window(self, window_id, incarnation_sha256):
        """Allocate one declared window within the retained canonical reserve."""
        managed_slots.digest(incarnation_sha256)
        run.enabled()
        with file_lock(self.lock_path):
            sources, contract, allowance, baseline, windows = self._funding()
            _require(window_id in windows, "Window was not declared in the frozen Q38 specification")
            state = self._state(contract, allowance, baseline, windows)
            self._install(state, contract)
            record = state["managed_compute"]
            entry = {"owner_task": "T78", "window_id": window_id, "status": "reserved",
                     "maximum_usd": windows[window_id], "incarnation_sha256": incarnation_sha256,
                     "costing_sha256": contract["costing_sha256"],
                     "contract_sha256": record["contract_sha256"]}
            old = record["windows"].get(window_id)
            _require(old is None or old == entry, "Declared window already belongs to another incarnation")
            record["windows"][window_id] = entry
            _require(sum(v["maximum_usd"] for v in record["windows"].values()) <= contract["maximum_usd"] + 1e-9,
                     "Managed allocations exceed their canonical reserve")
            receipt = self._commit(sources, state, allowance)
            return {**entry, "ledger_sha256": receipt["ledger_sha256"], "cloud_admission": False}

    def _final_entry(self, state, contract, pack, prepared):
        _require(pack in run.PACKS and prepared.get("pack") == pack, "Final pack differs from its preparation")
        work = prepared.get("workload", {})
        cost = _amount(work.get("hosting_reservation_usd"))
        _require(cost > 0, "Final workload has no positive hosting reservation")
        _require(prepared.get("recipe_sha256") == contract["recipe_sha256"]
                 and _same_amount(work.get("managed_gpu_reserve_usd"), contract["maximum_usd"]),
                 "Final workload must bind the authoritative Q38 reserve")
        managed_slots.digest(prepared.get("selection_sha256"))
        _require(isinstance(prepared.get("model"), str) and prepared["model"], "Final model is missing")
        self._install(state, contract)
        key = "final/" + pack
        old = state["candidates"].get(key)
        _require(old is None or _same_amount(old, cost), "Fixed final reservation changed")
        state["candidates"][key] = cost
        record = {"pack": pack, "hosting_usd": cost, "workload_sha256": canonical_hash(work),
                  "model": prepared["model"], "selection_sha256": prepared["selection_sha256"]}
        finals = state["managed_compute"]["finals"]
        _require(pack not in finals or finals[pack] == record, "Reserved final workload/model changed")
        finals[pack] = record

    def reserve_final(self, pack, prepared):
        """Final workload must use the same authoritative Q38 amount."""
        run.enabled()
        with file_lock(self.lock_path):
            sources, contract, allowance, baseline, windows = self._funding()
            state = self._state(contract, allowance, baseline, windows)
            self._final_entry(state, contract, pack, prepared)
            return self._commit(sources, state, allowance)

    @contextmanager
    def _final_dispatch(self, pack, prepared):
        """Hold the common lock from the final reread through the one ARM PUT."""
        run.enabled()
        with file_lock(self.lock_path):
            sources, contract, allowance, baseline, windows = self._funding()
            state = self._state(contract, allowance, baseline, windows)
            self._final_entry(state, contract, pack, prepared)
            self._commit(sources, state, allowance)
            yield


def create_final(settings, pack, plan, spec_reference, *, runner=None):
    """Intended final creation boundary: current funding is mandatory at PUT.

    The legacy lifecycle is retained intact and still owns selection, exact
    incarnation, monitor, registration, uncertain-PUT and cleanup checks.
    Its preparation has no clock fields. If its second preparation differs,
    this wrapper rejects the persisted intent before forwarding any PUT.
    A funding failure at that last check may leave its conservative pending
    journal; it does not authorize replay or erase the original evidence.
    """
    run.enabled()
    prepared = final.prepare(settings, pack, plan)
    hosting = HostingLedger(run.ROOT, spec_reference)
    hosting.reserve_final(pack, prepared)
    expected = {k: v for k, v in prepared.items() if k not in {"admission", "training_status"}}
    delegate = runner or subprocess.run

    def dispatch(command, **kwargs):
        method = command[command.index("--method") + 1]
        if method == "PUT":
            intent, _ = final.load(settings, pack)
            _require(all(intent.get(key) == value for key, value in expected.items()),
                     "Final prepared artifact or workload changed before PUT")
            with hosting._final_dispatch(pack, intent):
                return delegate(command, **kwargs)
        return delegate(command, **kwargs)

    return final.create_or_reconcile(settings, pack, plan, runner=dispatch)


class FinalDispatchAdmission:
    """Live serverless checks plus current common hosting accounting.

    No lease or cleanup proof is accepted from a caller. The underlying final
    adapter reads the registered monitor, its completed cycle and live ARM.
    This wrapper adds current funding checks before and after that network
    work. It still does not grant a held-out data or evaluation-freeze permit.
    """
    def __init__(self, settings, pack, spec_reference, *, runner=None):
        self.settings, self.pack = settings, pack
        self.hosting = HostingLedger(run.ROOT, spec_reference)
        self.lifecycle = final.FinalDispatchAdmission(settings, pack, runner=runner)

    def __call__(self, identity, request):
        intent, _ = final.load(self.settings, self.pack)
        self.hosting.reserve_final(self.pack, intent)
        self.lifecycle(identity, request)
        current, _ = final.load(self.settings, self.pack)
        _require(current == intent, "Final intent changed during live admission")
        self.hosting.reserve_final(self.pack, current)
