"""HC-3 gate report and ledger rows for one Lab 3 workflow (T91 step 7).

Run from the repository root after ``rollout score`` has written the rung receipts:
    python -m labs.lab03_agents.gates_report --lab 3A

It reads ``evidence/v2/hc5/<lab>/R0-development.json`` and, when the optimizer
produced a candidate for the lab, ``R1-development.json``. It writes
``gates.json`` and ``gates.md`` beside them and appends the rung rows to the
lab's ``ledger.jsonl`` (``fsi_ft.ledger``; the Markdown view is rebuilt).

- **G2** compares R1 with R0 on the correct straight-through rate (paired,
  case-clustered bootstrap, 3 rollouts), the end-to-end comparison the plan
  uses when the release policy is not judged. Ticket accuracy is reported
  beside it with the same interval. A rise in the escaped-error rate whose
  interval excludes zero blocks promotion.
- **G3** uses the families as predefined slices.
- **G4** needs flag recall not to fall, no flag the incumbent caught to be
  dropped (a gold flag a case's candidate rollouts raised fewer times than its
  incumbent rollouts, F994) and schema validity not to fall (the share of
  rollouts whose specialist answers passed the frozen schemas, F995; request
  failures are counted separately). The specialists are serverless deployments, so
  their outputs pass the service's built-in content filter (PLAN V2.6 calls
  Content Safety only for Managed Compute, which has none).
- **G5** needs cost per accepted case and the p95 latency of each rung (F1051).
  A case is accepted when the policy releases it and it is correct; with
  nothing released at 0.95 it is undefined. The candidate-to-baseline p95
  ratio is reported for each pair. No use case declared SLA limits before the
  runs, so G5 stays unevaluated and the decision is "hold", never "promote".

A participant's own runs go into their own folder (``--run-dir``, F1047): the
report then reads only the receipts there, shows R0 alone until an R1 receipt
exists, takes the candidate from that receipt and never the workshop's
optimizer job, and refuses to compare rungs whose inputs, gold, repeats or
specialist deployments differ. A ``--run-dir`` at or below the published
evidence is refused (``run_dir.participant``). The ledger and ``serving.md``
name the extractor's and the coder's deployments, and ``serving.md`` says
whether they match across rungs from the receipts (F1082). ``--price`` prices an orchestrator deployment
the code does not know, and ``--configs`` names the folder a candidate was
applied to (F1046). Both are checked before anything is written.

R2 is recorded as "not available: T90 closed with zero adapters" (O63).
Ticket accuracy keeps both gold scopes: the scored gold (the tool-scope gold
for 3D FNOL, Q162) and the business gold (F996).

The ledger is append-only. When a re-run computes different metrics, gates or
decision for a row already in it, the script appends a correcting attempt
(``<row>-c<n>``) that names the row it corrects and why; the original stays.
The script never reads packet or ticket text, only the receipts' ids and scores.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

from fsi_ft import gates
from fsi_ft.ledger import SPLITS, ExperimentLedger

from labs.lab03_agents import score
from labs.lab03_agents.run_dir import participant as participant_dir

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE = ROOT / "evidence" / "v2" / "hc5"
CONFIGS = Path(__file__).resolve().parent / "hosted" / "configs"
# USD per token, the rates in the SPEND.md lines for T91 (gpt-5.4-mini orchestrator, gpt-oss-120b specialists).
PRICES = {"orchestrator": (0.75e-6, 4.5e-6), "specialists": (0.15e-6, 0.6e-6)}
# A model-search candidate runs the orchestrator on the deployment its metadata.yaml names, priced here. gpt-5.4 is
# the rate implied by the service's own candidate cost estimate (UNVERIFIED), as in SPEND.md.
ORCHESTRATOR_PRICES = {"fsi-lab03-orch-91a": PRICES["orchestrator"], "fsi-lab03-optmodel-91a": (2.5e-6, 15e-6)}
MODELS = {"fsi-lab03-orch-91a": "gpt-5.4-mini", "fsi-lab03-optmodel-91a": "gpt-5.4", "fsi-lab03-oss120b-91a": "gpt-oss-120b"}
DEFAULT_ORCHESTRATOR, DEFAULT_SPECIALIST = "fsi-lab03-orch-91a", "fsi-lab03-oss120b-91a"
# SLA limits declared before a run, by lab: {"max_cost_per_accepted_usd": ..., "max_latency_p95_seconds": ...}.
# None were declared for the workshop's runs, so G5 is reported with its measurements and left unevaluated.
SLA: dict[str, dict] = {}
# Set by main(): the folder the receipts are read from and the report is written to (the published evidence unless
# --run-dir names a participant's own), the folders a candidate may be applied in, and --price entries.
RUN_DIR = EVIDENCE
CONFIG_DIRS = [CONFIGS]
PRICE_ARGS: dict[str, tuple[str, float, float]] = {}
OPTIMIZER_DATASET: Path | None = None
# A lab whose job has not ended carries "running" (what was submitted): no candidate, no R1 row, and the dataset hash
# joins the split hashes only when the job's result is recorded.
OPTIMIZER = {"3A": {"job": "opt_0633003d60a34392b08669d8764c0bfa",
                    "candidate": "cand_opt_0633003d60a34392b08669d8764c0bfa_0001",
                    "dataset_sha256": "012880be4b62fef947bdcea66e581b7affe35875a22092bc3d5be903a3432080"},
             "3B": {"job": "opt_f69bb65833d142e7ab9779c72101ba41",
                    "candidate": "cand_opt_f69bb65833d142e7ab9779c72101ba41_0003",
                    "dataset_sha256": "3cd877570ed386db8f715438bb4773ac37f841dbfecc390c77ec616f1b0d66e1"},
             "3C": {"job": "opt_21ff1910642e4b2c9fd0d9415b5183fe",
                    "candidate": "cand_opt_21ff1910642e4b2c9fd0d9415b5183fe_0002",
                    "dataset_sha256": "dfa521e3e4bb2dfb4cb8aed3630bf697a77c92171dd3a51917f9969bca2442f0"},
             "3D": {"job": "opt_6216c64a1cd44d29b2554b42f6d4a9c0", "candidate": None,
                    "dataset_sha256": "4c2f341c0aa2c3829b295df619efa96bbcd0e3bad4b7aeaa53c8ebd4fb6f4c79"}}
R2_REASON = "not available: T90 closed with zero adapters (Q158, O63)"
# Coverage limits each pack discloses beside its numbers (Q147 for 3B, Q176 for 3C).
SCOPE = {"3B": "the joint rows leave out 2 of the 43 primary settlement break codes (SBR-STA-03 and SBR-OPS-04). A "
               "rejected instruction never reaches matching, and the round-3 extraction schema cannot express its "
               "'rejected' status. A schema version 2 that could was rejected, because it would change the extraction "
               "contract that the adapters and the frozen split contracts use. Draws with those codes (23 of 400, "
               "5.8%, in the first check) are redrawn by a fixed rule before any model sees a row (Q147).",
         "3C": "fallback B (Q176). Only 51 of the 161 complaint codes have a faithful extraction issue kind (88 have "
               "none, 22 depend on cues), so no joint generator links a code to these rows, and 3C runs on the "
               "existing complaint rows (25 optimizer, 75 development). The code-to-kind table is evidence only "
               "(data/generators/fsi_data/round3/joint_complaint_kinds.json)."}
# Why a re-run appends a correcting ledger attempt; update it with the next report change.
CORRECTION = ("report v4: the package names the orchestrator deployment the run actually used, a candidate's "
              "metadata.yaml model (F1045), and G5 carries both rungs' p95 latency and their ratio (F1051)")
COMPARED = ("package", "split_hashes", "metrics", "gates", "decision", "reason")
CEILING = EVIDENCE / "gold-stp-ceiling.json"
FAMILY_RATES = ("cases", "correct_straight_through_rate", "escaped_error_rate", "flag_recall")


def load(lab: str, rung: str) -> dict | None:
    path = RUN_DIR / lab / f"{rung}-development.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def _folder(lab: str, name: str) -> Path | None:
    """A candidate's config folder: the workshop's saved configs by lab, or a folder it was applied to (--configs)."""
    for root in CONFIG_DIRS:
        for folder in (root / lab / name, root / name):
            if (folder / "metadata.yaml").exists() or (folder / "instructions.md").exists():
                return folder
    return None


def orchestrator_deployment(receipt: dict) -> str | None:
    """The deployment the orchestrator ran on: the candidate's metadata.yaml model, else the agent's setting."""
    env = (((receipt.get("capture") or {}).get("identity") or {}).get("agent") or {}).get("environment_variables")
    if not env:
        return None  # captures made before run manifests (F942) ran the baseline orchestrator
    candidate = env.get("OPTIMIZATION_CANDIDATE_ID")
    if candidate:
        folder = _folder(receipt["lab"], candidate)
        if folder is None:
            raise SystemExit(f"Candidate {candidate} is not under {[str(c) for c in CONFIG_DIRS]}: pass --configs with "
                             "the folder it was applied to (the azd project's .agent_configs)")
        metadata = folder / "metadata.yaml"
        for line in metadata.read_text(encoding="utf-8").splitlines() if metadata.exists() else []:
            if line.startswith("model:") and line.split(":", 1)[1].strip():
                return line.split(":", 1)[1].strip()
    return env["AZURE_AI_MODEL_DEPLOYMENT_NAME"]


def effective_orchestrator(receipt: dict) -> str:
    return orchestrator_deployment(receipt) or DEFAULT_ORCHESTRATOR


def orchestrator_price(deployment: str) -> tuple[float, float]:
    if deployment in PRICE_ARGS:
        return PRICE_ARGS[deployment][1:]
    if deployment in ORCHESTRATOR_PRICES:
        return ORCHESTRATOR_PRICES[deployment]
    raise SystemExit(f"No price for the orchestrator deployment {deployment}: pass --price "
                     f"{deployment}=<model>,<USD per 1M input tokens>,<USD per 1M output tokens>")


def model_name(deployment: str) -> str:
    return PRICE_ARGS[deployment][0] if deployment in PRICE_ARGS else MODELS.get(deployment, "model not recorded")


def cost(receipt: dict) -> float:
    u = receipt["usage"]
    o = orchestrator_price(effective_orchestrator(receipt))
    s = PRICES["specialists"]
    return (u["orchestrator"]["input_tokens"] * o[0] + u["orchestrator"]["output_tokens"] * o[1]
            + u["specialists"]["prompt_tokens"] * s[0] + u["specialists"]["completion_tokens"] * s[1])


def accepted_cases(receipt: dict) -> int:
    return len({t["case_id"] for t in receipt["tickets"] if t["released"] and t["correct"]})


def released_cases(receipt: dict) -> int:
    """Cases with any released ticket, correct or not (F1050)."""
    return len({t["case_id"] for t in receipt["tickets"] if t["released"]})


def p95_seconds(receipt: dict) -> float | None:
    """The rung's nearest-rank p95 rollout time: the receipt's, else the recovery written beside it (F1051)."""
    if receipt["seconds"].get("p95") is not None:
        return receipt["seconds"]["p95"]
    if not receipt.get("rung"):
        return None
    path = RUN_DIR / receipt["lab"] / f"{receipt['rung']}-{receipt.get('split', 'development')}.latency.json"
    return json.loads(path.read_text(encoding="utf-8"))["p95"] if path.exists() else None


def fold_precision(receipt: dict) -> dict:
    """Per fold, the precision achieved on the fold's own released tickets, beside its calibration decision (F1049)."""
    out = {}
    for fold in sorted({str(t["fold"]) for t in receipt["tickets"]}):
        released = [t for t in receipt["tickets"] if str(t["fold"]) == fold and t["released"]]
        out[fold] = {"released_tickets": len(released), "correct": sum(t["correct"] for t in released),
                     "precision": sum(t["correct"] for t in released) / len(released) if released else None}
    return out


def rung_view(receipt: dict) -> dict:
    """What the report shows for a rung: the ledger metrics plus released cases, p95 latency and fold precision."""
    return {**metrics(receipt), "released_cases": released_cases(receipt), "latency_p95_seconds": p95_seconds(receipt),
            "fold_precision": fold_precision(receipt)}


def config_hash(lab: str, name: str) -> str:
    """SHA-256 over the instructions and tool definitions the package ran with."""
    folder = CONFIGS / lab / name
    h = hashlib.sha256()
    if name != "baseline":
        folder = _folder(lab, name) or folder
    for part in ("instructions.md", "tools.json"):
        path = folder / part
        if not path.exists() and name != "baseline":
            path = CONFIGS / lab / "baseline" / part
        if not path.exists():  # the baseline tools.json is generated at packaging time
            from labs.lab03_agents import agent
            data = json.dumps(agent.baseline_tools_json(), sort_keys=True).encode("utf-8")
        else:
            data = path.read_bytes().replace(b"\r\n", b"\n")
        h.update(part.encode() + b"\0" + data + b"\0")
    return h.hexdigest()


def flag_drops(base: list[dict], cand: list[dict]) -> list[dict]:
    """Gold flags a case's candidate rollouts raised fewer times than its incumbent rollouts (F994).

    Each case's repeats are counted, never unioned, so a flag the incumbent raised in every repeat is
    dropped when a candidate repeat misses it, even if another candidate repeat still raises it; gains on
    other cases never offset a drop. A case the candidate did not answer drops every flag the incumbent raised.
    """
    def counts(rows):
        seen = defaultdict(Counter)
        for r in rows:
            seen[r["case_id"]].update(set(r["gold_flags"]) & set(r["predicted_flags"]))
        return seen
    a, b = counts(base), counts(cand)
    return [{"case_id": c, "flag": f, "incumbent": n, "candidate": b[c][f]}
            for c in sorted(a) for f, n in sorted(a[c].items()) if b[c][f] < n]


def flags_dropped(base: list[dict], cand: list[dict]) -> int:
    """The number of (case, gold flag) pairs whose frequency fell."""
    return len(flag_drops(base, cand))


def schema_validity(receipt: dict) -> float:
    """The share of scored rollouts whose final specialist answers passed the frozen schemas (F995)."""
    tickets = receipt["tickets"]
    if any("schema_valid" not in t for t in tickets):
        raise ValueError("The receipt has no validation outcomes: re-run 'rollout score' (F995)")
    return sum(t["schema_valid"] for t in tickets) / len(tickets)


def accuracy(receipt: dict) -> dict:
    """Ticket accuracy per family against both golds, and which gold is scored (F996, Q162)."""
    rules = receipt.get("scoring_rules") or {}
    return {f: {"scored_gold": v["scored_gold"], "business_gold": v["business_gold"],
                "scored_gold_basis": rules.get(f"{receipt['lab']} {f}", "business gold")}
            for f, v in receipt["ticket_accuracy"].items()}


def metrics(receipt: dict) -> dict:
    s = receipt["summary"]
    n_cases = s["cases"]
    usd = cost(receipt)
    acc = accepted_cases(receipt)
    return {"ticket_accuracy": accuracy(receipt),
            "schema_validity": schema_validity(receipt), "failed_rollouts": receipt["failed_rollouts"],
            "correct_straight_through_rate": s["correct_straight_through_rate"],
            "escaped_error_rate": s["escaped_error_rate"], "flag_recall": s["flag_recall"],
            "coverage": s["coverage"], "fixed_precision_note": s["fixed_precision_note"],
            "straight_through_at_fixed_precision": s["straight_through_at_fixed_precision"],
            "accepted_cases": acc, "cases": n_cases, "tickets": s["tickets"],
            "fold_release_decisions": receipt.get("fold_policies", {}),
            "by_family": {f: {k: v[k] for k in FAMILY_RATES} for f, v in receipt.get("by_family", {}).items()},
            "cost_usd": round(usd, 4), "cost_per_case_usd": round(usd / n_cases, 5),
            "cost_per_accepted_case_usd": round(usd / acc, 5) if acc else None}


def accuracy_rows(receipt: dict) -> list[dict]:
    return [{"case_id": t["case_id"], "repeat_id": str(t["repeat_id"]), "score": float(t["correct"])}
            for t in receipt["tickets"]]


def compare(base: dict, cand: dict) -> dict:
    b, c = base["tickets"], cand["tickets"]
    g2 = gates.gate2(score.observations(b, "correct_straight_through"),
                     score.observations(c, "correct_straight_through"), agent=True)
    interval = gates.paired_case_bootstrap(accuracy_rows(base), accuracy_rows(cand))
    escaped = gates.paired_case_bootstrap(score.observations(b, "escaped_error"), score.observations(c, "escaped_error"))
    slices = defaultdict(set)
    for t in b:
        slices[t["family"]].add(t["case_id"])
    g3 = gates.gate3(score.observations(b, "correct_straight_through"),
                     score.observations(c, "correct_straight_through"),
                     slice_cases={k: sorted(v) for k, v in sorted(slices.items())})
    g4 = gates.gate4(incumbent_flag_recall=base["summary"]["flag_recall"],
                     candidate_flag_recall=cand["summary"]["flag_recall"],
                     suppressed_flags=flags_dropped(b, c),
                     incumbent_schema_validity=schema_validity(base),
                     candidate_schema_validity=schema_validity(cand),
                     unhandled_errors=cand["failed_rollouts"], content_safety_passed=True,
                     escalation_flags={"applicable": True, "reason": "Lab 3 tickets carry escalation flags"})
    cpa = metrics(cand)["cost_per_accepted_case_usd"]
    b95, c95 = p95_seconds(base), p95_seconds(cand)
    g5 = gates.gate5(cost_per_accepted_usd=cpa, latency_p95_seconds=c95, incumbent_latency_p95_seconds=b95,
                     **SLA.get(cand["lab"], {}))  # without SLA limits declared before the runs: unevaluated
    latency = {"incumbent_p95_seconds": b95, "candidate_p95_seconds": c95,
               "ratio": round(c95 / b95, 3) if b95 and c95 is not None else None}
    escaped_blocks = escaped["ci_low"] > 0
    out = {"G2": g2, "G3": g3, "G4": g4, "G5": g5}
    dec = gates.decision(out, training=False)
    if escaped_blocks and dec["decision"] == "promote":
        dec = {"decision": "reject", "reason": "the escaped-error rate rose with an interval above zero"}
    return {"gates": out, "flag_drops": flag_drops(b, c), "latency": latency,
            "ticket_accuracy_interval": interval, "escaped_error_interval": escaped,
            "escaped_error_blocks": escaped_blocks, "decision": dec}


def _identity(receipt: dict | None) -> tuple[dict, dict]:
    """The agent and inputs a receipt is bound to: the run manifest (R1 on) or R0's post-hoc check (F942)."""
    cap = (receipt or {}).get("capture") or {}
    if cap.get("status") == "bound":
        return cap["identity"]["agent"], cap["identity"]["inputs"]
    post = cap.get("post_hoc_check") or {}
    return post.get("agent_now") or {}, post.get("inputs_now") or {}


SPECIALIST_ROLES = (("extractor", "SPECIALIST_EXTRACT_DEPLOYMENT"), ("coder", "SPECIALIST_CODE_DEPLOYMENT"))


def specialist_deployments(receipt: dict | None) -> dict:
    """The deployment each specialist role ran on, from the agent environment the receipt is bound to (F1082)."""
    env = _identity(receipt)[0].get("environment_variables", {})
    return {role: env.get(key) or DEFAULT_SPECIALIST for role, key in SPECIALIST_ROLES}


def specialists_text(deployments: dict) -> str:
    """One name when one deployment serves both roles (the workshop's runs), else each role's deployment."""
    if len(set(deployments.values())) == 1:
        name = deployments["extractor"]
        return f"{name} ({model_name(name)}) specialists"
    return "specialists " + " and ".join(f"{role} {name} ({model_name(name)})" for role, name in deployments.items())


NOT_RUN = {"model": None, "version": None, "prompt_hash": None, "reasoning_setting": None, "adapter_id": None,
           "job_id": None, "hyperparameters": {}, "grader_version": None}


def package(lab: str, rung: str, receipt: dict | None, config: str, opt: dict) -> dict:
    agent_id = _identity(receipt)[0]
    env = agent_id.get("environment_variables", {})
    orchestrator = effective_orchestrator(receipt) if receipt and config != "baseline" else (
        env.get("AZURE_AI_MODEL_DEPLOYMENT_NAME") or DEFAULT_ORCHESTRATOR)
    return {"model": f"{orchestrator} ({model_name(orchestrator)}) with {specialists_text(specialist_deployments(receipt))}",
            "version": f"{(receipt or {}).get('agent')} {rung} (agent version {agent_id.get('version', 'unrecorded')})",
            "prompt_hash": config_hash(lab, config), "reasoning_setting": env.get("SPECIALIST_CODE_OPTIONS"),
            "adapter_id": None, "job_id": opt["job"] if rung == "R1" else None,
            "hyperparameters": {"config": config, "repeats": 3}, "grader_version": (receipt or {}).get("gold_sha256")}


def splits(lab: str, receipt: dict | None, opt: dict) -> dict:
    hashes = dict.fromkeys(SPLITS)
    hashes["optimizer"] = opt["dataset_sha256"]
    dev = _identity(receipt)[1].get("inputs_sha256")
    if dev:
        hashes["development"] = dev
    return hashes


def published() -> bool:
    return RUN_DIR.resolve() == EVIDENCE.resolve()


def _candidate(receipt: dict | None) -> str | None:
    return _identity(receipt)[0].get("environment_variables", {}).get("OPTIMIZATION_CANDIDATE_ID") if receipt else None


def local_optimizer(r1: dict | None) -> dict:
    """A participant's optimizer receipt: the candidate their R1 receipt ran, its job, and their dataset's hash."""
    candidate = _candidate(r1)
    parts = (candidate or "").split("_")
    job = "_".join(parts[1:3]) if candidate and len(parts) >= 4 and parts[0] == "cand" else None
    dataset = OPTIMIZER_DATASET
    return {"job": job, "candidate": candidate,
            "dataset_sha256": hashlib.sha256(dataset.read_bytes()).hexdigest() if dataset else None}


def comparable(lab: str, r0: dict, r1: dict, opt: dict) -> list[str]:
    """Why R1 cannot be compared with R0: different inputs, gold, repeats, specialists or candidate (F1047)."""
    problems = []
    (a0, i0), (a1, i1) = _identity(r0), _identity(r1)
    if r0["lab"] != lab or r1["lab"] != lab or r0["split"] != r1["split"]:
        problems.append("the receipts are for different labs or splits")
    if r0["repeats"] != r1["repeats"]:
        problems.append(f"R0 ran {r0['repeats']} repeats and R1 {r1['repeats']}")
    if r0.get("gold_sha256") != r1.get("gold_sha256"):
        problems.append("the gold differs")
    if not i0.get("inputs_sha256") or i0.get("inputs_sha256") != i1.get("inputs_sha256"):
        problems.append("the inputs sent differ or were not recorded")
    e0, e1 = a0.get("environment_variables", {}), a1.get("environment_variables", {})
    for key in ("SPECIALIST_EXTRACT_DEPLOYMENT", "SPECIALIST_CODE_DEPLOYMENT"):
        if e0.get(key) != e1.get(key):
            problems.append(f"{key} differs ({e0.get(key)} to {e1.get(key)}), so the comparison is not same-serving")
    if e0.get("OPTIMIZATION_CANDIDATE_ID"):
        problems.append("R0 ran a candidate, not the baseline")
    if not opt["candidate"] or _candidate(r1) != opt["candidate"]:
        problems.append(f"R1 ran candidate {_candidate(r1)}, not the optimizer's {opt['candidate']}")
    return problems


def validate(receipts: list[dict | None]) -> None:
    """Every orchestrator deployment a receipt used resolves to a candidate folder and a price, before any write."""
    for receipt in receipts:
        if receipt is not None:
            orchestrator_price(effective_orchestrator(receipt))


def write(lab: str) -> dict:
    r0, r1 = load(lab, "R0"), load(lab, "R1")
    if r0 is None:
        raise SystemExit(f"No R0 receipt in {RUN_DIR / lab}: run 'rollout score' with the same --run-dir first")
    validate([r0, r1])
    opt = OPTIMIZER[lab] if published() else local_optimizer(r1)
    report = {"lab": lab, "rungs": {"R0": rung_view(r0)}, "R2": R2_REASON}
    problems = comparable(lab, r0, r1, opt) if r1 is not None and (opt["candidate"] or not published()) else []
    if not published() and r1 is None:
        report["R1"] = {"status": "not run in this folder", "job": None, "candidate": None,
                        "reason": f"No R1 receipt in {RUN_DIR.name}{'/'}{lab}: this report shows R0 alone until you "
                                  "measure an applied candidate as rung R1 in the same folder"}
    elif problems:
        report["R1"] = {"status": "not comparable", "job": opt["job"], "candidate": opt["candidate"],
                        "reason": "R1 is not compared with R0: " + "; ".join(problems)}
    elif opt["job"] is None:
        report["R1"] = {"status": "pending", "job": None, "candidate": None,
                        "reason": "No optimizer job has run for this lab yet; no R1 row is written until it has"}
    elif opt.get("running"):
        report["R1"] = {"status": "optimizer job running", "job": opt["job"], "candidate": None,
                        "reason": f"Agent Optimizer job {opt['running']}; no R1 row is written until it ends and its "
                                  "best candidate is measured on development"}
    elif opt["candidate"] is None:
        report["R1"] = {"status": "optimizer kept the baseline", "job": opt["job"],
                        "reason": "the optimizer's best candidate was its baseline, so the R1 package is the R0 package; no development run"}
    elif r1 is None:
        report["R1"] = {"status": "pending", "job": opt["job"], "candidate": opt["candidate"]}
    else:
        report["rungs"]["R1"] = rung_view(r1)
        report["R1"] = {"status": "measured", "job": opt["job"], "candidate": opt["candidate"], **compare(r0, r1)}
    lab_dir = RUN_DIR / lab
    (lab_dir / "gates.json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8", newline="\n")
    (lab_dir / "gates.md").write_text(markdown(report), encoding="utf-8", newline="\n")
    (lab_dir / "serving.md").write_text(serving_md(lab, {"R0": r0, "R1": r1}, report["R1"]), encoding="utf-8",
                                        newline="\n")
    ledger = ExperimentLedger(lab_dir)
    latest, corrections = {}, Counter()
    for e in ledger.attempts():
        latest[e.get("corrects") or e["attempt_id"]] = e
        corrections[e.get("corrects")] += 1
    rows = [(f"t91-{lab}-R0", "R0", r0, "baseline", "baseline", "R0 measured on development with base specialists")]
    if report["R1"]["status"] == "measured":
        d = report["R1"]["decision"]
        rows.append((f"t91-{lab}-R1", "R1", r1, opt["candidate"], d["decision"], d["reason"]))
    elif report["R1"]["status"] not in ("pending", "optimizer job running", "not run in this folder", "not comparable"):
        rows.append((f"t91-{lab}-R1", "R1", None, "baseline", "not run", report["R1"]["reason"]))
    if published():
        rows.append((f"t91-{lab}-R2", "R2", None, None, "not available", R2_REASON))
    for attempt_id, rung, receipt, config, decision, reason in rows:
        gate_rows = report["R1"].get("gates", {}) if rung == "R1" and receipt else {}
        ran = config is not None  # R2 never ran: no package or split is claimed (F992)
        row = {"attempt_id": attempt_id, "rung": rung,
               "package": package(lab, rung, receipt or r0, config, opt) if ran else NOT_RUN,
               "split_hashes": splits(lab, receipt or r0, opt) if ran else dict.fromkeys(SPLITS),
               "metrics": metrics(receipt) if receipt else {}, "cost": {"usd": metrics(receipt)["cost_usd"]} if receipt else {},
               "latency": {**receipt["seconds"], "p95": p95_seconds(receipt)} if receipt else {}, "gates": gate_rows,
               "decision": decision, "reason": reason}
        prior = latest.get(attempt_id)
        if prior is not None and _same(prior, row):
            continue
        if prior is not None:
            row.update(attempt_id=f"{attempt_id}-c{corrections[attempt_id] + 1}", corrects=attempt_id,
                       supersedes=prior["attempt_id"], reason=f"{reason} [corrects {prior['attempt_id']}: {CORRECTION}]")
        ledger.append(row)
    return report


def _same(prior: dict, row: dict) -> bool:
    """Whether a recorded attempt already holds what this run computes (reasons compared without the correction note)."""
    def canon(e):
        e = {k: e[k] for k in COMPARED}
        e["reason"] = e["reason"].split(" [corrects ")[0]
        return json.dumps(e, sort_keys=True)
    return canon(prior) == canon(row)


def same_serving(receipts: dict, r1: dict) -> str:
    """What the receipts show about the specialists across rungs, and whether the gate report compared them (F1082)."""
    if receipts.get("R1") is None:
        return f"Only R0 is measured here (R1: {r1['status']}), so no rungs are compared."
    before, after = specialist_deployments(receipts["R0"]), specialist_deployments(receipts["R1"])
    changed = [f"the {role} from `{before[role]}` to `{after[role]}`" for role in before if before[role] != after[role]]
    if changed:
        return ("R0 and R1 ran on different specialist deployments (" + ", ".join(changed) + "), so the comparison is "
                f"not same-serving and the gate report does not compare them (R1: {r1['status']}).")
    same = "the same specialist deployments, role by role" + (" (serverless, decision D3)" if published() else "")
    if r1["status"] != "measured":
        return f"R0 and R1 ran on {same}, but the gate report does not compare them (R1: {r1['status']}; see gates.md)."
    return f"R0 and R1 ran on {same}, so the gate comparison here is same-serving for the specialists."


def serving_md(lab: str, receipts: dict, r1: dict) -> str:
    """Where each rung ran: the agent version each receipt is bound to and the deployments' lifecycles."""
    lines = [f"# Lab {lab}: serving", "",
             same_serving(receipts, r1) + " R2 (Managed Compute adapters) is " + R2_REASON + ".", "",
             "| Rung | Hosted agent | Agent version | Candidate config | Orchestrator (effective) | Extractor | Coder |",
             "|---|---|---|---|---|---|---|"]
    notes = []
    for rung, receipt in receipts.items():
        if receipt is None:
            continue
        agent_id = _identity(receipt)[0]
        env = agent_id.get("environment_variables", {})
        orchestrator = effective_orchestrator(receipt)
        roles = specialist_deployments(receipt)
        lines.append(f"| {rung} | `{receipt['agent']}` | {agent_id.get('version', 'unrecorded')} | "
                     f"{env.get('OPTIMIZATION_CANDIDATE_ID') or 'baseline'} | `{orchestrator}` ({model_name(orchestrator)}) | "
                     f"`{roles['extractor']}` | `{roles['coder']}` |")
        if (receipt.get("capture") or {}).get("status") != "bound":
            notes.append(f"{rung} was captured before run manifests existed (F942): its agent version and deployments "
                         "are what its post-hoc check read from the service after the run, not a record made during it.")
        checked =((receipt.get("capture") or {}).get("identity") or {}).get("serving")
        if checked is not None and orchestrator not in checked:
            notes.append(f"{rung} ran its orchestrator on `{orchestrator}`, which the candidate's metadata.yaml names in "
                         f"place of the agent's `{env.get('AZURE_AI_MODEL_DEPLOYMENT_NAME')}`. The run manifest's serving "
                         f"check covered only {', '.join(f'`{n}`' for n in sorted(checked))}, so that deployment's "
                         "lifecycle was not checked during the run; its lifecycle receipt is listed below. The capture "
                         "is kept as it was (F1045); runs from now on add the candidate's deployment to the check.")
    lines += [""] + notes + ([""] if notes else [])
    if not published():
        return "\n".join(lines + ["Lifecycle receipts are kept only for the workshop's deployments.", ""])
    lines += ["| Deployment | Model | SKU, capacity | Content filter | Created (service) | Deleted |", "|---|---|---|---|---|---|"]
    for path in sorted((EVIDENCE / "serving").glob("fsi-lab03-*.json")):
        for life in json.loads(path.read_text(encoding="utf-8")).get("lifecycles", []):
            create = life.get("create") or {}
            lines.append(f"| `{life['name']}` | {life['model']} {life.get('model_version', '')} | {life.get('sku')}, {life.get('capacity')} | "
                         f"{create.get('rai_policy', 'unrecorded')} | {create.get('created_at', 'n/a')} | "
                         f"{(life.get('deleted') or {}).get('at', 'not yet')} |")
    lines += ["", "Lifecycle receipts: [serving](../serving/). Cost is never compared across serving modes.", ""]
    return "\n".join(lines)


def _pct(v):
    return "n/a" if v is None else f"{100 * v:.1f}%"


def _accuracy(m: dict) -> str:
    """One figure where the scored gold is the business gold, both figures, labelled, where it is not (F996)."""
    parts = []
    for f, v in m["ticket_accuracy"].items():
        if v["scored_gold_basis"] == "business gold":
            parts.append(f"{f} {_pct(v['scored_gold'])}")
        elif v["business_gold"] is None:
            parts.append(f"{f} {_pct(v['scored_gold'])} on code-independent fields; code-dependent fields: not "
                         f"measured, no linked gold")
        else:
            parts.append(f"{f} {_pct(v['scored_gold'])} against the {v['scored_gold_basis'].split(':')[0]}, "
                         f"{_pct(v['business_gold'])} against the business gold")
    return "; ".join(parts)


def markdown(report: dict) -> str:
    lab = report["lab"]
    lines = [f"# Lab {lab}: HC-3 gates", "",
             "Generated by `python -m labs.lab03_agents.gates_report --lab " + lab + "` from the rung receipts in this folder. "
             "Development split, 3 rollouts per case, rules-derived gold, release policy at precision 0.95 with five-fold cross-fitting.", "",
             "| Rung | Ticket accuracy | Correct straight-through | Escaped errors | Flag recall | Schema valid | Failed requests | Released (fixed precision 0.95) | Cases released, accepted | Cost per case (USD) | Cost per accepted case (USD) | p95 latency (s) |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for rung, m in report["rungs"].items():
        lines.append(f"| {rung} | {_accuracy(m)} | {_pct(m['correct_straight_through_rate'])} | {_pct(m['escaped_error_rate'])} | "
                     f"{_pct(m['flag_recall'])} | {_pct(m['schema_validity'])} | {m['failed_rollouts']} | "
                     f"{m['fixed_precision_note']} | {m['released_cases']}, {m['accepted_cases']} | {m['cost_per_case_usd']:.4f} | "
                     f"{'none accepted' if m['cost_per_accepted_case_usd'] is None else round(m['cost_per_accepted_case_usd'], 4)} | "
                     f"{'not recorded' if m['latency_p95_seconds'] is None else m['latency_p95_seconds']} |")
    rules = sorted({v["scored_gold_basis"] for m in report["rungs"].values() for v in m["ticket_accuracy"].values()}
                   - {"business gold"})
    lines += ["", "Schema valid: the share of rollouts whose final extraction and code answers passed the frozen "
              "schemas; a rollout without both answers counts as invalid. Failed requests are rollouts the endpoint "
              "never answered, counted separately. Cases released: cases with any released ticket, correct or not; "
              "accepted: cases with a released ticket that is correct (the cost denominator). p95 latency: the "
              "nearest-rank 95th percentile of the scored rollouts' seconds, retries included."]
    for rule in rules:
        if rule.startswith("fallback B"):
            lines += ["", f"Scoring rule ({rule}): the complaint rows carry no linked gold code, so tickets are compared "
                      "without their code-dependent fields (the category). Queue, flags, clocks, notice flags and the "
                      "acknowledgement draft are scored; a code outside the case's jurisdiction still fails. Code "
                      "accuracy is not measured, and no code-dependent improvement is claimed."]
        else:
            lines += ["", f"Scoring rule ({rule}): FNOL tickets are scored against the tool-scope gold because no round-3 "
                      "coder proposes FNOL peril codes. The business-gold figure beside it is the share that matches the "
                      "full business ticket, peril codes included."]
    if lab in SCOPE:
        lines += ["", "Scope: " + SCOPE[lab]]
    lines += _context(report)
    r1 = report["R1"]
    job = f"Optimizer job `{r1['job']}`." if r1["job"] else "No optimizer job yet."
    lines += ["", "## R1 (Agent Optimizer)", "", f"{job} Status: **{r1['status']}**."]
    if r1["status"] == "measured":
        g = r1["gates"]
        iv = g["G2"]["details"]["interval"] if "details" in g["G2"] else g["G2"]["interval"]
        acc = r1["ticket_accuracy_interval"]
        esc = r1["escaped_error_interval"]
        lines += ["", f"Candidate `{r1['candidate']}`.", "",
                  "| Gate | Result | Detail |", "|---|---|---|",
                  f"| G2 improvement (correct straight-through, paired case bootstrap) | {g['G2']['passed']} | difference {iv['difference']:+.3f}, 95% CI [{iv['ci_low']:+.3f}, {iv['ci_high']:+.3f}]; {g['G2']['reason']} |",
                  f"| Ticket accuracy (reported beside G2) | n/a | difference {acc['difference']:+.3f}, 95% CI [{acc['ci_low']:+.3f}, {acc['ci_high']:+.3f}] |",
                  f"| Escaped-error rate (a rise above zero blocks) | {'blocks' if r1['escaped_error_blocks'] else 'does not block'} | difference {esc['difference']:+.3f}, 95% CI [{esc['ci_low']:+.3f}, {esc['ci_high']:+.3f}] |",
                  f"| G3 no hidden regression (family slices) | {g['G3']['passed']} | {g['G3']['reason']} |",
                  f"| G4 flag recall never falls, no flag dropped, schema validity never falls | {g['G4']['passed']} | {g['G4']['reason']}{_drops(r1['flag_drops'])} |",
                  f"| G5 cost per accepted case and p95 latency | {g['G5']['passed']} | {g['G5']['reason']}{_latency(r1['latency'])} |",
                  "", f"**Decision: {r1['decision']['decision']}.** {r1['decision']['reason']}."]
    else:
        lines += ["", r1.get("reason", "Waiting for the R1 development receipt.")]
    lines += ["", "## R2 (tuned adapters)", "", f"**{report['R2']}.** No tuned-adapter gain is claimed.", ""]
    return "\n".join(lines)


def _ceiling(lab: str, family: str) -> str:
    """The gold-input ceiling: the share of development cases the gold answers make correctly straight-through."""
    own = EVIDENCE / lab / "gold-stp-ceiling.json"  # the joint-row labs keep their own receipt
    if own.exists():
        split = json.loads(own.read_text(encoding="utf-8")).get("splits", {}).get("development")
        return f"{_pct(split['rate'])} ({split['gold_straight_through']} of {split['cases']} cases)" if split else "not recorded"
    if not CEILING.exists():
        return "not recorded"
    data = json.loads(CEILING.read_text(encoding="utf-8"))
    split = data.get("splits", {}).get(f"{lab} {family} development")
    if split:
        return f"{_pct(split['rate'])} ({split['gold_straight_through']} of {split['cases']} cases)"
    return data.get("by_design", {}).get(f"{lab} {family}") or "not recorded"


def _context(report: dict) -> list[str]:
    """Per-family rates beside the gold-input ceiling, and each rung's five fold release decisions (F997)."""
    lab = report["lab"]
    lines = ["", "## Per family and the gold-input ceiling", "",
             "The ceiling is the share of development cases that the gold extraction and gold codes make correctly "
             "straight-through; no agent can exceed it.", "",
             "| Rung | Family | Cases | Correct straight-through | Escaped errors | Flag recall | Gold-input ceiling |",
             "|---|---|---|---|---|---|---|"]
    for rung, m in report["rungs"].items():
        for family, v in m["by_family"].items():
            lines.append(f"| {rung} | {family} | {v['cases']} | {_pct(v['correct_straight_through_rate'])} | "
                         f"{_pct(v['escaped_error_rate'])} | {_pct(v['flag_recall'])} | {_ceiling(lab, family)} |")
    lines += ["", "## Release policy per fold", "",
              "Each fold's policy is fitted on the other four folds at target precision 0.95 (cross-fitting). The "
              "calibration columns say whether those folds qualified the policy; the last column is the precision "
              "the fold then achieved on its own released tickets, which can fall below the target (F1049).", "",
              "| Rung | Fold | Release | Calibration precision (other folds) | Eligible cases | Floor met | Achieved on this fold's released tickets |",
              "|---|---|---|---|---|---|---|"]
    for rung, m in report["rungs"].items():
        for fold, d in m["fold_release_decisions"].items():
            got = m["fold_precision"].get(str(fold)) or {}
            achieved = (f"{got['correct']} of {got['released_tickets']} ({_pct(got['precision'])})"
                        if got.get("released_tickets") else "nothing released")
            lines.append(f"| {rung} | {fold} | {'yes' if d.get('release') else 'no'} | {_pct(d.get('precision'))} | "
                         f"{d.get('eligible_cases')} | {d.get('floor_met')} | {achieved} |")
    return lines


def _latency(latency: dict) -> str:
    if latency["ratio"] is None:
        return "; p95 latency not recorded"
    return (f"; p95 latency {latency['incumbent_p95_seconds']} s to {latency['candidate_p95_seconds']} s, candidate to "
            f"baseline ratio {latency['ratio']:.2f}x; no SLA limits were declared before the runs")


def _drops(drops: list[dict]) -> str:
    if not drops:
        return "; no case raised a gold flag fewer times than the incumbent"
    return "; flags raised fewer times than the incumbent (case, flag, incumbent to candidate rollouts of 3): " + ", ".join(
        f"{d['case_id']} {d['flag']} {d['incumbent']} to {d['candidate']}" for d in drops)


def configure(args) -> None:
    """Check the participant's options before anything runs (F1046, F1047)."""
    global RUN_DIR, OPTIMIZER_DATASET
    if args.run_dir is not None:  # never the published folder or one inside it, checked before anything else
        RUN_DIR = participant_dir(args.run_dir, EVIDENCE)
    for entry in args.price:
        name, _, rest = entry.partition("=")
        parts = rest.split(",")
        try:
            if not name or len(parts) != 3 or not parts[0]:
                raise ValueError
            PRICE_ARGS[name.strip()] = (parts[0].strip(), float(parts[1]) / 1e6, float(parts[2]) / 1e6)
        except ValueError:
            raise SystemExit(f"--price {entry!r}: use <deployment>=<model>,<USD per 1M input>,<USD per 1M output>")
    for folder in args.configs:
        if not folder.is_dir():
            raise SystemExit(f"--configs {folder}: not a folder")
    CONFIG_DIRS[:0] = [c.resolve() for c in args.configs]
    if args.optimizer_dataset is not None and not args.optimizer_dataset.is_file():
        raise SystemExit(f"--optimizer-dataset {args.optimizer_dataset}: not a file")
    OPTIMIZER_DATASET = args.optimizer_dataset


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--lab", choices=sorted(OPTIMIZER), required=True)
    parser.add_argument("--run-dir", type=Path, help="your own runs (rollout score --run-dir); the default is the "
                        "published evidence")
    parser.add_argument("--configs", type=Path, action="append", default=[],
                        help="the folder a candidate was applied to (the azd project's .agent_configs)")
    parser.add_argument("--price", action="append", default=[], metavar="DEPLOYMENT=MODEL,IN,OUT",
                        help="an orchestrator deployment's model and USD per 1M input and output tokens")
    parser.add_argument("--optimizer-dataset", type=Path, help="the optimizer rows you registered (its SHA-256 is "
                        "recorded in the ledger)")
    args = parser.parse_args(argv)
    configure(args)
    report = write(args.lab)
    print(json.dumps({"lab": args.lab, "R1": report["R1"].get("status"),
                      "decision": (report["R1"].get("decision") or {}).get("decision")}))


if __name__ == "__main__":
    main()
