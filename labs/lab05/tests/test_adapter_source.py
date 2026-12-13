"""Offline checks for the read-only adapter-source check."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_adapter_source as cas  # noqa: E402

BASE = "azureml://registries/azure-huggingface/models/openai--gpt-oss-120b/versions/7"
MC = {"format": "ManagedCompute", "base_model_asset_id": BASE,
      "source_model_id": "azureai://accounts/acct-x/projects/proj-y/models/m-10/versions/1"}


def job(job_id, status, model="gpt-oss-120b", output=None, created=1):
    return {"id": job_id, "model": model, "status": status, "fine_tuned_model": output, "created_at": created,
            "finished_at": created + 1, "method": {"type": "reinforcement"},
            "metadata": {"deployment_options": [MC, {"format": "Serverless"}]}}


def model(name, weight="LoRA", base=BASE, created="2026-12-11T17:11:02Z"):
    return {"name": name, "version": "1", "weightType": weight, "systemManaged": True, "managedBy": "FineTuning",
            "derivedModelInformation": {"baseModel": base}, "tags": {"session": "s"}, "blobUri": "https://secret",
            "systemData": {"createdAt": created, "createdBy": "00000000-0000-0000-0000-000000000000"},
            "loraConfig": {"rank": 32}}


def template(name, enabled):
    lora = {} if enabled is None else {"lora": {"enabled": enabled}}
    return cas.summarize_template(name, {"properties": {"version": "15", "acceleratorMaps": [], **lora}})


def test_job_summary_keeps_the_base_model_and_hides_scope_names():
    rows = cas.summarize_jobs([job("b", "cancelled", created=2), job("x", "succeeded", model="gpt-oss-20b"),
                               job("a", "failed", created=1)])
    assert [r["id"] for r in rows] == ["a", "b"]
    assert rows[0]["managed_compute_base"] == [BASE]
    assert rows[0]["managed_compute_source"] == ["azureai://accounts/[REDACTED]/projects/[REDACTED]/models/m-10/versions/1"]


def test_model_summary_keeps_lora_on_the_base_and_drops_blob_and_creator():
    rows = cas.summarize_models([model("m-10"), model("full", weight="Full"),
                                 model("other", base="azureml://registries/r/models/other/versions/1")])
    assert [r["name"] for r in rows] == ["m-10"]
    assert "https://secret" not in str(rows) and "00000000" not in str(rows)


def test_registered_adapter_without_lora_template_cannot_be_served():
    result = cas.verdict({"project": cas.summarize_jobs([job("a", "cancelled")])},
                         cas.summarize_models([model("m-10")]), [template("t1", False), template("t2", False)])
    assert result["completed_fine_tuned_models"] == []
    assert result["registered_lora_adapters"] == ["m-10"]
    assert result["lora_enabled_templates"] == [] and result["adapter_deployment_possible"] is False


def test_lora_template_and_registered_adapter_can_be_served():
    result = cas.verdict({}, cas.summarize_models([model("m-10")]), [template("t1", False), template("t2", True)])
    assert result["lora_enabled_templates"] == ["t2"] and result["adapter_deployment_possible"] is True


def test_missing_flag_or_failed_read_is_unknown_not_false():
    adapters = cas.summarize_models([model("m-10")])
    assert cas.verdict({}, adapters, [template("t1", None)])["adapter_deployment_possible"] is None
    assert cas.verdict({}, None, [template("t1", True)])["adapter_deployment_possible"] is None
    assert cas.verdict({}, adapters, None)["adapter_deployment_possible"] is None
    assert cas.verdict({}, [], None)["completed_fine_tuned_models"] is None
