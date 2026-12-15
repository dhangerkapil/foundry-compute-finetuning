"""Joint settlement packets: byte parity with the bound generator, and schema-valid joint gold."""
import json

from jsonschema import Draft202012Validator

from fsi_data.common import SCHEMA_DIR, derive_rng
from fsi_data.round3 import joint as J
from fsi_data.round3 import settlement as S

N = 150


def _schema(pack, sub):
    return Draft202012Validator(json.loads((SCHEMA_DIR / "round3" / f"{pack}.{sub}.schema.json").read_text(encoding="utf-8")))


def test_joint_packet_and_codes_equal_the_code_path():
    for i in range(N):
        code = S.gen_code(derive_rng(7, "joint", "settlement", str(i)))
        both = J.settlement_joint(derive_rng(7, "joint", "settlement", str(i)))
        assert both["text"] == code["text"]
        assert both["code_target"] == code["target"]
        # The extraction-gold section only adds keys to meta; it never changes the code path's.
        assert {k: both["meta"][k] for k in code["meta"]} == code["meta"]


def test_extraction_path_equals_gen_extract():
    for i in range(N):
        extract = S.gen_extract(derive_rng(7, "joint-x", "settlement", str(i)))
        same = J.settlement_extract_path(derive_rng(7, "joint-x", "settlement", str(i)))
        assert same.pop("code_target") is None
        assert same == extract


def test_joint_targets_are_schema_valid_except_rejected_instructions():
    """Known gap (decided by the lead, Q147: excluded at draw time by settlement_joint_row): the extraction schema has no "rejected" status.

    Code-path packets whose primary break is a rejected instruction (SBR-STA-03, SBR-OPS-04)
    carry 'rejected' in the status timeline, so their extraction target is outside the schema.
    In a 400-draw check this was 23 packets (5.8 percent). Every other target must validate.
    """
    extract_schema, code_schema = _schema("a-extract", "settlement"), _schema("a-code", "settlement_break")
    for i in range(N):
        both = J.settlement_joint(derive_rng(9, "joint-v", "settlement", str(i)))
        assert not list(code_schema.iter_errors(both["code_target"])), i
        errors = list(extract_schema.iter_errors(both["target"]))
        if errors:
            assert both["code_target"]["code"][0] in J.REJECTED_PRIMARY, i
            assert all(e.instance == "rejected" for e in errors), i


def test_joint_is_deterministic():
    a = J.settlement_joint(derive_rng(3, "joint-d"))
    b = J.settlement_joint(derive_rng(3, "joint-d"))
    assert a == b


def test_kept_rows_skip_rejected_primaries_at_draw_time_and_all_validate():
    """Lead decision Q147: rejected-instruction primaries are left out by attempt number, never after the fact."""
    extract_schema = _schema("a-extract", "settlement")
    skipped = 0
    for i in range(N):
        row = J.settlement_joint_row(7, "t91", "optimizer", str(i))
        attempt = row["meta"]["joint_attempt"]
        assert row["code_target"]["code"][0] not in J.REJECTED_PRIMARY
        assert not list(extract_schema.iter_errors(row["target"])), i
        for earlier in range(attempt):
            assert J.settlement_joint(derive_rng(7, "t91", "optimizer", str(i), str(earlier)))["code_target"]["code"][0] \
                in J.REJECTED_PRIMARY
        again = J.settlement_joint(derive_rng(7, "t91", "optimizer", str(i), str(attempt)))
        assert again["text"] == row["text"] and again["code_target"] == row["code_target"]
        skipped += attempt
    assert skipped > 0


def test_a_rejected_instruction_is_never_a_secondary_code_of_a_kept_row():
    """Secondary codes share the primary's kind, and only the excluded primaries have the rejected kind."""
    assert {code for code, signal in S.SIGNALS.items() if signal[0] == "rejected"} == J.REJECTED_PRIMARY
    for i in range(N):
        codes = J.settlement_joint_row(9, "t91", "secondary", str(i))["code_target"]["code"]
        assert not set(codes) & J.REJECTED_PRIMARY
