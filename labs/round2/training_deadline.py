"""Immutable size-based ownership windows; no service calls or recipe edits."""
from __future__ import annotations

from datetime import UTC, datetime
import hashlib
import json
import math
import os
from pathlib import Path
import re

QUEUE_HOURS = 24
TOKENS_PER_HOUR = 1_000_000
MAX_LIFETIME_HOURS = 48
WATCH_HOURS = 49
ADMISSION_BUFFER_SECONDS = 300
FILE_BUFFER_SECONDS = 3600
SOURCE_SHA256 = hashlib.sha256(Path(__file__).read_text(encoding="utf-8").encode()).hexdigest()


def policy(spec, pack, epochs):
    if pack not in spec.get("inputs", {}) or type(epochs) is not int or epochs not in (1, 2, 3):
        raise ValueError("Deadline requires a frozen pack and integer epoch count")
    tokens = spec["inputs"][pack].get("estimated_tokens_per_epoch")
    if type(tokens) is not int or tokens <= 0:
        raise ValueError("Deadline requires a positive frozen training-token estimate")
    training_hours = math.ceil(tokens * epochs / TOKENS_PER_HOUR)
    lifetime_hours = min(MAX_LIFETIME_HOURS, QUEUE_HOURS + training_hours)
    return {"version": "size-based-v1", "queue_allowance_hours": QUEUE_HOURS,
            "estimated_tokens_per_epoch": tokens, "epochs": epochs,
            "estimated_total_tokens": tokens * epochs, "tokens_per_training_hour": TOKENS_PER_HOUR,
            "training_allowance_hours": training_hours, "maximum_lifetime_hours": MAX_LIFETIME_HOURS,
            "lifetime_seconds": lifetime_hours * 3600,
            "maximum_applied": QUEUE_HOURS + training_hours > MAX_LIFETIME_HOURS}


def freeze(root, cid, intent, response, spec, *, origin="recorded_admission_recovery"):
    """Add a sidecar; keep old intent and exact POST-journal bytes unchanged."""
    root = Path(root)
    match = re.fullmatch(r"(a-extract|a-code|b-extract|b-code)-e([123])-lr03", cid)
    if match is None:
        raise ValueError("Unknown deadline candidate")
    pack, epochs = match[1], int(match[2])
    recipe_bytes = (root / "evidence/round2/recipe.json").read_bytes()
    recipe_sha = hashlib.sha256(recipe_bytes).hexdigest()
    if json.loads(recipe_bytes) != spec or intent.get("recipe_sha256") != recipe_sha:
        raise ValueError("Deadline recipe binding changed")
    if intent.get("pack") != pack or intent.get("hyperparameters") != {
            "n_epochs": epochs, "learning_rate_multiplier": spec["learning_rate_multiplier"]}:
        raise ValueError("Deadline differs from admitted candidate hyperparameters")
    created = response.get("created_at")
    if type(created) not in (int, float) or not math.isfinite(created) or created <= 0:
        raise ValueError("Deadline requires the exact service creation time")
    for key in ("training_file", "validation_file"):
        if response.get(key) != intent.get(key):
            raise ValueError("Deadline response differs from admitted files")
    plan = policy(spec, pack, epochs)
    expected = {"task": "T78", "candidate_id": cid, "job_id": response["id"],
                "recipe_sha256": recipe_sha, "account_sha256": intent["account_sha256"],
                "training_file": intent["training_file"], "validation_file": intent["validation_file"],
                "service_created_at": created, "policy": plan,
                "cancel_at_epoch": created + plan["lifetime_seconds"],
                "file_delete_after_epoch": created + plan["lifetime_seconds"] + FILE_BUFFER_SECONDS}
    folder = root / "evidence/round2/training" / cid
    path = folder / "lifecycle.json"
    if path.exists():
        existing = json.loads(path.read_text(encoding="utf-8"))
        if any(existing.get(k) != v for k, v in expected.items()):
            raise ValueError("Immutable lifecycle deadline changed")
        return existing
    previous = {}
    for source in (folder / "intent.json", folder / "submit.json",
                   root / "outputs/round2/training" / cid / "job.json"):
        if source.exists():
            previous[source.relative_to(root).as_posix()] = hashlib.sha256(source.read_bytes()).hexdigest()
    receipt = {**expected, "recorded_at": datetime.now(UTC).isoformat(), "origin": origin,
               "previous_implementation_cancel_at_epoch": created + 8 * 3600 if origin != "new_admission" else None,
               "preserved_admission_sha256": previous,
               "note": "Queue and training share a fixed creation-bound window. No rolling extension, new POST, recipe or token-budget change."}
    folder.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf-8", newline="\n") as handle:
            json.dump(receipt, handle, indent=2, allow_nan=False)
            handle.write("\n"); handle.flush(); os.fsync(handle.fileno())
    except FileExistsError:
        return freeze(root, cid, intent, response, spec, origin=origin)
    return receipt
