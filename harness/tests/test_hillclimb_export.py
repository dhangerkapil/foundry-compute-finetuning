"""Evidence exports preserve the complete sealed journal without execution rights."""

from copy import deepcopy
import hashlib
import json

import pytest

from fsi_ft.evidence import build_evidence
from fsi_ft.ledger import ExperimentLedger, SealedFinalError, SPLITS
from test_evidence import config_objects


CONFIGURATION = {"selection": "fixture", "policy": {"minimum_gain": 0}}
RESULT = {"score": .7, "cases": [{"id": "case-one", "correct": True}]}


def _source(tmp_path, state="pending"):
    ledger = ExperimentLedger(tmp_path / "source")
    row = {"attempt_id": "fixture-one", "package": {
        "model": "fixture", "version": "1", "prompt_hash": "a" * 64,
        "reasoning_setting": "low", "adapter_id": "adapter-one", "job_id": None,
        "hyperparameters": {}, "grader_version": "v1"},
        "split_hashes": {name: hashlib.sha256(name.encode()).hexdigest() for name in SPLITS},
        "metrics": {"primary": {"name": "accuracy", "value": .6, "n": 12,
                                 "split": "development", "status": "measured", "interval": None}},
        "cost": {"per_accepted_item_usd": None}, "latency": {"p95_seconds": None},
        "gates": {}, "decision": "historical_only", "reason": "Fixture, no quality claim"}
    ledger.append(row)
    if state == "failed":
        def fail():
            raise RuntimeError("fixture failure")
        with pytest.raises(RuntimeError, match="fixture failure"):
            ledger.run_final(row["package"], row["split_hashes"], fail, configuration=CONFIGURATION)
        started = ledger.read()[1]
    else:
        started = ledger.start_final(row["package"], row["split_hashes"], configuration=CONFIGURATION)
        if state == "completed":
            ledger.complete_final(row["package"], row["split_hashes"], started, RESULT,
                                  configuration=CONFIGURATION)
    config = config_objects()
    config["created_at"] = "2026-12-14T00:00:00Z"
    config["hillclimb_ledger"] = str(ledger.directory)
    return ledger, row, started, config


def _files(directory):
    return {str(path.relative_to(directory)): path.read_bytes()
            for path in directory.rglob("*") if path.is_file()}


@pytest.mark.parametrize("state", ["pending", "completed", "failed"])
def test_export_archives_exact_verified_journal_and_binding(tmp_path, state):
    source, row, started, config = _source(tmp_path, state)
    raw, events = source.path.read_bytes(), source.read()
    output = tmp_path / "export"
    manifest = build_evidence(config, output)
    archive = output / "source-ledger.jsonl"
    assert archive.read_bytes() == raw
    assert [json.loads(line) for line in archive.read_bytes().splitlines()] == events
    assert events[1] == started
    assert events[1]["configuration"] == CONFIGURATION
    if state == "completed":
        assert events[-1]["result"] == RESULT
    elif state == "failed":
        assert events[-1]["error_type"] == "RuntimeError"
    reference = {"path": archive.name, "sha256": hashlib.sha256(raw).hexdigest(),
                 "event_count": len(events)}
    marker = json.loads((output / "ledger-snapshot.json").read_bytes())
    assert marker["source_ledger"] == manifest["hillclimb"]["source_ledger"] == reference
    assert manifest["artifacts_sha256"][archive.name] == reference["sha256"]
    assert marker["sealed_authority"] is False
    assert [event["event"] for event in ExperimentLedger(output).read()] == ["attempt"]
    with pytest.raises(SealedFinalError, match="snapshot"):
        ExperimentLedger(output).start_final(row["package"], row["split_hashes"])


def test_identical_reexport_preserves_every_output_byte(tmp_path):
    _, _, _, config = _source(tmp_path, "completed")
    output = tmp_path / "export"
    first = build_evidence(config, output)
    before = _files(output)
    assert build_evidence(config, output) == first
    assert _files(output) == before


def test_appended_completion_extends_original_archive_and_preserves_projection(tmp_path):
    source, row, started, config = _source(tmp_path)
    output = tmp_path / "export"
    build_evidence(config, output)
    before = (output / "source-ledger.jsonl").read_bytes()
    projection = (output / "ledger.jsonl").read_bytes()
    source.complete_final(row["package"], row["split_hashes"], started, RESULT,
                          configuration=CONFIGURATION)
    manifest = build_evidence(config, output)
    after = (output / "source-ledger.jsonl").read_bytes()
    assert after == source.path.read_bytes() and after.startswith(before) and after != before
    assert json.loads(after.splitlines()[-1])["result"] == RESULT
    assert manifest["hillclimb"]["source_ledger"]["event_count"] == 3
    assert (output / "ledger.jsonl").read_bytes() == projection
    assert "final_test_completed" in (output / "gates.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("change", ["truncate", "replace", "attempts_only", "omit"])
def test_history_loss_is_rejected_before_any_existing_output_changes(tmp_path, change):
    source, row, _, config = _source(tmp_path, "completed")
    output = tmp_path / "export"
    build_evidence(config, output)
    before = _files(output)
    if change == "truncate":
        source.path.write_bytes(source.path.read_bytes().splitlines(keepends=True)[0])
    elif change == "replace":
        replacement = ExperimentLedger(tmp_path / "replacement")
        replacement.append(row)
        source.path.write_bytes(replacement.path.read_bytes())
    else:
        config.pop("hillclimb_ledger")
        if change == "attempts_only":
            config["hillclimb_attempts"] = [row]
    with pytest.raises(ValueError, match="Preserve archived source ledger history"):
        build_evidence(config, output)
    assert _files(output) == before


@pytest.mark.parametrize("change", ["bytes", "path", "sha256", "event_count", "missing"])
def test_existing_archive_must_match_its_binding_before_reexport(tmp_path, change):
    _, _, _, config = _source(tmp_path, "completed")
    output = tmp_path / "export"
    build_evidence(config, output)
    archive = output / "source-ledger.jsonl"
    if change == "bytes":
        archive.write_bytes(archive.read_bytes().replace(b'"score":0.7', b'"score":0.8'))
    elif change == "missing":
        archive.unlink()
    else:
        marker_path = output / "ledger-snapshot.json"
        marker = json.loads(marker_path.read_bytes())
        marker["source_ledger"][change] = {"path": "../outside.jsonl", "sha256": "f" * 64,
                                          "event_count": 999}[change]
        marker_path.write_text(json.dumps(marker), encoding="utf-8")
    before = _files(output)
    with pytest.raises(ValueError):
        build_evidence(config, output)
    assert _files(output) == before


def test_exporting_an_export_retains_original_source_lineage(tmp_path):
    source, _, _, config = _source(tmp_path, "completed")
    first = tmp_path / "first"
    second = tmp_path / "second"
    manifest = build_evidence(config, first)
    config["hillclimb_ledger"] = str(first)
    repeated = build_evidence(config, second)
    assert (second / "source-ledger.jsonl").read_bytes() == source.path.read_bytes()
    assert repeated["hillclimb"]["source_ledger"] == manifest["hillclimb"]["source_ledger"]
    assert "final_test_completed" in (second / "gates.md").read_text(encoding="utf-8")


def test_concurrent_append_cannot_mix_attempts_and_lifecycle_snapshots(tmp_path, monkeypatch):
    import fsi_ft.evidence as evidence
    import fsi_ft.hillclimb_reports as reports

    source, row, started, config = _source(tmp_path)
    original_snapshot = evidence._journal_snapshot
    original_render = reports.render_hillclimb
    before = source.path.read_bytes()
    rendered = []

    def capture_then_append(path):
        snapshot = original_snapshot(path)
        if path == source.path:
            next_row = deepcopy(row)
            next_row["attempt_id"] = "next-attempt"
            source.append(next_row)
            source.complete_final(row["package"], row["split_hashes"], started, RESULT,
                                  configuration=CONFIGURATION)
        return snapshot

    def render(attempts, directory, *, events=None):
        rendered.append((deepcopy(attempts), deepcopy(events)))
        return original_render(attempts, directory, events=events)

    monkeypatch.setattr(evidence, "_journal_snapshot", capture_then_append)
    monkeypatch.setattr(reports, "render_hillclimb", render)
    output = tmp_path / "export"
    manifest = build_evidence(config, output)
    assert source.path.read_bytes() != before
    assert (output / "source-ledger.jsonl").read_bytes() == before
    assert manifest["hillclimb"]["attempts"] == 1
    assert manifest["hillclimb"]["source_ledger"]["event_count"] == 2
    assert len(rendered) == 1
    assert [event["event"] for event in rendered[0][1]] == ["attempt", "final_test_started"]
    assert [attempt["attempt_id"] for attempt in rendered[0][0]] == ["fixture-one"]


def test_damaged_source_chain_is_rejected_before_output_changes(tmp_path):
    source, _, _, config = _source(tmp_path, "completed")
    output = tmp_path / "export"
    build_evidence(config, output)
    before = _files(output)
    source.path.write_bytes(source.path.read_bytes().replace(b'"score":0.7', b'"score":0.8'))
    with pytest.raises(ValueError, match="integrity"):
        build_evidence(config, output)
    assert _files(output) == before
