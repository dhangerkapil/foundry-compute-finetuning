"""Build and check the T79 replay bundle (evidence/lab04/t79/replay/).

For each run it keeps the task rows the run uploaded (hash-checked against
the run's preparation.json) and the service's own answers per step, read
once from the eval the service links to the job (read-only; files already
saved are kept). It then replays regrade_steps.py and missed_defects.py
with --offline in a child process that cannot import a client, sockets,
subprocess or git, and checks that every committed report rebuilds equal in
every field except "at". Committed reports are never written.

MAI base outputs are evaluation evidence only, never training data (O1 rule 6).

    replay_bundle.py --runs probe1,probe2,probe3,probe4
"""
import argparse
import hashlib
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "harness"))
import repo_grader  # noqa: E402
from regrade_steps import (EVIDENCE, LOCAL, PACK, REPLAY, fetch_outputs, load_outputs, pack_text,  # noqa: E402
                           save_outputs, sha256, step_file)

# The pack each run uploaded. probe1's committed reports carry the label
# 2c72653, a later build; the rows it uploaded are the cd280fb build (Q61).
SOURCES = {"probe1": ("cd280fb", "rebuild"), "probe2": ("1a0d055", "show"), "probe3": ("f657394", "show"),
           "probe4": ("5eda2dc", "show"), "main1": ("2731c3f", "show"), "main2": ("2731c3f", "show")}
CODE = ["repo_grader.py", "build_pack.py", "regrade_steps.py", "missed_defects.py", "replay_bundle.py"]
BLOCKED = ["subprocess", "socket", "ssl", "openai", "azure", "httpx", "requests", "fsi_ft"]
NOTE = "MAI base outputs: evaluation evidence only, never training data (O1 rule 6)"


def lf_sha(path):
    """SHA-256 with CRLF folded to LF, so a checkout's line-ending setting does not change it."""
    return sha256(path.read_bytes().replace(b"\r\n", b"\n"))


def codebases_sha():
    base = HERE / "codebases"
    files = sorted(p for p in base.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    lines = "".join(p.relative_to(base).as_posix() + " " + lf_sha(p) + "\n" for p in files)
    return sha256(lines.encode("utf-8")), len(files)


def rebuild(commit, name):
    """Run build_pack.py from <commit> in a temporary copy and return the split's bytes."""
    tar = subprocess.run(["git", "-c", "core.autocrlf=false", "archive", commit, "labs/lab04/r2"],
                         capture_output=True, check=True, cwd=ROOT).stdout
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(fileobj=io.BytesIO(tar)) as archive:
            archive.extractall(tmp, filter="data")
        subprocess.run([sys.executable, "-I", str(Path(tmp) / "labs/lab04/r2/build_pack.py")], check=True,
                       cwd=tmp, capture_output=True)
        return (Path(tmp) / PACK / name).read_bytes()


def reports(run):
    out = []
    regrade = EVIDENCE / run / "regrade.json"
    if regrade.exists():
        value = json.loads(regrade.read_text(encoding="utf-8"))
        names = list(value["steps"])
        first = min(step_no(n) for n in names)
        steps = ",".join("first" if step_no(n) == first else "last" for n in names)
        out.append({"script": "regrade_steps.py", "report": "regrade.json", "label": value["pack_commit"],
                    "split": value["split"], "steps": names,
                    "args": ["--run", run, "--split", value["split"], "--steps", steps]})
    missed = EVIDENCE / run / "missed-defects.json"
    if missed.exists():
        value = json.loads(missed.read_text(encoding="utf-8"))
        out.append({"script": "missed_defects.py", "report": "missed-defects.json", "label": value["pack_commit"],
                    "split": "validation", "steps": ["Step 0"], "args": ["--run", run]})
    return out


def step_no(name):
    return int(name.split()[-1])


def same_run(saved, selected):
    """True when every saved answer row names the selected (eval, run)."""
    return bool(saved) and all((o.get("eval_id"), o.get("run_id")) == selected for o in saved)


def build(run, client_box):
    folder = EVIDENCE / run
    prep = json.loads((folder / "preparation.json").read_text(encoding="utf-8"))
    per_task = json.loads((folder / "per-task.json").read_text(encoding="utf-8"))
    commit, method = SOURCES[run]
    source = prep["validation_source"]
    bundle = REPLAY / run
    bundle.mkdir(parents=True, exist_ok=True)
    if not (bundle / source).exists():
        raw = rebuild(commit, source) if method == "rebuild" else pack_text(source.removesuffix(".jsonl"), commit)
        if sha256(raw) != prep["pack_files"][source]:
            raise SystemExit(run + ": rows from " + commit + " do not match preparation.json")
        (bundle / source).write_bytes(raw)
    raw = (bundle / source).read_bytes()
    rows = {json.loads(line)["id"]: line for line in raw.decode("utf-8").splitlines()}
    todo = reports(run)
    labels = sorted({r["label"] for r in todo})
    label_check = None
    if method == "rebuild" and labels and labels[0] != commit:
        # The committed label names another build: check the uploaded rows are byte-identical there.
        other = pack_text(source.removesuffix(".jsonl"), labels[0]).decode("utf-8").splitlines()
        other = {json.loads(line)["id"]: line for line in other}
        label_check = {"label": labels[0], "ids_present": all(i in other for i in rows),
                       "rows_identical": all(other.get(i) == line for i, line in rows.items())}
    steps = sorted({s for r in todo for s in r["steps"]}, key=step_no)
    outputs = {}
    for name in steps:
        selected = (per_task["eval"], per_task["steps"][name]["run_id"])
        path = bundle / step_file(name)
        if path.exists() and not same_run(load_outputs(bundle, name), selected):
            # Saved from another eval run (for example an earlier attempt's
            # "Step N"): keep it under its own run ID and fetch the selected run.
            old = load_outputs(bundle, name)[0]["run_id"]
            path.replace(bundle / (path.stem + "." + str(old) + path.suffix))
        if not path.exists():
            if client_box.get("client") is None:
                from fsi_ft.config import Settings
                import run_r2
                client_box["cm"] = run_r2.clients(Settings.load())
                client_box["client"] = client_box["cm"].__enter__()
            save_outputs(run, name, fetch_outputs(client_box["client"], *selected))
        saved = load_outputs(bundle, name)
        expected = {(i["task_id"], i["score"]) for i in per_task["steps"][name]["items"]}
        got = {(o["task_id"], o["service_score"]) for o in saved}
        outputs[step_file(name)] = {"sha256": sha256(path.read_bytes()), "items": len(saved),
                                    "eval_id": selected[0], "run_id": selected[1],
                                    "rows_name_selected_run": same_run(saved, selected),
                                    "matches_per_task_json": (expected == got and len(saved) == len(expected)
                                                              and same_run(saved, selected))}
    entry = {"job": per_task["job"], "eval": per_task["eval"], "source_commit": commit,
             "source_method": ("build_pack.py from " + commit + " run in a temporary copy" if method == "rebuild"
                               else "git show " + commit + ":" + PACK + source),
             "rows_file": source, "rows_sha256": sha256(raw), "preparation_sha256": prep["pack_files"][source],
             "rows_match_preparation": sha256(raw) == prep["pack_files"][source], "rows": len(rows),
             "report_pack_commit": labels[0] if len(labels) == 1 else labels, "outputs": outputs,
             "replay_commands": [" ".join([".venv/Scripts/python.exe", "labs/lab04/r2/" + r["script"]] + r["args"]
                                          + ["--offline", "evidence/lab04/t79/replay/" + run,
                                             "--out", "outputs/lab04-r2/replay/" + run + "/" + r["report"]])
                                 for r in todo]}
    if label_check:
        entry["label_rows_check"] = label_check
    return entry, todo


def replay(run, todo):
    """Rebuild each committed report offline in a child process and compare."""
    results = []
    for r in todo:
        committed = EVIDENCE / run / r["report"]
        before = sha256(committed.read_bytes())
        out = LOCAL / run / r["report"]
        argv = [str(HERE / r["script"])] + r["args"] + ["--offline", str(REPLAY / run), "--out", str(out)]
        code = ("import sys, runpy\nfor m in " + repr(BLOCKED) + ":\n    sys.modules[m] = None\n"
                "sys.argv = " + repr(argv) + "\nrunpy.run_path(sys.argv[0], run_name='__main__')\n")
        child = subprocess.run([sys.executable, "-I", "-c", code], cwd=ROOT, capture_output=True, text=True)
        entry = {"run": run, "report": "evidence/lab04/t79/" + run + "/" + r["report"], "exit_code": child.returncode}
        if child.returncode == 0:
            old = json.loads(committed.read_text(encoding="utf-8"))
            new = json.loads(out.read_text(encoding="utf-8"))
            old.pop("at"), new.pop("at")
            diff = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
            entry.update({"equal_except_at": old == new, "fields_differing": diff})
            mismatches = [m for s in new.get("steps", {}).values() for m in s["mismatches"]]
            if "steps" in new:
                entry["mismatches"] = mismatches
        else:
            entry["stderr_tail"] = child.stderr[-800:]
        entry["committed_unchanged"] = sha256(committed.read_bytes()) == before
        results.append(entry)
    return results


def confidentiality(paths):
    sys.path.insert(0, str(ROOT / "scripts"))
    import customer_copy
    identifiers = customer_copy.private_identifiers(ROOT)
    exceptions, failures = [], []
    for path in paths:
        relative = path.relative_to(ROOT).as_posix()
        try:
            exceptions.extend(customer_copy.confidentiality_check(relative, path.read_bytes(), identifiers))
        except ValueError as exc:
            failures.append(str(exc))
    return {"check": "scripts/customer_copy.py confidentiality_check", "files_checked": len(paths),
            "identifiers_loaded": len(identifiers), "exceptions": exceptions, "failures": failures,
            "passed": not failures}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", default="probe1,probe2,probe3,probe4")
    args = parser.parse_args()
    os.chdir(ROOT)
    path = REPLAY / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"runs": {}}
    check_path = REPLAY / "replay-check.json"
    check = json.loads(check_path.read_text(encoding="utf-8")) if check_path.exists() else {"runs": {}}
    client_box = {}
    todo = {}
    try:
        for run in args.runs.split(","):
            manifest["runs"][run], todo[run] = build(run, client_box)
    finally:
        if client_box.get("cm") is not None:
            client_box["cm"].__exit__(None, None, None)
    # The manifest is written before the replay: the offline path reads its report_pack_commit.
    shas, count = codebases_sha()
    manifest.update({"note": NOTE, "grader_revision": repo_grader.GRADER_REVISION,
                     "code_sha256_lf": {name: lf_sha(HERE / name) for name in CODE},
                     "codebases_sha256_lf": shas, "codebases_files": count,
                     "hashing": "code and codebases hashed with CRLF folded to LF; rows and outputs raw bytes"})
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    for run in args.runs.split(","):
        check["runs"][run] = replay(run, todo[run])
    results = [e for v in check["runs"].values() for e in v]
    check.update({"at": datetime.now(UTC).isoformat(timespec="seconds"), "blocked_modules": BLOCKED,
                  "how": "each offline replay runs in a child python -I with the blocked modules set to None in "
                         "sys.modules, so it cannot import a client, open a socket or call git",
                  "all_equal_except_at": all(e.get("equal_except_at") for e in results),
                  "no_mismatches": all(not e.get("mismatches") for e in results),
                  "committed_reports_unchanged": all(e["committed_unchanged"] for e in results)})
    check_path.write_text(json.dumps(check, indent=2) + "\n", encoding="utf-8", newline="\n")
    manifest["confidentiality"] = confidentiality(sorted(p for p in REPLAY.rglob("*") if p.is_file()))
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    sources = [manifest["runs"][run] for run in args.runs.split(",")]
    gates = {k: check[k] for k in ("all_equal_except_at", "no_mismatches", "committed_reports_unchanged")} | {
        "confidentiality": manifest["confidentiality"]["passed"],
        "rows_match_preparation": all(s.get("rows_match_preparation", True) for s in sources),
        "outputs_match_per_task": all(o.get("matches_per_task_json", True)
                                      for s in sources for o in (s.get("outputs") or {}).values()
                                      if isinstance(o, dict))}
    print(json.dumps(gates, indent=2))
    # The receipts above stay for diagnosis; callers get a failing exit code.
    if not all(gates.values()):
        raise SystemExit("replay bundle check failed: " + ", ".join(k for k, v in gates.items() if not v))


if __name__ == "__main__":
    main()
