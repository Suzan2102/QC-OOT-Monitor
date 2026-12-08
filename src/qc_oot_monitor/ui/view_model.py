"""Display logic for the dashboard (pure, no Streamlit).

Everything here *reads* results produced by `analysis`/`detection`; nothing is recalculated.
Exceeded limits and deviation magnitudes come from the structured detection fields
(`i_limit`, `i_excess`, `mr_limit`, `mr_excess`, `spec_limit`, `spec_excess`).
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

import pandas as pd

from qc_oot_monitor import config, spc
from qc_oot_monitor.ui import theme

SECTIONS: tuple[str, ...] = (
    "Overview",
    "Data Upload",
    "Baseline & Control Limits",
    "Monitoring Dashboard",
    "Individuals Chart",
    "Moving Range Chart",
    "Deviation Investigation",
    "Statistical Knowledge Center",
    "About the Project",
)
SECTION_ICONS: dict[str, str] = {
    "Overview": ":material/space_dashboard:",
    "Data Upload": ":material/upload_file:",
    "Baseline & Control Limits": ":material/straighten:",
    "Monitoring Dashboard": ":material/monitor_heart:",
    "Individuals Chart": ":material/show_chart:",
    "Moving Range Chart": ":material/stacked_line_chart:",
    "Deviation Investigation": ":material/troubleshoot:",
    "Statistical Knowledge Center": ":material/school:",
    "About the Project": ":material/info:",
}
CATEGORY_ORDER: tuple[str, ...] = ("NORMAL", "OOT", "OOS", "OOT_AND_OOS")
SEVERITY_RANK = {"OOT_AND_OOS": 0, "OOS": 1, "OOT": 2, "NORMAL": 3}


# --- Formatting ----------------------------------------------------------------------------
def fmt(value: object) -> str:
    """Number for display (3 decimals). Calculations are never rounded."""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return "-"
    return f"{float(value):.{config.DISPLAY_DECIMALS}f}"


def fmt_date(value: object) -> str:
    return pd.Timestamp(value).strftime("%Y-%m-%d")


def label(category: str) -> str:
    return theme.CATEGORY_LABELS[category]


# --- KPI cards -----------------------------------------------------------------------------
@dataclass(frozen=True)
class Kpi:
    key: str
    title: str
    count: int
    categories: tuple[str, ...]  # filter applied when the card is clicked
    color: str
    icon: str


def build_kpis(counts: dict[str, int]) -> list[Kpi]:
    """Four mutually exclusive categories plus the total of monitoring samples."""
    icons = {"NORMAL": "check_circle", "OOT": "trending_up", "OOS": "block", "OOT_AND_OOS": "error"}
    kpis = [
        Kpi(c, label(c), counts.get(c, 0), (c,), theme.CATEGORY_COLORS[c], icons[c])
        for c in CATEGORY_ORDER
    ]
    kpis.append(
        Kpi(
            "TOTAL",
            "Total monitoring",
            counts.get("TOTAL", 0),
            CATEGORY_ORDER,
            theme.TEAL,
            "science",
        )
    )
    return kpis


# --- Filtering -----------------------------------------------------------------------------
SIGNAL_FILTER_OPTIONS: tuple[str, ...] = ("Any", "Yes", "No")


def filter_flags(
    flags: pd.DataFrame,
    categories: Iterable[str] | None = None,
    query: str = "",
    *,
    i_signal: str = "Any",
    mr_signal: str = "Any",
    spec_violation: str = "Any",
) -> pd.DataFrame:
    """Rows matching the classification, the three signal filters and the Sample_ID search.

    Signal filters take "Any", "Yes" or "No". The query is plain text (not a regular
    expression), case-insensitive. The input is not modified.
    """
    selected = set(CATEGORY_ORDER if categories is None else categories)
    mask = flags["category"].isin(selected)
    for column, choice in (
        ("i_signal", i_signal),
        ("mr_signal", mr_signal),
        ("oos", spec_violation),
    ):
        if choice not in SIGNAL_FILTER_OPTIONS:
            raise ValueError(f"Unknown filter option: {choice}")
        if choice != "Any":
            mask &= flags[column].astype(bool) == (choice == "Yes")
    text = query.strip().lower()
    if text:
        mask &= flags[config.COL_SAMPLE_ID].astype(str).str.lower().str.contains(text, regex=False)
    return flags.loc[mask]


# --- Alerts --------------------------------------------------------------------------------
@dataclass(frozen=True)
class Breach:
    """One exceeded limit, read from the structured detection fields."""

    source: str  # "I chart", "MR chart" or "Specification"
    measured_name: str  # "Result" or "MR"
    measured: float
    limit_name: str
    limit_value: float
    excess: float
    direction: str  # "above" or "below"


@dataclass(frozen=True)
class Alert:
    sample_id: str
    date: str
    result: float
    mr: float
    category: str
    title: str
    severity: str  # "critical" (OOS, OOT & OOS) or "warning" (OOT only)
    color: str
    breaches: tuple[Breach, ...]
    explanation: str
    i_signal: bool = False
    mr_signal: bool = False
    oos: bool = False
    signal_type: str = "NORMAL"


def _present(value: object) -> bool:
    return value is not None and not (isinstance(value, float) and pd.isna(value))


def breaches_for(row: pd.Series | dict) -> tuple[Breach, ...]:
    """Exceeded limits of one detection row (empty for NORMAL)."""
    items: list[Breach] = []
    result, mr = float(row[config.COL_RESULT]), float(row["MR"])
    if _present(row["i_limit"]):
        name = str(row["i_limit_name"])
        direction = "above" if name.startswith("U") else "below"
        items.append(
            Breach(
                "I chart",
                "Result",
                result,
                name,
                float(row["i_limit"]),
                float(row["i_excess"]),
                direction,
            )
        )
    if _present(row["mr_limit"]):
        items.append(
            Breach(
                "MR chart",
                "MR",
                mr,
                "UCL_MR",
                float(row["mr_limit"]),
                float(row["mr_excess"]),
                "above",
            )
        )
    if _present(row["spec_limit"]):
        name = str(row["spec_limit_name"])
        direction = "above" if name == "USL" else "below"
        items.append(
            Breach(
                "Specification",
                "Result",
                result,
                name,
                float(row["spec_limit"]),
                float(row["spec_excess"]),
                direction,
            )
        )
    return tuple(items)


def build_alerts(flags: pd.DataFrame | None) -> list[Alert]:
    """Alert cards for every non-NORMAL row: most severe first, then file order."""
    if flags is None:
        return []
    alerts: list[Alert] = []
    for _, row in flags.iterrows():
        category = str(row["category"])
        if category == "NORMAL":
            continue
        alerts.append(
            Alert(
                sample_id=str(row[config.COL_SAMPLE_ID]),
                date=fmt_date(row[config.COL_DATE]),
                result=float(row[config.COL_RESULT]),
                mr=float(row["MR"]),
                category=category,
                title=label(category),
                severity="warning" if category == "OOT" else "critical",
                color=theme.CATEGORY_COLORS[category],
                breaches=breaches_for(row),
                explanation=str(row["explanation"]),
                i_signal=bool(row["i_signal"]),
                mr_signal=bool(row["mr_signal"]),
                oos=bool(row["oos"]),
                signal_type=signal_type(row),
            )
        )
    # sorted() is stable, so file order is kept inside the same severity
    return sorted(alerts, key=lambda a: SEVERITY_RANK[a.category])


def breach_text(breach: Breach) -> str:
    sign = "+" if breach.direction == "above" else "-"
    return f"{breach.limit_name} {fmt(breach.limit_value)} ({sign}{fmt(breach.excess)})"


def breach_summary(breach: Breach) -> str:
    """Short evidence line, e.g. 'Result 95.000 ▼ below LCL_I 97.000 by 2.000 pp'."""
    return (
        f"{breach.measured_name} {fmt(breach.measured)} {direction_arrow(breach.direction)} "
        f"{breach.direction} {breach.limit_name} {fmt(breach.limit_value)} "
        f"by {fmt(breach.excess)} pp"
    )


# --- Tables --------------------------------------------------------------------------------
def investigation_table(flags: pd.DataFrame) -> pd.DataFrame:
    """Display table: signals, classification, exceeded limits and reason for each row."""
    rows = []
    for _, row in flags.iterrows():
        breaches = breaches_for(row)
        rows.append(
            {
                "Sample_ID": row[config.COL_SAMPLE_ID],
                "Date": fmt_date(row[config.COL_DATE]),
                "Result": float(row[config.COL_RESULT]),
                "MR": float(row["MR"]),
                "I signal": bool(row["i_signal"]),
                "MR signal": bool(row["mr_signal"]),
                "Spec violation": bool(row["oos"]),
                "Classification": label(str(row["category"])),
                "Exceeded limits": "; ".join(breach_text(b) for b in breaches) or "-",
                "Reason": row["explanation"],
            }
        )
    columns = [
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
    return pd.DataFrame(rows, columns=columns)


# --- Chart selection -----------------------------------------------------------------------
def observation_ids(data: pd.DataFrame) -> dict[int, str]:
    """Observation number used on the chart x axis (1 ... n, file order) -> Sample_ID."""
    baseline, monitoring = spc.split_phases(data)
    ordered = [*baseline[config.COL_SAMPLE_ID].tolist(), *monitoring[config.COL_SAMPLE_ID].tolist()]
    return {i: str(sample_id) for i, sample_id in enumerate(ordered, start=1)}


def selected_sample_ids(points: Iterable[dict], data: pd.DataFrame) -> list[str]:
    """Sample_IDs of points selected on a chart (limit lines are ignored)."""
    ids = observation_ids(data)
    found: list[str] = []
    for point in points:
        x = point.get("x")
        if isinstance(x, int | float) and float(x).is_integer() and int(x) in ids:
            sample_id = ids[int(x)]
            if sample_id not in found:
                found.append(sample_id)
    return found


# --- Signal types, status and distribution (Phase 08B) -----------------------------------
SIGNAL_TYPE_ORDER: tuple[str, ...] = (
    "NORMAL",
    "I_ONLY",
    "MR_ONLY",
    "I_AND_MR",
    "OOS_ONLY",
    "OOT_AND_OOS",
)


def signal_type(row: pd.Series | dict) -> str:
    """Display-only refinement of the existing flags (no new statistics)."""
    i_sig, mr_sig, oos = bool(row["i_signal"]), bool(row["mr_signal"]), bool(row["oos"])
    if oos:
        return "OOT_AND_OOS" if (i_sig or mr_sig) else "OOS_ONLY"
    if i_sig and mr_sig:
        return "I_AND_MR"
    if i_sig:
        return "I_ONLY"
    if mr_sig:
        return "MR_ONLY"
    return "NORMAL"


@dataclass(frozen=True)
class Status:
    code: str  # "NO_DEVIATIONS", "STATISTICAL_SIGNALS" or "SPEC_DEVIATION"
    text: str
    level: str  # "ok", "warning" or "critical"


def monitoring_status(counts: dict[str, int]) -> Status:
    """Overall indicator, derived only from the existing category counts."""
    if counts.get("OOS", 0) + counts.get("OOT_AND_OOS", 0) > 0:
        return Status(
            "SPEC_DEVIATION", "SPECIFICATION DEVIATION — INVESTIGATION REQUIRED", "critical"
        )
    if counts.get("OOT", 0) > 0:
        return Status("STATISTICAL_SIGNALS", "STATISTICAL SIGNALS DETECTED", "warning")
    return Status("NO_DEVIATIONS", "NO DEVIATIONS DETECTED", "ok")


@dataclass(frozen=True)
class Share:
    category: str
    label: str
    count: int
    percent: float
    color: str


def distribution(counts: dict[str, int]) -> list[Share]:
    """Count and percentage of monitoring results per category (sums to 100 %)."""
    total = counts.get("TOTAL", 0)
    return [
        Share(
            c,
            label(c),
            counts.get(c, 0),
            (100.0 * counts.get(c, 0) / total) if total else 0.0,
            theme.CATEGORY_COLORS[c],
        )
        for c in CATEGORY_ORDER
    ]


def direction_arrow(direction: str) -> str:
    return "▲" if direction == "above" else "▼"


# --- Chart zoom (display range only; observations are never removed) ---------------------
ZOOM_FULL = "Full view"
ZOOM_LIMITS = "Zoom to control limits"
ZOOM_OPTIONS: tuple[str, ...] = (ZOOM_FULL, ZOOM_LIMITS)


def zoom_range(low: float, high: float, margin: float = 0.35) -> tuple[float, float]:
    """A y-axis window around two limits, widened by `margin` x their distance."""
    span = high - low
    return (low - margin * span, high + margin * span)


def outside_view(points: Iterable[tuple[str, float]], window: tuple[float, float]) -> list:
    """(Sample_ID, value) pairs hidden by the zoom window. Nothing is deleted."""
    low, high = window
    return [(sid, value) for sid, value in points if value < low or value > high]


def mr_zoom_range(ucl_mr: float) -> tuple[float, float]:
    """MR-chart window from just below 0 to a little above UCL_MR."""
    return (-0.05 * ucl_mr, 1.4 * ucl_mr)
