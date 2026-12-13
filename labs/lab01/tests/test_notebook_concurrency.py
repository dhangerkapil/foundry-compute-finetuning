"""Exercise actual notebook dispatch cells without making model or bus calls."""
import json
from pathlib import Path

import pytest

from labs.lab01.evaluate import parser

ROOT = Path(__file__).resolve().parents[3]
NOTEBOOKS = ('labs/lab01/lab01_extraction.ipynb', 'labs/lab02/lab02_coding.ipynb')
BAD_WORKERS = (-1, 0, 33, 1.5, True, '2')


def sources(relative):
    notebook = json.loads((ROOT / relative).read_text(encoding='utf-8'))
    cells = [''.join(cell['source']) for cell in notebook['cells'] if cell['cell_type'] == 'code']
    return next(cell for cell in cells if 'ROOT = next' in cell), next(cell for cell in cells if 'MODELS = {' in cell)


@pytest.mark.parametrize('relative', NOTEBOOKS)
@pytest.mark.parametrize('workers', BAD_WORKERS)
def test_setup_refuses_invalid_worker_setting(relative, workers):
    setup, _ = sources(relative)
    setup = setup.replace('EVAL_CONCURRENCY = 1 ', f'EVAL_CONCURRENCY = {workers!r} ', 1)
    with pytest.raises(ValueError, match='EVAL_CONCURRENCY'):
        exec(setup, {})


@pytest.mark.parametrize('relative', NOTEBOOKS)
def test_worker_changes_preserve_every_other_request_argument(relative, tmp_path):
    setup, models = sources(relative)
    ns = {}
    exec(setup.replace('RUN_LIVE = False', 'RUN_LIVE = True')
         .replace('TEAM = "choose-your-team"', 'TEAM = "dispatch-check"'), ns)
    exec(models, ns)
    assert ns['EVAL_CONCURRENCY'] == 1
    price = tmp_path / 'prices.json'
    price.write_text(json.dumps({'prices': {'fixture': {
        'input_per_million': 0.1, 'output_per_million': 0.2, 'hosting_per_hour': 0}}}), encoding='utf-8')
    calls = []
    ns['run_command'] = calls.append
    ns['RERUN_COMPARATORS'] = True
    for role, settings in ns['MODELS'].items():
        settings.update(deployment='fixture-deployment', model_id='fixture-model', model_version='fixture-version',
                        incarnation='fixture-creation', price_file=str(price), price_key='fixture',
                        deployment_receipt='fixture-lifecycle.json' if role == 'base' else '',
                        base_model_id='gpt-oss-20b', base_model_version='11')
        ns['EVAL_CONCURRENCY'] = 1
        ns['evaluate_role'](role, sweep=True)
        serial = calls[-1]
        parsed = parser().parse_args(serial[2:])
        assert parsed.concurrency == 1 and parsed.sweep is True
        ns['EVAL_CONCURRENCY'] = 32
        ns['evaluate_role'](role, sweep=True)
        parallel = calls[-1]
        assert parser().parse_args(parallel[2:]).concurrency == 32
        assert serial.count('--concurrency') == parallel.count('--concurrency') == 1
        index = serial.index('--concurrency')
        assert serial[:index + 1] == parallel[:index + 1]
        assert serial[index + 2:] == parallel[index + 2:]

    for invalid in BAD_WORKERS:
        ns['EVAL_CONCURRENCY'] = invalid
        before = len(calls)
        with pytest.raises(ValueError, match='EVAL_CONCURRENCY'):
            ns['evaluate_role']('tuned')
        assert len(calls) == before

    ns['EVAL_CONCURRENCY'] = 1
    ns['RERUN_COMPARATORS'] = False
    before = len(calls)
    ns['evaluate_role']('oss120b')
    ns['evaluate_role']('frontier')
    assert len(calls) == before
