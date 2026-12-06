"""Tests for data_loader.py, using in-memory workbooks only (T-LOAD)."""

import datetime as dt
import io
import zipfile
from pathlib import Path

import pytest

from qc_oot_monitor.data_loader import DataLoadError, load_workbook
from xlsx_factory import COLUMNS, make_xlsx, valid_rows


def test_loads_bytes_with_columns_and_rows():
    df = load_workbook(make_xlsx(valid_rows(30, 3)))
    assert list(df.columns) == COLUMNS
    assert len(df) == 33
    assert df.loc[0, "Sample_ID"] == "T-001"


def test_loads_file_like_object_even_if_already_read():
    upload = io.BytesIO(make_xlsx(valid_rows()))
    upload.read()  # position at the end, as after a previous read
    assert len(load_workbook(upload)) == 33


def test_values_are_kept_as_read_without_conversion():
    rows = valid_rows(30, 1)
    rows[0][4] = "98.5"  # text, must not be converted to a number
    df = load_workbook(make_xlsx(rows))
    assert df.loc[0, "Result"] == "98.5"
    assert isinstance(df.loc[1, "Date"], dt.datetime)


def test_row_order_is_preserved_not_sorted():
    rows = valid_rows(30, 1)
    rows[0], rows[1] = rows[1], rows[0]
    df = load_workbook(make_xlsx(rows))
    assert df["Sample_ID"].tolist()[:2] == ["T-002", "T-001"]


def test_blank_row_in_the_middle_is_not_dropped():
    rows = valid_rows(30, 1)
    rows.insert(5, [None] * 6)
    df = load_workbook(make_xlsx(rows))
    assert len(df) == 32
    assert df.iloc[5].tolist() == [""] * 6  # empty cells are read as ""


@pytest.mark.parametrize("text", ["n/a", "NA", "NaN", "null", "-"])
def test_text_like_missing_markers_stay_text(text):
    rows = valid_rows(30, 1)
    rows[0][4] = text
    assert load_workbook(make_xlsx(rows)).loc[0, "Result"] == text


@pytest.mark.parametrize("path", ["C:/data/Purity.xlsx", Path("Purity.xlsx")])
def test_file_paths_are_refused(path):
    with pytest.raises(TypeError, match="not a file path"):
        load_workbook(path)


def test_other_types_are_refused():
    with pytest.raises(TypeError, match="expects bytes"):
        load_workbook(12345)


def test_empty_upload_is_rejected():
    with pytest.raises(DataLoadError, match="empty"):
        load_workbook(b"")


def test_non_xlsx_upload_is_rejected():
    csv_bytes = (
        b"Sample_ID,Date,Product,Test,Result,Phase\nS1,2026-01-05,DEMO-P01,Purity,98,baseline"
    )
    with pytest.raises(DataLoadError, match="not an Excel .xlsx workbook"):
        load_workbook(csv_bytes)


def test_damaged_xlsx_is_rejected():
    with pytest.raises(DataLoadError, match="damaged"):
        load_workbook(b"PK\x03\x04" + b"\x00" * 50)


def test_zip_that_is_not_a_workbook_is_rejected():
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("hello.txt", "not excel")
    with pytest.raises(DataLoadError, match="damaged"):
        load_workbook(buffer.getvalue())


def test_missing_sheet_is_rejected_and_lists_found_sheets():
    data = make_xlsx(valid_rows(), sheet="Sheet1", extra_sheets=("Notes",))
    with pytest.raises(DataLoadError, match="'QC_RESULTS' was not found") as info:
        load_workbook(data)
    assert "'Sheet1'" in str(info.value) and "'Notes'" in str(info.value)


def test_empty_sheet_returns_empty_dataframe():
    df = load_workbook(make_xlsx([], columns=[]))
    assert df.empty


def test_loading_writes_nothing_to_disk(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    load_workbook(make_xlsx(valid_rows()))
    assert list(tmp_path.iterdir()) == []
