"""Tests for charts.py: traces, limit lines, colours and separation (TEST_PLAN §7)."""

import io
from pathlib import Path

import pytest

from qc_oot_monitor import charts
from qc_oot_monitor.analysis import Stage, run_analysis


@pytest.fixture(scope="module")
def complete():
    import generate_demo_data as gen

    data, _, _ = gen.build_dataset()
    buffer = io.BytesIO()
    data.to_excel(buffer, sheet_name="QC_RESULTS", index=False)
    result = run_analysis(buffer.getvalue())
    assert result.stage is Stage.COMPLETE
    return result


def by_meta(fig):
    return {t.meta: t for t in fig.data}


def test_cht_01_i_chart_has_separate_baseline_and_monitoring_and_all_lines(complete):
    fig = charts.build_i_chart(complete.data, complete.gate.limits, complete.flags)
    traces = by_meta(fig)
    assert {"baseline", "UCL_I", "CL_I", "LCL_I", "LSL", "USL"} <= traces.keys()
    assert list(traces["baseline"].x) == list(range(1, 31))
    monitoring_x = sorted(x for k, t in traces.items() if k.startswith("monitoring") for x in t.x)
    assert monitoring_x == list(range(31, 51))


def test_i_chart_limit_lines_use_frozen_limits_and_spec(complete):
    lim = complete.gate.limits
    traces = by_meta(charts.build_i_chart(complete.data, lim, complete.flags))
    assert list(traces["UCL_I"].y) == [lim.i_ucl, lim.i_ucl]
    assert list(traces["CL_I"].y) == [lim.i_cl, lim.i_cl]
    assert list(traces["LCL_I"].y) == [lim.i_lcl, lim.i_lcl]
    assert list(traces["LSL"].y) == [96.0, 96.0] and list(traces["USL"].y) == [100.0, 100.0]


def test_cht_02_points_are_grouped_and_coloured_by_category(complete):
    traces = by_meta(charts.build_i_chart(complete.data, complete.gate.limits, complete.flags))
    sizes = {k.split(":")[1]: len(t.x) for k, t in traces.items() if k.startswith("monitoring")}
    assert sizes == {"NORMAL": 12, "OOT": 7, "OOT_AND_OOS": 1}
    assert traces["monitoring:NORMAL"].marker.color == "#10B981"  # emerald
    assert traces["monitoring:OOT"].marker.color == "#F59E0B"  # amber
    assert traces["monitoring:OOT_AND_OOS"].marker.color == "#991B1B"  # deep red
    assert set(traces["monitoring:OOT"].text) == {"OOT"}  # text label, not colour only
    # Position 12 (observation 42) is the OOT_AND_OOS point, 95.20
    assert list(traces["monitoring:OOT_AND_OOS"].x) == [42]
    assert list(traces["monitoring:OOT_AND_OOS"].y) == [95.2]


def test_oos_red_and_combined_deep_red_with_distinct_symbols():
    assert charts.CATEGORY_STYLE["OOS"][0] == "#EF4444"
    assert charts.CATEGORY_STYLE["OOT_AND_OOS"][0] == "#991B1B"
    symbols = [style[1] for style in charts.CATEGORY_STYLE.values()]
    assert len(set(symbols)) == 4


def test_cht_03_mr_chart_lines_and_no_spec(complete):
    lim = complete.gate.limits
    traces = by_meta(charts.build_mr_chart(complete.data, lim, complete.flags))
    assert {"baseline", "UCL_MR", "CL_MR", "LCL_MR"} <= traces.keys()
    assert "LSL" not in traces and "USL" not in traces
    assert list(traces["UCL_MR"].y) == [lim.mr_ucl, lim.mr_ucl]
    assert list(traces["LCL_MR"].y) == [0.0, 0.0]
    assert list(traces["baseline"].x) == list(range(2, 31))  # first MR undefined


def test_mr_chart_reuses_detection_mr_values(complete):
    traces = by_meta(charts.build_mr_chart(complete.data, complete.gate.limits, complete.flags))
    plotted = {
        x: y
        for k, t in traces.items()
        if k.startswith("monitoring")
        for x, y in zip(t.x, t.y, strict=True)
    }
    assert [plotted[x] for x in range(31, 51)] == complete.flags["MR"].tolist()


def test_hover_contains_sample_id_and_reason(complete):
    traces = by_meta(charts.build_i_chart(complete.data, complete.gate.limits, complete.flags))
    row = traces["monitoring:OOT_AND_OOS"].customdata[0]
    assert row[0] == "DEMO-P01-S042" and row[4] == "OOT & OOS"
    assert "below LSL" in row[5]
    assert "<br>" in row[5]  # one sentence per line in the tooltip


def test_separator_between_baseline_and_monitoring(complete):
    fig = charts.build_i_chart(complete.data, complete.gate.limits, complete.flags)
    separators = [s.x0 for s in fig.layout.shapes if s.type == "line"]
    assert separators == [30.5]


def test_control_band_spans_frozen_i_limits(complete):
    lim = complete.gate.limits
    fig = charts.build_i_chart(complete.data, lim, complete.flags)
    bands = [s for s in fig.layout.shapes if s.type == "rect"]
    assert [(b.y0, b.y1) for b in bands] == [(lim.i_lcl, lim.i_ucl)]


def test_importing_charts_does_not_load_streamlit():
    import subprocess
    import sys

    src = str(Path(charts.__file__).resolve().parents[1])
    code = f"import sys; sys.path.insert(0, {src!r}); import qc_oot_monitor.charts; "
    code += "print('streamlit' in sys.modules)"
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "False"


def test_gate_failed_draws_baseline_only_without_control_limits(complete):
    fig = charts.build_i_chart(complete.data, None, None)
    keys = set(by_meta(fig))
    assert keys == {"baseline", "LSL", "USL"}
    assert "gate failed" in fig.layout.title.text
    assert set(by_meta(charts.build_mr_chart(complete.data, None, None))) == {"baseline"}


def test_cht_04_charts_module_does_not_import_streamlit():
    source = Path(charts.__file__).read_text(encoding="utf-8")
    assert "import streamlit" not in source and "from streamlit" not in source
