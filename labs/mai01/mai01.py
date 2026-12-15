"""MAI-1 helpers: list, deploy, call and clean up the MAI models in Microsoft Foundry.

Every function reads the private .env through `load_settings()` and authenticates with
Microsoft Entra ID through the Azure CLI sign-in. Nothing here stores keys or tokens.
"""
from __future__ import annotations

import asyncio
import base64
import json
import os
import re
import time
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import requests
from azure.identity import AzureCliCredential
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[2]
ARM = "https://management.azure.com"
ARM_API = "2024-10-01"
COG_SCOPE = "https://cognitiveservices.azure.com/.default"
ARM_SCOPE = "https://management.azure.com/.default"
MAI_PATTERN = re.compile(r"^(MAI-|Microsoft-Decision)", re.IGNORECASE)
TAGS = {"workshop": "fsi-ft", "owner-task": "T101"}
MAI_THINKING_ACCESS = "https://aka.ms/mai-thinking-1-access"


def output_dir() -> Path:
    """Where a run writes its records: the git-ignored outputs/mai01/ by default.

    Only the workshop's own build run sets MAI01_BUILD=1 to write to the committed evidence/v2/mai/."""
    import os
    if os.environ.get("MAI01_BUILD") == "1":
        return ROOT / "evidence" / "v2" / "mai"
    return ROOT / "outputs" / "mai01"


def thinking_quota_hint(quota: list[dict[str, Any]]) -> str:
    """Tell the learner whether MAI-Thinking-1 can be deployed, and where to ask if not."""
    rows = [q for q in quota if "MAI-Thinking-1" in q["quota"] and "GlobalStandard" in q["quota"]]
    if rows and all((q["limit"] or 0) > 0 for q in rows):
        return f"MAI-Thinking-1 quota limit {rows[0]['limit']}: no request needed."
    return ("MAI-Thinking-1 quota is 0 or missing in this subscription. Request access at "
            f"{MAI_THINKING_ACCESS} and rerun Step 1 once it is granted; Step 2 will be refused until then.")

_cred = AzureCliCredential(process_timeout=300)
_tokens: dict[str, Any] = {}
_private: set[str] = set()


def _token(scope: str) -> str:
    tok = _tokens.get(scope)
    if tok is None or tok.expires_on - time.time() < 300:
        tok = _tokens[scope] = _cred.get_token(scope)
    return tok.token


@dataclass
class Settings:
    subscription: str
    resource_group: str
    account: str
    location: str

    @property
    def account_id(self) -> str:
        return (f"/subscriptions/{self.subscription}/resourceGroups/{self.resource_group}"
                f"/providers/Microsoft.CognitiveServices/accounts/{self.account}")


def load_settings(env_path: Path | None = None) -> Settings:
    """Read .env. The region is taken from the Foundry resource itself by services_endpoint()."""
    env = dotenv_values(env_path or ROOT / ".env")
    return Settings(env["AZURE_SUBSCRIPTION_ID"], env["AZURE_RESOURCE_GROUP"],
                    env["FOUNDRY_ACCOUNT_NAME"], env.get("AZURE_LOCATION") or "eastus2")


def new_run_id() -> str:
    """Month, day, hour, minute plus 6 random hex characters, so two learners never share deployment names."""
    import secrets
    return time.strftime("%m%d%H%M") + "-" + secrets.token_hex(3)


def _arm(method: str, path: str, body: dict | None = None, api: str = ARM_API) -> requests.Response:
    sep = "&" if "?" in path else "?"
    return requests.request(method, f"{ARM}{path}{sep}api-version={api}", json=body, timeout=120,
                            headers={"Authorization": f"Bearer {_token(ARM_SCOPE)}"})


def services_endpoint(s: Settings) -> str:
    """The account's https://<subdomain>.services.ai.azure.com root, read from ARM.

    Also sets s.location to the resource's real region, because deployments are created there whatever
    AZURE_LOCATION says; the catalog and quota queries then describe the region you actually deploy in."""
    r = _arm("GET", s.account_id)
    r.raise_for_status()
    j = r.json()
    sub = j["properties"]["customSubDomainName"]
    _private.add(sub)
    actual = j["location"].replace(" ", "").lower()
    if actual != s.location.replace(" ", "").lower():
        print(f"Note: AZURE_LOCATION is {s.location} but the Foundry resource is in {actual}; using {actual}.")
    s.location = actual
    return f"https://{sub}.services.ai.azure.com"


# ---------- Step 1: catalog, quota and lifecycle ----------

def list_mai_catalog(s: Settings) -> list[dict[str, Any]]:
    """MAI and Microsoft-Decision models in the region's catalog, one row per model version."""
    r = _arm("GET", f"/subscriptions/{s.subscription}/providers/Microsoft.CognitiveServices/locations/{s.location}/models")
    r.raise_for_status()
    rows: dict[tuple, dict] = {}
    for item in r.json().get("value", []):
        m = item.get("model", {})
        if not MAI_PATTERN.match(m.get("name", "")):
            continue
        key = (m["name"], m.get("version"))
        row = rows.setdefault(key, {
            "name": m["name"], "version": m.get("version"), "format": m.get("format"),
            "lifecycle": m.get("lifecycleStatus"),
            "inference_retirement": (m.get("deprecation") or {}).get("inference"),
            "fine_tune_retirement": (m.get("deprecation") or {}).get("fineTune"),
            "skus": sorted({k["name"] for k in m.get("skus", [])}),
            "capabilities": m.get("capabilities", {}), "kinds": []})
        row["kinds"].append(item.get("kind"))
    return sorted(rows.values(), key=lambda x: x["name"])


def mai_quota(s: Settings) -> list[dict[str, Any]]:
    """Per-model quota rows (current use and limit) for MAI and Microsoft-Decision models."""
    r = _arm("GET", f"/subscriptions/{s.subscription}/providers/Microsoft.CognitiveServices/locations/{s.location}/usages")
    r.raise_for_status()
    out = []
    for u in r.json().get("value", []):
        name = u["name"]["value"]
        if re.search(r"MAI-|Microsoft-Decision", name):
            out.append({"quota": name, "used": u.get("currentValue"), "limit": u.get("limit"), "unit": u.get("unit")})
    return out


# ---------- Step 2: deploy and delete ----------

# Ownership receipts, keyed by the full ARM resource ID of each deployment this notebook tried to create.
# Each receipt holds a random creation token that deploy() also writes into the deployment's tags.
# Clean-up deletes a deployment only when the live resource still carries that exact token and model,
# so a same-named deployment in another account, a replacement, or one created by someone else after a
# lost PUT is never deleted.
#
# Each kernel keeps its receipts in its own git-ignored file, outputs/mai01/receipts/<run_id>.json, and holds
# an OS lock on <run_id>.lock for as long as the kernel lives. Only this kernel's receipts authorise deletes,
# so a second notebook open on the same checkout can never delete the first one's deployments, and no kernel
# ever overwrites another's file. A closed kernel's receipts are adopted only on request (recover_receipts),
# and only once its lock is free, which proves that kernel has exited.
OWNER_TAG = "mai01-creation"
_owned: dict[str, dict[str, Any]] = {}
_RECEIPT_DIR = ROOT / "outputs" / "mai01" / "receipts"
_session: dict[str, Any] = {"run_id": None, "lock": None}


def _deployment_id(s: Settings, name: str) -> str:
    return f"{s.account_id}/deployments/{name}".lower()


def _try_lock(path: Path):
    """Take an exclusive, non-blocking OS lock on path. Returns the open handle, or None if another holds it.
    The OS releases the lock when the process exits, so a crashed kernel never leaves a stale lock."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fh = open(path, "a+b")
    try:
        if os.name == "nt":
            import msvcrt
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return fh
    except OSError:
        fh.close()
        return None


def _write_atomic(path: Path, data: Any) -> None:
    tmp = path.with_suffix(f".{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _persist() -> None:
    if not _session["run_id"]:
        return
    try:
        _write_atomic(_RECEIPT_DIR / f"{_session['run_id']}.json", _owned)
    except OSError:
        pass  # receipts are a convenience for restarts; the in-memory record still protects this kernel


def _drop_session_files(run_id: str, lock) -> None:
    (_RECEIPT_DIR / f"{run_id}.json").unlink(missing_ok=True)
    if lock is not None:
        lock.close()
    try:
        (_RECEIPT_DIR / f"{run_id}.lock").unlink(missing_ok=True)
    except OSError:
        pass  # another kernel just opened it; harmless


def start_session(run_id: str) -> None:
    """Make run_id this kernel's receipt session. A setup-cell rerun in the same kernel carries the receipts
    it already holds into the new session, so Step 6 still cleans them."""
    lock = _try_lock(_RECEIPT_DIR / f"{run_id}.lock")
    if lock is None:
        raise RuntimeError(f"run {run_id} is already open in another kernel")
    old_id, old_lock = _session["run_id"], _session["lock"]
    _session.update(run_id=run_id, lock=lock)
    _persist()
    if old_id and old_id != run_id:
        _drop_session_files(old_id, old_lock)


def _session_open(run_id: str) -> bool:
    if run_id == _session["run_id"]:
        return True
    lock = _try_lock(_RECEIPT_DIR / f"{run_id}.lock")
    if lock is None:
        return True
    lock.close()
    return False


def earlier_receipts() -> list[dict[str, Any]]:
    """Receipt files left by other kernels: run ID, deployment names, and whether that kernel is still open."""
    out = []
    for p in sorted(_RECEIPT_DIR.glob("*.json")) if _RECEIPT_DIR.exists() else []:
        rid = p.stem
        if rid == _session["run_id"]:
            continue
        try:
            names = [r["name"] for r in json.loads(p.read_text(encoding="utf-8")).values()]
        except (OSError, ValueError, KeyError, AttributeError):
            names = []
        is_open = _session_open(rid)
        if not names and not is_open:
            lock = _try_lock(_RECEIPT_DIR / f"{rid}.lock")
            if lock is not None:
                _drop_session_files(rid, lock)  # a closed kernel that cleaned up after itself: nothing to recover
                continue
        out.append({"run_id": rid, "deployments": names, "kernel_open": is_open})
    return out


def recover_receipts(run_id: str) -> int:
    """Adopt the receipts of an earlier kernel that has exited, so this kernel's Step 6 cleans its deployments.
    Refuses while that kernel is still open. Returns how many receipts were adopted."""
    if not _session["run_id"]:
        raise RuntimeError("run the setup cell first")
    if run_id == _session["run_id"]:
        return 0
    lock = _try_lock(_RECEIPT_DIR / f"{run_id}.lock")
    if lock is None:
        raise RuntimeError(f"run {run_id} is still open in another kernel; clean up there, or close it first")
    try:
        found = json.loads((_RECEIPT_DIR / f"{run_id}.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        found = {}
    _owned.update(found)
    _persist()  # write ours before removing theirs, so a crash in between loses nothing
    _drop_session_files(run_id, lock)
    return len(found)


def owned_names(s: Settings) -> list[str]:
    """Every deployment name in this account that this notebook tried to create and has not yet removed."""
    prefix = (s.account_id + "/deployments/").lower()
    return [r["name"] for k, r in _owned.items() if k.startswith(prefix)]


def _is_ours(receipt: dict[str, Any], live: dict[str, Any]) -> bool:
    tags = live.get("tags") or {}
    model = ((live.get("properties") or {}).get("model") or {}).get("name")
    return tags.get(OWNER_TAG) == receipt["token"] and model == receipt["model"]


def _forget(key: str) -> None:
    _owned.pop(key, None)
    _persist()


def deploy(s: Settings, name: str, model: str, version: str, sku: str = "GlobalStandard",
           capacity: int = 1, fmt: str = "Microsoft", wait_s: int = 600) -> dict[str, Any]:
    """Create a serverless deployment and wait for it. Returns status, or the service's error code and message.

    Refuses (without any write) if a deployment with this name already exists and is not one this notebook
    created, so a run never overwrites someone else's deployment. Rerunning the cell for a deployment this
    notebook created just waits for it again. Transport failures are returned as "transport_error", not raised."""
    import secrets
    key = _deployment_id(s, name)
    path = f"{s.account_id}/deployments/{name}"
    base = {"deployment": name, "model": model, "version": version, "sku": sku, "capacity": capacity}
    t0 = time.time()
    try:
        pre = _arm("GET", path)
        if pre.ok and key in _owned and _is_ours(_owned[key], pre.json()):
            state = (pre.json().get("properties") or {}).get("provisioningState")
            return {**base, **_wait(path, state, t0, wait_s), "rerun": True}
        if pre.status_code != 404:
            return {**base, "status": "name_in_use" if pre.ok else "precheck_failed", "http": pre.status_code}
        token = secrets.token_hex(8)
        body = {"sku": {"name": sku, "capacity": capacity}, "tags": {**TAGS, OWNER_TAG: token},
                "properties": {"model": {"format": fmt, "name": model, "version": version}}}
        # Record the receipt before the PUT: a lost PUT response may still have created the deployment.
        _owned[key] = {"name": name, "model": model, "token": token, "state": "pending"}
        _persist()
        r = _arm("PUT", path, body)
    except Exception as exc:
        return {**base, "status": "transport_error", "error": f"{type(exc).__name__}: {str(exc)[:300]}"}
    if r.status_code >= 400:
        # 408, 409, 429 and 5xx leave the outcome unknown (ARM may still create it), so keep the receipt as
        # "uncertain" and let clean-up check. Any other 4xx is a definite refusal.
        definite = r.status_code < 500 and r.status_code not in (408, 409, 429)
        _owned[key]["state"] = "refused" if definite else "uncertain"
        _persist()
        try:
            err = r.json().get("error") or {}
        except ValueError:
            err = {"message": (r.text or "")[:300]}
        return {**base, "status": "refused" if definite else "outcome_unknown", "http": r.status_code,
                "code": err.get("code"), "message": err.get("message")}
    _owned[key]["state"] = "created"
    _persist()
    try:
        state = r.json().get("properties", {}).get("provisioningState")
    except ValueError:
        state = None
    return {**base, **_wait(path, state, t0, wait_s)}


def _wait(path: str, state: str | None, t0: float, wait_s: int) -> dict[str, Any]:
    while state not in ("Succeeded", "Failed", "Canceled") and time.time() - t0 < wait_s:
        time.sleep(10)
        try:
            g = _arm("GET", path)
            state = g.json().get("properties", {}).get("provisioningState") if g.ok else f"HTTP {g.status_code}"
        except Exception as exc:
            state = f"poll error {type(exc).__name__}"
    return {"status": state, "seconds": round(time.time() - t0, 1)}


def delete_deployment(s: Settings, name: str, wait_s: int = 300) -> dict[str, Any]:
    """Delete a deployment this notebook created and confirm it returns 404.

    status is "deleted", "never_created" (absent when checked), "not_owned" (no receipt for this resource ID,
    so it is left alone), "identity_mismatch" (a deployment exists at that name but does not carry this
    notebook's creation token and model, so it is left alone), "delete_timeout" or "transport_error"."""
    key = _deployment_id(s, name)
    receipt = _owned.get(key)
    if receipt is None:
        return {"deployment": name, "status": "not_owned"}
    path = f"{s.account_id}/deployments/{name}"
    try:
        g = _arm("GET", path)
        if g.status_code == 404:
            _forget(key)
            return {"deployment": name, "status": "never_created"}
        if not g.ok:
            return {"deployment": name, "status": "precheck_failed", "http": g.status_code}
        if not _is_ours(receipt, g.json()):
            _forget(key)
            return {"deployment": name, "status": "identity_mismatch",
                    "note": "a deployment with this name exists but this notebook did not create it; left in place"}
        r = _arm("DELETE", path)
        t0 = time.time()
        while time.time() - t0 < wait_s:
            if _arm("GET", path).status_code == 404:
                _forget(key)
                return {"deployment": name, "status": "deleted", "delete_http": r.status_code,
                        "confirmed_absent_s": round(time.time() - t0, 1)}
            time.sleep(5)
        return {"deployment": name, "status": "delete_timeout", "delete_http": r.status_code}
    except Exception as exc:
        return {"deployment": name, "status": "transport_error", "error": f"{type(exc).__name__}: {str(exc)[:300]}"}


def cleanup(s: Settings, names) -> list[dict[str, Any]]:
    """Try every name independently, so one failure never stops the others. Safe to rerun."""
    out = []
    for n in names:
        try:
            out.append(delete_deployment(s, n))
        except Exception as exc:  # belt and braces: delete_deployment already reports its own errors
            out.append({"deployment": n, "status": "error", "error": f"{type(exc).__name__}: {str(exc)[:300]}"})
    return out


def list_deployments(s: Settings) -> list[dict[str, Any]]:
    r = _arm("GET", f"{s.account_id}/deployments")
    r.raise_for_status()
    return [{"name": d["name"], "model": d["properties"]["model"]["name"], "sku": d["sku"]["name"],
             "creation_token": (d.get("tags") or {}).get(OWNER_TAG)}
            for d in r.json().get("value", [])]


def leftover_report(s: Settings, run_id: str) -> list[dict[str, Any]]:
    """Every fsi-mai01- deployment still in the account, labelled by who made it. Nothing is filtered out:
    "this run" (this kernel holds its receipt or the name carries run_id), "earlier run <id>, kernel closed"
    (its receipts can be adopted with recover_receipts), "earlier run <id>, kernel still open", "made by this
    notebook, no receipt here" (it carries this notebook's creation tag but no receipt file names it), or
    "not created by this notebook" (no creation tag at all)."""
    mine = {r["token"] for r in _owned.values()}
    others: dict[str, dict[str, Any]] = {}
    for e in earlier_receipts():
        try:
            recs = json.loads((_RECEIPT_DIR / f"{e['run_id']}.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for r in recs.values():
            others[r.get("token")] = e
    out = []
    for d in list_deployments(s):
        if not d["name"].startswith("fsi-mai01-"):
            continue
        tok = d["creation_token"]
        if tok in mine or d["name"].endswith(run_id):
            whose = "this run"
        elif tok in others:
            e = others[tok]
            whose = (f"earlier run {e['run_id']}, kernel still open: clean up from that kernel" if e["kernel_open"]
                     else f"earlier run {e['run_id']}, kernel closed: run m.recover_receipts('{e['run_id']}'), then Step 6")
        elif tok:
            whose = ("made by this notebook, no receipt here: if its name ends with one of your run IDs "
                     "(outputs/mai01/mai01-run-*.json), delete it in the Foundry portal")
        else:
            whose = "not created by this notebook"
        out.append({"name": d["name"], "model": d["model"], "whose": whose})
    return out


# ---------- Step 3: call the models ----------

def _post(url: str, body: dict) -> tuple[requests.Response, float]:
    t0 = time.time()
    r = requests.post(url, json=body, timeout=300,
                      headers={"Authorization": f"Bearer {_token(COG_SCOPE)}", "Content-Type": "application/json"})
    return r, round(time.time() - t0, 2)


def chat(endpoint: str, deployment: str, prompt: str, max_tokens: int = 2048, route: str = "mai/v1") -> dict[str, Any]:
    """Chat completion on the MAI route ({endpoint}/mai/v1). `model` is the deployment name."""
    try:
        r, secs = _post(f"{endpoint}/{route}/chat/completions",
                        {"model": deployment, "messages": [{"role": "user", "content": prompt}],
                         "max_completion_tokens": max_tokens})
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {str(exc)[:300]}"}
    if not r.ok:
        return {"ok": False, "http": r.status_code, "error": r.text[:500], "seconds": secs}
    j = r.json()
    return {"ok": True, "seconds": secs, "model_echo": j.get("model"), "usage": j.get("usage"),
            "answer": j["choices"][0]["message"].get("content")}


def decide(endpoint: str, deployment: str, state: str, questions: dict) -> dict[str, Any]:
    """Microsoft-Decision-1.1: typed questions about a state, answered with probabilities."""
    try:
        r, secs = _post(f"{endpoint}/providers/microsoft/v1/systemone",
                        {"model": deployment, "state": state, "questions": questions})
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {str(exc)[:300]}"}
    if not r.ok:
        return {"ok": False, "http": r.status_code, "error": r.text[:500], "seconds": secs}
    return {"ok": True, "seconds": secs, **r.json()}


def read_pcm16(path: Path) -> tuple[bytes, int]:
    with wave.open(str(path), "rb") as w:
        assert w.getnchannels() == 1 and w.getsampwidth() == 2, "need mono 16-bit PCM"
        return w.readframes(w.getnframes()), w.getframerate()


async def _stream(endpoint: str, deployment: str, pcm: bytes, rate: int) -> dict[str, Any]:
    from websockets.asyncio.client import connect
    url = endpoint.replace("https://", "wss://") + "/mai/v1/realtime?intent=transcription"
    events: list[str] = []
    deltas: list[str] = []
    t0 = time.time()
    async with connect(url, additional_headers={"Authorization": f"Bearer {_token(COG_SCOPE)}"}) as ws:
        async def until(kind: str) -> dict:
            while True:
                e = json.loads(await asyncio.wait_for(ws.recv(), 60))
                events.append(e.get("type"))
                if e.get("type") in ("error", "conversation.item.input_audio_transcription.failed"):
                    raise RuntimeError(json.dumps(e.get("error", e))[:400])
                if e.get("type") == "conversation.item.input_audio_transcription.delta":
                    deltas.append(e.get("delta", ""))
                if e.get("type") == kind:
                    return e
        await until("session.created")
        await ws.send(json.dumps({"type": "session.update", "session": {"type": "transcription", "audio": {"input": {
            "format": {"type": "audio/pcm", "rate": rate}, "transcription": {"model": deployment, "language": "en"},
            "turn_detection": None, "noise_reduction": None}}}}))
        await until("session.updated")
        chunk = rate * 2 // 10  # 100 ms of 16-bit audio
        for i in range(0, len(pcm), chunk):
            await ws.send(json.dumps({"type": "input_audio_buffer.append",
                                      "audio": base64.b64encode(pcm[i:i + chunk]).decode("ascii")}))
        await ws.send(json.dumps({"type": "input_audio_buffer.commit"}))
        done = await until("conversation.item.input_audio_transcription.completed")
    return {"ok": True, "seconds": round(time.time() - t0, 2), "transcript": done.get("transcript"),
            "delta_events": len(deltas), "event_types": sorted(set(events))}


def transcribe_stream(endpoint: str, deployment: str, wav: Path) -> dict[str, Any]:
    """Stream a WAV clip to MAI-Transcribe-2-Streaming over the realtime WebSocket and commit once."""
    pcm, rate = read_pcm16(wav)
    try:
        # Jupyter already runs an event loop on this thread, so run the session on a worker thread.
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(1) as pool:
            res = pool.submit(asyncio.run, _stream(endpoint, deployment, pcm, rate)).result()
        return {"audio_seconds": round(len(pcm) / (2 * rate), 2), **res}
    except Exception as exc:  # report the refusal as evidence rather than stopping the notebook
        return {"ok": False, "error": f"{type(exc).__name__}: {str(exc)[:400]}"}


def transcribe_file(endpoint_cog: str, wav: Path, model: str = "MAI-Transcribe-2") -> dict[str, Any]:
    """Fast-transcription API with enhanced mode (the file route for MAI-Transcribe-2). No deployment needed."""
    t0 = time.time()
    try:
        r = _post_file(endpoint_cog, wav, model)
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {str(exc)[:300]}", "seconds": round(time.time() - t0, 2)}
    secs = round(time.time() - t0, 2)
    if not r.ok:
        return {"ok": False, "http": r.status_code, "error": r.text[:400], "seconds": secs}
    j = r.json()
    return {"ok": True, "seconds": secs, "transcript": " ".join(p.get("text", "") for p in j.get("combinedPhrases", []))}


def _post_file(endpoint_cog: str, wav: Path, model: str) -> requests.Response:
    with open(wav, "rb") as f:
        return requests.post(f"{endpoint_cog}/speechtotext/transcriptions:transcribe?api-version=2025-10-15",
                          headers={"Authorization": f"Bearer {_token(COG_SCOPE)}"}, timeout=120,
                          files={"audio": (wav.name, f, "audio/wav"),
                                 "definition": (None, json.dumps({"enhancedMode": {"enabled": True, "model": model}}))})


def cog_endpoint(services: str) -> str:
    return services.replace(".services.ai.azure.com", ".cognitiveservices.azure.com")


def scrub(obj: Any, s: Settings) -> Any:
    """Replace the account, subscription and resource group names so evidence carries no private identifiers."""
    text = json.dumps(obj, default=str)
    pairs = [(p, "<account>") for p in sorted(_private, key=len, reverse=True)]
    pairs += [(s.account, "<account>"), (s.subscription, "<subscription>"), (s.resource_group, "<rg>")]
    for secret, label in pairs:
        text = re.sub(re.escape(secret), label, text, flags=re.IGNORECASE)
    return json.loads(text)


def save(obj: Any, path: Path, s: Settings | None = None) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    if s is not None:
        obj = scrub(obj, s)
    path.write_text(json.dumps(obj, indent=2, default=str) + "\n", encoding="utf-8")
    return path
