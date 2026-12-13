"""Strict binding for the T78 requested alias and observed service resolution."""


def training_model_matches(requested_model, admitted_model, observed_model):
    """Accept only the observed 20B alias/version and an unchanged admission.

    The service may resolve a gpt-oss-20b request to gpt-oss-20b-11. Its exact
    response model remains the authority for subsequent status observations.
    A different version, family, missing value or alias/version swap fails.
    """
    return (requested_model == "gpt-oss-20b"
            and isinstance(admitted_model, str)
            and admitted_model in {"gpt-oss-20b", "gpt-oss-20b-11"}
            and observed_model == admitted_model)
