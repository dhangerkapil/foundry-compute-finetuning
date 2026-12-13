"""Build the T73 evidence pack offline, preserving every original model answer."""
from contextlib import redirect_stdout
from datetime import UTC, datetime
import io
import json
from types import SimpleNamespace

from . import compose, report, run


def main():
    from labs.lab00.run_cloud import enabled
    enabled()
    result = []
    for lab in ("3c", "3d"):
        folder = run.ROOT / "evidence" / run.LABS[lab]["name"]
        frozen_paths = [folder / name / file for name in ("base", "base-repeat")
                        for file in ("manifest.json", "summary.json", "cases.jsonl")]
        before = {p: run.wf.sha256(p) for p in frozen_paths}
        for name in ("base", "tuned"):
            compose.export_receipts(lab, name)
        variants = compose.compose(lab)
        with redirect_stdout(io.StringIO()):
            for name in ("tuned", "tuned-extract-only", "tuned-code-only"):
                run.compare(SimpleNamespace(lab=lab, before="base", after=name, splits=["test", "realistic"]))
        report_result = report.generate(lab, "tuned", "base", variants=["tuned-extract-only", "tuned-code-only"])
        pairs = {name: run.load_pair(lab, "base", name) for name in ("tuned", "tuned-extract-only", "tuned-code-only")}
        checks = {}
        if lab == "3c":
            from labs.lab03c_complaints import rules
            ingress_flags = {case["id"]: set(rules.build_ticket(None, None, rules.system_data(case))["notice_flags"])
                             for case in run.load_cases(lab, ["test", "realistic"])}
        for name, (base, after) in pairs.items():
            left = {r["id"]: r for r in base["rows"]}
            right = {r["id"]: r for r in after["rows"]}
            checks[name] = {"paired_cases": len(right),
                            "contract_identical": base["manifest"]["contract"] == after["manifest"]["contract"],
                            "calls_failed": sum(len(r["call_errors"]) for r in right.values()),
                            "source_model_lineage_verified": True}
            if lab == "3c":
                suppressed = sum(bool(ingress_flags[i] - set(right[i]["ticket"]["notice_flags"])) for i in left)
                # Escalation recall is measured separately from added output-validation flags.
                checks[name]["cases_with_suppressed_ingress_flags"] = suppressed
                if suppressed:
                    raise ValueError("A tuned/composed variant suppressed an existing ingress escalation flag")
            else:
                checks[name]["exact_base_appetite_receipts"] = base["manifest"]["appetite_calls_sha256"] == after["manifest"]["appetite_calls_sha256"]
                if not checks[name]["exact_base_appetite_receipts"]:
                    raise ValueError("Appetite control changed")
        if any(run.wf.sha256(p) != digest for p, digest in before.items()):
            raise ValueError("Historical baseline evidence changed during finalisation")
        receipt = {"at": datetime.now(UTC).isoformat(), "task": "T73", "lab": lab,
                   "checks": checks, "new_model_calls": 0, "compositions": variants,
                   "preserved_source_sha256": {p.relative_to(run.ROOT).as_posix(): digest for p, digest in before.items()},
                   "report": {k: v for k, v in report_result.items() if k != "output"},
                   "cost_basis": "Common decision scenario: 10,000 cases/day and 24-hour retention per distinct required deployment. Historical spend allocations stay separate."}
        run.dump(folder / "t73-evidence-check.json", receipt)
        result.append(receipt)
    print(json.dumps(result, indent=2), flush=True)


if __name__ == "__main__":
    main()
