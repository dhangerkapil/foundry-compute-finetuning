"""Scenario state the committed row metadata does not carry, by regenerating each row.

The HC-3 optimizer and HC-4 development rows were drawn by
``fsi_data.round3.build.registry`` with seed 20261214 and the namespaces
``hc3|optimizer|pack|subtask|index|attempt`` and
``hc4|development|pack|subtask|index|attempt`` (their split contracts). Here
each row is drawn again: attempts 0, 1, 2 ... of its own namespace, keeping
the attempt whose packet text and target equal the committed row's, byte for
byte. Nothing else is ever used, so the original builders' disjointness
checks (which read other splits) never need to be repeated, and no sealed
file is opened.

While a row is drawn, a profile hook reads named locals of the generator's
builder as it returns. The generator source is not edited (it is hash-bound
by the split contracts). Today this reads one fact:

- 3D submissions: ``years`` in ``submission._build``, the number of policy
  terms in the loss runs, including terms without a loss. It is the ingress
  fact ``loss_years_reported``.
- 3C complaints: ``dates`` and ``locale`` in ``complaint._make``: the date of
  each document in the file (the first is the customer's first contact) and
  the channel's jurisdiction. They give the ingress facts ``received_date``
  and ``jurisdiction``.
"""
from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
SEED = 20261214
SPLITS = {"optimizer": (("hc3", "optimizer"), "hillclimb/optimizer"),
          "development": (("hc4", "development"), "hc4/development")}
# (pack, subtask) -> (builder module, builder function, locals to read)
CAPTURE = {("b-extract", "submission"): ("submission", "_build", ("years",)),
           ("b-extract", "complaint"): ("complaint", "_make", ("dates", "locale"))}


def _generators():
    directory = str(ROOT / "data/generators")
    if directory not in sys.path:
        sys.path.insert(0, directory)
    from fsi_data.common import derive_rng
    from fsi_data.round3 import build
    return build, derive_rng


def _committed(pack, rel):
    base = ROOT / "data/packs" / pack / rel
    rows = base.with_suffix(".jsonl").read_text(encoding="utf-8").splitlines()
    metas = Path(str(base) + ".meta.jsonl").read_text(encoding="utf-8").splitlines()
    return [(json.loads(r), json.loads(m)) for r, m in zip(rows, metas, strict=True)]


def _draw(generator, rng, code, names):
    captured = {}

    def hook(frame, event, arg):
        if event == "return" and frame.f_code is code:
            captured.update({name: frame.f_locals.get(name) for name in names})
    previous = sys.getprofile()
    sys.setprofile(hook)
    try:
        item = generator(rng)
    finally:
        sys.setprofile(previous)
    return item, captured


def regenerate(pack: str, subtask: str, split: str, *, limit: int | None = None) -> dict[str, dict]:
    """Case id -> {attempt, state} for every committed row of this family, matched byte for byte."""
    build, derive_rng = _generators()
    generators, _ = build.registry(only={pack})
    generator = generators[pack, subtask]
    module_name, function, names = CAPTURE[pack, subtask]
    module = sys.modules[f"fsi_data.round3.{module_name}"]
    code = getattr(module, function).__code__
    namespace, rel = SPLITS[split]
    out, index = {}, 0
    for row, meta in _committed(pack, rel):
        if meta["subtask"] != subtask:
            continue
        if limit is not None and index >= limit:
            break
        text = row["messages"][1]["content"]
        for attempt in range(build.MAX_ATTEMPTS):
            rng = derive_rng(SEED, *namespace, pack, subtask, str(index), str(attempt))
            item, state = _draw(generator, rng, code, names)
            if item["text"] == text and item["target"] == meta["target"]:
                out[meta["id"]] = {"attempt": attempt, "state": state}
                break
        else:
            raise ValueError(f"{meta['id']}: no attempt reproduces the committed row")
        index += 1
    return out


# Lab 3B joint rows (labs/lab03_agents/joint_rows.py): split -> committed path under data/packs/a-extract.
JOINT_SPLITS = {"optimizer": "joint-3b/optimizer", "development": "joint-3b/development"}


def settlement_joint_states(split: str, *, limit: int | None = None) -> dict[str, dict]:
    """Case id -> {attempt, state} for the 3B joint rows: the firm's booking and SSI record of each scenario.

    Each row is drawn again from its recorded namespace and attempt and kept only when its packet text,
    extraction target and codes equal the committed row's. The hook reads the joint builder's ``sc`` (the
    scenario: booking, SSI and market) and ``live`` (the firm's live instruction) as it returns.
    """
    _generators()
    from fsi_data.common import derive_rng
    from fsi_data.round3 import joint
    from labs.lab03_agents import joint_rows
    code = joint._BUILD.__code__
    out = {}
    for index, (row, meta) in enumerate(_committed("a-extract", JOINT_SPLITS[split])):
        if limit is not None and index >= limit:
            break
        attempt = meta["meta"]["joint_attempt"]
        rng = derive_rng(joint_rows.SEED, "t91-joint", split, "settlement", str(index), str(attempt))
        item, state = _draw(lambda r: joint.settlement_joint(r), rng, code, ("sc", "live"))
        if (item["text"], item["target"], item["code_target"]) != (
                row["messages"][1]["content"], meta["target"], meta["code_target"]):
            raise ValueError(f"{meta['id']}: the recorded attempt does not reproduce the committed row")
        sc, live = state["sc"], state["live"]
        out[meta["id"]] = {"attempt": attempt, "state": {
            "pset": sc["pset"], "cpty_bic": sc["cpty_bic"], "qty": sc["qty"], "market": sc["market"],
            "live_matches_booking": (live["pset"], live["cpty_bic"], live["qty"]) == (sc["pset"], sc["cpty_bic"],
                                                                                      sc["qty"])}}
    return out
