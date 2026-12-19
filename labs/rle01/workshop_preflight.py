"""Check the desk admission prompts without fetching a tokenizer."""
from __future__ import annotations

import hashlib
from importlib.metadata import version
import json
from pathlib import Path


RECEIPT = "evidence/packaging/desk-preflight.json"
RECEIPT_SHA256 = "2972f30d5899775c4317c94f67aa739d7321eecf7253fc40d00ebefad72120b2"


def checked_receipt(root, manifest):
    row = json.loads((Path(root) / RECEIPT).read_bytes())
    body = json.dumps(row, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(body).hexdigest() != RECEIPT_SHA256:
        raise ValueError("The recorded admission preflight changed")
    saved = row["preflight"]
    cases = {name for group in manifest["sets"].values() for name in group}
    if (saved["manifest"] != manifest or saved["azure_requests"] != 0
            or set(saved["prompt_tokens"]) != cases):
        raise ValueError("The admission cases or grader differ from the recorded preflight")
    return row


def matching_cache(row):
    from huggingface_hub import constants, try_to_load_from_cache

    # A notebook kernel may already have imported the Hub before offline mode
    # was selected. Only render when the library confirms it is offline.
    if not constants.HF_HUB_OFFLINE:
        return False
    for name, digest in row["tokenizer_sha256"].items():
        location = try_to_load_from_cache(row["model"], name)
        if not isinstance(location, str) or Path(location).parent.name != row["tokenizer_revision"]:
            return False
        if hashlib.sha256(Path(location).read_bytes()).hexdigest() != digest:
            raise ValueError("The local tokenizer differs from its recorded digest")
    return True


async def offline_preflight(root):
    from . import pt_adapter, run_route_a

    row = checked_receipt(root, run_route_a.manifest())
    if (pt_adapter.MODEL != row["model"] or pt_adapter.RENDERER != row["renderer"]
            or version("programmed-training") != row["programmed_training"]):
        raise ValueError("The renderer or Programmed Training version changed")
    if not matching_cache(row):
        return row["preflight"], "Recorded counts for the verified cases. No local recount."
    actual = await run_route_a.preflight_async()
    if actual != row["preflight"]:
        raise ValueError("Local prompt counts differ from the saved preflight")
    return actual, "Local recount matched the recorded prompt counts."
