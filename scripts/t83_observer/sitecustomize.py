"""Opt-in diagnostic observer, present only in a T83 child PYTHONPATH."""
import os

if os.environ.get("T83_DIAGNOSTIC_ROOT") and os.environ.get("T83_DIAGNOSTIC_DIRECTORY"):
    from t83_diagnostics import install_validation_observer
    install_validation_observer(os.environ["T83_DIAGNOSTIC_ROOT"],
                                os.environ["T83_DIAGNOSTIC_DIRECTORY"])
