"""Where a participant's own Lab 3 runs go: any folder outside the published evidence (F1047).

``rollout score``, ``rollout latency``, ``gates_report`` and ``charts`` take ``--run-dir`` for a participant's own
runs. An explicit ``--run-dir`` at or below the published evidence is refused before anything is read or written,
so a new run can never be reported against the workshop's own optimizer job or overwrite its receipts. Leaving
``--run-dir`` out is the only way to write the published evidence: the workshop's own regeneration.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PUBLISHED = ROOT / "evidence" / "v2" / "hc5"


def participant(path: Path, published: Path = PUBLISHED) -> Path:
    """The resolved ``--run-dir``; a SystemExit when it is the published folder or inside it."""
    resolved, root = path.resolve(), published.resolve()
    if resolved.is_relative_to(root):
        raise SystemExit(f"--run-dir {path}: that is the published evidence ({root}) or a folder inside it. Use a "
                         "folder of your own, for example outputs\\lab03-runs; the published evidence is written only "
                         "when --run-dir is left out (the workshop's own regeneration)")
    return resolved
