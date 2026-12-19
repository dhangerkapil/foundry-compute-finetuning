"""Q94's startup allowance is prospective, explicit and bound to four names."""
from copy import deepcopy

import pytest

from labs.round3 import measurement_host as h


Q94_NAMES = ("a-extract-e2-cont1", "a-extract-e3-cont1",
    "b-code-e1-cont1", "b-extract-e1-cont1")
Q93_NAMES = ("a-code-e1-resume2", "a-extract-e1-resume2")
OTHER_NAMES = (None, "", "a-extract-e1-resume-01", "a-code-e1-cont1",
    "a-extract-e2-cont2", "a-extract-e3-cont2", "b-code-e1-cont2",
    "b-extract-e1-cont2", "A-extract-e2-cont1", "a-extract-e2-cont1-extra")


@pytest.mark.parametrize("operation", Q94_NAMES)
def test_q94_each_approved_new_operation_accepts_explicit_900(operation):
    spec = {"role": "validation", "operation_id": operation,
        "startup_grace_seconds": 900}
    assert h.startup_grace(spec) == 900


@pytest.mark.parametrize("operation", Q93_NAMES)
def test_q93_explicit_allowance_remains_unchanged(operation):
    assert h.startup_grace({"role": "validation", "operation_id": operation,
        "startup_grace_seconds": 900}) == 900


@pytest.mark.parametrize("operation", (*Q94_NAMES, *Q93_NAMES, *OTHER_NAMES))
def test_omitted_or_explicit_default_remains_300_without_rewriting_spec(operation):
    # Even the newly approved names must explicitly request their allowance.
    for fields in ({}, {"startup_grace_seconds": 300}):
        spec = {"role": "validation", "operation_id": operation, **fields}
        original = deepcopy(spec)
        assert h.startup_grace(spec) == 300
        assert spec == original
    assert h.startup_grace({}) == 300


@pytest.mark.parametrize("operation", OTHER_NAMES)
def test_every_unapproved_name_and_old_operation_rejects_900(operation):
    with pytest.raises(ValueError, match="Startup grace"):
        h.startup_grace({"role": "validation", "operation_id": operation,
            "startup_grace_seconds": 900})


@pytest.mark.parametrize("operation", Q94_NAMES)
@pytest.mark.parametrize("role", (None, "", "round1", "round2", "round3", "oss120b", "frontier"))
def test_q94_names_do_not_expand_other_roles(operation, role):
    with pytest.raises(ValueError, match="Startup grace"):
        h.startup_grace({"role": role, "operation_id": operation,
            "startup_grace_seconds": 900})


@pytest.mark.parametrize("seconds", (True, 900.0, None, "900", 0, 301, 899, 901, 1800))
def test_q94_does_not_accept_any_other_value_or_type(seconds):
    with pytest.raises(ValueError, match="Startup grace"):
        h.startup_grace({"role": "validation", "operation_id": Q94_NAMES[0],
            "startup_grace_seconds": seconds})
