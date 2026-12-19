"""Reserve shutdown time without extending the validation runtime or claiming absence."""
from contextlib import nullcontext
from types import SimpleNamespace

import pytest

from labs.round3 import validate_one as validation
from labs.round3.tests.test_host import CID, config


def test_cleanup_reserve_is_subtracted_before_admission(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(validation.time, "monotonic", lambda: 100.0)
    monkeypatch.setattr(validation, "lock", lambda path: nullcontext())

    def stop_before_admission(settings, cid, root, available, *, capacity=100):
        assert capacity == 100
        seen.append(available)
        raise RuntimeError("fixture ends before any host admission")

    monkeypatch.setattr(validation, "preflight", stop_before_admission)
    result = validation.run(config(), CID, root=tmp_path)
    assert validation.MAX_RUNTIME == 15000
    assert seen == [15000 - 900 - 10 - 30]
    assert result["status"] == "failed"
    assert all(sample["status"] == "not_started" for sample in result["samples"])
    assert result["cleanup"]["confirmed_absent"] is False


@pytest.mark.parametrize("remaining,expected", [(2000, 900), (45, 45)])
@pytest.mark.parametrize("alive", [True, False])
def test_join_is_clipped_to_deadline_and_never_proves_absence(tmp_path, monkeypatch, remaining, expected, alive):
    joins = []
    monkeypatch.setattr(validation.time, "monotonic", lambda: 100.0)
    monkeypatch.setattr(validation.host, "paths", lambda cid: (tmp_path / "local", tmp_path / "public"))
    owner = SimpleNamespace(thread=SimpleNamespace(ident=1, join=joins.append, is_alive=lambda: alive))
    result = validation.finish_host(config(), CID, owner, tmp_path, 100 + remaining)
    assert joins == [expected]
    assert result["owner_joined"] is not alive
    assert result["status"] == "cleanup_unconfirmed"
    assert result["confirmed_absent"] is False
