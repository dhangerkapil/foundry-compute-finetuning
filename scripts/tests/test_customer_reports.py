"""Report checks reject omitted outcomes and changed measurements."""
from pathlib import Path

import pytest

from scripts import customer_reports as reports


def test_exact_and_timestamp_only_comparisons():
    assert reports.compare(b"same", b"same")["match"] == "exact"
    old = b'{"at":"yesterday","score":0.5}'
    new = b'{"score":0.5,"at":"today"}'
    assert reports.compare(old, new)["match"] == "different"
    assert reports.compare(old, new, timestamp=True)["match"] == "equal values except generation time"
    assert reports.compare(old, new.replace(b"0.5", b"0.6"), timestamp=True)["match"] == "different"
    assert reports.compare(b'{"score":0.5}', new, timestamp=True)["match"] == "different"


def test_required_inventory_and_match_checks():
    kernel = "main"
    exact = reports.compare(b"report", b"report")
    checks = {name: {"status": "passed", "files": {name: dict(exact)}} for name in reports.expected_checks(kernel)}
    receipt = {"status": "passed", "kernel": kernel, "checks": checks}
    assert reports.complete(receipt, kernel)
    assert not reports.complete({**receipt, "status": "failed"}, kernel)
    assert not reports.complete({**receipt, "kernel": "programmed"}, kernel)
    one = next(iter(checks))
    original = checks[one]
    for bad in ({}, {"status": "passed", "files": {}},
                {"status": "passed", "files": {one: {**exact, "match": "different"}}},
                {"status": "passed", "files": {one: {**exact, "published_sha256": "0" * 64}}}):
        checks[one] = bad
        assert not reports.complete(receipt, kernel)
    checks[one] = original
    checks.pop(one)
    assert not reports.complete(receipt, kernel)


@pytest.mark.parametrize("fault", [None, "missing", "changed-input", "changed-output"])
def test_worker_starts_fresh_and_restores_scratch_files(tmp_path, fault):
    folder = tmp_path / "report"
    folder.mkdir()
    (folder / "input").write_bytes(b"input")
    (folder / "output").write_bytes(b"output")
    def build(at):
        assert not (at / "output").exists()
        if fault != "missing":
            (at / "output").write_bytes(b"changed" if fault == "changed-output" else b"output")
        if fault == "changed-input":
            (at / "input").write_bytes(b"changed")
    if fault in {"missing", "changed-input"}:
        with pytest.raises((OSError, ValueError)):
            reports.generated(tmp_path, "report", ("output",), build, inputs=("input",))
    else:
        result = reports.generated(tmp_path, "report", ("output",), build, inputs=("input",))
        assert result["report/output"]["match"] == ("different" if fault else "exact")
    assert (folder / "output").read_bytes() == b"output"
    assert (folder / "input").read_bytes() == b"input"


def test_protected_trees_are_rejected(tmp_path):
    with pytest.raises(ValueError):
        reports.check_scratch(tmp_path)
    with pytest.raises(ValueError):
        reports.expected_checks("unknown")


def test_both_archived_sources_require_exact_recorded_bytes():
    root = Path(__file__).resolve().parents[2]
    delta = reports.delivery.parse((root / "scripts/replay_sources/mc03.json").read_bytes())
    assert set(delta["sources"]) == set(reports.HISTORICAL_MC)
    for name, expected in reports.HISTORICAL_MC.items():
        row = delta["sources"][name]
        raw = (root / name).read_bytes().replace(b"\r\n", b"\n")
        assert reports.digest(reports.historical_source(raw, row, expected)) == expected
        with pytest.raises(ValueError, match="identity"):
            reports.historical_source(raw + b" ", row, expected)
        with pytest.raises(ValueError, match="recorded input"):
            reports.historical_source(raw, {**row, "slices": []}, expected)
        with pytest.raises(ValueError, match="Overlapping"):
            reports.historical_source(raw, {**row, "slices": row["slices"] * 2}, expected)


def test_old_ledger_header_is_allowed_only_for_an_empty_event_table(tmp_path):
    path = tmp_path / "ledger.md"
    header = b"| Event | Package SHA-256 | Recorded UTC | Result or failure |\n|---|---|---|---|\n"
    path.write_bytes(b"score 0.7\n" + header)
    reports.historical_layout("hc3/b-code", tmp_path)
    assert path.read_bytes() == b"score 0.7\n| Event | Package SHA-256 | Recorded UTC |\n|---|---|---|\n"
    for raw in (header + b"event", header * 2, b""):
        path.write_bytes(raw)
        with pytest.raises(ValueError, match="empty final-event"):
            reports.historical_layout("hc3/a-extract", tmp_path)
        assert path.read_bytes() == raw


def test_only_archived_gate_renderer_references_change(tmp_path):
    path = tmp_path / "gates.md"
    link = b"[render_hillclimb](../../../../../harness/fsi_ft/hillclimb_reports.py)"
    path.write_bytes(b"metric 0.2\n" + link)
    reports.historical_layout("hc4/b-code", tmp_path)
    assert path.read_bytes() == b"metric 0.2\n" + link
    reports.historical_layout("hc4/r1-90f/b-code", tmp_path)
    assert path.read_bytes() == b"metric 0.2\n" + link.replace(b"../", b"", 1)
    with pytest.raises(ValueError, match="one historical"):
        reports.historical_layout("hc4/r1-90f/b-code", tmp_path)
