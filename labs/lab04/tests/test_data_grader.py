"""Independent finance anchors and model-code boundary checks for Lab 4."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time

import pytest

LAB=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(LAB))
from grader import Interpreter, evaluate, grade, python_grader
from prepare_data import build, specs, SYSTEM, SYSTEM_V1_1, algorithm_ast, ALGORITHM_FAMILIES, PRE_AUDIT_CONTENT_SHA256


@pytest.fixture(scope="module")
def records():
    return {r["function_name"]:r for r in specs()}


@pytest.mark.parametrize("name,args,expected",[
    ("actual_days",["2024-02-28","2024-03-01"],2),
    ("thirty_e_360",["2025-01-31","2025-02-28"],28/360),
    ("year_basis",[1900],365),
    ("year_basis",[2000],366),
    ("actual_actual_isda",["2023-12-31","2024-01-02"],1/365+1/366),
    ("money_market_accrual",[100000,0.05,90],1250),
    ("coupon_accrual",[1000,0.06,2,90,180],15),
    ("amortizing_accrual",[1000,0.0365,[[10,200],[20,300]]],2.6),
    ("t_plus_one",["2025-07-03",["2025-07-04"]],"2025-07-07"),
    ("modified_following",["2025-05-31",[]],"2025-05-30"),
    ("cutoff_settlement",["2025-07-03",960,960,["2025-07-04"]],"2025-07-08"),
    ("luhn_valid",["79927398713"],True),
    ("luhn_check_digit",["7992739871"],"3"),
    ("iban_remainder",["GB82WEST12345698765432"],1),
    ("iban_check_digits",["GB","WEST12345698765432"],"82"),
    ("isin_check_digit",["US037833100"],"5"),
    ("isin_valid",["US0378331005"],True),
    ("to_minor_units",["-1.005",2],-101),
    ("bankers_minor",["1.005",2],100),
    ("allocate_minor",[10,3],[4,3,3]),
    ("currency_invoice_minor",[[["USD","1.005"],["USD","2.005"],["KWD","1.2345"]]],{"USD":302,"KWD":1235}),
    ("cross_quote",[0.8,150],187.5),
    ("cross_bid_ask",[0.8,0.81,150,151],[150/0.81,151/0.8]),
    ("net_fx_settlement",[[["USD",100],["EUR",-50]],"USD",{"EUR":1.2}],40),
    ("earned_premium",[1200,400,365],1200),
    ("cancellation_refund",[1200,180,360,25],575),
    ("policy_overlap_days",["2024-01-01","2025-01-01","2024-07-01","2024-08-01"],31),
    ("aggregate_loss_ratio",[[[10,100],[90,300]]],0.25),
    ("calendar_incurred_ratio",[[[50,20,30,100],[20,40,10,200]]],50/300),
    ("progressive_fee",[1500,[[1000,0.01],[5000,0.005]]],12.5),
    ("account_fee_schedule",[[500,1500],1000,0.01,0.005,10],15),
    ("map_payment_ids",[{"MsgId":"M1","EndToEndId":"E2"}],{"message_id":"M1","end_to_end_id":"E2"}),
    ("map_charges",["SHAR"],"shared"),
    ("reconcile_status_batch",[[{"TxSts":"RJCT"}]], [{"id":"UNKNOWN","status":"rejected","reason":"UNKNOWN"}]),
])
def test_independent_contract_anchors(records,name,args,expected):
    actual=Interpreter(records[name]["reference_code"],name).run(args)
    assert actual==pytest.approx(expected) if isinstance(expected,(float,int)) and not isinstance(expected,bool) else actual==expected


def test_every_original_reference_matches_native_python(records):
    # Native execution is ONLY for static, author-owned reference source, never
    # a model candidate. This checks the interpreter rather than trusting it as
    # its own oracle. Candidate execution only enters Interpreter.
    for row in records.values():
        namespace={}
        exec(compile(row["reference_code"],"original-reference","exec"),namespace)
        for test in row["hidden_tests"]:
            assert namespace[row["function_name"]](*copy.deepcopy(test["args"]))==test["expected"]


def test_all_seventy_references_pass_and_all_seeded_bugs_fail(records):
    assert len(records)==70
    for row in records.values():
        assert len(row["hidden_tests"])>=3
        assert row["reference_code"].count(row["seeded_edit"]["correct"])==1
        assert row["reference_code"].replace(row["seeded_edit"]["correct"],row["seeded_edit"]["buggy"],1)==row["buggy_code"]
        assert evaluate(row["reference_code"],row)["pass_at_1"]
        assert not evaluate(row["buggy_code"],row)["pass_at_1"]
        assert grade({"output_text":row["buggy_code"]},row)==0


@pytest.mark.parametrize("source,outcome",[
    ("import os\ndef repair(x):\n    return os.getenv('AZURE_CLIENT_SECRET')", "unsupported_syntax"),
    ("def repair(x):\n    return open('secret.txt').read()", "unsupported_syntax"),
    ("def repair(x):\n    return x.__class__.__mro__", "unsupported_syntax"),
    ("def repair(x):\n    return globals()", "unsupported_syntax"),
    ("def repair(x):\n    return eval('1+1')", "unsupported_syntax"),
    ("def repair(x):\n    while True:\n        pass", "execution_limit"),
    ("def repair(x):\n    return 'x'*1000000000", "execution_limit"),
    ("def repair(x):\n    a=['x'*1000]*1000\n    return str(a)", "execution_limit"),
    ("def repair(x):\n    return 10**100000000", "execution_limit"),
    ("def repair(x):\n    return list(range(1000000000))", "execution_limit"),
    ("def repair(x):\n    return 'a'.zfill(1000000000)", "execution_limit"),
    ("def repair(x):\n    return repair(x)", "execution_limit"),
    ("@open('secret.txt')\ndef repair(x):\n    return x", "unsupported_syntax"),
    ("def repair(x):\n    import socket\n    return 1", "unsupported_syntax"),
    ("def repair(x):\n    break", "unsupported_syntax"),
    ("def repair(x):\n    continue", "unsupported_syntax"),
])
def test_candidate_cannot_access_machine_or_exhaust_unbounded_resources(source,outcome):
    row={"function_name":"repair","buggy_code":"def repair(x):\n    return x+1", "hidden_tests":[{"args":[1],"expected":1}]}
    result=evaluate(source,row)
    assert result["outcome"]==outcome
    assert result["reward"]==0
    assert result["pass_at_1"] is False


@pytest.mark.parametrize("body", [
    "x = list(range(9000))\nfor i in range(9000):\n    y = x",
    "x = [[0]*400]*24\nwhile True:\n    y = x",
    "x = range(9000)\nwhile True:\n    y = sum(x)",
])
def test_repeated_value_scans_are_bounded_in_under_two_seconds(records, body):
    source = "def dirty_price(clean, accrued):\n" + "\n".join("    " + line for line in body.splitlines())
    source += "\n    return clean + accrued"
    started = time.perf_counter()
    result = evaluate(source, records["dirty_price"])
    elapsed = time.perf_counter() - started
    assert result["outcome"] == "execution_limit"
    assert "value traversal budget" in result["error"]
    assert result["reward"] == 0 and result["pass_at_1"] is False
    assert elapsed < 2.0


@pytest.mark.parametrize("helper", [
    "def helper():\n    break",
    "def helper():\n    continue",
    "def helper():\n    for i in range(1):\n        def nested():\n            break",
    "def helper():\n    for i in range(1):\n        class Nested:\n            break",
    "def helper():\n    for i in range(1):\n        pass\n    else:\n        continue",
    "def helper(a, a):\n    return a",
    "def helper(a, /, a):\n    return a",
    "def helper(a, *, a):\n    return a",
    "def helper(a, *a):\n    return a",
    "def helper(a, **a):\n    return a",
    "def helper():\n    return sorted([], reverse=True, reverse=False)",
])
def test_compile_time_errors_in_uncalled_helpers_are_rejected(records, helper):
    source = helper + "\n\n" + records["dirty_price"]["reference_code"]
    # These are author-owned fixtures. compile only verifies CPython's rejection;
    # the grader itself never compiles or executes candidate source.
    with pytest.raises(SyntaxError):
        compile(source, "invalid-fixture", "exec")
    result = evaluate(source, records["dirty_price"])
    assert result["outcome"] == "unsupported_syntax"
    assert result["reward"] == 0 and result["pass_at_1"] is False


def test_called_duplicate_parameters_are_rejected():
    source = "def repair(a, a):\n    return a"
    row = {"function_name": "repair", "buggy_code": source,
           "hidden_tests": [{"args": [1], "expected": 1}]}
    assert evaluate(source, row)["outcome"] == "unsupported_syntax"


@pytest.mark.parametrize("statement", [
    "return sorted(xs, key=abs)",
    "return max(xs, key=helper)",
])
def test_callable_builtin_arguments_are_evaluator_limitations(statement):
    source = "def helper(x):\n    return abs(x)\ndef repair(xs):\n    " + statement
    row = {"function_name": "repair", "buggy_code": source,
           "hidden_tests": [{"args": [[-3, 1, 2]], "expected": [1, 2, -3]}]}
    result = evaluate(source, row)
    assert result["outcome"] == "unsupported_syntax"
    assert result["error"] == "callable arguments to builtins are unsupported"
    assert result["reward"] == 0


def test_late_module_imports_resolve_at_call_time(records):
    row = records["actual_days"]
    imports, function = row["reference_code"].split("\n", 1)
    assert evaluate(function + "\n" + imports, row)["pass_at_1"]
    # A late import replacing a helper uses the final module binding.
    source = "def floor(x):\n    return 99\ndef repair(x):\n    return floor(x)\nfrom math import floor"
    assert Interpreter(source, "repair").run([1.9]) == 1


def test_lexical_loops_and_local_helpers_remain_supported():
    source = """def repair(x):
    for i in range(2):
        for j in range(1):
            pass
        else:
            continue
    def helper():
        for i in range(2):
            break
        return x
    return helper()
"""
    assert Interpreter(source, "repair").run([7]) == 7


def test_hidden_tests_are_immutable_and_unavailable_to_candidate():
    row={"function_name":"repair","buggy_code":"def repair(x):\n    return 1", "hidden_tests":[{"args":[[1]],"expected":[1]}]}
    before=copy.deepcopy(row)
    evaluate("def repair(x):\n    x.append(2)\n    return x",row)
    assert row==before
    assert evaluate("def repair(x):\n    return hidden_tests[0]['expected']",row)["outcome"]=="unsupported_syntax"


def test_alias_imports_comprehensions_and_functions():
    source="import datetime as dt\nfrom decimal import Decimal as D\ndef repair(xs):\n    return [int(D(x)) for x in xs if D(x)>0]"
    assert Interpreter(source,"repair").run([["1","-2","3"]])==[1,3]
    assert Interpreter("import datetime as dt\ndef repair(x):\n    return dt.date.fromisoformat(x).weekday()","repair").run(["2025-01-06"])==0


def test_minimal_penalty_and_pass_are_separate(records):
    row=records["dirty_price"]
    minimal=evaluate(row["reference_code"],row)
    rewrite=evaluate("def dirty_price(clean, accrued):\n    value = clean + accrued\n    return value",row)
    assert minimal["pass_at_1"] and rewrite["pass_at_1"]
    assert minimal["reward"]==1
    assert 0.95<=rewrite["reward"]<1


def test_partial_success_has_zero_reward(records):
    row=records["actual_days"]
    result=evaluate(row["buggy_code"],row)
    assert 0<result["passed"]<result["total"]
    assert result["reward"]==0


def test_unexpected_interpreter_error_does_not_escape(monkeypatch,records):
    def unexpected(*args,**kwargs):
        raise RuntimeError("unexpected local interpreter error")
    monkeypatch.setattr(Interpreter,"run",unexpected)
    row=records["dirty_price"]
    result=evaluate(row["reference_code"],row)
    assert result["outcome"]=="grader_error"
    assert result["reward"]==0 and result["pass_at_1"] is False


def test_self_contained_cloud_source(records):
    config=python_grader()
    assert config["type"]=="python"
    assert "pathlib" not in config["source"]
    namespace={}
    # The trusted grader source, not candidate code, is compiled to check packing.
    exec(compile(config["source"],"grader-source","exec"),namespace)
    row=records["dirty_price"]
    assert namespace["grade"]({"output_text":row["reference_code"]},row)==grade({"output_text":row["reference_code"]},row)==1


def test_generation_is_frozen_disjoint_and_prompt_does_not_expose_answers(tmp_path):
    first=tmp_path/"first"
    second=tmp_path/"second"
    a=build(first)
    b=build(second)
    assert a==b
    assert a["counts"]=={"train":40,"validation":10,"test":20}
    assert a["derived_views"]=={"realistic":10,"probe_train":10}
    ids=[]
    for split,count in [("train",40),("validation",10),("test",20)]:
        raw=(first/f"{split}.jsonl").read_bytes()
        assert hashlib.sha256(raw).hexdigest()==a["sha256"][f"{split}.jsonl"]
        assert raw==(second/f"{split}.jsonl").read_bytes()
        rows=[json.loads(line) for line in raw.splitlines()]
        assert len(rows)==count
        ids.extend(row["id"] for row in rows)
        for row in rows:
            assert row["messages"]==[{"role":"system","content":SYSTEM},{"role":"user","content":row["contract"]+"\n\n"+row["buggy_code"]}]
    assert len(ids)==len(set(ids))==70
    test=[json.loads(line) for line in (first/"test.jsonl").read_text().splitlines()]
    realistic=[json.loads(line) for line in (first/"realistic.jsonl").read_text().splitlines()]
    assert realistic==[row for row in test if row["cohort"]=="realistic"]
    audit=json.loads((first/"split-audit.json").read_text())
    assert audit["post_split_content_sha256_with_original_prompt"]==audit["pre_audit_content_sha256"]==PRE_AUDIT_CONTENT_SHA256
    current_rows=[]
    for split in ("train","validation","test"):
        current_rows.extend(json.loads(line) for line in (first/f"{split}.jsonl").read_text().splitlines())
    current_rows=[{k:v for k,v in row.items() if k!="split"} for row in sorted(current_rows,key=lambda row:row["id"])]
    actual_hash=hashlib.sha256(json.dumps(current_rows,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    assert audit["final_content_sha256_excluding_split"]==actual_hash!=PRE_AUDIT_CONTENT_SHA256
    for row in current_rows:
        row["messages"][0]["content"]=SYSTEM_V1_1
    prior_hash=hashlib.sha256(json.dumps(current_rows,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    assert prior_hash==PRE_AUDIT_CONTENT_SHA256
    assert audit["subsequent_prompt_revision"]["current_system_sha256"]==hashlib.sha256(SYSTEM.encode()).hexdigest()
    assert audit["definitions_preserved"]==70
    assert sum(r["split"]!=r["previous_split"] for r in audit["membership"])==15
    by_name={r["function"]:r for r in audit["membership"]}
    for family,names in ALGORITHM_FAMILIES.items():
        assert len({by_name[name]["split"] for name in names})==1,family
    equivalent_algorithms={}
    test_suites={}
    for split in ("train","validation","test"):
        for line in (first/f"{split}.jsonl").read_text().splitlines():
            row=json.loads(line)
            equivalent_algorithms.setdefault(algorithm_ast(row["reference_code"]),set()).add(split)
            test_suites.setdefault(json.dumps(row["hidden_tests"],sort_keys=True),set()).add(split)
    assert all(len(splits)==1 for splits in equivalent_algorithms.values())
    assert all(len(splits)==1 for splits in test_suites.values())
