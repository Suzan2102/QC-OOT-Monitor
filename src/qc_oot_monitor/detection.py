"""Independent OOT and OOS flags for monitoring observations (SPEC §8, D-022).

For each monitoring point, using the frozen limits from an accepted baseline:

* ``i_signal``  – result strictly below LCL_I or strictly above UCL_I
* ``mr_signal`` – moving range strictly above UCL_MR (the first MR uses the last baseline result)
* ``oot``       – ``i_signal OR mr_signal``
* ``oos``       – result strictly below LSL or strictly above USL (specification only)

OOT and OOS are computed independently; neither hides the other. The category is
NORMAL, OOT, OOS or OOT_AND_OOS.

Numerical precision: comparisons use full floating-point precision and strict inequalities,
with no tolerance (epsilon) and no rounding before comparing. A value equal to a limit is not
an exceedance. Rounding (``config.DISPLAY_DECIMALS``) is applied only to the explanation text.

Single-point rule only: no Nelson/Western Electric rules, no rolling windows, no AI, and no
automatic quality decision. The explanation states facts; a person decides what to do.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

import pandas as pd

from qc_oot_monitor import config, spc
from qc_oot_monitor.spc import GateResult, ImrLimits

RESULT_COLUMNS: tuple[str, ...] = (
    config.COL_SAMPLE_ID,
    config.COL_DATE,
    config.COL_RESULT,
    "MR",
    "i_signal",
    "mr_signal",
    "oot",
    "oos",
    "category",
    "explanation",
)


class Category(StrEnum):
    NORMAL = "NORMAL"
    OOT = "OOT"
    OOS = "OOS"
    OOT_AND_OOS = "OOT_AND_OOS"


class MonitoringBlockedError(RuntimeError):
    """Raised when detection is requested although the baseline gate did not pass."""


@dataclass(frozen=True)
class PointFlags:
    """Flags and explanation for one monitoring observation."""

    result: float
    mr: float
    i_signal: bool
    mr_signal: bool
    oot: bool
    oos: bool
    category: Category
    explanation: str


# --- Formatting (display only) -----------------------------------------------------------
def _fmt(value: float) -> str:
    return f"{value:.{config.DISPLAY_DECIMALS}f}"


def _fmt_diff(difference: float) -> str:
    """Difference for display. Tiny positive differences are not shown as 0.000."""
    smallest = 10.0**-config.DISPLAY_DECIMALS
    if 0 < difference < smallest / 2:
        return f"<{smallest:.{config.DISPLAY_DECIMALS}f}"
    return _fmt(difference)


def category_for(oot: bool, oos: bool) -> Category:
    """Combine the two independent flags into one category."""
    if oot and oos:
        return Category.OOT_AND_OOS
    if oot:
        return Category.OOT
    if oos:
        return Category.OOS
    return Category.NORMAL


# --- One point ---------------------------------------------------------------------------
def classify_point(
    result: float,
    mr: float,
    limits: ImrLimits,
    *,
    lsl: float = config.LSL,
    usl: float = config.USL,
) -> PointFlags:
    """Flags for one monitoring result and its moving range. Pure and deterministic."""
    result = float(result)
    mr = float(mr)
    parts: list[str] = []

    # I chart (frozen control limits only)
    if result > limits.i_ucl:
        i_signal = True
        parts.append(
            f"Result {_fmt(result)} is above UCL_I {_fmt(limits.i_ucl)} "
            f"by {_fmt_diff(result - limits.i_ucl)}."
        )
    elif result < limits.i_lcl:
        i_signal = True
        parts.append(
            f"Result {_fmt(result)} is below LCL_I {_fmt(limits.i_lcl)} "
            f"by {_fmt_diff(limits.i_lcl - result)}."
        )
    else:
        i_signal = False
        parts.append(
            f"Result {_fmt(result)} is within I limits {_fmt(limits.i_lcl)}-{_fmt(limits.i_ucl)}."
        )

    # MR chart (upper limit only; LCL_MR = 0 and an MR cannot be negative)
    if mr > limits.mr_ucl:
        mr_signal = True
        parts.append(
            f"MR {_fmt(mr)} is above UCL_MR {_fmt(limits.mr_ucl)} "
            f"by {_fmt_diff(mr - limits.mr_ucl)}."
        )
    else:
        mr_signal = False
        parts.append(f"MR {_fmt(mr)} is not above UCL_MR {_fmt(limits.mr_ucl)}.")

    # Specification (independent of the control limits)
    if result < lsl:
        oos = True
        parts.append(
            f"Result is below LSL {lsl:g} {config.UNIT} by {_fmt_diff(lsl - result)} (OOS)."
        )
    elif result > usl:
        oos = True
        parts.append(
            f"Result is above USL {usl:g} {config.UNIT} by {_fmt_diff(result - usl)} (OOS)."
        )
    else:
        oos = False
        parts.append(f"Within specification {lsl:g}-{usl:g} {config.UNIT}.")

    oot = i_signal or mr_signal
    return PointFlags(
        result=result,
        mr=mr,
        i_signal=i_signal,
        mr_signal=mr_signal,
        oot=oot,
        oos=oos,
        category=category_for(oot, oos),
        explanation=" ".join(parts),
    )


# --- All monitoring rows -----------------------------------------------------------------
def detect_monitoring(
    df: pd.DataFrame,
    gate: GateResult,
    *,
    lsl: float = config.LSL,
    usl: float = config.USL,
) -> pd.DataFrame:
    """Flag every monitoring row of validated data, in file order.

    Requires a passed baseline gate (frozen limits). Returns a new DataFrame with
    `RESULT_COLUMNS`; the input is not modified and baseline rows are not flagged.
    """
    if not gate.passed or gate.limits is None:
        failed = ", ".join(c.code for c in gate.failed) or "unknown"
        raise MonitoringBlockedError(
            f"Monitoring is blocked: the baseline gate did not pass (failed: {failed}). "
            "No OOT/OOS flags are produced."
        )
    errors = config.check_spec_config(lsl, usl)
    if errors:
        raise ValueError("Invalid specification: " + " ".join(errors))

    baseline, monitoring = spc.split_phases(df)
    if baseline.empty:
        raise ValueError("No baseline rows: the first monitoring MR cannot be calculated.")
    results = monitoring[config.COL_RESULT].astype(float).tolist()
    mrs = spc.monitoring_moving_ranges(float(baseline[config.COL_RESULT].iloc[-1]), results)

    rows = []
    for (_, row), result, mr in zip(monitoring.iterrows(), results, mrs, strict=True):
        flags = classify_point(result, float(mr), gate.limits, lsl=lsl, usl=usl)
        rows.append(
            {
                config.COL_SAMPLE_ID: row[config.COL_SAMPLE_ID],
                config.COL_DATE: row[config.COL_DATE],
                config.COL_RESULT: flags.result,
                "MR": flags.mr,
                "i_signal": flags.i_signal,
                "mr_signal": flags.mr_signal,
                "oot": flags.oot,
                "oos": flags.oos,
                "category": flags.category.value,  # plain text in the table
                "explanation": flags.explanation,
            }
        )
    return pd.DataFrame(rows, columns=list(RESULT_COLUMNS), index=monitoring.index)
