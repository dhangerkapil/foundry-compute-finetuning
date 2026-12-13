"""Q20 disclosure integrity and generic-error fail-fast policy; no model calls."""
from copy import deepcopy
import json

import httpx
from openai import InternalServerError
import pytest

from labs.lab01 import evaluate as ev
from labs.lab01 import generic_error_sensitivity as gs


def paired_fixture():
    base = []
    for i in range(300):
        case = gs.CASE if i == 149 else f"fixture-{i:04d}"
        record = {"id": case, "split": "test", "subtask": "fixture", "difficulty": "fixture",
                  "messages": [{"role": "user", "content": case}], "input": case,
                  "gold": {"code": "A"}, "output": '{"code":"A"}',
                  "schema": {"type": "object", "properties": {"code": {"type": "string",
                             "enum": ["A", "B", "UNKNOWN"]}}, "required": ["code"],
                             "additionalProperties": False}, "request_sha256": gs.REQUEST if i == 149 else str(i)}
        base.append(ev.score_row(record, "code"))
    tuned = deepcopy(base)
    for i, error in ((149, {"kind": "service_request_error", "http_status": 500,
                           "code": "internal_server_error"}),
                     (20, {"kind": "generated_output_parser_error", "http_status": 500,
                           "code": "unknown_assistant_role"})):
        tuned[i] = ev.score_row({**tuned[i], "output": "", "error": error}, "code")
    return base, tuned


def report_fixture():
    base, tuned = paired_fixture()
    report = gs.paired_results(base, tuned, resamples=40)
    report.update(failure_counts=gs.failure_counts({"base": {"rows": base}, "tuned": {"rows": tuned}}),
                  bootstrap={"resamples": 40, "seed": 42, "confidence": .95},
                  pairing_caveat="Fixture serving/version caveat.", cross_contract=True,
                  recovery_receipt_name="fixture-recovery.json")
    return report


def test_sensitivity_removes_only_bound_pair_and_retains_parser_error():
    base, tuned = paired_fixture()
    before = deepcopy((base, tuned))
    report = gs.paired_results(base, tuned, resamples=40)
    assert (base, tuned) == before
    assert report["headline"]["accuracy"]["n"] == 300
    assert report["headline"]["accuracy"]["delta"] == pytest.approx(-2 / 300)
    assert report["excluding_generic_pair"]["accuracy"]["n"] == 299
    assert report["excluding_generic_pair"]["accuracy"]["delta"] == pytest.approx(-1 / 299)
    for section in ("headline", "excluding_generic_pair"):
        for ci in report[section].values():
            assert ci["seed"] == 42 and ci["confidence"] == .95 and ci["n_resamples"] == 40
    counts = gs.failure_counts({"tuned": {"rows": tuned}})["tuned"]
    assert counts == {"n": 300, "generic_service_500": 1, "parser_signature": 1, "other": 0}


@pytest.mark.parametrize("change", ["request", "case", "partial", "duplicate"])
def test_sensitivity_refuses_unbound_or_changed_pair(change):
    base, tuned = paired_fixture()
    if change == "request":
        tuned[149]["request_sha256"] = "another-request"
    elif change == "case":
        tuned[149]["id"] = "another-case"
    elif change == "partial":
        tuned.pop()
    else:
        tuned[-1]["id"] = tuned[0]["id"]
    with pytest.raises(ValueError):
        gs.paired_results(base, tuned, resamples=10)


def test_actual_generic_body_remains_fail_fast_without_retry():
    error = InternalServerError("Internal server error", body={"statusCode": 500,
        "message": "Internal server error", "activityId": "fixture"},
        response=httpx.Response(500, request=httpx.Request("POST", "https://fixture.invalid")))
    assert ev.generated_output_error(error) is None
    calls = []
    def create():
        calls.append(1)
        raise error
    with pytest.raises(InternalServerError):
        ev.rate_limited_request(create, {}, sleep=lambda *_: pytest.fail("Generic500 must not retry"))
    assert calls == [1]


@pytest.mark.parametrize("newline", ["\n", "\r\n"])
def test_annotation_is_idempotent_keeps_headline_and_never_writes_protected_sources(tmp_path, newline):
    headline = "# Fixture headline\n\n| base | test | 300 |\n| tuned | test | 300 |\n\nRealistic 20 remains here.\n"
    md = headline + "\n## Sources\n\n- [Fixture source](fixture.json)\n"
    (tmp_path / "scorecard.md").write_bytes(md.replace("\n", newline).encode())
    (tmp_path / "scorecard.html").write_bytes(("<!doctype html>\n<style>fixture</style><body>old</body></html>\n").replace("\n", newline).encode())
    original_raw_hashes = {name: gs.digest(tmp_path / name) for name in ("scorecard.md", "scorecard.html")}
    protected = {}
    for name in ("base.json", "tuned.json", "manifest.json"):
        path = tmp_path / name
        path.write_bytes(b'{"fixture":"unchanged"}\n')
        protected[str(path)] = gs.digest(path)
    result = report_fixture()
    result["confusion_label_files"] = ["charts/confusion-tuned-fixture.json"]
    gs.append_disclosure(tmp_path, result, protected)
    first = {name: (tmp_path / name).read_bytes() for name in
             ("scorecard.md", "scorecard.html", "generic500-sensitivity.json")}
    gs.append_disclosure(tmp_path, result, protected)
    assert first == {name: (tmp_path / name).read_bytes() for name in first}
    text = first["scorecard.md"].decode().replace("\r\n", "\n")
    page = first["scorecard.html"].decode().replace("\r\n", "\n")
    receipt = json.loads(first["generic500-sensitivity.json"])
    assert receipt["pre_annotation_raw_sha256"] == original_raw_hashes
    assert set(receipt["protected_sources_sha256"]) == {"base.json", "tuned.json", "manifest.json"}
    if newline == "\r\n":
        assert b"\n" not in first["scorecard.md"].replace(b"\r\n", b"")
        assert b"\n" not in first["scorecard.html"].replace(b"\r\n", b"")
    assert text.startswith(headline) and text.count(gs.BEGIN) == 1
    assert text.rsplit("\n## ", 1)[1].startswith("Sources\n")
    sources = text.split("## Sources", 1)[1]
    assert "fixture-recovery.json" in sources and "generic500-sensitivity.json" in sources
    assert "macro-f1-bootstrap-audit.json" in sources and "fixture.json" in sources
    assert "**300 frozen test pairs**" in text and "**299 pairs**" in text
    assert "| tuned | 300 | 1 | 1 | 0 |" in text and "cause is **unknown**" in text
    assert "Realistic 20 remains here." in page and "299 pairs" in page
    assert gs.BEGIN not in page and "&lt;!--" not in page
    assert "nominal 95% coverage has not been calibrated" in page
    assert "rows are gold labels" in text and "charts/confusion-tuned-fixture.json" in page
    assert text.index(gs.END) < text.index(gs.LEGEND_BEGIN) < text.index("## Sources")
    assert all(gs.digest(path) == sha for path, sha in protected.items())


def test_source_drift_refuses_disclosure_before_any_output_write(tmp_path):
    md = "| base | test | 300 |\n| tuned | test | 300 |\n\n## Sources\n\n- Fixture\n"
    (tmp_path / "scorecard.md").write_text(md, encoding="utf-8")
    (tmp_path / "scorecard.html").write_text("<body>old</body>", encoding="utf-8")
    source = tmp_path / "manifest.json"
    source.write_text("old", encoding="utf-8")
    protected = {str(source): gs.digest(source)}
    source.write_text("changed", encoding="utf-8")
    with pytest.raises(ValueError, match="inputs changed"):
        gs.append_disclosure(tmp_path, report_fixture(), protected)
    assert (tmp_path / "scorecard.md").read_text(encoding="utf-8") == md
    assert not (tmp_path / "generic500-sensitivity.json").exists()


def test_audit_cli_cannot_overwrite_a_scored_run(tmp_path, monkeypatch):
    monkeypatch.setattr(gs, "ROOT", tmp_path)
    monkeypatch.setattr(gs, "audit_recovery", lambda *args: pytest.fail("Invalid output must fail first"))
    monkeypatch.setattr("sys.argv", ["generic_error_sensitivity", "audit-recovery", "--receipt", "receipt.json",
                                   "--output", str(tmp_path / "runs/tuned.json")])
    with pytest.raises(ValueError, match="dedicated"):
        gs.main()


@pytest.mark.parametrize("change", ["rerender", "html", "source", "recovery"])
def test_check_detects_rerender_or_input_drift_without_writes(tmp_path, change, monkeypatch):
    monkeypatch.setattr(gs, "ROOT", tmp_path)
    (tmp_path / "scorecard.md").write_bytes(b"| base | test | 300 |\n| tuned | test | 300 |\n\n## Sources\n\n- Fixture\n")
    (tmp_path / "scorecard.html").write_bytes(b"<body>old</body>")
    source, recovery = tmp_path / "manifest.json", tmp_path / "fixture-recovery.json"
    source.write_bytes(b"fixture")
    recovery.write_bytes(b"recovery")
    result = report_fixture()
    result["recovery_receipt_sha256"] = gs.digest(recovery)
    gs.append_disclosure(tmp_path, result, {str(source): gs.digest(source)})
    assert gs.check_disclosure(tmp_path)["writes"] == 0
    target = {"rerender": tmp_path / "scorecard.md", "html": tmp_path / "scorecard.html",
              "source": source, "recovery": recovery}[change]
    target.write_bytes(b"changed")
    hashes = {p: gs.digest(p) for p in tmp_path.iterdir()}
    with pytest.raises(ValueError):
        gs.check_disclosure(tmp_path)
    assert hashes == {p: gs.digest(p) for p in tmp_path.iterdir()}
