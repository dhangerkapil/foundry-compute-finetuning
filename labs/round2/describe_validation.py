"""Offline F406 descriptive amendment for a completed validation capture.

Original contracts, modules, results, budgets and capture files stay unchanged.
The default command audits and prints corrected counts. --publish writes a new
immutable report beside exact original-result and source snapshots. It cannot
select a candidate, calibrate a gate, send a request or resume incomplete work.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re

from fsi_ft.evaluate import canonical_hash, summarize_telemetry
from labs.round2 import evaluate, infer

ROOT = Path(__file__).resolve().parents[2]
OLD_MODULES = {"infer": "infer-before-pacing-fix.py", "evaluate": "evaluate-before-empty-metric-fix.py"}
EMPTY_FIELDS = {"empty_n", "empty_rate", "empty_rate_ci95", "sample_empty_n", "request_error_n"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(content):
    return hashlib.sha256(content).hexdigest()


def inspect(pack, key, *, root=ROOT, records=None):
    require(pack in evaluate.PACKS and re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,79}", key), "Invalid pack or run key")
    original_path = root / "evidence/round2" / pack / "validation" / (key + ".json")
    raw = original_path.read_bytes()  # A missing result is incomplete, never a prompt to dispatch.
    original = json.loads(raw)
    require(original.get("complete") is True, "Wait for the original complete validation result")
    contract = original["contract"]
    require(contract["pack"] == pack and contract["key"] == key and contract["split"] == "val"
            and contract["variant"] == "round2" and contract["n"] == 200 and contract["limit"] is None
            and contract["samples_per_item"] in (1, 2) and contract["sdk_max_retries"] == 0,
            "Only a full first-attempt round2 validation capture can be described")
    require(original["contract_sha256"] == canonical_hash(contract)
            and original["rows_sha256"] == canonical_hash(original["rows"]), "Original result hashes changed")
    directory = root / "outputs/round2" / pack / "validation" / key
    require(infer.read(directory / "contract.json") == contract, "Original live contract differs from completed result")
    originals = {"result": (original_path, raw), "contract": (directory / "contract.json", (directory / "contract.json").read_bytes()),
                 "budget": (directory / "budget.json", (directory / "budget.json").read_bytes())}
    for kind, filename in OLD_MODULES.items():
        path = root / "evidence/round2/reconciliation" / filename
        require(infer.source_hash(path) == contract["implementation_sha256"][kind], "Original source snapshot does not match capture")
        originals[kind] = (path, path.read_bytes())
    records = records if records is not None else evaluate.load_records(pack, "val", "round2", root=root)
    require(len(records) == 200 and canonical_hash(records) == contract["records_sha256"]
            and all(r["source_sha256"] == contract["source_sha256"] for r in records), "Frozen validation data changed")
    old_rows = {r["id"]: r for r in original["rows"]}
    require(len(original["rows"]) == len(old_rows) == 200 and set(old_rows) == {r["id"] for r in records},
            "Original result must include every validation identity exactly once")
    kind = pack.split("-", 1)[1]
    rows, files = [], {}
    for record in records:
        samples = []
        for index in range(contract["samples_per_item"]):
            request = infer.request_contract(record, contract["identity"], contract["options"], index)
            request_sha = canonical_hash(request)
            path = directory / "responses" / (request_sha + ".json")
            content = path.read_bytes()
            envelope = json.loads(content)
            response = envelope["response"]
            require(envelope["contract"] == request and envelope["request_sha256"] == request_sha
                    and envelope["response_sha256"] == canonical_hash(response)
                    and response["attempts"] == 1 and response["sdk_max_retries"] == 0,
                    "Cached response differs from its original first-dispatch contract")
            files[path.relative_to(root).as_posix()] = digest(content)
            samples.append({**response, "sample_id": request_sha, "sample_index": index,
                            "request_sha256": request_sha, "captured_at": envelope["captured_at"]})
        row = evaluate.score_samples(record, samples, kind)
        require({k: v for k, v in row.items() if k != "empty"}
                == {k: v for k, v in old_rows[record["id"]].items() if k != "empty"},
                "Descriptive amendment would change a field other than empty")
        rows.append(row)
    require(len(list((directory / "responses").glob("*.json"))) == len(files), "Unexpected cached response file")
    summary = evaluate.summarize(rows, kind)
    samples = [sample for row in rows for sample in row["samples"]]
    summary.update(sample_count=len(samples), sample_error_n=sum(s.get("error") is not None for s in samples),
                   sample_empty_n=sum(s.get("error") is None and not s["output"].strip() for s in samples),
                   telemetry=summarize_telemetry(samples, contract["price"]),
                   telemetry_unit="independent requests; two-sample runs use two requests per item")
    require({k: v for k, v in summary.items() if k not in EMPTY_FIELDS}
            == {k: v for k, v in original["summary"].items() if k not in EMPTY_FIELDS},
            "Amendment would change non-empty metrics, quality, denominator, gate or telemetry")
    for area in ("pending",):
        for path in sorted((directory / area).glob("*.json")):
            files[path.relative_to(root).as_posix()] = digest(path.read_bytes())
    sources = {k: {"path": p.relative_to(root).as_posix(), "sha256": digest(b)} for k, (p, b) in originals.items()}
    result = {"schema_version": 1, "pack": pack, "key": key, "amendment": "F406 empty/request-error reporting",
              "descriptive_only": True, "selection_eligible": False, "network_calls": 0,
              "capture_contract": deepcopy(contract), "capture_contract_sha256": original["contract_sha256"],
              "original_sources": sources, "capture_files_sha256": files,
              "scoring_source_sha256": infer.source_hash(Path(evaluate.__file__)),
              "report_source_sha256": infer.source_hash(Path(__file__)),
              "original_summary": original["summary"], "summary": summary,
              "rows": rows, "rows_sha256": canonical_hash(rows),
              "note": "Blank final content counts as empty only without a request error. Request errors remain invalid in the full first-attempt denominator. No request, sampling, data, quality or acceptance-rule change."}
    return result, originals


def publish(pack, key, *, root=ROOT, records=None):
    result, originals = inspect(pack, key, root=root, records=records)
    # Bind the output location to the untouched completed result and scorer.
    tag = result["original_sources"]["result"]["sha256"][:16] + "-" + result["scoring_source_sha256"][:16]
    output = root / "evidence/round2/metric-amendments" / pack / key / tag
    output.mkdir(parents=True, exist_ok=True)
    def keep(path, content):
        if path.exists():
            require(path.read_bytes() == content, "Refusing to overwrite an immutable descriptive report")
        else:
            with path.open("xb") as handle:
                handle.write(content)
    for kind, (_, content) in originals.items():
        keep(output / ("original-" + kind + (".py.txt" if kind in OLD_MODULES else ".json")), content)
    keep(output / "scoring-source.py.txt", Path(evaluate.__file__).read_bytes())
    keep(output / "report-source.py.txt", Path(__file__).read_bytes())
    keep(output / "report.json", (json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8"))
    before, after = result["original_summary"], result["summary"]
    report = (f"# Validation reporting amendment: {pack}\n\n"
              "This is an offline descriptive correction. The original result and captured responses are unchanged. "
              "It does not choose a model or change a gate.\n\n"
              "| Measure | Original | Corrected |\n|---|---:|---:|\n"
              f"| First attempts | {before['first_attempt_n']} | {after['first_attempt_n']} |\n"
              f"| Empty final answers | {before['empty_n']} | {after['empty_n']} |\n"
              f"| Request errors | separately counted in samples | {after['request_error_n']} |\n"
              f"| Invalid first attempts | {before['invalid_n']} | {after['invalid_n']} |\n\n"
              "A request error is not an empty final answer. Both remain invalid, with all first attempts in the denominator. "
              "No retry, excluded row or reasoning fallback was used.\n\n"
              "Sources: [original result](original-result.json), [corrected report and hashes](report.json), "
              "[original evaluator](original-evaluate.py.txt), [corrected evaluator](scoring-source.py.txt).\n")
    keep(output / "report.md", report.encode("utf-8"))
    for _, (path, content) in originals.items():
        require(path.read_bytes() == content, "Original source changed during publication")
    for relative, expected in result["capture_files_sha256"].items():
        require(digest((root / relative).read_bytes()) == expected, "Capture changed during publication")
    return output, result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pack", choices=sorted(evaluate.PACKS), required=True)
    parser.add_argument("--key", required=True)
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args(argv)
    if args.publish:
        output, result = publish(args.pack, args.key)
    else:
        result, _ = inspect(args.pack, args.key)
        output = None
    print(json.dumps({"summary": result["summary"], "descriptive_only": True, "selection_eligible": False,
                      "network_calls": 0, "output": str(output) if output else None}, indent=2))


if __name__ == "__main__":
    main()
