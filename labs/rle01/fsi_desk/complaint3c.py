"""Lab 3C ingress for the FSI Intake Desk: complaint scenario state by regeneration (T104, fallback B).

The complaint ingress (channel jurisdiction and first-contact date) is in the
generator's scenario state, not in the committed row metadata, so each row is
drawn again and kept only when its packet text and target equal the committed
row byte for byte (the same reading as ``labs.lab03_agents.scenario``).

- optimizer and development: T91's ``scenario.regenerate`` (hc3 and hc4 namespaces).
- train and val (round 3): ``fsi_data.round3.build.build_pack`` drew complaint
  ``i`` of a split with ``derive_rng(20261210, "r3", "b-extract", "complaint", split, i, attempt)``
  and then shuffled the rows, so every index is drawn and matched by text.

Nothing here reads model output, gold labels or sealed files.
"""
from __future__ import annotations

from functools import lru_cache
import json
import sys

from labs.lab03_agents import scenario

ROUND3_SEED = 20261210
PACK, SUBTASK = "b-extract", "complaint"


def _round3(split):
    build, derive_rng = scenario._generators()
    generator = build.registry(only={PACK})[0][PACK, SUBTASK]
    module_name, function, names = scenario.CAPTURE[PACK, SUBTASK]
    code = getattr(sys.modules[f"fsi_data.round3.{module_name}"], function).__code__
    committed = {}
    for row, meta in scenario._committed(PACK, f"round3/{split}"):
        if meta["subtask"] == SUBTASK:
            committed[row["messages"][1]["content"]] = meta
    manifest = json.loads((scenario.ROOT / "data/packs" / PACK / "round3" / "manifest.json").read_text(encoding="utf-8"))
    if manifest["seed"] != ROUND3_SEED:
        raise ValueError("round-3 b-extract seed differs from the recorded draw")
    count = manifest["subtask_counts"][split][SUBTASK]
    out = {}
    for index in range(count):
        for attempt in range(build.MAX_ATTEMPTS):
            rng = derive_rng(ROUND3_SEED, "r3", PACK, SUBTASK, split, str(index), str(attempt))
            item, state = scenario._draw(generator, rng, code, names)
            meta = committed.get(item["text"])
            if meta is not None and item["target"] == meta["target"]:
                out[meta["id"]] = state
                break
        else:
            raise ValueError(f"{split} complaint {index}: no attempt reproduces a committed row")
    if len(out) != len(committed):
        raise ValueError(f"{split}: regenerated {len(out)} of {len(committed)} complaint rows")
    return out


@lru_cache(maxsize=None)
def states(split):
    """Case id -> {dates, locale} for every complaint row of the split."""
    if split in scenario.SPLITS:
        return {k: v["state"] for k, v in scenario.regenerate(PACK, SUBTASK, split).items()}
    return _round3({"validation": "val"}.get(split, split))
