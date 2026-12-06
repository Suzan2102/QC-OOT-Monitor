"""Structure and content validation of the uploaded data (SPEC §5.3).

`validate()` returns **every** problem it finds, each with the Excel row numbers involved.
It never sorts, fills in, corrects or removes rows. Statistical acceptance of the baseline is a
separate step (the baseline gate, SPEC §6).
"""

from __future__ import annotations

import datetime as dt
import math
import numbers
from dataclasses import dataclass
from itertools import pairwise

import pandas as pd

from qc_oot_monitor import config

HEADER_ROWS = 1  # Excel row 1 holds the column names
_MAX_LISTED = 10


@dataclass(frozen=True)
class ValidationIssue:
    """One validation problem. `rows` are Excel row numbers (the header is row 1)."""

    rule: str
    message: str
    rows: tuple[int, ...] = ()

    def __str__(self) -> str:
        return f"[{self.rule}] {self.message}"


# --- Small helpers -------------------------------------------------------------------------
def excel_row(index: int) -> int:
    """Convert a DataFrame position (0-based) to the Excel row number."""
    return index + HEADER_ROWS + 1


def _format_rows(rows: list[int]) -> str:
    shown = ", ".join(str(r) for r in rows[:_MAX_LISTED])
    extra = len(rows) - _MAX_LISTED
    label = "row" if len(rows) == 1 else "rows"
    return f"{label} {shown}" + (f" (+{extra} more)" if extra > 0 else "")


def _is_blank(value: object) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip() == ""
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def _is_number(value: object) -> bool:
    return isinstance(value, numbers.Real) and not isinstance(value, bool)


def _as_date(value: object) -> dt.date | None:
    """Return the calendar date of an Excel date cell, or None when it is not a date."""
    if isinstance(value, pd.Timestamp):
        return None if pd.isna(value) else value.date()
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    return None


# --- Rule groups ---------------------------------------------------------------------------
def _check_columns(df: pd.DataFrame) -> tuple[list[ValidationIssue], bool]:
    """Exact column names. Returns (issues, can_continue)."""
    issues: list[ValidationIssue] = []
    columns = [str(c) for c in df.columns]
    missing = [c for c in config.REQUIRED_COLUMNS if c not in columns]
    unexpected = [c for c in columns if c not in config.REQUIRED_COLUMNS]
    expected = ", ".join(config.REQUIRED_COLUMNS)
    if missing:
        issues.append(
            ValidationIssue(
                "V01",
                f"Missing required column(s): {', '.join(missing)}. "
                f"Row 1 of sheet '{config.SHEET_NAME}' must contain exactly: {expected} "
                "(names are case-sensitive).",
            )
        )
    if unexpected:
        issues.append(
            ValidationIssue(
                "V01",
                f"Unexpected column(s): {', '.join(unexpected)}. "
                f"Only these columns are allowed: {expected}. Remove the extra columns "
                "(a name like 'Result.1' means the column name appears twice).",
            )
        )
    return issues, not missing


def _check_blank_cells(df: pd.DataFrame) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    blank = df[list(config.REQUIRED_COLUMNS)].map(_is_blank)
    empty_rows = [excel_row(i) for i, all_blank in enumerate(blank.all(axis=1)) if all_blank]
    if empty_rows:
        issues.append(
            ValidationIssue(
                "V03",
                f"Completely empty {_format_rows(empty_rows)}. Delete these rows in Excel "
                "(the app does not remove rows by itself).",
                tuple(empty_rows),
            )
        )
    # A cell counts as "empty" here only when its row is not completely empty.
    partly_filled = (~blank.all(axis=1)).tolist()
    for column in config.REQUIRED_COLUMNS:
        cells = zip(blank[column].tolist(), partly_filled, strict=True)
        rows = [excel_row(i) for i, (is_blank, filled) in enumerate(cells) if is_blank and filled]
        if rows:
            issues.append(
                ValidationIssue(
                    "V03",
                    f"Empty cell in column '{column}' at {_format_rows(rows)}. "
                    "Fill in the missing value (values are never filled in automatically).",
                    tuple(rows),
                )
            )
    return issues


def _check_sample_ids(values: list[object]) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    not_text = [
        excel_row(i) for i, v in enumerate(values) if not _is_blank(v) and not isinstance(v, str)
    ]
    if not_text:
        issues.append(
            ValidationIssue(
                "V04",
                f"'{config.COL_SAMPLE_ID}' must be text (for example 'DEMO-P01-S001') at "
                f"{_format_rows(not_text)}.",
                tuple(not_text),
            )
        )
    positions: dict[object, list[int]] = {}
    for i, v in enumerate(values):
        if isinstance(v, str) and v.strip():
            positions.setdefault(v, []).append(excel_row(i))
    for sample_id, rows in positions.items():
        if len(rows) > 1:
            issues.append(
                ValidationIssue(
                    "V04",
                    f"Duplicate {config.COL_SAMPLE_ID} '{sample_id}' at {_format_rows(rows)}. "
                    "Each sample must have a unique ID.",
                    tuple(rows),
                )
            )
    return issues


def _check_dates(values: list[object]) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    invalid = [
        excel_row(i) for i, v in enumerate(values) if not _is_blank(v) and _as_date(v) is None
    ]
    if invalid:
        issues.append(
            ValidationIssue(
                "V05",
                f"'{config.COL_DATE}' is not a valid Excel date at {_format_rows(invalid)}. "
                "Format the cells as Date (text such as '05/01/2026' is not accepted).",
                tuple(invalid),
            )
        )

    dated = [(excel_row(i), _as_date(v)) for i, v in enumerate(values)]
    dated = [(row, d) for row, d in dated if d is not None]

    by_date: dict[dt.date, list[int]] = {}
    for row, d in dated:
        by_date.setdefault(d, []).append(row)
    for d, rows in by_date.items():
        if len(rows) > 1:
            issues.append(
                ValidationIssue(
                    "V06",
                    f"Duplicate date {d.isoformat()} at {_format_rows(rows)}. "
                    "Each observation must have its own date, otherwise the order is ambiguous.",
                    tuple(rows),
                )
            )

    for (prev_row, prev), (row, current) in pairwise(dated):
        if current < prev:
            issues.append(
                ValidationIssue(
                    "V06",
                    f"Dates are not in chronological order: row {row} ({current.isoformat()}) "
                    f"comes after row {prev_row} ({prev.isoformat()}). Sort the rows by "
                    f"'{config.COL_DATE}' in Excel (the app does not sort them).",
                    (prev_row, row),
                )
            )
    return issues


def _check_results(values: list[object]) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    present = [(excel_row(i), v) for i, v in enumerate(values) if not _is_blank(v)]
    not_numeric = [row for row, v in present if not _is_number(v)]
    numbers_only = [(row, float(v)) for row, v in present if _is_number(v)]
    not_finite = [row for row, x in numbers_only if not math.isfinite(x)]
    out_of_range = [
        row
        for row, x in numbers_only
        if math.isfinite(x) and not config.RESULT_MIN <= x <= config.RESULT_MAX
    ]
    if not_numeric:
        issues.append(
            ValidationIssue(
                "V07",
                f"'{config.COL_RESULT}' must be a number at {_format_rows(not_numeric)}. "
                "Remove text or symbols (such as '%' or '<') and store the value as a number.",
                tuple(not_numeric),
            )
        )
    if not_finite:
        issues.append(
            ValidationIssue(
                "V07",
                f"'{config.COL_RESULT}' must be a finite number at {_format_rows(not_finite)}.",
                tuple(not_finite),
            )
        )
    if out_of_range:
        issues.append(
            ValidationIssue(
                "V07",
                f"'{config.COL_RESULT}' must be within {config.RESULT_MIN:g}-"
                f"{config.RESULT_MAX:g} {config.UNIT} at {_format_rows(out_of_range)}.",
                tuple(out_of_range),
            )
        )
    return issues


def _check_allowed(
    values: list[object], column: str, allowed: tuple[str, ...], rule: str
) -> list[ValidationIssue]:
    """Exact (case-sensitive) match against the allowed text values."""
    wrong: dict[object, list[int]] = {}
    for i, v in enumerate(values):
        if not _is_blank(v) and not (isinstance(v, str) and v in allowed):
            wrong.setdefault(v, []).append(excel_row(i))
    allowed_text = " or ".join(f"'{a}'" for a in allowed)
    return [
        ValidationIssue(
            rule,
            f"'{column}' must be exactly {allowed_text}, found {value!r} at {_format_rows(rows)}.",
            tuple(rows),
        )
        for value, rows in wrong.items()
    ]


def _check_phases(
    phases: list[object], min_baseline: int, min_monitoring: int
) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    baseline_rows = [excel_row(i) for i, p in enumerate(phases) if p == config.PHASE_BASELINE]
    monitoring_rows = [excel_row(i) for i, p in enumerate(phases) if p == config.PHASE_MONITORING]
    if len(baseline_rows) < min_baseline:
        issues.append(
            ValidationIssue(
                "V10",
                f"At least {min_baseline} '{config.PHASE_BASELINE}' rows are required, "
                f"found {len(baseline_rows)}.",
            )
        )
    if len(monitoring_rows) < min_monitoring:
        issues.append(
            ValidationIssue(
                "V10",
                f"At least {min_monitoring} '{config.PHASE_MONITORING}' row(s) required, "
                f"found {len(monitoring_rows)}.",
            )
        )
    if baseline_rows and monitoring_rows:
        first_monitoring = monitoring_rows[0]
        late = [row for row in baseline_rows if row > first_monitoring]
        if late:
            issues.append(
                ValidationIssue(
                    "V11",
                    f"'{config.PHASE_BASELINE}' {_format_rows(late)} come after the first "
                    f"'{config.PHASE_MONITORING}' row ({first_monitoring}). All baseline rows "
                    "must come before all monitoring rows.",
                    tuple(late),
                )
            )
    return issues


# --- Public API ----------------------------------------------------------------------------
def validate(
    df: pd.DataFrame,
    *,
    lsl: object = config.LSL,
    usl: object = config.USL,
    min_baseline: object = config.MIN_BASELINE,
    min_monitoring: object = config.MIN_MONITORING,
) -> list[ValidationIssue]:
    """Validate the loaded `QC_RESULTS` data. Returns all issues; empty means valid.

    The DataFrame is not modified.
    """
    config_errors = config.check_spec_config(lsl, usl, min_baseline, min_monitoring)
    issues = [ValidationIssue("CFG", message) for message in config_errors]
    counts_ok = not config.check_spec_config(config.LSL, config.USL, min_baseline, min_monitoring)

    column_issues, can_continue = _check_columns(df)
    issues.extend(column_issues)
    if not can_continue:
        return issues
    if len(df) == 0:
        issues.append(
            ValidationIssue(
                "V02",
                f"Sheet '{config.SHEET_NAME}' has column names but no data rows.",
            )
        )
        return issues

    def column(name: str) -> list[object]:
        return df[name].tolist()

    issues.extend(_check_blank_cells(df))
    issues.extend(_check_sample_ids(column(config.COL_SAMPLE_ID)))
    issues.extend(_check_dates(column(config.COL_DATE)))
    issues.extend(_check_results(column(config.COL_RESULT)))
    issues.extend(
        _check_allowed(column(config.COL_PRODUCT), config.COL_PRODUCT, (config.PRODUCT,), "V08")
    )
    issues.extend(_check_allowed(column(config.COL_TEST), config.COL_TEST, (config.TEST,), "V08"))
    issues.extend(_check_allowed(column(config.COL_PHASE), config.COL_PHASE, config.PHASES, "V09"))
    if counts_ok:
        issues.extend(
            _check_phases(column(config.COL_PHASE), int(min_baseline), int(min_monitoring))
        )
    return issues
