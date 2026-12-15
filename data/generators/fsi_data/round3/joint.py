"""Joint workflow packets: one draw gives the packet, its extraction target and its codes.

Lab 3B (T91 decision D2) needs settlement packets whose extraction target and
break codes come from the same scenario. The round-3 generators draw one or
the other: `settlement._build(rng, code_task)` returns the codes before its
extraction-gold section runs.

`round3/settlement.py` is hash-bound by the HC-3 and HC-4 split contracts, so
it is not edited. `settlement_joint` runs `_build`'s own source with its early
code-path return removed, in the module's own namespace. The extraction-gold
section reads only state that both paths compute and draws no random numbers,
so for the same random stream:

- the packet text and the codes are the code path's, byte for byte;
- the extraction target comes from the unchanged extraction-gold section;
- with `code_task=False` the result equals `gen_extract`'s.

The tests in `data/generators/tests/test_round3_joint.py` pin all three. The
rows follow the code-task packet distribution, not the extraction pack's.
Ingress facts and ticket gold are added by the workflow sidecar step, not here.

Rejected instructions (lead decision Q147, 15 December 2026). A rejected
instruction (primary code SBR-STA-03 or SBR-OPS-04) puts status "rejected" in
the timeline, which the round-3 extraction schema cannot express (23 of 400
draws in the first check). A schema v2 was rejected because it would change
the extraction contract that the tuned adapters and the hash-bound HC-3 and
HC-4 contracts use. So `settlement_joint_row` leaves those primary codes out
at draw time: it tries attempt 0, 1, 2 ... of the row's own namespace and
keeps the first draw whose primary code is not a rejected instruction. The
rule never looks at model output. Secondary codes share the primary's kind,
so a rejected instruction can never be a secondary code of a kept row.
"""
from __future__ import annotations

import inspect
import random

from ..common import derive_rng
from . import settlement

# The code path's return, and the final return, exactly as they appear in settlement._build.
_EARLY = ('    if code_task:\n'
          '        meta["primary_code"] = codes[0]\n'
          '        return {"text": text, "target": {"code": codes}, "renderer": "packet", "meta": meta}\n')
_LATE = '    return {"text": text, "target": tgt, "renderer": "packet", "meta": meta}\n'
# Primary codes whose packets end in a rejected instruction: outside the extraction schema.
REJECTED_PRIMARY = frozenset({"SBR-STA-03", "SBR-OPS-04"})
JOINT_RULE = "Q147: skip attempts whose primary code is SBR-STA-03 or SBR-OPS-04; keep the first other attempt"
MAX_ATTEMPTS = 50


def _joint_build():
    """settlement._build with the early return removed and the codes returned beside the target."""
    source = inspect.getsource(settlement._build)
    if source.count(_EARLY) != 1 or source.count(_LATE) != 1:
        raise RuntimeError("settlement._build changed: its code-path or final return no longer matches")
    source = source.replace(_EARLY, '    if code_task:\n        meta["primary_code"] = codes[0]\n')
    source = source.replace(_LATE, '    return {"text": text, "target": tgt, "renderer": "packet", "meta": meta,\n'
                                   '            "code_target": {"code": codes} if code_task else None}\n')
    namespace = dict(vars(settlement))
    exec(compile(source, f"{settlement.__file__}#joint", "exec"), namespace)  # noqa: S102 - pinned source
    return namespace["_build"]


_BUILD = _joint_build()


def settlement_joint(rng: random.Random) -> dict:
    """One settlement packet on the code path, with its extraction target and its break codes."""
    return _BUILD(rng, code_task=True)


def settlement_extract_path(rng: random.Random) -> dict:
    """The same builder on the extraction path. Used only to prove parity with gen_extract."""
    return _BUILD(rng, code_task=False)


def settlement_joint_row(seed: int, *namespace: str) -> dict:
    """One 3B joint row: the first attempt of this namespace whose primary code is not a rejected instruction."""
    for attempt in range(MAX_ATTEMPTS):
        row = settlement_joint(derive_rng(seed, *namespace, str(attempt)))
        if row["code_target"]["code"][0] not in REJECTED_PRIMARY:
            row["meta"].update(joint_attempt=attempt, joint_rule=JOINT_RULE)
            return row
    raise RuntimeError(f"No kept draw in {MAX_ATTEMPTS} attempts for namespace {namespace}")
