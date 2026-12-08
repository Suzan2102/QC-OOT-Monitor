"""Tests for charts.py (TEST_PLAN §7, Phase 08B): traces, limits, signal types, zoom, details."""

import json
from pathlib import Path

import pytest

from qc_oot_monitor import charts
from qc_oot_monitor.analysis import Stage, run_analysis
from qc_oot_monitor.ui import theme
from qc_oot_monitor.ui import view_model as vm
from test_regression import workbook_from_inputs

ROOT = Path(__file__).resolve().parents[1]
INPUTS = json.loads((ROOT / "tests/fixtures/regression_qc_oot_demo.json").read_text())["inputs"]


@pytest.fixture(scope="module")
def complete():
    result = run_analysis(workbook_from_inputs(INPUTS))
    assert result.stage is Stage.COMPLETE
    return result


def by_meta(fig):
    return {t.meta: t for t in fig.data}


def i_chart(result, **kwargs):
    return charts.build_i_chart(result.data, result.gate.limits, result.flags, **kwargs)


def mr_chart(result, **kwargs):
    return charts.build_mr_chart(result.data, result.gate.limits, result.flags, **kwargs)


# --- Individuals chart ---------------------------------------------------------------------
def test_i_chart_has_baseline_monitoring_and_all_limit_lines(complete):
    traces = by_meta(i_chart(complete))
    assert {"baseline", "monitoring_line", "UCL_I", "CL_I", "LCL_I", "LSL", "USL"} <= traces.keys()
    assert list(traces["baseline"].x) == list(range(1, 31))
    points = sorted(x for k, t in traces.items() if k.startswith("monitoring:") for x in t.x)
    assert points == list(range(31, 51))


def test_monitoring_line_connects_all_points_in_order(complete):
    line = by_meta(i_chart(complete))["monitoring_line"]
    assert list(line.x) == list(range(31, 51))
    assert list(line.y) == complete.flags["Result"].tolist()


def test_limit_lines_use_frozen_limits_and_show_values(complete):
    lim = complete.gate.limits
    fig = i_chart(complete)
    traces = by_meta(fig)
    assert list(traces["UCL_I"].y) == [lim.i_ucl, lim.i_ucl]
    assert list(traces["LCL_I"].y) == [lim.i_lcl, lim.i_lcl]
    labels = " ".join(a.text for a in fig.layout.annotations)
    for text in (f"UCL</b> {lim.i_ucl:.3f}", f"CL</b> {lim.i_cl:.3f}", f"LCL</b> {lim.i_lcl:.3f}"):
        assert text in labels
    assert "LSL</b> 96.000" in labels and "USL</b> 100.000" in labels


def test_points_are_grouped_by_signal_type_from_existing_flags(complete):
    traces = by_meta(i_chart(complete))
    expected: dict[str, int] = {}
    for _, row in complete.flags.iterrows():
        kind = vm.signal_type(row)
        expected[kind] = expected.get(kind, 0) + 1
    actual = {k.split(":")[1]: len(t.x) for k, t in traces.items() if k.startswith("monitoring:")}
    assert actual == expected
    # Reference dataset: 14 normal, 2 I+MR, 3 MR-only, 1 OOT & OOS
    assert actual == {"NORMAL": 14, "I_AND_MR": 2, "MR_ONLY": 3, "OOT_AND_OOS": 1}


def test_mr_only_points_are_labelled_and_inside_i_limits(complete):
    lim = complete.gate.limits
    trace = by_meta(i_chart(complete))["monitoring:MR_ONLY"]
    assert set(trace.text) == {"MR only"}
    assert trace.marker.symbol == "circle-open"
    assert all(lim.i_lcl <= y <= lim.i_ucl for y in trace.y)  # never drawn as an I signal


def test_signal_styles_are_distinct():
    symbols = [s for _, s in theme.SIGNAL_TYPE_STYLE.values()]
    assert len(set(symbols)) == 6
    assert theme.SIGNAL_TYPE_STYLE["OOS_ONLY"][0] == "#EF4444"
    assert theme.SIGNAL_TYPE_STYLE["OOT_AND_OOS"][0] == "#991B1B"


def test_phase_shading_separator_and_control_band(complete):
    lim = complete.gate.limits
    shapes = {s.name: s for s in i_chart(complete).layout.shapes}
    assert (shapes["phase_baseline"].x0, shapes["phase_baseline"].x1) == (0.5, 30.5)
    assert (shapes["phase_monitoring"].x0, shapes["phase_monitoring"].x1) == (30.5, 50.5)
    assert shapes["separator"].x0 == 30.5
    assert (shapes["control_band"].y0, shapes["control_band"].y1) == (lim.i_lcl, lim.i_ucl)


def test_hover_contains_sample_signal_classification_and_reason(complete):
    row = by_meta(i_chart(complete))["monitoring:OOT_AND_OOS"].customdata[0]
    assert row[0] == "SYN-045" and row[4] == "OOT & OOS" and row[5] == "OOT & OOS"
    assert "below LSL" in row[6] and "<br>" in row[6]


def test_zoom_changes_only_the_visible_range(complete):
    full = i_chart(complete)
    window = vm.zoom_range(complete.gate.limits.i_lcl, complete.gate.limits.i_ucl)
    zoomed = i_chart(complete, y_range=window)
    assert tuple(zoomed.layout.yaxis.range) == window
    assert sum(len(t.x) for t in zoomed.data) == sum(len(t.x) for t in full.data)


def test_gate_failed_draws_baseline_only(complete):
    fig = charts.build_i_chart(complete.data, None, None)
    assert set(by_meta(fig)) == {"baseline", "LSL", "USL"}
    assert "gate failed" in fig.layout.title.text
    assert set(by_meta(charts.build_mr_chart(complete.data, None, None))) == {"baseline"}


# --- Moving range chart --------------------------------------------------------------------
def test_mr_chart_lines_axis_and_no_spec(complete):
    lim = complete.gate.limits
    fig = mr_chart(complete)
    traces = by_meta(fig)
    assert {"baseline", "monitoring_line", "UCL_MR", "CL_MR", "LCL_MR"} <= traces.keys()
    assert "LSL" not in traces and "USL" not in traces
    assert list(traces["UCL_MR"].y) == [lim.mr_ucl, lim.mr_ucl]
    assert list(traces["baseline"].x) == list(range(2, 31))  # first MR undefined
    assert fig.layout.yaxis.title.text == "Moving Range (percentage points)"
    assert f"UCL_MR</b> {lim.mr_ucl:.3f}" in " ".join(a.text for a in fig.layout.annotations)


def test_mr_points_coloured_by_actual_mr_signal(complete):
    traces = by_meta(mr_chart(complete))
    signal_ids = {row[0] for row in traces["mr:signal"].customdata}
    expected = set(complete.flags.loc[complete.flags["mr_signal"], "Sample_ID"])
    assert signal_ids == expected
    assert all(y > complete.gate.limits.mr_ucl for y in traces["mr:signal"].y)
    assert all(y <= complete.gate.limits.mr_ucl for y in traces["mr:no_signal"].y)


def test_mr_values_come_from_detection(complete):
    traces = by_meta(mr_chart(complete))
    plotted = {
        x: y
        for key in ("mr:signal", "mr:no_signal")
        for x, y in zip(traces[key].x, traces[key].y, strict=True)
    }
    assert [plotted[x] for x in range(31, 51)] == complete.flags["MR"].tolist()


def test_mr_hover_shows_previous_and_current(complete):
    rows = {r[0]: r for r in by_meta(mr_chart(complete))["mr:signal"].customdata}
    row = rows["SYN-046"]  # previous is SYN-045 (95.700), current 98.020
    assert row[1] == "SYN-045" and row[2] == "95.700" and row[3] == "98.020"
    assert row[4] == "2.320" and row[7] == "yes" and row[8] == "OOT only"


def test_first_monitoring_mr_uses_last_baseline(complete):
    first = complete.flags.iloc[0]
    baseline_last = complete.data.loc[complete.data["Phase"] == "baseline"].iloc[-1]
    assert first["previous_sample_id"] == baseline_last["Sample_ID"]
    assert first["previous_result"] == float(baseline_last["Result"])


# --- Overview and detail figures ---------------------------------------------------------
def test_donut_uses_engine_counts(complete):
    shares = vm.distribution(complete.counts)
    fig = charts.build_distribution_donut(shares, shares[0].percent)
    pie = fig.data[0]
    assert list(pie.values) == [14, 5, 0, 1]
    assert "70.0 %" in fig.layout.annotations[0].text


@pytest.mark.parametrize("value", [95.7, 98.0, 101.5])
def test_position_indicator_never_clips_the_result(complete, value):
    fig = charts.build_position_indicator(value, complete.gate.limits)
    low, high = fig.layout.xaxis.range
    assert low < value < high and low < 96.0 and high > 100.0
    marks = by_meta(fig)
    assert marks["result"].x[0] == value
    assert marks["UCL"].x[0] == complete.gate.limits.i_ucl
    assert marks["LSL"].line.dash == "dot" and marks["UCL"].line.dash == "dash"


def test_mr_comparison_annotates_engine_mr():
    fig = charts.build_mr_comparison("SYN-045", 95.7, "SYN-046", 98.02, 2.32, 0.377)
    assert list(fig.data[0].y) == [95.7, 98.02]
    assert "MR = |98.020 − 95.700| = <b>2.320</b> pp" in fig.layout.annotations[0].text


def test_charts_module_does_not_import_streamlit():
    import subprocess
    import sys

    src = str(Path(charts.__file__).resolve().parents[1])
    code = f"import sys; sys.path.insert(0, {src!r}); import qc_oot_monitor.charts; "
    code += "print('streamlit' in sys.modules)"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "False"
