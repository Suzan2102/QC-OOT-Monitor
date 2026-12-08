"""Plotly figures built from already-computed results (SPEC §9.2; Phase 08 / 08B theme).

No statistics are calculated here: limits come from the frozen `ImrLimits`; monitoring MRs,
flags, categories and the previous observation come from `detection.detect_monitoring`; and
baseline MRs from `spc.moving_ranges`. This module never imports Streamlit.

x axis = observation number in file order (1 ... n). Baseline and monitoring are separated by a
dotted line and by background shading. Specification limits are drawn on the I chart only.
Markers combine colour, symbol and a text label (never colour alone).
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
MR_AXIS_TITLE = "Moving Range (percentage points)"

_FONT = "Segoe UI, Inter, system-ui, Arial, sans-serif"
_I_HOVER = (
    "<b>%{customdata[0]}</b> &nbsp;<span style='color:#94A3B8'>%{customdata[1]}</span>"
    "<br>Result: <b>%{customdata[2]} %</b>  ·  MR: %{customdata[3]}"
    "<br>Signal: <b>%{customdata[4]}</b>  ·  Classification: <b>%{customdata[5]}</b>"
    "<br>%{customdata[6]}<extra></extra>"
)
_MR_HOVER = (
    "<b>%{customdata[0]}</b> &nbsp;<span style='color:#94A3B8'>%{customdata[9]}</span>"
    "<br>Previous: %{customdata[1]} = %{customdata[2]} %"
    "<br>Current: %{customdata[0]} = %{customdata[3]} %"
    "<br>MR = |current − previous| = <b>%{customdata[4]}</b> pp"
    "<br>UCL_MR: %{customdata[5]} pp  ·  MR deviation: %{customdata[6]}"
    "<br>MR signal: <b>%{customdata[7]}</b>  ·  Classification: <b>%{customdata[8]}</b>"
    "<extra></extra>"
)


# --- Helpers -----------------------------------------------------------------------------
def _num(value: float | None) -> str:
    if value is None or pd.isna(value):
        return "n/a"
    return f"{value:.{config.DISPLAY_DECIMALS}f}"


def _date(value: object) -> str:
    return pd.Timestamp(value).strftime("%Y-%m-%d") if value is not None else ""


def _signal_type(row: pd.Series) -> str:
    # Local import keeps charts importable without Streamlit (view_model is pure).
    from qc_oot_monitor.ui.view_model import signal_type

    return signal_type(row)


def _hline(fig: go.Figure, y: float, x_max: int, key: str, label: str, color: str, dash: str):
    """A horizontal limit line (named trace) with its numerical value written beside it."""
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
        text=f" <b>{label}</b> {_num(y)}",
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
        name="control_band",
    )


def _phases(fig: go.Figure, n_baseline: int, n_total: int, has_monitoring: bool) -> None:
    """Background shading for each phase, a dotted separator and phase labels."""
    fig.add_shape(
        type="rect",
        x0=0.5,
        x1=n_baseline + 0.5,
        y0=0,
        y1=1,
        yref="paper",
        fillcolor=theme.BASELINE_PHASE_FILL,
        line={"width": 0},
        layer="below",
        name="phase_baseline",
    )
    if not has_monitoring:
        return
    fig.add_shape(
        type="rect",
        x0=n_baseline + 0.5,
        x1=n_total + 0.5,
        y0=0,
        y1=1,
        yref="paper",
        fillcolor=theme.MONITORING_PHASE_FILL,
        line={"width": 0},
        layer="below",
        name="phase_monitoring",
    )
    fig.add_shape(
        type="line",
        x0=n_baseline + 0.5,
        x1=n_baseline + 0.5,
        y0=0,
        y1=1,
        yref="paper",
        line={"color": "#94A3B8", "dash": "dot", "width": 1.5},
        name="separator",
    )
    for x, text in (
        (n_baseline / 2 + 0.5, "BASELINE"),
        ((n_baseline + n_total) / 2 + 0.5, "MONITORING"),
    ):
        fig.add_annotation(
            x=x,
            y=1.06,
            yref="paper",
            text=text,
            showarrow=False,
            font={"size": 11, "color": theme.SLATE, "family": _FONT},
        )


def _layout(
    fig: go.Figure,
    title: str,
    y_title: str,
    y_range: tuple[float, float] | None,
    uirevision: str | None,
) -> go.Figure:
    fig.update_layout(
        title={"text": title, "font": {"size": 16, "color": theme.NAVY, "family": _FONT}},
        xaxis_title="Observation (file order)",
        yaxis_title=y_title,
        hovermode="closest",
        clickmode="event+select",
        legend={"orientation": "h", "y": -0.24, "font": {"size": 11}},
        margin={"t": 80, "r": 110, "l": 60, "b": 40},
        template="plotly_white",
        font={"family": _FONT, "color": theme.INK},
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="rgba(0,0,0,0)",
        hoverlabel={"bgcolor": theme.NAVY, "font": {"color": "#F8FAFC", "family": _FONT}},
        uirevision=uirevision,
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor="#CBD5E1")
    fig.update_yaxes(gridcolor="#EEF2F6", zeroline=False, linecolor="#CBD5E1")
    if y_range is not None:
        fig.update_yaxes(range=list(y_range), autorange=False)
    return fig


def _baseline_points(data: pd.DataFrame) -> pd.DataFrame:
    baseline, _ = spc.split_phases(data)
    return baseline


def _monitoring_line(fig: go.Figure, x: list[int], y: list[float]) -> None:
    """Subtle line connecting consecutive monitoring observations (chronological order)."""
    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="lines",
            name="Monitoring sequence",
            meta="monitoring_line",
            line={"color": theme.MONITORING_LINE_COLOR, "width": 1.4},
            hoverinfo="skip",
            showlegend=False,
        )
    )


# --- Individuals chart -------------------------------------------------------------------
def _i_baseline_trace(fig: go.Figure, baseline: pd.DataFrame, results: list[float]) -> None:
    mrs = [None, *spc.moving_ranges(results).tolist()] if results else []
    fig.add_trace(
        go.Scatter(
            x=list(range(1, len(results) + 1)),
            y=results,
            mode="lines+markers",
            name="Baseline",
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
                    "Baseline",
                    "Baseline point (used to calculate the frozen limits).",
                ]
                for (_, r), mr in zip(baseline.iterrows(), mrs, strict=True)
            ],
            hovertemplate=_I_HOVER,
        )
    )


def _i_signal_traces(fig: go.Figure, flags: pd.DataFrame, x: list[int]) -> None:
    frame = flags.assign(_x=x, _type=[_signal_type(r) for _, r in flags.iterrows()])
    for kind, (color, symbol) in theme.SIGNAL_TYPE_STYLE.items():
        part = frame.loc[frame["_type"] == kind]
        if part.empty:
            continue
        abnormal = kind != "NORMAL"
        fig.add_trace(
            go.Scatter(
                x=part["_x"].tolist(),
                y=part[config.COL_RESULT].tolist(),
                mode="markers+text",
                name=f"Monitoring - {theme.SIGNAL_TYPE_LABELS[kind]}",
                meta=f"monitoring:{kind}",
                text=[theme.SIGNAL_TYPE_SHORT[kind]] * len(part),
                textposition="top center",
                textfont={"size": 10, "color": color, "family": _FONT},
                marker={
                    "color": color,
                    "symbol": symbol,
                    "size": 13 if abnormal else 9,
                    "line": {
                        "width": 2.5 if kind == "MR_ONLY" else (2 if abnormal else 1),
                        "color": color if kind == "MR_ONLY" else "#FFFFFF",
                    },
                },
                customdata=[
                    [
                        r[config.COL_SAMPLE_ID],
                        _date(r[config.COL_DATE]),
                        _num(r[config.COL_RESULT]),
                        _num(r["MR"]),
                        theme.SIGNAL_TYPE_LABELS[kind],
                        theme.CATEGORY_LABELS[r["category"]],
                        r["explanation"].replace(". ", ".<br>"),
                    ]
                    for _, r in part.iterrows()
                ],
                hovertemplate=_I_HOVER,
            )
        )


def build_i_chart(
    data: pd.DataFrame,
    limits: ImrLimits | None,
    flags: pd.DataFrame | None,
    *,
    lsl: float = config.LSL,
    usl: float = config.USL,
    y_range: tuple[float, float] | None = None,
    uirevision: str | None = None,
) -> go.Figure:
    """Individuals chart: baseline + monitoring points, frozen I limits, and LSL/USL.

    `y_range` only changes the visible window; every observation stays in the figure.
    When `limits` is None (gate failed), only the baseline points and the spec lines are drawn.
    """
    baseline = _baseline_points(data)
    nb = len(baseline)
    results = baseline[config.COL_RESULT].astype(float).tolist()
    fig = go.Figure()
    has_monitoring = limits is not None and flags is not None and not flags.empty
    n_total = nb + (len(flags) if has_monitoring else 0)
    if has_monitoring:
        x = list(range(nb + 1, n_total + 1))
        _monitoring_line(fig, x, flags[config.COL_RESULT].tolist())
    _i_baseline_trace(fig, baseline, results)
    if has_monitoring:
        _i_signal_traces(fig, flags, x)
    if limits is not None:
        _band(fig, limits.i_lcl, limits.i_ucl, n_total)
        _hline(fig, limits.i_ucl, n_total, "UCL_I", "UCL", LIMIT_COLOR, "dash")
        _hline(fig, limits.i_cl, n_total, "CL_I", "CL", theme.CENTER_LINE_COLOR, "solid")
        _hline(fig, limits.i_lcl, n_total, "LCL_I", "LCL", LIMIT_COLOR, "dash")
    _hline(fig, usl, max(n_total, 1), "USL", "USL", SPEC_COLOR, "dot")
    _hline(fig, lsl, max(n_total, 1), "LSL", "LSL", SPEC_COLOR, "dot")
    _phases(fig, nb, n_total, has_monitoring)
    title = f"Individuals (I) chart - {config.PRODUCT} {config.TEST} ({config.UNIT})"
    if limits is None:
        title += " - baseline only: control limits not established (gate failed)"
    return _layout(fig, title, f"{config.TEST} ({config.UNIT})", y_range, uirevision)


# --- Moving range chart ------------------------------------------------------------------
def _mr_baseline_trace(fig: go.Figure, baseline: pd.DataFrame, mrs: list[float], ucl) -> None:
    rows = [r for _, r in baseline.iterrows()]
    fig.add_trace(
        go.Scatter(
            x=list(range(2, len(rows) + 1)),
            y=mrs,
            mode="lines+markers",
            name="Baseline MR",
            meta="baseline",
            line={"color": BASELINE_COLOR, "width": 1.4},
            marker={"color": BASELINE_COLOR, "size": 7, "line": {"width": 1, "color": "#FFFFFF"}},
            customdata=[
                [
                    cur[config.COL_SAMPLE_ID],
                    prev[config.COL_SAMPLE_ID],
                    _num(float(prev[config.COL_RESULT])),
                    _num(float(cur[config.COL_RESULT])),
                    _num(mr),
                    _num(ucl),
                    "-",
                    "baseline",
                    "Baseline",
                    _date(cur[config.COL_DATE]),
                ]
                for prev, cur, mr in zip(rows[:-1], rows[1:], mrs, strict=True)
            ],
            hovertemplate=_MR_HOVER,
        )
    )


def _mr_monitoring_traces(fig: go.Figure, flags: pd.DataFrame, x: list[int], ucl: float) -> None:
    """Monitoring MRs coloured by the actual MR signal (not by the overall classification)."""
    frame = flags.assign(_x=x)
    for has_signal, key, name, color, symbol in (
        (False, "mr:no_signal", "Monitoring MR - within UCL_MR", theme.MR_OK_COLOR, "circle"),
        (True, "mr:signal", "Monitoring MR - MR signal", theme.MR_SIGNAL_COLOR, "diamond"),
    ):
        part = frame.loc[frame["mr_signal"].astype(bool) == has_signal]
        if part.empty:
            continue
        fig.add_trace(
            go.Scatter(
                x=part["_x"].tolist(),
                y=part["MR"].tolist(),
                mode="markers+text",
                name=name,
                meta=key,
                text=["MR" if has_signal else ""] * len(part),
                textposition="top center",
                textfont={"size": 10, "color": color, "family": _FONT},
                marker={
                    "color": color,
                    "symbol": symbol,
                    "size": 13 if has_signal else 9,
                    "line": {"width": 2 if has_signal else 1, "color": "#FFFFFF"},
                },
                customdata=[
                    [
                        r[config.COL_SAMPLE_ID],
                        r["previous_sample_id"],
                        _num(r["previous_result"]),
                        _num(r[config.COL_RESULT]),
                        _num(r["MR"]),
                        _num(ucl),
                        _num(r["mr_excess"]) if has_signal else "none",
                        "yes" if has_signal else "no",
                        theme.CATEGORY_LABELS[r["category"]],
                        _date(r[config.COL_DATE]),
                    ]
                    for _, r in part.iterrows()
                ],
                hovertemplate=_MR_HOVER,
            )
        )


def build_mr_chart(
    data: pd.DataFrame,
    limits: ImrLimits | None,
    flags: pd.DataFrame | None,
    *,
    y_range: tuple[float, float] | None = None,
    uirevision: str | None = None,
) -> go.Figure:
    """Moving-range chart: baseline and monitoring MRs with CL_MR, UCL_MR and LCL_MR = 0.

    The first baseline point has no MR, so the series starts at observation 2. Monitoring
    points are coloured by their actual MR signal. No specification lines are drawn here.
    """
    baseline = _baseline_points(data)
    nb = len(baseline)
    results = baseline[config.COL_RESULT].astype(float).tolist()
    mrs = spc.moving_ranges(results).tolist() if nb else []
    ucl = limits.mr_ucl if limits is not None else None
    fig = go.Figure()
    has_monitoring = limits is not None and flags is not None and not flags.empty
    n_total = nb + (len(flags) if has_monitoring else 0)
    if has_monitoring:
        x = list(range(nb + 1, n_total + 1))
        _monitoring_line(fig, x, flags["MR"].tolist())
    _mr_baseline_trace(fig, baseline, mrs, ucl)
    if has_monitoring:
        _mr_monitoring_traces(fig, flags, x, ucl)
    if limits is not None:
        _band(fig, limits.mr_lcl, limits.mr_ucl, n_total)
        _hline(fig, limits.mr_ucl, n_total, "UCL_MR", "UCL_MR", LIMIT_COLOR, "dash")
        _hline(fig, limits.mr_cl, n_total, "CL_MR", "CL_MR", theme.CENTER_LINE_COLOR, "solid")
        _hline(fig, limits.mr_lcl, n_total, "LCL_MR", "LCL_MR", LIMIT_COLOR, "dash")
    _phases(fig, nb, n_total, has_monitoring)
    title = f"Moving Range (MR) chart - {config.PRODUCT} {config.TEST}"
    if limits is None:
        title += " - baseline only: control limits not established (gate failed)"
    return _layout(fig, title, MR_AXIS_TITLE, y_range, uirevision)


# --- Overview donut ----------------------------------------------------------------------
def build_distribution_donut(shares: list, normal_percent: float) -> go.Figure:
    """Donut of the four categories (counts and percentages from the engine's counts)."""
    fig = go.Figure(
        go.Pie(
            labels=[s.label for s in shares],
            values=[s.count for s in shares],
            marker={"colors": [s.color for s in shares], "line": {"color": "#FFFFFF", "width": 3}},
            hole=0.64,
            sort=False,
            direction="clockwise",
            textinfo="none",
            text=[f"{s.percent:.1f} %" for s in shares],
            hovertemplate="<b>%{label}</b><br>%{value} results · %{text}<extra></extra>",
            meta="distribution",
        )
    )
    fig.add_annotation(
        text=f"<b>{normal_percent:.1f} %</b><br><span style='font-size:11px'>Normal monitoring"
        "<br>results</span>",
        showarrow=False,
        font={"size": 24, "color": theme.NAVY, "family": _FONT},
    )
    fig.update_layout(
        showlegend=False,
        margin={"t": 10, "b": 10, "l": 10, "r": 10},
        height=260,
        paper_bgcolor="rgba(0,0,0,0)",
        font={"family": _FONT},
    )
    return fig


# --- Sample detail visuals ---------------------------------------------------------------
def build_position_indicator(
    result: float,
    limits: ImrLimits,
    *,
    lsl: float = config.LSL,
    usl: float = config.USL,
    color: str = theme.NAVY,
) -> go.Figure:
    """Horizontal scale: the measured result against LSL, LCL, CL, UCL and USL.

    The axis always includes the result, so values outside the specification are never clipped.
    Specification limits are red dotted lines; control limits are teal dashed lines.
    """
    marks = [
        ("LSL", lsl, SPEC_COLOR, "dot"),
        ("LCL", limits.i_lcl, LIMIT_COLOR, "dash"),
        ("CL", limits.i_cl, theme.CENTER_LINE_COLOR, "solid"),
        ("UCL", limits.i_ucl, LIMIT_COLOR, "dash"),
        ("USL", usl, SPEC_COLOR, "dot"),
    ]
    values = [v for _, v, _, _ in marks] + [result]
    span = max(values) - min(values) or 1.0
    low, high = min(values) - 0.08 * span, max(values) + 0.08 * span
    fig = go.Figure()
    fig.add_shape(
        type="rect",
        x0=lsl,
        x1=usl,
        y0=0.15,
        y1=0.85,
        fillcolor="rgba(16,185,129,0.08)",
        line={"width": 0},
        layer="below",
        name="spec_zone",
    )
    fig.add_shape(
        type="rect",
        x0=limits.i_lcl,
        x1=limits.i_ucl,
        y0=0.3,
        y1=0.7,
        fillcolor="rgba(20,184,166,0.18)",
        line={"width": 0},
        layer="below",
        name="control_zone",
    )
    for i, (name, value, line_color, dash) in enumerate(marks):
        fig.add_trace(
            go.Scatter(
                x=[value, value],
                y=[0.05, 0.95],
                mode="lines",
                line={"color": line_color, "dash": dash, "width": 2},
                name=name,
                meta=name,
                hovertemplate=f"<b>{name}</b> {_num(value)}<extra></extra>",
                showlegend=False,
            )
        )
        fig.add_annotation(
            x=value,
            y=1.12 if i % 2 == 0 else -0.12,
            text=f"<b>{name}</b> {_num(value)}",
            showarrow=False,
            font={"size": 10, "color": line_color, "family": _FONT},
        )
    fig.add_trace(
        go.Scatter(
            x=[result],
            y=[0.5],
            mode="markers",
            marker={
                "size": 18,
                "color": color,
                "symbol": "diamond",
                "line": {"width": 2, "color": "#FFFFFF"},
            },
            name="Result",
            meta="result",
            hovertemplate=f"<b>Result</b> {_num(result)} %<extra></extra>",
            showlegend=False,
        )
    )
    fig.update_layout(
        height=170,
        margin={"t": 34, "b": 34, "l": 20, "r": 20},
        xaxis={"range": [low, high], "title": f"{config.TEST} ({config.UNIT})", "showgrid": False},
        yaxis={"visible": False, "range": [-0.3, 1.3]},
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="rgba(0,0,0,0)",
        font={"family": _FONT},
    )
    return fig


def build_mr_comparison(
    previous_id: str, previous: float, current_id: str, current: float, mr: float, ucl_mr: float
) -> go.Figure:
    """Two consecutive results side by side, with the engine's MR value annotated."""
    fig = go.Figure(
        go.Bar(
            x=[f"Previous<br>{previous_id}", f"Current<br>{current_id}"],
            y=[previous, current],
            marker={"color": [theme.BASELINE_COLOR, theme.TEAL]},
            text=[_num(previous), _num(current)],
            textposition="outside",
            meta="mr_comparison",
            hovertemplate="%{x}: %{y:.3f} %<extra></extra>",
        )
    )
    low = min(previous, current)
    high = max(previous, current)
    pad = max(high - low, 0.1)
    fig.add_annotation(
        x=0.5,
        xref="paper",
        y=high + 0.55 * pad,
        text=f"MR = |{_num(current)} − {_num(previous)}| = <b>{_num(mr)}</b> pp "
        f"(UCL_MR {_num(ucl_mr)})",
        showarrow=False,
        font={"size": 12, "color": theme.NAVY, "family": _FONT},
    )
    fig.update_layout(
        height=230,
        margin={"t": 20, "b": 20, "l": 40, "r": 20},
        yaxis={"range": [low - pad, high + 0.8 * pad], "title": f"{config.TEST} ({config.UNIT})"},
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="rgba(0,0,0,0)",
        font={"family": _FONT},
        showlegend=False,
    )
    return fig


def build_limits_illustration() -> go.Figure:
    """Educational illustration with **illustrative** numbers (not the uploaded data)."""
    x = list(range(1, 13))
    y = [98.0, 98.1, 97.9, 98.05, 97.95, 98.1, 97.9, 98.0, 98.7, 98.05, 97.95, 98.0]
    fig = go.Figure()
    fig.add_shape(
        type="rect",
        x0=0.5,
        x1=12.5,
        y0=97.6,
        y1=98.4,
        fillcolor=theme.CONTROL_BAND_COLOR,
        line={"width": 0},
        layer="below",
    )
    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="lines+markers",
            line={"color": theme.BASELINE_COLOR},
            marker={"size": 8, "color": theme.BASELINE_COLOR},
            showlegend=False,
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=[9],
            y=[98.7],
            mode="markers+text",
            text=["OOT, not OOS"],
            textposition="top center",
            marker={"size": 14, "symbol": "diamond", "color": theme.CATEGORY_COLORS["OOT"]},
            showlegend=False,
            hoverinfo="skip",
        )
    )
    for y_value, label, color, dash in (
        (100.0, "USL (specification)", SPEC_COLOR, "dot"),
        (98.4, "UCL (control)", LIMIT_COLOR, "dash"),
        (97.6, "LCL (control)", LIMIT_COLOR, "dash"),
        (96.0, "LSL (specification)", SPEC_COLOR, "dot"),
    ):
        fig.add_hline(
            y=y_value,
            line={"color": color, "dash": dash},
            annotation_text=label,
            annotation_position="right",
        )
    fig.update_layout(
        height=300,
        margin={"t": 20, "b": 30, "l": 40, "r": 150},
        yaxis={"range": [95.6, 100.4], "title": "Purity (%) - illustrative"},
        xaxis={"title": "Observation"},
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="rgba(0,0,0,0)",
        font={"family": _FONT},
    )
    return fig
