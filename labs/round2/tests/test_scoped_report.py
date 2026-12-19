"""Render measured and missing cells without rewriting historical evidence."""
import json

import pytest

from fsi_ft.evaluate import canonical_hash
from labs.round2 import scoped_report


def _save(root, name, value):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value), encoding="utf-8")
    return path


def _world(tmp_path):
    root = tmp_path
    historical_paths = []
    for pack, (metric, folder) in scoped_report.PACKS.items():
        path = root / folder / "scorecard.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join([
            f"| Model | Split | n | {metric} |", "|---|---|---|---|",
            "| base | test | 300 | 0.9459 |", "| base | realistic | 20 | 0.9223 |",
            "| tuned | test | 300 | 0.9597 |", "| tuned | realistic | 20 | 0.9628 |",
        ]), encoding="utf-8")
        manifest = _save(root, folder + "/manifest.json", {"pack": pack, "fixture": False})
        historical_paths.extend([path, manifest])
    old_hashes = {path: scoped_report.sha(path) for path in historical_paths}
    selection = {"status": "selected_for_measurement", "tracks": {}, "reports": {},
                 "a3_disposition": {"path": "evidence/round2/a3.json", "reason": "Bounded capture failed"}}
    for pack, (metric, _) in scoped_report.PACKS.items():
        rows = []
        for epoch in (1, 2, 3):
            for effort in ("medium", "high"):
                chosen = epoch == 1 and effort == ("medium" if pack == "a-extract" else "high")
                row = {"candidate_id": f"{pack}-e{epoch}-{effort}", "pack": pack,
                       "epochs": epoch, "learning_rate_multiplier": .3,
                       "request_options": {"reasoning_effort": effort, "max_completion_tokens": 8192},
                       "status": "not_evaluated" if pack == "a-extract" and epoch == 3 else "complete",
                       "validation_n": 200, "primary_value": .92,
                       "empty_n": 0, "invalid_n": 3 if pack == "a-extract" else 0, "request_error_n": 1,
                       "chosen_for_measurement": chosen}
                rows.append(row)
                if chosen:
                    selection["tracks"][pack[0]] = {**row, "gate_status": "failed" if pack == "a-extract" else "passed"}
        selection["reports"][pack] = {"runs": rows}
    selection["selection_sha256"] = canonical_hash(selection)
    selection_path = _save(root, "evidence/round2/o20-selection.json", selection)
    plan = {"task": "T78", "id": "fixture", "selection_ref": {"sha256": scoped_report.sha(selection_path)}}
    plan_path = _save(root, "evidence/round2/scoped/fixture/plan.json", plan)
    cells = []
    for pack, (metric, _) in scoped_report.PACKS.items():
        base, tuned = .7, .8 if pack == "a-extract" else .72
        cells.append({"pack": pack, "split": "sealed-v2", "metric": metric, "status": "measured",
                      "base": {"n": 100, metric: base, "empty_n": 0, "invalid_n": 2, "request_error_n": 2},
                      "round2": {"n": 100, metric: tuned, "empty_n": 0, "invalid_n": 3, "request_error_n": 1},
                      "comparison": {metric: {"n": 100, "confidence": .95, "n_resamples": 2000,
                          "difference": tuned - base, "ci_low": .01 if pack == "a-extract" else -.1, "ci_high": .2}}})
    cells.append({"pack": "b-code", "split": "test", "metric": "accuracy", "status": "unmeasured",
                  "available_roles": ["base"]})
    report = {"task": "T78", "plan_sha256": canonical_hash(plan), "cells": cells}
    report_path = _save(root, "evidence/round2/scoped/fixture/report.json", report)
    arguments = dict(root=root, report=report_path.relative_to(root), plan=plan_path.relative_to(root))
    return root, historical_paths, old_hashes, selection_path, plan_path, report, report_path, arguments


def test_measured_fixture_keeps_missing_results_and_failed_gates_explicit(tmp_path):
    root, historical_paths, old_hashes, selection_path, plan_path, report, report_path, arguments = _world(tmp_path)
    output = scoped_report.write(**arguments)
    text = output.read_text(encoding="utf-8")
    assert "exploratory: failed pre-registered validation invalid-output gate (3/200)" in text
    assert "0.9459 | 0.9597 | unmeasured | unmeasured | unmeasured | unmeasured" in text
    assert "only saved base capture available" in text
    assert "| Sealed v2 | 100 | unmeasured | unmeasured | 0.7000<br/>invalid 2.00%, empty 0.00% | 0.8000<br/>invalid 3.00%, empty 0.00%" in text
    assert "| Sealed v2 | 100 | unmeasured | unmeasured | 0.7000<br/>invalid 2.00%, empty 0.00% | 0.7200<br/>invalid 3.00%, empty 0.00% | +0.0200 [-0.1000, +0.2000] | no significant difference |" in text
    assert "| a-extract | 3 | medium | not_evaluated | unmeasured" in text
    assert "0/100 (0.00%) | 3/100 (3.00%) | 1/100 (1.00%)" in text
    assert "Direct paired round-2 minus round-1 statistics were not computed" in text
    assert text.index("## Learn") < text.index("## Do") and "```mermaid" in text
    assert text.count("**Do this:**") == text.count("**If it goes wrong:**") == 3
    assert "a-code` and `b-extract`" in text and "no auto-accept or review-time saving is claimed" in text
    assert old_hashes == {path: scoped_report.sha(path) for path in historical_paths}
    original_mtime = output.stat().st_mtime_ns
    assert scoped_report.write(**arguments) == output
    assert output.stat().st_mtime_ns == original_mtime
    report["cells"][0]["comparison"]["field_f1"]["difference"] = .9
    _save(root, report_path.relative_to(root), report)
    with pytest.raises(ValueError, match="point difference"):
        scoped_report.write(**arguments)
    assert output.read_text(encoding="utf-8") == text


def test_independent_plan_bundle_keeps_original_freezes_and_rejects_changes(tmp_path):
    root, _, _, selection_path, _, report, _, _ = _world(tmp_path)
    combined = scoped_report.read(selection_path)
    for pack in scoped_report.PACKS:
        chosen = combined["tracks"][pack[0]]
        chosen.update(model=f"fixture-{pack}", validation_file_sha256="a" * 64,
                      contract_sha256="b" * 64, rows_sha256="c" * 64, source_sha256="d" * 64,
                      exploratory=chosen["gate_status"] == "failed")
    combined["selection_sha256"] = canonical_hash({k: v for k, v in combined.items() if k != "selection_sha256"})
    _save(root, selection_path.relative_to(root), combined)
    components = []
    for pack in scoped_report.PACKS:
        selected = {**combined, "packs": [pack], "tracks": {pack[0]: combined["tracks"][pack[0]]},
                    "reports": {pack: combined["reports"][pack]}}
        selected["selection_sha256"] = canonical_hash({k: v for k, v in selected.items() if k != "selection_sha256"})
        selected_path = _save(root, f"evidence/round2/o20-{pack}-selection.json", selected)
        cells = [cell for cell in report["cells"] if cell["pack"] == pack]
        plan = {"task": "T78", "id": "fixture-" + pack, "packs": {pack: {}},
                "splits": [cell["split"] for cell in cells],
                "selection_ref": {"path": selected_path.relative_to(root).as_posix(), "sha256": scoped_report.sha(selected_path)}}
        plan_path = _save(root, f"evidence/round2/scoped/{pack}/plan.json", plan)
        report_path = _save(root, f"evidence/round2/scoped/{pack}/report.json",
                            {"task": "T78", "plan_sha256": canonical_hash(plan), "cells": cells})
        components.append({"plan": plan_path.relative_to(root).as_posix(), "report": report_path.relative_to(root).as_posix()})
    bundle = {"task": "T78", "selection": selection_path.relative_to(root).as_posix(), "components": components}
    bundle_path = _save(root, "evidence/round2/o20-report-bundle.json", bundle)
    _save(root, "evidence/round2/o20-approval.json", {"id": "Q64", "status": "answered", "answered_by": "copilot",
          "answer": "fallback not run under lead instruction O20; carried into round 3 (T83)"})
    arguments = {"root": root, "bundle": bundle_path.relative_to(root)}
    output = scoped_report.write(**arguments)
    text = output.read_text(encoding="utf-8")
    assert "This is a presentation merge only" in text and "No composite capture freeze was created" in text
    assert "fallback not run under lead instruction O20; carried into round 3 (T83)" in text
    assert "--bundle \"evidence/round2/o20-report-bundle.json\"" in text
    for component in components:
        assert canonical_hash(scoped_report.read(root / component["plan"])) in text
        assert component["plan"] in text and component["report"] in text
    bundle["components"].append(components[0])
    _save(root, bundle_path.relative_to(root), bundle)
    with pytest.raises(ValueError, match="overlapping"):
        scoped_report.write(**arguments)
    bundle["components"].pop()
    _save(root, bundle_path.relative_to(root), bundle)
    changed = scoped_report.read(root / components[0]["report"])
    changed["plan_sha256"] = "f" * 64
    _save(root, components[0]["report"], changed)
    with pytest.raises(ValueError, match="frozen O20 plan do not match"):
        scoped_report.write(**arguments)
    changed["plan_sha256"] = canonical_hash(scoped_report.read(root / components[0]["plan"]))
    _save(root, components[0]["report"], changed)
    changed["unexpected_edit"] = True
    _save(root, components[0]["report"], changed)
    with pytest.raises(ValueError, match="immutable reporting manifest"):
        scoped_report.write(**arguments)
    changed.pop("unexpected_edit")
    _save(root, components[0]["report"], changed)
    combined["tracks"]["a"]["request_options"]["max_completion_tokens"] = 4096
    combined["selection_sha256"] = canonical_hash({k: v for k, v in combined.items() if k != "selection_sha256"})
    _save(root, selection_path.relative_to(root), combined)
    with pytest.raises(ValueError, match="Combined selection differs"):
        scoped_report.write(**arguments)
    assert output.read_text(encoding="utf-8") == text


def test_q66_bundle_binds_strict_sensitivity_and_reports_primary_disagreement(tmp_path):
    from labs.round2 import scoped_sensitivity, o20_selection_record
    from labs.round2.tests.test_scoped_sensitivity import archive_world

    root, _, _, selection_path, _, old_report, _, _ = _world(tmp_path)
    a_plan, a_plan_path = archive_world(root)
    combined = scoped_report.read(selection_path)
    combined["packs"] = list(scoped_report.PACKS)
    for pack in scoped_report.PACKS:
        chosen = combined["tracks"][pack[0]]
        chosen.update(model=f"fixture-{pack}", validation_file_sha256="a" * 64,
                      contract_sha256="b" * 64, rows_sha256="c" * 64, source_sha256="d" * 64,
                      exploratory=chosen["gate_status"] == "failed")
    components = []
    for pack in scoped_report.PACKS:
        selected = {**combined, "packs": [pack], "tracks": {pack[0]: combined["tracks"][pack[0]]},
                    "reports": {pack: combined["reports"][pack]}}
        selected["selection_sha256"] = canonical_hash({k: v for k, v in selected.items() if k != "selection_sha256"})
        selected_path = _save(root, f"evidence/round2/o20-{pack}-selection.json", selected)
        plan = a_plan if pack == "a-extract" else {"task": "T78", "id": "fixture-b-code", "packs": {pack: {}},
                                                       "splits": ["sealed-v2", "test"]}
        plan["selection_ref"] = {"path": selected_path.relative_to(root).as_posix(), "sha256": scoped_report.sha(selected_path)}
        plan_path = _save(root, a_plan_path if pack == "a-extract" else "evidence/round2/scoped/b-code/plan.json", plan)
        if pack == "a-extract":
            # The fixture archives must bind the final original A plan hash.
            for role in ("base", "round2"):
                folder = root / f"evidence/round2/scoped/{plan['id']}/a-extract/{role}/realistic"
                result, raw = scoped_report.read(folder / "result.json"), scoped_report.read(folder / "raw.json")
                result["plan_sha256"] = canonical_hash(plan)
                for index, envelope in enumerate(raw):
                    envelope["contract"]["plan_sha256"] = canonical_hash(plan)
                    envelope["request_sha256"] = canonical_hash(envelope["contract"])
                    envelope["response"]["sample_id"] = envelope["request_sha256"]
                    envelope["response_sha256"] = canonical_hash(envelope["response"])
                    result["rows"][index]["samples"][0] = envelope["response"]
                result["rows_sha256"], result["raw_sha256"] = canonical_hash(result["rows"]), canonical_hash(raw)
                _save(root, (folder / "result.json").relative_to(root), result)
                _save(root, (folder / "raw.json").relative_to(root), raw)
            strict_path = root / "evidence/round2/strict.json"
            strict = scoped_sensitivity.write(a_plan_path, strict_path.relative_to(root), root=root)
            secondary = strict["cells"][0]
            cell = {"pack": pack, "split": "realistic", "metric": "field_f1", "status": "measured",
                    **secondary["primary"]}
            cells = [cell]
        else:
            cells = [cell for cell in old_report["cells"] if cell["pack"] == pack]
        report_path = _save(root, f"evidence/round2/scoped/{pack}/report.json",
                            {"task": "T78", "plan_sha256": canonical_hash(plan), "cells": cells})
        components.append({"plan": plan_path.relative_to(root).as_posix(), "report": report_path.relative_to(root).as_posix()})
    combined["selection_sha256"] = canonical_hash({k: v for k, v in combined.items() if k != "selection_sha256"})
    clarification_path = root / "evidence/round2/o20-metric-clarification.json"
    note = o20_selection_record.clarification(root, clarification_path.relative_to(root).as_posix(), scoped_report.sha(clarification_path))
    _save(root, selection_path.relative_to(root), o20_selection_record.annotate(combined, note))
    bundle = {"task": "T78", "selection": selection_path.relative_to(root).as_posix(), "components": components,
              "sensitivity_ref": {"path": strict_path.relative_to(root).as_posix(), "sha256": scoped_report.sha(strict_path)}}
    bundle_path = _save(root, "evidence/round2/q66-report-bundle.json", bundle)
    output = scoped_report.write(root=root, bundle=bundle_path.relative_to(root))
    text = output.read_text(encoding="utf-8")
    assert "Secondary sensitivity: strict extraction field F1" in text
    assert "**DISAGREES with primary in sign**" in text
    assert "| Realistic | 20 | 0.5000<br/>invalid 0.00%, empty 0.00% | 0.0000<br/>invalid 100.00%, empty 5.00% | -0.5000 [-0.5000, -0.5000]" in text
    assert "percentages beside current scores describe current captures, not the copied round-1 scores" in text
    assert "every original asserted field is a false positive" in text
    assert "Q66 is pending" not in text and "never used for selection" in text
    assert "20/20 (100.00%)" in text and "1/20 (5.00%)" in text
    manifest = scoped_report.read(output.parent / "q66-report-bundle.manifest.json")
    assert manifest["inputs"][strict_path.relative_to(root).as_posix()] == scoped_report.sha(strict_path)
    assert manifest["inputs"][clarification_path.relative_to(root).as_posix()] == scoped_report.sha(clarification_path)
    bundle["sensitivity_ref"]["sha256"] = "f" * 64
    _save(root, bundle_path.relative_to(root), bundle)
    with pytest.raises(ValueError, match="Sensitivity reference file hash changed"):
        scoped_report.write(root=root, bundle=bundle_path.relative_to(root))
    bundle.pop("sensitivity_ref")
    _save(root, bundle_path.relative_to(root), bundle)
    with pytest.raises(ValueError, match="Q66 requires strict"):
        scoped_report.write(root=root, bundle=bundle_path.relative_to(root))


def test_single_pair_mode_cannot_omit_q66_strict_measurement(tmp_path):
    root, _, _, _, _, _, _, arguments = _world(tmp_path)
    _save(root, "evidence/round2/o20-metric-clarification.json", {
        "id": "Q66", "task": "T78", "status": "answered", "answered_by": "copilot",
        "answer": "Confirmed. It does not change the frozen pre-registered field F1 scorer. Secondary is never used for selection."})
    with pytest.raises(ValueError, match="Q66 requires a presentation bundle"):
        scoped_report.write(**arguments)
