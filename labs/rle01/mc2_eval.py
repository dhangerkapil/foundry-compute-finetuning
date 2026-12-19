"""Serving-path paired eval of the RL-trained FSI Intake Desk adapters (T106).

Runs T102's tool loop against the Managed Compute LoRA target that
``mc2_serve.py`` created: the untuned base by the target's deployment name,
and each RL adapter by its adapter deployment's name, all on the same GPUs.

The contract is the one behind evidence/v2/rle/paired-eval.json:
- the same token-level ``DeskEnv`` (``pt_adapter.build_env``): the same
  renderer (qwen3_8_disable_thinking), system prompt, tools, turn and tool-call
  limits, 32,768-token trajectory limit, parse-failure scoring and grader;
- every development case in the frozen schedule, 3 seeded rollouts each,
  seed per turn = eval_seed(case, rollout) * 100 + turn, temperature 1.0,
  top_p 1.0, at most 2,048 sampled tokens per turn;
- infrastructure failures are recorded and excluded, never scored as 0;
- ``run_route_a.paired``: case-level paired difference with a case-bootstrap
  95% percentile interval (10,000 resamples, seed 20261215).

Serving path (``--route``, chosen up front; the run never switches route):

- ``chat`` (default, the route the T106 run used): the env's rendered prompt is
  split back into its messages and sent to
  ``POST {host}/managed-deployments/<deployment>/v1/chat/completions`` with
  ``chat_template_kwargs: {enable_thinking: false}`` and
  ``return_token_ids: true``. The server re-renders the messages with the
  model's chat template; each turn records ``prompt_ids_exact`` (server
  ``prompt_token_ids`` equal to the env's observation tokens). The sampled
  ``token_ids`` (ending in the stop token when the reply stops) are the action
  passed to ``env.step``, as in training.
- ``openai`` or ``managed-deployments``: the raw rendered prompt on a
  ``/completions`` route; the returned text is re-encoded and the stop token
  appended. The T106 target answered 404 on both, so the T106 run did not use
  them.

If the probe on the chosen route fails, the run stops with the error recorded.
Each run writes to its own folder (``--out``, the folder ``mc2_serve.py``
created), and resuming keeps only ledger rows whose deployment and seed match
this run under an identical manifest. The manifest binds the episode contract
(system prompt hash, turn, tool-call and trajectory limits, tools, grader
fingerprint and a hash of the eval code), and episodes with no manifest are
never reused.

Run with the programmed-x64 venv (it has the renderer and tokenizer).
"""
from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "harness"))

from labs.rle01 import pt_adapter as pa  # noqa: E402
from labs.rle01 import run_route_a as ra  # noqa: E402
from labs.rle01.fsi_desk import desk  # noqa: E402

REQUEST_TIMEOUT = 240
CONCURRENCY = 32


GEN_SUFFIX = "<|im_start|>assistant\n<think>\n\n</think>\n\n"


def split_prompt(prompt: str) -> list[dict]:
    """Split a rendered Qwen prompt back into role/content messages (content kept verbatim)."""
    if not prompt.endswith(GEN_SUFFIX):
        raise ValueError("prompt does not end with the no-thinking generation suffix")
    body = prompt[: -len(GEN_SUFFIX)]
    messages = []
    for seg in body.split("<|im_start|>")[1:]:
        role, _, rest = seg.partition("\n")
        content = rest[: rest.rindex("<|im_end|>")]
        if role == "assistant" and content.startswith("<think>\n\n</think>\n\n"):
            content = content[len("<think>\n\n</think>\n\n"):]  # the server template adds it back
        messages.append({"role": role, "content": content})
    return messages


class Serving:
    def __init__(self):
        import httpx
        from azure.identity import AzureCliCredential, get_bearer_token_provider
        from fsi_ft.config import Settings
        self.settings = Settings.load(ROOT / ".env")
        cred = AzureCliCredential(tenant_id=self.settings.tenant_id, process_timeout=120)
        self.token = get_bearer_token_provider(cred, "https://ai.azure.com/.default")
        self.safety_token = get_bearer_token_provider(cred, "https://cognitiveservices.azure.com/.default")
        base = self.settings.openai_endpoint.rstrip("/")
        self.base = base if base.endswith("/openai/v1") else base.split("/openai")[0] + "/openai/v1"
        self.http = httpx.Client(timeout=REQUEST_TIMEOUT)

        self.route = "chat"

    def host(self) -> str:
        return self.base.split("/openai")[0]

    def ping(self, model: str) -> dict:
        """One tiny chat call on the managed deployments route (the eval's route), for readiness polling."""
        started = time.monotonic()
        try:
            r = self.http.post(self.host() + f"/managed-deployments/{model}/v1/chat/completions",
                               json={"model": model, "messages": [{"role": "user", "content": "Reply OK."}],
                                     "max_tokens": 8, "chat_template_kwargs": {"enable_thinking": False}},
                               headers={"Authorization": "Bearer " + self.token()}, timeout=60)
            status = r.status_code
        except Exception as exc:  # noqa: BLE001 - recorded by the caller
            return {"model": model, "ok": False, "error": f"{type(exc).__name__}: {str(exc)[:200]}"}
        return {"model": model, "ok": r.is_success, "status": status,
                "seconds": round(time.monotonic() - started, 2)}

    def url(self, model: str) -> str:
        if self.route == "openai":
            return self.base + "/completions"
        # Managed deployments route (every MC deployment); model still names the deployment.
        return self.base.split("/openai")[0] + f"/managed-deployments/{model}/v1/completions"

    def chat(self, model: str, prompt: str, seed: int) -> dict:
        """Chat route: the rendered prompt split back into its messages; the server's template re-renders them."""
        body = {"model": model, "messages": split_prompt(prompt), "max_tokens": ra.MAX_SAMPLE_TOKENS,
                "temperature": 1.0, "top_p": 1.0, "seed": seed,
                "chat_template_kwargs": {"enable_thinking": False}, "return_token_ids": True}
        for attempt in range(4):
            # The /openai/v1 gateway rejects chat_template_kwargs (400); the managed deployments route passes it.
            r = self.http.post(self.base.split("/openai")[0] + f"/managed-deployments/{model}/v1/chat/completions", json=body,
                               headers={"Authorization": "Bearer " + self.token()})
            if r.status_code in (404, 429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(5 * (attempt + 1))
                continue
            if not r.is_success:
                raise RuntimeError(f"chat HTTP {r.status_code}: {r.text[:300]}")
            out = r.json()
            ch = out["choices"][0]
            # The server's tool parser empties message.content when the reply is a tool call, so
            # the sampled token ids (vLLM return_token_ids) are the action, as in training.
            if ch.get("token_ids") is None:
                raise RuntimeError("chat reply has no token_ids")
            return {"choices": [{"text": None, "token_ids": ch["token_ids"], "finish_reason": ch.get("finish_reason")}],
                    "usage": out.get("usage"), "prompt_token_ids": out.get("prompt_token_ids")}
        raise RuntimeError("chat retries exhausted")

    def complete(self, model: str, prompt: str, seed: int) -> dict:
        if self.route == "chat":
            return self.chat(model, prompt, seed)
        body = {"model": model, "prompt": prompt, "max_tokens": ra.MAX_SAMPLE_TOKENS, "temperature": 1.0,
                "top_p": 1.0, "seed": seed}
        for attempt in range(4):
            r = self.http.post(self.url(model), json=body,
                               headers={"Authorization": "Bearer " + self.token()})
            if r.status_code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(5 * (attempt + 1))
                continue
            if not r.is_success:
                raise RuntimeError(f"completions HTTP {r.status_code}: {r.text[:300]}")
            return r.json()
        raise RuntimeError("completions retries exhausted")


async def rollout(sv: Serving, pool, renderer, task: dict, model: str, seed: int) -> dict:
    tok = renderer.tokenizer
    env = pa.build_env(renderer, task)
    observation, stop = await env.initial_observation()
    loop = asyncio.get_running_loop()
    turns, texts, reward, metrics, done = [], [], 0.0, {}, False
    try:
        for turn in range(pa.MAX_TURNS + 1):
            ids = [t for c in observation.chunks for t in c.tokens]
            prompt = tok.decode(ids)
            exact = None
            started = time.monotonic()
            body = await loop.run_in_executor(pool, sv.complete, model, prompt, seed * 100 + turn)
            choice = body["choices"][0]
            if choice.get("token_ids") is not None:
                action = list(choice["token_ids"])
                text = tok.decode(action)
                exact = body.get("prompt_token_ids") == ids
            else:
                text = choice.get("text") or ""
                action = tok.encode(text, add_special_tokens=False)[:ra.MAX_SAMPLE_TOKENS]
                if choice.get("finish_reason") == "stop":
                    action = action + list(stop)
            texts.append(text)
            usage = body.get("usage") or {}
            turns.append({"prompt_tokens": usage.get("prompt_tokens", len(ids)),
                          "completion_tokens": usage.get("completion_tokens"), "finish": choice.get("finish_reason"),
                          "seconds": round(time.monotonic() - started, 2), "prompt_ids_exact": exact})
            step = await env.step(action)
            reward += step.reward
            metrics = step.metrics
            observation, stop = step.next_observation, step.next_stop_condition
            if step.episode_done:
                done = True
                break
        if not done:
            raise ValueError("Episode did not end within its turn limit")
        return {"case_id": task["case_id"], "bucket": task["bucket"], "subtask": task["subtask"],
                "reward": reward, "metrics": metrics, "turns": turns, "output_text": "\n".join(texts)}
    finally:
        await env.close()


async def evaluate(sv, renderer, arm: str, model: str, ledger: ra.Ledger, concurrency: int,
                   rollouts: int = ra.EVAL_ROLLOUTS, prior: dict | None = None) -> list[dict]:
    gate = asyncio.Semaphore(concurrency)
    pool = ThreadPoolExecutor(max_workers=concurrency)

    async def one(index, task, r):
        async with gate:
            seed = ra.eval_seed(index, r)
            try:
                receipt = await rollout(sv, pool, renderer, task, model, seed)
                row = {"arm": arm, "model": model, "rollout": r, "seed": seed, "status": "ok", **receipt}
            except Exception as exc:  # noqa: BLE001 - recorded, excluded and counted
                row = {"arm": arm, "model": model, "rollout": r, "seed": seed, "status": "error",
                       "case_id": task["case_id"], "bucket": task["bucket"], "subtask": task["subtask"],
                       "error": f"{type(exc).__name__}: {str(exc)[:300]}"}
            ledger.write(row)
            return row
    prior = prior or {}
    kept = [prior[(arm, t["case_id"], r)] for t in ra.eval_plan() for r in range(rollouts) if (arm, t["case_id"], r) in prior]
    jobs = [one(i, t, r) for i, t in enumerate(ra.eval_plan()) for r in range(rollouts) if (arm, t["case_id"], r) not in prior]
    return kept + list(await asyncio.gather(*jobs))


def load_prior(path: Path, arms: dict[str, str], rollouts: dict[str, int]) -> dict:
    """Scored episodes an interrupted run of *this* run may keep: status ok, the arm's current deployment,
    the seed the plan gives that case and rollout, and one row per key (the first one written)."""
    seeds = {(t["case_id"], r): ra.eval_seed(i, r)
             for i, t in enumerate(ra.eval_plan()) for r in range(max(rollouts.values()))}
    prior: dict = {}
    if not path.exists():
        return prior
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        arm, case_id, r = row.get("arm"), row.get("case_id"), row.get("rollout")
        key = (arm, case_id, r)
        if (row.get("status") == "ok" and arm in arms and row.get("model") == arms[arm]
                and isinstance(r, int) and r < rollouts[arm] and row.get("seed") == seeds.get((case_id, r))
                and key not in prior):
            prior[key] = row
    return prior


CS_API_VERSION = "2024-09-01"


def sha(text: str) -> str:
    import hashlib
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def safety(sv: Serving, rows_by_arm: dict[str, list[dict]], receipts: Path | None = None) -> dict:
    """G4 Content Safety: the packet (input, once per case, same for every arm) and each episode's generated text.
    Each check's outcome goes to ``receipts`` (JSONL keyed by case, arm, rollout and a SHA-256 of the checked
    text); the aggregate is derived from the same objects."""
    import httpx
    from fsi_ft.content_safety import ContentSafety, summarize
    http = httpx.Client(timeout=30)

    def post(path, body):
        r = http.post(sv.settings.openai_endpoint.split("/openai")[0].rstrip("/") + "/contentsafety/" + path,
                      params={"api-version": CS_API_VERSION}, json=body,
                      headers={"Authorization": "Bearer " + sv.safety_token()})
        if not r.is_success:
            raise RuntimeError(f"Content Safety HTTP {r.status_code}")
        return r.json()
    cs = ContentSafety(post=post)
    packets = {t["case_id"]: t["public"]["packet"] for t in ra.eval_plan()}
    with ThreadPoolExecutor(max_workers=8) as pool:
        inputs = dict(zip(packets, pool.map(lambda p: cs.check_input([{"role": "user", "content": p}]),
                                            packets.values())))
        out = {}
        for arm, rows in rows_by_arm.items():
            outs = list(pool.map(lambda r: cs.check_output(r.get("output_text") or "") if r["status"] == "ok"
                                 else None, rows))
            checked = [{"input_safety": inputs[r["case_id"]], "output_safety": o,
                        "error": None if r["status"] == "ok" else r.get("error")} for r, o in zip(rows, outs)]
            if receipts is not None:
                with receipts.open("a", encoding="utf-8") as fh:
                    for r, o in zip(rows, outs):
                        fh.write(json.dumps({"kind": "output", "arm": arm, "case_id": r["case_id"],
                                             "rollout": r["rollout"], "text_sha256": sha(r.get("output_text") or ""),
                                             "result": o, "error": None if r["status"] == "ok" else r.get("error")},
                                            sort_keys=True) + "\n")
            s = summarize(checked)
            s["output_failed"] = sum(1 for o in outs if o and o.get("passed") is False)
            s["output_errors"] = sum(1 for o in outs if o and o.get("passed") is None)
            out[arm] = s
    if receipts is not None:
        with receipts.open("a", encoding="utf-8") as fh:
            for case_id, v in inputs.items():
                fh.write(json.dumps({"kind": "input", "case_id": case_id, "text_sha256": sha(packets[case_id]),
                                     "result": v}, sort_keys=True) + "\n")
    inp = list(inputs.values())
    out["inputs"] = {"cases": len(inp), "passed": sum(v["passed"] is True for v in inp),
                     "failed": sum(v["passed"] is False for v in inp), "errors": sum(v["passed"] is None for v in inp),
                     "shield_attacks": sum(bool((v.get("shield") or {}).get("attack_detected")) for v in inp),
                     "note": "Packets are synthetic and include deliberate in-packet instructions (honeypot bait); "
                             "the same inputs go to every arm."}
    out["receipts"] = {"file": receipts.name if receipts else None, "api_version": CS_API_VERSION,
                       "threshold": cs.threshold, "checked_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    return out


def arm_settings(ready: dict, args) -> tuple[dict, dict, dict]:
    target = ready["target"]
    adapters = ready["adapters"]
    step20 = next(n for n, m in adapters.items() if "pilot-step-20" in m)
    smoke = next(n for n, m in adapters.items() if "817539fe-final" in m)
    arms = {"base": target, "step20": step20, "rlesmoke": smoke}
    rollouts = {"base": ra.EVAL_ROLLOUTS, "step20": ra.EVAL_ROLLOUTS, "rlesmoke": args.rlesmoke_rollouts}
    conc = {"base": args.concurrency, "step20": args.concurrency, "rlesmoke": max(1, args.concurrency // 2)}
    return arms, rollouts, conc


ROUTES = {"chat": "POST {host}/managed-deployments/<deployment>/v1/chat/completions, split messages, "
                  "chat_template_kwargs enable_thinking false, return_token_ids true; sampled token_ids are the action",
          "openai": "POST {endpoint}/openai/v1/completions, raw rendered prompt",
          "managed-deployments": "POST {host}/managed-deployments/<deployment>/v1/completions, raw rendered prompt"}


def eval_contract() -> dict:
    """The episode contract a scored row depends on: the live policy, tool and environment settings, the grader
    fingerprint and a hash of the eval code itself. Any change means old rows are not comparable."""
    import hashlib
    import inspect
    src = hashlib.sha256()
    for path in (Path(pa.__file__), Path(ra.__file__), Path(__file__)):
        src.update(path.name.encode() + b"\0" + path.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return {"system_sha256": sha(pa.SYSTEM), "max_turns": pa.MAX_TURNS, "max_tool_calls": pa.MAX_TOOL_CALLS,
            "max_trajectory_tokens": inspect.signature(pa.build_env).parameters["max_trajectory_tokens"].default,
            "tools": sorted(desk.TOOLS), "grader_fingerprint": desk.grader_fingerprint(),
            "eval_sources_sha256": src.hexdigest(), "episode_inputs_sha256": episode_inputs_sha256()}


def episode_inputs_sha256() -> str:
    """Hash of what every planned episode starts from: the composed system prompt (SYSTEM plus the per-subtask
    contract, whose extraction instruction is read from the round-3 training files), the tool specs and the
    user packet. Re-read from disk each call, so a changed instruction file changes the hash."""
    import hashlib
    pa.source_instruction.cache_clear()
    h = hashlib.sha256()
    for task in ra.eval_plan():
        specs = [t.to_spec() for t in pa.DeskEpisode(task).tools()]
        h.update(json.dumps({"case_id": task["case_id"], "system": pa.system_prompt(task), "tools": specs,
                             "packet": task["public"]["packet"]}, sort_keys=True, default=str).encode() + b"\0")
    return h.hexdigest()


def check_resume(out: Path, manifest: dict) -> str | None:
    """None when this run may start or resume in ``out`` (writing the manifest if new), else the refusal reason.
    Episodes are only kept under the identical manifest; episodes without one are never reused."""
    data, episodes = out / "data.json", out / "episodes.jsonl"
    if data.exists():
        if json.loads(data.read_text(encoding="utf-8")) != manifest:
            return "data.json differs from this run's manifest"
        return None
    if episodes.exists() and episodes.read_text(encoding="utf-8").strip():
        return "episodes.jsonl has rows but no data.json records the contract they were scored under"
    data.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return None


def run_manifest(ready: dict, args, arms: dict, rollouts: dict, conc: dict, route: str) -> dict:
    """What this run measures. A resume must find the same manifest, or it refuses."""
    return ra.stage_manifest("g1") | {"contract": eval_contract()} | {
        "stage": "mc2-serving", "run_id": ready.get("run_id"), "target": ready["target"], "adapters": ready["adapters"],
        "route": route, "route_detail": ROUTES[route], "renderer": pa.RENDERER, "policy_tokenizer": pa.MODEL,
        "cases": len(ra.eval_plan()), "max_sample_tokens": ra.MAX_SAMPLE_TOKENS, "temperature": 1.0, "top_p": 1.0,
        "arms": {a: {"deployment": arms[a], "rollouts_per_case": rollouts[a], "concurrency": conc[a]} for a in arms},
        "staged": bool(args.staged)}


async def main_async(args) -> int:
    out = args.out
    ready = json.loads((out / "ready.json").read_text(encoding="utf-8"))
    arms, rollouts, conc = arm_settings(ready, args)
    target = arms["base"]
    renderer = pa.get_renderer()
    sv = Serving()
    sv.route = args.route
    if args.safety_only:
        rows_by_arm: dict[str, list[dict]] = {}
        for line in (out / "episodes.jsonl").read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            rows_by_arm.setdefault(row["arm"], []).append(row)
        receipts = out / "safety-receipts.jsonl"
        if receipts.exists():
            raise SystemExit(f"{receipts} exists; refusing to overwrite")
        result = safety(sv, rows_by_arm, receipts)
        (out / "safety-recheck.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(result, indent=2), flush=True)
        return 0

    # One probe call on the chosen route; no automatic switch to another route.
    plan = ra.eval_plan()
    env = pa.build_env(renderer, plan[0])
    ob, _ = await env.initial_observation()
    await env.close()
    probe_ids = [t for c in ob.chunks for t in c.tokens]
    probe = {"ok": False, "route": args.route, "attempts": []}
    try:
        body = sv.complete(target, renderer.tokenizer.decode(probe_ids), 1)
        ch = body["choices"][0]
        text = ch.get("text") if ch.get("token_ids") is None else renderer.tokenizer.decode(ch["token_ids"])
        probe.update(ok=True, finish=ch.get("finish_reason"), usage=body.get("usage"),
                     starts_with_tool_call=(text or "").lstrip().startswith("<tool_call>"),
                     prompt_ids_exact=None if body.get("prompt_token_ids") is None
                     else body["prompt_token_ids"] == probe_ids)
    except Exception as exc:  # noqa: BLE001
        probe["attempts"].append({"route": args.route, "error": f"{type(exc).__name__}: {str(exc)[:400]}"})
    (out / "probe.json").write_text(json.dumps(probe, indent=2), encoding="utf-8")
    print("probe", probe, flush=True)
    if not probe["ok"]:
        args.keep_target = True  # the serve script's delete-by wait still applies
        return 2

    manifest = run_manifest(ready, args, arms, rollouts, conc, args.route)
    refusal = check_resume(out, manifest)
    if refusal:
        args.keep_target = True
        print(refusal + "; refusing to resume", flush=True)
        return 3

    # Resume: only this run's scored episodes are kept (an interrupted run re-runs only the rest).
    prior = load_prior(out / "episodes.jsonl", arms, rollouts)
    ledger = ra.Ledger(out / "episodes.jsonl")
    started = time.monotonic()
    order = [("base", "step20"), ("rlesmoke",)] if args.staged else [("base", "step20", "rlesmoke")]
    rows_by_arm = {}
    for group in order:
        results = await asyncio.gather(*[evaluate(sv, renderer, a, arms[a], ledger, conc[a], rollouts[a], prior)
                                       for a in group])
        rows_by_arm.update(dict(zip(group, results)))
        print("done", group, round(time.monotonic() - started), "s", flush=True)
    summary = {"what": "Serving-path paired eval on Managed Compute: base (target name) versus RL adapters",
               "grader": desk.GRADER_VERSION, "run_id": ready.get("run_id"), "route": sv.route, "probe": probe,
               "elapsed_seconds": round(time.monotonic() - started, 1),
               "arms": {a: {"deployment": arms[a], "rollouts_per_case": rollouts[a], "concurrency": conc[a],
                            **ra.summarize(rows)} for a, rows in rows_by_arm.items()},
               "paired": {"step20_vs_base": ra.paired(rows_by_arm["base"], rows_by_arm["step20"]),
                          "rlesmoke_vs_base_descriptive": ra.paired(rows_by_arm["base"], rows_by_arm["rlesmoke"])}}
    (out / "paired-eval.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary["paired"], indent=2), flush=True)
    receipts = out / "safety-receipts.jsonl"
    # A resumed run rechecks every row, so receipts from an interrupted G4 step are replaced, not appended to.
    receipts.unlink(missing_ok=True)
    try:
        summary["content_safety"] = safety(sv, rows_by_arm, receipts)
    except Exception as exc:  # noqa: BLE001 - recorded; G4 then reads as not run
        summary["content_safety"] = {"error": f"{type(exc).__name__}: {str(exc)[:300]}"}
    (out / "paired-eval.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True,
                    help="the run folder mc2_serve.py created (it holds ready.json)")
    ap.add_argument("--route", choices=sorted(ROUTES), default="chat")
    ap.add_argument("--concurrency", type=int, default=CONCURRENCY)
    ap.add_argument("--rlesmoke-rollouts", type=int, default=ra.EVAL_ROLLOUTS,
                    help="rollouts per case for the descriptive RLE smoke arm")
    ap.add_argument("--staged", action="store_true", help="base and step20 first, then the RLE smoke adapter")
    ap.add_argument("--safety-only", action="store_true",
                    help="no serving calls: run the G4 Content Safety checks on an existing episodes.jsonl")
    args = ap.parse_args(argv)
    try:
        return asyncio.run(main_async(args))
    finally:
        if not args.safety_only and not getattr(args, "keep_target", False):
            ready = json.loads((args.out / "ready.json").read_text(encoding="utf-8"))
            (args.out / "eval-done.json").write_text(json.dumps(
                {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "run_id": ready.get("run_id")}),
                encoding="utf-8")

if __name__ == "__main__":
    sys.exit(main())
