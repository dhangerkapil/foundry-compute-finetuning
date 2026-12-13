"""An ablation must preserve evidence, failures and cost without any live client."""
from collections import defaultdict
from copy import deepcopy
import hashlib
import gzip
import json

import pytest

from labs.lab03_trackb import compose
from labs.lab03d_claims import appetite


@pytest.fixture
def saved_sources(tmp_path, monkeypatch):
    def make(lab="3c", failure=False):
        runner = compose.run
        available = runner.load_cases(lab, ["test", "realistic"])
        cases = [next(c for c in available if c["subtask"] == subtask)
                 for subtask in runner.LABS[lab]["subtasks"]]
        root = tmp_path / lab
        sources = {}
        endpoint = "https://fixture.invalid/openai/v1"
        for name in ("base", "tuned"):
            calls, grouped = {}, defaultdict(list)
            model = "azureml://registries/r/models/openai--gpt-oss-20b/versions/10" if name == "base" else {"name": "gpt-oss-20b-11.ft-fixture"}
            provenance = {s: {"name": f"fixture-{name}-{s}", "model": model} for s in ("extract", "code")}
            prices = {s: {"route": "managed-compute" if name == "base" else "tuned",
                           "input_per_million": 0 if name == "base" else 1,
                           "output_per_million": 0 if name == "base" else 2,
                           "hosting_per_hour": 3.95 if name == "base" else 0}
                      for s in ("extract", "code")}
            if lab == "3d":
                provenance["appetite"] = {"name": "fixture-appetite", "model": {"name": "gpt-oss-120b"}}
                prices["appetite"] = {"route": "oss120b", "input_per_million": 1, "output_per_million": 2, "hosting_per_hour": 0}
            for case in cases:
                values = {"extract": case["fields"], "code": {"code": case["gold_code"]}}
                prompts = {"extract": runner.wf.load_prompt(f"b-extract.{case['subtask']}"),
                           "code": runner.wf.load_prompt(f"b-code.{case['coding']}")}
                if case["subtask"] == "submission":
                    values["appetite"] = appetite.reference(case["fields"])
                    prompts["appetite"] = appetite.SYSTEM_PROMPT
                for step, value in values.items():
                    dep = provenance[step]["name"]
                    call = {"id": case["id"], "step": step, "deployment": dep,
                            "request_sha256": runner.wf.request_sha256(dep,
                                [{"role": "system", "content": prompts[step]}, {"role": "user", "content": case["input"]}], endpoint),
                            "output": json.dumps(value), "prompt_tokens": 100, "completion_tokens": 20,
                            "latency_seconds": 0.5, "error": None}
                    if failure and name == "tuned" and step == "extract":
                        call.update(output=None, error="APIStatusError: saved failure")
                        for key in ("prompt_tokens", "completion_tokens", "latency_seconds"):
                            call.pop(key)
                    calls[case["id"], step] = call
                    grouped[f"{case['subtask']}-{case['coding']}"].append(call)
            rows = runner.score_rows(cases, calls, lab)
            manifest = {"run": name, "lab": runner.LABS[lab]["name"], "variant": name, "oracle": False,
                        "date": "2026-12-11T12:00:00+00:00" if name == "base" else "2026-12-11T22:00:00+00:00",
                        "status": "measured fixture", "model_note": "No model called; supplied fixture answers",
                        "contract": {"splits": ["test", "realistic"]}, "model_provenance": provenance,
                        "price_routes": prices, "hosting_usd": 8.0 if name == "base" else 0,
                        "training": {}, "appetite_calls_sha256": runner.appetite_digest(calls) if lab == "3d" else None,
                        "requests_sha256": hashlib.sha256("\n".join(sorted(v["request_sha256"] for v in calls.values())).encode()).hexdigest()}
            folder = root / "evidence" / runner.LABS[lab]["name"] / name
            folder.mkdir(parents=True)
            (folder / "cases.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
            manifest["cases_sha256"] = runner.wf.sha256(folder / "cases.jsonl")
            source = {"manifest": manifest, "rows": rows,
                      "summary": runner.summarize(rows, lab, prices, manifest["hosting_usd"])}
            runner.dump(folder / "manifest.json", manifest)
            runner.dump(folder / "summary.json", {k: v for k, v in source.items() if k != "rows"})
            cache = root / "outputs" / runner.LABS[lab]["name"] / name
            runner.dump(cache / "provenance.json", provenance)
            for group, values in grouped.items():
                path = cache / group / "calls.jsonl"
                path.parent.mkdir(parents=True)
                path.write_text("".join(json.dumps(r) + "\n" for r in values), encoding="utf-8")
            sources[name] = source
        monkeypatch.setattr(compose, "ROOT", root)
        monkeypatch.setattr(runner, "load_cases", lambda *_: deepcopy(cases))
        monkeypatch.setattr(runner, "load_pair", lambda _, before, after: (sources[before], sources.get(after, {})))
        monkeypatch.setattr(runner, "training_lineage", lambda *_: {})
        from fsi_ft import clients, config
        def forbidden(*args, **kwargs):
            raise AssertionError("Offline composition must never create a client or read .env")
        monkeypatch.setattr(clients, "make_client", forbidden)
        monkeypatch.setattr(config.Settings, "load", forbidden)
        return root, cases, sources, endpoint
    return make


def test_compose_preserves_failed_call_and_all_sources(saved_sources):
    root, _, _, _ = saved_sources(failure=True)
    original = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    result = compose.compose("3c")
    assert result["new_api_calls"] == 0
    assert result["variants"][0]["failed_calls_preserved"] == 1
    assert result["variants"][1]["failed_calls_preserved"] == 0
    folder = root / "evidence/lab03c/tuned-extract-only"
    manifest = json.loads((folder / "manifest.json").read_text())
    assert manifest["hosting_usd"] == 4.0
    assert manifest["composition"]["new_paid_usd"] == 0
    summary = json.loads((folder / "summary.json").read_text())["summary"]["test"]
    assert summary["call_errors"] == 1
    assert summary["cost"]["steps"]["extract"]["usage_complete"] is False
    assert summary["cost"]["model_usd"] is None
    assert all(p.read_bytes() == content for p, content in original.items())
    assert compose.compose("3c")["variants"] == result["variants"]


def test_compose_freezes_appetite_from_base(saved_sources):
    root, _, sources, endpoint = saved_sources("3d")
    compose.compose("3d", endpoint=endpoint)
    for variant in ("tuned-extract-only", "tuned-code-only"):
        manifest = json.loads((root / "evidence/lab03d" / variant / "manifest.json").read_text())
        assert manifest["appetite_calls_sha256"] == sources["base"]["manifest"]["appetite_calls_sha256"]
        assert manifest["appetite_source"]["run"] == "base"
        assert manifest["composition"]["step_sources"]["appetite"] == "base"
        assert manifest["hosting_usd"] == 4.0


def test_recomposition_preserves_every_generated_byte_and_source_manifest_date(saved_sources):
    root, _, sources, _ = saved_sources("3d")
    compose.compose("3d")
    artifacts = {path: path.read_bytes() for name in ("tuned-extract-only", "tuned-code-only")
                 for branch in ("evidence", "outputs")
                 for path in (root / branch / "lab03d" / name).rglob("*") if path.is_file()}
    compose.compose("3d")
    assert all(path.read_bytes() == expected for path, expected in artifacts.items())
    for name in ("tuned-extract-only", "tuned-code-only"):
        manifest = json.loads((root / "evidence/lab03d" / name / "manifest.json").read_text())
        assert manifest["date"] == sources["tuned"]["manifest"]["date"]


def test_restore_recreates_original_bytes_and_enables_existing_appetite_loader(saved_sources, monkeypatch):
    root, cases, sources, endpoint = saved_sources("3d")
    cache = root / "outputs/lab03d/base"
    original = {p.relative_to(cache): p.read_bytes() for p in cache.glob("*/calls.jsonl")}
    compose.export_receipts("3d", "base")
    (root / "outputs").rename(root / "prior-outputs")
    receipt = compose.restore_receipts("3d", "base")
    assert receipt["restored_files"] == len(original) + 1
    assert receipt["new_api_calls"] == 0
    assert all((cache / relative).read_bytes() == content for relative, content in original.items())
    assert json.loads((cache / "provenance.json").read_text()) == sources["base"]["manifest"]["model_provenance"]
    monkeypatch.setattr(compose.run, "ROOT", root)
    loaded = compose.run.load_appetite_source("base", cases, "fixture-appetite", endpoint)
    assert loaded["calls_sha256"] == sources["base"]["manifest"]["appetite_calls_sha256"]
    assert compose.restore_receipts("3d", "base")["restored_files"] == 0


@pytest.mark.parametrize("conflict", ["calls", "provenance"])
def test_restore_refuses_all_writes_when_any_destination_conflicts(saved_sources, conflict):
    root, _, _, _ = saved_sources("3d")
    compose.export_receipts("3d", "base")
    (root / "outputs").rename(root / "prior-outputs")
    cache = root / "outputs/lab03d/base"
    path = cache / ("fnol-peril/calls.jsonl" if conflict == "calls" else "provenance.json")
    path.parent.mkdir(parents=True)
    path.write_text("{}\n", encoding="utf-8")
    original = {p: p.read_bytes() for p in cache.rglob("*") if p.is_file()}
    with pytest.raises(ValueError, match="conflicting"):
        compose.restore_receipts("3d", "base")
    assert {p: p.read_bytes() for p in cache.rglob("*") if p.is_file()} == original


def test_committed_receipts_reproduce_variants_without_local_outputs(saved_sources):
    root, _, _, _ = saved_sources("3d", failure=True)
    originals = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    for name in ("base", "tuned"):
        first = compose.export_receipts("3d", name)
        assert compose.export_receipts("3d", name) == first
        target = root / "evidence/lab03d" / name
        archive = (target / "call-receipts.json.gz").read_bytes()
        assert hashlib.sha256(archive).hexdigest() == first["archive_sha256"]
        payload = json.loads(gzip.decompress(archive))
        assert set(payload) == {"provenance", "groups"}
        for group, raw in payload["groups"].items():
            assert raw.encode() == (root / "outputs/lab03d" / name / group / "calls.jsonl").read_bytes()
    assert all(p.read_bytes() == content for p, content in originals.items())
    original_result = compose.compose("3d", prefix="local-proof")
    (root / "outputs").rename(root / "archived-local-outputs")
    archived_result = compose.compose("3d", prefix="archive-proof")
    for left, right in zip(original_result["variants"], archived_result["variants"]):
        assert left["cases_sha256"] == right["cases_sha256"]
        assert left["failed_calls_preserved"] == right["failed_calls_preserved"]
    assert archived_result["new_api_calls"] == 0
    assert archived_result["new_paid_usd"] == 0


@pytest.mark.parametrize("tamper", ["archive", "manifest_hash", "group_hash"])
def test_committed_receipt_tampering_is_rejected_before_writes(saved_sources, tamper):
    root, _, _, _ = saved_sources()
    for name in ("base", "tuned"):
        compose.export_receipts("3c", name)
    (root / "outputs").rename(root / "archived-local-outputs")
    target = root / "evidence/lab03c/tuned"
    if tamper == "archive":
        path = target / "call-receipts.json.gz"
        path.write_bytes(path.read_bytes() + b"corrupt")
    else:
        path = target / "call-receipts.json"
        index = json.loads(path.read_text())
        if tamper == "manifest_hash":
            index["source_manifest_sha256"] = "0" * 64
        else:
            index["group_sha256"][next(iter(index["group_sha256"]))] = "0" * 64
        compose.run.dump(path, index)
    with pytest.raises(ValueError, match="archive|Archived"):
        compose.compose("3c")
    assert not (root / "evidence/lab03c/tuned-extract-only").exists()


@pytest.mark.parametrize("mutation", ["output", "request", "usage", "missing", "provenance"])
def test_changed_source_is_refused_before_composition(saved_sources, mutation):
    root, _, _, _ = saved_sources()
    cache = root / "outputs/lab03c/tuned"
    path = next(cache.glob("*/calls.jsonl"))
    rows = compose.run.wf.read_jsonl(path)
    if mutation == "output":
        rows[0]["output"] = "{}"
    elif mutation == "request":
        rows[0]["request_sha256"] = "0" * 64
    elif mutation == "usage":
        rows[0]["completion_tokens"] += 1
    elif mutation == "missing":
        rows.pop()
    else:
        compose.run.dump(cache / "provenance.json", {})
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    with pytest.raises(ValueError):
        compose.compose("3c")
    assert not (root / "evidence/lab03c/tuned-extract-only").exists()


def test_unknown_hosting_stays_unknown():
    source = {"manifest": {"hosting_usd": None, "price_routes": {"extract": {"hosting_per_hour": 3.95}}}}
    assert compose.hosting_share(source, "extract") is None


def test_hosting_uses_each_sources_own_hourly_step_counts():
    source = {"manifest": {"hosting_usd": 6.0, "price_routes": {
        "extract": {"hosting_per_hour": .3}, "code": {"hosting_per_hour": .3},
        "appetite": {"hosting_per_hour": 0}}},
        "rows": [{"tokens": {"extract": [1, 1], "code": [1, 1], "appetite": [1, 1]}},
                 {"tokens": {"extract": [1, 1], "code": [1, 1]}}]}
    assert compose.hosting_share(source, "extract") == 3.0
    assert compose.hosting_share(source, "code") == 3.0
    assert compose.hosting_share(source, "appetite") == 0.0


@pytest.mark.parametrize("name", ["../base", "a/b", "a\\b", "", ".."])
def test_unsafe_source_names_rejected(name):
    with pytest.raises(ValueError):
        compose.safe_name(name)
