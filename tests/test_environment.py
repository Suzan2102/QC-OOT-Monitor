"""Smoke tests: confirm the environment and project package can be imported.

These tests do not check any application logic.
"""

import importlib

import pytest

RUNTIME_PACKAGES = ["streamlit", "pandas", "numpy", "openpyxl", "plotly"]


@pytest.mark.parametrize("name", RUNTIME_PACKAGES)
def test_runtime_package_imports(name):
    module = importlib.import_module(name)
    assert module is not None


def test_project_package_imports():
    import qc_oot_monitor

    assert qc_oot_monitor.__version__ == "0.1.0"
