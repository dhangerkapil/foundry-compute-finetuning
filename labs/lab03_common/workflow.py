"""Shared Lab 3 workflow engine: ingest, model steps, review queue, metrics and evidence.

Each workflow lab supplies a rules module with build_ticket(fields, code, system)
and compare_ticket(predicted, gold). The engine runs two model steps per case
(extract, then code), applies the deterministic rules and routes the ticket to a
simulated review queue. The rules never move money and never change a trade or
an instruction: a ticket only proposes work for a person.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from statistics import fmean
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[2]
for extra in (ROOT, ROOT / "harness", ROOT / "data/generators"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

PACKS = ROOT / "data/packs"
PROMPTS = ROOT / "data/prompts"
SCHEMAS = ROOT / "data/schemas"
PRICES = ROOT / "evidence/lab00/prices.json"
OPTIONS = {"max_completion_tokens": 2048}

# Operations-model assumptions, set before any run. They are planning inputs,
# not measurements: replace them with the team's own numbers.
ASSUMPTIONS = {
    "target_precision": 0.95,
    "min_gate_cases": 30,  # fewer straight-through cases than this cannot show the precision target is met
    "labour_usd_per_minute": 1.00,
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load_cases(subtask: str, split: str, pack: str = "a-extract", code_pack: str = "a-code") -> list[dict]:
    """Ingest: one case per extract-pack item of this subtask, with the system data the rules need."""
    rows = read_jsonl(PACKS / pack / f"{split}.jsonl")
    metas = read_jsonl(PACKS / pack / f"{split}.meta.jsonl")
    if len(rows) != len(metas):
        raise ValueError(f"{pack}/{split}: data and meta line counts differ")
    cases = []
    for row, meta in zip(rows, metas):
        if meta["subtask"] != subtask:
            continue
        user = row["messages"][1]["content"]
        cases.append({"id": meta["id"], "split": split, "difficulty": meta.get("difficulty"),
                      "input": user, "fields": meta["target"], "meta": meta["meta"],
                      "gold_code": next(iter(meta["meta"]["linked_codes"].values()))})
    return cases


def load_prompt(name: str) -> str:
    return (PROMPTS / f"{name}.system.txt").read_text(encoding="utf-8")


def load_schema(name: str) -> dict:
    return json.loads((SCHEMAS / f"{name}.schema.json").read_text(encoding="utf-8"))


def parse_json(text: str | None) -> dict | None:
    """Strict first, then the outermost braces. Anything else is invalid JSON."""
    if not isinstance(text, str):
        return None
    text = text.strip()
    for candidate in (text, text[text.find("{"): text.rfind("}") + 1] if "{" in text else ""):
        try:
            value = json.loads(candidate)
        except (json.JSONDecodeError, ValueError):
            continue
        if isinstance(value, dict):
            return value
    return None


def schema_errors(obj: dict | None, schema: dict) -> list[str]:
    from jsonschema import Draft202012Validator
    if obj is None:
        return ["not a JSON object"]
    return sorted(e.message for e in Draft202012Validator(schema).iter_errors(obj))


def checked_output(output: str | None, schema: dict) -> tuple[dict | None, list[str]]:
    """Return the parsed object only when it passes the schema; otherwise None and the errors."""
    obj = parse_json(output)
    errors = schema_errors(obj, schema)
    return (obj if not errors else None), errors


# ---------------------------------------------------------------- model steps

def request_sha256(deployment: str, messages: list[dict], endpoint: str | None) -> str:
    """Hash of everything that decides a model answer: endpoint, deployment, messages and chat options."""
    contract = {"endpoint": endpoint, "deployment": deployment, "messages": messages, "options": OPTIONS}
    return hashlib.sha256(json.dumps(contract, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def case_sha256(case: dict) -> str:
    """Hash of what a case shows and is scored against: its input, gold fields, gold code and system data."""
    content = {k: case[k] for k in ("id", "split", "input", "fields", "gold_code", "meta")}
    return hashlib.sha256(json.dumps(content, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def call_steps(settings: Any, cases: list[dict], steps: dict[str, dict], *, cache: Path,
               concurrency: int = 8, chat_fn: Callable | None = None) -> dict[tuple[str, str], dict]:
    """Run every (case, step) once. Results are cached in a JSONL file, so a rerun resumes.

    steps: {step_name: {"deployment": str, "prompt": str}}. A failed call is recorded
    with its error and counts as an invalid output; it is not silently dropped.
    A cached answer is reused only for the identical request (request_sha256). A cache made
    with another endpoint, deployment, prompt, input or option is refused: use a new run name.
    """
    endpoint = getattr(settings, "openai_endpoint", None)

    def messages_for(case, step):
        return [{"role": "system", "content": steps[step]["prompt"]}, {"role": "user", "content": case["input"]}]
    wanted = {(c["id"], s): request_sha256(steps[s]["deployment"], messages_for(c, s), endpoint)
              for c in cases for s in steps}
    done: dict[tuple[str, str], dict] = {}
    if cache.exists():
        for row in read_jsonl(cache):
            key = (row["id"], row["step"])
            if key not in wanted or row.get("error") is not None:
                continue
            if row.get("request_sha256") != wanted[key]:
                raise ValueError(f"{cache}: the cached answer for {key} was made with a different request "
                                 "(endpoint, deployment, prompt, input or options). Use a new --run name.")
            done[key] = row
    todo = [(c, s) for c in cases for s in steps if (c["id"], s) not in done]
    if not todo:
        return done
    client = None
    if chat_fn is None:
        from azure.identity import AzureCliCredential
        from fsi_ft.clients import TOKEN_SCOPE, chat, make_client
        from labs.lab01.evaluate import SerialTokenCredential
        if settings.azure_config_dir:
            os.environ["AZURE_CONFIG_DIR"] = settings.azure_config_dir
        credential = SerialTokenCredential(
            AzureCliCredential(tenant_id=settings.tenant_id, process_timeout=120),
            settings.tenant_id, TOKEN_SCOPE)
        credential.get_token(TOKEN_SCOPE, tenant_id=settings.tenant_id)
        client = make_client(settings, timeout=120, max_retries=5, credential=credential)
        chat_fn = lambda dep, msgs: chat(settings, dep, msgs, client=client, **OPTIONS)  # noqa: E731

    def one(item):
        case, step = item
        spec = steps[step]
        messages = messages_for(case, step)
        row = {"id": case["id"], "step": step, "deployment": spec["deployment"],
               "request_sha256": wanted[(case["id"], step)], "ts": time.time()}
        try:
            result = chat_fn(spec["deployment"], messages)
            get = result.get if isinstance(result, dict) else lambda k, d=None: getattr(result, k, d)
            row.update(output=get("output"), latency_seconds=get("latency_seconds"),
                       prompt_tokens=get("prompt_tokens"), completion_tokens=get("completion_tokens"),
                       request_id=get("request_id"), error=None)
        except Exception as exc:  # recorded, never hidden
            row.update(output=None, error=f"{type(exc).__name__}: {str(exc)[:300]}")
        return row

    cache.parent.mkdir(parents=True, exist_ok=True)
    try:
        with ThreadPoolExecutor(max_workers=concurrency) as pool, cache.open("a", encoding="utf-8") as sink:
            for row in pool.map(one, todo):
                sink.write(json.dumps(row, ensure_ascii=False) + "\n")
                sink.flush()
                done[(row["id"], row["step"])] = row
    finally:
        if client is not None:
            client.close()
    return done


# ---------------------------------------------------------------- scoring

def _rate(values: list[bool]) -> float | None:
    return fmean(values) if values else None


def score_cases(cases: list[dict], calls: dict[tuple[str, str], dict], rules: Any, *,
                extract_schema: dict, code_labels: set[str], minutes: dict[str, float],
                target_precision: float = ASSUMPTIONS["target_precision"]) -> dict:
    """Score one run: step metrics, ticket correctness and the operations model, per split."""
    rows = []
    fields = list(extract_schema["properties"])
    for case in cases:
        ext = calls.get((case["id"], "extract"), {})
        cod = calls.get((case["id"], "code"), {})
        pred_fields, ext_errors = checked_output(ext.get("output"), extract_schema)
        code_obj = parse_json(cod.get("output"))
        code = code_obj.get("code") if isinstance(code_obj, dict) and isinstance(code_obj.get("code"), str) else None
        code_valid = code in code_labels or code == "UNKNOWN"
        system = rules.system_data(case)
        predicted = rules.build_ticket(pred_fields, code if code_valid else None, system)
        gold = rules.build_ticket(case["fields"], case["gold_code"], system)
        field_hits = {f: bool(pred_fields) and pred_fields.get(f) == case["fields"].get(f) for f in fields}
        crit = rules.CRITICAL_FIELDS
        gold_flags, pred_flags = set(gold["flags"]), set(predicted["flags"])
        # Correct end to end: the facts a person relies on, the code and the whole derived ticket.
        ticket_ok = (all(field_hits[f] for f in crit) and code == case["gold_code"]
                     and rules.compare_ticket(predicted, gold))
        rows.append({
            "id": case["id"], "split": case["split"], "difficulty": case["difficulty"],
            # Snapshots that bind a scored row to the case and the answer it was scored on.
            "case_sha256": case_sha256(case), "extracted": parse_json(ext.get("output")),
            "extract_valid": pred_fields is not None, "extract_errors": ext_errors[:3],
            "field_hits": field_hits, "all_fields": all(field_hits.values()),
            "critical_fields": all(field_hits[f] for f in crit),
            "code": code, "gold_code": case["gold_code"], "code_valid": code_valid,
            "code_correct": code == case["gold_code"], "stp": predicted["stp"], "ticket_correct": ticket_ok,
            "gold_flags": sorted(gold_flags), "pred_flags": sorted(pred_flags),
            "flags_missed": sorted(gold_flags - pred_flags),
            "queue": predicted["queue"], "gold_queue": gold["queue"], "reasons": predicted["reasons"],
            "ticket": predicted, "gold_ticket": gold,
            "tokens": {s: (calls.get((case["id"], s), {}).get("prompt_tokens"),
                           calls.get((case["id"], s), {}).get("completion_tokens")) for s in ("extract", "code")},
            "latency": {s: calls.get((case["id"], s), {}).get("latency_seconds") for s in ("extract", "code")},
            "call_errors": [c.get("error") for c in (ext, cod) if c.get("error")],
        })
    by_split = {}
    for split in sorted({r["split"] for r in rows}):
        part = [r for r in rows if r["split"] == split]
        by_split[split] = summarize(part, fields, minutes, target_precision)
    return {"rows": rows, "summary": by_split}


def summarize(rows: list[dict], fields: list[str], minutes: dict[str, float], target_precision: float,
              min_gate_cases: int = ASSUMPTIONS["min_gate_cases"]) -> dict:
    n = len(rows)
    stp = [r for r in rows if r["stp"]]
    gate_precision = _rate([r["ticket_correct"] for r in stp])
    gate_judged = len(stp) >= min_gate_cases
    gate_ok = gate_judged and gate_precision is not None and gate_precision >= target_precision
    stp_at_target = (len(stp) / n if gate_ok else 0.0) if gate_judged else None
    # At the fixed precision the gate runs only if it met the target; otherwise every case goes to review.
    auto = stp if gate_ok else []
    reviewed = n - len(auto)
    review_minutes = len(auto) * minutes["stp_check"] + reviewed * minutes["review"]
    manual_minutes = n * minutes["manual"]
    escaped_errors = sum(1 for r in auto if not r["ticket_correct"])
    # Wrong tickets a reviewer must correct. Accepted cases assume review catches every one of them.
    review_corrections = sum(1 for r in rows if not r["ticket_correct"]) - escaped_errors
    gold_flags = sum(len(r["gold_flags"]) for r in rows)
    missed = sum(len(r["flags_missed"]) for r in rows)
    lat = [r["latency"][s] for r in rows for s in ("extract", "code") if r["latency"][s] is not None]
    lat.sort()
    return {
        "n": n,
        "extract_json_valid": _rate([r["extract_valid"] for r in rows]),
        "extract_all_fields_exact": _rate([r["all_fields"] for r in rows]),
        "extract_critical_fields_exact": _rate([r["critical_fields"] for r in rows]),
        "extract_field_accuracy": {f: _rate([r["field_hits"][f] for r in rows]) for f in fields},
        "code_accuracy": _rate([r["code_correct"] for r in rows]),
        "code_invalid_rate": _rate([not r["code_valid"] for r in rows]),
        "code_unknown_rate": _rate([r["code"] == "UNKNOWN" for r in rows]),
        "ticket_correct": _rate([r["ticket_correct"] for r in rows]),
        "queue_correct": _rate([r["queue"] == r["gold_queue"] for r in rows]),
        "gate_rate": len(stp) / n if n else None,
        "gate_precision": gate_precision,
        "target_precision": target_precision,
        "gate_judged": gate_judged, "min_gate_cases": min_gate_cases,
        "gate_meets_target": gate_ok,
        "stp_rate_at_target": stp_at_target,
        "flag_recall": (1 - missed / gold_flags) if gold_flags else None,
        "gold_flags": gold_flags, "flags_missed": missed,
        "review_minutes_total": review_minutes,
        "manual_minutes_total": manual_minutes,
        "review_minutes_per_case": review_minutes / n if n else None,
        "escaped_errors": escaped_errors,
        "review_corrections": review_corrections,
        "accepted_cases": n - escaped_errors,
        "accepted_assumes": "review corrects every reviewed case; only straight-through errors escape",
        "call_errors": sum(len(r["call_errors"]) for r in rows),
        "latency_p50_seconds": lat[len(lat) // 2] if lat else None,
        "latency_p95_seconds": lat[min(len(lat) - 1, int(0.95 * len(lat)))] if lat else None,
        "prompt_tokens": sum((r["tokens"][s][0] or 0) for r in rows for s in ("extract", "code")),
        "completion_tokens": sum((r["tokens"][s][1] or 0) for r in rows for s in ("extract", "code")),
    }


def add_costs(summary: dict, rows: list[dict], routes: dict[str, dict], hosting_usd: float | None,
              minutes_rate: float = ASSUMPTIONS["labour_usd_per_minute"]) -> dict:
    """Model cost per serving route plus review labour, per accepted case.

    routes: {step: rate card}. A token-metered route is priced from that step's tokens. An
    hourly route (Managed Compute, or tuned-model hosting) is priced only from hosting_usd, the
    measured hosting cost of the deployments this run used; without it the model cost is
    unavailable, never zero. Hosting is allocated to splits by their share of cases.
    """
    n_all = sum(part["n"] for part in summary.values())
    hourly = sorted(step for step, card in routes.items() if card.get("hosting_per_hour"))
    for split, part in summary.items():
        split_rows = [r for r in rows if r["split"] == split]
        token_usd = sum((sum((r["tokens"][step][0] or 0) for r in split_rows) * card.get("input_per_million", 0.0) +
                         sum((r["tokens"][step][1] or 0) for r in split_rows) * card.get("output_per_million", 0.0)) / 1e6
                        for step, card in routes.items())
        hosting = None if hourly and hosting_usd is None else (hosting_usd or 0.0) * part["n"] / n_all
        model_usd = None if hosting is None else token_usd + hosting
        labour_usd = part["review_minutes_total"] * minutes_rate
        manual_usd = part["manual_minutes_total"] * minutes_rate
        total = None if model_usd is None else model_usd + labour_usd
        part["cost"] = {
            "token_usd": token_usd, "hosting_usd": hosting, "model_usd": model_usd, "labour_usd": labour_usd,
            "total_usd": total,
            "per_accepted_case_usd": total / part["accepted_cases"] if total is not None and part["accepted_cases"] else None,
            "manual_only_per_case_usd": manual_usd / part["n"] if part["n"] else None,
            "model_usd_per_1000_cases": 1000 * model_usd / part["n"] if model_usd is not None and part["n"] else None,
            "unavailable_reason": (f"hourly route for {', '.join(hourly)} and no measured hosting cost (--hosting-usd)"
                                   if hosting is None else None),
            "routes": {step: {k: card.get(k) for k in ("route", "input_per_million", "output_per_million",
                                                       "hosting_per_hour", "source", "as_of", "status")}
                       for step, card in routes.items()},
            "labour_usd_per_minute": minutes_rate,
            "accepted_assumes": part["accepted_assumes"],
        }
    return summary


# Manifest keys that must be identical before two runs can be compared: data, prompts, schemas,
# rules and scoring code, options and assumptions. Deployments, prices and dates may differ.
CONTRACT_KEYS = ("lab", "splits", "hashes", "prompts", "scoring_code", "chat_options",
                 "minutes_assumptions", "assumptions")


def check_comparable(before: dict, after: dict) -> None:
    """Raise unless both manifests describe the same frozen cases, prompts and scoring."""
    diff = [k for k in CONTRACT_KEYS if before.get(k) is None or before.get(k) != after.get(k)]
    if diff:
        raise ValueError("Runs are not comparable; these differ or are missing: " + ", ".join(diff))


def compare_runs(before: dict, after: dict, *, split: str = "test") -> dict:
    """Paired 95% bootstrap CIs (after minus before) on the same cases, per tuned step and end to end."""
    from fsi_ft.stats import paired_bootstrap
    a = {r["id"]: r for r in before["rows"] if r["split"] == split}
    b = {r["id"]: r for r in after["rows"] if r["split"] == split}
    ids = sorted(set(a) & set(b))
    if len(ids) != len(a) or len(ids) != len(b):
        raise ValueError("Runs must cover the same cases")
    out = {"split": split, "n": len(ids)}
    for key in ("extract_all_fields_exact", "extract_critical_fields_exact", "code_correct", "ticket_correct"):
        col = {"extract_all_fields_exact": "all_fields", "extract_critical_fields_exact": "critical_fields"}.get(key, key)
        out[key] = paired_bootstrap([float(a[i][col]) for i in ids], [float(b[i][col]) for i in ids])
    return out
