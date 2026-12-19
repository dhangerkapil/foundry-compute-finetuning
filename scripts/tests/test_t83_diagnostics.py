import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("t83_diagnostics", ROOT / "scripts/t83_diagnostics.py")
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)


def test_full_failure_redacts_identifiers_and_secrets(tmp_path, monkeypatch):
    (tmp_path / ".env").write_text("FOUNDRY_ACCOUNT_NAME=private-account\nPASSWORD=private-password\n")
    (tmp_path / ".env.round3-secondary").write_text("FOUNDRY_PROJECT_NAME=private-project\n")
    monkeypatch.setenv("SAMPLE_API_KEY", "private-env-key")
    message = "admission stopped: PRIVATE-ACCOUNT private-project private-password private-env-key "
    guid = "-".join(("12345678", "1234", "1234", "1234", "123456789abc"))
    message += guid + " Bearer fake-token https://invalid.example/path"
    try:
        raise ValueError(message)
    except ValueError as error:
        result = d.safe_failure(error, tmp_path)
    raw = json.dumps(result)
    assert result["error_type"] == "ValueError"
    assert "admission stopped:" in result["message"]
    assert "Traceback (most recent call last)" in result["traceback"]
    assert "test_full_failure" in result["traceback"]
    for secret in ("PRIVATE-ACCOUNT", "private-account", "private-project", "private-password", "private-env-key",
                   guid, "fake-token", "invalid.example"):
        assert secret not in raw
    assert result["raw_diagnostic_written"] is False


def test_observer_keeps_frozen_return_and_thread_diagnostics(tmp_path):
    directory = tmp_path / "outputs/T83/diagnostics"
    fake = tmp_path / "labs/round3/validate_one.py"
    fake.parent.mkdir(parents=True)
    fake.write_text("def failure(phase, error):\n    return {'phase': phase, 'error_type': type(error).__name__}\n")
    driver = tmp_path / "driver.py"
    driver.write_text("import importlib.util, threading\n"
        f"s=importlib.util.spec_from_file_location('validator', {str(fake)!r})\n"
        "m=importlib.util.module_from_spec(s); s.loader.exec_module(m)\n"
        "def check():\n"
        "    try: raise RuntimeError('preserved inner message')\n"
        "    except RuntimeError as e:\n"
        "        assert m.failure('host',e)=={'phase':'host','error_type':'RuntimeError'}\n"
        "check(); t=threading.Thread(target=check); t.start(); t.join()\n")
    env = dict(os.environ)
    env.update(T83_DIAGNOSTIC_ROOT=str(tmp_path), T83_DIAGNOSTIC_DIRECTORY=str(directory),
               PYTHONPATH=os.pathsep.join((str(ROOT / "scripts"), str(ROOT / "scripts/t83_observer"))))
    result = subprocess.run([sys.executable, str(driver)], env=env, capture_output=True, timeout=60)
    assert result.returncode == 0, result.stderr
    rows = [json.loads(line) for path in directory.glob("*.jsonl") for line in path.read_text().splitlines()]
    assert len(rows) == 2
    assert all(row["message"] == "preserved inner message" and row["phase"] == "host" for row in rows)
