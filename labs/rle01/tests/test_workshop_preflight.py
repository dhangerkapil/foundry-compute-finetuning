"""Regression tests for the offline admission check in the desk notebook."""
import asyncio
from copy import deepcopy
import json
from pathlib import Path
from unittest.mock import AsyncMock, Mock, patch

import pytest

from labs.rle01 import run_route_a, workshop_preflight as check


ROOT = Path(__file__).resolve().parents[3]
ROW = json.loads((ROOT / check.RECEIPT).read_bytes())
MANIFEST = ROW["preflight"]["manifest"]


def test_current_desks_match_record():
    assert check.checked_receipt(ROOT, run_route_a.manifest()) == ROW


@pytest.mark.parametrize("key", ["grader", "schedule_seed", "sets", "sha256"])
def test_refuse_different_cases_or_grader(key):
    manifest = deepcopy(MANIFEST)
    manifest[key] = {} if key in {"sets", "sha256"} else "changed"
    with pytest.raises(ValueError, match="cases or grader"):
        check.checked_receipt(ROOT, manifest)


def test_refuse_changed_receipt(tmp_path):
    row = deepcopy(ROW)
    row["preflight"]["prompt_tokens"][MANIFEST["sets"]["train"][0]] += 1
    receipt = tmp_path / check.RECEIPT
    receipt.parent.mkdir(parents=True)
    receipt.write_text(json.dumps(row), encoding="utf-8")
    with pytest.raises(ValueError, match="preflight changed"):
        check.checked_receipt(tmp_path, MANIFEST)


def test_refuse_corrupt_tokenizer(tmp_path, monkeypatch):
    import huggingface_hub as hub
    from huggingface_hub import constants

    path = tmp_path / ROW["tokenizer_revision"] / "tokenizer.json"
    path.parent.mkdir()
    path.write_bytes(b"wrong")
    monkeypatch.setattr(constants, "HF_HUB_OFFLINE", True)
    monkeypatch.setattr(hub, "try_to_load_from_cache", lambda *_: str(path))
    with pytest.raises(ValueError, match="recorded digest"):
        check.matching_cache(ROW)


@pytest.mark.parametrize("offline", [False, True])
def test_unavailable_cache_never_requests_or_renders(offline, monkeypatch):
    import huggingface_hub as hub
    from huggingface_hub import constants

    lookup = Mock(return_value=None)
    render = AsyncMock(side_effect=AssertionError("Unexpected render"))
    monkeypatch.setattr(constants, "HF_HUB_OFFLINE", offline)
    monkeypatch.setattr(hub, "try_to_load_from_cache", lookup)
    monkeypatch.setattr(run_route_a, "manifest", lambda: MANIFEST)
    monkeypatch.setattr(run_route_a, "preflight_async", render)
    async def run():
        with patch("socket.socket.connect", side_effect=AssertionError("Unexpected connection")):
            return await check.offline_preflight(ROOT)

    outcome, method = asyncio.run(run())
    assert outcome == ROW["preflight"] and "No local recount" in method
    assert lookup.call_count == int(offline)
    render.assert_not_awaited()


def test_refuse_different_local_count(monkeypatch):
    monkeypatch.setattr(check, "matching_cache", lambda row: True)
    monkeypatch.setattr(run_route_a, "manifest", lambda: MANIFEST)
    monkeypatch.setattr(run_route_a, "preflight_async", AsyncMock(return_value={}))
    with pytest.raises(ValueError, match="prompt counts differ"):
        asyncio.run(check.offline_preflight(ROOT))
