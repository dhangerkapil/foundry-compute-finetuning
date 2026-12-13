"""Run a Lab 3 workflow end to end, or compare two runs.

  python -m labs.lab03_common.run score --lab 3a --run base --extract-deployment D1 --code-deployment D1 \
      --extract-price managed-compute --code-price managed-compute --hosting-usd 1.97
  python -m labs.lab03_common.run score --lab 3a --run oracle --oracle        # offline: gold answers, checks the rules
  python -m labs.lab03_common.run compare --lab 3a --before base --after tuned
  python -m labs.lab03_common.run examples --lab 3a --before base --after tuned   # writes examples.md

Model outputs are cached in outputs/<lab>/<run>/calls.jsonl, so a rerun resumes, but only
for the identical request. Evidence goes to evidence/<lab>/<run>/ (summary.json, cases.jsonl,
scorecard.md). Every input file is checked against the frozen pack manifests before scoring,
and compare refuses two runs whose data, prompts or scoring code differ.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import html
import importlib
import json
from pathlib import Path

from labs.lab03_common import workflow as wf

LABS = {
    "3a": {"name": "lab03a", "rules": "labs.lab03a_disputes.rules", "subtask": "dispute",
           "extract": "a-extract.dispute", "code": "a-code.dispute",
           "minutes": {"manual": 12.0, "review": 8.0, "stp_check": 2.0}},
    "3b": {"name": "lab03b", "rules": "labs.lab03b_settlement.rules", "subtask": "settlement",
           "extract": "a-extract.settlement", "code": "a-code.settlement_break",
           "minutes": {"manual": 10.0, "review": 7.0, "stp_check": 2.0}},
}


# Serving routes a step can be priced on. Token routes come from the Lab 0 rate card. The
# planning-only "base" token row is not offered: it says not to apply it to Managed Compute.
TOKEN_ROUTES = ("tuned", "oss120b")
MANAGED_COMPUTE = {
    "route": "managed-compute", "input_per_million": 0.0, "output_per_million": 0.0, "hosting_per_hour": 3.95,
    "source": "evidence/CHECKS.md#portal-checks (E7 portal estimate); billing: https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview", "as_of": "2026-12-10",
    "status": ("Global A100 rate per GPU-hour shown by the E7 portal; UNVERIFIED against the pricing page, which loads "
               "Managed Compute prices dynamically. Lab 0 observed one A100 80 GB (evidence/lab00/managed-base-cost.json)"),
}


def price_routes(names: dict[str, str | None]) -> dict[str, dict] | None:
    """Rate card per step, or None when no price was given for any step."""
    if not any(names.values()):
        return None
    if not all(names.values()):
        raise SystemExit("Give --extract-price and --code-price together, one route for each step.")
    cards = json.loads(wf.PRICES.read_text(encoding="utf-8"))["prices"]
    routes = {}
    for step, name in names.items():
        if name == "managed-compute":
            routes[step] = MANAGED_COMPUTE
        elif name in TOKEN_ROUTES:
            routes[step] = {"route": name, **cards[name]}
        else:
            raise SystemExit(f"Unknown price route {name!r}; use one of {', '.join(TOKEN_ROUTES)} or managed-compute.")
    return routes


def frozen_files(cfg: dict, splits: list[str]) -> dict[str, str]:
    """Hash every data, prompt and schema file a run reads, and check it against the frozen pack manifests."""
    files = {}
    for pack, names in (("a-extract", [f"{s}.jsonl" for s in splits] + [f"{s}.meta.jsonl" for s in splits] +
                         [f"../../prompts/{cfg['extract']}.system.txt", f"../../schemas/{cfg['extract']}.schema.json"]),
                        ("a-code", [f"../../prompts/{cfg['code']}.system.txt", f"../../schemas/{cfg['code']}.schema.json"])):
        frozen = json.loads((wf.PACKS / pack / "manifest.json").read_text(encoding="utf-8"))["sha256"]
        for name in names:
            actual = wf.sha256(wf.PACKS / pack / name)
            if frozen.get(name) != actual:
                raise SystemExit(f"{pack}/{name} does not match its frozen manifest hash; refusing to score.")
            files[name[len("../../"):] if name.startswith("../../") else f"{pack}/{name}"] = actual
    return files


def source_sha256(path: Path) -> str:
    """Hash of a source file read as text, so CRLF and LF checkouts give one hash (as in labs/lab03_trackb)."""
    return hashlib.sha256(path.read_text(encoding="utf-8").encode()).hexdigest()


def scoring_code(cfg: dict) -> dict[str, str]:
    """Hashes of the code and taxonomy that turn model answers into scores."""
    paths = [Path(cfg["rules_module"].__file__), Path(wf.__file__), Path(cfg["rules_module"].TAXONOMY_FILE)]
    if cfg["subtask"] == "dispute":
        paths.append(wf.ROOT / "data/generators/fsi_data/packs/a_extract.py")  # CODE_ISSUE comes from here
    return {p.resolve().relative_to(wf.ROOT).as_posix(): source_sha256(p) for p in paths}


def lab_config(lab: str) -> dict:
    cfg = dict(LABS[lab])
    cfg["rules_module"] = importlib.import_module(cfg["rules"])
    cfg["extract_prompt"] = wf.load_prompt(cfg["extract"])
    cfg["code_prompt"] = wf.load_prompt(cfg["code"])
    cfg["extract_schema"] = wf.load_schema(cfg["extract"])
    cfg["code_labels"] = set(wf.load_schema(cfg["code"])["properties"]["code"]["enum"]) - {"UNKNOWN"}
    return cfg


def oracle_chat(cases: list[dict]):
    """Offline stand-in that answers with the gold record and code. It tests the rules, not a model."""
    by_input = {c["input"]: c for c in cases}

    def chat(deployment, messages):
        case = by_input[messages[1]["content"]]
        answer = case["fields"] if deployment == "oracle-extract" else {"code": case["gold_code"]}
        return {"output": json.dumps(answer), "latency_seconds": 0.0, "prompt_tokens": 0, "completion_tokens": 0}
    return chat


def score(args) -> dict:
    cfg = lab_config(args.lab)
    files = frozen_files(cfg, args.splits)
    routes = price_routes({"extract": args.extract_price, "code": args.code_price})
    cases = [c for split in args.splits for c in wf.load_cases(cfg["subtask"], split)]
    out_dir = wf.ROOT / "outputs" / cfg["name"] / args.run
    ev_dir = wf.ROOT / "evidence" / cfg["name"] / args.run
    settings, chat_fn = None, None
    if args.oracle:
        args.extract_deployment, args.code_deployment = "oracle-extract", "oracle-code"
        chat_fn = oracle_chat(cases)
    else:
        from labs.lab00.run_cloud import enabled
        from fsi_ft.config import Settings
        enabled()
        settings = Settings.load(wf.ROOT / ".env")
    steps = {"extract": {"deployment": args.extract_deployment, "prompt": cfg["extract_prompt"]},
             "code": {"deployment": args.code_deployment, "prompt": cfg["code_prompt"]}}
    calls = wf.call_steps(settings, cases, steps, cache=out_dir / "calls.jsonl",
                          concurrency=args.concurrency, chat_fn=chat_fn)
    result = wf.score_cases(cases, calls, cfg["rules_module"], extract_schema=cfg["extract_schema"],
                            code_labels=cfg["code_labels"], minutes=cfg["minutes"])
    if routes:
        wf.add_costs(result["summary"], result["rows"], routes, args.hosting_usd)
    # Provenance from the calls actually used, not from the command line.
    used = [calls[(c["id"], step)] for c in cases for step in steps if (c["id"], step) in calls]
    actual = {step: sorted({r["deployment"] for r in used if r["step"] == step}) for step in steps}
    request_digest = "\n".join(sorted(r.get("request_sha256") or "" for r in used))
    manifest = {
        "lab": cfg["name"], "run": args.run, "status": args.status, "date": dt.date.today().isoformat(),
        "extract_deployment": ", ".join(actual["extract"]), "code_deployment": ", ".join(actual["code"]),
        "requests_sha256": hashlib.sha256(request_digest.encode("utf-8")).hexdigest(),
        "model_note": args.model_note, "splits": args.splits,
        "price_routes": {k: v["route"] for k, v in routes.items()} if routes else None, "hosting_usd": args.hosting_usd,
        "case_source": f"data/packs/a-extract ({cfg['subtask']} items)",
        "hashes": {k: v for k, v in files.items() if not k.startswith(("prompts/", "schemas/"))},
        "prompts": {k: v for k, v in files.items() if k.startswith(("prompts/", "schemas/"))},
        "scoring_code": scoring_code(cfg),
        "chat_options": wf.OPTIONS, "minutes_assumptions": cfg["minutes"], "assumptions": wf.ASSUMPTIONS,
        "guardrails": "No money movement, no trade or instruction change; tickets propose work for a person.",
    }
    ev_dir.mkdir(parents=True, exist_ok=True)
    with (ev_dir / "cases.jsonl").open("w", encoding="utf-8") as sink:
        for row in result["rows"]:
            sink.write(json.dumps({k: v for k, v in row.items() if k not in ("gold_ticket",)}) + "\n")
    manifest["cases_sha256"] = wf.sha256(ev_dir / "cases.jsonl")
    (ev_dir / "summary.json").write_text(json.dumps({"manifest": manifest, "summary": result["summary"]},
                                                    indent=2) + "\n", encoding="utf-8")
    (ev_dir / "scorecard.md").write_text(scorecard(manifest, result["summary"]), encoding="utf-8")
    print(json.dumps({s: {k: v for k, v in p.items() if k not in ("extract_field_accuracy", "cost")}
                      for s, p in result["summary"].items()}, indent=1))
    return result


def _pct(value) -> str:
    return "n/a" if value is None else f"{100 * value:.1f}%"


def _usd(part: dict, key: str) -> str:
    cost = part.get("cost")
    if not cost:
        return "n/a (no price route given)"
    return "unavailable (no measured hosting cost)" if cost[key] is None else f"{cost[key]:.2f}"


def scorecard(manifest: dict, summary: dict) -> str:
    lines = [f"# {manifest['lab']} run `{manifest['run']}` ({manifest['status']})", "",
             f"Date: {manifest['date']}. Extract deployment: `{manifest['extract_deployment']}`. "
             f"Code deployment: `{manifest['code_deployment']}`. "
             f"Price routes: {json.dumps(manifest.get('price_routes'))}.", ""]
    if manifest.get("model_note"):
        lines += [f"> {manifest['model_note']}", ""]
    lines += ["Synthetic test results are smoke tests. Read them beside the realistic split.", "",
              "| Measure | " + " | ".join(summary) + " |", "|---|" + "---|" * len(summary)]
    rows = [("Cases", lambda p: str(p["n"])),
            ("Extract: JSON valid", lambda p: _pct(p["extract_json_valid"])),
            ("Extract: all fields exact", lambda p: _pct(p["extract_all_fields_exact"])),
            ("Extract: critical fields exact", lambda p: _pct(p["extract_critical_fields_exact"])),
            ("Code: accuracy", lambda p: _pct(p["code_accuracy"])),
            ("Code: invalid label", lambda p: _pct(p["code_invalid_rate"])),
            ("Ticket correct (end to end)", lambda p: _pct(p["ticket_correct"])),
            ("Gate rate (would go straight through)", lambda p: _pct(p["gate_rate"])),
            ("Gate precision", lambda p: _pct(p["gate_precision"])),
            (f"Straight-through rate at {int(100 * manifest['assumptions']['target_precision'])}% precision",
             lambda p: _pct(p["stp_rate_at_target"]) if p["gate_judged"] else
             f"not judged (under {p['min_gate_cases']} straight-through cases; all go to review)"),
            ("Escalation-flag recall", lambda p: _pct(p["flag_recall"]) + f" ({p['gold_flags']} gold flags)"),
            ("Wrong tickets a reviewer must correct", lambda p: str(p["review_corrections"])),
            ("Review minutes per case (from assumed minutes)", lambda p: f"{p['review_minutes_per_case']:.1f}"),
            ("Manual-only minutes per case", lambda p: f"{p['manual_minutes_total'] / p['n']:.1f}"),
            ("Model cost per 1,000 cases (USD, tokens and hosting)",
             lambda p: _usd(p, "model_usd_per_1000_cases")),
            ("Cost per accepted case (USD, model + review; assumes review fixes every reviewed case)",
             lambda p: _usd(p, "per_accepted_case_usd")),
            ("Manual-only cost per case (USD)",
             lambda p: f"{p['cost']['manual_only_per_case_usd']:.2f}" if p.get("cost") else "n/a"),
            ("Latency p50 / p95 per call (s)",
             lambda p: "n/a" if p["latency_p50_seconds"] is None else f"{p['latency_p50_seconds']:.1f} / {p['latency_p95_seconds']:.1f}"),
            ("Call errors", lambda p: str(p["call_errors"]))]
    for name, fn in rows:
        lines.append(f"| {name} | " + " | ".join(fn(p) for p in summary.values()) + " |")
    lines += ["", "Field accuracy (exact match):", "", "| Field | " + " | ".join(summary) + " |",
              "|---|" + "---|" * len(summary)]
    fields = next(iter(summary.values()))["extract_field_accuracy"]
    for f in fields:
        lines.append(f"| {f} | " + " | ".join(_pct(p["extract_field_accuracy"][f]) for p in summary.values()) + " |")
    lines += ["", "Assumptions: review minutes " + json.dumps(manifest["minutes_assumptions"]) +
              f"; labour USD {manifest['assumptions']['labour_usd_per_minute']:.2f} per minute. "
              "These are planning inputs, not measurements.", ""]
    return "\n".join(lines)


def load_pair(lab: str, before: str, after: str) -> tuple[dict, dict]:
    """Two scored runs of one lab, each checked against its own hash and both against one frozen contract."""
    base = wf.ROOT / "evidence" / LABS[lab]["name"]

    def load(run):
        saved = json.loads((base / run / "summary.json").read_text(encoding="utf-8"))
        manifest = saved["manifest"]
        if manifest.get("cases_sha256") != wf.sha256(base / run / "cases.jsonl"):
            raise SystemExit(f"{run}: cases.jsonl does not match the hash in its summary.json")
        return {"manifest": manifest, "summary": saved["summary"], "rows": wf.read_jsonl(base / run / "cases.jsonl")}
    pair = load(before), load(after)
    try:
        wf.check_comparable(pair[0]["manifest"], pair[1]["manifest"])
    except ValueError as exc:
        raise SystemExit(str(exc)) from None
    return pair


def compare(args) -> dict:
    cfg = LABS[args.lab]
    base = wf.ROOT / "evidence" / cfg["name"]
    before, after = load_pair(args.lab, args.before, args.after)
    out = {s: wf.compare_runs(before, after, split=s) for s in args.splits}
    out["runs"] = {k: {key: v["manifest"][key] for key in ("run", "extract_deployment", "code_deployment")}
                   for k, v in (("before", before), ("after", after))}
    path = base / f"compare-{args.before}-vs-{args.after}.json"
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))
    return out


def _cell(value) -> str:
    return html.escape(str(value)).replace("|", "\\|").replace("\n", " ")


def check_sources(manifest: dict) -> None:
    """Refuse unless the data, prompt and schema files on disk are the ones this run was scored on."""
    recorded = [(wf.PACKS / k, k, v) for k, v in manifest["hashes"].items()] + \
               [(wf.ROOT / "data" / k, k, v) for k, v in manifest["prompts"].items()]
    for path, key, expected in recorded:
        if not path.exists() or wf.sha256(path) != expected:
            raise SystemExit(f"{manifest['run']}: {key} differs from the file it was scored on; rescore before "
                             "writing examples.")


def bound_cases(cfg: dict, run: dict) -> dict[str, dict]:
    """The cases behind a scored run, each checked against the snapshot hash in its scored row."""
    check_sources(run["manifest"])
    cases = {c["id"]: c for s in run["manifest"]["splits"] for c in wf.load_cases(cfg["subtask"], s)}
    for row in run["rows"]:
        if "case_sha256" not in row or "extracted" not in row:
            raise SystemExit(f"{run['manifest']['run']}: cases.jsonl has no case and answer snapshots; rescore it "
                             "from its cache (no model calls) before writing examples.")
        if row["id"] not in cases or wf.case_sha256(cases[row["id"]]) != row["case_sha256"]:
            raise SystemExit(f"{run['manifest']['run']}: case {row['id']} differs from the case it was scored on.")
    return cases


def handling(row: dict, part: dict) -> str:
    """How the case was actually handled: the per-case gate and the split's precision gate together."""
    if row["stp"] and part["gate_meets_target"]:
        return "straight through"
    causes = list(row["reasons"])
    if row["pred_flags"]:
        causes.append("flags " + ", ".join(row["pred_flags"]))
    if row["stp"]:
        causes.append(f"gate missed {100 * part['target_precision']:.0f}% precision on this split, so every case "
                      "is reviewed" if part["gate_judged"] else
                      f"under {part['min_gate_cases']} straight-through cases, so every case is reviewed")
    return "review: " + "; ".join(causes)


def examples(args) -> dict:
    """Write examples.md: end-to-end wins, then regressions and unchanged wrong tickets, chosen by rule.

    Everything shown is bound to the scored runs: inputs and gold must match the scored case hashes,
    and model answers come from the snapshots in each run's hash-checked cases.jsonl, never a cache.
    """
    cfg = LABS[args.lab]
    before, after = load_pair(args.lab, args.before, args.after)
    cases = bound_cases(cfg, before)
    bound_cases(cfg, after)
    a, b = ({r["id"]: r for r in run["rows"]} for run in (before, after))
    if set(a) != set(b):
        raise SystemExit("Runs must cover the same cases")
    ids = sorted(a, key=lambda i: (a[i]["split"] != "realistic", i))  # realistic cases first
    groups = [("Wins: wrong ticket before, correct after", 5,
               [i for i in ids if not a[i]["ticket_correct"] and b[i]["ticket_correct"]]),
              ("Regressed or unchanged: correct before and wrong after, then wrong in both", 2,
               [i for i in ids if a[i]["ticket_correct"] and not b[i]["ticket_correct"]] +
               [i for i in ids if not a[i]["ticket_correct"] and not b[i]["ticket_correct"]])]

    def fields(missed, record):
        return "; ".join(f"{f}={record.get(f)}" if record else f for f in missed) or "none"

    lines = [f"# Lab {args.lab.upper()} paired examples: `{args.before}` against `{args.after}`", "",
             "Examples are chosen by rule from the paired runs, realistic cases first. They illustrate the "
             "measured results; they are not a separate metric.", ""]
    for tag, run in (("Before", before), ("After", after)):
        m = run["manifest"]
        lines.append(f"- {tag}: run `{m['run']}` ({m['status']}), extract `{m['extract_deployment']}`, "
                     f"code `{m['code_deployment']}`. {m.get('model_note') or ''}".rstrip())
    for name, count, chosen in groups:
        lines += ["", f"## {name}", ""]
        if len(chosen) < count:
            lines += [f"Only {len(chosen)} such cases exist; the requested {count} cannot be made up.", ""]
        for i in chosen[:count]:
            x, y, case = a[i], b[i], cases[i]
            missed = {k: [f for f, hit in r["field_hits"].items() if not hit] for k, r in (("x", x), ("y", y))}
            either = [f for f in x["field_hits"] if f in missed["x"] or f in missed["y"]]
            text = case["input"] if len(case["input"]) <= 600 else case["input"][:600] + " [...]"
            lines += [f"### `{i}` ({x['split']})", "", "```text", text, "```", "",
                      f"| | Before (`{args.before}`) | After (`{args.after}`) | Gold |", "|---|---|---|---|",
                      f"| Code | {_cell(x['code'])} | {_cell(y['code'])} | {_cell(x['gold_code'])} |",
                      f"| Fields wrong | {_cell(fields(missed['x'], x['extracted']))} | "
                      f"{_cell(fields(missed['y'], y['extracted']))} | {_cell(fields(either, case['fields']))} |",
                      f"| Queue | {_cell(x['queue'])} | {_cell(y['queue'])} | {_cell(x['gold_queue'])} |",
                      f"| Flags | {_cell(', '.join(x['pred_flags']) or 'none')} | "
                      f"{_cell(', '.join(y['pred_flags']) or 'none')} | {_cell(', '.join(x['gold_flags']) or 'none')} |",
                      f"| Handled as | {_cell(handling(x, before['summary'][x['split']]))} | "
                      f"{_cell(handling(y, after['summary'][y['split']]))} | |",
                      f"| Ticket correct | {'yes' if x['ticket_correct'] else 'no'} | "
                      f"{'yes' if y['ticket_correct'] else 'no'} | |", ""]
    lines += ["## Sources", "",
              "- [Workshop plan, section 7: the evidence pack and examples.md]"
              "(../../the build plan (not published)#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)",
              f"- [Before scorecard]({args.before}/scorecard.md) and [after scorecard]({args.after}/scorecard.md)", ""]
    out = Path(args.out) if args.out else wf.ROOT / "evidence" / cfg["name"] / "examples.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    counts = {name: len(chosen) for name, _, chosen in groups}
    print(json.dumps({"written": str(out), "available": counts}, indent=1))
    return counts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("score")
    s.add_argument("--lab", choices=LABS, required=True)
    s.add_argument("--run", required=True)
    s.add_argument("--extract-deployment")
    s.add_argument("--code-deployment")
    s.add_argument("--extract-price", help="serving route of the extract deployment: tuned, oss120b or managed-compute")
    s.add_argument("--code-price", help="serving route of the code deployment: tuned, oss120b or managed-compute")
    s.add_argument("--hosting-usd", type=float,
                   help="measured hosting cost of the hourly deployments this run used (Managed Compute GPU hours "
                        "or tuned-model hosting hours times the rate); without it their cost is unavailable")
    s.add_argument("--status", default="provisional")
    s.add_argument("--model-note", default="")
    s.add_argument("--splits", nargs="+", default=["test", "realistic"])
    s.add_argument("--concurrency", type=int, default=8)
    s.add_argument("--oracle", action="store_true")
    c = sub.add_parser("compare")
    c.add_argument("--lab", choices=LABS, required=True)
    c.add_argument("--before", required=True)
    c.add_argument("--after", required=True)
    c.add_argument("--splits", nargs="+", default=["test", "realistic"])
    e = sub.add_parser("examples")
    e.add_argument("--lab", choices=LABS, required=True)
    e.add_argument("--before", required=True)
    e.add_argument("--after", required=True)
    e.add_argument("--out", help="output path; default evidence/<lab>/examples.md")
    args = parser.parse_args(argv)
    if args.cmd == "score" and not args.oracle and not (args.extract_deployment and args.code_deployment):
        parser.error("score needs --extract-deployment and --code-deployment, or --oracle")
    return {"score": score, "compare": compare, "examples": examples}[args.cmd](args)


if __name__ == "__main__":
    main()
