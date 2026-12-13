"""Prove cached same-model baseline rows still match the frozen RFT task."""
from fsi_ft.artifacts import read_json, resolve_json, json_exists, content_sha256, compress_json
from datetime import UTC, datetime
import hashlib
import json
from pathlib import Path

from labs.lab02.preview_rft import GRADER_SOURCE, prepare

ROOT = Path(__file__).resolve().parents[2]


def read(path):
    return read_json(path)


def main():
    prepared = ROOT / "outputs/lab02/preview/prepared/trackA"
    manifest = prepare(prepared)
    scope = {}
    exec(GRADER_SOURCE, scope)
    grade = scope["grade"]
    result = {"at": datetime.now(UTC).isoformat(), "status": "passed", "cloud_calls": 0,
              "prepared_manifest_sha256": hashlib.sha256((prepared / "manifest.json").read_bytes()).hexdigest(),
              "models": {}}
    for key in ("oss120b", "tuned"):
        path = ROOT / f"evidence/lab02/trackA/runs/{key}.json"
        run = read(path)
        assert run["complete"] is True
        pack = ROOT / "data/packs/a-code"
        for name, digest in run["contract"]["frozen_hashes"].items():
            assert hashlib.sha256((pack / name).read_bytes()).hexdigest() == digest, name
        metrics = {}
        for split, count in (("val", 100), ("test", 300), ("realistic", 20)):
            data = [json.loads(line) for line in (pack / f"{split}.jsonl").read_text(encoding="utf-8").splitlines()]
            meta = [json.loads(line) for line in (pack / f"{split}.meta.jsonl").read_text(encoding="utf-8").splitlines()]
            saved = [r for r in run["rows"] if r["split"] == split]
            assert len(saved) == len(data) == len(meta) == count
            correct = 0
            for row, source, metadata in zip(saved, data, meta):
                assert row["id"] == metadata["id"]
                assert row["messages"] == source["messages"][:-1]
                assert row["gold"] == json.loads(source["messages"][-1]["content"])
                correct += grade({"output_text": row["output"]}, {"reference_code": row["gold"]["code"]})
            metrics[split] = {"rows": count, "exact_code_correct": correct, "exact_code_accuracy": correct / count,
                              "prompt_messages_equal": True, "source_sha256": hashlib.sha256((pack / f"{split}.jsonl").read_bytes()).hexdigest()}
        result["models"][key] = {"source": resolve_json(path).relative_to(ROOT).as_posix(),
                                  "sha256": content_sha256(path),
                                  "model": run["contract"]["model_id"], "version": run["contract"]["model_version"],
                                  "role": "same-model serverless baseline" if key == "oss120b" else "cross-model SFT comparator",
                                  "metrics": metrics}
    out = ROOT / "evidence/lab02/preview/baseline-reuse.json"
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    for name in ("manifest.json", "grader.json"):
        (out.parent / ("prepared-" + name)).write_bytes((prepared / name).read_bytes())
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
