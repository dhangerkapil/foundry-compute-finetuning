"""Five bounded, resumable calls to the configured existing deployment.

Run through run_t1_checks.ps1 -Mode smoke so BuildCoordinator enablement is checked.
The script records each response before proceeding and refuses ambiguous retries.
"""
from dataclasses import asdict
from datetime import datetime, timezone
import json
from pathlib import Path

from fsi_ft.clients import chat
from fsi_ft.config import Settings

DESTINATION = Path("evidence/t1-smoke.json")


def main():
    settings = Settings.load()
    if not settings.frontier_deployment:
        raise ValueError("FRONTIER_DEPLOYMENT must name the existing deployment")
    state = json.loads(DESTINATION.read_text(encoding="utf-8")) if DESTINATION.exists() else {
        "task": "T1", "purpose": "Five-item harness connectivity smoke test; not a quality benchmark",
        "api_version": "v1", "deployment": settings.frontier_deployment,
        "usd_planning_allowance": 1.0,
        "price_status": "UNVERIFIED live rates; allowance is not billed cost",
        "rows": [],
    }
    if state.get("pending") is not None:
        raise RuntimeError("An earlier request has an uncertain outcome. Reconcile it before making another paid call.")
    if state["deployment"] != settings.frontier_deployment:
        raise ValueError("Existing receipt is for another deployment")

    def save():
        DESTINATION.parent.mkdir(parents=True, exist_ok=True)
        DESTINATION.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")

    for index in range(len(state["rows"]), 5):
        state["pending"] = index
        save()
        result = chat(settings, settings.frontier_deployment,
                      [{"role": "user", "content": f"Reply with only the number {index + 1}."}],
                      timeout=60, max_retries=0, max_completion_tokens=256)
        state["rows"].append({"id": index + 1, "checked_at": datetime.now(timezone.utc).isoformat(), **asdict(result)})
        state["pending"] = None
        save()
    state["completed"] = len(state["rows"]) == 5
    state["prompt_tokens"] = sum(row["prompt_tokens"] for row in state["rows"])
    state["completion_tokens"] = sum(row["completion_tokens"] for row in state["rows"])
    state["total_tokens"] = sum(row["total_tokens"] for row in state["rows"])
    save()
    print(json.dumps({k: v for k, v in state.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
