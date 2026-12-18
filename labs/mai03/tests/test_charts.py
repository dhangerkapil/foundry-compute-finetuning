"""Offline checks of the MAI-3 chart labels (charts.py, F1021). Fixture ledgers only; nothing reaches Azure."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import charts  # noqa: E402
from test_r1 import CANDIDATE, climb, record, summary  # noqa: E402,F401


def saved_texts(monkeypatch):
    """Every text of every figure saved, by file name, as written."""
    from matplotlib.figure import Figure
    from matplotlib.text import Text
    texts = {}
    save = Figure.savefig

    def capture(figure, filename, *args, **kwargs):
        texts[Path(filename).name] = {t.get_text() for t in figure.findobj(Text)}
        return save(figure, filename, *args, **kwargs)
    monkeypatch.setattr(Figure, "savefig", capture)
    return texts


def test_a_recorded_attempt_leaves_this_lanes_labels(climb, monkeypatch):
    """The charts and the gate report call development 'synthetic development', never held-out, and latency
    whole episodes, never requests."""
    tmp_path, rows = climb
    texts = saved_texts(monkeypatch)
    record(tmp_path, rows, summary(rows, failing=4, instructions=CANDIDATE))
    assert "Synthetic development differences and uncertainty" in texts["hillclimb.png"]
    assert "p95 seconds per episode (every model call and run_tests run)" in texts["pareto.png"]
    assert not (texts["hillclimb.png"] | texts["pareto.png"]) & set(charts.LABELS)
    gates = (tmp_path / "ledger" / "gates.md").read_text(encoding="utf-8")
    assert all(new in gates and old not in gates for old, new in charts.ALT_TEXT.items())
    assert "held-out differences" not in gates.lower() and "per request" not in gates


def test_a_rerender_is_unchanged(climb):
    tmp_path, rows = climb
    record(tmp_path, rows, summary(rows, failing=4, instructions=CANDIDATE))
    first = (tmp_path / "ledger" / "gates.md").read_bytes()
    assert charts.render(tmp_path / "ledger")["gates.md"] and (tmp_path / "ledger" / "gates.md").read_bytes() == first


def test_a_label_the_engine_no_longer_writes_stops_the_render(climb, monkeypatch):
    tmp_path, rows = climb
    record(tmp_path, rows, summary(rows, failing=4, instructions=CANDIDATE))
    monkeypatch.setitem(charts.LABELS, "A title the engine never writes", "Anything")
    with pytest.raises(ValueError, match="no longer writes A title"):
        charts.render(tmp_path / "ledger")


@pytest.mark.parametrize("attempts, events, sets", [
    ([{"metrics": {"primary": {"split": "development"}}}], [], {"development"}),
    ([{"kind": "training", "metrics": {}}], [], {"development"}),
    ([{"metrics": {"splits": {"development": {}, "realistic": {}}}}], [], {"development", "realistic"}),
    ([{"metrics": {"primary": {"split": "development"}}}], [{"event": "final_test_completed"}],
     {"development", "sealed_final"}),
])
def test_the_measured_sets_include_every_split_and_a_sealed_final(attempts, events, sets):
    assert charts.measured_sets(attempts, events) == sets
