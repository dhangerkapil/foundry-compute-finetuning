"""The frozen 3B joint rows: a fresh build gives the same bytes, counts and exclusions."""
import json

from labs.lab03_agents import joint_rows


def test_frozen_rows_equal_a_fresh_build_and_keep_the_contract():
    files, contract = joint_rows.make()
    written = json.loads((joint_rows.OUT / "contract.json").read_text(encoding="utf-8"))
    assert written == contract
    for name, data in files.items():
        assert (joint_rows.OUT / name).read_bytes() == data
    for split, count in joint_rows.COUNTS.items():
        meta = [json.loads(line) for line in files[f"{split}.meta.jsonl"].decode("utf-8").splitlines()]
        assert len(meta) == count and len({m["id"] for m in meta}) == count
        assert not {m["code_target"]["code"][0] for m in meta} & joint_rows.joint.REJECTED_PRIMARY
        assert all(m["meta"]["primary_code"] == m["code_target"]["code"][0] for m in meta)
    assert contract["isolation"]["overlaps"] == 0 and len(contract["isolation"]["checked_files"]) == 22



def test_the_full_verify_checks_the_whole_contract_not_only_the_row_bytes(tmp_path, monkeypatch):
    import shutil

    import pytest

    from labs.lab03_agents import joint_verify
    built = joint_rows.make()
    monkeypatch.setattr(joint_rows, "make", lambda: built)
    for path in joint_rows.OUT.iterdir():
        shutil.copyfile(path, tmp_path / path.name)
    monkeypatch.setattr(joint_rows, "OUT", tmp_path)
    assert joint_verify.main()["files"] == 4                     # the committed contract passes
    frozen = json.loads((tmp_path / "contract.json").read_text(encoding="utf-8"))
    for change in ({"source_sha256": {"invented/source.py": "0" * 64}}, {"counts": {"optimizer": 0, "development": 0}},
                   {"excluded_primary_codes": []}, {"contract_sha256": "0" * 64}):
        (tmp_path / "contract.json").write_text(json.dumps({**frozen, **change}), encoding="utf-8")
        with pytest.raises(SystemExit, match="contract"):
            joint_verify.main()
        joint_rows.main(["verify"])                              # the frozen command alone misses each change
