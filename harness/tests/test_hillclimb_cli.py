from unittest.mock import Mock

import pytest

from fsi_ft.__main__ import main, parser
from fsi_ft.config import Settings


@pytest.mark.parametrize("technique", ["sft", "rft"])
@pytest.mark.parametrize("flags", [[], ["--execute"], ["--approve-billable"]])
def test_training_guard_precedes_settings_auth_upload_and_submission(monkeypatch, capsys, technique, flags):
    load = Mock(side_effect=AssertionError("Settings/auth must not run before G7"))
    monkeypatch.setattr(Settings, "load", load)
    args = [technique, "submit", "--training-file", "missing.jsonl"]
    if technique == "rft":
        args += ["--model", "model", "--grader", "missing-grader.json"]
    assert main(args + flags) == 2
    assert "--execute --approve-billable" in capsys.readouterr().err
    load.assert_not_called()


def test_hillclimb_cli_is_offline(monkeypatch, tmp_path):
    import fsi_ft.hillclimb as hc
    evaluate = Mock(return_value={"attempt": {"decision": "hold"}})
    monkeypatch.setattr(hc, "evaluate_attempt", evaluate)
    monkeypatch.setattr(Settings, "load", Mock(side_effect=AssertionError("No settings/auth for offline command")))
    assert main(["hillclimb", "--config", "attempt.json", "--output", str(tmp_path)]) == 0
    evaluate.assert_called_once_with("attempt.json", str(tmp_path), root=".")


def test_both_billable_flags_parse_explicitly():
    args = parser().parse_args(["sft", "submit", "--training-file", "train.jsonl", "--execute", "--approve-billable"])
    assert args.execute is True and args.approve_billable is True


def test_baseline_stage_is_offline_and_needs_no_candidate(monkeypatch, tmp_path):
    import fsi_ft.hillclimb as hc
    baseline = Mock(return_value={"decision": "baseline"})
    monkeypatch.setattr(hc, "evaluate_baseline", baseline)
    monkeypatch.setattr(Settings, "load", Mock(side_effect=AssertionError("No cloud settings")))
    assert main(["hillclimb", "--stage", "baseline", "--config", "baseline.json", "--output", str(tmp_path)]) == 0
    baseline.assert_called_once_with("baseline.json", str(tmp_path), root=".")


def test_policy_freeze_cli_is_offline(monkeypatch, tmp_path):
    import fsi_ft.splits as splits
    config = tmp_path / "policy.json"
    config.write_text('{"metric":"accuracy"}', encoding="utf-8")
    freeze = Mock(return_value={"policy_sha256": "a" * 64})
    monkeypatch.setattr(splits, "freeze_evaluation_policy", freeze)
    monkeypatch.setattr(Settings, "load", Mock(side_effect=AssertionError("No cloud settings")))
    assert main(["hillclimb-policy", "--contract", "contract.json", "--config", str(config), "--output", str(tmp_path)]) == 0
    freeze.assert_called_once_with("contract.json", root=".", output=str(tmp_path), policy={"metric": "accuracy"})
