"""Rebuild deterministic offline fixture inputs. This script never calls a model."""
from pathlib import Path
import json
from fsi_ft.evaluate import canonical_hash, metrics_for_rows, summarize_telemetry

HERE = Path(__file__).parent
LABELS = ["card", "transfer", "balance"]
PROMPT = "Return exactly one intent: card, transfer, balance."
PRICES = json.loads((HERE.parents[2] / "prices.json").read_text(encoding="utf-8"))["prices"]


def make_run(tuned=False, realistic=False, comparator=False):
    records = [{"id": f"{'realistic' if realistic else 'fixture'}-{i:02d}",
                "input": f"Authored {'realistic-style' if realistic else 'simple'} test query {i}: {LABELS[i % 3]}.",
                "gold": LABELS[i % 3]} for i in range(12)]
    rows = []
    for i, record in enumerate(records):
        if realistic:
            correct = i >= (5 if tuned else 6)
        else:
            correct = i != 7 if tuned else i >= 7
        if comparator:
            correct = i >= 3
        rows.append({**record, "prediction": record["gold"] if correct else LABELS[(i + 1) % 3],
                     "latency_seconds": round(.15 + i * .015 + (.02 if tuned else .05), 3),
                     "prompt_tokens": 30 if tuned else 50, "completion_tokens": 2, "total_tokens": 32 if tuned else 52,
                     "request_id": None})
    run = {"schema_version": 1, "created_at": "2026-12-10T00:00:00+00:00",
           "deployment": "fixture-tuned" if tuned else "fixture-comparator" if comparator else "fixture-base",
           "model_id": "fixture-model-ft" if tuned else "fixture-comparator" if comparator else "fixture-model",
           "model_version": "fixture-v1", "base_model_id": "fixture-comparator" if comparator else "fixture-model",
           "base_model_version": "fixture-v1", "kind": "classification",
           "dataset_type": "realistic fixture, not human gold" if realistic else "synthetic",
           "test_set_sha256": canonical_hash(records), "prompt_sha256": canonical_hash(PROMPT), "prompt": PROMPT,
           "labels": LABELS, "fields": [], "inference_options": {"temperature": 0}, "rows": rows}
    run["metrics"] = metrics_for_rows(rows, "classification", labels=LABELS)
    run["telemetry"] = summarize_telemetry(rows, PRICES["fixture-tuned" if tuned else "fixture-base"],
                                            hosting_hours=1 if tuned else 0, amortization_items=10000)
    return run


if __name__ == "__main__":
    for name, kwargs in {"base": {}, "tuned": {"tuned": True}, "comparator": {"comparator": True},
                         "realistic_base": {"realistic": True}, "realistic_tuned": {"realistic": True, "tuned": True}}.items():
        (HERE / f"{name}.json").write_text(json.dumps(make_run(**kwargs), indent=2) + "\n", encoding="utf-8")
