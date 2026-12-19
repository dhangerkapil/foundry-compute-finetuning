"""Rebuild the historical hill-climb reports from the workshop root, offline.

The renderer is hash-bound by earlier runs. Give it its original filenames in
temporary storage and keep its payload hashes in the new ledgers and reports.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import json
from pathlib import Path
import tempfile

from fsi_ft import hillclimb_reports as history
from labs.round2.scoped_report import PACKS, bundle_inputs
from scripts import customer_delivery as delivery


BUNDLE = "evidence/round2/o20-report-bundle.json"


def validation_bytes(root, logical, expected, runs):
    """Check both representations before passing any validation data to the renderer."""
    path = root / delivery.cc.safe_relative(logical)
    delivery.cc.no_links(path, root)
    if logical in runs:
        raw = delivery.checked_run(root, logical, runs[logical])
    else:
        if (root / (logical + ".gz")).exists():
            raise ValueError(f"Unregistered compressed input {logical}")
        raw = path.read_bytes()
    if delivery.cc.sha256(raw) != expected:
        raise ValueError(f"Validation payload differs from the frozen selection at {logical}")
    return raw


@contextmanager
def round2_inputs(root):
    """Materialize just the selected inputs. The importer rechecks their bindings."""
    root = Path(root).resolve()
    manifest = root / delivery.RUNS
    delivery.cc.no_links(manifest, root)
    runs = {}
    if manifest.is_file():
        record = delivery.parse(manifest.read_bytes())
        if record["version"] != 1 or not isinstance(record["runs"], dict):
            raise ValueError("Unexpected delivery run manifest")
        runs = record["runs"]
    delivery.cc.no_links(root / BUNDLE, root)
    selection, selected, _, components = bundle_inputs(delivery.parse((root / BUNDLE).read_bytes()), root)
    names = {BUNDLE, selected.relative_to(root).as_posix()}
    if "metric_clarification" in selection:
        names.add(selection["metric_clarification"]["path"])
    for component in components:
        names.update(component[k].relative_to(root).as_posix()
                     for k in ("plan_path", "report_path", "selection_path"))
    compressed = {}
    with tempfile.TemporaryDirectory(prefix="workshop-history-") as tmp:
        view = Path(tmp)
        for pack, (_, earlier) in PACKS.items():
            names.update((f"{earlier}/manifest.json", f"{earlier}/scorecard.md",
                          f"data/packs/{pack}/manifest.json", f"data/packs/{pack}/round2/manifest.json"))
            for run in selection["reports"][pack]["runs"]:
                names.add(f"evidence/round2/training/{pack}-e{run['epochs']}-lr03/status.json")
                name = run["validation_path"]
                if not name.startswith(f"evidence/round2/{pack}/validation/") or not name.endswith(".json"):
                    raise ValueError("Unexpected validation input")
                expected = run["validation_file_sha256"]
                raw = validation_bytes(root, name, expected, runs)
                path = view / name
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as stream:
                    stream.write(raw)
                if delivery.cc.sha256(path.read_bytes()) != expected:
                    raise ValueError("Materialized validation input changed")
                if name in runs:
                    compressed[name] = runs[name]
        for name in sorted(names):
            if not name.startswith(("data/packs/", "evidence/")) or delivery.cc.exclusion_reason(name):
                raise ValueError("Unexpected historical metadata path")
            path = root / delivery.cc.safe_relative(name)
            delivery.cc.no_links(path, root)
            (view / name).parent.mkdir(parents=True, exist_ok=True)
            with (view / name).open("xb") as stream:
                stream.write(path.read_bytes())
        yield view, compressed


def import_round2(root, pack):
    with round2_inputs(root) as (view, _):
        return history.import_round2(view, pack)


def rebuild(root, output):
    root = Path(root).resolve()
    output = Path(output).absolute()
    delivery.cc.no_links(output, root)
    output = output.resolve()
    if root != Path(history.__file__).resolve().parents[2]:
        raise ValueError("Install the harness from this workshop before rebuilding")
    if not output.is_relative_to(root / "outputs") or output == root / "outputs":
        raise ValueError("Choose a new report folder under outputs")
    with round2_inputs(root) as (view, compressed):
        output.mkdir(parents=True, exist_ok=False)
        reports = history.build_round2_evidence(view, output)
    for pack, checksums in reports.items():
        gates = output / pack / "gates.md"
        name = gates.relative_to(root).as_posix()
        rendered = {name: gates.read_bytes()}
        if delivery.fix_links(rendered, compressed):
            # The label and digest still identify the logical source. The
            # hyperlink now opens the gzip file available in this workshop.
            rendered[name] += b"\nFor a gzip link, the SHA-256 covers the decoded JSON.\n"
            gates.write_bytes(rendered[name])
            checksums["gates.md"] = delivery.cc.sha256(rendered[name])
    return reports


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(rebuild(Path.cwd(), args.output), indent=2))


if __name__ == "__main__":
    main()
