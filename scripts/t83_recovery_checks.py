"""Run focused recovery checks with collection-stage stall diagnostics."""
import faulthandler
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

faulthandler.dump_traceback_later(60, repeat=True)
try:
    import pytest
    result = pytest.main([
        "-vv",
        "labs/round3/tests/test_resource_adapters.py",
        "labs/round3/tests/test_resource_recovery.py",
        "labs/round3/tests/test_provision_secondary.py",
    ])
finally:
    faulthandler.cancel_dump_traceback_later()
sys.exit(result)
