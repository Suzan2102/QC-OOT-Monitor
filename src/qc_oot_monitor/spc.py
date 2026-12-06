"""I-MR calculations and the baseline acceptance gate (SPEC §6–7).

Two levels, kept separate on purpose:

* **Formulas** (`moving_ranges`, `compute_imr_limits`, `monitoring_moving_ranges`):
  pure arithmetic with no business policy (no "minimum 30" rule, no specification).
* **Policy** (`evaluate_baseline_gate`, `evaluate_baseline`): the gate G1–G5 that decides
  whether the baseline is accepted. Limits are released (frozen) **only** when every
  condition passes.

Rules: full floating-point precision (round only for display), no sorting, no deleting or
changing of points, and control limits are never clamped to the specification.
The input data is expected to have passed `validation.validate()` first.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

import numpy as np
import pandas as pd

from qc_oot_monitor import config


# --- Data types --------------------------------------------------------------------------
@dataclass(frozen=True)
class ImrLimits:
    """Frozen I-MR limits calculated from baseline values only. Cannot be changed."""

    n: int
    mean: float
    mr_bar: float
    i_cl: float
    i_ucl: float
    i_lcl: float
    mr_cl: float
    mr_ucl: float
    mr_lcl: float


class Status(StrEnum):
    PASS = "PASS"
    FAIL = "FAIL"
    NOT_EVALUATED = "NOT_EVALUATED"


@dataclass(frozen=True)
class GateCondition:
    """Result of one gate condition (G1–G5). `sample_ids` are the points involved."""

    code: str
    name: str
    status: Status
    message: str
    sample_ids: tuple[str, ...] = ()


@dataclass(frozen=True)
class GateResult:
    """The baseline gate outcome. `limits` is set only when every condition passed."""

    conditions: tuple[GateCondition, ...]
    limits: ImrLimits | None

    def __post_init__(self) -> None:
        if (self.limits is not None) != self.passed:
            raise ValueError("Limits must be present if and only if the gate passed.")

    @property
    def passed(self) -> bool:
        return all(c.status is Status.PASS for c in self.conditions)

    @property
    def failed(self) -> tuple[GateCondition, ...]:
        return tuple(c for c in self.conditions if c.status is Status.FAIL)


# --- Formulas (no policy) ----------------------------------------------------------------
def _as_values(values: Sequence[float] | np.ndarray | pd.Series) -> np.ndarray:
    """A new 1-D float array (the caller's data is never touched). Rejects NaN and inf."""
    array = np.array(values, dtype=float)
    if array.ndim != 1:
        raise ValueError("Values must be a one-dimensional sequence.")
    if not np.isfinite(array).all():
        raise ValueError("Values must be finite numbers (no NaN or infinity).")
    return array


def moving_ranges(values: Sequence[float] | np.ndarray | pd.Series) -> np.ndarray:
    """MR_i = |x_i − x_(i−1)| for i = 2…n. Returns n − 1 values (the first MR is undefined)."""
    return np.abs(np.diff(_as_values(values)))


def compute_imr_limits(values: Sequence[float] | np.ndarray | pd.Series) -> ImrLimits:
    """I-MR limits from the given values (formulas only, no minimum-30 policy).

    mean = Σx/n,  MR̄ = Σ MR_i/(n − 1),  I: mean ± 2.66·MR̄,  MR: UCL = 3.267·MR̄, LCL = 0.
    Requires at least 2 values. Limits are not clamped to the specification or to 0–100.
    """
    x = _as_values(values)
    if x.size < 2:
        raise ValueError(f"At least 2 values are needed to compute a moving range, got {x.size}.")
    mean = float(np.mean(x))
    mr_bar = float(np.mean(moving_ranges(x)))
    return ImrLimits(
        n=int(x.size),
        mean=mean,
        mr_bar=mr_bar,
        i_cl=mean,
        i_ucl=mean + config.I_FACTOR * mr_bar,
        i_lcl=mean - config.I_FACTOR * mr_bar,
        mr_cl=mr_bar,
        mr_ucl=config.MR_FACTOR * mr_bar,
        mr_lcl=0.0,
    )


def monitoring_moving_ranges(
    last_baseline: float, monitoring: Sequence[float] | np.ndarray | pd.Series
) -> np.ndarray:
    """MRs of the monitoring points. The first one uses the last baseline result.

    This function neither takes nor returns limits, so monitoring cannot change them.
    """
    series = np.concatenate([_as_values([last_baseline]), _as_values(monitoring)])
    return moving_ranges(series)


# --- Policy: the baseline acceptance gate ------------------------------------------------
def _show(value: float) -> str:
    """Round for display in messages only (calculations keep full precision)."""
    return f"{value:.{config.DISPLAY_DECIMALS}f}"


def _ids_where(mask: np.ndarray, sample_ids: Sequence[str]) -> tuple[str, ...]:
    return tuple(str(sample_ids[i]) for i in np.flatnonzero(mask))


def _not_evaluated(code: str, name: str, reason: str) -> GateCondition:
    return GateCondition(code, name, Status.NOT_EVALUATED, f"Not evaluated: {reason}")


def evaluate_baseline_gate(
    values: Sequence[float] | np.ndarray | pd.Series,
    sample_ids: Sequence[str] | None = None,
    *,
    lsl: float = config.LSL,
    usl: float = config.USL,
    min_n: int = config.MIN_BASELINE,
) -> GateResult:
    """Check G1–G5 on the baseline (SPEC §6). Reports every condition; removes nothing.

    A value exactly on a limit counts as within the limit.
    """
    errors = config.check_spec_config(lsl, usl, min_n, config.MIN_MONITORING)
    if errors:
        raise ValueError("Invalid gate configuration: " + " ".join(errors))
    x = _as_values(values)
    n = int(x.size)
    ids = [f"#{i + 1}" for i in range(n)] if sample_ids is None else [str(s) for s in sample_ids]
    if len(ids) != n:
        raise ValueError(f"Got {n} values but {len(ids)} sample IDs.")

    conditions: list[GateCondition] = []

    # G1 – enough data
    if n >= min_n:
        conditions.append(GateCondition("G1", "Enough data", Status.PASS, f"n = {n} >= {min_n}."))
    else:
        conditions.append(
            GateCondition(
                "G1",
                "Enough data",
                Status.FAIL,
                f"Only {n} baseline observations; at least {min_n} are required.",
            )
        )

    # G2 – within specification
    if n == 0:
        conditions.append(_not_evaluated("G2", "Within specification", "no baseline values."))
    else:
        outside = (x < lsl) | (x > usl)
        if outside.any():
            conditions.append(
                GateCondition(
                    "G2",
                    "Within specification",
                    Status.FAIL,
                    f"{int(outside.sum())} baseline result(s) outside the specification "
                    f"{lsl:g}-{usl:g} {config.UNIT} (OOS in the baseline).",
                    _ids_where(outside, ids),
                )
            )
        else:
            conditions.append(
                GateCondition(
                    "G2",
                    "Within specification",
                    Status.PASS,
                    f"All results within {lsl:g}-{usl:g} {config.UNIT}.",
                )
            )

    # G3 – positive variation (needs at least one moving range)
    if n < 2:
        conditions.append(
            GateCondition(
                "G3",
                "Positive variation",
                Status.FAIL,
                f"At least 2 baseline values are needed to compute MR-bar, got {n}.",
            )
        )
        limits = None
    else:
        limits = compute_imr_limits(x)
        if limits.mr_bar > 0:
            conditions.append(
                GateCondition(
                    "G3", "Positive variation", Status.PASS, f"MR-bar = {_show(limits.mr_bar)}."
                )
            )
        else:
            conditions.append(
                GateCondition(
                    "G3",
                    "Positive variation",
                    Status.FAIL,
                    "MR-bar = 0: all consecutive baseline results are identical, so control "
                    "limits cannot be calculated.",
                )
            )
            limits = None

    if limits is None:
        reason = "control limits could not be calculated (G3 failed)."
        conditions.append(_not_evaluated("G4", "I chart in control", reason))
        conditions.append(_not_evaluated("G5", "MR chart in control", reason))
        return GateResult(tuple(conditions), None)

    # G4 – every baseline I point within the I limits
    out_i = (x < limits.i_lcl) | (x > limits.i_ucl)
    if out_i.any():
        conditions.append(
            GateCondition(
                "G4",
                "I chart in control",
                Status.FAIL,
                f"{int(out_i.sum())} baseline point(s) outside the I limits "
                f"{_show(limits.i_lcl)} to {_show(limits.i_ucl)}.",
                _ids_where(out_i, ids),
            )
        )
    else:
        conditions.append(
            GateCondition("G4", "I chart in control", Status.PASS, "All points within I limits.")
        )

    # G5 – every baseline MR ≤ UCL_MR. MR_i belongs to point i (and compares it to point i − 1).
    mrs = moving_ranges(x)
    high_mr = np.concatenate([[False], mrs > limits.mr_ucl])
    if high_mr.any():
        conditions.append(
            GateCondition(
                "G5",
                "MR chart in control",
                Status.FAIL,
                f"{int(high_mr.sum())} baseline moving range(s) above "
                f"UCL_MR {_show(limits.mr_ucl)} "
                "(the listed sample is the second point of each jump).",
                _ids_where(high_mr, ids),
            )
        )
    else:
        conditions.append(
            GateCondition("G5", "MR chart in control", Status.PASS, "All MRs <= UCL_MR.")
        )

    passed = all(c.status is Status.PASS for c in conditions)
    return GateResult(tuple(conditions), limits if passed else None)


# --- Working with validated data ---------------------------------------------------------
def split_phases(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Baseline and monitoring rows, in file order (no sorting). The input is not modified."""
    phase = df[config.COL_PHASE]
    baseline = df.loc[phase == config.PHASE_BASELINE].copy()
    monitoring = df.loc[phase == config.PHASE_MONITORING].copy()
    return baseline, monitoring


def evaluate_baseline(
    df: pd.DataFrame,
    *,
    lsl: float = config.LSL,
    usl: float = config.USL,
    min_n: int = config.MIN_BASELINE,
) -> GateResult:
    """Run the gate on the baseline rows of validated data. Monitoring rows are ignored."""
    baseline, _ = split_phases(df)
    return evaluate_baseline_gate(
        baseline[config.COL_RESULT].tolist(),
        baseline[config.COL_SAMPLE_ID].tolist(),
        lsl=lsl,
        usl=usl,
        min_n=min_n,
    )
