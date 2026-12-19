"""Full check of the frozen Lab 3B joint rows against a fresh build: every row byte and the whole contract (F944).

Run from the repository root:
    python -m labs.lab03_agents.joint_verify

``joint_rows.py verify`` compares the row bytes and the contract's file hashes only. It cannot change: the
contract binds ``joint_rows.py`` by its SHA-256 (``source_sha256``), so any edit to it would break the frozen
contract. This module adds what that command leaves out: the complete frozen contract must equal the fresh one
(source hashes, counts, seed, exclusions, draws, isolation and file hashes), and ``contract_sha256`` must be the
digest of the contract's own content.
"""
from __future__ import annotations

import json

from labs.lab03_agents import joint_rows


def problems(written: dict, fresh: dict, files: dict[str, bytes]) -> list[str]:
    """Every difference between the frozen contract and rows and a fresh build; empty when they agree."""
    found = [f"contract.json: {key} differs from a fresh build"
             for key in sorted(set(written) | set(fresh)) if written.get(key) != fresh.get(key)]
    body = {k: v for k, v in written.items() if k != "contract_sha256"}
    if written.get("contract_sha256") != joint_rows._sha(json.dumps(body, sort_keys=True,
                                                                     ensure_ascii=False).encode("utf-8")):
        found.append("contract.json: contract_sha256 is not the digest of its content")
    for name, data in sorted(files.items()):
        path = joint_rows.OUT / name
        if not path.exists() or path.read_bytes() != data:
            found.append(f"{name} differs from a fresh build")
    return found


def main(argv=None) -> dict:
    files, fresh = joint_rows.make()
    written = json.loads((joint_rows.OUT / "contract.json").read_text(encoding="utf-8"))
    found = problems(written, fresh, files)
    if found:
        raise SystemExit("Frozen joint rows fail verification: " + "; ".join(found))
    value = {"verified": "rows and the complete contract equal a fresh build",
             "contract_sha256": written["contract_sha256"], "files": len(files),
             "contract_keys": len(written)}
    print(json.dumps(value, indent=1))
    return value


if __name__ == "__main__":
    main()
