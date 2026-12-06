"""Tests for validation.py with in-memory workbooks (TEST_PLAN §4, T-VAL)."""

import datetime as dt
import io
import math

import pandas as pd
import pytest

from qc_oot_monitor.data_loader import load_workbook
from qc_oot_monitor.validation import ValidationIssue, excel_row, validate
from xlsx_factory import COLUMNS, make_xlsx, valid_rows

ID, DATE, PRODUCT, TEST, RESULT, PHASE = range(6)


def issues_for(rows, columns=None, **settings) -> list[ValidationIssue]:
    return validate(load_workbook(make_xlsx(rows, columns=columns)), **settings)


def rules(issues) -> set[str]:
    return {i.rule for i in issues}


def only(issues, rule) -> list[ValidationIssue]:
    return [i for i in issues if i.rule == rule]


# --- T-VAL-01: valid file ------------------------------------------------------------------
def test_val_01_valid_file_has_no_issues():
    assert issues_for(valid_rows(30, 1)) == []


def test_validation_does_not_modify_the_dataframe():
    df = load_workbook(make_xlsx(valid_rows()))
    before = df.copy(deep=True)
    validate(df)
    pd.testing.assert_frame_equal(df, before)


def test_excel_row_numbers_start_after_header():
    assert excel_row(0) == 2


# --- Columns (T-VAL-03) and empty input ----------------------------------------------------
def test_val_03_missing_column_is_named():
    columns = [c for c in COLUMNS if c != "Result"]
    rows = [r[:RESULT] + r[RESULT + 1 :] for r in valid_rows()]
    issues = issues_for(rows, columns=columns)
    assert len(issues) == 1 and issues[0].rule == "V01"
    assert "Missing required column(s): Result" in issues[0].message


def test_column_names_are_case_sensitive():
    columns = ["sample_id", *COLUMNS[1:]]
    issues = issues_for(valid_rows(), columns=columns)
    text = " ".join(i.message for i in issues)
    assert "Missing required column(s): Sample_ID" in text
    assert "Unexpected column(s): sample_id" in text


def test_extra_column_is_rejected_but_other_checks_still_run():
    rows = [[*r, "note"] for r in valid_rows()]
    rows[3][RESULT] = 150.0
    issues = issues_for(rows, columns=[*COLUMNS, "Comment"])
    assert "Unexpected column(s): Comment" in only(issues, "V01")[0].message
    assert only(issues, "V07")  # the content checks still ran


def test_header_only_sheet_is_rejected():
    issues = issues_for([])
    assert [i.rule for i in issues] == ["V02"]


def test_completely_empty_sheet_is_rejected():
    issues = issues_for([], columns=[])
    assert rules(issues) == {"V01"}


# --- T-VAL-04: empty cells -----------------------------------------------------------------
def test_val_04_empty_cell_reports_column_and_excel_row():
    rows = valid_rows()
    rows[4][RESULT] = None
    issues = only(issues_for(rows), "V03")
    assert len(issues) == 1
    assert "'Result'" in issues[0].message and issues[0].rows == (6,)


def test_whitespace_only_cell_counts_as_empty():
    rows = valid_rows()
    rows[2][PRODUCT] = "   "
    issues = only(issues_for(rows), "V03")
    assert issues[0].rows == (4,) and "'Product'" in issues[0].message


def test_completely_empty_row_is_reported_not_dropped():
    rows = valid_rows()
    rows.insert(10, [None] * 6)
    issues = only(issues_for(rows), "V03")
    assert len(issues) == 1
    assert "Completely empty row 12" in issues[0].message


# --- T-VAL-05: Result ----------------------------------------------------------------------
@pytest.mark.parametrize("bad", ["98.5", "<0.05", "98%", True])
def test_val_05_non_numeric_result_is_rejected(bad):
    rows = valid_rows()
    rows[0][RESULT] = bad
    issues = only(issues_for(rows), "V07")
    assert issues and "must be a number" in issues[0].message and issues[0].rows == (2,)


@pytest.mark.parametrize("bad", [-0.01, 100.01, 250.0])
def test_result_outside_0_100_is_rejected(bad):
    rows = valid_rows()
    rows[1][RESULT] = bad
    issues = only(issues_for(rows), "V07")
    assert "within 0-100" in issues[0].message and issues[0].rows == (3,)


@pytest.mark.parametrize("edge", [0, 0.0, 100, 100.0])
def test_result_on_range_edge_is_accepted(edge):
    rows = valid_rows()
    rows[1][RESULT] = edge
    assert issues_for(rows) == []


def test_infinite_result_is_rejected():
    df = load_workbook(make_xlsx(valid_rows()))
    df.loc[0, "Result"] = math.inf  # cannot be stored in .xlsx, so inject after loading
    issues = only(validate(df), "V07")
    assert "finite" in issues[0].message


# --- T-VAL-06: Date ------------------------------------------------------------------------
@pytest.mark.parametrize("bad", ["2026-01-05", "05/01/2026", "yesterday", 46027])
def test_val_06_invalid_date_is_rejected(bad):
    rows = valid_rows()
    rows[0][DATE] = bad
    issues = only(issues_for(rows), "V05")
    assert issues and issues[0].rows == (2,)


def test_duplicate_date_is_rejected():
    rows = valid_rows()
    rows[6][DATE] = rows[5][DATE]
    issues = only(issues_for(rows), "V06")
    assert len(issues) == 1
    assert "Duplicate date" in issues[0].message and issues[0].rows == (7, 8)


def test_same_day_with_different_time_is_a_duplicate_date():
    rows = valid_rows()
    day = rows[5][DATE]
    rows[5][DATE] = dt.datetime(day.year, day.month, day.day, 8, 0)
    rows[6][DATE] = dt.datetime(day.year, day.month, day.day, 15, 30)
    assert "Duplicate date" in only(issues_for(rows), "V06")[0].message


def test_rows_out_of_date_order_are_rejected_not_sorted():
    rows = valid_rows()
    rows[3], rows[4] = rows[4], rows[3]
    issues = only(issues_for(rows), "V06")
    assert len(issues) == 1
    assert "not in chronological order" in issues[0].message
    assert issues[0].rows == (5, 6)


# --- T-VAL-07: Sample_ID -------------------------------------------------------------------
def test_val_07_duplicate_sample_id_is_named():
    rows = valid_rows()
    rows[9][ID] = "T-003"
    issues = only(issues_for(rows), "V04")
    assert len(issues) == 1
    assert "'T-003'" in issues[0].message and issues[0].rows == (4, 11)


def test_numeric_sample_id_is_rejected():
    rows = valid_rows()
    rows[0][ID] = 101
    assert "must be text" in only(issues_for(rows), "V04")[0].message


# --- T-VAL-08: Product / Test --------------------------------------------------------------
@pytest.mark.parametrize(
    ("column", "bad"),
    [(PRODUCT, "DEMO-P02"), (PRODUCT, "demo-p01"), (TEST, "Assay"), (TEST, "Purity ")],
)
def test_val_08_other_product_or_test_is_rejected(column, bad):
    rows = valid_rows()
    rows[2][column] = bad
    issues = only(issues_for(rows), "V08")
    assert len(issues) == 1 and repr(bad) in issues[0].message and issues[0].rows == (4,)


# --- T-VAL-09: Phase -----------------------------------------------------------------------
@pytest.mark.parametrize("bad", ["Baseline", "MONITORING", "validation"])
def test_val_09_invalid_phase_is_rejected(bad):
    rows = valid_rows()
    rows[31][PHASE] = bad
    issues = only(issues_for(rows), "V09")
    assert issues and "'baseline' or 'monitoring'" in issues[0].message


# --- T-VAL-10 / 11: counts -----------------------------------------------------------------
def test_val_10_29_baseline_rows_are_rejected():
    issues = issues_for(valid_rows(29, 3))
    assert [i.rule for i in issues] == ["V10"]
    assert "At least 30 'baseline' rows" in issues[0].message and "found 29" in issues[0].message


def test_val_11_zero_monitoring_rows_are_rejected():
    issues = issues_for(valid_rows(30, 0))
    assert [i.rule for i in issues] == ["V10"]
    assert "'monitoring'" in issues[0].message and "found 0" in issues[0].message


# --- T-VAL-12: baseline after monitoring ---------------------------------------------------
def test_val_12_baseline_after_monitoring_is_rejected():
    rows = valid_rows(30, 3)
    rows[29][PHASE], rows[30][PHASE] = "monitoring", "baseline"
    issues = issues_for(rows, min_baseline=29)
    assert [i.rule for i in issues] == ["V11"]
    assert issues[0].rows == (32,)


# --- Spec configuration -------------------------------------------------------------------
def test_invalid_spec_configuration_is_reported():
    issues = issues_for(valid_rows(), lsl=100.0, usl=96.0)
    assert [i.rule for i in issues] == ["CFG"]
    assert "lower than USL" in issues[0].message


def test_invalid_minimum_count_is_reported_and_count_check_skipped():
    issues = issues_for(valid_rows(), min_baseline=0)
    assert rules(issues) == {"CFG"}


# --- T-VAL-13: all errors at once ----------------------------------------------------------
def test_val_13_all_errors_are_returned_together():
    rows = valid_rows(30, 2)
    rows[0][RESULT] = "n/a"
    rows[1][ID] = "T-001"
    rows[2][PRODUCT] = "DEMO-P02"
    rows[3][TEST] = "Assay"
    rows[4][PHASE] = "Baseline"
    rows[5][DATE] = "bad date"
    rows[6][DATE] = rows[7][DATE]
    rows[8][RESULT] = None
    issues = issues_for(rows)
    assert {"V03", "V04", "V05", "V06", "V07", "V08", "V09", "V10"} <= rules(issues)
    assert all(str(i).startswith(f"[{i.rule}]") for i in issues)


# --- Compatibility with the Phase 03 generator (in memory) ---------------------------------
def test_generator_dataset_passes_validation():
    import generate_demo_data as gen

    data, _, _ = gen.build_dataset()
    buffer = io.BytesIO()
    data.to_excel(buffer, sheet_name="QC_RESULTS", index=False)
    assert validate(load_workbook(buffer.getvalue())) == []


def test_validation_messages_are_plain_ascii_for_the_windows_console():
    rows = valid_rows(29, 0)
    rows[0][RESULT] = 150.0
    rows[1][DATE] = "bad"
    for issue in issues_for(rows, lsl=-1.0):
        str(issue).encode("ascii")
