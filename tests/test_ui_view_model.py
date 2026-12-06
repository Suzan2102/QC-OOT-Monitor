"""Tests for the pure presentation modules: view_model, glossary, assets, theme (Phase 08)."""

import json
import re
from pathlib import Path

import pandas as pd
import pytest

from qc_oot_monitor.analysis import run_analysis
from qc_oot_monitor.detection import STRUCTURED_COLUMNS, classify_point
from qc_oot_monitor.spc import ImrLimits
from qc_oot_monitor.ui import assets, glossary, theme
from qc_oot_monitor.ui import view_model as vm
from test_regression import workbook_from_inputs

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = json.loads((ROOT / "tests/fixtures/regression_qc_oot_demo.json").read_text())


@pytest.fixture(scope="module")
def result():
    return run_analysis(workbook_from_inputs(FIXTURE["inputs"]))


# --- Structured detection fields (no recalculation in the UI) ------------------------------
LIMITS = ImrLimits(30, 98.0, 0.3, 98.0, 99.0, 97.0, 0.3, 1.0, 0.0)


def test_structured_fields_for_combined_deviation():
    f = classify_point(95.5, 1.5, LIMITS)  # below LCL_I 97 by 1.5, MR above 1.0 by 0.5, below LSL
    assert (f.i_limit_name, f.i_limit, f.i_excess) == ("LCL_I", 97.0, 1.5)
    assert (f.mr_limit, f.mr_excess) == (1.0, 0.5)
    assert (f.spec_limit_name, f.spec_limit, f.spec_excess) == ("LSL", 96.0, 0.5)


def test_structured_fields_are_none_for_normal_and_on_limit():
    for result_value, mr in [(98.0, 0.5), (99.0, 1.0)]:  # inside, and exactly on the limits
        f = classify_point(result_value, mr, LIMITS)
        assert all(getattr(f, name) is None for name in STRUCTURED_COLUMNS)


def test_structured_fields_match_explanation_text():
    f = classify_point(99.75, 0.25, LIMITS)
    assert (f.i_limit_name, f.i_excess) == ("UCL_I", 0.75)
    assert "above UCL_I 99.000 by 0.750" in f.explanation


# --- KPIs, filters, alerts -----------------------------------------------------------------
def test_kpis_are_five_with_reference_counts(result):
    kpis = vm.build_kpis(result.counts)
    assert [(k.key, k.count) for k in kpis] == [
        ("NORMAL", 14),
        ("OOT", 5),
        ("OOS", 0),
        ("OOT_AND_OOS", 1),
        ("TOTAL", 20),
    ]
    assert kpis[-1].categories == vm.CATEGORY_ORDER


@pytest.mark.parametrize(("categories", "n"), [(["OOT"], 5), (["NORMAL"], 14), ([], 0), (None, 20)])
def test_filter_by_category(result, categories, n):
    assert len(vm.filter_flags(result.flags, categories)) == n


def test_search_is_plain_text_and_case_insensitive(result):
    assert vm.filter_flags(result.flags, None, "syn-045")["Sample_ID"].tolist() == ["SYN-045"]
    assert vm.filter_flags(result.flags, None, ".*").empty  # not a regular expression


def test_alerts_most_severe_first_then_file_order(result):
    alerts = vm.build_alerts(result.flags)
    assert [a.sample_id for a in alerts] == [
        "SYN-045",
        "SYN-035",
        "SYN-038",
        "SYN-039",
        "SYN-042",
        "SYN-046",
    ]
    assert [a.severity for a in alerts] == ["critical"] + ["warning"] * 5


def test_alert_breaches_come_from_structured_fields(result):
    alert = vm.build_alerts(result.flags)[0]
    row = result.flags.loc[result.flags["Sample_ID"] == "SYN-045"].iloc[0]
    by_source = {b.source: b for b in alert.breaches}
    assert by_source["I chart"].limit_value == row["i_limit"]
    assert by_source["I chart"].excess == row["i_excess"]
    assert by_source["MR chart"].excess == row["mr_excess"]
    assert by_source["Specification"].limit_name == "LSL"
    assert by_source["Specification"].excess == row["spec_excess"]
    assert vm.breach_text(by_source["Specification"]) == "LSL 96.000 (-0.300)"


def test_no_alerts_without_flags():
    assert vm.build_alerts(None) == []


def test_investigation_table_columns(result):
    table = vm.investigation_table(result.flags)
    assert list(table.columns) == [
        "Sample_ID",
        "Date",
        "Result",
        "MR",
        "I signal",
        "MR signal",
        "Spec violation",
        "Classification",
        "Exceeded limits",
        "Reason",
    ]
    assert (table["Exceeded limits"] == "-").sum() == 14


def test_chart_selection_maps_points_and_ignores_limit_lines(result):
    points = [{"x": 1}, {"x": 45}, {"x": 0.5}, {"x": 50.5}, {"x": 45}]
    assert vm.selected_sample_ids(points, result.data) == ["SYN-001", "SYN-045"]


def test_display_rounding_only():
    assert vm.fmt(97.69632) == "97.696" and vm.fmt(None) == "-"


# --- Theme ---------------------------------------------------------------------------------
def test_category_colours_and_labels():
    assert theme.CATEGORY_COLORS == {
        "NORMAL": "#10B981",
        "OOT": "#F59E0B",
        "OOS": "#EF4444",
        "OOT_AND_OOS": "#991B1B",
    }
    assert theme.CATEGORY_LABELS["OOT"] == "OOT only"
    assert theme.CATEGORY_LABELS["OOS"] == "OOS only"


# --- Glossary ------------------------------------------------------------------------------
REQUIRED_TERMS = [
    "SPC",
    "I",
    "MR",
    "CL",
    "UCL",
    "LCL",
    "MR-bar",
    "UCL_MR",
    "LSL",
    "USL",
    "OOT",
    "OOS",
    "Baseline",
    "Monitoring",
    "Frozen limits",
]
HEBREW = re.compile(r"[\u0590-\u05FF]")


@pytest.mark.parametrize("abbr", REQUIRED_TERMS)
def test_every_term_is_bilingual(abbr):
    term = glossary.lookup(abbr)
    assert term.name_en and term.en
    assert HEBREW.search(term.name_he) and HEBREW.search(term.he)


@pytest.mark.parametrize("alias", ["UCL_I", "LCL_I", "CL_MR", "LCL_MR"])
def test_aliases_resolve(alias):
    assert glossary.lookup(alias).abbr in REQUIRED_TERMS


def test_knowledge_topics_are_bilingual():
    assert len(glossary.TOPICS) >= 6
    for topic in glossary.TOPICS:
        assert HEBREW.search(topic.title_he) and HEBREW.search(topic.he)
        assert HEBREW.search(topic.why_he) and topic.why_en


# --- Assets and logo -----------------------------------------------------------------------
def test_placeholder_logo_when_no_brand_file(tmp_path):
    uri, official = assets.logo_uri(tmp_path)
    assert uri.startswith("data:image/svg+xml;base64,") and official is False


def test_local_brand_logo_is_used_when_present(tmp_path):
    brand = tmp_path / "assets" / "brand"
    brand.mkdir(parents=True)
    (brand / "logo.png").write_bytes(b"\x89PNG\r\n\x1a\nfake")
    uri, official = assets.logo_uri(tmp_path)
    assert uri.startswith("data:image/png;base64,") and official is True


def test_brand_folder_is_ignored_by_git():
    assert "assets/brand/" in (ROOT / ".gitignore").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "name", ["logo_placeholder.svg", "flask.svg", "chromatogram.svg", "molecule.svg"]
)
def test_bundled_svgs_are_local_and_safe(name):
    text = (assets.ASSET_DIR / name).read_text(encoding="utf-8")
    assert "<script" not in text and "href=" not in text.replace('xmlns="http://www.w3.org', "")
    assert "prefers-reduced-motion" in text or "animation" not in text


def test_css_has_reduced_motion_and_slow_pulse():
    css = (ROOT / "src/qc_oot_monitor/ui/styles.css").read_text(encoding="utf-8")
    assert "@media (prefers-reduced-motion: reduce)" in css
    assert "animation: glow 3s ease-in-out infinite" in css
    assert "@import" not in css and "url(http" not in css  # no web fonts or CDN


def test_structured_columns_are_in_the_flags_table(result):
    assert set(STRUCTURED_COLUMNS) <= set(result.flags.columns)
    assert isinstance(result.flags, pd.DataFrame)


def test_formulas_in_hebrew_are_isolated_left_to_right():
    for abbr in ("MR", "UCL", "LCL", "MR-bar", "UCL_MR"):
        he = glossary.lookup(abbr).he
        assert "\u2066" in he and "\u2069" in he, abbr
