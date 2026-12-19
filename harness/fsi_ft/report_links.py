"""Display lab reports from a notebook without changing the archived evidence."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
from urllib.parse import quote, unquote, urlsplit, urlunsplit


PLAN_SECTION = "7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab"


def notebook_markdown(path: Path, folder: Path, *, root: Path) -> str:
    """Rebase local links. Only the known, unpublished build note becomes text."""
    root, path, folder = root.resolve(), path.resolve(), folder.resolve()
    if not path.is_relative_to(root) or not folder.is_relative_to(root):
        raise ValueError("Report and notebook must be inside the workshop")
    text = path.read_text(encoding="utf-8")
    record = root / "PUBLISHED-COPY.json"
    plan = root / "docs" / "PLAN.md"
    href = Path(os.path.relpath(plan, path.parent)).as_posix()
    contract = f"[Workshop evidence contract]({href}#{PLAN_SECTION})"
    if (path.name == "scorecard.md" and contract in text
            and not plan.exists() and record.is_file()
            and json.loads(record.read_bytes()).get("kind") == "published_copy_neutral_relabel"):
        text = text.replace(contract, "Workshop evidence contract (build note omitted)")

    def rebase(match):
        parts = urlsplit(match[1])
        if parts.scheme or parts.netloc or not parts.path:
            return match[0]
        target = (path.parent / unquote(parts.path)).resolve()
        if not target.is_relative_to(root) or not target.exists():
            raise ValueError(f"Report link target is missing or outside the repository: {match[1]}")
        relative = Path(os.path.relpath(target, folder)).as_posix()
        return "](" + urlunsplit(("", "", quote(relative, safe="/"), parts.query, parts.fragment)) + ")"

    return re.sub(r"\]\(([^)\s]+)\)", rebase, text)
