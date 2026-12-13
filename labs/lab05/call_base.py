"""Call a deployment that has no fine-tuning, and price the call.

Run from the repository root with the .venv interpreter:

    .venv\\Scripts\\python labs\\lab05\\call_base.py --deployment fsi-lab00-oss120b-b77a

The default deployment is the untuned gpt-oss-120b Global Standard (serverless)
deployment that Lab 0 created as a comparator. Client code is the same for a
serverless, Managed Compute or adapter deployment: only the deployment name in
`model` changes (https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#endpoint-routes).
The billing model does change, so for any other deployment you must say how it is
billed with --rate. Use --rate none for Managed Compute and adapter deployments:
they bill GPU-hours, not tokens, so a per-call token price would be wrong
(https://learn.microsoft.com/azure/foundry/concepts/managed-compute-overview#billing-quota-and-deployment-scopes).
Each call is billed per token on a serverless deployment. Three short calls cost
well under one US cent at the dated rates in serving_costs.py. The receipt is
rewritten after every call, so a later failure never loses a billed call.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import serving_costs as sc  # noqa: E402

PROMPTS = [
    "I was charged twice for the same coffee this morning.",
    "My new card still has not arrived after ten days.",
    "How do I top up my account with a bank transfer?",
]
SYSTEM = ("You route banking customer messages. Reply with one short intent label in snake_case, "
          "for example card_arrival or transfer_not_received_by_recipient. No other text.")
OPTIONS = {"max_completion_tokens": 2048}  # same cap as Labs 0 and 3; includes reasoning tokens
# Token rates a participant can name with --rate. "none" means the deployment is not
# billed per token (Managed Compute or an adapter on it) or its rate is unknown.
RATES = {"base-oss120b-global": sc.BASE_OSS120B_GLOBAL, "tuned-oss20b-global": sc.TUNED_OSS20B_GLOBAL,
         "none": None}
# Deployments whose model and type were checked in the portal (docs/images/lab05/01-deployments-serverless.png).
KNOWN_DEPLOYMENTS = {"fsi-lab00-oss120b-b77a": "base-oss120b-global"}
NOT_PRICED = ("not priced per call: Managed Compute and adapter deployments bill GPU-hours for as long as they "
              "are deployed; use serving_costs.managed_compute_cost")


def pick_rate(deployment: str, rate_key: str | None) -> str:
    """The --rate to use. Only a deployment checked above may omit it."""
    key = rate_key or KNOWN_DEPLOYMENTS.get(deployment)
    if key is None:
        raise SystemExit(f"--rate is required for {deployment!r}: choose {', '.join(RATES)} "
                         "(none for Managed Compute, adapter or unknown billing)")
    return key


def summarize(results: list[dict], rate: sc.TokenRate | None) -> dict:
    prompt = sum(r["prompt_tokens"] for r in results)
    completion = sum(r["completion_tokens"] for r in results)
    usd = None if rate is None else round(sum(
        sc.token_cost_per_item(rate, r["prompt_tokens"], r["completion_tokens"]) for r in results), 6)
    return {"calls": len(results), "prompt_tokens": prompt, "completion_tokens": completion,
            "estimated_usd": usd, "rate": NOT_PRICED if rate is None else rate.name,
            "rate_as_of": None if rate is None else rate.as_of,
            "mean_latency_seconds": (round(sum(r["latency_seconds"] for r in results) / len(results), 3)
                                     if results else None)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--deployment", default="fsi-lab00-oss120b-b77a")
    parser.add_argument("--rate", choices=sorted(RATES),
                        help="how this deployment is billed; required unless the deployment is the default")
    parser.add_argument("--calls", type=int, default=3, choices=range(1, 4))
    parser.add_argument("--env", type=Path, default=ROOT / ".env")
    parser.add_argument("--out", type=Path, default=ROOT / "outputs/lab05/base-call.json")
    args = parser.parse_args()
    rate_key = pick_rate(args.deployment, args.rate)  # before any call, so nothing is billed unpriced
    from fsi_ft.clients import chat, make_client
    from fsi_ft.config import Settings

    settings = Settings.load(args.env)
    results: list[dict] = []
    receipt = {"checked_at": datetime.now(UTC).isoformat(timespec="seconds"), "deployment": args.deployment,
               "rate_key": rate_key, "options": OPTIONS, "status": "running", "results": results}

    def save(status: str, error: BaseException | None = None) -> None:
        receipt.update(status=status, summary=summarize(results, RATES[rate_key]))
        if error is not None:  # the failed request's usage is unknown and is not counted
            receipt["error"] = f"{type(error).__name__}: {error}"[:300]
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")

    client = make_client(settings)
    try:
        for text in PROMPTS[:args.calls]:
            result = chat(settings, args.deployment, [{"role": "system", "content": SYSTEM},
                                                      {"role": "user", "content": text}],
                          client=client, **OPTIONS)
            row = {"input": text, "output": result.output.strip(), "latency_seconds": round(result.latency_seconds, 3),
                   "prompt_tokens": result.prompt_tokens, "completion_tokens": result.completion_tokens}
            results.append(row)
            print(json.dumps(row))
            save("running")
    except BaseException as error:
        save("partial", error)
        raise
    finally:
        client.close()
    save("complete")
    print(json.dumps(receipt["summary"], indent=2))


if __name__ == "__main__":
    main()
