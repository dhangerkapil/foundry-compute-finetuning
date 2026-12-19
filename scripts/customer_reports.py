"""Offline rebuilds of the public V2 reports in a disposable logical input tree.

The source-side checks for reports that require sealed data are separate.
Only the validator calls these workers. A worker never writes in a checkout
or in the delivered workspace.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from types import SimpleNamespace

if __package__:
    from . import customer_delivery as delivery
else:
    import customer_delivery as delivery


LABS = ("3A", "3B", "3C", "3D")
MAI_RUNS = ("probe1", "probe2", "probe3", "probe4", "main1", "main2")
MC = "evidence/v2/mc/mc03"
DESK = "evidence/v2/rle/mc2-serving"
CHARTS = ("gates.md", "hillclimb.png", "pareto.png")
LEDGERS = (
    "hc3/a-extract", "hc3/b-code",
    "hc4/a-extract", "hc4/b-code", "hc4/b-extract", "hc4/banking77",
    "hc4/r1-90f/b-code", "hc4/r1-90f/banking77",
    *(f"hc5/{lab}" for lab in LABS), "hc6/ledger",
)
ECONOMICS = ("README.md", "economics-data-zone.json", "economics-global.json",
             "package-manifest.json", "package-report.json", "pareto.png", "rates.json",
             "serial-summary.json", "sources.json")
FIXED_TIME = "2026-12-12T00:00:00+00:00"
HISTORICAL_MC = {
    "labs/mc03/build_evidence.py": "deda96614a316dd70e79f9646793fea9bb0937aa796a4d7e9e75997aa93e007f",
    "labs/mc03/operations.py": "0c4d87063e37156f5ffd9747c4696847f6eecd3eef408e2bfc15c4ae1cfb0ef8",
}
WINDOWS_SOURCES = {
    "labs/mc03/operations.py": "7e99e72f072975d0470955247f8a3f6e471983fa84267d13d3116b40449ac960",
    "labs/lab05/serving_costs.py": "831ff87921c02b07e950ae1d30db0508646360d4c0734ea1012700739b885b35",
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def compare(before, after, *, timestamp=False):
    """A comparison is exact unless the designated MAI report has only a new run time."""
    result = {"published_sha256": digest(before), "rebuilt_sha256": digest(after)}
    if before == after:
        return {**result, "match": "exact"}
    if timestamp:
        old, new = delivery.parse(before), delivery.parse(after)
        if (isinstance(old.get("at"), str) and isinstance(new.get("at"), str)
                and old.pop("at") and new.pop("at") and delivery.encoded(old) == delivery.encoded(new)):
            return {**result, "match": "equal values except generation time"}
    return {**result, "match": "different"}


def check_scratch(root):
    """Only a view created by logical_inputs may be used for reconstruction."""
    if (root.name != "workshop" or not root.parent.name.startswith("logical-")
            or root == Path(__file__).resolve().parents[1] or (root / ".git").exists()
            or (root / ".venv").exists() or not (root / delivery.RUNS).is_file()):
        raise ValueError("Report worker requires the isolated logical input view")
    record = delivery.parse((root / delivery.RUNS).read_bytes())
    for name, row in record["runs"].items():
        path = root / delivery.cc.safe_relative(name)
        delivery.cc.no_links(path, root)
        raw = delivery.verify(path.read_bytes(), row["payload"], name)
        if (row["git_blob"] != delivery.blob_id(raw, record["source_revision"])
                or (root / delivery.cc.safe_relative(row["stored_path"])).exists()):
            raise ValueError(f"Incorrect logical input at {name}")


def expected_checks(kernel):
    if kernel == "programmed":
        return {"serving sensitivity"}
    if kernel != "main":
        raise ValueError("Unknown replay interpreter")
    return {"saved answers " + run for run in MAI_RUNS} | set(LEDGERS) | {
        "scorecard main1", "scorecard main2", "economics", "economics revision 2",
        "historical comparison", "measured serving"}


def complete(receipt, kernel):
    checks = receipt.get("checks", {})
    return (receipt.get("status") == "passed" and receipt.get("kernel") == kernel
            and set(checks) == expected_checks(kernel) and all(
                check.get("status") == "passed" and check.get("files") and all(
                    file.get("match") in {"exact", "equal values except generation time"}
                    and delivery.HASH.fullmatch(file.get("published_sha256", ""))
                    and delivery.HASH.fullmatch(file.get("rebuilt_sha256", ""))
                    and (file["match"] == "exact") == (file["published_sha256"] == file["rebuilt_sha256"])
                    for file in check["files"].values())
                for check in checks.values()))


def generated(root, folder, names, build, *, timestamp=False, inputs=()):
    """Start without old outputs, check every new file, then reset the scratch inputs."""
    check_dir = root / delivery.cc.safe_relative(folder)
    names = tuple(names)
    if not names or len(set(names)) != len(names) or set(names) & set(inputs):
        raise ValueError("Each reconstruction needs a distinct, nonempty output inventory")
    paths = {name: check_dir / delivery.cc.safe_relative(name) for name in (*names, *inputs)}
    for path in paths.values():
        delivery.cc.no_links(path, root)
    saved = {name: path.read_bytes() for name, path in paths.items()}
    try:
        for name in names:
            paths[name].unlink()
        build(check_dir)
        for name in inputs:
            if paths[name].read_bytes() != saved[name]:
                raise ValueError(f"Builder changed an input at {folder}/{name}")
        return {f"{folder}/{name}": compare(saved[name], paths[name].read_bytes(), timestamp=timestamp)
                for name in names}
    finally:
        # These are private scratch copies. Independent builders see the
        # verified originals even if the preceding builder failed.
        for name, path in paths.items():
            if not path.exists() or path.read_bytes() != saved[name]:
                path.write_bytes(saved[name])


def historical_layout(group, folder):
    """Reproduce two historical display conventions without changing any values.

    The early ledger had no fourth column until the first sealed-final event.
    The two archived gate reports used a relative link one level too shallow.
    Full output bytes still have to match, including every result and chart.
    """
    if group in {"hc3/a-extract", "hc3/b-code"}:
        path = folder / "ledger.md"
        raw = path.read_bytes()
        current = b"| Event | Package SHA-256 | Recorded UTC | Result or failure |\n|---|---|---|---|\n"
        if raw.count(current) != 1 or not raw.endswith(current):
            raise ValueError("Expected exactly one empty final-event table")
        path.write_bytes(raw.removesuffix(current) + b"| Event | Package SHA-256 | Recorded UTC |\n|---|---|---|\n")
    if group in {"hc4/r1-90f/b-code", "hc4/r1-90f/banking77"}:
        path = folder / "gates.md"
        raw = path.read_bytes()
        current = b"[render_hillclimb](../../../../../harness/fsi_ft/hillclimb_reports.py)"
        if raw.count(current) != 1:
            raise ValueError("Expected one historical renderer reference")
        path.write_bytes(raw.replace(current, current.replace(b"../", b"", 1)))


def rebuild_ledger(root, group):
    from fsi_ft.hillclimb_reports import render_hillclimb
    from fsi_ft.ledger import ExperimentLedger

    def build(path):
        ledger = ExperimentLedger(path)
        events = ledger.read()
        if not ledger.attempts():
            raise ValueError("Empty attempt ledger")
        if group.startswith("hc5/"):
            from labs.lab03_agents import gates_report, charts
            lab = path.name
            gates_report.write(lab)
            charts.render(lab)
        elif group == "hc6/ledger":
            from labs.mai03.charts import render
            render(path)
        else:
            render_hillclimb(ledger.attempts(), path, events=events)
        ledger.rebuild_markdown()
        historical_layout(group, path)

    names = (*CHARTS, "ledger.md")
    if group.startswith("hc5/"):
        names += ("gates.json", "serving.md")
    return generated(root, f"evidence/v2/{group}", names, build, inputs=("ledger.jsonl",))


def historical_source(raw, row, expected):
    """Apply a small source delta only between two known MC-3 source identities."""
    if digest(raw) != row["current_sha256"] or row["original_sha256"] != expected:
        raise ValueError("Historical source identity mismatch")
    lines = raw.decode("utf-8").splitlines(keepends=True)
    end = len(lines)
    for edit in reversed(row["slices"]):
        if not 0 <= edit["start"] <= edit["end"] <= end:
            raise ValueError("Overlapping historical source edits")
        lines[edit["start"]:edit["end"]] = edit["lines"]
        end = edit["start"]
    result = "".join(lines).encode()
    if digest(result) != expected:
        raise ValueError("Reconstructed source differs from the recorded input")
    return result


@contextmanager
def recorded_sources(root, *, historical):
    """Restore the exact files hashed by the selected builder in temporary scratch."""
    check_scratch(root)
    pinned = dict(WINDOWS_SOURCES)
    if historical:
        delta = delivery.parse((root / "scripts/replay_sources/mc03.json").read_bytes())
        if (delta["source_revision"] != "b337d05579573deb3afca25d486194391f1c59ec"
                or set(delta["sources"]) != set(HISTORICAL_MC)):
            raise ValueError("Unexpected historical MC-3 inventory")
        pinned.update(HISTORICAL_MC)
    reset = {}
    try:
        for name, expected in pinned.items():
            path = root / name
            delivery.cc.no_links(path, root)
            raw = path.read_bytes()
            if historical and name in HISTORICAL_MC:
                new = historical_source(raw, delta["sources"][name], expected)
            else:
                new = raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            if digest(new) != expected:
                raise ValueError(f"Cannot reproduce recorded working bytes of {name}")
            reset[path] = raw
            path.write_bytes(new)
            if path.read_bytes() != new:
                raise ValueError(f"Could not materialize {name}")
        yield
    finally:
        for path, raw in reset.items():
            path.write_bytes(raw)


def rebuild_economics(root, *, historical):
    # A new interpreter prevents module caching across the two builder revisions.
    def build(folder):
        env = dict(os.environ, PYTHONPATH=os.pathsep.join(
            [str(root / "harness"), str(root), os.environ.get("PYTHONPATH", "")]))
        subprocess.run([sys.executable, "-B", "-m", "labs.mc03.build_evidence", "--out", folder],
                       cwd=root, env=env, check=True)

    with recorded_sources(root, historical=historical):
        return generated(root, MC if historical else MC + "/offline-r2", ECONOMICS, build)


def rebuild_measured(root):
    from labs.mc03 import report_live
    with recorded_sources(root, historical=False):
        return generated(root, MC + "/measured", ("README.md", "report.json", "latency-throughput.png"),
                         lambda path: report_live.build(root / MC / "live", path))


def rebuild_scorecard(root, run):
    from labs.lab04.r2 import score_r2

    def build(_):
        score_r2.stamp = lambda: FIXED_TIME
        score_r2.report(SimpleNamespace(run=run, tuned="tuned-" + run, frontier="frontier"))

    return generated(root, f"evidence/lab04/t79/{run}", ("scorecard.json",), build, timestamp=True)


def replay_answers(root, run):
    from labs.lab04.r2 import replay_bundle as bundle

    base = "evidence/lab04/t79"
    proof = delivery.parse((root / base / "replay/manifest.json").read_bytes())
    expected = proof["runs"][run]
    directory = root / base / "replay" / run
    for name, sha in [(expected["rows_file"], expected["rows_sha256"]),
                      *((n, r["sha256"]) for n, r in expected["outputs"].items())]:
        if digest((directory / delivery.cc.safe_relative(name)).read_bytes()) != sha:
            raise ValueError(f"Unexpected replay input in {run}")
    # Call only the existing offline child process. The bundle's main()
    # also prepares inputs from the service and is never used here.
    todo = bundle.reports(run)
    expected_names = {"regrade.json"}
    if run in {"probe2", "probe3", "probe4"}:
        expected_names.add("missed-defects.json")
    if {r["report"] for r in todo} != expected_names:
        raise ValueError(f"Incomplete offline replay inventory in {run}")
    for name in expected_names:
        if (bundle.LOCAL / run / name).exists():
            raise FileExistsError("Pre-existing replay output")
    rows = bundle.replay(run, todo)
    if (len(rows) != len(todo) or any(r["exit_code"] or not r["committed_unchanged"]
            or not r.get("equal_except_at") or r.get("mismatches") for r in rows)):
        raise ValueError(f"An offline {run} replay failed or changed values")
    return {f"{base}/{run}/{name}": compare((root / base / run / name).read_bytes(),
                                            (bundle.LOCAL / run / name).read_bytes(), timestamp=True)
            for name in sorted(expected_names)}


def main_checks(root):
    from labs.mc03 import historical_comparison
    for run in MAI_RUNS:
        yield "saved answers " + run, lambda run=run: replay_answers(root, run)
    for run in ("main1", "main2"):
        yield "scorecard " + run, lambda run=run: rebuild_scorecard(root, run)
    for group in LEDGERS:
        yield group, lambda group=group: rebuild_ledger(root, group)
    yield "economics", lambda: rebuild_economics(root, historical=True)
    yield "economics revision 2", lambda: rebuild_economics(root, historical=False)
    yield "historical comparison", lambda: generated(
        root, MC + "/historical", ("README.md", "comparison.json", "pareto.png", "rows.jsonl", "sources.json"),
        historical_comparison.build)
    yield "measured serving", lambda: rebuild_measured(root)


def desk_checks(root):
    from labs.rle01 import mc2_sensitivity
    yield "serving sensitivity", lambda: generated(
        root, DESK, ("sensitivity.json",), lambda path: mc2_sensitivity.main(["--out", str(path)]),
        inputs=("episodes.jsonl", "paired-eval.json"))


def run(root, output, kernel):
    root, output = root.resolve(), output.resolve()
    check_scratch(root)
    if output.is_relative_to(root) or output.exists() or os.environ.get("FSI_CUSTOMER_OFFLINE") != "1":
        raise ValueError("Use an offline worker and a new external receipt path")
    sys.path[:0] = [str(root), str(root / "harness"), str(root / "data/generators")]
    os.chdir(root)
    import fsi_ft
    if not Path(fsi_ft.__file__).resolve().is_relative_to(root / "harness"):
        raise RuntimeError("The report worker imported a different harness")
    receipt = {"status": "running", "kernel": kernel, "checks": {}}
    output.parent.mkdir(parents=True, exist_ok=True)
    for name, fn in (desk_checks if kernel == "programmed" else main_checks)(root):
        try:
            rows = fn()
            passed = bool(rows) and all(row["match"] != "different" for row in rows.values())
            entry = {"status": "passed" if passed else "failed", "files": rows}
        except (Exception, SystemExit) as exc:
            entry = {"status": "failed", "error": type(exc).__name__}
            print(f"{name} failed. {exc}", file=sys.stderr, flush=True)
        receipt["checks"][name] = entry
        output.write_bytes(delivery.encoded(receipt))
    failed = (set(receipt["checks"]) != expected_checks(kernel)
              or any(value["status"] != "passed" for value in receipt["checks"].values()))
    receipt["status"] = "failed" if failed else "passed"
    output.write_bytes(delivery.encoded(receipt))
    return int(failed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--kernel", choices=("main", "programmed"), required=True)
    args = parser.parse_args()
    raise SystemExit(run(args.workspace, args.output, args.kernel))
