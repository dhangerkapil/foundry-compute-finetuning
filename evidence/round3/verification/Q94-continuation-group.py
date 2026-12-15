"""Non-launching arithmetic excerpt from an internal, non-published launcher.

Only the two exact function definitions below are reproduced. The full
launcher also implements machine gating, guard/owner/capture orchestration,
child supervision, cleanup and process management. Those behaviors are
omitted here and are not verified by the adjacent arithmetic tests.
This excerpt cannot create a host or dispatch a model request.
"""

def supervisor_budget(specs, *, startup_grace, cleanup_margin):
    """Cover each unchanged guard horizon and its final process join."""
    longest_horizon = max(startup_grace(spec) + spec["lifetime_seconds"] for spec in specs)
    return 900 + longest_horizon + 2 * cleanup_margin + 120


def check_supervisor_launch(now, hard_end, required_seconds):
    """Refuse a launch when the one-time supervisor slack is exhausted."""
    if now + required_seconds >= hard_end:
        raise TimeoutError("Too little supervisor time remains for the unchanged guard horizon")
