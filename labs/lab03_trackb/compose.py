"""Compose paired Track B ablations from saved model receipts, without Azure calls.

python -m labs.lab03_trackb.compose --lab 3c --base base --tuned tuned

The extractor and coder see the original document independently. Replaying one
step from each measured run is therefore an exact controlled ablation of those
saved answers, not a newly sampled end-to-end service run. Failed calls remain
failures. Original usage and latency describe serving scenarios, not new spend.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from copy import deepcopy
import gzip
import hashlib
import html
import json
from pathlib import Path
import re

from . import run

ROOT = run.ROOT


def safe_name(name: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}", name):
        raise ValueError("Source run must be a simple directory name")
    return name


def receipt_digest(calls: dict) -> str:
    return hashlib.sha256(json.dumps([v for _, v in sorted(calls.items())],
                                    sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def saved_payload(lab: str, name: str, *, archive_only: bool = False) -> tuple[dict, dict]:
    """Prefer local original receipts; otherwise verify the committed archive."""
    cache = ROOT / "outputs" / run.LABS[lab]["name"] / name
    evidence = ROOT / "evidence" / run.LABS[lab]["name"] / name
    provenance = cache / "provenance.json"
    paths = sorted(cache.glob("*/calls.jsonl"))
    if not archive_only and (provenance.exists() or paths):
        if not provenance.exists():
            raise ValueError("Local source cache has no deployment provenance")
        payload = {"provenance": json.loads(provenance.read_text(encoding="utf-8")),
                   "groups": {p.parent.name: p.read_bytes().decode("utf-8") for p in paths}}
    else:
        archive, index = evidence / "call-receipts.json.gz", evidence / "call-receipts.json"
        if not archive.exists() or not index.exists():
            raise ValueError("Source receipts are unavailable: restore local caches or export the committed receipt archive")
        metadata = json.loads(index.read_text(encoding="utf-8"))
        if (metadata.get("kind") != "track-b-original-call-receipts"
                or metadata.get("lab") != lab or metadata.get("run") != name
                or metadata.get("archive_sha256") != run.wf.sha256(archive)
                or metadata.get("source_manifest_sha256") != run.wf.sha256(evidence / "manifest.json")):
            raise ValueError("Receipt archive or its source manifest differs from the index")
        payload = json.loads(gzip.decompress(archive.read_bytes()).decode("utf-8"))
        actual = {group: hashlib.sha256(raw.encode("utf-8")).hexdigest()
                  for group, raw in payload["groups"].items()}
        if actual != metadata.get("group_sha256"):
            raise ValueError("Archived original call bytes differ from the index")
    hashes = {(cache / group / "calls.jsonl").relative_to(ROOT).as_posix():
              hashlib.sha256(raw.encode("utf-8")).hexdigest() for group, raw in payload["groups"].items()}
    return payload, hashes


def source_receipts(lab: str, name: str, source: dict, cases: list[dict], endpoint: str | None = None,
                    *, archive_only: bool = False) -> tuple[dict, dict]:
    """Bind selected request receipts, including failures, to every scored row."""
    name = safe_name(name)
    evidence = ROOT / "evidence" / run.LABS[lab]["name"] / name
    cache = ROOT / "outputs" / run.LABS[lab]["name"] / name
    manifest = source["manifest"]
    if (manifest.get("oracle") or manifest.get("run") != name
            or manifest.get("lab") != run.LABS[lab]["name"]):
        raise ValueError("Composition requires a real model source with the declared identity")
    if json.loads((evidence / "manifest.json").read_text(encoding="utf-8")) != manifest:
        raise ValueError("Source standalone manifest differs from its summary")
    payload, hashes = saved_payload(lab, name, archive_only=archive_only)
    if payload["provenance"] != manifest["model_provenance"]:
        raise ValueError("Source cache deployment provenance differs from its evidence")
    grouped = defaultdict(list)
    for case in cases:
        grouped[case["subtask"], case["coding"]].append(case)
    if set(payload["groups"]) != {f"{subtask}-{coding}" for subtask, coding in grouped}:
        raise ValueError("Source receipt groups differ from the frozen case groups")
    calls = {}
    for (subtask, coding), group in grouped.items():
        raw = payload["groups"][f"{subtask}-{coding}"]
        steps = {"extract": run.wf.load_prompt(f"b-extract.{subtask}"),
                 "code": run.wf.load_prompt(f"b-code.{coding}")}
        if subtask == "submission":
            from labs.lab03d_claims import appetite
            steps["appetite"] = appetite.SYSTEM_PROMPT
        wanted = {(c["id"], step): run.wf.request_sha256(
            manifest["model_provenance"][step]["name"],
            [{"role": "system", "content": prompt}, {"role": "user", "content": c["input"]}], endpoint)
            for c in group for step, prompt in steps.items()}
        found = {}
        for receipt in (json.loads(line) for line in raw.splitlines() if line.strip()):
            key = receipt.get("id"), receipt.get("step")
            if (key not in wanted or not re.fullmatch(r"[0-9a-f]{64}", receipt.get("request_sha256", ""))
                    or endpoint is not None and receipt["request_sha256"] != wanted[key]):
                raise ValueError("Source receipt differs from its frozen request")
            if receipt.get("deployment") != manifest["model_provenance"][key[1]]["name"]:
                raise ValueError("Source receipt deployment differs")
            found[key] = receipt  # the last recorded attempt must reproduce the scored output
        if found.keys() != wanted.keys():
            raise ValueError("Source receipts do not cover every required case and step")
        calls.update(found)
    rescored = run.score_rows(cases, calls, lab)
    if {r["id"]: r for r in rescored} != {r["id"]: r for r in source["rows"]}:
        raise ValueError("Source receipts do not reproduce the saved outputs, errors, usage and latency")
    requests = hashlib.sha256("\n".join(sorted(v["request_sha256"] for v in calls.values())).encode()).hexdigest()
    if requests != manifest.get("requests_sha256"):
        raise ValueError("Source request set differs from its manifest")
    return calls, {"run": name, "manifest_sha256": run.wf.sha256(evidence / "manifest.json"),
                   "cases_sha256": manifest["cases_sha256"], "call_cache_sha256": hashes,
                   "selected_calls_sha256": receipt_digest(calls),
                   "call_errors": sum(bool(v.get("error")) for v in calls.values())}


def export_receipts(lab: str, name: str) -> dict:
    """Export only this workflow's validated original receipts for offline delivery."""
    safe_name(name)
    source, _ = run.load_pair(lab, name, name)
    cases = run.load_cases(lab, source["manifest"]["contract"]["splits"])
    calls, binding = source_receipts(lab, name, source, cases)
    payload, _ = saved_payload(lab, name)
    encoded = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    # Cache errors can contain endpoint details; refuse instead of changing original evidence.
    if re.search(rb"(?i)(authorization\s*[:=]|bearer\s+[a-z0-9]|api[-_]key\s*[:=]|"
                 rb"/subscriptions/|/tenants/|\.cognitiveservices\.azure\.com|\.services\.ai\.azure\.com|"
                 rb"\.openai\.azure\.com|\.inference\.ai\.azure\.com)", encoded):
        raise ValueError("Original receipts contain a credential or private-endpoint pattern; do not publish this archive")
    archive = gzip.compress(encoded, mtime=0)
    target = ROOT / "evidence" / run.LABS[lab]["name"] / name
    metadata = {"kind": "track-b-original-call-receipts", "lab": lab, "run": name,
        "archive": "call-receipts.json.gz", "archive_sha256": hashlib.sha256(archive).hexdigest(),
        "source_manifest_sha256": binding["manifest_sha256"], "source_cases_sha256": binding["cases_sha256"],
        "selected_calls_sha256": binding["selected_calls_sha256"], "selected_calls": len(calls),
        "group_sha256": {group: hashlib.sha256(raw.encode("utf-8")).hexdigest()
                         for group, raw in payload["groups"].items()},
        "note": "Original synthetic-workshop response receipts, including failed attempts. No model call or new spend. "
                "The archive enables a fresh checkout to reproduce offline single-step variants without local credentials."}
    (target / "call-receipts.json.gz").write_bytes(archive)
    run.dump(target / "call-receipts.json", metadata)
    return metadata


def restore_receipts(lab: str, name: str) -> dict:
    """Restore validated original receipts without overwriting any conflicting cache."""
    safe_name(name)
    source, _ = run.load_pair(lab, name, name)
    cases = run.load_cases(lab, source["manifest"]["contract"]["splits"])
    # Validate the archive, never an existing or partially restored output cache.
    _, binding = source_receipts(lab, name, source, cases, archive_only=True)
    payload, _ = saved_payload(lab, name, archive_only=True)
    cache = ROOT / "outputs" / run.LABS[lab]["name"] / name
    provenance = cache / "provenance.json"
    wanted = {cache / group / "calls.jsonl": raw.encode("utf-8")
              for group, raw in payload["groups"].items()}
    wanted[provenance] = (json.dumps(payload["provenance"], indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    # Check every destination first. A conflict must not leave even a partial restore.
    missing = []
    for path, content in wanted.items():
        for parent in path.parents:
            if parent == ROOT:
                break
            if parent.exists() and not parent.is_dir():
                raise ValueError("Receipt restore destination has a conflicting parent file")
        if not path.exists():
            missing.append(path)
            continue
        if not path.is_file():
            raise ValueError("Receipt restore destination is not a file")
        identical = (json.loads(path.read_text(encoding="utf-8")) == payload["provenance"]
                     if path == provenance else path.read_bytes() == content)
        if not identical:
            raise ValueError("Receipt restore would replace conflicting existing bytes or provenance")
    for path in missing:
        path.parent.mkdir(parents=True, exist_ok=True)
        # Exclusive creation also refuses a file created after the preflight.
        with path.open("xb") as sink:
            sink.write(wanted[path])
    return {"lab": lab, "run": name, "restored_files": len(missing), "already_identical_files": len(wanted) - len(missing),
            "source_manifest_sha256": binding["manifest_sha256"], "selected_calls_sha256": binding["selected_calls_sha256"],
            "new_api_calls": 0, "new_paid_usd": 0,
            "note": "Original request hashes remain bound to the original build endpoint. Restoring receipts does not make them reusable in another resource."}


def hosting_share(source: dict, step: str) -> float | None:
    """Allocate existing hosting by hourly-step call counts; never book it again."""
    manifest = source["manifest"]
    if not manifest["price_routes"][step].get("hosting_per_hour"):
        return 0.0
    total = manifest.get("hosting_usd")
    if total is None:
        return None
    hourly = {s for s, price in manifest["price_routes"].items() if price.get("hosting_per_hour")}
    denominator = sum(s in hourly for row in source["rows"] for s in row["tokens"])
    if denominator <= 0:
        raise ValueError("Hourly cost allocation requires recorded hourly calls")
    return total * sum(step in row["tokens"] for row in source["rows"]) / denominator


def write_unchanged_or_new(path: Path, content: str):
    encoded = content.encode("utf-8")
    if path.exists():
        if path.read_bytes() != encoded:
            raise ValueError(f"Existing composition cache differs: {path.name}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(encoded)


def compose(lab: str, base: str = "base", tuned: str = "tuned", *, prefix: str | None = None,
            endpoint: str | None = None) -> dict:
    """Validate both sources before any writes, then replay both mixed scenarios."""
    safe_name(base)
    safe_name(tuned)
    prefix = safe_name(prefix or tuned)
    variants = (safe_name(f"{prefix}-extract-only"), safe_name(f"{prefix}-code-only"))
    if base == tuned or {base, tuned} & set(variants):
        raise ValueError("Composition sources must be different from each other and the target variants")
    sources = dict(zip((base, tuned), run.load_pair(lab, base, tuned)))
    if sources[base]["manifest"].get("variant") != "base" or sources[tuned]["manifest"].get("variant") != "tuned":
        raise ValueError("Composition needs an untuned base and a fully tuned source")
    cases = run.load_cases(lab, sources[base]["manifest"]["contract"]["splits"])
    source_calls, receipts = {}, {}
    for name, source in sources.items():
        source_calls[name], receipts[name] = source_receipts(lab, name, source, cases, endpoint)
    outputs = []
    for name, step_sources in ((variants[0], {"extract": tuned, "code": base}),
                               (variants[1], {"extract": base, "code": tuned})):
        if lab == "3d":
            step_sources["appetite"] = base
        calls = {key: deepcopy(call) for source_name, values in source_calls.items()
                 for key, call in values.items() if step_sources[key[1]] == source_name}
        provenance = {step: deepcopy(sources[source]["manifest"]["model_provenance"][step])
                      for step, source in step_sources.items()}
        routes = {step: deepcopy(sources[source]["manifest"]["price_routes"][step])
                  for step, source in step_sources.items()}
        allocated = {step: hosting_share(sources[source], step) for step, source in step_sources.items()}
        hosting = None if any(value is None for value in allocated.values()) else sum(allocated.values())
        rows = run.score_rows(cases, calls, lab)
        summary = run.summarize(rows, lab, routes, hosting)
        composition = {"kind": "offline composition of measured independent steps", "sources": receipts,
            "step_sources": step_sources, "calls_sha256": receipt_digest(calls),
            "new_api_calls": 0, "new_paid_usd": 0,
            "failed_calls_preserved": sum(bool(v.get("error")) for v in calls.values()),
            "hosting_allocation_usd": allocated,
            "cost_note": "Original token usage and latency are replayed serving scenarios, not additional spend. "
                         "Hosting is each source's recorded allocation split by its hourly-step call counts; "
                         "this is an allocation assumption, not measured step GPU occupancy.",
            "request_binding": "Recorded per-call hashes match the request-set digest in the source manifest. "
                               "The source contract binds unchanged prompts and cases; source receipts reproduce all scored rows. "
                               "No endpoint configuration or credentials are required for this offline replay.",
            "method": "Extractor and coder each read the original document. No step consumes the other's output. "
                      "Run the unchanged deterministic rules on the selected answers; failures are not retried."}
        manifest = deepcopy(sources[tuned]["manifest"])
        manifest.update(run=name, date=sources[tuned]["manifest"]["date"], status="measured, composed from saved calls",
            variant="comparator_or_mixed", cache_only_rescore=True, model_provenance=provenance,
            price_routes=routes, hosting_usd=hosting, step_hosting_usd=allocated, composition=composition,
            hosting_allocation={"method": "Selected source allocation per hourly-step call count",
                                "step_sources": step_sources, "step_hosting_usd": allocated,
                                "status": "Replayed serving scenario, not new paid hosting"},
            deployments={s: sorted({v["deployment"] for (_, step), v in calls.items() if step == s})
                         for s in ("extract", "code", "appetite")},
            requests_sha256=hashlib.sha256("\n".join(sorted(v["request_sha256"] for v in calls.values())).encode()).hexdigest(),
            model_note=f"Controlled saved-answer ablation: extractor from `{step_sources['extract']}`, "
                       f"coder from `{step_sources['code']}`. No new model calls. Failed calls remain failures; "
                       "tokens, latency and hosting describe a replayed serving scenario.")
        manifest["training"] = run.training_lineage(provenance, routes)
        if lab == "3d":
            selected_appetite = {key: value for key, value in source_calls[base].items() if key[1] == "appetite"}
            source_text = (ROOT / "evidence" / run.LABS[lab]["name"] / base / "manifest.json").read_bytes().decode("utf-8")
            appetite_source = {"run": base, "source_manifest_sha256": hashlib.sha256(source_text.encode()).hexdigest(),
                "source_cases_sha256": sources[base]["manifest"]["cases_sha256"],
                "calls_sha256": run.appetite_digest(selected_appetite), "n": len(selected_appetite),
                "provenance": provenance["appetite"], "source_manifest_text": source_text,
                "calls": list(selected_appetite.values())}
            manifest["appetite_calls_sha256"] = run.appetite_digest(calls)
            manifest["appetite_source"] = {k: v for k, v in appetite_source.items()
                                           if k not in ("calls", "provenance", "source_manifest_text")}
            for part in summary.values():
                part["appetite"]["inference_origin"] = "reused_serving_scenario"
                if "appetite" in part["cost"]["steps"]:
                    part["cost"]["steps"]["appetite"]["usage_note"] = (
                        "Original source tokens and latency reused for a serving-cost scenario; no new paid appetite inference.")
        for part in summary.values():
            for step in part["cost"]["steps"]:
                part["cost"]["steps"][step]["source_run"] = step_sources[step]
                part["cost"]["steps"][step]["new_paid_usd"] = 0
        cache = ROOT / "outputs" / run.LABS[lab]["name"] / name
        out = ROOT / "evidence" / run.LABS[lab]["name"] / name
        grouped = defaultdict(list)
        by_id = {c["id"]: c for c in cases}
        for key, call in sorted(calls.items()):
            case = by_id[key[0]]
            grouped[f"{case['subtask']}-{case['coding']}"].append(call)
        for group, values in grouped.items():
            write_unchanged_or_new(cache / group / "calls.jsonl", "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in values))
        write_unchanged_or_new(cache / "provenance.json", json.dumps(provenance, indent=2, ensure_ascii=False) + "\n")
        if lab == "3d":
            write_unchanged_or_new(cache / "appetite-source.json", json.dumps(appetite_source, indent=2, ensure_ascii=False) + "\n")
            write_unchanged_or_new(out / "appetite-source-manifest.json", appetite_source["source_manifest_text"])
        out.mkdir(parents=True, exist_ok=True)
        (out / "cases.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
        manifest["cases_sha256"] = run.wf.sha256(out / "cases.jsonl")
        run.dump(out / "manifest.json", manifest)
        run.dump(out / "summary.json", {"manifest": manifest, "summary": summary})
        card = run.scorecard(manifest, summary)
        (out / "scorecard.md").write_text(card, encoding="utf-8")
        (out / "scorecard.html").write_text("<!doctype html><meta charset='utf-8'><title>Composed Track B scorecard</title>"
            "<style>body{font:16px system-ui;max-width:1100px;margin:2em}pre{white-space:pre-wrap}</style><pre>"
            + html.escape(card) + "</pre>", encoding="utf-8")
        run.load_pair(lab, base, name)
        outputs.append({"run": name, "cases": len(rows), "cases_sha256": manifest["cases_sha256"],
                        "failed_calls_preserved": composition["failed_calls_preserved"], "new_paid_usd": 0})
    return {"lab": lab, "variants": outputs, "new_api_calls": 0, "new_paid_usd": 0}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lab", choices=run.LABS, required=True)
    parser.add_argument("--base", default="base")
    parser.add_argument("--tuned", default="tuned")
    parser.add_argument("--prefix", help="Output prefix, defaults to the tuned run name")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--export-run", help="Export one validated source receipt archive instead of composing variants")
    mode.add_argument("--restore-run", help="Restore validated original receipts to outputs for the original build endpoint")
    args = parser.parse_args(argv)
    if args.export_run:
        result = export_receipts(args.lab, args.export_run)
    elif args.restore_run:
        result = restore_receipts(args.lab, args.restore_run)
    else:
        result = compose(args.lab, args.base, args.tuned, prefix=args.prefix)
    print(json.dumps(result, indent=2))
    return result


if __name__ == "__main__":
    main()
