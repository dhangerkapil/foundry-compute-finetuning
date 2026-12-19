r"""Audit frozen O20 source hashes against Git blobs, without opening datasets.

Run after committing the attributes and exact executed source bytes:
  .venv\Scripts\python.exe labs/round2/tests/audit_frozen_git_bytes.py

By default both receipts and source blobs come from the requested commit.
--receipts-from-worktree permits a pre-commit diagnostic; it is not a proof
that the receipts were committed. No source file is imported or modified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PLAN = "evidence/round2/scoped/t78-o20-20261213-b/plan.json"
PLAN_SOURCES = {
    "labs/round2/scoped_eval.py", "labs/round2/infer.py",
    "labs/round2/evaluate.py", "labs/lab01/evaluate.py",
    "harness/fsi_ft/stats.py", "labs/round2/scoped_select.py",
    "labs/lab00/managed_base.py", "labs/round2/scoped_host.py",
    "harness/fsi_ft/clients.py", "harness/fsi_ft/evaluate.py",
}
SELECTION_SOURCES = {
    "scoped_select": "labs/round2/scoped_select.py",
    "select": "labs/round2/select.py",
    "evaluate": "labs/round2/evaluate.py",
}


def git(*arguments):
    return subprocess.run(["git", "-C", str(ROOT), *arguments], check=True,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def source_path(relative):
    path = Path(relative)
    if path.is_absolute() or path.drive or ".." in path.parts:
        raise ValueError("Use a repository-relative receipt path")
    resolved = (ROOT / path).resolve()
    if not resolved.is_relative_to(ROOT):
        raise ValueError("Receipt path resolves outside this repository")
    return resolved


def audit(commit="HEAD", plan_path=DEFAULT_PLAN, *, receipts_from_worktree=False):
    commit = git("rev-parse", "--verify", commit + "^{commit}").decode().strip()

    def receipt(path):
        source_path(path)
        return (ROOT / path).read_bytes() if receipts_from_worktree else git("show", f"{commit}:{path}")

    plan_raw = receipt(plan_path)
    plan = json.loads(plan_raw)
    if set(plan["sources"]) != PLAN_SOURCES:
        raise ValueError("The O20 plan must bind all ten registered capture source files")
    selection_path = plan["selection_ref"]["path"]
    selection_raw = receipt(selection_path)
    if sha(selection_raw) != plan["selection_ref"]["sha256"]:
        raise ValueError("Selection receipt bytes differ from the frozen plan binding")
    selection = json.loads(selection_raw)
    if set(selection["implementation_sha256"]) != set(SELECTION_SOURCES):
        raise ValueError("Selection must bind all three registered selector implementations")
    expected = dict(plan["sources"])
    for name, path in SELECTION_SOURCES.items():
        digest = selection["implementation_sha256"][name]
        if path in expected and expected[path] != digest:
            raise ValueError("Plan and selection disagree about " + path)
        expected[path] = digest

    attributes_raw = git("check-attr", "--source=" + commit, "-z", "text", "--", *sorted(expected))
    fields = attributes_raw.decode().rstrip("\0").split("\0")
    attributes = {fields[i]: fields[i + 2] for i in range(0, len(fields), 3)}
    rows = []
    for path, digest in sorted(expected.items()):
        blob = git("show", f"{commit}:{path}")
        actual = sha(blob)
        working = sha((ROOT / path).read_bytes())
        rows.append({"path": path, "expected_sha256": digest, "committed_sha256": actual,
                     "working_sha256": working, "text_attribute": attributes.get(path),
                     "blob_matches_freeze": actual == digest,
                     "working_matches_freeze": working == digest,
                     "checkout_preserves_bytes": attributes.get(path) == "unset"})
    passed = all(row["blob_matches_freeze"] and row["working_matches_freeze"]
                 and row["checkout_preserves_bytes"] for row in rows)
    return {"status": "passed" if passed else "failed", "commit": commit,
            "receipt_source": "worktree" if receipts_from_worktree else "commit",
            "plan": plan_path, "plan_file_sha256": sha(plan_raw),
            "selection": selection_path, "selection_file_sha256": sha(selection_raw),
            "source_count": len(rows), "sources": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--commit", default="HEAD")
    parser.add_argument("--plan", default=DEFAULT_PLAN)
    parser.add_argument("--receipts-from-worktree", action="store_true")
    args = parser.parse_args()
    try:
        result = audit(args.commit, args.plan, receipts_from_worktree=args.receipts_from_worktree)
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError) as error:
        print(json.dumps({"status": "failed", "error": str(error)}))
        return 1
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
