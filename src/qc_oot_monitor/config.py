"""Fixed MVP configuration: constants only (SPEC §4, §5.2).

This module contains **no data path**. The workbook is always uploaded manually by the user.
"""

from __future__ import annotations

import math
import numbers

# --- Product and test (fictional, synthetic) ------------------------------------------
PRODUCT = "DEMO-P01"
TEST = "Purity"
UNIT = "%"

# --- Specification limits (synthetic, D-017) ------------------------------------------
LSL = 96.0
USL = 100.0

# --- Allowed range of a Purity result -------------------------------------------------
RESULT_MIN = 0.0
RESULT_MAX = 100.0

# --- Minimum number of observations ---------------------------------------------------
MIN_BASELINE = 30
MIN_MONITORING = 1

# --- Workbook schema ------------------------------------------------------------------
SHEET_NAME = "QC_RESULTS"
COL_SAMPLE_ID = "Sample_ID"
COL_DATE = "Date"
COL_PRODUCT = "Product"
COL_TEST = "Test"
COL_RESULT = "Result"
COL_PHASE = "Phase"
REQUIRED_COLUMNS: tuple[str, ...] = (
    COL_SAMPLE_ID,
    COL_DATE,
    COL_PRODUCT,
    COL_TEST,
    COL_RESULT,
    COL_PHASE,
)

PHASE_BASELINE = "baseline"
PHASE_MONITORING = "monitoring"
PHASES: tuple[str, ...] = (PHASE_BASELINE, PHASE_MONITORING)

# --- I-MR constants (moving range of 2 observations) ----------------------------------
I_FACTOR = 2.66  # 3 / d2, with d2 = 1.128
MR_FACTOR = 3.267  # D4

# --- Display -------------------------------------------------------------------------
DISPLAY_DECIMALS = 3  # values are rounded only when shown, never in calculations


def _is_real_number(value: object) -> bool:
    """True for int/float values (NumPy included), but not for bool."""
    return isinstance(value, numbers.Real) and not isinstance(value, bool)


def check_spec_config(
    lsl: object = LSL,
    usl: object = USL,
    min_baseline: object = MIN_BASELINE,
    min_monitoring: object = MIN_MONITORING,
) -> list[str]:
    """Check that the specification settings make sense.

    Returns a list of error messages. An empty list means the configuration is valid.
    """
    errors: list[str] = []
    limits_ok = True
    for name, value in (("LSL", lsl), ("USL", usl)):
        if not _is_real_number(value) or not math.isfinite(float(value)):
            errors.append(f"{name} must be a finite number, got {value!r}.")
            limits_ok = False
        elif not RESULT_MIN <= float(value) <= RESULT_MAX:
            errors.append(
                f"{name} must be within {RESULT_MIN:g}-{RESULT_MAX:g} {UNIT}, got {value!r}."
            )
            limits_ok = False
    if limits_ok and not float(lsl) < float(usl):  # type: ignore[arg-type]
        errors.append(f"LSL ({lsl!r}) must be lower than USL ({usl!r}).")

    for name, value in (("MIN_BASELINE", min_baseline), ("MIN_MONITORING", min_monitoring)):
        if not isinstance(value, numbers.Integral) or isinstance(value, bool) or value < 1:
            errors.append(f"{name} must be a whole number of at least 1, got {value!r}.")
    return errors
