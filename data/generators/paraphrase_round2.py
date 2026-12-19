"""Paraphrase round-2 candidates with gpt-oss-120b and append them to the committed caches (T77).

Usage (from the repository root, with the repo .venv):
    python data/generators/paraphrase_round2.py --deployment fsi-lab00-oss120b-b77a \
        [--workers 32] [--max-minutes 40] [--variant c]

It lists the items round2.py picked for a paraphrase that have no cached output
yet, sends each to the deployment once, and appends the raw output to
data/packs/<pack>/round2/paraphrase-cache.jsonl (round2-c/ with --variant c,
which also asks for a second attempt when an item's first output fails a
check; run it again to send those). The build later accepts a
paraphrase only when fsi_data.round2.verify_paraphrase and the pack's
check_item pass, so the gold labels stay the ones the code made.

O1 rule 6 allows only gpt-oss-120b for paraphrasing. Before any call the script
checks in Azure Resource Manager that the inference endpoint belongs to the
account it reads, and that the deployment there serves gpt-oss-120b, and
stops otherwise. Each response must name that same deployment (the
Azure OpenAI v1 endpoint reports the deployment name in the response's model
field) or gpt-oss-120b itself. Both are written to the cache row with
provenance "verified"; round2.py admits no other row. It needs the harness (openai, azure-identity); the generators
themselves stay standard-library only.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import threading
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from fsi_data import DEFAULT_SEED, common, round2  # noqa: E402

PROMPT_VERSION = "r2-p1"
SYSTEM = """You rewrite synthetic banking and insurance documents so they read like real ones written by busy people.
Rewrite the document in your own words. Rules:
- Keep the same kind of document and channel. An email stays an email and keeps its From, To, Date and Subject header lines exactly. A letter stays a letter. A call note stays an agent's call note. A chat stays a chat.
- Keep every fact and every detail about what happened, which product or service is involved, and why the person is writing. Do not add, remove or change any fact.
- Copy these strings exactly as written, character for character: {keep}
- Do not add any new number, amount, date, time, name, address, reference or email address. Keep date and amount formats as written.
- Keep negations and who said what exactly.
- You may reorder sentences, merge or split them, change the tone, and use the natural wording, mild informality or abbreviations a real writer would use.
- Plain text only. No markdown. No commentary. Output only the rewritten document."""


class Token:
    def __init__(self, settings):
        from fsi_ft.config import get_credential
        self._cred = get_credential(settings)
        self._tenant = settings.tenant_id
        self._lock = threading.Lock()
        self._value, self._at = "", 0.0

    def get(self) -> str:
        with self._lock:
            if time.time() - self._at > 1800:
                self._value = self._cred.get_token("https://cognitiveservices.azure.com/.default",
                                                   tenant_id=self._tenant).token
                self._at = time.time()
            return self._value


def _arm_get(settings, path: str) -> dict:
    from fsi_ft.config import get_credential
    arm = get_credential(settings).get_token("https://management.azure.com/.default", tenant_id=settings.tenant_id)
    url = (f"https://management.azure.com/subscriptions/{settings.subscription_id}/resourceGroups/"
           f"{settings.resource_group}/providers/Microsoft.CognitiveServices/accounts/{settings.account_name}"
           f"{path}?api-version={settings.arm_api_version}")
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {arm.token}"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def deployment_model(settings, deployment: str) -> dict:
    """The model a deployment serves, as Azure Resource Manager reports it (name, version, format)."""
    model = _arm_get(settings, f"/deployments/{deployment}").get("properties", {}).get("model", {})
    return {k: model.get(k, "") for k in ("name", "version", "format")}


def account_hosts(account: dict) -> set[str]:
    """Host names that belong to a Foundry account: its endpoints and its custom subdomain."""
    props = account.get("properties", {})
    urls = [props.get("endpoint", ""), *(props.get("endpoints") or {}).values()]
    hosts = {urllib.parse.urlsplit(u).hostname for u in urls if u}
    sub = props.get("customSubDomainName", "")
    if sub:
        hosts |= {f"{sub}.{d}" for d in ("openai.azure.com", "cognitiveservices.azure.com", "services.ai.azure.com")}
    return {h.lower() for h in hosts if h}


def check_binding(settings) -> None:
    """Stop unless the inference endpoint is an endpoint of the account whose deployment ARM checked.

    Deployment names are scoped to an account, so a model check on one account says nothing
    about a same-named deployment on another.
    """
    host = (urllib.parse.urlsplit(settings.openai_endpoint).hostname or "").lower()
    if host not in account_hosts(_arm_get(settings, "")):
        raise SystemExit("O1 rule 6: the inference endpoint is not an endpoint of the account whose deployment "
                         "was checked; nothing was sent")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--deployment", required=True)
    ap.add_argument("--workers", type=int, default=32)
    ap.add_argument("--max-minutes", type=float, default=40)
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--variant", choices=sorted(round2.VARIANTS), default="a",
                    help="which build's picks to paraphrase; rows go to that build's own cache")
    args = ap.parse_args(argv)
    from fsi_ft.config import load_settings
    from openai import OpenAI

    settings = load_settings(ROOT / ".env")
    check_binding(settings)
    served = deployment_model(settings, args.deployment)
    if not round2.model_is_paraphraser(served["name"]):
        raise SystemExit(f"O1 rule 6: deployment {args.deployment} serves {served['name'] or 'an unknown model'}, "
                         f"not {round2.PARAPHRASE_MODEL}; nothing was sent")
    print(f"deployment {args.deployment} serves {served}", flush=True)
    token = Token(settings)
    base = settings.openai_endpoint.rstrip("/")
    base = base if base.endswith("/openai/v1") else base + "/openai/v1"
    rows = round2.candidates(args.seed, sorted(round2.PACK_MODULES), args.variant)
    # Validation first, then interleave packs so a time-boxed run covers every pack.
    rows.sort(key=lambda r: (r["split"] != "val", 0))
    by_pack: dict[str, list[dict]] = {}
    for r in rows:
        by_pack.setdefault(r["pack"], []).append(r)
    order: list[dict] = []
    while any(by_pack.values()):
        for p in sorted(by_pack):
            if by_pack[p]:
                order.append(by_pack[p].pop(0))
    print(f"{len(order)} candidates without a cached paraphrase", flush=True)
    deadline = time.time() + args.max_minutes * 60
    write_lock = threading.Lock()
    totals = {"ok": 0, "error": 0, "wrong_model": 0, "prompt_tokens": 0, "completion_tokens": 0}

    def one(r: dict) -> None:
        if time.time() > deadline:
            return
        client = OpenAI(base_url=base + "/", api_key=token.get(), timeout=120, max_retries=2)
        try:
            resp = client.chat.completions.create(
                model=args.deployment, reasoning_effort="low", temperature=0.9, max_tokens=2500,
                messages=[{"role": "system", "content": SYSTEM.format(keep="; ".join(r["keep"]) or "(none)")},
                          {"role": "user", "content": r["input"]}])
        except Exception as exc:  # noqa: BLE001 - record and continue; the item keeps its original text
            with write_lock:
                totals["error"] += 1
                print(f"error {r['pack']} {r['key'][:10]}: {type(exc).__name__}: {str(exc)[:160]}", flush=True)
            return
        out = resp.choices[0].message.content or ""
        if resp.model != args.deployment and not round2.model_is_paraphraser(resp.model or ""):
            with write_lock:  # never cache an output another model wrote
                totals["wrong_model"] += 1
                print(f"refused {r['pack']} {r['key'][:10]}: response names model {resp.model!r}", flush=True)
            return
        row = {"key": r["key"], "pack": r["pack"], "split": r["split"], "model": round2.PARAPHRASE_MODEL,
               "deployment": args.deployment, "deployment_model": served, "response_model": resp.model,
               "provenance": "verified", "endpoint_bound": "checked-before-calls", "prompt_version": PROMPT_VERSION,
               **({"attempt": r["attempt"]} if r.get("attempt", 1) > 1 else {}),
               "output": out,
               "usage": {"prompt_tokens": resp.usage.prompt_tokens, "completion_tokens": resp.usage.completion_tokens},
               "created": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}
        path = common.PACK_DIR / r["pack"] / round2.VARIANTS[args.variant]["out"] / round2.CACHE_NAME
        with write_lock:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, "a", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")
            totals["ok"] += 1
            totals["prompt_tokens"] += resp.usage.prompt_tokens
            totals["completion_tokens"] += resp.usage.completion_tokens
            if totals["ok"] % 50 == 0:
                print(f"{totals}", flush=True)

    with ThreadPoolExecutor(args.workers) as ex:
        for f in as_completed([ex.submit(one, r) for r in order]):
            f.result()
    print(f"done {totals}", flush=True)
    return 1 if totals["wrong_model"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
