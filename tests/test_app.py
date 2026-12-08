"""End-to-end tests of the Streamlit dashboard with AppTest (no browser), Phase 08.

The uploads are synthetic workbooks built in memory. Nothing is read from or written to disk.
"""

import datetime as dt
import json
import tomllib
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from xlsx_factory import make_xlsx

ROOT = Path(__file__).resolve().parents[1]
APP = str(ROOT / "app.py")
MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
INPUTS = json.loads((ROOT / "tests" / "fixtures" / "regression_qc_oot_demo.json").read_text())[
    "inputs"
]


def workbook(change=None) -> bytes:
    rows = [
        [
            r["Sample_ID"],
            dt.date.fromisoformat(r["Date"]),
            "DEMO-P01",
            "Purity",
            r["Result"],
            r["Phase"],
        ]
        for r in INPUTS
    ]
    if change:
        change(rows)
    return make_xlsx(rows)


def html_text(at: AppTest) -> str:
    return " ".join(e.proto.body for e in at.get("html"))


def start() -> AppTest:
    return AppTest.from_file(APP, default_timeout=60).run()


def upload_and_run(at: AppTest, raw: bytes, name: str = "demo.xlsx") -> AppTest:
    at.sidebar.file_uploader[0].set_value((name, raw, MIME)).run()
    at.button(key="run_analysis").click().run()
    assert not at.exception
    return at


def go(at: AppTest, section: str) -> AppTest:
    at.sidebar.radio(key="nav").set_value(section).run()
    assert not at.exception
    return at


@pytest.fixture
def analysed():
    return upload_and_run(start(), workbook())


# --- Start-up ------------------------------------------------------------------------------
def test_app_starts_without_errors_and_shows_prototype_notice():
    at = start()
    assert not at.exception
    text = html_text(at)
    assert "Educational QC laboratory prototype — synthetic data only." in text
    assert "Do not upload real company, product, batch or laboratory data." in text
    assert "DEMO-P01" in text and "Purity (%)" in text


def test_no_file_means_disabled_run_and_no_charts():
    at = start()
    assert at.button(key="run_analysis").disabled
    assert len(at.get("plotly_chart")) == 0
    assert "Getting started" in html_text(at)


def test_neutral_logo_placeholder_is_used_without_brand_file():
    assert "Neutral logo placeholder" in html_text(start())


# --- Regression values shown in the UI (the user's reference dataset) -----------------------
def test_kpi_counts_match_reference(analysed):
    text = html_text(analysed)
    for label, count in [("Normal", 14), ("OOT only", 5), ("OOS only", 0), ("OOT &amp; OOS", 1)]:
        assert f"{label}</span>" in text
        assert f'aria-label="{count}"' in text
    assert 'aria-label="20"' in text


def test_baseline_section_shows_reference_limits(analysed):
    text = html_text(go(analysed, "Baseline & Control Limits"))
    for value in ("98.004", "97.696", "98.311", "0.116", "0.377"):
        assert f'<div class="stat-value">{value}</div>' in text
    assert "n baseline = 30" in " ".join(c.value for c in analysed.caption)


def test_every_section_renders(analysed):
    for section in (
        "Overview",
        "Data Upload",
        "Baseline & Control Limits",
        "Monitoring Dashboard",
        "Individuals Chart",
        "Moving Range Chart",
        "Deviation Investigation",
        "Statistical Knowledge Center",
        "About the Project",
    ):
        go(analysed, section)
    assert len(go(analysed, "Individuals Chart").get("plotly_chart")) == 1


# --- KPI cards are functional ------------------------------------------------------------
@pytest.mark.parametrize(
    ("kpi", "rows", "label"),
    [("NORMAL", 14, "Normal"), ("OOT", 5, "OOT only"), ("OOT_AND_OOS", 1, "OOT & OOS")],
)
def test_kpi_click_opens_filtered_investigation(analysed, kpi, rows, label):
    analysed.button(key=f"view_{kpi}").click().run()
    assert analysed.session_state["nav"] == "Deviation Investigation"
    assert analysed.session_state["dev_filter"] == [kpi]
    table = analysed.dataframe[0].value
    assert len(table) == rows
    assert set(table["Classification"]) == {label}


def test_total_kpi_shows_all_monitoring_rows(analysed):
    analysed.button(key="view_TOTAL").click().run()
    assert len(analysed.dataframe[0].value) == 20


def test_oos_only_kpi_shows_empty_table(analysed):
    analysed.button(key="view_OOS").click().run()
    assert len(analysed.dataframe[0].value) == 0


# --- Alerts and details -------------------------------------------------------------------
def test_critical_alert_shows_sample_limit_and_deviation(analysed):
    text = html_text(go(analysed, "Monitoring Dashboard"))
    assert "SYN-045" in text and "95.700 %" in text
    # LCL_I 97.696 exceeded by 1.996 and LSL 96 by 0.300 (from the structured detection fields)
    assert "97.696" in text and "1.996" in text
    assert "0.300" in text and "LSL" in text


def test_view_details_opens_dialog_and_navigates(analysed):
    go(analysed, "Monitoring Dashboard")
    analysed.button(key="details_SYN-045_0").click().run()
    assert "Reason:" in html_text(analysed)
    analysed.button(key="dialog_open_investigation").click().run()
    assert analysed.session_state["nav"] == "Deviation Investigation"
    table = analysed.dataframe[0].value
    assert table["Sample_ID"].tolist() == ["SYN-045"]


def test_search_filters_by_sample_id(analysed):
    go(analysed, "Deviation Investigation")
    analysed.text_input(key="dev_query").set_value("04").run()
    assert analysed.dataframe[0].value["Sample_ID"].tolist() == [f"SYN-04{i}" for i in range(10)]


def test_investigation_table_shows_signals(analysed):
    go(analysed, "Deviation Investigation")
    table = analysed.dataframe[0].value.set_index("Sample_ID")
    row = table.loc["SYN-045"]
    assert bool(row["I signal"]) and bool(row["MR signal"]) and bool(row["Spec violation"])
    assert "LCL_I 97.696 (-1.996)" in row["Exceeded limits"]
    assert "LSL 96.000 (-0.300)" in row["Exceeded limits"]


# --- Invalid input clears previous results ------------------------------------------------
def test_invalid_upload_replaces_previous_results(analysed):
    def bad(rows):
        rows[0][4] = "n/a"

    upload_and_run(analysed, workbook(bad), "bad.xlsx")
    assert analysed.session_state["analysis_result"].stage.value == "VALIDATION_FAILED"
    assert 'aria-label="14"' not in html_text(analysed)
    assert len(analysed.get("plotly_chart")) == 0
    go(analysed, "Data Upload")
    assert any("validation failed" in e.value for e in analysed.error)


def test_changing_the_upload_clears_results_before_run(analysed):
    analysed.sidebar.file_uploader[0].set_value(("other.xlsx", workbook(), MIME)).run()
    assert "analysis_result" not in analysed.session_state


def test_removing_the_upload_clears_results(analysed):
    analysed.sidebar.file_uploader[0].set_value(None).run()
    assert "analysis_result" not in analysed.session_state


def test_gate_failure_blocks_monitoring_in_ui():
    def unstable(rows):
        rows[10][4] = 95.5  # baseline result below LSL

    at = upload_and_run(start(), workbook(unstable))
    assert any("Monitoring blocked" in e.value for e in at.error)
    text = html_text(go(at, "Baseline & Control Limits"))
    assert '<span class="pill fail">FAIL</span>' in text


def test_sample_ids_from_the_file_are_escaped():
    def hostile(rows):
        rows[44][0] = "<img src=x onerror=alert(1)>"

    at = go(upload_and_run(start(), workbook(hostile)), "Monitoring Dashboard")
    text = html_text(at)
    assert "&lt;img src=x onerror=alert(1)&gt;" in text
    assert "<img src=x" not in text


# --- Configuration and safety -------------------------------------------------------------
def test_streamlit_config_is_local_only_without_telemetry():
    cfg = tomllib.loads((ROOT / ".streamlit" / "config.toml").read_text(encoding="utf-8"))
    assert cfg["server"]["address"] == "localhost"
    assert cfg["browser"]["gatherUsageStats"] is False
    assert cfg["server"]["fileWatcherType"] == "none"
    assert cfg["server"]["runOnSave"] is False


def test_ui_code_has_no_data_path_disk_writes_or_network():
    files = [ROOT / "app.py", *(ROOT / "src" / "qc_oot_monitor" / "ui").glob("*.py")]
    for path in files:
        source = path.read_text(encoding="utf-8")
        for forbidden in ("QC_DATA", "to_excel", "write_bytes", "write_text", "requests", "urllib"):
            assert forbidden not in source, f"{forbidden} in {path.name}"
        # The SVG XML namespace is an identifier, not a network address; nothing else is allowed.
        without_namespace = source.replace("http://www.w3.org/2000/svg", "")
        assert "http://" not in without_namespace, path.name
        assert "https://" not in without_namespace, path.name


# --- Phase 08B -----------------------------------------------------------------------------
def test_overview_status_banner_and_distribution(analysed):
    text = html_text(analysed)
    assert "SPECIFICATION DEVIATION — INVESTIGATION REQUIRED" in text
    labels = [b.label for b in analysed.button if b.key and b.key.startswith("dist_")]
    assert labels == [
        "Normal · 14 (70.0 %)",
        "OOT only · 5 (25.0 %)",
        "OOS only · 0 (0.0 %)",
        "OOT & OOS · 1 (5.0 %)",
    ]
    assert len(analysed.get("plotly_chart")) == 1  # the donut


def test_distribution_legend_opens_filtered_results(analysed):
    analysed.button(key="dist_OOT").click().run()
    assert analysed.session_state["nav"] == "Deviation Investigation"
    assert len(analysed.dataframe[0].value) == 5


def test_alert_card_shows_signal_tags_and_direction(analysed):
    text = html_text(go(analysed, "Monitoring Dashboard"))
    assert "I signal: yes" in text and "MR signal: yes" in text and "Spec: outside" in text
    assert "▼ below" in text and "1.996 pp" in text


@pytest.mark.parametrize(
    ("key", "rows"), [("dev_i_signal", 3), ("dev_mr_signal", 6), ("dev_spec", 1)]
)
def test_signal_filters_and_clear(analysed, key, rows):
    go(analysed, "Deviation Investigation")
    analysed.segmented_control(key=key).set_value("Yes").run()
    assert len(analysed.dataframe[0].value) == rows
    analysed.button(key="clear_filters").click().run()
    assert len(analysed.dataframe[0].value) == 20
    assert analysed.session_state[key] == "Any"


def test_kpi_click_resets_signal_filters(analysed):
    go(analysed, "Deviation Investigation")
    analysed.segmented_control(key="dev_spec").set_value("Yes").run()
    go(analysed, "Overview")
    analysed.button(key="view_OOT").click().run()
    assert analysed.session_state["dev_spec"] == "Any"
    assert len(analysed.dataframe[0].value) == 5


def test_view_details_shows_investigation_view(analysed):
    go(analysed, "Monitoring Dashboard")
    analysed.button(key="details_SYN-045_0").click().run()
    text = html_text(analysed)
    for part in (
        "Sample information",
        "DEMO-P01",
        "Purity",
        "Individuals chart assessment",
        "Moving range assessment",
        "Specification assessment",
        "Previous: SYN-044",
    ):
        assert part in text
    assert any("Suggested investigation steps" in e.label for e in analysed.expander)
    assert len(analysed.get("plotly_chart")) >= 2  # position indicator + MR comparison
    analysed.button(key="dialog_back_overview").click().run()
    assert analysed.session_state["nav"] == "Overview"


def test_zoom_hides_nothing_and_warns_then_resets(analysed):
    go(analysed, "Individuals Chart")
    analysed.segmented_control(key="zoom_i").set_value("Zoom to control limits").run()
    warnings = " ".join(w.value for w in analysed.warning)
    assert "1 observation(s) outside the zoomed view" in warnings and "SYN-045" in warnings
    analysed.button(key="reset_zoom_i").click().run()
    assert analysed.session_state["zoom_i"] == "Full view"
    assert not analysed.warning


def test_mr_zoom_lists_large_jumps(analysed):
    go(analysed, "Moving Range Chart")
    analysed.segmented_control(key="zoom_mr").set_value("Zoom to control limits").run()
    warnings = " ".join(w.value for w in analysed.warning)
    assert "outside the zoomed view" in warnings
    assert "SYN-045" in warnings and "SYN-046" in warnings


def test_back_to_overview_from_chart(analysed):
    go(analysed, "Moving Range Chart")
    analysed.button(key="mr_chart_back_overview").click().run()
    assert analysed.session_state["nav"] == "Overview"


def test_reduce_motion_toggle_disables_animation(analysed):
    analysed.sidebar.toggle(key="reduce_motion").set_value(True).run()
    css = " ".join(m.value for m in analysed.markdown)
    assert "animation: none !important" in css and ".hero .art { display: none; }" in css


def test_knowledge_center_lists_eighteen_terms(analysed):
    text = html_text(go(analysed, "Statistical Knowledge Center"))
    assert "(18)" in text and "Key principles" in text
    for abbr in ("QC", "CL_MR", "LCL_MR", "MR-bar", "Frozen limits"):
        assert f"<b>{abbr}</b>" in text


def test_reference_values_are_not_hardcoded_in_the_app():
    files = [ROOT / "app.py", *(ROOT / "src" / "qc_oot_monitor").rglob("*.py")]
    for path in files:
        source = path.read_text(encoding="utf-8")
        for value in ("98.004", "97.696", "98.311", "0.116", "0.377"):
            assert value not in source, f"{value} in {path.name}"


# --- Scientific UI refresh ---------------------------------------------------------------
def test_css_tokens_are_replaced_with_local_patterns():
    at = start()
    css = " ".join(m.value for m in at.markdown if "<style>" in m.value)
    assert "__MOLECULE_PATTERN" not in css
    assert css.count("data:image/svg+xml;base64,") >= 2


def test_hero_uses_local_laboratory_illustration():
    text = html_text(start())
    assert 'class="hero-lab"' in text and "data:image/svg+xml;base64," in text
    assert "Statistical Quality Control" in text


def test_section_headers_use_line_icons_not_emoji(analysed):
    text = html_text(analysed)
    assert 'class="ico ico-dashboard"' in text and 'class="ico ico-alert"' in text
    ui_code = "".join(
        p.read_text(encoding="utf-8") for p in (ROOT / "src/qc_oot_monitor/ui").glob("*.py")
    )
    for emoji in (
        "📊",
        "🍩",
        "🚨",
        "🧭",
        "📂",
        "📏",
        "🩺",
        "📈",
        "📉",
        "🔎",
        "🎓",
        "🧪",
        "✅",
        "⛔",
    ):
        assert emoji not in ui_code
