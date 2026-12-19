from pathlib import Path
import json
from fsi_ft.config import Settings
from fsi_ft.data import hash_file
from fsi_ft.evaluate import canonical_hash
from labs.lab00.run_cloud import enabled
from labs.round3 import evaluate, train, host

root = Path(__file__).resolve().parents[2]
enabled(root)
settings = Settings.load(root / '.env')
spec, binding = train.preregistration()
result = {'task': 'T83', 'kind': 'actual_validation_contract_check', **binding,
          'heldout_items_opened': False, 'cloud_calls': 0, 'packs': {}}
for pack in evaluate.PACKS:
    records = evaluate.load_validation(pack, spec, root=root)
    admission = train.checked_admission(settings, train.candidate_id(pack, 1))
    assert len(records) == 300
    for record in records:
        name = f"data/schemas/round3/{pack}.{record['subtask']}.schema.json"
        assert record['schema_sha256'] == admission['schema_hashes'][name]
    forecast = host.pacing_preflight(records,
        [{'key':'request','count':100,'renewalPeriod':60},
         {'key':'token','count':100000,'renewalPeriod':60}],
        options=spec['request_options'][pack], samples=2,
        available_seconds=host.LIFETIME-host.READINESS_TIMEOUT-host.CLEANUP_MARGIN)
    assert forecast['fits_remaining_window']
    result['packs'][pack] = {'n':len(records),
        'records_sha256':canonical_hash([r['binding_sha256'] for r in records]),
        'schema_bindings_match_training':True, 'capacity_100_forecast':forecast}
    print(json.dumps({'pack':pack,'n':len(records),'status':'passed'}),flush=True)
result['source_hashes'] = {name:hash_file(root/name) for name in
    ('labs/round3/evaluate.py','labs/round3/score.py','labs/round3/train.py','labs/round3/host.py')}
result['note'] = 'Real validation input and schema preflight only; no tuned answer, live quota or gain claim.'
evaluate.write_candidate(root/'evidence/round3/validation-contract-check.json',result)
