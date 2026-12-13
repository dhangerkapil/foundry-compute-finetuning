"""Only the observed alias resolution may satisfy the immutable model binding."""
import pytest

from labs.round2.model_identity import training_model_matches


@pytest.mark.parametrize("requested,admitted,observed,expected", [
    ("gpt-oss-20b", "gpt-oss-20b-11", "gpt-oss-20b-11", True),
    ("gpt-oss-20b", "gpt-oss-20b", "gpt-oss-20b", True),
    ("gpt-oss-20b", "gpt-oss-20b-11", "gpt-oss-20b", False),
    ("gpt-oss-20b", "gpt-oss-20b", "gpt-oss-20b-11", False),
    ("gpt-oss-20b", "gpt-oss-20b-12", "gpt-oss-20b-12", False),
    ("gpt-oss-20b", "gpt-oss-120b", "gpt-oss-120b", False),
    ("gpt-oss-120b", "gpt-oss-20b-11", "gpt-oss-20b-11", False),
    ("gpt-oss-20b", None, None, False),
    ("gpt-oss-20b", "gpt-oss-20b-11", None, False),
    ("gpt-oss-20b", [], [], False),
])
def test_exact_admitted_model_is_required(requested, admitted, observed, expected):
    assert training_model_matches(requested, admitted, observed) is expected
