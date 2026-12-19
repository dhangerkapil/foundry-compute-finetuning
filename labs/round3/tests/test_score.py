from labs.round3.score import aggregate, score_item

GOLD = {"name": {"value": "Ana Demo", "source_document": 1},
        "transactions": [{"amount": {"value": "10.00", "source_document": 2}},
                         {"amount": {"value": "20.00", "source_document": 2}}],
        "consistency": []}


def test_exact_ignores_list_order():
    pred = {**GOLD, "transactions": list(reversed(GOLD["transactions"]))}
    s = score_item(pred, GOLD)
    assert s["record_exact"] == 1.0 and s["field_f1"] == 1.0 and s["rows_f1"]["transactions"] == 1.0


def test_wrong_source_document_costs_field_not_value():
    pred = {**GOLD, "name": {"value": "Ana Demo", "source_document": 3}}
    s = score_item(pred, GOLD)
    assert s["record_exact"] == 0.0 and s["value_f1"] == 1.0 and s["field_f1"] < 1.0


def test_unparsed_scores_zero():
    s = score_item(None, GOLD)
    assert not s["parsed"] and s["record_exact"] == 0.0 and s["field_f1"] == 0.0


def test_invalid_or_missing_lists_score_zero_rows():
    # F531: an empty gold list must not reward unparsed, absent or wrong-type output.
    for pred in (None, {}, {**GOLD, "consistency": "none"}, {**GOLD, "consistency": None}):
        s = score_item(pred, GOLD)
        assert s["rows_f1"]["consistency"] == 0.0, pred
    for pred in (None, {}, {"name": GOLD["name"]}):
        assert score_item(pred, GOLD)["rows_f1"]["transactions"] == 0.0


def test_explicit_empty_list_matches_empty_gold():
    s = score_item(GOLD, GOLD)
    assert s["rows_f1"]["consistency"] == 1.0 and s["rows_f1"]["transactions"] == 1.0


def test_codes():
    s = score_item({"code": ["B", "A"]}, {"code": ["A", "B"]})
    assert s["code_exact"] == 1.0 and s["primary_accuracy"] == 0.0 and s["code_set_f1"] == 1.0
    agg = aggregate([s, score_item({"code": ["A"]}, {"code": ["A", "B"]})])
    assert agg["n"] == 2 and agg["primary_accuracy"] == 0.5
