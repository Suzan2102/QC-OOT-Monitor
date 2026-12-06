"""Smoke tests for app.py with Streamlit's AppTest, and the local-only config (T-APP)."""

import tomllib
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
APP = str(ROOT / "app.py")


@pytest.fixture
def app():
    return AppTest.from_file(APP, default_timeout=30).run()


def test_app_starts_without_errors(app):
    assert not app.exception


def test_permanent_synthetic_banner_and_fixed_product(app):
    assert "SYNTHETIC DATA ONLY" in app.error[0].value
    text = " ".join(m.value for m in app.markdown)
    assert "DEMO-P01" in text and "Purity (%)" in text


def test_no_file_means_no_analysis_and_disabled_button(app):
    assert app.button[0].label == "Run analysis"
    assert app.button[0].disabled
    assert any("Upload a .xlsx file" in i.value for i in app.info)
    assert len(app.get("plotly_chart")) == 0


def test_stale_result_is_cleared_when_no_file(app):
    app.session_state["analysis_result"] = "stale"
    app.session_state["analysis_digest"] = "abc"
    app.run()
    assert "analysis_result" not in app.session_state


def test_streamlit_config_is_local_only_without_telemetry():
    cfg = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))
    assert cfg["server"]["address"] == "localhost"
    assert cfg["browser"]["gatherUsageStats"] is False
    assert cfg["server"]["fileWatcherType"] == "none"
    assert cfg["server"]["runOnSave"] is False


def test_app_has_no_hardcoded_data_path_or_disk_writes():
    source = (ROOT / "app.py").read_text(encoding="utf-8")
    for forbidden in ("QC_DATA", '.xlsx"', "open(", "to_excel", "write_bytes", "requests", "http"):
        assert forbidden not in source, forbidden
