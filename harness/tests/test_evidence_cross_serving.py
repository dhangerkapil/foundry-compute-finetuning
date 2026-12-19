"""Explicitly caveated cross-serving observations must not weaken normal pairing."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path

import pytest

from fsi_ft.evaluate import canonical_hash
from fsi_ft.evidence import _intervals, _qualify_intervals, build_evidence

FIXTURE = Path(__file__).parent / "fixtures/evidence"
SOURCE = "https://learn.microsoft.com/azure/foundry/foundry-models/concepts/models-sold-directly-by-azure"


def cross_config(*, realistic=False):
    config = json.loads((FIXTURE / "config.json").read_text(encoding="utf-8"))
    config["comparators"] = []
    config["bootstrap_resamples"] = 100
    for role in ("base", "tuned"):
        config[role] = json.loads((FIXTURE / config[role]).read_text(encoding="utf-8"))
    if realistic:
        for role in ("base", "tuned"):
            config["realistic"][role] = json.loads((FIXTURE / config["realistic"][role]).read_text(encoding="utf-8"))
    else:
        config.pop("realistic")
    pairs = [config] + ([config["realistic"]] if realistic else [])
    for pair in pairs:
        pair["base"].update(model_id="gpt-oss-20b", model_version="10", base_model_id="gpt-oss-20b", base_model_version="10")
        pair["tuned"].update(base_model_id="gpt-oss-20b", base_model_version="11")
    config["pairing_caveat"] = {
        "allow_distinct_version_systems": True,
        "weight_identity": "UNVERIFIED",
        "base": {"model_id": "gpt-oss-20b", "version": "10", "version_system": "Managed Compute asset",
                 "serving": "Managed Compute"},
        "tuned_base": {"model_id": "gpt-oss-20b", "version": "11", "version_system": "Managed Training ARM",
                       "serving": "Global Standard serverless"},
        "reason": "Fixture of the explicitly approved alternative when untuned serverless serving is unavailable.",
        "source": SOURCE,
    }
    return config


def test_distinct_version_systems_are_rejected_by_default(tmp_path):
    config = cross_config()
    config.pop("pairing_caveat")
    with pytest.raises(ValueError, match="same base model and version"):
        build_evidence(config, tmp_path)


@pytest.mark.parametrize("mutation", ["empty", "not_permitted", "weight_verified", "no_reason", "no_source",
                                     "unsafe_source", "same_system", "same_serving", "wrong_base_version",
                                     "wrong_tuned_base_version", "wrong_model", "missing_identifier"])
def test_invalid_or_incomplete_permission_fails_closed(tmp_path, mutation):
    config = cross_config()
    caveat = config["pairing_caveat"]
    if mutation == "empty":
        config["pairing_caveat"] = {}
    elif mutation == "not_permitted":
        caveat["allow_distinct_version_systems"] = False
    elif mutation == "weight_verified":
        caveat["weight_identity"] = "VERIFIED"
    elif mutation == "no_reason":
        caveat["reason"] = " "
    elif mutation == "no_source":
        caveat.pop("source")
    elif mutation == "unsafe_source":
        caveat["source"] = "javascript:alert(1)"
    elif mutation == "same_system":
        caveat["tuned_base"]["version_system"] = caveat["base"]["version_system"]
    elif mutation == "same_serving":
        caveat["tuned_base"]["serving"] = caveat["base"]["serving"]
    elif mutation == "wrong_base_version":
        caveat["base"]["version"] = "11"
    elif mutation == "wrong_tuned_base_version":
        caveat["tuned_base"]["version"] = "10"
    elif mutation == "wrong_model":
        config["tuned"]["base_model_id"] = "other-model"
        caveat["tuned_base"]["model_id"] = "other-model"
    else:
        caveat["base"].pop("version_system")
    with pytest.raises(ValueError):
        build_evidence(config, tmp_path)


@pytest.mark.parametrize("mutation", ["test", "prompt", "labels", "fields", "inference", "task", "dataset_type", "untuned_base", "same_model_id"])
def test_exception_preserves_all_other_pairing_requirements(tmp_path, mutation):
    config = cross_config()
    tuned = config["tuned"]
    if mutation == "test":
        tuned["rows"][0]["input"] += " changed"
    elif mutation == "prompt":
        tuned["prompt"] += " changed"
        tuned["prompt_sha256"] = canonical_hash(tuned["prompt"])
    elif mutation == "labels":
        tuned["labels"] = list(reversed(tuned["labels"]))
    elif mutation == "fields":
        tuned["fields"] = ["different-schema"]
    elif mutation == "inference":
        tuned["inference_options"] = {"max_completion_tokens": 64}
    elif mutation == "task":
        tuned["kind"] = "extraction"
    elif mutation == "dataset_type":
        tuned["dataset_type"] = "benchmark"
    elif mutation == "untuned_base":
        config["base"]["base_model_version"] = "11"
    else:
        tuned["model_id"] = config["base"]["model_id"]
    with pytest.raises(ValueError):
        build_evidence(config, tmp_path)


def test_observed_interval_retains_numbers_but_never_claims_isolated_improvement():
    config = cross_config()
    raw = _intervals(config["base"], config["tuned"], resamples=100, seed=42)
    qualified = _qualify_intervals(deepcopy(raw), config["pairing_caveat"])
    assert raw["accuracy"]["conclusion"] == "improvement"
    for name, interval in qualified.items():
        for key in ("difference", "ci_low", "ci_high"):
            assert interval[key] == raw[name][key]
        assert "UNVERIFIED" in interval["interpretation_warning"]
        assert "runtime and quantization" in interval["interpretation_warning"]
        assert "does not isolate" in interval["interpretation_warning"]
        assert "improvement" not in interval["conclusion"]
        assert "regression" not in interval["conclusion"]


def test_pack_preserves_versions_and_caveats_every_main_and_realistic_interval(tmp_path):
    config = cross_config(realistic=True)
    original = deepcopy(config)
    manifest = build_evidence(config, tmp_path)
    assert config == original
    assert manifest["models"]["base"]["model_version"] == "10"
    assert manifest["models"]["base"]["base_model_version"] == "10"
    assert manifest["models"]["tuned"]["base_model_version"] == "11"
    assert manifest["pairing_caveat"]["base"]["version_system"] == "Managed Compute asset"
    assert manifest["pairing_caveat"]["tuned_base"]["version_system"] == "Managed Training ARM"
    assert manifest["pairing_caveat"]["source"] == SOURCE
    assert "tuning effect not isolated" in manifest["comparison_scope"]
    warning = manifest["pairing_caveat"]["interpretation_warning"]
    for interval in [*manifest["paired_intervals"].values(), *manifest["realistic"]["intervals"].values()]:
        assert interval["interpretation_warning"] == warning
    for filename in ("scorecard.md", "scorecard.html", "cost_latency.md", "examples.md"):
        content = (tmp_path / filename).read_text(encoding="utf-8")
        assert warning in content
        assert "Managed Compute asset" in content and "Managed Training ARM" in content
        assert SOURCE in content
        sources_section = content.split("<h2>Sources</h2>" if filename.endswith(".html") else "## Sources")[-1]
        assert SOURCE in sources_section
    for filename in ("scorecard.md", "scorecard.html"):
        content = (tmp_path / filename).read_text(encoding="utf-8")
        assert content.count(warning) >= len(manifest["paired_intervals"]) + 3
        assert "improvement" not in content
    for filename, digest in manifest["artifacts_sha256"].items():
        assert hashlib.sha256((tmp_path / filename).read_bytes()).hexdigest() == digest


def test_missing_local_pairing_provenance_is_rejected(tmp_path):
    config = cross_config()
    config["pairing_caveat"]["source"] = "missing-cross-serving-provenance.md"
    with pytest.raises(ValueError, match="source does not exist"):
        build_evidence(config, tmp_path)
