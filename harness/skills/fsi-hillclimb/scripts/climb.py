"""fsi-hillclimb: a guided, approval-gated hill climb of one use case on the workshop harness.

Subcommands:
  plan     Print the ladder for a use case, with gates, cost class and status per rung.
  dry-run  Climb a use case offline. Real contract and policy checks, SIMULATED scores,
           and a proven G7 refusal at the first billable rung. No cloud call is made.
  train    The one billable entry point. It wraps the harness `sft submit` or `rft submit`
           in fsi_ft.hillclimb.run_training, so the G1 and G7 receipt is written before
           the first upload and the job ID is bound to it. It refuses without both
           --execute and --approve-billable.
  install  Copy this skill into <repo>/.github/skills/fsi-hillclimb.

Apart from `train`, this script never submits training, creates hosting or calls a model.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME = "fsi-hillclimb"
SIMULATED_NOTICE = "SIMULATED dry run: stand-in scores, not model evidence"

OFFLINE = "offline, no cost"
INFERENCE = "inference on hosting that already exists"
BILLABLE = "BILLABLE: G7, needs --execute --approve-billable and a named approver"
BILLABLE_NO_FLAG = ("BILLABLE, no harness flag yet: record the named approver, cap and estimate in the ledger note "
                    "before you start it yourself")
PENDING_HC2 = ("PENDING HC-2 (UNVERIFIED): the harness has no Managed Compute target or adapter command yet "
               "(fsi_ft.deploy.deploy_managed_compute raises NotImplementedError) and no same-serving scorer. "
               "The live model lane stops after the dry run until HC-2 ships them.")
PENDING_HC6 = ("PENDING HC-6 (UNVERIFIED): the project has no hosted agent and no hosted-agent scorer that "
               "emits {case_id, repeat_id, score}. The live MAI lane stops after the dry run until HC-6 ships them.")
OPTIMIZER_COST = ("BILLABLE: an Agent Optimizer job is billed. The HC-1 estimate call returned about USD 0.15 low, "
                  "1.14 typical and 3.79 ceiling for one candidate (evidence/v2/hc1/agent-optimizer.json), plus "
                  "hosting the agent. The harness has no flag for it: record the approver and cap in the ledger "
                  "note, then start the job yourself.")
TRAIN = ("python <SKILL_ROOT>\\scripts\\climb.py train --ledger <ledger-dir> --attempt-id {attempt} --rung {rung} "
         "--execute --approve-billable -- {args}")
RFT_TRAIN = ("Training submission works through `train` once the contract's train and validation splits are frozen "
             "in RFT format (last message from the user or a tool). The bundled UC2-B contract is SFT-format, so "
             "`train --rung rft` on it fails validation.")
POLICY = ("Copy the 'policy' object from use-cases/<use-case>.json to policy-config.json, replace the placeholder "
          "SLA limits with your agreed ones, then: python -m fsi_ft hillclimb-policy --contract <split-contract> "
          "--config policy-config.json --output <climb-dir>\\policy --root .  (keep <climb-dir> inside the repository)")

LADDER = [
    {"id": "P0", "name": "Contract and policy freeze", "gates": "Contract verified; policy frozen before any score",
     "cost": {"model": OFFLINE, "mai": OFFLINE}, "status": {},
     "model_lane": "Verify the five-split contract and freeze metric, slices, thresholds and SLA.",
     "mai_lane": "Same, with agent=true and 3 repeats in the policy.",
     "command": POLICY},
    {"id": "R0", "name": "Baseline", "gates": "G1 headroom",
     "cost": {"model": INFERENCE + "; creating the LoRA target is " + BILLABLE_NO_FLAG, "mai": INFERENCE + "; hosting the agent is " + BILLABLE_NO_FLAG},
     "status": {"model": PENDING_HC2, "mai": PENDING_HC6},
     "model_lane": "Score the untuned base by calling the LoRA target deployment's name. Frontier and MAI comparators may sit beside it as labelled package comparisons.",
     "mai_lane": "Score the hosted MAI agent as deployed, 3 rollouts per case.",
     "command": "python -m fsi_ft hillclimb --stage baseline --config baseline.json --root . --output <ledger-dir>  (set \"rft\": true in baseline.json before an RFT rung)"},
    {"id": "R1", "name": "Configuration search", "gates": "G2 to G5",
     "cost": {"model": INFERENCE, "mai": OPTIMIZER_COST},
     "status": {"model": PENDING_HC2, "mai": PENDING_HC6},
     "model_lane": "Harness prompt search on the optimizer split only; the best variant faces the gates on development.",
     "mai_lane": "Agent Optimizer on the hosted agent; retain only candidates that pass the gates when scored independently.",
     "command": "python -m fsi_ft hillclimb --config attempt-r1.json --root . --output <ledger-dir>"},
    {"id": "R2", "name": "SFT adapter", "gates": "G1 recorded first, G7, then G2 to G5",
     "cost": {"model": BILLABLE, "mai": OFFLINE},
     "status": {"model": "Training submission works through `train`. Deploying the adapter onto the target is " + PENDING_HC2},
     "model_lane": "LoRA SFT on gpt-oss-120b, deployed as an adapter on the same target.",
     "mai_lane": "Not used; the MAI lane goes from configuration to RFT.",
     "command": "First record G1 headroom for the current incumbent (python -m fsi_ft hillclimb --stage baseline ... with its development scores), then: " + TRAIN.format(attempt="r2-sft", rung="sft", args="--training-file <train.jsonl> --validation-file <validation.jsonl> --model <base-model> --journal-dir <dir>")
                + "  then put the printed training_receipt_id and job_id in attempt-r2.json and run python -m fsi_ft hillclimb --config attempt-r2.json --root . --output <ledger-dir>"},
    {"id": "R3", "name": "RFT adapter", "gates": "G1 with 25 to 50% base failure, G7, then G2 to G5",
     "cost": {"model": BILLABLE, "mai": BILLABLE},
     "status": {"model": RFT_TRAIN + " Deploying the adapter is " + PENDING_HC2,
                "mai": RFT_TRAIN + " Scoring the tuned agent is " + PENDING_HC6},
     "model_lane": "LoRA RFT with a deterministic python or string_check grader, deployed as an adapter on the same target.",
     "mai_lane": "RFT of the MAI model with a deterministic unit-test or string_check grader.",
     "command": "First record RFT headroom for the current incumbent (baseline.json with \"rft\": true, 3 repeats per case), then: " + TRAIN.format(attempt="r3-rft", rung="rft", args="--training-file <train.jsonl> --validation-file <validation.jsonl> --model <model> --grader <grader.json> --journal-dir <dir>")
                + "  then the attempt with \"rung\": \"rft\" as for R2"},
    {"id": "R4", "name": "Agentic RFT (tools)", "gates": "G1, G7, then G2 to G5",
     "cost": {"model": BILLABLE_NO_FLAG, "mai": BILLABLE_NO_FLAG},
     "status": {"model": "PENDING HC-6 (UNVERIFIED): `fsi_ft rft submit` has no tools option, so no harness command exists. Probes only: no tool-using job has trained.",
                "mai": "PENDING HC-6 (UNVERIFIED): `fsi_ft rft submit` has no tools option, so no harness command exists. Probes only: no tool-using job has trained."},
     "model_lane": "RFT with tools and a python or string_check grader. HC-1 probes on gpt-oss-120b were accepted on the project route ({project-endpoint}/openai/v1) and cancelled before training; the account route refused the token. The endpoint grader type is not offered for gpt-oss-120b.",
     "mai_lane": "RFT with tools and a python or string_check grader; an HC-1 probe was accepted and cancelled before training. The endpoint grader is gated for MAI-Code-1.1-Flash, so do not plan on it.",
     "command": "(none yet: HC-6 adds tool-using RFT to the harness; submit it through the project route and wrap it in run_training)"},
    {"id": "R5", "name": "Cost-down", "gates": "Not decidable by the current engine",
     "cost": {"model": BILLABLE_NO_FLAG, "mai": BILLABLE_NO_FLAG},
     "status": {"model": "PENDING (UNVERIFIED): the harness engine accepts only prompt, sft and rft rungs, G2 needs a strictly positive gain, and G5 checks absolute SLA limits with no incumbent-cost comparison. An equally good, cheaper candidate is rejected. No reviewed non-inferiority rule exists.",
                "mai": "PENDING (UNVERIFIED): same engine limits as the model lane; no reviewed non-inferiority rule exists."},
     "model_lane": "A smaller model or another serving choice. Until a reviewed rule exists, report it as a descriptive comparison only, never as a promotion.",
     "mai_lane": "A cheaper model or tier for the agent; descriptive comparison only, as for the model lane.",
     "command": "(none: no harness decision rule for cost-down yet)"},
    {"id": "FINAL", "name": "Sealed final", "gates": "G6 once per chosen package",
     "cost": {"model": INFERENCE + " (the R0 target and the chosen adapter must still be deployed)", "mai": INFERENCE + " (the hosted agent must still be deployed)"},
     "status": {"model": PENDING_HC2, "mai": PENDING_HC6},
     "model_lane": "Score R0 and the chosen package once on the sealed final split with run_sealed_final.",
     "mai_lane": "Same, with 3 rollouts per case.",
     "command": "python: fsi_ft.hillclimb.run_sealed_final(<ledger-dir>, <scorer>, root='.')  # writes final_test_started first; no billable flags because it only calls existing hosting"},
]


class StepRefused(SystemExit):
    pass


def find_root(start: Path) -> Path:
    for candidate in [start, *start.parents]:
        if (candidate / "harness" / "fsi_ft" / "hillclimb.py").is_file() and (candidate / "data" / "packs").is_dir():
            return candidate
    raise SystemExit(f"Run from inside the workshop repository: no harness/fsi_ft found above {start}")


def load_harness(root: Path):
    sys.path.insert(0, str(root / "harness"))
    import fsi_ft  # noqa: PLC0415
    if not Path(fsi_ft.__file__).resolve().is_relative_to(root.resolve()):
        raise SystemExit(f"fsi_ft resolved outside this checkout ({fsi_ft.__file__}); run from the repository you intend to climb")
    from fsi_ft import gates, hillclimb, splits  # noqa: PLC0415
    return hillclimb, splits, gates


def load_use_case(name: str) -> dict:
    path = SKILL_ROOT / "use-cases" / f"{name}.json"
    if not path.is_file():
        known = sorted(p.stem for p in (SKILL_ROOT / "use-cases").glob("*.json"))
        raise SystemExit(f"Unknown use case {name!r}; known: {', '.join(known)}")
    return json.loads(path.read_text(encoding="utf-8"))


def approve(step: str, summary: str, args, current: dict) -> None:
    current["step"] = step.split()[0]
    print(f"\n== {step}: {summary}")
    if args.yes:
        print("   approved: --yes was given for this offline dry run")
        return
    if not sys.stdin.isatty():
        raise StepRefused(f"Step {step} needs a human approval. Read the step, then rerun with --yes or run interactively.")
    if input("   Approve this step? [y/N] ").strip().lower() not in {"y", "yes"}:
        raise StepRefused(f"Stopped before {step}: not approved")


def git_state(root: Path) -> dict:
    if not (root / ".git").exists():
        return {"head": None, "tracked_changes": None}

    def run(*cmd):
        try:
            return subprocess.run(["git", *cmd], cwd=root, capture_output=True, text=True, check=True).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            return None
    status = run("status", "--porcelain", "--untracked-files=no")
    return {"head": run("rev-parse", "HEAD"), "tracked_changes": None if status is None else len(status.splitlines())}


def simulated_arm(splits, contract: dict, root: Path, package: dict, metric: str, pass_rate: float, repeats: int = 2) -> dict:
    """Deterministic stand-in scores. They exercise the ledger and gates; they are not model results."""
    entry = contract["splits"]["development"]
    rows = [json.loads(line) for line in (root / entry["path"]).read_text(encoding="utf-8-sig").splitlines() if line.strip()]
    observations = []
    for row in rows:
        case = splits.input_identity(row)
        draw = int(hashlib.sha256(("fsi-hillclimb-dry-run|" + case).encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
        score = 1.0 if draw < pass_rate else 0.0
        observations.extend({"case_id": case, "repeat_id": r, "score": score} for r in range(repeats))
    return {"package": package, "metric": metric, "split": "development",
            "split_sha256": entry["sha256"], "observations": observations}


def bind_training_inputs(root: Path, rung: str, forwarded: list[str], split_hashes: dict) -> None:
    """Refuse unless the submitted files are byte-identical to the ledger's frozen train and validation splits.

    The values checked are the ones the harness CLI will use: the arguments are parsed with the same
    parser that `python -m fsi_ft <rung> submit` uses. Each file option must also appear exactly once,
    spelled in full, because argparse accepts abbreviations and keeps the last value.
    """
    file_flags = ("--training-file", "--validation-file")
    for arg in forwarded:
        name = arg.split("=", 1)[0]
        if name.startswith("--") and len(name) > 2 and name not in file_flags and any(f.startswith(name) for f in file_flags):
            raise ValueError(f"{name} abbreviates a training file option; spell --training-file and --validation-file "
                             "in full, once each; nothing was uploaded")
    for flag, split in zip(file_flags, ("train", "validation")):
        count = sum(1 for arg in forwarded if arg.split("=", 1)[0] == flag)
        if count != 1:
            raise ValueError(f"{flag} must be given exactly once; it must be the contract's frozen {split} split")
    from fsi_ft.__main__ import parser  # noqa: PLC0415
    try:
        effective = parser().parse_args([rung, "submit", *forwarded, "--execute", "--approve-billable"])
    except SystemExit as exc:
        raise ValueError(f"fsi_ft {rung} submit cannot parse the forwarded arguments; nothing was uploaded") from exc
    for flag, split, value in (("--training-file", "train", effective.training_file),
                               ("--validation-file", "validation", effective.validation_file)):
        if not value:
            raise ValueError(f"{flag} must be given exactly once; it must be the contract's frozen {split} split")
        path = Path(value) if Path(value).is_absolute() else root / value
        try:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
        except OSError as exc:
            raise ValueError(f"{flag} {value} cannot be read") from exc
        if digest != split_hashes.get(split):
            raise ValueError(f"{flag} {value} (sha256 {digest}) is not the ledger's frozen {split} split "
                             f"(sha256 {split_hashes.get(split)}); nothing was uploaded")


def guarded_training(hillclimb, root: Path, ledger: Path, *, attempt_id: str, rung: str,
                     execute: bool, approve_billable: bool, harness_args: list[str], runner=subprocess.run) -> dict:
    """Write the G1/G7 receipt through run_training, then submit with the harness CLI inside its callback.

    Before the harness CLI runs, the submitted files are bound by SHA-256 to the train and validation
    hashes in the receipt just written, so a development, optimizer or sealed file never reaches upload.
    """
    forwarded = [a for a in harness_args if a not in {"--", "--execute", "--approve-billable"}]

    def submit() -> dict:
        receipt = hillclimb.ExperimentLedger(ledger).read()[-1]
        if receipt.get("decision") != "training_started" or receipt.get("attempt_id") != attempt_id + "-start":
            raise RuntimeError("The training_started receipt for this attempt was not the last ledger event")
        bind_training_inputs(root, rung, forwarded, receipt["split_hashes"])
        env = {**os.environ, "PYTHONPATH": os.pathsep.join(filter(None, [str(root / "harness"), os.environ.get("PYTHONPATH")]))}
        done = runner([sys.executable, "-m", "fsi_ft", rung, "submit", *forwarded, "--execute", "--approve-billable"],
                      cwd=root, env=env, capture_output=True, text=True)
        if done.returncode != 0:
            raise RuntimeError(f"fsi_ft {rung} submit failed (exit {done.returncode}): {(done.stderr or '').strip()[-800:]}")
        text = done.stdout.strip()
        job = json.loads(text[text.index("{"):]) if "{" in text else {}
        if not isinstance(job.get("id"), str):
            raise RuntimeError("fsi_ft submit printed no job id; reconcile the journal before another attempt")
        return {"job_id": job["id"]}

    return hillclimb.run_training(ledger, submit, attempt_id=attempt_id, rung=rung, execute=execute,
                                  approve_billable=approve_billable, root=root)


def stamp_simulated(directory: Path) -> list[str]:
    """Label every rendered view of a dry-run ledger so a copied chart or page keeps its qualification."""
    stamped = []
    banner = f"> **{SIMULATED_NOTICE}.** Every score, safety result, cost and latency below is a stand-in from `climb.py dry-run`.\n\n"
    for name in ("gates.md", "ledger.md"):
        path = directory / name
        if path.is_file() and not path.read_text(encoding="utf-8").startswith("> **SIMULATED"):
            path.write_text(banner + path.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
            stamped.append(name)
    images = [directory / n for n in ("hillclimb.png", "pareto.png") if (directory / n).is_file()]
    if images:
        import matplotlib  # noqa: PLC0415
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt  # noqa: PLC0415
        for path in images:
            pixels = plt.imread(path)
            height, width = pixels.shape[:2]
            band, dpi = max(60, height // 12), 100
            fig = plt.figure(figsize=(width / dpi, (height + band) / dpi), dpi=dpi)
            fig.add_axes([0, 0, 1, height / (height + band)]).imshow(pixels)
            fig.axes[0].axis("off")
            fig.patches.append(plt.Rectangle((0, height / (height + band)), 1, band / (height + band),
                                             transform=fig.transFigure, color="#b00020"))
            fig.text(.5, 1 - band / (2 * (height + band)), SIMULATED_NOTICE.upper(), ha="center", va="center",
                     color="white", fontsize=max(14, band // 3), weight="bold")
            fig.savefig(path, dpi=dpi, metadata={"Description": SIMULATED_NOTICE})
            plt.close(fig)
            stamped.append(path.name)
    return stamped


def command_plan(args) -> int:
    use_case = load_use_case(args.use_case)
    lane = "mai" if use_case["lane"] == "mai" else "model"
    print(f"{use_case['title']} ({use_case['id']}), {lane} lane")
    print(f"Split contract: {use_case['split_contract']}")
    if use_case.get("schema_limitation"):
        print(f"LIVE CLIMB BLOCKED until resolved: {use_case['schema_limitation']}")
    for rung in LADDER:
        status = rung["status"].get(lane)
        print(f"\n{rung['id']} {rung['name']} [{rung['cost'][lane]}]\n  What: {rung[lane + '_lane']}\n  Gates: {rung['gates']}"
              + (f"\n  Status: {status}" if status else "") + f"\n  Command: {rung['command']}")
    return 0


def command_dry_run(args) -> int:
    root = find_root(Path(args.root).resolve() if args.root else Path.cwd().resolve())
    use_case = load_use_case(args.use_case)
    output = Path(args.output).resolve()
    if not output.is_relative_to(root):
        raise SystemExit(f"--output must be inside the repository ({root}); the harness refuses policy and ledger paths outside it. "
                         "Use, for example, outputs\\hillclimb\\uc2-b-dry-run.")
    if output.exists() and any(output.iterdir()):
        raise SystemExit(f"{output} is not empty. Use a new directory for each dry run; ledgers are append-only.")
    output.mkdir(parents=True, exist_ok=True)
    ledger_dir, policy_dir = output / "ledger", output / "policy"
    steps: list[dict] = []
    current = {"step": None}
    summary = {"skill": SKILL_NAME, "use_case": use_case["id"], "mode": "dry-run",
               "notice": f"{SIMULATED_NOTICE}. Nothing here is model evidence.", "steps": steps}

    def record(step: str, status: str, **detail):
        steps.append({"step": step, "status": status, **detail})
        print(f"   {step} {status}: " + "; ".join(f"{k}={v}" for k, v in detail.items()))

    try:
        approve("S0 preflight", "check the checkout, Python and the harness location", args, current)
        hillclimb, splits, gates = load_harness(root)
        state = git_state(root)
        record("S0", "passed", root=str(root), python=sys.version.split()[0], git_head=state["head"],
               tracked_changes=state["tracked_changes"])

        approve("S1 contract", f"verify available inputs for {use_case['split_contract']} (no scoring)", args, current)
        from fsi_ft.workshop_splits import rehearsal_contract
        contract, checked = rehearsal_contract(root, use_case["split_contract"])
        contract_path = output / "checked-contract.json"
        splits.write_contract(contract_path, contract)
        record("S1", "passed", contract_sha256=checked["contract_sha256"],
               contract_status=contract["status"], splits=",".join(sorted(checked["counts"])),
               sealed_final=checked.get("sealed_final", "file verified"),
               schema_limitation=contract.get("provenance", {}).get("schema_limitation", "none recorded"))

        approve("S2 policy", "freeze the bundled policy (placeholder SLA limits) before any measurement", args, current)
        policy = splits.freeze_evaluation_policy(contract, root=root, output=policy_dir, policy=use_case["policy"])
        record("S2", "passed", policy="bundled, placeholder SLA limits", policy_sha256=policy["policy_sha256"],
               slices=",".join(sorted(policy["slice_cases"])), slice_field=policy["slice_source"].get("field"))

        base_package = {"model": "SIMULATED-dry-run-base", "version": "none", "prompt_hash": "0" * 64,
                        "reasoning_setting": "low", "adapter_id": None, "job_id": None,
                        "hyperparameters": {}, "grader_version": "exact-code-v1"}
        common = {"split_contract": str(contract_path), "evaluation_policy": str(policy_dir / "evaluation-policy.json")}

        approve("R0 baseline", "record headroom (G1) for the untuned base with SIMULATED scores", args, current)
        base_arm = simulated_arm(splits, contract, root, base_package, policy["metric"], 0.55)
        baseline = hillclimb.evaluate_baseline({**common, "attempt_id": "SIMULATED-r0-baseline", "incumbent": base_arm},
                                               ledger_dir, root=root)
        g1 = baseline["gates"]["G1"]
        record("R0", "recorded", decision=baseline["decision"], G1=g1["passed"], mean=round(g1["details"]["mean"], 3))

        approve("R1 configuration", "compare a prompt-only candidate on development (G2 to G5), SIMULATED scores", args, current)
        candidate_package = {**base_package, "prompt_hash": "1" * 64}
        candidate_arm = simulated_arm(splits, contract, root, candidate_package, policy["metric"], 0.62)
        attempt = hillclimb.evaluate_attempt({
            **common, "attempt_id": "SIMULATED-r1-prompt", "rung": "prompt", "incumbent": base_arm, "candidate": candidate_arm,
            "fsi": {"incumbent_schema_validity": 1, "candidate_schema_validity": 1, "unhandled_errors": 0,
                    "content_safety_passed": True},
            "sla": {"cost_per_accepted_usd": 0.01, "latency_p95_seconds": 4, "incumbent_latency_p95_seconds": 4},
            "cost_source": "SIMULATED dry run"}, ledger_dir, root=root)["attempt"]
        record("R1", "recorded", decision=attempt["decision"],
               gates=",".join(f"{k}={v['passed']}" for k, v in attempt["gates"].items()))

        approve("R2 SFT adapter", "prove `train` refuses without --execute --approve-billable (G7)", args, current)
        expected = gates.gate7(execute=False, approve_billable=False)["reason"]
        try:
            guarded_training(hillclimb, root, ledger_dir, attempt_id="SIMULATED-r2-sft", rung="sft", execute=False,
                             approve_billable=False, harness_args=[],
                             runner=lambda *a, **k: (_ for _ in ()).throw(AssertionError("submit must not run")))
        except ValueError as exc:
            if str(exc) != expected:
                raise
            record("R2", "stopped at G7 (expected)", refusal=str(exc))
        else:
            raise SystemExit("G7 did not refuse an unapproved training call; stop and investigate")

        for rung in LADDER[4:]:
            record(rung["id"], "planned, not run", gates=rung["gates"], readiness=rung["status"].get("model", "ready"))
        record("views", "labelled SIMULATED", files=",".join(stamp_simulated(ledger_dir)))
    except StepRefused as stop:
        summary["stopped"] = str(stop)
        print(f"\n{stop}")
    except (Exception, SystemExit) as exc:  # noqa: BLE001 - every failure must reach the summary
        summary["failed"] = {"step": current["step"], "error_type": type(exc).__name__, "error": str(exc)}
        steps.append({"step": current["step"], "status": "failed", "error": str(exc)})
        print(f"\nFAILED at {current['step']}: {type(exc).__name__}: {exc}", file=sys.stderr)
    finally:
        (output / "dry-run-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"\nSummary: {output / 'dry-run-summary.json'}\nLedger: {ledger_dir}")
    return 1 if ("stopped" in summary or "failed" in summary) else 0


def command_train(args) -> int:
    root = find_root(Path(args.root).resolve() if args.root else Path.cwd().resolve())
    hillclimb, _, _ = load_harness(root)
    receipt = guarded_training(hillclimb, root, Path(args.ledger).resolve(), attempt_id=args.attempt_id, rung=args.rung,
                               execute=args.execute, approve_billable=args.approve_billable, harness_args=args.harness_args)
    print(json.dumps({"training_receipt_id": receipt["event_id"], "job_id": receipt["training_job_id"],
                      "next": "Set training_receipt_id, rung and the candidate package's job_id in the attempt config, "
                              "deploy and score the adapter, then run python -m fsi_ft hillclimb."}, indent=2))
    return 0


def command_install(args) -> int:
    target_repo = Path(args.target).resolve()
    is_workshop = (target_repo / "harness" / "fsi_ft" / "hillclimb.py").is_file()
    if not (target_repo / ".git").exists() and not is_workshop and not args.force:
        raise SystemExit(f"{target_repo} is neither a git repository nor a workshop folder (no harness/fsi_ft); "
                         "check the path, or pass --force to install anyway")
    destination = (target_repo / ".github" / "skills" / SKILL_NAME).resolve()
    if destination == SKILL_ROOT or SKILL_ROOT.is_relative_to(destination) or destination.is_relative_to(SKILL_ROOT):
        raise SystemExit(f"Refusing to install over the copy that is running ({SKILL_ROOT}). "
                         "Run install from the workshop's harness\\skills\\fsi-hillclimb instead.")
    if destination.exists():
        if not args.force:
            raise SystemExit(f"{destination} exists; pass --force to replace it")
        shutil.rmtree(destination)
    shutil.copytree(SKILL_ROOT, destination, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    print(f"Installed {SKILL_NAME} to {destination}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="climb.py", description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    plan = sub.add_parser("plan", help="print the ladder for a use case")
    plan.add_argument("--use-case", default="uc2-b")
    dry = sub.add_parser("dry-run", help="climb offline with simulated scores")
    dry.add_argument("--use-case", default="uc2-b")
    dry.add_argument("--output", required=True, help="new directory inside the repository, for example outputs/hillclimb/uc2-b-dry-run")
    dry.add_argument("--root", help="repository root (default: search upwards from the current directory)")
    dry.add_argument("--yes", action="store_true", help="approve every offline step of this dry run")
    for flag in ("--execute", "--approve-billable"):
        dry.add_argument(flag, action="store_true", help=argparse.SUPPRESS)
    train = sub.add_parser("train", help="BILLABLE: guarded SFT or RFT submission through run_training")
    train.add_argument("--ledger", required=True, help="the climb's ledger directory (holds the passing G1 baseline)")
    train.add_argument("--attempt-id", required=True)
    train.add_argument("--rung", choices=("sft", "rft"), required=True)
    train.add_argument("--root", help="repository root (default: search upwards from the current directory)")
    train.add_argument("--execute", action="store_true")
    train.add_argument("--approve-billable", action="store_true")
    train.add_argument("harness_args", nargs=argparse.REMAINDER,
                       help="after --, the arguments for `python -m fsi_ft <rung> submit`")
    install = sub.add_parser("install", help="copy this skill into <repo>/.github/skills")
    install.add_argument("--target", default=".", help="repository or delivered workshop folder to install into")
    install.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)
    if args.command == "dry-run" and (args.execute or args.approve_billable):
        parser.error("dry-run never performs billable work; use `climb.py train` for the billable training rungs")
    return {"plan": command_plan, "dry-run": command_dry_run, "train": command_train,
            "install": command_install}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())


