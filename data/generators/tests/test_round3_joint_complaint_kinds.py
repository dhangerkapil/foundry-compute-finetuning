"""Draft 3C code-to-issue-kind table: it covers exactly the generator's codes and uses only the schema's kinds."""
import json
from pathlib import Path

from fsi_data.common import SCHEMA_DIR
from fsi_data.round3 import complaint as C

TABLE = Path(C.__file__).with_name("joint_complaint_kinds.json")


def test_the_table_covers_every_coded_issue_once():
    codes = [lab["code"] for parents in (C._CFPB_PARENTS, C._FCA_PARENTS) for labs in parents.values() for lab in labs]
    table = [row["code"] for row in json.loads(TABLE.read_text(encoding="utf-8"))["codes"]]
    assert len(table) == len(set(table)) and set(table) == set(codes)


def test_every_kind_is_an_extraction_schema_issue_and_every_exclusion_has_a_reason():
    schema = json.loads((SCHEMA_DIR / "round3" / "b-extract.complaint.schema.json").read_text(encoding="utf-8"))
    kinds = set(schema["properties"]["issues"]["items"]["properties"]["issue"]["enum"])
    value = json.loads(TABLE.read_text(encoding="utf-8"))
    assert set(value["kinds"]) == kinds
    for row in value["codes"]:
        if row["status"] == "kind":
            assert row["issue"] in kinds
        else:
            assert row["status"] in {"no faithful kind", "cue-dependent"} and row["issue"] is None and row["why"]
    assert sum(value["counts"].values()) == len(value["codes"])
