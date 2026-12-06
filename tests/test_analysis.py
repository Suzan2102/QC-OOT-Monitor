"""Tests for analysis.py: the full in-memory pipeline used by the app (T-APP)."""

import io

import pytest

from qc_oot_monitor.analysis import Stage, run_analysis
from xlsx_factory import make_xlsx, valid_rows

RESULT = 4


def demo_bytes() -> bytes:
    import generate_demo_data as gen

    data, _, _ = gen.build_dataset()
    buffer = io.BytesIO()
    data.to_excel(buffer, sheet_name="QC_RESULTS", index=False)
    return buffer.getvalue()


def test_demo_workbook_completes_with_expected_counts():
    result = run_analysis(demo_bytes())
    assert result.stage is Stage.COMPLETE
    assert result.counts == {"NORMAL": 12, "OOT": 7, "OOS": 0, "OOT_AND_OOS": 1, "TOTAL": 20}
    assert len(result.deviations) == 8
    assert set(result.deviations["category"]) == {"OOT", "OOT_AND_OOS"}


def test_counts_are_mutually_exclusive_and_sum_to_total():
    counts = run_analysis(demo_bytes()).counts
    assert counts["NORMAL"] + counts["OOT"] + counts["OOS"] + counts["OOT_AND_OOS"] == 20
    assert counts["TOTAL"] == 20


def test_non_xlsx_upload_stops_at_load():
    result = run_analysis(b"not an excel file")
    assert result.stage is Stage.LOAD_FAILED
    assert "not an Excel .xlsx workbook" in result.load_error
    assert result.flags is None and result.gate is None


def test_invalid_content_stops_at_validation_with_all_issues():
    rows = valid_rows(30, 2)
    rows[0][RESULT] = "n/a"
    rows[1][RESULT] = 150.0
    result = run_analysis(make_xlsx(rows))
    assert result.stage is Stage.VALIDATION_FAILED
    assert len(result.issues) == 2
    assert result.gate is None and result.flags is None


def test_failed_gate_blocks_monitoring():
    rows = valid_rows(30, 2)
    for row in rows:
        row[RESULT] = 98.0  # MR-bar = 0 -> G3 fails
    result = run_analysis(make_xlsx(rows))
    assert result.stage is Stage.GATE_FAILED
    assert result.gate.limits is None and result.flags is None
    assert result.counts["TOTAL"] == 0 and result.deviations is None


@pytest.mark.parametrize("raw", [b"", b"PK\x03\x04broken"])
def test_empty_or_damaged_upload_is_reported(raw):
    assert run_analysis(raw).stage is Stage.LOAD_FAILED
