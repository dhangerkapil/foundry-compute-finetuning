"""Offline checks for the HC-1 agentic RFT probe's cleanup (fake OpenAI clients, no Azure calls)."""
from pathlib import Path
import sys
from types import SimpleNamespace as NS

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import hc1_agentic_probe as probe  # noqa: E402


class Jobs:
    def __init__(self, orphan_statuses, retrieve_error=False):
        self.orphan_statuses = list(orphan_statuses)
        self.retrieve_error = retrieve_error
        self.cancelled = []

    def create(self, **_):
        raise RuntimeError("refused")  # every submission is refused, so only the orphan is live

    def list(self, limit):
        return [NS(id="ftjob-orphan", status="running", user_provided_suffix=f"{probe.SUFFIX}-tools_only")]

    def cancel(self, job_id):
        self.cancelled.append(job_id)

    def retrieve(self, job_id):
        if self.retrieve_error:
            raise RuntimeError("transient")
        status = self.orphan_statuses.pop(0) if len(self.orphan_statuses) > 1 else self.orphan_statuses[0]
        return NS(id=job_id, status=status)


class Files:
    def __init__(self):
        self.deleted = []

    def create(self, file, purpose):
        return NS(id=f"file-{file[0]}", status="processed")

    def retrieve(self, file_id):
        return NS(id=file_id, status="processed")

    def delete(self, file_id):
        self.deleted.append(file_id)


def client(jobs, files):
    graders = NS(validate=lambda grader: {"ok": True})
    return NS(files=files, fine_tuning=NS(jobs=jobs, alpha=NS(graders=graders)))


def run(monkeypatch, tmp_path, jobs):
    files, saved = Files(), {}
    monkeypatch.setattr(probe, "DATA", tmp_path)
    monkeypatch.setattr(probe, "settings", lambda: NS())
    monkeypatch.setattr(probe, "save", lambda name, value, s: saved.update(value))
    monkeypatch.setattr(probe, "clients", lambda s, scope=None: {"openai": client(jobs, files)})
    monkeypatch.setattr(probe.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(sys, "argv", ["probe", "--models", "gpt-oss-120b", "--route", "openai",
                                      "--variants", "tools_only"])
    code = 0
    try:
        probe.main()
    except SystemExit as exc:
        code = exc.code
    return code, saved, files


def test_orphan_is_polled_until_cancelled(monkeypatch, tmp_path):
    jobs = Jobs(["cancelling", "cancelled"])
    code, saved, files = run(monkeypatch, tmp_path, jobs)
    assert code == 0
    assert jobs.cancelled == ["ftjob-orphan"]
    assert saved["still_running"] == [] and saved["cleanup_incomplete"] == []
    assert saved["cleanup"]["unrecorded_jobs"][0]["final_status"] == "cancelled"
    assert len(files.deleted) == 2


def test_orphan_that_never_stops_fails_the_run(monkeypatch, tmp_path):
    code, saved, _ = run(monkeypatch, tmp_path, Jobs(["cancelling"]))
    assert code == 1
    assert saved["still_running"] == ["ftjob-orphan"]


def test_orphan_poll_errors_fail_the_run_but_files_are_deleted(monkeypatch, tmp_path):
    code, saved, files = run(monkeypatch, tmp_path, Jobs(["cancelled"], retrieve_error=True))
    assert code == 1
    assert saved["still_running"] == ["ftjob-orphan"]
    assert "final_poll_error" in saved["cleanup"]["unrecorded_jobs"][0]
    assert len(files.deleted) == 2


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
