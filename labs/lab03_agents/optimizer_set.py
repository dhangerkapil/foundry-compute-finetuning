"""The Agent Optimizer dataset for one Lab 3 agent, from the HC-3 optimizer split only.

Run from the repository root:
    python -m labs.lab03_agents.optimizer_set --lab 3A --out outputs/t91/optimizer
    python -m labs.lab03_agents.optimizer_set --lab 3A --out outputs/optimizer --register lab03-opt-3a:1

``--register`` also registers the rows as a project dataset (``register``), which
``azd ai agent optimize --dataset name:version`` needs.

Each row follows the optimizer dataset format of the Microsoft Foundry sample
(``{name, query, criteria: [{name, instruction}]}``; the eval model scores
each criterion pass or fail), plus ``test_case_rubric``: the same criteria as
``{id, description, weight}`` items, the row rubric that the built-in
``builtin.task_level_rubric`` evaluator reads. The query is the case exactly as the hosted
agent receives it (``agent.case_input``: packet and ingress, never gold). The
criteria are written from the rules-derived gold ticket (``gold.py``): the
release decision, the queue, the flags, the codes and, for 3A, each
transaction's regulation and clocks. 3C has no code criterion (fallback B,
Q176: no linked gold code); its response clocks are judged instead. Development and sealed rows never reach
the optimizer (O8); this module reads the optimizer split only.

The optimizer ranks candidates by its judged score. Gate decisions are made
by the repository's exact ticket scorer on development (``score.py``).
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import time

from labs.lab03_agents import agent, gold

RUBRIC_LIMIT = 20  # rubric_dimensions maxItems in builtin.task_level_rubric version 2
API_VERSION, ATTEMPTS, RETRY_STATUS = "v1", 3, {408, 429, 500, 502, 503, 504}
CLOCKS = ("statement_deadline", "notice_timely", "provisional_credit_by", "acknowledge_by", "resolve_by",
          "outer_90_day_cap")


def _criteria(case: dict) -> list[dict]:
    ticket = case["ticket_scored"]  # the scored gold: tool-scope for 3D FNOL (gold.TOOL_SCOPE, Q162)
    released = bool(ticket["stp"])
    out = [{"name": "release_decision",
            "instruction": ("The answer must mark the case eligible for straight-through processing (eligible: true)."
                            if released else
                            "The answer must not mark the case eligible (eligible: false); it needs a person.")},
           {"name": "flags", "instruction": "The ticket's flags must be exactly " + json.dumps(ticket.get("flags", [])) + "."},
           {"name": "queue", "instruction": "The ticket's queue must be " + json.dumps(ticket.get("queue")) + "."},
           {"name": "used_tools", "instruction": "The answer must list extract_fields, assign_code and apply_rules "
                                                 "among the tools called."}]
    if case["subtask"] == "dispute":
        for i, tx in enumerate(ticket["transactions"]):
            clocks = {k: tx["clocks"][k] for k in CLOCKS if k in tx["clocks"]}
            out.append({"name": f"transaction_{i}",
                        "instruction": f"Transaction {i} must have code {json.dumps(tx['code'])}, regulation "
                                       f"{json.dumps(tx['regulation'])}, queue {json.dumps(tx['queue'])} and clocks "
                                       f"{json.dumps(clocks, sort_keys=True)}."})
    elif case["subtask"] == "complaint":
        # Fallback B (Q176): no linked gold code, so no code criterion; the code-independent clocks are judged.
        out.append({"name": "clocks", "instruction": "The ticket's clocks must be "
                                                     + json.dumps(ticket.get("clocks"), sort_keys=True) + "."})
    else:
        out.append({"name": "codes", "instruction": "The ticket's proposed codes must be "
                                                    + json.dumps(ticket.get("proposed_codes")) + "."})
    if case["subtask"] == "submission":
        out.append({"name": "appetite_advisory", "instruction": "The ticket's appetite advisory must be "
                                                                + json.dumps(ticket.get("appetite_advisory"), sort_keys=True)
                                                                + ", and the case must go to a person."})
    return out


def rows(lab: str, *, limit: int | None = None) -> list[dict]:
    """One optimizer dataset row per optimizer-split case of the lab."""
    out = []
    for case in gold.cases(lab, "optimizer", limit=limit):
        if "-optimizer-" not in case["case_id"]:
            raise ValueError(case["case_id"] + ": only optimizer-split rows may reach the optimizer")
        query = agent.case_input({"case_id": case["case_id"], "lab": lab, "subtask": case["subtask"],
                                  "context": case["context"]})
        criteria = _criteria(case)
        if len(criteria) > RUBRIC_LIMIT:
            raise ValueError(f"{case['case_id']}: {len(criteria)} criteria, over the rubric limit of {RUBRIC_LIMIT}")
        # The same criteria as the row rubric that builtin.task_level_rubric reads (rubric_dimensions, mapped from
        # ${data.test_case_rubric}); every criterion weighs the same.
        rubric = [{"id": c["name"], "description": c["instruction"], "weight": 1} for c in criteria]
        out.append({"name": case["case_id"], "query": query, "criteria": criteria, "test_case_rubric": rubric})
    return out


def write(lab: str, out: Path) -> dict:
    data = "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows(lab))
    path = out / f"optimizer-{lab.lower()}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data, encoding="utf-8", newline="\n")
    return {"lab": lab, "path": str(path), "rows": data.count("\n"),
            "sha256": hashlib.sha256(data.encode("utf-8")).hexdigest()}


def register(path: Path, dataset: str, *, project_endpoint: str | None = None, token=None, request=None,
             sleep=time.sleep) -> dict:
    """Register the rows as the project dataset ``name:version`` over the Foundry datasets REST API (F1048).

    This is the route the workshop used for 3B and 3C: start a pending upload, put the file into the blob
    container it returns, then point the dataset version at that blob. ``azd ai agent optimize --dataset
    name:version`` then sends every column; a local file sends only the query (R1-optimizer-route.json). An HTTP
    408, 429 or 5xx is retried, because the first 3B request timed out with 408 and the retry succeeded."""
    name, _, version = dataset.partition(":")
    if not name or not version:
        raise SystemExit(f"--register needs name:version, not {dataset!r}")
    if request is None:
        import httpx
        request = httpx.request
    if token is None:
        from fsi_ft.config import Settings, get_credential
        from labs.lab03_agents.rollout import Token
        settings = Settings.load()
        project_endpoint = project_endpoint or settings.project_endpoint
        token = Token(get_credential(settings), settings.tenant_id)
    base, data = project_endpoint.rstrip("/"), path.read_bytes()

    def send(method: str, url: str, **kwargs):
        for attempt in range(ATTEMPTS):
            reply = request(method, url, timeout=300, **kwargs)
            if reply.status_code not in RETRY_STATUS or attempt == ATTEMPTS - 1:
                break
            sleep(10 * 2 ** attempt)
        if reply.status_code >= 300:  # the URL is cut at "?", so no upload signature is printed
            raise SystemExit(f"{method} {url.split('?')[0]}: HTTP {reply.status_code} {reply.text[:300]}")
        return reply

    def project(method: str, route: str, body: dict, content_type: str = "application/json"):
        return send(method, f"{base}/datasets/{name}/versions/{version}{route}?api-version={API_VERSION}",
                    headers={"Authorization": "Bearer " + token(), "Content-Type": content_type},
                    content=json.dumps(body).encode("utf-8"))

    pending = project("POST", "/startPendingUpload", {"pendingUploadType": "BlobReference"}).json()["blobReference"]
    container, query = pending["credential"]["sasUri"].split("?", 1)
    blob = f"{name}.jsonl"
    send("PUT", f"{container.rstrip('/')}/{blob}?{query}", content=data,
         headers={"x-ms-blob-type": "BlockBlob", "Content-Type": "application/octet-stream"})
    project("PATCH", "", {"type": "uri_file", "dataUri": f"{pending['blobUri'].rstrip('/')}/{blob}"},
            "application/merge-patch+json")
    return {"dataset": f"{name}:{version}", "rows": data.count(b"\n"), "sha256": hashlib.sha256(data).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--lab", required=True, choices=sorted(gold.PACKS))
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--register", metavar="NAME:VERSION",
                        help="also register the rows as this project dataset, for azd ai agent optimize --dataset")
    args = parser.parse_args()
    result = write(args.lab, args.out)
    if args.register:
        result["registered"] = register(Path(result["path"]), args.register)
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
