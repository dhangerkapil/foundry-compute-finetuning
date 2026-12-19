"""Guard failures and explicit adoption never replay a paid training submission."""
from copy import deepcopy
import json
from pathlib import Path

import pytest

from labs.lab02 import run_pilot as pilot
from labs.lab02 import run_preview as base
from labs.lab02 import extend_preview as guard
from labs.lab02.tests.test_extend_preview import setup, Client
from labs.lab02.tests.test_run_pilot import prepared


def test_nontransient_reconciliation_error_reloads_accepted_journal_and_cancels(prepared, monkeypatch):
    recorded = base.load(prepared.folder/'job.json')
    pending = deepcopy(recorded)
    pending.update(status='pending')
    pending.pop('response')
    base.save(prepared.folder/'job.json', pending)
    client = Client(prepared)
    def failed_reconciliation(*args):
        # The create completes concurrently while the guard still holds pending state.
        base.save(prepared.folder/'job.json', recorded)
        raise AttributeError('unexpected service union during reconciliation')
    monkeypatch.setattr(base, 'reconciled_job', failed_reconciliation)
    with pytest.raises(AttributeError):
        pilot.watch(prepared.settings, client, prepared.folder, clock=prepared.clock,
                    sleep=prepared.clock.sleep, disabled=lambda: False)
    assert client.cancels == 1
    result = base.load(base.EVIDENCE/'fixture/result.json')
    assert result['response']['status'] == 'cancelled'
    assert base.load(prepared.folder/'job.json') == recorded


def test_candidate_is_cancelled_when_error_follows_reconciliation(prepared, monkeypatch):
    journal = base.load(prepared.folder/'job.json')
    journal.update(status='pending')
    journal.pop('response')
    base.save(prepared.folder/'job.json', journal)
    client = Client(prepared)
    client.fine_tuning.jobs.list = lambda **kw: {'data': [deepcopy(client.job)], 'has_more': False}
    original_save = base.save
    def save(path, value, settings=None):
        if path.name == 'reconciled-job.json':
            raise PermissionError('one failed recovery-receipt write')
        return original_save(path, value, settings)
    monkeypatch.setattr(base, 'save', save)
    with pytest.raises(PermissionError):
        pilot.watch(prepared.settings, client, prepared.folder, clock=prepared.clock,
                    sleep=prepared.clock.sleep, disabled=lambda: False)
    assert client.cancels == 1
    assert base.load(prepared.folder/'job.json')['status'] == 'pending'


@pytest.mark.parametrize('created', [800, 1300])
def test_clock_skew_is_recorded_and_does_not_block_cancellation(prepared, created):
    journal = base.load(prepared.folder/'job.json')
    journal['response']['created_at'] = created
    base.save(prepared.folder/'job.json', journal)
    client = Client(prepared)
    client.job['created_at'] = created
    intent = base.load(prepared.folder/'watchdog-intent.json')
    result = pilot.cancel_after_failure(prepared.settings, client, prepared.folder, intent,
        'skew regression', clock=prepared.clock, sleep=prepared.clock.sleep)
    assert result['status'] == 'cancelled' and client.cancels == 1
    receipt = base.load(base.EVIDENCE/'fixture/failure-bound.json')
    assert receipt['clock_skew_detected'] is True
    assert receipt['cancel_at'] == created + 195*60


def test_transient_permission_error_reloads_journal_without_reposting(prepared, monkeypatch):
    client = Client(prepared, complete_after=1)
    original_load = base.load
    calls = []
    def load(path):
        if path.name == 'job.json':
            calls.append(1)
            if len(calls) == 1:
                raise PermissionError('replace race')
        return original_load(path)
    monkeypatch.setattr(base, 'load', load)
    result = pilot.watch(prepared.settings, client, prepared.folder, clock=prepared.clock,
                         sleep=prepared.clock.sleep, disabled=lambda: False)
    assert result['status'] == 'succeeded' and client.cancels == 0
    assert len(calls) >= 2


def old_guard(prepared):
    folder = prepared.folder
    base.save(folder/'watchdog-start.json', {'generation': 'pilot-fixture', 'job_id': 'J-old'})
    base.save(folder/'pilot-watch-started.json', {'generation': 'pilot-fixture', 'pid': 12345, 'at': 950})
    base.save(folder/'watchdog-ready.json', {'generation': 'pilot-fixture', 'pid': 12345,
              'state': 'watching', 'heartbeat': 1000, 'deadline': 12700, 'job_id': 'ftjob-fixture'})
    (folder/'pilot-watch.lock').write_text('', encoding='utf-8')
    return {'job_id': 'J-old', 'task': 'T11', 'status': 'lost', 'process_alive': False,
            'command': 'python -m labs.lab02.run_pilot watch --key fixture'}


@pytest.mark.parametrize('uncertain', [False, True])
def test_recovery_archives_dead_owner_and_preserves_exact_submission_and_bounds(prepared, monkeypatch, uncertain):
    monkeypatch.setattr(base, 'require_enabled', lambda: None)
    status = old_guard(prepared)
    folder = prepared.folder
    if uncertain:
        accepted = base.load(folder/'job.json')
        base.save(folder/'reconciled-job.json', accepted)
        pending = deepcopy(accepted)
        pending.update(status='pending')
        pending.pop('response')
        base.save(folder/'job.json', pending)
    journal_bytes = (folder/'job.json').read_bytes()
    original_intent = base.load(folder/'watchdog-intent.json')
    client = Client(prepared)
    def starter(target, intent):
        assert target == folder and not (folder/'pilot-watch.lock').exists()
        assert not (folder/'pilot-watch-started.json').exists()
        generation = intent['recovery_generation']
        receipt = pilot.bound(client.job, intent, now=prepared.clock())
        receipt['generation'] = generation
        base.save(base.EVIDENCE/'fixture/active-bound.json', receipt)
        base.save(folder/'watchdog-start.json', {'generation': generation, 'job_id': 'J-new'})
        base.save(folder/'watchdog-ready.json', {'generation': generation, 'state': 'watching',
            'heartbeat': prepared.clock(), 'deadline': receipt['cancel_at'], 'job_id': client.job['id']})
        return 'J-new'
    monkeypatch.setattr(base, 'ensure_ready', lambda target, generation: base.load(target/'watchdog-ready.json'))
    result = pilot.recover(prepared.settings, client, folder, lookup=lambda job_id: status,
        pid_alive=lambda pid: False, starter=starter, clock=prepared.clock,
        monotonic=prepared.clock, sleep=prepared.clock.sleep)
    assert result['status'] == 'watching' and result['training_submitted'] is False
    assert result['watchdog_job_id'] == 'J-new' and client.cancels == 0
    assert (folder/'job.json').read_bytes() == journal_bytes
    updated = base.load(folder/'watchdog-intent.json')
    assert {key: updated[key] for key in original_intent} == original_intent
    archive = folder/'guard-recovery'/result['generation']
    assert (archive/'pilot-watch.lock').exists() and (archive/'pilot-watch-started.json').exists()
    assert result['cancel_at'] == client.job['created_at'] + 195*60


@pytest.mark.parametrize('fault', ['live_bus', 'live_pid', 'wrong_command', 'wrong_task', 'wrong_generation'])
def test_recovery_refuses_live_or_mismatched_owner_without_removing_lock(prepared, monkeypatch, fault):
    monkeypatch.setattr(base, 'require_enabled', lambda: None)
    status = old_guard(prepared)
    if fault == 'live_bus':
        status.update(status='running', process_alive=True)
    elif fault == 'wrong_command':
        status['command'] = 'python -m labs.lab02.run_pilot watch --key other'
    elif fault == 'wrong_task':
        status['task'] = 'T-other'
    elif fault == 'wrong_generation':
        base.save(prepared.folder/'watchdog-start.json', {'generation': 'foreign', 'job_id': 'J-old'})
    client = Client(prepared)
    with pytest.raises((RuntimeError, ValueError)):
        pilot.recover(prepared.settings, client, prepared.folder, lookup=lambda job_id: status,
            pid_alive=lambda pid: fault == 'live_pid', starter=lambda *a: pytest.fail('Must not start'),
            clock=prepared.clock, monotonic=prepared.clock, sleep=prepared.clock.sleep)
    assert (prepared.folder/'pilot-watch.lock').exists()
    assert client.retrieves == client.cancels == 0


def test_recovery_start_failure_cancels_existing_job_without_creating(prepared, monkeypatch):
    monkeypatch.setattr(base, 'require_enabled', lambda: None)
    status = old_guard(prepared)
    client = Client(prepared)
    def no_start(*args):
        raise RuntimeError('BuildCoordinator unavailable')
    with pytest.raises(RuntimeError, match='unavailable'):
        pilot.recover(prepared.settings, client, prepared.folder, lookup=lambda job_id: status,
            pid_alive=lambda pid: False, starter=no_start, clock=prepared.clock,
            monotonic=prepared.clock, sleep=prepared.clock.sleep)
    assert client.cancels == 1


@pytest.mark.parametrize('fault', ['budget', 'spend_marker', 'retrieve_timeout', 'archive_permission'])
def test_all_failures_after_old_owner_death_cancel_exact_recorded_job(prepared, monkeypatch, fault):
    monkeypatch.setattr(base, 'require_enabled', lambda: None)
    status = old_guard(prepared)
    client = Client(prepared)
    journal_bytes = (prepared.folder/'job.json').read_bytes()
    if fault == 'budget':
        path = prepared.folder/'pilot-budget.json'
        value = base.load(path); value['estimate_usd'] = 300; base.save(path, value)
    elif fault == 'spend_marker':
        base.SPEND.write_text('original-spend\n', encoding='utf-8')
    elif fault == 'retrieve_timeout':
        retrieve = client.retrieve
        def timeout_once(job_id):
            if client.retrieves == 0:
                client.retrieves += 1
                raise TimeoutError('one failed recovery GET')
            return retrieve(job_id)
        client.fine_tuning.jobs.retrieve = timeout_once
    elif fault == 'archive_permission':
        replace = Path.replace
        def denied(path, target):
            if path.name == 'pilot-watch.lock':
                raise PermissionError('archive locked')
            return replace(path, target)
        monkeypatch.setattr(Path, 'replace', denied)
    with pytest.raises((ValueError, TimeoutError, PermissionError)):
        pilot.recover(prepared.settings, client, prepared.folder, lookup=lambda job_id: status,
            pid_alive=lambda pid: False, starter=lambda *args: pytest.fail('Should fail before start'),
            clock=prepared.clock, monotonic=prepared.clock, sleep=prepared.clock.sleep)
    assert client.cancels == 1
    assert (prepared.folder/'job.json').read_bytes() == journal_bytes
    assert base.load(base.EVIDENCE/'fixture/result.json')['response']['status'] == 'cancelled'


def test_remote_identity_mismatch_during_recovery_is_never_mutated(prepared, monkeypatch):
    monkeypatch.setattr(base, 'require_enabled', lambda: None)
    status = old_guard(prepared)
    client = Client(prepared)
    client.job['training_file'] = 'file-foreign'
    with pytest.raises(ValueError, match='training_file'):
        pilot.recover(prepared.settings, client, prepared.folder, lookup=lambda job_id: status,
            pid_alive=lambda pid: False, starter=lambda *args: pytest.fail('Foreign job cannot be adopted'),
            clock=prepared.clock, monotonic=prepared.clock, sleep=prepared.clock.sleep)
    assert client.cancels == 0
    assert (prepared.folder/'pilot-watch.lock').exists()


def test_saved_reconciled_candidate_is_used_for_failure_cancel_without_another_list(prepared, monkeypatch):
    folder = prepared.folder
    accepted = base.load(folder/'job.json')
    base.save(folder/'reconciled-job.json', accepted)
    pending = deepcopy(accepted)
    pending.update(status='pending')
    pending.pop('response')
    base.save(folder/'job.json', pending)
    journal_bytes = (folder/'job.json').read_bytes()
    monkeypatch.setattr(base, 'reconciled_job', lambda *args: pytest.fail('Already reconciled; no new list'))
    client = Client(prepared)
    result = pilot.cancel_after_failure(prepared.settings, client, folder,
        base.load(folder/'watchdog-intent.json'), 'reconciled guard death', clock=prepared.clock,
        sleep=prepared.clock.sleep)
    assert result['status'] == 'cancelled' and client.cancels == 1
    assert (folder/'job.json').read_bytes() == journal_bytes
    assert pilot.check_guard(folder, settings=prepared.settings, now=prepared.clock())['status'] == 'terminal'


def test_reconciled_state_with_changed_pending_contract_is_rejected(prepared, monkeypatch):
    monkeypatch.setattr(base, 'require_enabled', lambda: None)
    status = old_guard(prepared)
    accepted = base.load(prepared.folder/'job.json')
    base.save(prepared.folder/'reconciled-job.json', accepted)
    pending = deepcopy(accepted)
    pending.update(status='pending')
    pending.pop('response')
    pending['contract']['training_file'] = 'file-foreign'
    base.save(prepared.folder/'job.json', pending)
    client = Client(prepared)
    with pytest.raises(ValueError):
        pilot.recover(prepared.settings, client, prepared.folder, lookup=lambda job_id: status,
            pid_alive=lambda pid: False, clock=prepared.clock, monotonic=prepared.clock, sleep=prepared.clock.sleep)
    assert client.retrieves == client.cancels == 0


def healthy_guard(prepared):
    status = old_guard(prepared)
    status.update(status='running', process_alive=True)
    intent = base.load(prepared.folder/'watchdog-intent.json')
    receipt = pilot.bound(prepared.job, intent, now=prepared.clock())
    receipt['generation'] = 'pilot-fixture'
    base.save(base.EVIDENCE/'fixture/active-bound.json', receipt)
    ready = base.load(prepared.folder/'watchdog-ready.json')
    ready.update(heartbeat=prepared.clock(), deadline=receipt['cancel_at'])
    base.save(prepared.folder/'watchdog-ready.json', ready)
    return status


def test_independent_health_check_needs_fresh_pid_bus_and_exact_bound(prepared):
    status = healthy_guard(prepared)
    result = pilot.check_guard(prepared.folder, settings=prepared.settings, now=prepared.clock(), lookup=lambda job_id: status,
                               pid_alive=lambda pid: True)
    assert result['healthy'] and result['mutations'] == 0


@pytest.mark.parametrize('fault', ['stale', 'dead_pid', 'lost_bus', 'wrong_bound', 'wrong_generation'])
def test_independent_health_check_flags_each_liveness_failure(prepared, fault):
    status = healthy_guard(prepared)
    if fault == 'stale':
        prepared.clock.value += 61
    elif fault == 'lost_bus':
        status.update(status='lost', process_alive=False)
    elif fault == 'wrong_bound':
        path = base.EVIDENCE/'fixture/active-bound.json'
        value = base.load(path); value['job_id'] = 'ftjob-foreign'; base.save(path, value)
    elif fault == 'wrong_generation':
        path = prepared.folder/'watchdog-ready.json'
        value = base.load(path); value['generation'] = 'foreign'; base.save(path, value)
    with pytest.raises(RuntimeError):
        pilot.check_guard(prepared.folder, settings=prepared.settings, now=prepared.clock(), lookup=lambda job_id: status,
                          pid_alive=lambda pid: fault != 'dead_pid')


def test_terminal_receipt_is_healthy_without_live_guard_only_for_exact_job(prepared):
    result = deepcopy(prepared.job)
    result['status'] = 'cancelled'
    base.save(base.EVIDENCE/'fixture/result.json', {'response': result})
    assert pilot.check_guard(prepared.folder, settings=prepared.settings, now=prepared.clock())['status'] == 'terminal'
    result['id'] = 'ftjob-foreign'
    base.save(base.EVIDENCE/'fixture/result.json', {'response': result})
    with pytest.raises((FileNotFoundError, RuntimeError)):
        pilot.check_guard(prepared.folder, settings=prepared.settings, now=prepared.clock())


def test_terminal_receipt_must_match_creation_and_input_identity(prepared):
    result = deepcopy(prepared.job)
    result.update(status='cancelled', created_at=999)
    base.save(base.EVIDENCE/'fixture/result.json', {'response': result})
    with pytest.raises(ValueError, match='created_at'):
        pilot.check_guard(prepared.folder, settings=prepared.settings, now=prepared.clock())


def test_repeated_poll_writes_only_changes_and_compact_observations(prepared):
    client = Client(prepared, complete_after=4)
    result = pilot.watch(prepared.settings, client, prepared.folder, clock=prepared.clock,
        sleep=prepared.clock.sleep, disabled=lambda: False)
    evidence = base.EVIDENCE/'fixture'
    assert result['status'] == 'succeeded'
    assert len(list(evidence.glob('status-change-*.json'))) == 2
    rows = [json.loads(line) for line in (evidence/'polls.jsonl').read_text().splitlines()]
    assert len(rows) == 4 and [row['changed'] for row in rows] == [True, False, False, True]
    assert all('grader' not in json.dumps(row) for row in rows)
    assert len(list(evidence.glob('events-change-*.json'))) == 1
    assert (evidence/'events-latest.json').exists()
