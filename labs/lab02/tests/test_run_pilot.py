"""Pilot safety tests exercise actual journals with fake cloud responses."""
from copy import deepcopy
import json
import pytest

from labs.lab02 import run_pilot as pilot
from labs.lab02 import run_preview as base
from labs.lab02 import extend_preview as extension
from labs.lab02.tests.test_extend_preview import setup, Client


@pytest.fixture
def prepared(setup,monkeypatch):
    monkeypatch.setattr(base,'REGISTRY',setup.folder.parent/'test-registry.md')
    budget=setup.folder/'pilot-budget.json'
    base.save(budget,{'owner_task':'T11','estimate_usd':280,'hourly_training_usd':80,
        'cancel_after_minutes':195,'cancellation_buffer_minutes':15,'decision':'Q28',
        'training_rows':364,'validation_rows':100,'project_total_after_usd':775.03,'spend_entry':'extension-spend'})
    context=base.load(setup.folder/'context.json')
    context.update(route='project',endpoint_sha256=base.digest(setup.settings.project_endpoint),
                   budget_sha256=extension.hash_file(budget))
    base.save(setup.folder/'context.json',context)
    base.save(setup.folder/'watchdog-intent.json',{'generation':'pilot-fixture','started':950,
        'deadline':950+extension.TRIGGER_SECONDS,'route':'project','key':setup.folder.name,
        'budget_path':str(budget),'context_sha256':extension.hash_file(setup.folder/'context.json')})
    return setup


def test_pilot_observes_success_without_cancel(prepared):
    client=Client(prepared,complete_after=1)
    result=pilot.watch(prepared.settings,client,prepared.folder,clock=prepared.clock,
                       sleep=prepared.clock.sleep,disabled=lambda:False)
    assert result['status']=='succeeded' and client.cancels==0
    bound=base.load(base.EVIDENCE/'fixture/active-bound.json')
    assert bound['cancel_at']==1000+195*60 and bound['absolute_deadline']==1000+210*60
    assert base.load(base.EVIDENCE/'fixture/result.json')['adapter_verified'] is False


def test_single_pilot_read_timeout_recovers(prepared):
    client=Client(prepared,complete_after=2)
    retrieve=client.retrieve
    def timed(job_id):
        if client.retrieves==0:
            client.retrieves+=1
            raise TimeoutError('temporary GET timeout')
        return retrieve(job_id)
    client.fine_tuning.jobs.retrieve=timed
    result=pilot.watch(prepared.settings,client,prepared.folder,clock=prepared.clock,
                       sleep=prepared.clock.sleep,disabled=lambda:False)
    assert result['status']=='succeeded' and client.cancels==0


def test_three_timeouts_cancel_once_and_preserve_terminal(prepared):
    client=Client(prepared)
    retrieve=client.retrieve
    def timed(job_id):
        if client.retrieves<3:
            client.retrieves+=1
            raise TimeoutError('temporary GET timeout')
        return retrieve(job_id)
    client.fine_tuning.jobs.retrieve=timed
    with pytest.raises(TimeoutError):
        pilot.watch(prepared.settings,client,prepared.folder,clock=prepared.clock,
                    sleep=prepared.clock.sleep,disabled=lambda:False)
    assert client.cancels==1 and client.checkpoint_calls==1
    assert base.load(base.EVIDENCE/'fixture/result.json')['response']['status']=='cancelled'


def test_pilot_budget_change_stops_already_recorded_job(prepared):
    budget=prepared.folder/'pilot-budget.json'
    value=base.load(budget);value['estimate_usd']=300;base.save(budget,value)
    client=Client(prepared)
    with pytest.raises(ValueError):
        pilot.watch(prepared.settings,client,prepared.folder,clock=prepared.clock,
                    sleep=prepared.clock.sleep,disabled=lambda:False)
    assert client.cancels==1
    assert base.load(base.EVIDENCE/'fixture/result.json')['response']['status']=='cancelled'


def test_pilot_timeout_cannot_extend_created_time_cap(prepared):
    client=Client(prepared)
    prepared.clock.jump=1000+195*60
    result=pilot.watch(prepared.settings,client,prepared.folder,clock=prepared.clock,
                       sleep=prepared.clock.sleep,disabled=lambda:False)
    assert result['status']=='cancelled' and client.cancels==1
    assert prepared.clock()<=1000+210*60


def test_pilot_remote_identity_mismatch_is_not_mutated(prepared):
    client=Client(prepared)
    client.job['training_file']='file-foreign'
    with pytest.raises(ValueError):
        pilot.watch(prepared.settings,client,prepared.folder,clock=prepared.clock,
                    sleep=prepared.clock.sleep,disabled=lambda:False)
    assert client.cancels==0


def test_uncertain_create_never_reposts(prepared):
    client=Client(prepared,complete_after=1)
    state=base.load(prepared.folder/'job.json')
    state['status']='pending';state.pop('response')
    base.save(prepared.folder/'job.json',state)
    client.fine_tuning.jobs.list=lambda **kw:{'data':[deepcopy(prepared.job)],'has_more':False}
    result=pilot.watch(prepared.settings,client,prepared.folder,clock=prepared.clock,
                       sleep=prepared.clock.sleep,disabled=lambda:False)
    assert result['status']=='succeeded' and client.cancels==0
    assert base.load(prepared.folder/'job.json')['status']=='pending'
    assert base.load(prepared.folder/'reconciled-job.json')['status']=='recorded'
    registered=base.read_registry(base.REGISTRY)
    assert len(registered)==1 and registered[0].name==prepared.job['id']
    assert registered[0].owner_task=='T11'


def test_replayed_guard_generation_refused(prepared):
    client=Client(prepared,complete_after=1)
    pilot.watch(prepared.settings,client,prepared.folder,clock=prepared.clock,
                sleep=prepared.clock.sleep,disabled=lambda:False)
    with pytest.raises(RuntimeError,match='already ran'):
        pilot.watch(prepared.settings,client,prepared.folder,clock=prepared.clock,
                    sleep=prepared.clock.sleep,disabled=lambda:False)
    assert client.cancels==0


def test_pending_foreign_contract_is_refused_before_any_service_read(prepared):
    client=Client(prepared)
    state=base.load(prepared.folder/'job.json')
    state['status']='pending';state.pop('response')
    state['contract']['training_file']='file-foreign'
    base.save(prepared.folder/'job.json',state)
    client.fine_tuning.jobs.list=lambda **kw:pytest.fail('No foreign reconciliation query allowed')
    with pytest.raises(ValueError):
        pilot.watch(prepared.settings,client,prepared.folder,clock=prepared.clock,
                    sleep=prepared.clock.sleep,disabled=lambda:False)
    assert client.retrieves==client.cancels==0


def test_pending_transient_list_failure_keeps_guard_alive(prepared):
    client=Client(prepared,complete_after=1)
    state=base.load(prepared.folder/'job.json')
    state['status']='pending';state.pop('response')
    base.save(prepared.folder/'job.json',state)
    calls=[]
    def list_jobs(**kw):
        calls.append(1)
        if len(calls)==1:
            raise TimeoutError('temporary reconciliation GET failure')
        return {'data':[deepcopy(prepared.job)],'has_more':False}
    client.fine_tuning.jobs.list=list_jobs
    result=pilot.watch(prepared.settings,client,prepared.folder,clock=prepared.clock,
                       sleep=prepared.clock.sleep,disabled=lambda:False)
    assert result['status']=='succeeded' and len(calls)==2 and client.cancels==0


def test_concurrent_keys_cannot_claim_one_spend_reservation(prepared):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    barrier=Barrier(2)
    def attempt(key):
        folder=prepared.folder.parent/key
        folder.mkdir()
        barrier.wait()
        try:
            pilot.claim_context(folder,{'spend_entry':'unique-concurrent-pilot'})
            return 'claimed'
        except ValueError:
            return 'refused'
    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes=list(pool.map(attempt,['pilot-one','pilot-two']))
    assert sorted(outcomes)==['claimed','refused']


def test_pending_recovery_skips_null_and_supervised_method_entries(prepared,monkeypatch):
    """A mixed project job list must not strand an accepted uncertain RFT create."""
    monkeypatch.setattr(base,'REGISTRY',prepared.folder/'recovery-test-resources.md')
    client=Client(prepared,complete_after=1)
    state=base.load(prepared.folder/'job.json')
    state['status']='pending';state.pop('response')
    base.save(prepared.folder/'job.json',state)
    original_journal=(prepared.folder/'job.json').read_bytes()
    no_method=deepcopy(prepared.job)
    no_method.update(id='ftjob-null-method',method=None)
    supervised=deepcopy(prepared.job)
    supervised.update(id='ftjob-supervised',method={'type':'supervised','reinforcement':None})
    listed=[]
    def list_jobs(**kw):
        listed.append(kw)
        return {'data':[no_method,supervised,deepcopy(prepared.job)],'has_more':False}
    client.fine_tuning.jobs.list=list_jobs
    client.fine_tuning.jobs.create=lambda **kw:pytest.fail('Recovery must never create a replacement job')
    result=pilot.watch(prepared.settings,client,prepared.folder,clock=prepared.clock,
                       sleep=prepared.clock.sleep,disabled=lambda:False)
    assert len(listed)==1 and result['id']==prepared.job['id']
    assert result['status']=='succeeded' and client.cancels==0
    assert (prepared.folder/'job.json').read_bytes()==original_journal
    recovered=base.load(prepared.folder/'reconciled-job.json')
    assert recovered['status']=='recorded' and recovered['response']['id']==prepared.job['id']
