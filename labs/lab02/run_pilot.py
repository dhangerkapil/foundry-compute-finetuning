"""Q28 label-coverage RFT pilot with explicit guard recovery and health checks.

Only launch creates a job. A recorded or uncertain journal is never replayed.
The guard owns status, telemetry and a single cancellation attempt. Budget and
source verification happen before upload; fresh readiness precedes create.
BuildCoordinator registration proves current liveness only. Before any future paid
launch, separately verify the guard survives its owner session ending.
"""
from __future__ import annotations

import argparse
from datetime import UTC, datetime
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid
import json
import re
import shlex

import psutil

from fsi_ft import jobs
from fsi_ft.cleanup import record_resource
from fsi_ft.data import hash_file
from labs.lab02 import run_preview as base
from labs.lab02 import extend_preview as guard


def check_budget(path):
    value = base.load(path)
    expected = {'owner_task':'T11','estimate_usd':280,'hourly_training_usd':80,
                'cancel_after_minutes':195,'cancellation_buffer_minutes':15,
                'decision':'Q28','training_rows':364,'validation_rows':100}
    if any(value.get(k) != v for k,v in expected.items()):
        raise ValueError('Pilot needs exact Q28 USD280/195+15minute reservation and364/100rows')
    total = value.get('project_total_after_usd')
    if not guard.number(total) or not 280 <= total <= 1500:
        raise ValueError('Pilot exceeds the current project gate')
    marker = value.get('spend_entry')
    if not isinstance(marker,str) or not marker or marker not in base.SPEND.read_text(encoding='utf-8'):
        raise ValueError('Pilot reservation is missing from the ledger')
    return value


def bound(job, intent, *, now=None):
    """Use the service creation time even when the local clock disagrees.

    Ownership comes from the immutable request and response identity, not a
    clock-skew tolerance. Clock skew must never prevent an owned job's stop.
    """
    created = job.get('created_at')
    now = time.time() if now is None else now
    if not guard.number(created) or not re.fullmatch(r'ftjob-[A-Za-z0-9_-]+', job.get('id', '')):
        raise ValueError('Recorded job needs a service creation time and exact ID')
    return {'job_id':job['id'],'created_at':created,
            'cancel_at':created+guard.TRIGGER_SECONDS,
            'absolute_deadline':created+guard.ABSOLUTE_SECONDS,
            'cancellation_buffer_seconds':900,
            'clock_skew_detected':created < intent['started'] - 60 or created > now + 30,
            'created_minus_intent_seconds':created-intent['started'],
            'created_minus_observed_seconds':created-now}


def load_journal(path, *, sleep=time.sleep):
    """Windows can briefly deny reads while the submission journal is replaced."""
    for attempt in range(3):
        try:
            return base.load(path)
        except PermissionError:
            if attempt == 2:
                raise
            sleep(.05)


def recorded_state(settings, folder, *, journal=None, sleep=time.sleep):
    """Load exact accepted ownership without rewriting an ambiguous POST journal."""
    journal = load_journal(folder/'job.json', sleep=sleep) if journal is None else journal
    if journal.get('status') == 'recorded':
        state = journal
    elif journal.get('status') == 'pending' and (folder/'reconciled-job.json').exists():
        verify_pending_contract(settings, folder, journal)
        state = load_journal(folder/'reconciled-job.json', sleep=sleep)
        if state.get('status') != 'recorded' or state.get('contract') != journal.get('contract'):
            raise ValueError('Reconciled job does not match the original pending contract')
    else:
        return None
    guard.inspect_origin(settings, folder, 'project', state_override=state)
    return state


def cancel_after_failure(settings, client, folder, intent, reason, *, state=None,
                         candidate=None, clock=time.time, sleep=time.sleep):
    """Recover exact ownership after a failed reconciliation, then stop once.

    The create may have completed while the guard was reading a pending journal.
    Reload it before giving up. A candidate already obtained from the service is
    preserved before any subsequent validation can fail. Never guess among jobs.
    """
    evidence = base.EVIDENCE / folder.name
    if state is None:
        try:
            journal = load_journal(folder / 'job.json', sleep=sleep)
        except FileNotFoundError:
            return None
        if journal.get('status') in {'rejected', 'not_sent'}:
            return None
        state = recorded_state(settings, folder, journal=journal, sleep=sleep)
        if state is None and candidate is not None:
            if candidate.get('contract') != journal.get('contract'):
                raise ValueError('Recovered candidate differs from pending request')
            state = candidate
        if state is None:
            verify_pending_contract(settings, folder, journal)
            identifier = base.reconciled_job(client.with_options(timeout=10, max_retries=0), journal, intent)
            if not identifier:
                return None
            response = jobs.get_job(settings, identifier, client=client.with_options(timeout=10, max_retries=0))
            state = {'status': 'recorded', 'contract': journal['contract'], 'response': response}
    guard.inspect_origin(settings, folder, 'project', state_override=state)
    receipt = bound(state['response'], intent, now=clock())
    base.save(evidence / 'failure-bound.json', receipt, settings)
    result = guard.cancel_bounded(settings, client, state, receipt, evidence, reason, clock=clock, sleep=sleep)
    guard.capture_telemetry(settings, client, receipt['job_id'], evidence, 99999, clock, terminal=True, compact=True)
    base.save(evidence / 'result.json', {'at': clock(), 'response': result,
              'generation': intent.get('recovery_generation', intent['generation']),
              'watcher_failed': True, 'adapter_verified': False}, settings)
    return result


def record_status(settings, evidence, job, verification, generation, iteration, now):
    """Full receipts on changes; compact observations for unchanged ten-second polls."""
    fields = ('id', 'status', 'error', 'fine_tuned_model', 'estimated_finish')
    snapshot = {field: job.get(field) for field in fields}
    previous = evidence / 'training-status.json'
    old = base.load(previous) if previous.exists() else {}
    changed = not previous.exists() or snapshot != {field: old.get(field) for field in fields}
    base.save(previous, job, settings)
    if changed:
        base.save(evidence / f'status-change-{generation}-{iteration:05d}.json',
                  {'at': now, 'response': job, 'verification': verification, 'generation': generation}, settings)
    # Store only safe fixed fields and a digest here, without grader source or service URLs.
    row = {'at': now, 'generation': generation, 'iteration': iteration, 'job_id': job['id'],
           'status': job.get('status'), 'estimated_finish': job.get('estimated_finish'),
           'changed': changed, 'response_sha256': base.digest(job)}
    with (evidence / 'polls.jsonl').open('a', encoding='utf-8', newline='\n') as stream:
        stream.write(json.dumps(row, allow_nan=False) + '\n')


def confirm_bound_guard(folder, intent, job, *, timeout=30, clock=time.time,
                        monotonic=time.monotonic, sleep=time.sleep):
    """A pre-create readiness check cannot prove post-create ownership."""
    generation = intent.get('recovery_generation', intent['generation'])
    until = monotonic() + timeout
    while True:
        try:
            ready = base.ensure_ready(folder, generation)
            receipt = load_journal(base.EVIDENCE / folder.name / 'active-bound.json', sleep=sleep)
            expected = bound(job, intent, now=clock())
            if (receipt.get('generation') != generation
                    or any(receipt.get(field) != expected[field] for field in
                           ('job_id', 'created_at', 'cancel_at', 'absolute_deadline'))
                    or ready.get('job_id') != job['id']
                    or ready.get('deadline') != expected['cancel_at']):
                raise RuntimeError('Guard has not acknowledged this exact accepted job and bound')
            if monotonic() > until:
                raise TimeoutError('Guard acknowledgment arrived after the launcher deadline')
            return ready
        except (OSError, RuntimeError, json.JSONDecodeError) as exc:
            if monotonic() >= until:
                raise TimeoutError('Accepted job lacks a fresh guard and exact active bound') from exc
            sleep(min(2, max(0, until-monotonic())))


def guard_status_matches(status, folder, job_id):
    tokens = [token.strip('\"\'') for token in shlex.split(status.get('command', ''), posix=False)]
    module = ['-m', 'labs.lab02.run_pilot', 'watch']
    if (status.get('job_id') != job_id or status.get('task') != 'T11'
            or not any(tokens[i:i+3] == module for i in range(max(0, len(tokens)-2)))
            or tokens.count('--key') != 1 or tokens.index('--key')+1 >= len(tokens)
            or tokens[tokens.index('--key')+1] != folder.name):
        raise ValueError('Recorded BuildCoordinator job is not this pilot guard')


def start_recovered_guard(folder, intent):
    generation = intent['recovery_generation']
    command = [base.agentbus_command(), 'job', 'start', '--task', 'T11', '--name',
               'lab02-pilot-recovered-cap-watchdog', '--cwd', str(base.ROOT),
               '--timeout-minutes', '240', '--', sys.executable, '-m',
               'labs.lab02.run_pilot', 'watch', '--key', folder.name]
    response = subprocess.run(command, cwd=base.ROOT, capture_output=True, text=True, timeout=60, check=True)
    durable = json.loads(response.stdout)
    base.save(folder/'watchdog-start.json', {'generation': generation, 'job_id': durable['job_id']})
    return durable['job_id']


def recover(settings, client, folder, *, lookup=None, pid_alive=psutil.pid_exists,
            starter=None, clock=time.time, sleep=time.sleep, monotonic=time.monotonic):
    """Adopt one recorded job after proving its old owner is dead; never create.

    Both the BuildCoordinator wrapper and the recorded worker PID must be gone. PID
    reuse conservatively refuses adoption. Deadlines remain creation-based.
    Failure after adopting the job invokes the same durable cancellation path.
    """
    base.require_enabled()
    lookup = lookup or base.watchdog_status
    starter = starter or start_recovered_guard
    with base.lock(folder/'pilot-recovery.lock', timeout=.1):
        intent = base.load(folder/'watchdog-intent.json')
        state = recorded_state(settings, folder, sleep=sleep)
        if state is None:
            raise RuntimeError('No exact accepted job is recorded; reconcile the pending submission first')
        if state['response'].get('status') in base.TERMINAL:
            raise RuntimeError('Recorded job is terminal; no guard recovery is needed')
        previous = base.load(folder/'watchdog-start.json')
        marker = base.load(folder/'pilot-watch-started.json')
        old_generation = intent.get('recovery_generation', intent['generation'])
        if previous.get('generation') != old_generation or marker.get('generation') != old_generation:
            raise ValueError('Old guard generation differs from the recorded start')
        status = lookup(previous['job_id'])
        guard_status_matches(status, folder, previous['job_id'])
        stopped = {'lost', 'stopped', 'done', 'failed', 'cancelled', 'canceled', 'timed_out'}
        if status.get('status') not in stopped or status.get('process_alive') is not False:
            raise RuntimeError('Old BuildCoordinator guard is live or its death is unproven')
        pids = [marker.get('pid')]
        ready_path = folder/'watchdog-ready.json'
        if ready_path.exists():
            ready = base.load(ready_path)
            if ready.get('generation') != old_generation:
                raise ValueError('Old readiness generation differs from the recorded start')
            if ready.get('pid') is not None:
                pids.append(ready['pid'])
        for pid in pids:
            if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
                raise ValueError('Old worker PID is missing; death cannot be proved')
            if pid_alive(pid):
                raise RuntimeError('Old worker PID is still alive; do not remove its lock')
        # At this point exact local ownership and the old owner's death are
        # established. Every subsequent failure must attempt to stop that job.
        stopping = False
        try:
            verify_local(settings, folder)
            original_hash = hash_file(folder/'job.json')
            observed = jobs.get_job(settings, state['response']['id'], client=client.with_options(timeout=10, max_retries=0))
            guard.verify_remote(observed, state)
            if observed.get('status') in base.TERMINAL:
                base.mark_terminal(observed)
                base.save(base.EVIDENCE/folder.name/'recovery-terminal.json', {'at': clock(), 'response': observed}, settings)
                return {'status': 'terminal', 'job_id': observed['id'], 'mutations': 0}
            receipt = bound(observed, intent, now=clock())
            if clock() >= receipt['cancel_at']:
                stopping = True
                result = guard.cancel_bounded(settings, client, state, receipt, base.EVIDENCE/folder.name,
                                              'recovery found expired pilot window', clock=clock, sleep=sleep)
                base.save(base.EVIDENCE/folder.name/'result.json', {'at': clock(), 'response': result,
                          'adapter_verified': False}, settings)
                return {'status': result['status'], 'job_id': result['id'], 'recovered': False}
            generation = uuid.uuid4().hex
            archive = folder/'guard-recovery'/generation
            archive.mkdir(parents=True, exist_ok=False)
            # Retain byte-identical ownership and the original deadline for audit.
            base.save(archive/'watchdog-intent.json', intent)
            for name in ('pilot-watch.lock', 'pilot-watch-started.json', 'watchdog-ready.json', 'watchdog-start.json'):
                source = folder/name
                if source.exists():
                    source.replace(archive/name)
            intent['recovery_generation'] = generation
            base.save(folder/'watchdog-intent.json', intent)
            recovery = {'at': clock(), 'generation': generation, 'previous_generation': old_generation,
                        'previous_job_id': previous['job_id'], 'previous_job_status': status['status'],
                        'previous_pids_absent': sorted(set(pids)), 'job_id': observed['id'],
                        'journal_sha256': original_hash, 'cancel_at': receipt['cancel_at'],
                        'absolute_deadline': receipt['absolute_deadline'], 'training_submitted': False}
            base.save(archive/'recovery.json', recovery)
            base.save(base.EVIDENCE/folder.name/f'guard-recovery-{generation}.json', recovery, settings)
            guard_job_id = starter(folder, intent)
            confirm_bound_guard(folder, intent, observed, clock=clock, monotonic=monotonic, sleep=sleep)
            if hash_file(folder/'job.json') != original_hash:
                raise ValueError('Recorded submission changed during guard recovery')
            return {'status': 'watching', 'job_id': observed['id'], 'watchdog_job_id': guard_job_id,
                    'generation': generation, 'cancel_at': receipt['cancel_at'], 'training_submitted': False}
        except BaseException:
            if not stopping:
                try:
                    cancel_after_failure(settings, client, folder, intent, 'guard recovery failed after old owner death',
                                         state=state, clock=clock, sleep=sleep)
                except Exception as recovery_error:
                    base.save(base.EVIDENCE/folder.name/'recovery-cancellation-error.json',
                        {'at': clock(), 'error': base.error_receipt(recovery_error)}, settings)
            raise


def check_guard(folder, *, settings=None, now=None, lookup=None, pid_alive=psutil.pid_exists):
    """Independent read-only health check for an BuildCoordinator recurring monitor."""
    now = time.time() if now is None else now
    lookup = lookup or base.watchdog_status
    if settings is None:
        from fsi_ft.config import Settings
        settings = Settings.load(base.ROOT/'.env')
    journal = load_journal(folder/'job.json')
    journal = recorded_state(settings, folder, journal=journal) or journal
    identifier = journal.get('response', {}).get('id')
    evidence = base.EVIDENCE/folder.name
    for path in (evidence/'result.json', evidence/'recovery-terminal.json', evidence/'cancel.json'):
        if not path.exists():
            continue
        value = base.load(path)
        responses = ([value.get('response', {})] if path.name != 'cancel.json' else
                     [row.get('response', {}) for row in value.get('attempts', []) if value.get('confirmed')])
        for response in responses:
            if identifier and response.get('id') == identifier and response.get('status') in base.TERMINAL:
                guard.verify_remote(response, journal)
                return {'status': 'terminal', 'job_id': identifier, 'healthy': True, 'mutations': 0}
    intent = base.load(folder/'watchdog-intent.json')
    generation = intent.get('recovery_generation', intent['generation'])
    start = base.load(folder/'watchdog-start.json')
    ready = base.load(folder/'watchdog-ready.json')
    if (start.get('generation') != generation or ready.get('generation') != generation
            or ready.get('state') != 'watching' or not 0 <= now-ready.get('heartbeat', 0) <= 60):
        raise RuntimeError('Guard heartbeat is stale, stopped or from another generation')
    pid = ready.get('pid')
    if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0 or not pid_alive(pid):
        raise RuntimeError('Guard worker PID is absent or unknown')
    status = lookup(start['job_id'])
    guard_status_matches(status, folder, start['job_id'])
    if status.get('status') != 'running' or status.get('process_alive') is not True:
        raise RuntimeError('BuildCoordinator guard is not running')
    if identifier:
        receipt = base.load(evidence/'active-bound.json')
        expected = bound(journal['response'], intent, now=now)
        if (receipt.get('generation') != generation or ready.get('job_id') != identifier
                or any(receipt.get(field) != expected[field] for field in
                       ('job_id', 'created_at', 'cancel_at', 'absolute_deadline'))):
            raise RuntimeError('Guard has not bound the recorded accepted job')
        if now >= receipt['absolute_deadline']:
            raise RuntimeError('Pilot absolute deadline has passed without terminal confirmation')
    return {'status': 'watching', 'job_id': identifier, 'healthy': True,
            'heartbeat_age_seconds': now-ready['heartbeat'], 'generation': generation, 'mutations': 0}


def verify_local(settings, folder):
    intent = base.load(folder/'watchdog-intent.json')
    context = base.verify_origin(settings,folder,'project')
    budget = Path(intent['budget_path'])
    if hash_file(budget) != context['budget_sha256'] or hash_file(folder/'context.json') != intent['context_sha256']:
        raise ValueError('Pilot immutable budget/context changed')
    check_budget(budget)
    if intent['key'] != folder.name or intent['route'] != 'project':
        raise ValueError('Pilot key/route differs from intent')
    return intent,context


def verify_pending_contract(settings,folder,journal):
    contract=journal.get('contract',{})
    # Validate every immutable journal/upload binding before any reconciliation
    # query. A placeholder ID is local only and is never sent to the service.
    prospective={'status':'recorded','contract':contract,'response':{
        'id':'ftjob-local-contract-validation','model':contract.get('model'),
        'created_at':0,'training_file':contract.get('training_file'),
        'validation_file':contract.get('validation_file')}}
    guard.inspect_origin(settings,folder,'project',state_override=prospective)


def watch(settings, client, folder, *, clock=time.time, sleep=time.sleep, disabled=None):
    intent = base.load(folder/'watchdog-intent.json')
    evidence=base.EVIDENCE/folder.name
    generation=intent.get('recovery_generation',intent['generation'])
    disabled=disabled or base.DisableCheck()
    ready=folder/'watchdog-ready.json'
    failures=0
    iteration=0
    last_telemetry=-1e20
    state=None
    candidate=None
    receipt=None
    events={}
    stopping=False
    with base.lock(folder/'pilot-watch.lock',timeout=.1):
        if (folder/'pilot-watch-started.json').exists():
            raise RuntimeError('Guard generation already ran; reconcile instead of replaying')
        base.save(folder/'pilot-watch-started.json',{'generation':generation,'pid':os.getpid(),'at':clock()})
        try:
            _,context = verify_local(settings,folder)
            while True:
                iteration+=1
                verify_local(settings,folder)
                deadline=receipt['cancel_at'] if receipt else intent['deadline']
                is_disabled=disabled()
                base.save(ready,{'generation':generation,'state':'watching','heartbeat':clock(),
                                 'deadline':deadline,'pid':os.getpid(),
                                 'job_id':receipt['job_id'] if receipt else None})
                if state is None:
                    path=folder/'job.json'
                    if not path.exists():
                        if is_disabled or clock()-intent['started'] >= 600:
                            return {'status':'no_submission','mutations':0}
                        sleep(2)
                        continue
                    journal=load_journal(path,sleep=sleep)
                    if journal.get('status') in {'rejected','not_sent'}:
                        return {'status':'submission_rejected','mutations':0}
                    recorded=recorded_state(settings,folder,journal=journal,sleep=sleep)
                    if recorded is None:
                        # Resolve an uncertain POST only by exact unique input/model/grader/time.
                        verify_pending_contract(settings,folder,journal)
                        try:
                            recovered=base.reconciled_job(client.with_options(timeout=10,max_retries=0),journal,intent)
                            job=(jobs.get_job(settings,recovered,client=client.with_options(timeout=10,max_retries=0))
                                 if recovered else None)
                        except Exception as exc:
                            base.save(evidence/f'reconciliation-{iteration:05d}-error.json',
                                {'at':clock(),'error':base.error_receipt(exc),'ownership':'unknown'},settings)
                            if clock() >= intent['deadline']+900 or not guard.transient_read_failure(exc):
                                raise
                            sleep(5)
                            continue
                        if not recovered:
                            if clock() >= intent['deadline']:
                                raise RuntimeError('Uncertain create has no exact match; immediate reconciliation required')
                            sleep(5)
                            continue
                        candidate={'status':'recorded','contract':journal['contract'],'response':job}
                        guard.inspect_origin(settings,folder,'project',state_override=candidate)
                        guard.verify_remote(job,candidate)
                        # Preserve the ambiguous journal; recovered state is separate.
                        base.save(folder/'reconciled-job.json',candidate)
                        state=candidate
                    else:
                        # Retain the accepted response even if later local checks fail.
                        candidate=recorded
                        state=recorded
                    receipt=bound(state['response'],intent,now=clock())
                    receipt.update(generation=generation,budget_sha256=context['budget_sha256'],
                                   context_sha256=intent['context_sha256'],estimate_usd=280)
                    # An accepted but lost create response bypasses on_created.
                    with base.lock(base.LOCAL/'registry.lock'):
                        record_resource(receipt['job_id'],'job',owner_task='T11',registry=base.REGISTRY,
                            delete_by=datetime.fromtimestamp(receipt['absolute_deadline'],UTC).isoformat())
                    base.save(evidence/'active-bound.json',receipt,settings)
                    deadline=receipt['cancel_at']
                    # This acknowledgement is what the launcher waits for after POST.
                    base.save(ready,{'generation':generation,'state':'watching','heartbeat':clock(),
                        'deadline':deadline,'pid':os.getpid(),'job_id':receipt['job_id']})
                if clock() >= deadline or is_disabled:
                    stopping=True
                    result=guard.cancel_bounded(settings,client,state,receipt,evidence,
                        'pilot cap or BuildCoordinator disabled',clock=clock,sleep=sleep)
                    break
                try:
                    job=jobs.get_job(settings,receipt['job_id'],
                        client=client.with_options(timeout=min(10,max(1,deadline-clock())),max_retries=0))
                except Exception as exc:
                    failures+=1
                    base.save(evidence/f'status-{iteration:05d}-error.json',{'at':clock(),
                        'consecutive_read_failures':failures,'error':base.error_receipt(exc)},settings)
                    if not guard.transient_read_failure(exc) or failures >= 3:
                        raise
                    sleep(min(5,max(0,deadline-clock())))
                    continue
                failures=0
                verification=guard.verify_remote(job,state)
                record_status(settings,evidence,job,verification,generation,iteration,clock())
                if job.get('status') in base.TERMINAL:
                    base.mark_terminal(job)
                    result=job
                    break
                if clock()-last_telemetry >= 60 and deadline-clock()>30:
                    pages=guard.capture_telemetry(settings,client,receipt['job_id'],evidence,iteration,clock,compact=True)
                    for event in pages.get('events',{}).get('data',[]):
                        events[base.digest(event)]=event
                    forecast=guard.throughput_forecast(list(events.values()),clock(),deadline)
                    base.save(evidence/'throughput-latest.json',forecast,settings)
                    if forecast.get('exceeds_training_window'):
                        stopping=True
                        result=guard.cancel_bounded(settings,client,state,receipt,evidence,
                            'measured pilot step forecast exceeds window',clock=clock,sleep=sleep)
                        break
                    last_telemetry=clock()
                sleep(min(10,max(0,deadline-clock())))
            guard.capture_telemetry(settings,client,receipt['job_id'],evidence,iteration+1,clock,terminal=True,compact=True)
            base.save(evidence/'result.json',{'at':clock(),'response':result,'generation':generation,
                      'adapter_verified':False},settings)
            return result
        except BaseException as exc:
            base.save(evidence/'watcher-error.json',{'at':clock(),'error':base.error_receipt(exc)},settings)
            if not stopping:
                try:
                    cancel_after_failure(settings,client,folder,intent,
                        'pilot watcher interrupted or sustained read failure',state=state,candidate=candidate,
                        clock=clock,sleep=sleep)
                except Exception as recovery_error:
                    base.save(evidence/'failure-cancellation-error.json',{'at':clock(),
                        'error':base.error_receipt(recovery_error),
                        'limitation':'Exact cancellation could not be confirmed; reconcile immediately'},settings)
            raise
        finally:
            base.save(ready,{'generation':generation,'state':'stopped','heartbeat':clock(),'pid':os.getpid()})


def claim_context(folder,context):
    with base.lock(base.LOCAL/'pilot-reservation.lock'):
        for existing in folder.parent.glob('*/context.json'):
            if base.load(existing).get('spend_entry') == context['spend_entry']:
                raise ValueError('Reservation already used by another attempt')
        base.save(folder/'context.json',context)


def launch(settings,client,key,prepared,budget_path):
    from labs.lab02.pilot_prepare import prepare
    base.require_enabled()
    budget=check_budget(budget_path)
    manifest=prepare(prepared)
    if {k:v['rows'] for k,v in manifest['prepared_splits'].items()} != {'train':364,'val':100}:
        raise ValueError('Expected364training/100validation rows')
    folder=base.folder_for(key)
    folder.mkdir(parents=True,exist_ok=True)
    with base.lock(folder/'submission.lock'):
        if (folder/'context.json').exists() or (folder/'job.json').exists():
            raise RuntimeError('Fresh pilot key required; never replay an existing or ambiguous attempt')
        context={'schema_version':1,'model':base.MODEL,'route':'project','suffix':f'fsi-lab02-rft-{key}',
            'endpoint_sha256':base.digest(settings.project_endpoint),
            'prepared_manifest_sha256':hash_file(prepared/'manifest.json'),
            'training_sha256':hash_file(prepared/'train.rft.jsonl'),
            'validation_sha256':hash_file(prepared/'val.rft.jsonl'),
            'grader_sha256':base.digest(base.grader_config()),'hyperparameters':base.HYPERPARAMETERS,
            'budget_sha256':hash_file(budget_path),'spend_entry':budget['spend_entry']}
        claim_context(folder,context)
        base.save(base.EVIDENCE/key/'prepared-manifest.json',manifest,settings)
        if not base.grader_check(settings,client,key,'project')['passed']:
            raise RuntimeError('Exact grader failed admission checks')
        inputs={}
        for split,label in [('train','training'),('val','validation')]:
            base.require_enabled()
            inputs[label]=jobs.upload_file(settings,prepared/f'{split}.rft.jsonl',client=client,
                journal_path=folder/f'{label}.json',on_created=base.register(settings,key,'file'),timeout=180,poll_interval=5)
            if base.load(folder/f'{label}.json')['contract']['sha256'] != context[f'{label}_sha256']:
                raise ValueError('Uploaded bytes differ from the verified preparation')
        started=time.time()
        intent={'generation':uuid.uuid4().hex,'started':started,'route':'project','key':key,
                'deadline':started+guard.TRIGGER_SECONDS,'budget_path':str(budget_path.resolve()),
                'context_sha256':hash_file(folder/'context.json')}
        base.save(folder/'watchdog-intent.json',intent)
        command=[base.agentbus_command(),'job','start','--task','T11','--name','lab02-pilot-cap-watchdog',
                 '--cwd',str(base.ROOT),'--timeout-minutes','240','--',sys.executable,'-m',
                 'labs.lab02.run_pilot','watch','--key',key]
        response=subprocess.run(command,cwd=base.ROOT,capture_output=True,text=True,timeout=60,check=True)
        durable=json.loads(response.stdout)
        base.save(folder/'watchdog-start.json',{'generation':intent['generation'],'job_id':durable['job_id']})
        until=time.monotonic()+120
        while True:
            try:
                ready=base.ensure_ready(folder,intent['generation'])
                break
            except (FileNotFoundError,RuntimeError,json.JSONDecodeError):
                if time.monotonic()>=until:
                    raise TimeoutError('Independent pilot watchdog readiness failed; no job submitted')
                time.sleep(2)
        base.require_enabled()
        base.ensure_ready(folder,intent['generation'])
        base.save(base.EVIDENCE/key/'training-request.json',{'at':base.stamp(),**context,
                  'training_rows':364,'validation_rows':100,'grader':base.grader_config(),
                  'training_file':inputs['training']['id'],'validation_file':inputs['validation']['id'],
                  'training_type':'GlobalStandard','estimate_usd':280,'cancel_after_minutes':195,
                  'cancellation_buffer_minutes':15,'watchdog':ready,'decision':'Q28',
                  'qualification':'Label coverage feasibility pilot, NOT sized from measured throughput'},settings)
        def created(job):
            base.save(base.EVIDENCE/key/'training-submit.json',{'at':base.stamp(),'response':job},settings)
            receipt=bound(job,intent)
            with base.lock(base.LOCAL/'registry.lock'):
                record_resource(job['id'],'job',owner_task='T11',registry=base.REGISTRY,
                    delete_by=datetime.fromtimestamp(receipt['absolute_deadline'],UTC).isoformat())
        try:
            result=jobs.submit_rft(settings,inputs['training']['id'],validation_file=inputs['validation']['id'],
                model=base.MODEL,grader=base.grader_config(),training_type='global',
                hyperparameters=base.HYPERPARAMETERS,suffix=context['suffix'],client=client,
                journal_path=folder/'job.json',on_created=created)
            confirm_bound_guard(folder,intent,result,clock=time.time,monotonic=time.monotonic,sleep=time.sleep)
        except BaseException as exc:
            base.save(base.EVIDENCE/key/'launcher-error.json',{'at':time.time(),'error':base.error_receipt(exc)},settings)
            # This is independent of the watcher, which may have died during POST.
            # Failed/uncertain POSTs are reconciled, never resubmitted.
            try:
                cancel_after_failure(settings,client,folder,intent,'launcher could not confirm guard after create',
                                     clock=time.time,sleep=time.sleep)
            except Exception as recovery_error:
                base.save(base.EVIDENCE/key/'launcher-cancellation-error.json',
                    {'at':time.time(),'error':base.error_receipt(recovery_error)},settings)
            raise
        return {'job_id':result['id'],'status':result['status'],'watchdog_job_id':durable['job_id']}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['launch','watch','recover','check-guard'])
    parser.add_argument('--key',required=True)
    parser.add_argument('--prepared-dir',type=Path)
    parser.add_argument('--budget-receipt',type=Path)
    args=parser.parse_args(argv)
    base.require_enabled()
    if args.action=='check-guard':
        try:
            result=check_guard(base.folder_for(args.key))
        except Exception as exc:
            print(json.dumps({'healthy':False,'mutations':0,'error':base.error_receipt(exc)}))
            return 2
        print(json.dumps(result))
        return 0
    from fsi_ft.config import Settings
    from azure.identity import AzureCliCredential
    settings=Settings.load(base.ROOT/'.env')
    if settings.azure_config_dir:
        os.environ['AZURE_CONFIG_DIR']=settings.azure_config_dir
    credential=AzureCliCredential(tenant_id=settings.tenant_id,process_timeout=30)
    try:
        with base.live_client(settings,credential,'project',timeout=20,max_retries=0) as client:
            if args.action=='launch':
                if not args.prepared_dir or not args.budget_receipt:
                    parser.error('launch requires fresh prepared-dir and budget-receipt')
                result=launch(settings,client,args.key,args.prepared_dir.resolve(),args.budget_receipt.resolve())
            elif args.action=='recover':
                result=recover(settings,client,base.folder_for(args.key))
            else:
                result=watch(settings,client,base.folder_for(args.key))
            print(json.dumps(result))
    finally:
        credential.close()


if __name__=='__main__':
    raise SystemExit(main())
