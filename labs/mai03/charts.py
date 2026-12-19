"""The MAI-3 ledger's charts and gate report, labelled for what this lane measures (F1021).

The shared hill-climb engine titles its paired panel "Held-out differences" and labels latency "per request". Every
MAI-3 attempt is measured on the synthetic development split, and its latency is the p95 time of whole episodes
(every model call and `run_tests` run), so this lane's copies say so. The engine is not changed: other lanes bind
its source hash. A label the engine no longer writes, or a measurement on another set (a sealed final), stops the
render rather than leaving a wrong label.

    python labs/mai03/charts.py --output evidence/v2/hc6/ledger
"""
import argparse
import json
import sys
from contextlib import contextmanager
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for path in (HERE, ROOT / "harness"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

LABELS = {"Held-out differences and uncertainty": "Synthetic development differences and uncertainty",
          "p95 seconds per request": "p95 seconds per episode (every model call and run_tests run)"}
ALT_TEXT = {
    "![Every package score by measured set, with paired held-out differences and their 95% intervals.](hillclimb.png)":
        "![Every package score on synthetic development, with paired differences against R0 and their 95% intervals. "
        "None of these is a held-out result.](hillclimb.png)",
    "![Quality versus cost per accepted item; unavailable costs are omitted. A separate panel shows measured p95 latency.](pareto.png)":
        "![Quality versus cost per accepted item; unavailable costs are omitted. A separate panel shows the measured p95 "
        "time of whole episodes, not of single requests.](pareto.png)",
}


def measured_sets(attempts, events):
    """Every set the report shows: each attempt's measured splits, and a sealed final if one was completed."""
    sets = set()
    for row in attempts:
        metrics = row.get("metrics") or {}
        sets |= set(metrics.get("splits") or {(metrics.get("primary") or {}).get("split", "development")})
    if any(event.get("event") == "final_test_completed" for event in events):
        sets.add("sealed_final")
    return sets


@contextmanager
def relabelled(found):
    """While open, every figure saved has the engine's labels replaced by this lane's; found collects those seen."""
    from matplotlib.figure import Figure
    from matplotlib.text import Text
    save = Figure.savefig

    def relabel(figure, *args, **kwargs):
        for text in figure.findobj(Text):
            if text.get_text() in LABELS:
                found.add(text.get_text())
                text.set_text(LABELS[text.get_text()])
        return save(figure, *args, **kwargs)
    Figure.savefig = relabel
    try:
        yield
    finally:
        Figure.savefig = save


def render(output):
    """Render the ledger at output with the shared engine, relabelled for MAI-3. Returns the artifact hashes."""
    import hashlib
    from fsi_ft.hillclimb_reports import render_hillclimb
    from fsi_ft.ledger import ExperimentLedger
    output = Path(output)
    ledger = ExperimentLedger(output)
    events = ledger.read()
    attempts = [event for event in events if event["event"] == "attempt"]
    sets = measured_sets(attempts, events)
    if sets != {"development"}:
        raise ValueError("MAI-3 labels describe development only; this ledger also shows " +
                         ", ".join(sorted(sets - {"development"})))
    found = set()
    with relabelled(found):
        render_hillclimb(attempts, output, events=events)
    if found != set(LABELS):
        raise ValueError("the engine no longer writes " + ", ".join(sorted(set(LABELS) - found)) + ": update LABELS")
    gates = output / "gates.md"
    text = gates.read_bytes().decode("utf-8")
    for old, new in ALT_TEXT.items():
        if old not in text:
            raise ValueError("gates.md has no " + old.split("](")[1].rstrip(")") + " alt text to replace: update ALT_TEXT")
        text = text.replace(old, new)
    gates.write_bytes(text.encode("utf-8"))
    return {name: hashlib.sha256((output / name).read_bytes()).hexdigest() for name in ("hillclimb.png", "pareto.png", "gates.md")}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--output", type=Path, required=True, help="the MAI-3 ledger folder")
    print(json.dumps(render(parser.parse_args(argv).output)))


if __name__ == "__main__":
    main()
