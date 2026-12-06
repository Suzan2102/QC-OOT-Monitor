"""Tests for config.py: constants and spec-configuration checks (T-CFG)."""

import math

import pytest

from qc_oot_monitor import config


def test_constants_match_spec():
    assert config.PRODUCT == "DEMO-P01"
    assert config.TEST == "Purity"
    assert config.UNIT == "%"
    assert (config.LSL, config.USL) == (96.0, 100.0)
    assert (config.MIN_BASELINE, config.MIN_MONITORING) == (30, 1)
    assert config.SHEET_NAME == "QC_RESULTS"
    assert config.REQUIRED_COLUMNS == ("Sample_ID", "Date", "Product", "Test", "Result", "Phase")
    assert config.PHASES == ("baseline", "monitoring")


def test_config_has_no_data_path():
    names = [n for n in dir(config) if not n.startswith("_")]
    text_values = [getattr(config, n) for n in names if isinstance(getattr(config, n), str)]
    assert not any(":\\" in v or "/" in v or v.endswith(".xlsx") for v in text_values)
    assert not any("PATH" in n or "DIR" in n or "FILE" in n for n in names)


def test_default_spec_config_is_valid():
    assert config.check_spec_config() == []


@pytest.mark.parametrize(
    ("lsl", "usl", "fragment"),
    [
        (100.0, 96.0, "lower than USL"),
        (98.0, 98.0, "lower than USL"),
        (math.nan, 100.0, "LSL must be a finite number"),
        (96.0, math.inf, "USL must be a finite number"),
        (-1.0, 100.0, "LSL must be within 0-100"),
        (96.0, 100.5, "USL must be within 0-100"),
        ("96", 100.0, "LSL must be a finite number"),
        (True, 100.0, "LSL must be a finite number"),
        (None, 100.0, "LSL must be a finite number"),
    ],
)
def test_invalid_spec_limits_are_reported(lsl, usl, fragment):
    errors = config.check_spec_config(lsl, usl)
    assert any(fragment in e for e in errors), errors


@pytest.mark.parametrize("value", [0, -5, 2.5, True, "30", None])
def test_invalid_minimum_counts_are_reported(value):
    assert any("MIN_BASELINE" in e for e in config.check_spec_config(min_baseline=value))
    assert any("MIN_MONITORING" in e for e in config.check_spec_config(min_monitoring=value))
