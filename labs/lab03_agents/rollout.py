"""Rollouts of a deployed Lab 3 hosted agent over a split, and their scores (T91 steps 6 and 7).

Run from the repository root (long runs go through the lead job queue, O59):
    python -m labs.lab03_agents.rollout run --lab 3A --split development --repeats 3 --workers 8 --rung R0
    python -m labs.lab03_agents.rollout score --lab 3A --split development --rung R0

``run`` sends each case to the hosted agent over its Responses endpoint
(``/agents/<name>/endpoint/protocols/openai/responses``), one new session per
rollout, and appends one line per rollout to
``outputs/t91-<rung>/<lab>-<split>.jsonl``. A rerun skips rollouts that are
already answered, so an interrupted run continues where it stopped. Rows are
written in repeat order (every case once, then every case again), so a partial
run still covers whole repeats.

Every run is bound to a run manifest (F942), ``<lab>-<split>.manifest.json``
beside the rows, frozen by the first run: the hosted agent's latest version
(the endpoint must route all traffic to it through one rule), its creation
time, the service's content hash of the code and its environment (deployment
names and specialist options), the serving lifecycles of those deployments
(from the T91 serving receipts, not a live read), the request settings and a
hash of every input sent. Each row carries the manifest's digest. A resume
whose manifest differs, or a file with unbound rows, is refused, and the agent
and the deployments' lifecycles are checked again when a run ends.

``score`` reads those lines (only rows bound to an intact manifest whose
inputs equal today's), scores each ticket against its rules-derived gold
ticket (``gold.score_row``) and applies the release policy with the fixed
folds (``score.cross_fit``). It writes ``evidence/v2/hc5/<lab>/<rung>-<split>.json``:
ids, scores, usage and timings, never packet text or ticket text.

``folds`` writes ``evidence/v2/hc5/<lab>/folds.json`` from the case ids alone,
before any development run.

``--run-dir`` sends a participant's receipts to their own folder (for example
``outputs/lab03-runs``), so a new run never overwrites or joins the published
evidence (F1047); a folder at or below the published evidence is refused. ``latency`` recovers the p95 rollout time of a receipt
scored before p95 was recorded (F1051), from the same rows ``score`` used.
"""
from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
import hashlib
import json
import math
from pathlib import Path
import sys
import threading
import time

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "harness") not in sys.path:
    sys.path.insert(0, str(ROOT / "harness"))

from labs.lab03_agents import agent, gold, score  # noqa: E402
from labs.lab03_agents.run_dir import participant as participant_dir  # noqa: E402

AGENTS = {"3A": "fsi-lab03a-agent-91a", "3B": "fsi-lab03b-agent-91a", "3C": "fsi-lab03c-agent-91a",
          "3D": "fsi-lab03d-agent-91a"}
SCOPE = "https://ai.azure.com/.default"
EVIDENCE = ROOT / "evidence" / "v2" / "hc5"
# Where ``score`` writes receipts: the published evidence unless --run-dir names a participant's own folder.
RUNS = EVIDENCE
# Candidate configurations by lab (an applied candidate's metadata.yaml names the orchestrator it runs on).
CONFIGS = [Path(__file__).resolve().parent / "hosted" / "configs"]
RETRY_STATUS = {408, 429, 500, 502, 503, 504}
API_VERSION, TIMEOUT, ATTEMPTS = "v1", 900, 3
# Captures made before run manifests existed (F942): their rows carry no binding. They are scored only with the
# post-hoc check committed beside their receipt (``qualify``); every other rung refuses unbound rows.
UNBOUND = {("R0", "3A", "development"), ("R0", "3D", "development")}


def stamp() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def out_path(rung: str, lab: str, split: str) -> Path:
    return ROOT / "outputs" / f"t91-{rung.lower()}" / f"{lab}-{split}.jsonl"


def manifest_path(rung: str, lab: str, split: str) -> Path:
    return out_path(rung, lab, split).with_name(f"{lab}-{split}.manifest.json")


def _digest(value) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _write(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(value, indent=1, sort_keys=True) + "\n").encode("utf-8"))


def input_identity(cases: list[dict]) -> dict:
    """A hash of exactly what each rollout sends (agent.case_input), in case order."""
    return {"cases": len(cases), "inputs_sha256": _digest([[c["case_id"], agent.case_input(c)] for c in cases])}


def gold_identity(cases: list[dict]) -> str:
    return _digest([[c["case_id"], c["ticket_scored"], c["ticket_gold"]] for c in cases])


def read_lines(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


class Token:
    """One bearer token shared by every worker, refreshed under a lock before it expires."""

    def __init__(self, credential, tenant_id: str):
        self._credential, self._tenant, self._lock, self._token = credential, tenant_id, threading.Lock(), None

    def __call__(self) -> str:
        with self._lock:
            if self._token is None or self._token.expires_on - time.time() < 600:
                self._token = self._credential.get_token(SCOPE, tenant_id=self._tenant)
            return self._token.token


def agent_identity(project_endpoint: str, agent_name: str, token, *, get=None) -> dict:
    """What the endpoint serves: the latest version, its creation time, the service's content hash of the code and
    its environment, and the routing rules (all traffic to @latest). No identity or principal ids."""
    import httpx
    get = get or httpx.get
    reply = get(project_endpoint.rstrip("/") + f"/agents/{agent_name}?api-version={API_VERSION}",
                headers={"Authorization": "Bearer " + token()}, timeout=60)
    reply.raise_for_status()
    body = reply.json()
    latest = body["versions"]["latest"]
    definition = latest.get("definition") or {}
    return {"name": agent_name, "version": latest.get("version"),
            "version_created_at": datetime.fromtimestamp(latest["created_at"], UTC).isoformat(),
            "content_hash": (definition.get("code_configuration") or {}).get("content_hash"),
            "environment_variables": definition.get("environment_variables") or {},
            "routing": ((body.get("agent_endpoint") or {}).get("version_selector") or {}).get(
                "version_selection_rules")}


def candidate_deployment(lab: str, environment: dict) -> str | None:
    """The orchestrator deployment an applied candidate names in its metadata.yaml (it overrides the agent's
    AZURE_AI_MODEL_DEPLOYMENT_NAME, hosted/main.py); None without a candidate or a model line (F1045)."""
    candidate = environment.get("OPTIMIZATION_CANDIDATE_ID")
    if not candidate:
        return None
    for root in CONFIGS:
        for path in (root / lab / candidate / "metadata.yaml", root / candidate / "metadata.yaml"):
            if path.exists():
                for line in path.read_text(encoding="utf-8").splitlines():
                    if line.startswith("model:"):
                        return line.split(":", 1)[1].strip() or None
                return None
    raise SystemExit(f"Candidate {candidate} has no metadata.yaml under {[str(c) for c in CONFIGS]}: pass --configs "
                     "with the folder the candidate was applied to (the azd project's .agent_configs)")


def serving_identity(environment: dict, extra: tuple[str, ...] = ()) -> dict:
    """The live lifecycle of every deployment the agent names (its intent and creation times), so a redeployment
    under the same name changes the manifest. None where the deployment has no T91 serving receipt. ``extra``
    adds a deployment the environment does not name: an applied candidate's orchestrator (F1045).

    The lifecycle comes from the T91 serving receipts (``serving.py``), not from a live read of the service: a
    deployment recreated outside ``serving.py`` under the same name is not seen here."""
    out = {}
    for name in sorted({v for k, v in environment.items() if k.endswith(("DEPLOYMENT", "DEPLOYMENT_NAME"))}
                       | set(extra)):
        path = EVIDENCE / "serving" / f"{name}.json"
        items = json.loads(path.read_text(encoding="utf-8"))["lifecycles"] if path.exists() else []
        live = items[-1] if items and "deleted" not in items[-1] else None
        out[name] = ({"intent_at": live["intent_at"], "created_at": (live.get("create") or {}).get("created_at")}
                     if live else None)
    return out


def sole_latest(agent_now: dict) -> bool:
    """True when the endpoint sends all traffic to @latest through one rule, so the latest version is the one
    served. A pinned version or split traffic would make the recorded latest version the wrong package."""
    rules = agent_now.get("routing") or []
    return len(rules) == 1 and rules[0].get("agent_version") == "@latest" and \
        rules[0].get("traffic_percentage") == 100


def resolved(checks: list[dict]) -> bool:
    """Whether the checks cover every invocation: the last check is a successful end check, none found a
    different agent, and each start is followed by a successful end or by a later start. A later start only
    happens when the agent equals the frozen identity (bind refuses otherwise); versions only increase, so an
    equal latest version then means none was created in between. An end check that failed to read the agent
    (matches None) stays unresolved until such a later start and a successful end follow it."""
    if any(c["matches"] is False for c in checks):
        return False
    kept = [c for i, c in enumerate(checks)
            if not (c["matches"] is None and any(later["event"] == "start" for later in checks[i + 1:]))]
    if not kept or kept[-1]["event"] != "end" or kept[-1]["matches"] is not True:
        return False
    return all(nxt["event"] == "start" or nxt["matches"] is True
               for check, nxt in zip(kept, kept[1:]) if check["event"] == "start")


def bind(lab: str, split: str, rung: str, repeats: int, limit: int | None, cases: list[dict], agent_now: dict) -> str:
    """Freeze the run manifest on the first run; refuse a resume whose manifest differs. Returns the digest."""
    if not sole_latest(agent_now):
        raise SystemExit(f"{agent_now['name']}: the endpoint does not route all traffic to @latest through one rule "
                         f"({agent_now.get('routing')}), so the served version is not known; nothing was sent")
    value = {"lab": lab, "split": split, "rung": rung, "repeats": repeats, "limit": limit, "agent": agent_now,
             "serving": serving_identity(agent_now["environment_variables"], _extra(lab, agent_now)),
             "request": {"path": f"/agents/{agent_now['name']}/endpoint/protocols/openai/responses",
                         "api_version": API_VERSION, "body": "{input: agent.case_input(case)}, one new session",
                         "timeout_seconds": TIMEOUT, "attempts": ATTEMPTS, "retry_status": sorted(RETRY_STATUS)},
             "inputs": input_identity(cases)}
    digest, path = _digest(value), manifest_path(rung, lab, split)
    if path.exists():
        frozen = json.loads(path.read_text(encoding="utf-8"))
        if frozen["manifest_sha256"] != digest:
            differing = sorted(k for k in value if value[k] != frozen["identity"].get(k))
            raise SystemExit(f"{path.name}: this run differs from the frozen run manifest in {differing}; a resume "
                             "needs the same agent version, deployments, request settings and inputs (use a new rung)")
    else:
        frozen = {"identity": value, "manifest_sha256": digest, "checks": []}
    frozen["checks"].append({"at": stamp(), "event": "start", "agent_version": agent_now["version"], "matches": True})
    _write(path, frozen)
    return digest


def _extra(lab: str, agent_now: dict) -> tuple[str, ...]:
    name = candidate_deployment(lab, agent_now["environment_variables"])
    return (name,) if name else ()


def end_check(path: Path, identify) -> bool:
    """Record whether the endpoint still serves the manifest's agent version when the run ends. A lookup that
    fails is recorded as unresolved (matches None), never as a match."""
    frozen = json.loads(path.read_text(encoding="utf-8"))
    try:
        agent_now = identify()
    except Exception as error:  # the rows stay unscored until a later run's checks resolve them
        frozen["checks"].append({"at": stamp(), "event": "end", "matches": None, "error": type(error).__name__})
        _write(path, frozen)
        return False
    # The deployments the agent calls are checked too: a deployment deleted and recreated under the same name
    # during the run (O60) changes its lifecycle, and its rows are then not scoreable (F947).
    serving_now = serving_identity(agent_now["environment_variables"], _extra(frozen["identity"]["lab"], agent_now))
    matches = agent_now == frozen["identity"]["agent"] and serving_now == frozen["identity"]["serving"]
    frozen["checks"].append({"at": stamp(), "event": "end", "agent_version": agent_now["version"],
                             "serving": serving_now, "matches": matches})
    _write(path, frozen)
    return matches


def hosted_caller(project_endpoint: str, agent_name: str, token, *, post=None, timeout: float = TIMEOUT):
    """POST one case to the hosted agent; return the parsed answer, usage and headers worth keeping."""
    import httpx
    url = (project_endpoint.rstrip("/") +
           f"/agents/{agent_name}/endpoint/protocols/openai/responses?api-version={API_VERSION}")
    post = post or httpx.post

    def call(text: str) -> dict:
        reply = post(url, headers={"Authorization": "Bearer " + token(), "Content-Type": "application/json"},
                     json={"input": text}, timeout=timeout)
        if reply.status_code != 200:
            return {"http_status": reply.status_code, "error": reply.text[:300]}
        body = reply.json()
        texts = [c.get("text") for o in body.get("output") or [] for c in o.get("content") or []
                 if c.get("type") == "output_text"]
        if body.get("status") != "completed" or len(texts) != 1:
            return {"http_status": 200, "error": f"status {body.get('status')}, {len(texts)} text outputs"}
        return {"http_status": 200, "answer": json.loads(texts[0]), "orchestrator_usage": body.get("usage") or {},
                "response_id": body.get("id"), "session_start": reply.headers.get("x-ms-debug-latency-session-start-type")}
    return call


def rollout(call, case: dict, repeat: int, *, attempts: int = ATTEMPTS, sleep=time.sleep) -> dict:
    """One rollout with bounded retries on throttling and transient errors; never retries a parsed answer."""
    started, tries = time.monotonic(), []
    for attempt in range(attempts):
        try:
            value = call(agent.case_input(case))
        except Exception as error:  # a timeout or a dropped connection is retried like a 5xx
            value = {"http_status": None, "error": type(error).__name__ + ": " + str(error)[:200]}
        if "answer" in value:
            break
        tries.append({"http_status": value["http_status"], "error": value["error"]})
        if value["http_status"] not in RETRY_STATUS | {None} or attempt == attempts - 1:
            break
        sleep(min(60, 10 * 2 ** attempt))
    row = {"case_id": case["case_id"], "repeat_id": str(repeat), "subtask": case["subtask"], "at": stamp(),
           "seconds": round(time.monotonic() - started, 1), "failed_attempts": tries}
    if "answer" not in value:
        return {**row, "ok": False}
    answer = value["answer"]
    if answer.get("case_id") != case["case_id"]:
        return {**row, "ok": False, "failed_attempts": tries + [{"error": "answer for another case"}]}
    return {**row, "ok": True, "response_id": value["response_id"], "session_start": value["session_start"],
            "orchestrator_usage": value["orchestrator_usage"], "answer": answer}


def run(lab: str, split: str, repeats: int, workers: int, rung: str, *, call=None, identify=None,
        limit: int | None = None, note=print) -> Path:
    cases = gold.cases(lab, split, limit=limit)
    path = out_path(rung, lab, split)
    path.parent.mkdir(parents=True, exist_ok=True)
    existing = read_lines(path)
    if existing and not manifest_path(rung, lab, split).exists():
        raise SystemExit(f"{path.name} has rows but no run manifest (captured before F942): score them as they are, "
                         "or run a new rung; they are never resumed")
    if call is None:
        from fsi_ft.config import Settings, get_credential
        settings = Settings.load()
        token = Token(get_credential(settings), settings.tenant_id)
        call = hosted_caller(settings.project_endpoint, AGENTS[lab], token)
        identify = identify or (lambda: agent_identity(settings.project_endpoint, AGENTS[lab], token))
    manifest = bind(lab, split, rung, repeats, limit, cases, identify())
    if any(r.get("manifest_sha256") != manifest for r in existing):
        raise SystemExit(f"{path.name} has rows bound to another run manifest; they are never resumed")
    done = {(r["case_id"], r["repeat_id"]) for r in existing if r["ok"]}
    todo = [(case, r) for r in range(repeats) for case in cases if (case["case_id"], str(r)) not in done]
    note(f"{stamp()} {lab} {split} {rung}: {len(cases)} cases x {repeats} repeats, {len(done)} done, {len(todo)} to run"
         f", manifest {manifest[:12]}")
    lock, counts = threading.Lock(), Counter()

    def one(item):
        row = {**rollout(call, *item), "manifest_sha256": manifest}
        with lock, path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
            counts["ok" if row["ok"] else "failed"] += 1
            if sum(counts.values()) % 25 == 0:
                note(f"{stamp()} {dict(counts)} of {len(todo)}")

    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(one, todo))
    note(f"{stamp()} finished: {dict(counts)} of {len(todo)}")
    if not end_check(manifest_path(rung, lab, split), identify):
        raise SystemExit("The end check found another agent or could not read it: the rows are not scored until a "
                         "later run's checks resolve them (see the manifest)")
    return path


def write_folds(lab: str) -> Path:
    cases = gold.cases(lab, "development")
    families = {c["case_id"]: c["family"] for c in cases}
    folds = score.assign_folds(families)
    value = {"lab": lab, "split": "development", "k": score.FOLDS, "rule": "within each family, cases sorted by "
             "SHA-256 of the case id and dealt round-robin (score.assign_folds)", "written_at": stamp(),
             "cases_per_fold": dict(sorted(Counter(folds.values()).items())), "folds": dict(sorted(folds.items()))}
    target = EVIDENCE / lab / "folds.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes((json.dumps(value, indent=1, sort_keys=True) + "\n").encode("utf-8"))
    return target


def _error_type(attempt: dict) -> str:
    """A failed attempt's kind for public evidence, never its message."""
    if attempt.get("http_status") is not None:
        return f"HTTP {attempt['http_status']}"
    return (attempt.get("error") or "unknown").split(":")[0]


def retries(lines: list[dict], raw: list[dict]) -> dict:
    """Retried rollouts are fresh samples, so their count goes beside the results (F940)."""
    return {"answered_after_retry": sum(bool(r["failed_attempts"]) for r in raw),
            "failed_attempts": sum(len(r["failed_attempts"]) for r in lines),
            "failed_attempts_by_type": dict(sorted(Counter(_error_type(a) for r in lines
                                                           for a in r["failed_attempts"]).items()))}


def _usage_totals(rows: list[dict]) -> dict:
    orchestrator = Counter()
    specialists = Counter()
    for row in rows:
        for key in ("input_tokens", "output_tokens"):
            orchestrator[key] += int(row["orchestrator_usage"].get(key) or 0)
        for usage in row["answer"].get("specialist_usage", {}).values():
            for key in ("prompt_tokens", "completion_tokens", "calls"):
                specialists[key] += int(usage.get(key) or 0)
    return {"orchestrator": dict(orchestrator), "specialists": dict(specialists)}


def capture(lab: str, split: str, rung: str, repeats: int, lines: list[dict]) -> dict:
    """The run manifest the rows are bound to, checked; or, for a pre-F942 capture, its committed post-hoc check."""
    path = manifest_path(rung, lab, split)
    if not path.exists():
        if (rung, lab, split) not in UNBOUND or any("manifest_sha256" in r for r in lines):
            raise SystemExit(f"{out_path(rung, lab, split).name} has no run manifest: refusing to score unbound rows")
        check = EVIDENCE / lab / f"{rung}-{split}.capture.json"
        if not check.exists():
            raise SystemExit(f"Unbound pre-F942 capture: run 'qualify' first to record its post-hoc check ({check.name})")
        return json.loads(check.read_text(encoding="utf-8"))
    frozen = json.loads(path.read_text(encoding="utf-8"))
    identity, problems = frozen["identity"], []
    if _digest(identity) != frozen["manifest_sha256"]:
        problems.append("the manifest digest is not the digest of its identity")
    if not sole_latest(identity["agent"]):
        problems.append("the recorded routing does not send all traffic to @latest")
    if any(c["matches"] is False for c in frozen["checks"]):
        problems.append("the hosted agent changed during a run")
    elif not resolved(frozen["checks"]):
        problems.append("the checks do not cover every invocation with a successful end check")
    if identity["repeats"] != repeats:
        problems.append(f"the run asked for {identity['repeats']} repeats, not {repeats}")
    if identity["inputs"] != input_identity(gold.cases(lab, split, limit=identity["limit"])):
        problems.append("today's inputs differ from the inputs the run sent")
    if any(r.get("manifest_sha256") != frozen["manifest_sha256"] for r in lines):
        problems.append("some rows are bound to another manifest or to none")
    if problems:
        raise SystemExit(f"{path.name}: " + "; ".join(problems))
    return {"status": "bound", "manifest_sha256": frozen["manifest_sha256"], "identity": identity,
            "checks": frozen["checks"]}


def scored(lab: str, split: str, rung: str, repeats: int) -> tuple[list[dict], list[dict], dict]:
    """The scored tickets of complete cases (every repeat answered), and what was left out."""
    cases = {c["case_id"]: c for c in gold.cases(lab, split)}
    latest = {}
    for row in read_lines(out_path(rung, lab, split)):
        key = (row["case_id"], row["repeat_id"])
        if row["ok"] or key not in latest:
            latest[key] = row
    answered = {key: row for key, row in latest.items() if row["ok"] and int(key[1]) < repeats}
    complete = sorted(c for c in cases if all((c, str(r)) in answered for r in range(repeats)))
    missing = sorted(set(cases) - set(complete))
    rows, raw = [], []
    for case_id in complete:
        for r in range(repeats):
            row = answered[(case_id, str(r))]
            raw.append(row)
            rows.append(gold.score_row(cases[case_id], {"case_id": case_id, **row["answer"]}, r))
    return rows, raw, {"incomplete_cases": missing, "failed_rollouts": sum(not r["ok"] for r in latest.values())}


def report(lab: str, split: str, rung: str, repeats: int) -> dict:
    if split != "development":
        # The release policy is cross-fitted on the development folds; the optimizer split has none (F949).
        raise SystemExit("score reports the development split only: folds.json assigns development cases")
    lines = read_lines(out_path(rung, lab, split))
    binding = capture(lab, split, rung, repeats, lines)
    rows, raw, gaps = scored(lab, split, rung, repeats)
    folds = json.loads((EVIDENCE / lab / "folds.json").read_text(encoding="utf-8"))["folds"]
    policies = score.cross_fit(rows, folds)
    flags = score.released(rows, folds=folds, policies=policies)
    by_family = {}
    for family in sorted({r["family"] for r in rows}):
        picked = [(r, f) for r, f in zip(rows, flags) if r["family"] == family]
        by_family[family] = score.summarize([r for r, _ in picked], [f for _, f in picked])
    accuracy, fields = {}, {}
    for family in sorted({r["family"] for r in rows}):
        picked = [r for r in rows if r["family"] == family]
        # Fallback B (3C, Q176): no business gold, so its accuracy and fields are None (not measured).
        measured = all(r["correct_business"] is not None for r in picked)
        accuracy[family] = {"tickets": len(picked), "scored_gold": sum(r["correct"] for r in picked) / len(picked),
                            "business_gold": (sum(r["correct_business"] for r in picked) / len(picked)
                                              if measured else None)}
        fields[family] = {name: (dict(sorted(Counter(f for r in picked for f in r[key]).items()))
                                 if measured or name == "scored_gold" else None)
                          for name, key in (("scored_gold", "differing_fields"),
                                            ("business_gold", "differing_fields_business"))}
    seconds = timings(raw)
    tried = retries(lines, raw)
    missing = sum("SPECIALIST_ANSWERS_MISSING" in r["answer"].get("abstentions", []) for r in raw)
    validity = {"rate": sum(r["schema_valid"] for r in rows) / len(rows) if rows else None,
                "valid": sum(r["schema_valid"] for r in rows), "scored_rollouts": len(rows),
                "specialist_answers_missing": missing,
                "scope": "answered rollouts whose final extraction and code answers passed the frozen schemas; "
                "a rollout without both answers counts as invalid (specialist_answers_missing). Request failures "
                "are failed_rollouts, counted separately (F995)"}
    value = {"lab": lab, "split": split, "rung": rung, "agent": AGENTS[lab], "repeats": repeats, "at": stamp(),
             "gold": gold.CAVEAT, "route": "hosted agent Responses endpoint, one new session per rollout",
             "fold_policies": {str(k): v for k, v in sorted(policies.items())},
             "summary": score.summarize(rows, flags), "by_family": by_family, **gaps,
             "scoring_rules": ({"3D fnol": gold.TOOL_SCOPE_RULE} if lab == "3D" else
                               {"3C complaint": gold.FALLBACK_B_RULE} if lab == "3C" else {}),
             "ticket_accuracy": accuracy, "differing_fields": fields, "schema_validity": validity,
             "capture": binding, "gold_sha256": gold_identity(gold.cases(lab, split)), "retries": tried,
             "usage": _usage_totals(raw),
             "usage_observed": _usage_totals([r for r in lines if r["ok"]]),
             "usage_scope": "usage: the scored rollouts (complete cases only); usage_observed: every answered "
             "rollout in the file, including answered repeats of incomplete cases (F948). Neither includes failed "
             f"attempts: {tried['failed_attempts']} failed attempts may have run orchestrator and specialist calls "
             "inside the hosted container before failing, and their tokens are not observable from the client (F941)",
             "seconds": seconds,
             "tickets": [{**r, "fold": folds[r["case_id"]], "released": f} for r, f in zip(rows, flags)]}
    target = RUNS / lab / f"{rung}-{split}.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes((json.dumps(value, indent=1, sort_keys=True) + "\n").encode("utf-8"))
    return value


def timings(raw: list[dict]) -> dict:
    """Median, nearest-rank p95 and maximum seconds per scored rollout, retries included (F1051)."""
    seconds = sorted(r["seconds"] for r in raw)
    if not seconds:
        return {"median": None, "p95": None, "max": None}
    return {"median": seconds[len(seconds) // 2], "p95": seconds[math.ceil(0.95 * len(seconds)) - 1],
            "max": seconds[-1]}


def latency(lab: str, split: str, rung: str, repeats: int) -> dict:
    """The p95 of a receipt scored before p95 was recorded (F1051), from the rows ``score`` used: the answered
    repeats of every case answered in all repeats. It refuses when the count, median or maximum differ from the
    receipt's, so the recovered p95 describes the same rollouts. Written beside the receipt, which is not rewritten."""
    receipt_path = RUNS / lab / f"{rung}-{split}.json"
    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    latest = {}
    for row in read_lines(out_path(rung, lab, split)):
        key = (row["case_id"], row["repeat_id"])
        if row["ok"] or key not in latest:
            latest[key] = row
    answered = {k: r for k, r in latest.items() if r["ok"] and int(k[1]) < repeats}
    complete = {c for c, _ in answered if all((c, str(r)) in answered for r in range(repeats))}
    raw = [r for (c, _), r in sorted(answered.items()) if c in complete]
    value = {**timings(raw), "rollouts": len(raw), "rule": "nearest-rank p95 over the scored rollouts' seconds",
             "receipt": receipt_path.name, "receipt_seconds": receipt["seconds"]}
    if len(raw) != len(receipt["tickets"]) or any(value[k] != receipt["seconds"][k] for k in ("median", "max")):
        raise SystemExit(f"{receipt_path.name}: the rows give {len(raw)} rollouts, median {value['median']} and max "
                         f"{value['max']}, not the receipt's; the p95 would describe other rollouts")
    _write(RUNS / lab / f"{rung}-{split}.latency.json", value)
    return value


def qualify(lab: str, split: str, rung: str, *, identify=None) -> dict:
    """The post-hoc check for a pre-F942 capture: what the service and the files show today, labelled as such.
    It never records what the rows themselves did not."""
    if (rung, lab, split) not in UNBOUND:
        raise SystemExit("Only pre-F942 captures are qualified; every later run is bound to its manifest")
    lines = read_lines(out_path(rung, lab, split))
    if identify is None:
        from fsi_ft.config import Settings, get_credential
        settings = Settings.load()
        token = Token(get_credential(settings), settings.tenant_id)
        identify = lambda: agent_identity(settings.project_endpoint, AGENTS[lab], token)  # noqa: E731
    now, at = identify(), sorted(r["at"] for r in lines)
    before = bool(at) and datetime.fromisoformat(now["version_created_at"]) < datetime.fromisoformat(at[0])
    value = {"status": "unbound", "lab": lab, "split": split, "rung": rung,
             "reason": "captured before run manifests existed (F942): the rows record no agent version, package, "
             "request settings or input hash",
             "post_hoc_check": {"at": stamp(), "agent_now": now,
                                "serving_now": serving_identity(now["environment_variables"]),
                                "rows": len(lines), "first_row_at": at[0] if at else None,
                                "last_row_at": at[-1] if at else None,
                                "latest_version_created_before_first_row": before,
                                "routing_sole_latest": sole_latest(now),
                                "inputs_now": input_identity(gold.cases(lab, split))},
             "what_it_shows": "If the latest version was created before the first row and is still the latest now, "
             "no version was created during the run; the endpoint routes all traffic to @latest, so every row came "
             "from that version, unless a version was created and deleted in between (not checked)",
             "what_it_does_not_show": "that the inputs sent then equal inputs_now (they were not hashed at the time), "
             "or which deployment lifecycle answered each row beyond the live lifecycles named here"}
    _write(EVIDENCE / lab / f"{rung}-{split}.capture.json", value)
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("run", "score", "qualify", "latency"):
        p = sub.add_parser(name)
        p.add_argument("--lab", choices=sorted(AGENTS), required=True)
        p.add_argument("--split", choices=["optimizer", "development"] if name == "run" else ["development"],
                       required=True)
        p.add_argument("--rung", required=True)
        p.add_argument("--configs", type=Path, action="append", default=[],
                       help="the folder a candidate was applied to (the azd project's .agent_configs)")
        if name == "qualify":
            continue
        if name in ("score", "latency"):
            p.add_argument("--run-dir", type=Path, help="write receipts here, not into the published evidence")
        p.add_argument("--repeats", type=int, default=3)
        if name == "run":
            p.add_argument("--workers", type=int, default=8)
            p.add_argument("--limit", type=int)
    p = sub.add_parser("folds")
    p.add_argument("--lab", choices=sorted(AGENTS), required=True)
    args = parser.parse_args(argv)
    global RUNS
    if getattr(args, "run_dir", None):
        RUNS = participant_dir(args.run_dir, EVIDENCE)  # never at or below the published evidence (F1047)
    CONFIGS[:0] = [c.resolve() for c in getattr(args, "configs", [])]
    if args.command == "run":
        run(args.lab, args.split, args.repeats, args.workers, args.rung, limit=args.limit)
        print("EXIT=0", flush=True)
    elif args.command == "score":
        value = report(args.lab, args.split, args.rung, args.repeats)
        print(json.dumps({k: value[k] for k in ("summary", "incomplete_cases", "failed_rollouts", "usage")}, indent=1))
    elif args.command == "latency":
        print(json.dumps(latency(args.lab, args.split, args.rung, args.repeats), indent=1))
    elif args.command == "qualify":
        print(json.dumps(qualify(args.lab, args.split, args.rung)["post_hoc_check"], indent=1))
    else:
        print(write_folds(args.lab))


if __name__ == "__main__":
    main()
