"""Finite GET-only cleanup after disable; no live request is performed."""
from datetime import timedelta

import pytest

from labs.hc4.tests.test_training_transport import work


def test_cleanup_reads_ignore_disable_but_keep_original_finite_end(work):
    work.enabled = False
    end = work.now + timedelta(seconds=30)
    item = work.transport("primary", cleanup_reads=True, admission_deadline=end)
    assert 0 < item.check() <= 30
    assert item.cleanup is False and item.cleanup_job_id is None
    work.now = end
    with pytest.raises(TimeoutError):
        item.check()


@pytest.mark.parametrize("settings", [
    {"cleanup": True, "cleanup_job_id": "ftjob-owned"},
    {"cleanup_job_id": "ftjob-owned"},
    {"cleanup_reads": 1},
])
def test_cleanup_read_mode_cannot_grant_mutation_authority(work, settings):
    with pytest.raises(ValueError):
        work.transport("primary", **{"cleanup_reads": True, **settings})


def test_cleanup_reads_refuse_missing_or_expired_deadline(work):
    for deadline in (None, work.now, work.now - timedelta(seconds=1)):
        with pytest.raises(ValueError):
            work.transport("primary", cleanup_reads=True, admission_deadline=deadline)
