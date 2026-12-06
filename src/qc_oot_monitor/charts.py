"""Plotly I and MR charts built from already-computed results (SPEC §9.2, Phase 08 theme).

No calculations are repeated here: limits come from the frozen `ImrLimits`, monitoring MRs and
categories come from `detection.detect_monitoring`, and baseline MRs from `spc.moving_ranges`.
This module never imports Streamlit. Functions return `plotly.graph_objects.Figure`.

x axis = observation number in file order (1 ... n). The dotted vertical line separates
baseline from monitoring. Specification limits are drawn on the I chart only.
Categories use colour **and** marker symbol **and** a text label (never colour alone).
"""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from qc_oot_monitor import config, spc
from qc_oot_monitor.spc import ImrLimits
from qc_oot_monitor.ui import theme

BASELINE_COLOR = theme.BASELINE_COLOR
LIMIT_COLOR = theme.CONTROL_LIMIT_COLOR
SPEC_COLOR = theme.SPEC_LIMIT_COLOR
CATEGORY_STYLE: dict[str, tuple[str, str]] = {
    category: (theme.CATEGORY_COLORS[category], theme.CATEGORY_SYMBOLS[category])
    for category in theme.CATEGORY_COLORS
}

_HOVER = (
    "<b>%{customdata[0]}</b> &nbsp;<span style='color:#94A3B8'>%{customdata[1]}</span>"
    "<br>Result: <b>%{customdata[2]}</b> %  ·  MR: %{customdata[3]}"
    "<br>Status: <b>%{customdata[4]}</b><br>%{customdata[5]}<extra></extra>"
)
_FONT = "Segoe UI, Inter, system-ui, Arial, sans-serif"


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
            line={"color": color, "dash": dash, "width": 2 if key.startswith("CL") else 1.6},
            hovertemplate=f"<b>{label}</b>: {_num(y)}<extra></extra>",
        )
    )
    fig.add_annotation(
        x=1,
        xref="paper",
        xanchor="left",
        y=y,
        text=f" {label}",
        showarrow=False,
        font={"size": 10, "color": color, "family": _FONT},
    )


def _band(fig: go.Figure, low: float, high: float, x_max: int) -> None:
    """Light shading between the lower and upper control limits (visual aid only)."""
    fig.add_shape(
        type="rect",
        x0=0.5,
        x1=x_max + 0.5,
        y0=low,
        y1=high,
        fillcolor=theme.CONTROL_BAND_COLOR,
        line={"width": 0},
        layer="below",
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
        line={"color": "#94A3B8", "dash": "dot", "width": 1.5},
    )
    fig.add_annotation(
        x=n_baseline + 0.5,
        y=1.06,
        yref="paper",
        text="BASELINE  |  MONITORING",
        showarrow=False,
        font={"size": 11, "color": theme.SLATE, "family": _FONT},
    )


def _layout(fig: go.Figure, title: str, y_title: str) -> go.Figure:
    fig.update_layout(
        title={"text": title, "font": {"size": 16, "color": theme.NAVY, "family": _FONT}},
        xaxis_title="Observation (file order)",
        yaxis_title=y_title,
        hovermode="closest",
        clickmode="event+select",
        legend={"orientation": "h", "y": -0.24, "font": {"size": 11}},
        margin={"t": 80, "r": 70, "l": 60, "b": 40},
        template="plotly_white",
        font={"family": _FONT, "color": theme.INK},
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="rgba(0,0,0,0)",
        hoverlabel={"bgcolor": theme.NAVY, "font": {"color": "#F8FAFC", "family": _FONT}},
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor="#CBD5E1")
    fig.update_yaxes(gridcolor="#EEF2F6", zeroline=False, linecolor="#CBD5E1")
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
        abnormal = category != "NORMAL"
        fig.add_trace(
            go.Scatter(
                x=part["_x"].tolist(),
                y=part["_y"].tolist(),
                mode="markers+text",
                name=f"Monitoring - {theme.CATEGORY_LABELS[category]}",
                meta=f"monitoring:{category}",
                text=[theme.CATEGORY_SHORT[category]] * len(part),
                textposition="top center",
                textfont={"size": 10, "color": color, "family": _FONT},
                marker={
                    "color": color,
                    "symbol": symbol,
                    "size": 13 if abnormal else 9,
                    "line": {"width": 2 if abnormal else 1, "color": "#FFFFFF"},
                },
                customdata=[
                    [
                        r[config.COL_SAMPLE_ID],
                        _date(r[config.COL_DATE]),
                        _num(r[config.COL_RESULT]),
                        _num(r["MR"]),
                        theme.CATEGORY_LABELS[category],
                        r["explanation"].replace(". ", ".<br>"),  # one sentence per line
                    ]
                    for _, r in part.iterrows()
                ],
                hovertemplate=_HOVER,
            )
        )


def _baseline_trace(
    fig: go.Figure, rows: list, x: list[int], y: list[float], mrs: list, name: str, note: str
) -> None:
    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="lines+markers",
            name=name,
            meta="baseline",
            line={"color": BASELINE_COLOR, "width": 1.4},
            marker={"color": BASELINE_COLOR, "size": 7, "line": {"width": 1, "color": "#FFFFFF"}},
            customdata=[
                [
                    r[config.COL_SAMPLE_ID],
                    _date(r[config.COL_DATE]),
                    _num(float(r[config.COL_RESULT])),
                    _num(mr),
                    "Baseline",
                    note,
                ]
                for r, mr in zip(rows, mrs, strict=True)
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
    _baseline_trace(
        fig,
        [r for _, r in baseline.iterrows()],
        list(range(1, nb + 1)),
        results,
        baseline_mr,
        "Baseline",
        "Baseline point (used to calculate the frozen limits).",
    )
    has_monitoring = limits is not None and flags is not None and not flags.empty
    n_total = nb + (len(flags) if has_monitoring else 0)
    if has_monitoring:
        x = list(range(nb + 1, n_total + 1))
        _category_traces(fig, flags, x, flags[config.COL_RESULT].tolist())
    if limits is not None:
        _band(fig, limits.i_lcl, limits.i_ucl, n_total)
        _hline(fig, limits.i_ucl, n_total, "UCL_I", "UCL", LIMIT_COLOR, "dash")
        _hline(fig, limits.i_cl, n_total, "CL_I", "CL", theme.CENTER_LINE_COLOR, "solid")
        _hline(fig, limits.i_lcl, n_total, "LCL_I", "LCL", LIMIT_COLOR, "dash")
    _hline(fig, usl, max(n_total, 1), "USL", "USL", SPEC_COLOR, "dot")
    _hline(fig, lsl, max(n_total, 1), "LSL", "LSL", SPEC_COLOR, "dot")
    _separator(fig, nb, has_monitoring)
    title = f"Individuals (I) chart - {config.PRODUCT} {config.TEST} ({config.UNIT})"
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
    _baseline_trace(
        fig,
        [r for _, r in baseline.iterrows()][1:],
        list(range(2, nb + 1)),
        mrs,
        mrs,
        "Baseline MR",
        "Baseline moving range.",
    )
    has_monitoring = limits is not None and flags is not None and not flags.empty
    n_total = nb + (len(flags) if has_monitoring else 0)
    if has_monitoring:
        x = list(range(nb + 1, n_total + 1))
        _category_traces(fig, flags, x, flags["MR"].tolist())
    if limits is not None:
        _band(fig, limits.mr_lcl, limits.mr_ucl, n_total)
        _hline(fig, limits.mr_ucl, n_total, "UCL_MR", "UCL_MR", LIMIT_COLOR, "dash")
        _hline(fig, limits.mr_cl, n_total, "CL_MR", "CL_MR", theme.CENTER_LINE_COLOR, "solid")
        _hline(fig, limits.mr_lcl, n_total, "LCL_MR", "LCL_MR", LIMIT_COLOR, "dash")
    _separator(fig, nb, has_monitoring)
    title = f"Moving Range (MR) chart - {config.PRODUCT} {config.TEST}"
    if limits is None:
        title += " - baseline only: control limits not established (gate failed)"
    return _layout(fig, title, f"Moving range ({config.UNIT})")
