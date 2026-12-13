"""One-off, offline Q20 disclosure. Never calls a model or changes scored runs."""
from __future__ import annotations

from fsi_ft.artifacts import read_json, content_sha256, resolve_historical

import argparse
from collections import Counter
from datetime import UTC, datetime
import hashlib
import json
import math
from pathlib import Path
import re

from labs.lab01 import evaluate as ev

PACK = "b-code"
CASE = "b-code-test-0149"
REQUEST = "535f8a37afaf41b6fecaf8ecf4e05d67e5395578f06ac2fa2e896df6368d8413"
BEGIN = "<!-- Q20-GENERIC-SENSITIVITY-BEGIN -->"
END = "<!-- Q20-GENERIC-SENSITIVITY-END -->"
SOURCES_BEGIN = "<!-- Q20-GENERIC-SOURCES-BEGIN -->"
SOURCES_END = "<!-- Q20-GENERIC-SOURCES-END -->"
LEGEND_BEGIN = "<!-- CODING-CONFUSION-LEGEND-BEGIN -->"
LEGEND_END = "<!-- CODING-CONFUSION-LEGEND-END -->"
ROOT = Path(__file__).resolve().parents[2]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return read_json(Path(path))


def digest(path):
    return content_sha256(path)


def bound_source(evidence: Path, relative: str, expected: str) -> Path:
    """Resolve a historical receipt only after its original path is contained."""
    resolved = (evidence / relative).resolve()
    require(not Path(relative).is_absolute() and resolved.is_relative_to(evidence.resolve()),
            "Protected source must be evidence-relative")
    return resolve_historical(resolved, expected, ROOT)


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8", newline="\n")


def audit_recovery(root: Path, receipt_path: Path) -> dict:
    """Inspect the actual cache through cached_call; deliberately omit settlement."""
    receipt = read(receipt_path)
    require(receipt["case_id"] == CASE and receipt["request_sha256"] == REQUEST,
            "Recovery does not identify the sole Q20 case")
    cache = root / "outputs/pattern-evaluation/b-code/tuned/responses"
    path = cache / (REQUEST + ".json")
    envelope = read(path)
    original_hash = digest(path)
    require(original_hash == receipt["cached_error_sha256"], "Recovered envelope changed")
    require(ev.canonical_hash(envelope["contract"]) == REQUEST, "Recovered request hash differs")
    record = next(row for row in ev.load_records(PACK) if row["id"] == CASE)
    require(record["messages"] == envelope["contract"]["messages"], "Frozen request differs")

    def forbidden(*args, **kwargs):
        raise AssertionError("Offline audit must never invoke the network or pre-call hook")

    row = ev.cached_call(record, envelope["contract"], cache, forbidden, forbidden)
    require(row["output"] == "" and row["error"]["kind"] == "service_request_error"
            and row["error"]["http_status"] == 500, "Expected generic failed sentinel")
    require(all(row.get(key) is None for key in ("latency_seconds", "prompt_tokens",
            "completion_tokens", "total_tokens", "response_id")), "Unknown telemetry was filled")
    require(row.get("error_reconstruction", {}).get("request_sha256") == REQUEST,
            "Missing reconstruction provenance")
    scored = ev.score_row(row, "code")
    require(not scored["correct"] and scored["prediction"] == "<INVALID>",
            "Generic sentinel was not scored invalid")
    require(digest(path) == original_hash, "Audit changed recovered bytes")

    recovery = cache.parent / "error-recovery/J360"
    index_path = recovery / "prior-cache-index.json"
    prior = read(index_path)
    require(len(prior) == 270 and ev.canonical_hash(prior) == receipt["prior_cache_index_sha256"],
            "Original 270-response index differs")
    for name, sha in prior.items():
        require(re.fullmatch(r"[0-9a-f]{64}\.json", name) is not None, "Unsafe cache index path")
        require(digest(cache / name) == sha, "Original successful response changed: " + name)
    before_path = recovery / "budget-before.json"
    require(digest(before_path) == receipt["source_budget_sha256"], "Original budget snapshot differs")
    before = read(before_path)
    unmatched = [a for a in before["attempts"] if a["request_sha256"] + ".json" not in prior]
    require(len(unmatched) == 1 and unmatched[0]["request_sha256"] == REQUEST
            and unmatched[0]["id"] == receipt["budget_attempt_id"], "Failure binding is not unique")
    cancelled = receipt["excluded_cancelled_attempt"]
    require(cancelled["attempt"] in before["attempts"], "Cancelled attempt not in original journal")
    require(digest(cache / (cancelled["attempt"]["request_sha256"] + ".json"))
            == cancelled["eventual_envelope_sha256"], "Cancelled request lacks its saved answer")
    require(digest(root / ".agents/coord/jobs/J356/job.json") == cancelled["job_receipt_sha256"],
            "Cancellation job receipt differs")
    current = read(cache.parent / "budget.json")
    matching = [a for a in current["attempts"] if a["id"] == receipt["budget_attempt_id"]]
    require(len(matching) == 1 and matching[0]["request_sha256"] == REQUEST, "Original attempt lost")
    for key in ("reserved_usd", "charged_usd"):
        require(math.isclose(matching[0][key], receipt["reserved_usd"], rel_tol=0, abs_tol=1e-12),
                "Original failed-request ceiling was released")
    return {"at": datetime.now(UTC).isoformat(), "status": "passed", "case_id": CASE,
            "request_sha256": REQUEST, "network_calls": 0, "cache_writes": 0, "ledger_writes": 0,
            "original_responses_verified": 270, "unique_unmatched_original_attempts": 1,
            "retained_usd": receipt["reserved_usd"], "current_attempt_status": matching[0]["status"],
            "cached_error_sha256": original_hash, "recovery_receipt_sha256": digest(receipt_path),
            "prior_index_raw_sha256": digest(index_path), "prior_index_canonical_sha256": ev.canonical_hash(prior),
            "source_budget_raw_sha256": digest(before_path), "scoring_code_sha256": ev.SCORING_CODE_SHA256,
            "scope": "Independent actual-cache skip and provenance audit; no final sensitivity generated"}


def paired_results(base_rows: list[dict], tuned_rows: list[dict], *, resamples: int) -> dict:
    """Keep all errors in the headline and remove exactly one known pair in sensitivity."""
    b = [row for row in base_rows if row["split"] == "test"]
    t = [row for row in tuned_rows if row["split"] == "test"]
    require(len(b) == len(t) == 300 and len({r["id"] for r in b}) == 300
            and {r["id"] for r in b} == {r["id"] for r in t}, "Expected 300 unique headline pairs")
    excluded = [row for row in t if row["id"] == CASE]
    require(len(excluded) == 1 and excluded[0]["request_sha256"] == REQUEST,
            "Q20 exclusion must match the exact case and request")
    error = excluded[0].get("error", {})
    require(error.get("kind") == "service_request_error" and error.get("http_status") == 500
            and error.get("code") == "internal_server_error" and excluded[0]["output"] == "",
            "Q20 exclusion is not the reconstructed generic error")
    b299 = [row for row in b if row["id"] != CASE]
    t299 = [row for row in t if row["id"] != CASE]
    labels = lambda rows: {r["subtask"] + "::" + code for r in rows
                           for code in r["schema"]["properties"]["code"]["enum"]}
    require(labels(b299) == labels(b), "Sensitivity would change the frozen macro-F1 label set")
    return {"headline": ev.compare_split(b, t, "code", resamples=resamples),
            "excluding_generic_pair": ev.compare_split(b299, t299, "code", resamples=resamples),
            "excluded_case_id": CASE, "excluded_request_sha256": REQUEST,
            "headline_n": 300, "sensitivity_n": 299}


def failure_counts(runs: dict) -> dict:
    result = {}
    for key, run in runs.items():
        counts = Counter()
        for row in run["rows"]:
            error = row.get("error")
            if not error:
                continue
            kind = ("parser_signature" if error.get("kind") == "generated_output_parser_error"
                    else "generic_service_500" if error.get("kind") == "service_request_error"
                    and error.get("http_status") == 500 else "other")
            counts[kind] += 1
        result[key] = {"n": len(run["rows"]), **{k: counts[k] for k in
                      ("generic_service_500", "parser_signature", "other")}}
    return result


def prepare(evidence: Path, recovery_receipt: Path) -> tuple[dict, dict]:
    """Refuse partial or stale finalization; read runs/manifest without rewriting them."""
    protected = [evidence / "manifest.json", *sorted((evidence / "runs").glob("*.json*")),
                 evidence / "macro-f1-bootstrap-audit.json", evidence / "macro-f1-bootstrap-audit.md"]
    source_hashes = {p.as_posix(): digest(p) for p in protected}
    manifest = read(evidence / "manifest.json")
    require(manifest.get("pack") == PACK, "Sensitivity is only for the Q20 B coding pack")
    runs = {key: read(evidence / "runs" / (key + ".json")) for key in
            ("base", "tuned", "oss120b", "frontier")}
    ev.check_pair(runs["base"], runs["tuned"])
    expected = ev.load_records(PACK, sweep=True)
    require(len(expected) == 1320, "Full frozen B coding request count changed")
    for key, run in runs.items():
        ev.validate_frozen_run(run, PACK)
        require(not run.get("fixture", False), "Final sensitivity refuses fixture evidence")
        require(run["scoring_code_sha256"] == ev.SCORING_CODE_SHA256, "Scorer changed after finalization")
        bound = {field: run[field] for field in ("contract", "data_sha256", "scoring_code_sha256")}
        require(manifest["runs"][key] == bound, "Manifest does not bind current run: " + key)
        if key in {"base", "tuned"}:
            require(len(run["rows"]) == 1320 and {r["id"] for r in run["rows"]}
                    == {r["id"] for r in expected}, "Full coding sweep is required")
    bootstrap = manifest["grading"]["bootstrap"]
    require(bootstrap.get("seed") == 42 and bootstrap.get("confidence") == .95,
            "Expected existing seed42 and95% paired method")
    resamples = bootstrap["resamples"]
    require(type(resamples) is int and resamples > 0, "Invalid resample count")
    recovery = read(recovery_receipt)
    require(recovery["case_id"] == CASE and recovery["request_sha256"] == REQUEST,
            "Recovery receipt does not bind the Q20 case")
    result = paired_results(runs["base"]["rows"], runs["tuned"]["rows"], resamples=resamples)
    require(result["headline"] == manifest["paired_intervals"]["test"],
            "Recomputed headline differs from the finalized manifest")
    macro_audit = read(evidence / "macro-f1-bootstrap-audit.json")
    require(macro_audit["pack"] == PACK and macro_audit["n"] == 300
            and macro_audit["seed"] == 42 and macro_audit["resamples"] == resamples
            and macro_audit["point"] == result["headline"]["macro_f1"]["delta"]
            and macro_audit["interval"] == [result["headline"]["macro_f1"][key] for key in ("low", "high")]
            and all(digest(bound_source(evidence, path, sha)) == sha
                    for path, sha in macro_audit["sources_sha256"].items()),
            "Independent macro-F1 audit does not bind the final headline")
    counts = failure_counts(runs)
    generic_rows = [r for r in runs["tuned"]["rows"] if r.get("error", {}).get("kind")
                    == "service_request_error" and r["error"].get("http_status") == 500]
    require(len(generic_rows) == 1 and generic_rows[0]["id"] == CASE,
            "Any additional generic failure requires its own disposition")
    result.update(schema_version=1, pack=PACK, cause="unknown", headline_unchanged=True,
                  failure_counts=counts, bootstrap=bootstrap,
                  scoring_code_sha256=ev.SCORING_CODE_SHA256,
                  pairing_caveat=ev.pairing_caveat(runs["base"], runs["tuned"]),
                  cross_contract=(runs["base"]["contract"]["serving"] != runs["tuned"]["contract"]["serving"]
                    or runs["base"]["contract"]["model_version"] != runs["tuned"]["contract"]["base_model_version"]),
                  recovery_receipt_sha256=digest(recovery_receipt),
                  recovery_receipt_name=recovery_receipt.name,
                  protected_sources_sha256={p.relative_to(evidence).as_posix(): source_hashes[p.as_posix()]
                                            for p in protected},
                  realistic_metrics={key: {metric: runs[key]["metrics"]["realistic"][metric]
                                           for metric in ("n", "accuracy", "macro_f1")}
                                     for key in ("base", "tuned")})
    result["confusion_label_files"] = []
    for path in sorted((evidence / "charts").glob("confusion-*.json")):
        mapping = read(path)
        require(mapping.get("rows") == "gold" and mapping.get("columns") == "predicted"
                and isinstance(mapping.get("labels"), list), "Confusion label mapping differs")
        result["confusion_label_files"].append(path.relative_to(evidence).as_posix())
    return result, source_hashes


def disclosure(result: dict) -> str:
    lines = ["## Generic service failure and paired sensitivity", "",
             "The headline keeps all **300 frozen test pairs**, including the failed case. "
             "This separate sensitivity removes only `b-code-test-0149` from both models, leaving **299 pairs**. "
             "The service returned HTTP 500 with `Internal server error`; its cause is **unknown**, "
             "and it is not classified as a parser-signature failure. No failed case was retried.", "",
             "Failure counts below cover each model's complete saved run, including sweeps where present.", "",
             "| Model | Saved rows | Generic service HTTP 500 | Parser-signature failures | Other failures |",
             "|---|---:|---:|---:|---:|"]
    for key, c in result["failure_counts"].items():
        lines.append(f"| {key} | {c['n']} | {c['generic_service_500']} | {c['parser_signature']} | {c['other']} |")
    lines += ["", "| Analysis | Pairs | Metric | Tuned minus base | 95% interval | Assessment |",
              "|---|---:|---|---:|---|---|"]
    for title, key in (("Headline, unchanged", "headline"), ("Excluding only the generic failure pair", "excluding_generic_pair")):
        for metric, ci in result[key].items():
            assessment = ci["conclusion"]
            if result["cross_contract"] and assessment in {"improvement", "regression"}:
                direction = "favorable" if assessment == "improvement" else "unfavorable"
                assessment = f"observed {direction} difference; tuning effect not isolated"
            lines.append(f"| {title} | {ci['n']} | {metric} | {ci['delta']:.4f} | "
                         f"[{ci['low']:.4f}, {ci['high']:.4f}] | {assessment} |")
    lines += ["", f"Both analyses use the existing paired percentile bootstrap, 95% confidence, seed 42 "
              f"and {result['bootstrap']['resamples']} resamples. All other errors stay in both denominators. "
              "The 20-case realistic result above is unchanged; this synthetic sensitivity does not replace it.", "",
              "Macro-F1's percentile interval does not contain its observed point estimate. "
              "Sparse class support shifts the resampling distribution; nominal 95% coverage has not "
              "been calibrated here. The [independent audit](macro-f1-bootstrap-audit.md) reproduces "
              "the full 300-pair headline and explains this limitation. The prescribed scorer is unchanged.", "",
              result["pairing_caveat"], "",
              f"[Recovery and unknown-cause provenance]({result['recovery_receipt_name']}) Â· "
              "[Sensitivity receipt](generic500-sensitivity.json)"]
    if result.get("realistic_metrics"):
        lines += ["", "Unchanged realistic set, shown alongside this synthetic sensitivity. "
                  "These 20 hand-written cases are not human gold.", "",
                  "| Model | Realistic cases | Accuracy | Macro-F1 |", "|---|---:|---:|---:|"]
        for key, metrics in result["realistic_metrics"].items():
            lines.append(f"| {key} | {metrics['n']} | {metrics['accuracy']:.4f} | {metrics['macro_f1']:.4f} |")
    return "\n".join(lines)


def confusion_legend(result: dict) -> str:
    return ("## Reading confusion-matrix labels\n\n"
            "Large confusion-matrix figures show numerical indices. Each sibling "
            "`confusion-*.json` supplies the exact ordered `labels`: rows are gold labels "
            "and columns are predicted labels. " + " Â· ".join(
                f"[{Path(path).name}]({path})" for path in result.get("confusion_label_files", [])))


def disclosure_sources(result: dict) -> str:
    lines = [f"- [Generic HTTP 500 recovery]({result['recovery_receipt_name']})",
             "- [Generic HTTP 500 paired sensitivity](generic500-sensitivity.json)",
             "- [Independent macro-F1 bootstrap audit](macro-f1-bootstrap-audit.md)",
             "- [Macro-F1 audit receipt](macro-f1-bootstrap-audit.json)"]
    lines.extend(f"- [Confusion labels: {Path(path).name}]({path})"
                 for path in result.get("confusion_label_files", []))
    return "\n".join(lines)


def append_disclosure(evidence: Path, result: dict, protected: dict) -> dict:
    """Only these three files are written, after validating all final inputs."""
    import mistune
    md_path, html_path = evidence / "scorecard.md", evidence / "scorecard.html"
    md_raw, html_raw = md_path.read_bytes(), html_path.read_bytes()
    md_newline = "\r\n" if b"\r\n" in md_raw else "\n"
    html_newline = "\r\n" if b"\r\n" in html_raw else "\n"
    text = md_raw.decode("utf-8").replace("\r\n", "\n")
    for begin, end in ((BEGIN, END), (SOURCES_BEGIN, SOURCES_END), (LEGEND_BEGIN, LEGEND_END)):
        require(text.count(begin) == text.count(end) and text.count(begin) <= 1,
                "Malformed prior disclosure")
        if begin in text:
            require(text.index(begin) < text.index(end), "Malformed prior disclosure order")
        text = re.sub(re.escape(begin) + r".*?" + re.escape(end), "", text, flags=re.S)
    headings = list(re.finditer(r"^## Sources[ \t]*$", text, flags=re.M))
    require(len(headings) == 1, "Expected exactly one final Sources heading")
    before_sources = text[:headings[0].start()].rstrip() + "\n\n"
    sources = text[headings[0].start():].strip() + "\n"
    require(len(re.findall(r"^#{1,6} ", sources, flags=re.M)) == 1,
            "Sources must be the last scorecard section")
    base = before_sources + sources
    require("| base | test | 300 |" in base and "| tuned | test | 300 |" in base,
            "Final headline must retain the full300 test denominator")
    page = html_raw.decode("utf-8").replace("\r\n", "\n")
    require(page.count("<body>") == page.count("</body>") == 1, "Unexpected scorecard HTML wrapper")
    before, rest = page.split("<body>", 1)
    _, after = rest.split("</body>", 1)
    legend = (LEGEND_BEGIN + "\n" + confusion_legend(result) + "\n" + LEGEND_END + "\n\n"
              if result.get("confusion_label_files") else "")
    updated = (before_sources + BEGIN + "\n" + disclosure(result) + "\n" + END + "\n\n" + legend
               + sources.rstrip() + "\n\n" + SOURCES_BEGIN + "\n" + disclosure_sources(result)
               + "\n" + SOURCES_END + "\n")
    visible = updated
    for marker in (BEGIN, END, SOURCES_BEGIN, SOURCES_END, LEGEND_BEGIN, LEGEND_END):
        visible = visible.replace(marker, "")
    rendered = before + "<body>" + mistune.create_markdown(escape=True, plugins=["table"])(visible) + "</body>" + after
    require(all(digest(Path(path)) == sha for path, sha in protected.items()), "Final inputs changed during sensitivity")
    updated_raw, rendered_raw = updated.replace("\n", md_newline).encode(), rendered.replace("\n", html_newline).encode()
    pre_annotation = {"scorecard.md": hashlib.sha256(md_raw).hexdigest(),
                      "scorecard.html": hashlib.sha256(html_raw).hexdigest()}
    prior_path = evidence / "generic500-sensitivity.json"
    if prior_path.exists():
        prior = read(prior_path)
        if (prior.get("scorecard_md_sha256") == pre_annotation["scorecard.md"]
                and prior.get("scorecard_html_sha256") == pre_annotation["scorecard.html"]):
            pre_annotation = prior.get("pre_annotation_raw_sha256", pre_annotation)
    receipt = {**result, "scorecard_without_owned_blocks_normalized_sha256": hashlib.sha256(base.encode()).hexdigest(),
               "pre_annotation_raw_sha256": pre_annotation,
               "scorecard_md_sha256": hashlib.sha256(updated_raw).hexdigest(),
               "scorecard_html_sha256": hashlib.sha256(rendered_raw).hexdigest(),
               "protected_sources_sha256": {Path(path).resolve().relative_to(evidence.resolve()).as_posix(): sha
                                            for path, sha in protected.items()},
               "cloud_calls": 0, "run_or_manifest_writes": 0}
    md_path.write_bytes(updated_raw)
    html_path.write_bytes(rendered_raw)
    write_json(evidence / "generic500-sensitivity.json", receipt)
    require(all(digest(Path(path)) == sha for path, sha in protected.items()), "Protected inputs changed")
    return receipt


def check_disclosure(evidence: Path) -> dict:
    """Fail read-only if a later render removed or invalidated the disclosure."""
    receipt = read(evidence / "generic500-sensitivity.json")
    text = (evidence / "scorecard.md").read_text(encoding="utf-8")
    require(text.count(BEGIN) == text.count(END) == 1
            and text.count(SOURCES_BEGIN) == text.count(SOURCES_END) == 1,
            "Required generic-failure disclosure was removed or duplicated")
    for name, key in (("scorecard.md", "scorecard_md_sha256"), ("scorecard.html", "scorecard_html_sha256")):
        require(digest(evidence / name) == receipt[key], "Annotated scorecard changed: " + name)
    for path, sha in receipt["protected_sources_sha256"].items():
        resolved = bound_source(evidence, path, sha)
        require(digest(resolved) == sha, "Annotated source changed: " + path)
    require(digest(evidence / receipt["recovery_receipt_name"]) == receipt["recovery_receipt_sha256"],
            "Recovery receipt changed")
    return {"status": "passed", "cloud_calls": 0, "writes": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    audit = sub.add_parser("audit-recovery")
    audit.add_argument("--receipt", type=Path, required=True)
    audit.add_argument("--output", type=Path, required=True)
    annotate = sub.add_parser("annotate")
    annotate.add_argument("--evidence", type=Path, default=ROOT / "evidence/lab02/trackB")
    annotate.add_argument("--recovery-receipt", type=Path, required=True)
    check = sub.add_parser("check")
    check.add_argument("--evidence", type=Path, default=ROOT / "evidence/lab02/trackB")
    args = parser.parse_args()
    if args.action == "audit-recovery":
        require(args.output.resolve() == (ROOT / "evidence/lab02/trackB/generic500-independent-validation.json").resolve(),
                "Audit output must be its dedicated independent-validation receipt")
        result = audit_recovery(ROOT, args.receipt)
        write_json(args.output, result)
    elif args.action == "check":
        result = check_disclosure(args.evidence)
    else:
        result, protected = prepare(args.evidence, args.recovery_receipt)
        result = append_disclosure(args.evidence, result, protected)
    print(json.dumps({"action": args.action, "status": "passed", "cloud_calls": 0}), flush=True)


if __name__ == "__main__":
    main()
