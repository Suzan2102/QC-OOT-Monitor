"""Plotly I and MR charts built from already-computed results (SPEC §9.2).

No calculations are repeated here: limits come from the frozen `ImrLimits`, monitoring MRs and
categories come from `detection.detect_monitoring`, and baseline MRs from `spc.moving_ranges`.
This module never imports Streamlit. Functions return `plotly.graph_objects.Figure`.

x axis = observation number in file order (1 … n). The dotted vertical line separates
baseline from monitoring. Specification limits are drawn on the I chart only.
Categories use colour **and** marker symbol **and** a text label (never colour alone).
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from qc_oot_monitor import config, spc
from qc_oot_monitor.detection import Category
from qc_oot_monitor.spc import ImrLimits

BASELINE_COLOR = "#546e7a"
LIMIT_COLOR = "#37474f"
SPEC_COLOR = "#8e24aa"
CATEGORY_STYLE: dict[str, tuple[str, str]] = {
    Category.NORMAL.value: ("#2e7d32", "circle"),  # green
    Category.OOT.value: ("#f59e0b", "diamond"),  # amber
    Category.OOS.value: ("#c62828", "square"),  # red
    Category.OOT_AND_OOS.value: ("#c62828", "x"),  # red
}

_HOVER = (
    "<b>%{customdata[0]}</b><br>Date: %{customdata[1]}<br>Result: %{customdata[2]}"
    "<br>MR: %{customdata[3]}<br>Status: %{customdata[4]}<br>%{customdata[5]}<extra></extra>"
)


# --- Helpers -----------------------------------------------------------------------------
def _num(value: float | None) -> str:
    if value is None or pd.isna(value):
        return "n/a"
    return f"{value:.{config.DISPLAY_DECIMALS}f}"


def _date(value: object) -> str:
    return pd.Timestamp(value).strftime("%Y-%m-%d") if value is not None else ""


def _hline(fig: go.Figure, y: float, x_max: int, key: str, label: str, color: str, dash: str):
    """A horizontal limit line drawn as a named trace (shown in the legend and hover)."""
    fig.add_trace(
        go.Scatter(
            x=[0.5, x_max + 0.5],
            y=[y, y],
            mode="lines",
            name=f"{label} {_num(y)}",
            meta=key,
            line={"color": color, "dash": dash, "width": 1.5},
            hovertemplate=f"{label}: {_num(y)}<extra></extra>",
        )
    )


def _separator(fig: go.Figure, n_baseline: int, has_monitoring: bool) -> None:
    if not has_monitoring:
        return
    fig.add_shape(
        type="line",
        x0=n_baseline + 0.5,
        x1=n_baseline + 0.5,
        y0=0,
        y1=1,
        yref="paper",
        line={"color": "#9e9e9e", "dash": "dot", "width": 1},
    )
    fig.add_annotation(
        x=n_baseline + 0.5,
        y=1.02,
        yref="paper",
        text="baseline | monitoring",
        showarrow=False,
        font={"size": 11, "color": "#616161"},
    )


def _layout(fig: go.Figure, title: str, y_title: str) -> go.Figure:
    fig.update_layout(
        title=title,
        xaxis_title="Observation (file order)",
        yaxis_title=y_title,
        hovermode="closest",
        legend={"orientation": "h", "y": -0.25},
        margin={"t": 70},
        template="plotly_white",
    )
    return fig


def _baseline_points(data: pd.DataFrame) -> pd.DataFrame:
    baseline, _ = spc.split_phases(data)
    return baseline


def _category_traces(fig: go.Figure, flags: pd.DataFrame, x: list[int], y: list[float]) -> None:
    """Monitoring points, one trace per category present (colour + symbol + text label)."""
    frame = flags.assign(_x=x, _y=y)
    for category, (color, symbol) in CATEGORY_STYLE.items():
        part = frame.loc[frame["category"] == category]
        if part.empty:
            continue
        labels = ["" if category == Category.NORMAL.value else category] * len(part)
        fig.add_trace(
            go.Scatter(
                x=part["_x"].tolist(),
                y=part["_y"].tolist(),
                mode="markers+text",
                name=f"Monitoring - {category}",
                meta=f"monitoring:{category}",
                text=labels,
                textposition="top center",
                textfont={"size": 10, "color": color},
                marker={"color": color, "symbol": symbol, "size": 10, "line": {"width": 1}},
                customdata=[
                    [
                        r[config.COL_SAMPLE_ID],
                        _date(r[config.COL_DATE]),
                        _num(r[config.COL_RESULT]),
                        _num(r["MR"]),
                        r["category"],
                        r["explanation"].replace(". ", ".<br>"),  # one sentence per line
                    ]
                    for _, r in part.iterrows()
                ],
                hovertemplate=_HOVER,
            )
        )


# --- Public figures ----------------------------------------------------------------------
def build_i_chart(
    data: pd.DataFrame,
    limits: ImrLimits | None,
    flags: pd.DataFrame | None,
    *,
    lsl: float = config.LSL,
    usl: float = config.USL,
) -> go.Figure:
    """Individuals chart: baseline + monitoring points, frozen I limits, and LSL/USL.

    When `limits` is None (gate failed), only the baseline points and the spec lines are drawn.
    """
    baseline = _baseline_points(data)
    nb = len(baseline)
    results = baseline[config.COL_RESULT].astype(float).tolist()
    baseline_mr = [None, *spc.moving_ranges(results).tolist()] if nb else []
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=list(range(1, nb + 1)),
            y=results,
            mode="lines+markers",
            name="Baseline",
            meta="baseline",
            line={"color": BASELINE_COLOR, "width": 1},
            marker={"color": BASELINE_COLOR, "size": 7},
            customdata=[
                [
                    r[config.COL_SAMPLE_ID],
                    _date(r[config.COL_DATE]),
                    _num(float(r[config.COL_RESULT])),
                    _num(mr),
                    "BASELINE",
                    "Baseline point (used to calculate the frozen limits).",
                ]
                for (_, r), mr in zip(baseline.iterrows(), baseline_mr, strict=True)
            ],
            hovertemplate=_HOVER,
        )
    )
    has_monitoring = limits is not None and flags is not None and not flags.empty
    n_total = nb + (len(flags) if has_monitoring else 0)
    if has_monitoring:
        x = list(range(nb + 1, n_total + 1))
        _category_traces(fig, flags, x, flags[config.COL_RESULT].tolist())
    if limits is not None:
        _hline(fig, limits.i_ucl, n_total, "UCL_I", "UCL", LIMIT_COLOR, "dash")
        _hline(fig, limits.i_cl, n_total, "CL_I", "CL", LIMIT_COLOR, "solid")
        _hline(fig, limits.i_lcl, n_total, "LCL_I", "LCL", LIMIT_COLOR, "dash")
    _hline(fig, usl, max(n_total, 1), "USL", "USL", SPEC_COLOR, "dashdot")
    _hline(fig, lsl, max(n_total, 1), "LSL", "LSL", SPEC_COLOR, "dashdot")
    _separator(fig, nb, has_monitoring)
    title = f"I chart - {config.PRODUCT} {config.TEST} ({config.UNIT})"
    if limits is None:
        title += " - baseline only: control limits not established (gate failed)"
    return _layout(fig, title, f"{config.TEST} ({config.UNIT})")


def build_mr_chart(
    data: pd.DataFrame, limits: ImrLimits | None, flags: pd.DataFrame | None
) -> go.Figure:
    """Moving-range chart: baseline and monitoring MRs with CL_MR, UCL_MR and LCL_MR = 0.

    The first baseline point has no MR, so the MR series starts at observation 2.
    No specification lines are drawn here.
    """
    baseline = _baseline_points(data)
    nb = len(baseline)
    results = baseline[config.COL_RESULT].astype(float).tolist()
    mrs = spc.moving_ranges(results).tolist() if nb else []
    fig = go.Figure()
    rows = list(baseline.iterrows())[1:]
    fig.add_trace(
        go.Scatter(
            x=list(range(2, nb + 1)),
            y=mrs,
            mode="lines+markers",
            name="Baseline MR",
            meta="baseline",
            line={"color": BASELINE_COLOR, "width": 1},
            marker={"color": BASELINE_COLOR, "size": 7},
            customdata=[
                [
                    r[config.COL_SAMPLE_ID],
                    _date(r[config.COL_DATE]),
                    _num(float(r[config.COL_RESULT])),
                    _num(mr),
                    "BASELINE",
                    "Baseline moving range.",
                ]
                for (_, r), mr in zip(rows, mrs, strict=True)
            ],
            hovertemplate=_HOVER,
        )
    )
    has_monitoring = limits is not None and flags is not None and not flags.empty
    n_total = nb + (len(flags) if has_monitoring else 0)
    if has_monitoring:
        x = list(range(nb + 1, n_total + 1))
        _category_traces(fig, flags, x, flags["MR"].tolist())
    if limits is not None:
        _hline(fig, limits.mr_ucl, n_total, "UCL_MR", "UCL_MR", LIMIT_COLOR, "dash")
        _hline(fig, limits.mr_cl, n_total, "CL_MR", "CL_MR", LIMIT_COLOR, "solid")
        _hline(fig, limits.mr_lcl, n_total, "LCL_MR", "LCL_MR", LIMIT_COLOR, "dash")
    _separator(fig, nb, has_monitoring)
    title = f"MR chart - {config.PRODUCT} {config.TEST}"
    if limits is None:
        title += " - baseline only: control limits not established (gate failed)"
    return _layout(fig, title, f"Moving range ({config.UNIT})")
