import gzip
import hashlib
import html
import json
from copy import deepcopy
from pathlib import Path

from PIL import Image
import pytest

from fsi_ft.hillclimb_reports import (
    _load_hashed, _pareto_frontier, _split_label, render_hillclimb,
)
from scripts import customer_delivery as delivery
from scripts.rebuild_history import import_round2, validation_bytes


def attempt(identifier="one", *, score=.8, cost=.02):
    return {
        "attempt_id": identifier, "label": identifier, "use_case": "Example",
        "metrics": {"primary": {"name": "accuracy", "value": score, "split": "development", "n": 60,
                                "status": "measured", "score_interval": {"ci_low": .7, "ci_high": .9, "confidence": .95}}},
        "cost": {"per_accepted_item_usd": cost}, "latency": {"p95_seconds": 2.5, "ratio": 1.4},
        "gates": [{"gate": "G1", "status": "pass", "passed": True, "reason": "Measured headroom", "details": {}}],
        "decision": "hold", "reason": "More gate evidence is required",
    }


def test_render_keeps_failed_and_unknown_attempts(tmp_path):
    first = attempt("one")
    second = attempt("two", score=.7, cost=None)
    second["gates"] = [{"gate": "G1", "status": "fail", "passed": False, "reason": "No headroom", "details": {}}]
    result = render_hillclimb([first, second], tmp_path)
    assert set(result) == {"hillclimb.png", "pareto.png", "gates.md"}
    for name, digest in result.items():
        assert hashlib.sha256((tmp_path / name).read_bytes()).hexdigest() == digest
    for name in ("hillclimb.png", "pareto.png"):
        with Image.open(tmp_path / name) as img:
            assert img.width >= 1400 and img.height >= 700
    text = (tmp_path / "gates.md").read_text(encoding="utf-8")
    assert "| one | pass | not evaluated" in text
    assert "| two | fail | not evaluated" in text
    assert "Cost per accepted item: unmeasured" in text
    assert "latency ratio: 1.4000" in text
    assert "No gate evidence supplied" in text
    assert "| one | Development |" in text
    assert "Synthetic development" not in text


def test_training_stage_is_not_an_unmeasured_scoring_attempt(tmp_path):
    baseline = attempt("baseline-0")
    baseline["kind"] = "baseline"
    baseline["dataset_type"] = "synthetic"
    training = attempt("train-1")
    training.update(kind="training", metrics={}, cost={}, latency={})
    render_hillclimb([baseline, training], tmp_path)
    text = (tmp_path / "gates.md").read_text(encoding="utf-8")
    assert "| Baseline: baseline-0 | Synthetic development |" in text
    assert "| Training: train-1 | pass |" in text
    assert "| Training: train-1 | Development |" not in text


def test_score_provenance_overrides_the_row_default():
    row = {"dataset_type": "synthetic"}
    assert _split_label(row, "development", {}) == "Synthetic development"
    assert _split_label(row, "development", {"dataset_type": "public"}) == "Development"
    assert _split_label(row, "sealed_final", {"dataset_type": "realistic"}) == "Sealed final"


@pytest.mark.parametrize("historical,dataset_type,expected", [
    (False, None, "Development"),
    (False, "synthetic", "Synthetic development"),
    (True, None, "Synthetic development"),
    (True, "public", "Development"),
])
def test_development_label_uses_recorded_provenance(historical, dataset_type, expected):
    row = {"historical_only": historical}
    score = {} if dataset_type is None else {"dataset_type": dataset_type}
    assert _split_label(row, "development", score) == expected
    assert _split_label(row, "validation", score) == "Validation"


def test_paired_bounds_do_not_become_score_intervals(tmp_path):
    row = attempt()
    row["metrics"]["primary"].pop("score_interval")
    row["metrics"]["primary"]["interval"] = {"difference": .02, "ci_low": -.04, "ci_high": .05, "confidence": .95}
    render_hillclimb([row], tmp_path)
    text = (tmp_path / "gates.md").read_text(encoding="utf-8")
    assert "+0.0200 [-0.0400, +0.0500]" in text
    assert "no significant difference" in text
    assert "0.8000" in text


def test_gate_parameters_and_sealed_start_are_rendered(tmp_path):
    row = attempt()
    row["gates"][0]["details"] = {"pass_threshold": .8, "definition": "score < threshold", "n_resamples": 10000}
    row["historical_only"] = True
    row["caveat"] = "Historical serving comparison."
    row["sources"] = {"evidence/round2/scoped/example/report.json": "a" * 64}
    render_hillclimb([row], tmp_path, events=[{"event": "final_test_started", "event_id": "start-one"}])
    text = (tmp_path / "gates.md").read_text(encoding="utf-8")
    assert "10000" in text and "pass_threshold" in text
    assert "score &lt; threshold" in text
    assert "final_test_started" in text and "start-one" in text
    paragraph = next(line for line in text.splitlines() if line.startswith(row["caveat"]))
    assert "[Original serving report](" in paragraph
    assert "evidence/round2/scoped/example/report.json)" in paragraph


def test_sealed_scores_intervals_and_dodged_points_are_visible(tmp_path, monkeypatch):
    from matplotlib.figure import Figure
    captured = {}
    savefig = Figure.savefig

    def capture(figure, filename, *args, **kwargs):
        if Path(filename).name == "hillclimb.png":
            score_ax, delta_ax = figure.axes
            captured["points"] = {collection.get_label(): collection.get_offsets().tolist()
                                  for collection in score_ax.collections
                                  if not collection.get_label().startswith("_")}
            captured["limits"] = score_ax.get_ylim()
            captured["paired"] = [segment.tolist() for line in delta_ax.collections for segment in line.get_segments()]
        return savefig(figure, filename, *args, **kwargs)

    monkeypatch.setattr(Figure, "savefig", capture)
    row = attempt()
    row["package_hash"] = "a" * 64
    row["metrics"]["primary"]["dataset_type"] = "synthetic"
    result = {"metric": "accuracy", "n": 40, "base_score": .5, "chosen_score": .8,
              "paired_interval": {"difference": .3, "ci_low": .1, "ci_high": .4, "confidence": .95},
              "dataset_type": "realistic"}
    event = {"event": "final_test_completed", "package_hash": row["package_hash"], "result": result}
    before = deepcopy((row, event))
    render_hillclimb([row], tmp_path, events=iter([event]))
    assert (row, event) == before
    assert captured["limits"] == (0, 1.04)
    development = captured["points"]["Synthetic development"][0]
    final = captured["points"]["Sealed final"][0]
    assert development[1] == final[1] == .8
    assert development[0] != final[0]
    assert captured["paired"] == [[[.1, 0.0], [.4, 0.0]]]
    text = html.unescape((tmp_path / "gates.md").read_text(encoding="utf-8"))
    assert "| one | Sealed final | 40 | 0.5000 | 0.8000 | +0.3000 [+0.1000, +0.4000] |" in text
    assert '"chosen_score": 0.8' in text and '"base_score": 0.5' in text
    assert '"dataset_type": "realistic"' in text


@pytest.mark.parametrize("result", [
    {"score": .8, "cases": 40},
    {"metric": "accuracy", "n": 40, "base_score": .5, "chosen_score": .8,
     "paired_interval": {"difference": .2, "ci_low": .1, "ci_high": .4, "confidence": .95},
     "dataset_type": "realistic"},
])
def test_generic_or_invalid_sealed_result_is_retained_without_invented_score(tmp_path, result):
    row = attempt()
    row["package_hash"] = "a" * 64
    render_hillclimb([row], tmp_path, events=[
        {"event": "final_test_completed", "package_hash": row["package_hash"], "result": result}])
    text = html.unescape((tmp_path / "gates.md").read_text(encoding="utf-8"))
    assert "Structured sealed comparison unavailable" in text
    assert "| one | Sealed final |" not in text
    assert '"result": {' in text
    assert '"score": 0.8' in text or '"chosen_score": 0.8' in text


@pytest.mark.parametrize("mutation", [
    lambda row: row["cost"].update(per_accepted_item_usd=float("nan")),
    lambda row: row["latency"].update(p95_seconds=-1),
    lambda row: row["metrics"]["primary"].update(value=None),
    lambda row: row["metrics"]["primary"].update(score_interval={"ci_low": .9, "ci_high": .7, "confidence": .95}),
    lambda row: row["gates"][0].update(passed=False),
])
def test_invalid_evidence_is_rejected(tmp_path, mutation):
    row = attempt()
    mutation(row)
    with pytest.raises(ValueError):
        render_hillclimb([row], tmp_path)


def test_duplicate_attempts_fail_before_writing(tmp_path):
    with pytest.raises(ValueError, match="unique"):
        render_hillclimb([attempt(), attempt()], tmp_path)
    assert not list(tmp_path.iterdir())


def test_pareto_retains_tradeoffs_and_ties():
    assert _pareto_frontier([(1, .8), (2, .7), (3, .9), (1, .8)]) == [0, 2, 3]


def test_hashed_input_fails_on_changes_or_escape(tmp_path):
    source = tmp_path / "input.json"
    source.write_text('{"score": 0.9}', encoding="utf-8")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    assert _load_hashed(tmp_path, "input.json", digest)[0]["score"] == .9
    source.write_text('{"score": 1.0}', encoding="utf-8")
    with pytest.raises(ValueError, match="hash changed"):
        _load_hashed(tmp_path, "input.json", digest)
    with pytest.raises(ValueError, match="leaves"):
        _load_hashed(tmp_path, "../outside.json")


def test_validation_reader_checks_storage_and_frozen_payload(tmp_path):
    name = "evidence/round2/b-code/validation/run.json"
    raw = b'{"score":0.9}'
    expected = hashlib.sha256(raw).hexdigest()
    plain, gz = tmp_path / name, tmp_path / (name + ".gz")
    plain.parent.mkdir(parents=True)
    plain.write_bytes(raw)
    assert validation_bytes(tmp_path, name, expected, {}) == raw
    with pytest.raises(ValueError, match="frozen selection"):
        validation_bytes(tmp_path, name, "0" * 64, {})

    packed = gzip.compress(raw, mtime=0)
    gz.write_bytes(packed)
    runs = {name: {"logical_path": name, "stored_path": name + ".gz", "encoder": delivery.ENCODER,
                   "payload": delivery.binding(raw), "container": delivery.binding(packed),
                   "git_blob": delivery.blob_id(raw, "0" * 40)}}
    with pytest.raises(ValueError, match="Ambiguous"):
        validation_bytes(tmp_path, name, expected, runs)
    plain.unlink()
    with pytest.raises(ValueError, match="Unregistered"):
        validation_bytes(tmp_path, name, expected, {})
    assert validation_bytes(tmp_path, name, expected, runs) == raw
    with pytest.raises(ValueError, match="frozen selection"):
        validation_bytes(tmp_path, name, "0" * 64, runs)
    bad = {name: {**runs[name], "payload": delivery.binding(b'{"score":0.8}')}}
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        validation_bytes(tmp_path, name, expected, bad)
    gz.write_bytes(packed[:-1])
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        validation_bytes(tmp_path, name, expected, runs)
    gz.unlink()
    with pytest.raises(FileNotFoundError):
        validation_bytes(tmp_path, name, expected, runs)


@pytest.mark.parametrize("path", ["../run.json", "evidence/../run.json", "C:/run.json", r"..\run.json"])
def test_validation_reader_rejects_traversal(tmp_path, path):
    with pytest.raises(ValueError, match="Unsafe relative path"):
        validation_bytes(tmp_path, path, "0" * 64, {})


@pytest.mark.parametrize("pack,selected,realistic", [
    ("b-code", "b-code-e1-lr03-high-8192", .85),
    ("a-extract", "a-extract-e1-lr03-medium-8192", None),
])
def test_real_round2_import_retains_every_configuration(pack, selected, realistic):
    root = Path(__file__).resolve().parents[2]
    rows = import_round2(root, pack)
    assert len(rows) == 7
    archived = root / "evidence/v2/hc3" / pack / "ledger.jsonl"
    events = [json.loads(line) for line in archived.read_bytes().splitlines()]
    journal_fields = {"sequence", "event", "event_id", "previous_hash", "schema_version",
                      "recorded_at_utc", "event_hash", "package_hash"}
    assert rows == [{k: v for k, v in event.items() if k not in journal_fields} for event in events]
    assert rows[0]["attempt_id"] == f"{pack}-round1-reference"
    assert "development" in rows[0]["metrics"]["splits"] and "realistic" in rows[0]["metrics"]["splits"]
    assert len({row["attempt_id"] for row in rows}) == 7
    candidates = rows[1:]
    assert {(r["package"]["hyperparameters"]["n_epochs"], r["package"]["reasoning_setting"]) for r in candidates} == {
        (epoch, effort) for epoch in (1, 2, 3) for effort in ("medium", "high")}
    chosen = next(row for row in candidates if row["attempt_id"] == selected)
    assert chosen["metrics"]["splits"]["development"]["value"] is None
    measured_realistic = chosen["metrics"]["splits"]["realistic"]["value"]
    if realistic is not None:
        assert measured_realistic == pytest.approx(realistic)
    else:
        assert measured_realistic > .9
    assert "sealed_v2" in chosen["metrics"]["splits"]
    assert all(row["split_hashes"]["sealed_final"] is None for row in rows)
    assert all(all(gate["status"] == "not_evaluated" and gate["passed"] is None for gate in row["gates"]) for row in rows)
    assert all(row["cost"]["per_accepted_item_usd"] is None for row in rows)
    assert all(row["decision"] == "historical_only" for row in rows)
    assert any(not row["metrics"]["historical_validation_eligible"] for row in candidates)
    assert "UNVERIFIED" in chosen["caveat"]
    encoded = json.dumps(rows)
    assert str(root) not in encoded
