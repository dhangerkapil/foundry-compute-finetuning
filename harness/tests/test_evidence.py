from copy import deepcopy
import hashlib
import json
from pathlib import Path

import pytest

from fsi_ft.evidence import build_evidence

FIXTURE = Path(__file__).parent / "fixtures" / "evidence"


def config_objects():
    config = json.loads((FIXTURE / "config.json").read_text(encoding="utf-8"))
    for key in ("base", "tuned"):
        config[key] = json.loads((FIXTURE / config[key]).read_text(encoding="utf-8"))
    config["comparators"] = []
    config.pop("realistic")
    config["bootstrap_resamples"] = 100
    return config


def test_fixture_pack_has_every_required_artifact_and_authentic_hashes(tmp_path):
    manifest = build_evidence(FIXTURE / "config.json", tmp_path)
    for name in ("scorecard.md", "scorecard.html", "examples.md", "training.png", "cost_latency.md", "manifest.json"):
        assert (tmp_path / name).is_file()
    assert manifest["n"] == 12
    assert manifest["examples"] == {"wins_available": 7, "other_cases_available": 5}
    assert manifest["realistic"]["n"] == 12
    assert manifest["fixture"]
    assert "FIXTURE ONLY" in (tmp_path / "scorecard.md").read_text(encoding="utf-8")
    assert "Realistic set" in (tmp_path / "scorecard.html").read_text(encoding="utf-8")
    cost_text = (tmp_path / "cost_latency.md").read_text(encoding="utf-8")
    cost_table = cost_text.split("## Rate assumptions")[0]
    assert all(f"| {role} |" in cost_table for role in ("base", "comparator_1", "tuned"))
    assert "rate source:" not in cost_table
    for name, digest in manifest["artifacts_sha256"].items():
        assert hashlib.sha256((tmp_path / name).read_bytes()).hexdigest() == digest
    assert manifest["paired_intervals"]["accuracy"]["ci_low"] > 0


@pytest.mark.parametrize("mutation", ["inputs", "prompt", "lineage", "version", "inference"])
def test_mismatched_comparisons_are_rejected(tmp_path, mutation):
    config = config_objects()
    tuned = config["tuned"]
    if mutation == "inputs":
        tuned["rows"][0]["gold"] = "balance"
    elif mutation == "prompt":
        tuned["prompt"] += " changed"
    elif mutation == "lineage":
        tuned["base_model_id"] = "another-model"
    elif mutation == "version":
        tuned["base_model_version"] = "another-version"
    else:
        tuned["inference_options"] = {"temperature": .5}
    with pytest.raises(ValueError):
        build_evidence(config, tmp_path)


def test_synthetic_nonfixture_results_require_reality_check(tmp_path):
    config = config_objects()
    config["fixture"] = False
    with pytest.raises(ValueError, match="realistic"):
        build_evidence(config, tmp_path)


@pytest.mark.parametrize("dataset_type", [None, "", "unspecified", "made-up-type"])
def test_nonfixture_requires_explicit_dataset_provenance(tmp_path, dataset_type):
    config = config_objects()
    config["fixture"] = False
    for tag in ("base", "tuned"):
        if dataset_type is None:
            config[tag].pop("dataset_type")
        else:
            config[tag]["dataset_type"] = dataset_type
    with pytest.raises(ValueError, match="dataset_type"):
        build_evidence(config, tmp_path)


def test_base_and_tuned_dataset_types_must_match_even_for_fixtures(tmp_path):
    config = config_objects()
    config["tuned"]["dataset_type"] = "benchmark"
    with pytest.raises(ValueError, match="same dataset_type"):
        build_evidence(config, tmp_path)


def test_zero_difference_is_not_reported_as_improvement(tmp_path):
    config = config_objects()
    for before, after in zip(config["base"]["rows"], config["tuned"]["rows"]):
        after["prediction"] = before["prediction"]
    manifest = build_evidence(config, tmp_path)
    assert manifest["paired_intervals"]["accuracy"]["conclusion"] == "no significant difference"
    assert manifest["paired_intervals"]["accuracy"]["ci_low"] == 0
    assert "cannot be fabricated" in (tmp_path / "examples.md").read_text(encoding="utf-8")
