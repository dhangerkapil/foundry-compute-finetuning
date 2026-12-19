"""Serving for the MAI-3 agent lane (T92): the incumbent deployment, a smoke test and the calibration run.

D1 (Q112): the agent's incumbent model is T79 main2's tuned MAI-Code-1.1-Flash,
"the deployable MAI package nearest the base", never "the base". The base has
no inference SKU, so T92 redeploys main2 from its fine-tuned model ID under its
own name and delete-by time. Receipts follow labs/lab04/r2/finish_r2.py: the
intent is written before any request, the create receipt records whether this
run owns the deployment, and release deletes only a deployment this run owns.
RESOURCES.md rows are owned by T92.

Calibration is descriptive: it runs on validation
only, sets the agent's runtime settings and previews the failure rate. It is
never a gate record and never admits training; the formal G1 is the R0 record
on development.

Every result is bound to its package (the model, deployment, settings, tools
and the prompt, tool and grader code): cached episodes and summaries carry the
package SHA-256, and a changed package never reuses them. Each run also writes
its episodes in full (the exact graded answer and every turn's reply and tool
result) beside its summary, so `replay` regrades them offline (F812).

Lifecycle (F800): a run is admitted, and each attempt of a model call is sent,
only before the deployment's delete-by time minus one attempt's timeouts and
while BuildCoordinator enables this repository, checked again as the request leaves
(after sign-in); retries wait only when they still fit, and an attempt still
running at the delete-by time is abandoned and never sent later. With
--release, the deployment is released whatever the run's outcome. If the
runner itself is killed, the t92-serving-sweep monitor runs `sweep` every 10
minutes: it releases the deployment at its delete-by time, or earlier when the
scoring worker that promised a release is gone and no T92 serving job runs.
Monitors run only while BuildCoordinator enables this repository, so with BuildCoordinator
off, release by hand: python labs/mai03/serving.py release

Run from the repository root:

    python labs/mai03/serving.py deploy --hours 12
    python labs/mai03/serving.py smoke
    python labs/mai03/serving.py calibrate --repeats 3 --workers 3 --release
    python labs/mai03/serving.py baseline --repeats 3 --workers 3 --release   # R0 episodes; then baseline.py
    python labs/mai03/serving.py release
    python labs/mai03/serving.py sweep
    python labs/mai03/serving.py replay --summary evidence/v2/hc6/calibration/validation-<package>.json
    python labs/mai03/serving.py deploy --model code2 --hours 6        # a comparator lane (AC10), then
    python labs/mai03/serving.py baseline --model code2 --release      # the same R0 with only the model changed
"""
import argparse
import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for path in (HERE, ROOT / "labs" / "lab04" / "r2", ROOT / "harness"):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

import agent_loop as al  # noqa: E402
from finish_r2 import matches, owns, pending, receipt, save, stamp, RELEASED  # noqa: E402,F401

OWNER = "T92"
NAME = "fsi-mai03-agent-92a"
MODEL = "MAI-Code-1.1-Flash-2026-09-15.ft-c174e6c485c24513876ac8aa07a75220-fsi-lab04-t79-main2"
LABEL = "T79 main2 tuned MAI-Code-1.1-Flash: the deployable MAI package nearest the base (never the base)"
EVIDENCE = ROOT / "evidence" / "v2" / "hc6"
SERVING = EVIDENCE / "serving"
PATHS = (SERVING / "deployment-intent.json", SERVING / "deployment-create.json", SERVING / "deployment-delete.json")
PACK = ROOT / "data" / "packs" / "mai-code-repair-r2"
CACHE = ROOT / "outputs" / "t92-rollouts"
SETTINGS = {"role": "developer", "reasoning_effort": "low", "max_completion_tokens": 16000, "max_turns": al.MAX_TURNS}
GRADER = ROOT / "labs" / "lab04" / "r2" / "repo_grader.py"
SOURCES = (HERE / "agent_loop.py", HERE / "run_tests.py", GRADER)
REQUEST_TIMEOUT, MAX_RETRIES, AUTH_TIMEOUT = 600, 3, 240
MARGIN = timedelta(seconds=AUTH_TIMEOUT + REQUEST_TIMEOUT)  # one attempt: the sign-in, then the request
RETRY_STATUS = (408, 409, 429)  # and 5xx: the statuses the OpenAI SDK retries
ENABLED_EVERY = 60  # seconds between BuildCoordinator enabled-state checks
WORKER = ROOT / "outputs" / "t92-worker.json"  # git-ignored: the scoring process the sweep must not cut off
JOBS = ROOT / ".agents" / "coord" / "jobs"
RUNNING = ("starting", "running", "queued", "pending")
KIND = {"validation": "descriptive calibration on validation, not a gate record; the formal G1 is the R0 record on development",
        "development": "R0 episodes on development; baseline.py records them once as the R0 baseline and the RFT G1"}
CANDIDATE_KIND = ("R1 candidate episodes on development: an Agent Optimizer candidate's instructions and tool "
                  "descriptions, rescored by the unit-test grader")
FILES = {"development": "test"}  # development is T79's frozen test file (D5)
# R1 (Q139): an Agent Optimizer candidate's instructions, which replace the frozen system prompt in every row. None
# runs the incumbent. Set only through use_instructions(), so the package and the rows always change together.
CANDIDATE = None
# R1: a candidate's tool definitions (the hosted agent sends the configuration's tools.json). None runs the incumbent's.
# Set only through use_tools(), which swaps agent_loop.TOOLS, so the package's tools and the calls change together.
INCUMBENT_TOOLS = al.TOOLS
CANDIDATE_TOOLS = None
# The model is one setting (AC10): the incumbent, or a comparator scored on development with the same agent, tools,
# prompt and grader. A comparator lane has its own deployment, receipts and worker file, so its lifecycle never
# touches the incumbent's. Comparators are evaluation only, never training data (O1 rule 6), and never a gate record.
LANES = {
    "incumbent": {"name": NAME, "model": MODEL, "model_version": None, "label": LABEL},
    "code2": {"name": "fsi-mai03-code2-92b", "model": "mai-code-2-flash", "model_version": "2026-11-17",
              "label": "MAI-Code-2-Flash base, the model swap: a comparator, never training data"},
    "thinking1": {"name": "fsi-mai03-think1-92a", "model": "MAI-Thinking-1", "model_version": "2026-06-01",
                  "label": "MAI-Thinking-1: a comparator only, never training data"},
}
LANE = "incumbent"
MODEL_VERSION = None
COMPARATOR_KIND = "comparator episodes on {split} ({label}); descriptive, never a gate record or training data"


def settings():
    from fsi_ft.config import Settings
    return Settings.load()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def use_model(lane):
    """Switch the lane (AC10): its model, deployment name, label, receipts folder and worker file change together.
    The incumbent's keep their original places, so its receipts, package and sweep are unchanged."""
    global LANE, NAME, MODEL, MODEL_VERSION, LABEL, SERVING, PATHS, WORKER
    spec = LANES[lane]
    LANE, NAME, MODEL, MODEL_VERSION, LABEL = lane, spec["name"], spec["model"], spec["model_version"], spec["label"]
    SERVING = EVIDENCE / "serving" if lane == "incumbent" else EVIDENCE / "comparators" / lane
    PATHS = tuple(SERVING / n for n in ("deployment-intent.json", "deployment-create.json", "deployment-delete.json"))
    WORKER = ROOT / "outputs" / ("t92-worker.json" if lane == "incumbent" else "t92-worker-" + lane + ".json")


def package():
    """Everything besides the row that can change an episode (F797, F799): the model and deployment called,
    the runtime settings, the tools, and the prompt, tool and grader code (hashed with LF line endings). A
    candidate's instructions add their SHA-256, and a comparator its model version; the incumbent's package is
    unchanged."""
    value = {"model": MODEL, "deployment": NAME, "settings": SETTINGS, "tools": al.TOOLS,
             "sources": {path.relative_to(ROOT).as_posix():
                         hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for path in SOURCES}}
    if MODEL_VERSION is not None:
        value["model_version"] = MODEL_VERSION
    if CANDIDATE is not None:
        value["instructions_sha256"] = hashlib.sha256(CANDIDATE.encode("utf-8")).hexdigest()
    return value


def use_instructions(text):
    """Score an optimizer candidate: its instructions replace the frozen system prompt (None: the incumbent)."""
    global CANDIDATE
    if text is not None and not text.strip():
        raise ValueError("a candidate's instructions are empty")
    CANDIDATE = text


def tool_shape(value):
    """Tool definitions without their description texts: the part a candidate may not change, because the
    run_tests code behind the tool stays the incumbent's (names, parameters, types, required fields)."""
    if isinstance(value, dict):
        return {k: tool_shape(v) for k, v in value.items() if not (k == "description" and isinstance(v, str))}
    if isinstance(value, list):
        return [tool_shape(v) for v in value]
    return value


def use_tools(tools):
    """Score an optimizer candidate's tool definitions (None: the incumbent's). Only descriptions may differ."""
    global CANDIDATE_TOOLS
    if tools is not None and tool_shape(tools) != tool_shape(INCUMBENT_TOOLS):
        raise ValueError("a candidate's tools differ from the incumbent's beyond their descriptions")
    CANDIDATE_TOOLS = tools
    al.TOOLS = INCUMBENT_TOOLS if tools is None else tools


class Stopped(RuntimeError):
    """Work refused by the deployment's lifecycle: too close to its delete-by time, or BuildCoordinator disabled (F800)."""


class StoppedAfterCall(Stopped):
    """The lifecycle stopped an episode after an attempt was sent (abandoned at the delete-by time, or no time
    left for its retry), so that attempt's usage is unknown."""


def enabled():
    """Whether BuildCoordinator still enables this repository. A copy without BuildCoordinator (a participant's) is enabled."""
    if not (ROOT / ".agents" / "coord").is_dir():
        return True
    candidate = Path(os.environ.get("LOCALAPPDATA", "")) / "BuildCoordinator" / "bin" / "coordinator.cmd"
    command = str(candidate) if candidate.exists() else shutil.which("coordinator")
    if not command:
        raise Stopped("BuildCoordinator CLI not found, so the enabled state is unknown")
    code = subprocess.run([command, "is-enabled", str(ROOT)], capture_output=True, timeout=30).returncode
    if code not in (0, 1):
        raise Stopped("BuildCoordinator enabled state is unknown (exit %d)" % code)
    return code == 0


def retry_wait(exc, attempt):
    """Seconds to wait before retrying a failed attempt, as the OpenAI SDK would (its Retry-After up to 60 s,
    else a backoff up to 8 s), or None when the failure is final."""
    import openai
    if isinstance(exc, openai.APIConnectionError):  # includes a timeout
        headers = {}
    elif isinstance(exc, openai.APIStatusError) and (exc.status_code in RETRY_STATUS or exc.status_code >= 500):
        headers = exc.response.headers
        if headers.get("x-should-retry") == "false":
            return None
    else:
        return None
    for key, scale in (("retry-after-ms", .001), ("retry-after", 1)):
        try:
            value = float(headers.get(key)) * scale
        except (TypeError, ValueError):
            continue
        if 0 < value <= 60:
            return value
    return min(.5 * 2 ** attempt, 8.0)


def stopped_cause(exc):
    """The lifecycle stop inside an error, if any: the OpenAI client wraps an exception raised by a request hook
    in APIConnectionError."""
    seen = set()
    while exc is not None and not isinstance(exc, Stopped) and id(exc) not in seen:
        seen.add(id(exc))
        exc = exc.__cause__ or exc.__context__
    return exc if isinstance(exc, Stopped) else None


class Lifecycle:
    """Bounds every model call, retries, waits and sign-in included, by the deployment's delete-by time (F800).

    A run, and each attempt of a call, is admitted only before delete_by minus margin (one attempt's sign-in and
    request timeouts) and while BuildCoordinator enables this repository (checked at most once every ENABLED_EVERY
    seconds). The client's own retries are off: guard() retries a refused or failed attempt itself, and only when
    the wait ends before that deadline. An attempt still running at delete_by is abandoned, so a guarded call
    never returns later than delete_by. Sign-in runs before the request is built and can be slow, so
    before_send() checks again as the request leaves: nothing is sent once its attempt was abandoned, or when its
    request timeout would end after delete_by."""

    def __init__(self, delete_by, *, clock=lambda: datetime.now(UTC), is_enabled=enabled, sleep=time.sleep,
                 margin=MARGIN):
        self.end = datetime.fromisoformat(delete_by)
        self.margin, self.deadline = margin, self.end - margin
        self.send_margin = min(margin, timedelta(seconds=REQUEST_TIMEOUT))
        self.clock, self.is_enabled, self.sleep, self.checked, self.lock = clock, is_enabled, sleep, None, threading.Lock()
        self.local = threading.local()  # the running attempt's abandoned flag, read by before_send in its thread

    def check(self, margin=None):
        margin = self.margin if margin is None else margin
        now = self.clock()
        if now >= self.end - margin:
            raise Stopped("past the lifecycle deadline (delete_by minus %d s)" % margin.total_seconds())
        with self.lock:
            if self.checked is None or (now - self.checked).total_seconds() >= ENABLED_EVERY:
                if not self.is_enabled():
                    raise Stopped("BuildCoordinator is disabled for this repository")
                self.checked = now

    def before_send(self, request=None):
        """The httpx request hook: the last check, after sign-in, just before the request leaves."""
        abandoned = getattr(self.local, "abandoned", None)
        if abandoned is not None and abandoned.is_set():
            raise Stopped("the attempt was abandoned at the delete-by time before its request was sent")
        self.check(self.send_margin)

    def attempt(self, call, messages, tools):
        """One attempt, waited for no later than delete_by. The wait is fixed before the attempt starts."""
        box, abandoned = {}, threading.Event()

        def target():
            self.local.abandoned = abandoned
            try:
                box["value"] = call(messages, tools)
            except BaseException as exc:  # handed to the caller below
                box["error"] = exc
        wait = max(0.0, (self.end - self.clock()).total_seconds())
        worker = threading.Thread(target=target, daemon=True)
        worker.start()
        worker.join(wait)
        if worker.is_alive():
            abandoned.set()
            raise StoppedAfterCall("an attempt was still running at the delete-by time; abandoned")
        if "error" in box:
            raise stopped_cause(box["error"]) or box["error"]
        return box["value"]

    def guard(self, call):
        def guarded(messages, tools):
            for attempt in range(MAX_RETRIES + 1):
                try:
                    self.check()
                    return self.attempt(call, messages, tools)
                except StoppedAfterCall:
                    raise
                except Stopped as exc:
                    if attempt:  # an earlier attempt was sent, so its usage is unknown (F816)
                        raise StoppedAfterCall(str(exc) + ", after an earlier attempt was sent") from exc
                    raise
                except Exception as exc:
                    wait = retry_wait(exc, attempt)
                    if wait is None or attempt == MAX_RETRIES:
                        raise
                    if self.clock() + timedelta(seconds=wait) >= self.deadline:
                        raise StoppedAfterCall("no time for a retry before the lifecycle deadline: "
                                               + type(exc).__name__) from exc
                    self.sleep(wait)
        return guarded


def client(conf, before_send=None, transport=None):
    """The model client. Lifecycle.guard retries within the deadline, so the client's retries are off;
    before_send, when given, runs as each request leaves (after sign-in)."""
    from azure.identity import AzureCliCredential
    from fsi_ft.clients import make_client
    api = make_client(conf, credential=AzureCliCredential(tenant_id=conf.tenant_id, process_timeout=AUTH_TIMEOUT),
                      timeout=REQUEST_TIMEOUT, max_retries=0)
    if before_send is None:
        return api
    import openai
    hooked = api.with_options(http_client=openai.DefaultHttpxClient(transport=transport,
                                                                     event_hooks={"request": [before_send]}))
    api.close()
    return hooked


def deploy(conf, hours, capacity):
    """Create the incumbent deployment with an intent receipt first (finish_r2.create_owned, owner T92)."""
    from fsi_ft import deploy as d
    from fsi_ft.cleanup import record_resource
    if pending(PATHS):
        raise SystemExit("A deployment of this lane is not released yet: run release first")
    earlier = receipt(PATHS[0])
    if earlier:  # a released earlier lifecycle: keep its receipts beside the new one
        folder = SERVING / ("released-" + earlier["at"][:19].replace(":", ""))
        folder.mkdir(parents=True, exist_ok=True)
        for path in PATHS + (SERVING / "smoke.json",):
            if path.exists():
                path.rename(folder / path.name)
    intent_path, create_path, _ = PATHS
    delete_by = (datetime.now(UTC) + timedelta(hours=hours)).isoformat(timespec="seconds")
    spec = {"name": NAME, "model": MODEL, "model_format": "Microsoft", "sku": "GlobalStandard",
            "capacity": capacity, "delete_by": delete_by, "owner_task": OWNER, "label": LABEL}
    if MODEL_VERSION is not None:
        spec["model_version"] = MODEL_VERSION
    SERVING.mkdir(parents=True, exist_ok=True)
    save(intent_path, {"at": stamp(), **spec})
    accepted = []

    def on_created(value):
        accepted.append(stamp())
        record_resource(NAME, "deployment", owner_task=OWNER, delete_by=delete_by)
    try:
        result = d.create_deployment(conf, NAME, model=MODEL, model_version=MODEL_VERSION, model_format="Microsoft",
                                     sku="GlobalStandard", capacity=capacity, on_created=on_created)
    except BaseException as error:
        outcome = "created" if accepted else "refused" if isinstance(error, d.DeploymentExists) else "unknown"
        save(create_path, {"at": stamp(), **spec, "outcome": outcome,
                           "error": type(error).__name__ + ": " + str(error)[:300]})
        raise
    save(create_path, {"at": stamp(), **spec, "outcome": "created",
                       "state": result.get("properties", {}).get("provisioningState"),
                       "created_at": (result.get("systemData") or {}).get("createdAt")})
    return result


def release(conf):
    """Delete the deployment only if this lane owns it, and write the deletion receipt (finish_r2.release)."""
    from fsi_ft import cleanup, deploy as d
    intent_path, create_path, delete_path = PATHS
    latest = pending(PATHS)
    if latest is None:
        return None
    intent, created = receipt(intent_path), receipt(create_path)
    if created and intent and created.get("at", "") < intent.get("at", ""):
        created = None
    outcome = (created or {}).get("outcome", "created" if created else "unknown")
    expected = intent or latest
    if outcome == "refused":
        value = {"status": "not_owned", "reason": "creation was refused; no create was sent, so it is left alone"}
    else:
        try:
            value = d.delete_deployment(conf, NAME, owned=lambda live: owns(live, expected, created))
        except d.ArmError:
            if outcome == "unknown":
                cleanup.record_resource(NAME, "deployment", owner_task=OWNER, delete_by=latest["delete_by"],
                                        status="create_outcome_unknown")
            raise
        item = next((r for r in cleanup.read_registry() if r.name == NAME and r.owner_task == OWNER
                     and r.status not in cleanup.DONE), None)
        if item:
            cleanup._mark(Path("evidence/RESOURCES.md"), item, value["status"])
    value = {"at": stamp(), "name": NAME, "create_outcome": outcome, **value}
    save(delete_path, value)
    return value


def split_path(split):
    return PACK / (FILES.get(split, split) + ".jsonl")


def rows(split):
    """The split's rows; with a candidate, its instructions replace each row's system prompt and nothing else."""
    found = [json.loads(line) for line in split_path(split).read_text(encoding="utf-8").splitlines() if line.strip()]
    if CANDIDATE is None:
        return found
    for row in found:
        if row["messages"][0]["role"] not in ("system", "developer"):
            raise ValueError(row["id"] + " has no system prompt to replace")
        row["messages"][0] = {**row["messages"][0], "content": CANDIDATE}
    return found


def timed(call):
    """Wrap a call_model so each episode records its model latency."""
    spent = []

    def wrapped(messages, tools):
        start = time.monotonic()
        try:
            return call(messages, tools)
        finally:
            spent.append(time.monotonic() - start)
    return wrapped, spent


def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def unanswered(episode):
    """An episode with no graded answer: a rate-limit refusal or a lifecycle stop. Only these are rerun."""
    return episode.get("outcome") == "stopped" or (episode.get("outcome") == "request_error"
                                                    and str(episode.get("error", "")).startswith("RateLimitError"))


def one(row, repeat, call, folder, identity):
    """One cached rollout, bound to its package and row (F797, F799). A cached episode is reused, never rerun
    for a better score, and a cached episode of another package or row is refused.

    An episode with no graded answer (unanswered) is rerun from the start, as score_r2 resends a request
    that was never sent. Each earlier attempt is kept whole, with its known usage, tool calls and latency,
    and the failing call's unknown usage is counted, not guessed (F801)."""
    row_sha = digest(row)
    cached = folder / (hashlib.sha256(f"{identity}|{row_sha}|{repeat}".encode()).hexdigest()[:24] + ".json")
    attempts = []
    if cached.exists():
        earlier = json.loads(cached.read_text(encoding="utf-8"))
        if earlier.get("package_sha256") != identity or earlier.get("row_sha256") != row_sha:
            raise RuntimeError(f"{cached.name} holds another package's or row's episode; refusing to reuse it")
        if not unanswered(earlier):
            return earlier
        attempts = earlier.pop("attempts", []) + [earlier]
    wrapped, spent = timed(call)
    start = time.monotonic()
    try:
        result = {"repeat_id": repeat, **al.rollout(row, wrapped, max_turns=SETTINGS["max_turns"])}
    except al.RolloutError as exc:  # a failed episode with what it spent and said, never retried for a better answer
        stopped = isinstance(exc.cause, Stopped)
        sent = exc.stage == "model" and (not stopped or isinstance(exc.cause, StoppedAfterCall))
        result = {"repeat_id": repeat, "case_id": row["id"], "score": 0.0,
                  "outcome": "stopped" if stopped else "grader_error" if exc.stage == "grader" else "request_error",
                  "error": str(exc), **exc.partial, "unknown_usage_calls": int(sent)}
    except Exception as exc:  # outside a model call and outside grading: a harness defect, what it spent is unknown
        result = {"repeat_id": repeat, "case_id": row["id"], "score": 0.0, "outcome": "harness_error",
                  "error": type(exc).__name__ + ": " + str(exc)[:300], "usage": None, "usage_unknown": True}
    if isinstance(result.get("final"), str):
        result["final_sha256"] = sha(result["final"])
    result.update(seconds=round(time.monotonic() - start, 1), model_seconds=round(sum(spent), 1), at=stamp(),
                  package_sha256=identity, row_sha256=row_sha)
    if attempts:
        result["attempts"] = attempts
    if result["outcome"] == "stopped" and not result.get("turns") and not result["unknown_usage_calls"]:
        return result  # nothing was sent, so there is no attempt to keep and the cache stays as it was
    cached.parent.mkdir(parents=True, exist_ok=True)
    cached.write_text(json.dumps(result), encoding="utf-8")
    return result


DEFECTS = ("grader_error", "harness_error")  # harness defects: unscored, and they fail the run


def summarize(observations, split, repeats):
    """Descriptive gate-1 style numbers on one split; never a gate record. Tokens, tool calls and latency
    include every earlier attempt of a rerun episode."""
    from fsi_ft.gates import gate1
    unscored = ("request_error", "stopped") + DEFECTS
    scored = [o for o in observations if o.get("outcome") not in unscored]
    attempts = [a for o in observations for a in o.get("attempts") or []]
    spent = observations + attempts
    g1 = gate1([{"case_id": o["case_id"], "repeat_id": o["repeat_id"], "score": o["score"]} for o in scored],
               rft=True, pass_threshold=al.PASS_THRESHOLD) if scored else None
    count = lambda key: {v: sum(str(o.get(key)) == v for o in observations) for v in sorted({str(o.get(key)) for o in observations})}
    tokens = lambda key: sum((e.get("usage") or {}).get(key, 0) for e in spent)
    elapsed = sorted(o.get("seconds", 0) + sum(a.get("seconds", 0) for a in o.get("attempts") or []) for o in observations)
    return {"split": split, "repeats": repeats, "episodes": len(observations),
            "request_errors": sum(o.get("outcome") == "request_error" for o in observations),
            "stopped": sum(o.get("outcome") == "stopped" for o in observations),
            "harness_errors": sum(o.get("outcome") in DEFECTS for o in observations),
            "failure_rate": round(sum(o["score"] < al.PASS_THRESHOLD for o in scored) / len(scored), 4) if scored else None,
            "full_passes": sum(o.get("outcome") == "passed" for o in scored),
            "outcomes": count("outcome"), "finish_reasons": count("finish_reason"),
            "episodes_with_tool_calls": sum((o.get("tool_calls") or 0) > 0 for o in observations),
            "tool_calls": sum(e.get("tool_calls") or 0 for e in spent),
            "mean_turns": round(sum(o.get("turns") or 0 for o in scored) / len(scored), 2) if scored else None,
            "earlier_attempts": len(attempts),
            "prompt_tokens": tokens("prompt_tokens"), "completion_tokens": tokens("completion_tokens"),
            "calls_with_unknown_usage": sum(e.get("unknown_usage_calls") or 0 for e in spent),
            "attempts_with_unknown_usage": sum(bool(e.get("usage_unknown")) for e in spent),
            "p95_episode_seconds": elapsed[max(0, int(.95 * len(elapsed)) - 1)] if elapsed else None,
            "gate1_descriptive": g1}


def admitted():
    """The pending lifecycle receipt of a live deployment of this lane, or SystemExit."""
    created, latest = receipt(PATHS[1]), pending(PATHS)
    if not created or created.get("outcome") != "created" or latest is None:
        raise SystemExit("No live deployment of this lane: run deploy first")
    return latest


def verify_live(conf):
    """The deployment about to be called is this lane's own instance of MODEL (F799): ARM shows the intent's
    model, SKU, capacity and workshop tag, and the createdAt the create receipt recorded."""
    from fsi_ft import deploy as d
    intent, created = receipt(PATHS[0]), receipt(PATHS[1])
    live = d.get_deployment(conf, NAME)
    model = live.get("properties", {}).get("model", {})
    if (intent or {}).get("model") != MODEL or model.get("name") != MODEL or not owns(live, intent, created) or (
            MODEL_VERSION is not None and model.get("version") != MODEL_VERSION):
        raise SystemExit("The live deployment is not this lane's instance of MODEL; refusing to score")
    return {"name": NAME, "model": model.get("name"), "version": model.get("version"), "sku": live.get("sku"),
            "state": live.get("properties", {}).get("provisioningState"),
            "created_at": (live.get("systemData") or {}).get("createdAt")}


def record_worker(release_after):
    """Record this scoring process for the sweep: its PID and start time, the lifecycle it scores and whether
    it promised to release the deployment (--release)."""
    import psutil
    me = psutil.Process()
    WORKER.parent.mkdir(parents=True, exist_ok=True)
    save(WORKER, {"at": stamp(), "pid": me.pid, "created": me.create_time(),
                  "lifecycle_at": (receipt(PATHS[0]) or {}).get("at"), "release": bool(release_after)})


def worker_alive(worker):
    """Whether the recorded worker still runs. Unknown counts as running, so the sweep then waits for delete_by."""
    import psutil
    try:
        return psutil.Process(int(worker["pid"])).create_time() == worker["created"]
    except psutil.NoSuchProcess:
        return False
    except (psutil.Error, KeyError, TypeError, ValueError):
        return True


def serving_jobs():
    """T92 jobs in the BuildCoordinator job registry that may still run serving.py, directly or through the launcher."""
    found = (receipt(path) for path in JOBS.glob("J*/job.json"))
    return sorted(j["id"] for j in found if j and j.get("task") == OWNER and j.get("status") in RUNNING
                  and re.search(r"serving\.py|t92-launch", j.get("command") or ""))


def sweep(*, clock=lambda: datetime.now(UTC), note=print):
    """The durable cleanup (F800, Q114), run by the t92-serving-sweep monitor every 10 minutes.

    Nothing pending: it writes nothing and signs in to nothing. A pending deployment is released once its
    delete-by time has passed (the lifecycle stops admitting attempts a margin before it and abandons any still
    running at it). It is released earlier only when the last scoring worker of this lifecycle promised a
    release, that worker is gone and no T92 serving job runs: a killed runner. A worker without --release (deploy,
    then smoke, then calibrate) keeps the deployment until its delete-by time."""
    latest = pending(PATHS)
    if latest is None:
        note("nothing pending")
        return None
    overdue = clock() >= datetime.fromisoformat(latest["delete_by"])
    worker, jobs = receipt(WORKER) or {}, serving_jobs()
    ours = worker.get("lifecycle_at") is not None and worker.get("lifecycle_at") == (receipt(PATHS[0]) or {}).get("at")
    alive = ours and worker_alive(worker)
    orphaned = ours and worker.get("release") is True and not alive and not jobs
    if not (overdue or orphaned):
        note("%s kept until %s: worker recorded %s, alive %s, serving jobs %s"
             % (latest["name"], latest["delete_by"], ours, alive, jobs or "none"))
        return None
    value = release(settings())
    note("released %s (past delete-by: %s, orphaned: %s): %s"
         % (latest["name"], overdue, orphaned, json.dumps(value)))
    return value


def write_episodes(path, observations):
    """Every episode in full (F812), gzip-compressed with a fixed timestamp so equal episodes give equal bytes."""
    part = path.with_name(path.name + ".part")
    with open(part, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as packed:
        for o in observations:
            packed.write((json.dumps(o, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8"))
    os.replace(part, path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def episodes_path(out):
    return out.with_name(out.stem + ".episodes.jsonl.gz")


def run(split, repeats, workers, limit, out, *, lifecycle=None, release_after=False):
    """Score one split with the live deployment. Results are bound to the package: the cache folder and the
    summary carry its SHA-256, and an existing summary of another package is never overwritten (F799). The
    summary's folder is created before any paid call (F810), and the full episodes are written beside it."""
    value = package()
    identity = digest(value)
    if out.exists() and (receipt(out) or {}).get("package_sha256") != identity:
        raise SystemExit(f"{out.name} holds another package's results: pass a new --out")
    out.parent.mkdir(parents=True, exist_ok=True)
    if not os.access(out.parent, os.W_OK):
        raise SystemExit(f"{out.parent} is not writable")
    latest = admitted()
    life = lifecycle or Lifecycle(latest["delete_by"])
    life.check()
    record_worker(release_after)
    conf = settings()
    live = verify_live(conf)
    data = rows(split)[:limit] if limit else rows(split)
    folder = CACHE / split / identity[:16]
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "package.json").write_text(json.dumps({"package_sha256": identity, **value}, indent=1), encoding="utf-8")
    api = client(conf, life.before_send)
    call = life.guard(al.chat_caller(api, NAME, effort=SETTINGS["reasoning_effort"],
                                     max_completion_tokens=SETTINGS["max_completion_tokens"]))
    try:
        jobs = [(row, r) for r in range(repeats) for row in data]
        with ThreadPoolExecutor(max_workers=workers) as pool:
            observations = list(pool.map(lambda job: one(job[0], job[1], call, folder, identity), jobs))
    finally:
        api.close()
    raw = episodes_path(out)
    keep = ("case_id", "row_sha256", "repeat_id", "score", "outcome", "passed", "total", "turns", "tool_calls", "finish_reason",
            "empty_answer", "final_sha256", "usage", "unknown_usage_calls", "seconds", "error")
    summary = {"at": stamp(), "owner_task": OWNER, "deployment": NAME, "model": MODEL, "label": LABEL,
               "settings": SETTINGS,
               "kind": (COMPARATOR_KIND.format(split=split, label=LABEL) if LANE != "incumbent"
                        else KIND[split] if CANDIDATE is None and CANDIDATE_TOOLS is None else CANDIDATE_KIND),
               "package_sha256": identity, "package": value,
               "live_deployment": live, "delete_by": latest["delete_by"],
               "episodes_file": raw.name, "episodes_sha256": write_episodes(raw, observations),
               "split_file": split_path(split).relative_to(ROOT).as_posix(),
               "split_file_sha256": hashlib.sha256(split_path(split).read_bytes()).hexdigest(),
               "cases": len(data), **summarize(observations, split, repeats),
               "episodes_detail": [{**{k: o.get(k) for k in keep},
                                    "attempts": [{k: a.get(k) for k in keep} for a in o.get("attempts") or []] or None}
                                   for o in observations]}
    save(out, summary)
    if summary["stopped"]:
        raise SystemExit(f"{summary['stopped']} episodes stopped by the lifecycle; the partial summary is in {out.name}")
    if summary["harness_errors"]:
        raise SystemExit(f"{summary['harness_errors']} episodes hit a grader or harness defect; see {out.name}")
    return summary


def scored_instructions(out, recorded, path=None):
    """The candidate instructions a summary was scored with (F1020), or None for the incumbent's prompt. They come
    from path, or else from the retained candidate beside the summary (candidates/*/instructions.md), and their
    SHA-256 must equal the package's instructions_sha256."""
    if recorded is None:
        if path is not None:
            raise SystemExit(f"{out.name} was scored with the incumbent's prompt: replay it without --instructions")
        return None
    for found in [path] if path is not None else sorted(out.parent.glob("candidates/*/instructions.md")):
        text = found.read_text(encoding="utf-8")
        if sha(text) == recorded:
            return text
    if path is not None:
        raise SystemExit(f"{path} is not the instructions {out.name} was scored with (instructions_sha256 {recorded})")
    raise SystemExit(f"{out.name} was scored with candidate instructions (instructions_sha256 {recorded}) and no "
                     "candidates/*/instructions.md beside it matches: pass them with --instructions")


def replay(out, instructions=None):
    """Regrade every graded episode of a summary from its episodes file alone (F812): the same row (by its hash),
    the same graded answer and the same grader, whose source must match the summary's package (F817). A candidate's
    summary is replayed with its instructions, from instructions or the retained candidate beside it, checked
    against the package (F1020). A graded episode without its answer or its row is a mismatch, never skipped.
    Returns the counts and any mismatch."""
    import repo_grader
    summary = receipt(out)
    raw = out.with_name(summary["episodes_file"])
    if hashlib.sha256(raw.read_bytes()).hexdigest() != summary["episodes_sha256"]:
        raise SystemExit(f"{raw.name} does not match the summary's episodes_sha256")
    key = GRADER.relative_to(ROOT).as_posix()
    if package()["sources"][key] != ((summary.get("package") or {}).get("sources") or {}).get(key):
        raise SystemExit(f"{key} differs from the grader {out.name} was scored with; refusing to replay")
    text = scored_instructions(out, (summary.get("package") or {}).get("instructions_sha256"), instructions)
    before = CANDIDATE
    use_instructions(text)
    try:
        by_hash = {digest(row): row for row in rows(summary["split"])}
    finally:
        use_instructions(before)
    episodes = [json.loads(line) for line in gzip.decompress(raw.read_bytes()).decode("utf-8").splitlines() if line]
    regraded, skipped, mismatches = 0, 0, []
    for e in episodes:
        if e.get("outcome") in ("request_error", "stopped") + DEFECTS:
            skipped += 1
            continue
        if not isinstance(e.get("final"), str):
            mismatches.append({"case_id": e.get("case_id"), "repeat_id": e.get("repeat_id"), "reason": "no final answer"})
            continue
        if sha(e["final"]) != e.get("final_sha256"):
            mismatches.append({"case_id": e["case_id"], "repeat_id": e["repeat_id"], "reason": "final_sha256"})
            continue
        if e.get("row_sha256") not in by_hash:
            mismatches.append({"case_id": e["case_id"], "repeat_id": e["repeat_id"], "reason": "row_sha256 not in the split"})
            continue
        graded = repo_grader.evaluate(e["final"], by_hash[e["row_sha256"]])
        regraded += 1
        if (graded["reward"], graded["outcome"]) != (e["score"], e["outcome"]):
            mismatches.append({"case_id": e["case_id"], "repeat_id": e["repeat_id"],
                               "recorded": [e["score"], e["outcome"]], "replayed": [graded["reward"], graded["outcome"]]})
    return {"summary": out.name, "episodes": len(episodes), "regraded": regraded, "ungraded_episodes": skipped,
            "mismatches": mismatches}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("action", choices=["deploy", "smoke", "calibrate", "baseline", "release", "sweep", "replay"])
    parser.add_argument("--hours", type=float, default=12)
    parser.add_argument("--capacity", type=int, default=100)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--out", type=Path, help="calibrate or baseline: the summary file (default: one file per package)")
    parser.add_argument("--summary", type=Path, help="replay: the summary whose episodes to regrade")
    parser.add_argument("--instructions", type=Path,
                        help="baseline: rescore an Agent Optimizer candidate whose instructions are in this file (R1); "
                             "replay: the instructions a candidate's summary was scored with (default: the retained "
                             "candidates/*/instructions.md beside it)")
    parser.add_argument("--tools", type=Path,
                        help="baseline: with --instructions, the candidate's tools.json (only descriptions may differ)")
    parser.add_argument("--release", action="store_true",
                        help="smoke, calibrate or baseline: release the deployment afterwards, whatever the outcome (F800)")
    parser.add_argument("--model", choices=sorted(LANES), default="incumbent",
                        help="the lane (AC10): the incumbent, or a comparator scored with the same agent; sweep checks every lane")
    args = parser.parse_args(argv)
    if args.tools and not args.instructions:
        raise SystemExit("--tools needs the candidate's --instructions too (its instructions.md)")
    if args.model != "incumbent":
        if args.instructions or args.action == "calibrate":
            raise SystemExit("a comparator runs the incumbent's agent unchanged: no --instructions and no calibrate")
        use_model(args.model)
    if args.action == "replay" and args.tools:
        raise SystemExit("replay regrades answers against their rows, which tools do not change: pass --instructions only")
    if args.instructions and args.action != "replay":
        if args.action != "baseline":
            raise SystemExit("--instructions rescores a candidate on development, or replays its summary: "
                             "use it with baseline or replay only")
        use_instructions(args.instructions.read_text(encoding="utf-8"))
        if args.tools:
            use_tools(json.loads(args.tools.read_text(encoding="utf-8")))
    try:
        if args.action == "deploy":
            result = deploy(settings(), args.hours, args.capacity)
            print(json.dumps({"name": NAME, "state": result.get("properties", {}).get("provisioningState")}))
        elif args.action == "release":
            print(json.dumps(release(settings())))
        elif args.action == "sweep":
            for lane in LANES:
                use_model(lane)
                sweep()
        elif args.action == "replay":
            result = replay(args.summary, args.instructions)
            print(json.dumps(result))
            if result["mismatches"]:
                raise SystemExit(1)
        elif args.action == "smoke":
            summary = run("validation", 1, 1, 1, SERVING / "smoke.json", release_after=args.release)
            print(json.dumps({k: summary[k] for k in ("outcomes", "finish_reasons", "tool_calls", "mean_turns")}))
        else:
            split, folder = ("validation", "calibration") if args.action == "calibrate" else ("development", "r0")
            if args.instructions:
                folder = "r1"
            if LANE != "incumbent":
                folder = "comparators/" + LANE
            out = args.out or EVIDENCE / folder / (split + "-" + digest(package())[:16] + ".json")
            summary = run(split, args.repeats, args.workers, None, out, release_after=args.release)
            print(json.dumps({k: summary[k] for k in ("episodes", "failure_rate", "outcomes", "tool_calls")}))
    finally:
        if args.release and args.action in ("smoke", "calibrate", "baseline"):
            print(json.dumps(release(settings())))


if __name__ == "__main__":
    main()
