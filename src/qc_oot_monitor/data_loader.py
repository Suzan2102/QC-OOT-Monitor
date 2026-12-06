"""Read an uploaded `.xlsx` workbook from memory into a DataFrame (SPEC §5.2).

The workbook is read from bytes or a file-like object only (for example Streamlit's
`UploadedFile`). File paths are refused on purpose, and nothing is ever written to disk.
Cell values are kept exactly as read (`dtype=object`): no sorting, conversion or row removal.
Content rules are checked separately in `validation.py`.
"""

from __future__ import annotations

import io
import os
import zipfile
from typing import BinaryIO

import pandas as pd

from qc_oot_monitor.config import SHEET_NAME

_XLSX_SIGNATURE = b"PK\x03\x04"  # every .xlsx file is a ZIP archive


class DataLoadError(ValueError):
    """The upload cannot be read as the expected workbook. The message says what to do."""


def _read_bytes(source: bytes | bytearray | BinaryIO) -> bytes:
    """Return the raw bytes of an in-memory upload. Paths are refused."""
    if isinstance(source, (str, os.PathLike)):
        raise TypeError(
            "load_workbook() accepts only in-memory data (bytes or a file-like object), "
            "not a file path. Upload the workbook in the app."
        )
    if isinstance(source, (bytes, bytearray)):
        return bytes(source)
    if hasattr(source, "read"):
        if hasattr(source, "seek"):
            source.seek(0)
        raw = source.read()
        if isinstance(raw, (bytes, bytearray)):
            return bytes(raw)
    raise TypeError(
        f"load_workbook() expects bytes or a binary file-like object, got {type(source).__name__}."
    )


def load_workbook(source: bytes | bytearray | BinaryIO) -> pd.DataFrame:
    """Read the `QC_RESULTS` sheet of an uploaded `.xlsx` workbook.

    Row 1 of the sheet is the header. DataFrame index `i` corresponds to Excel row `i + 2`.
    Empty cells are returned as `""`. Text is never turned into a missing value.
    Raises `DataLoadError` when the upload is empty, is not a valid `.xlsx` file, or has no
    `QC_RESULTS` sheet.
    """
    raw = _read_bytes(source)
    if not raw:
        raise DataLoadError("The uploaded file is empty (0 bytes). Upload the .xlsx workbook.")
    if not raw.startswith(_XLSX_SIGNATURE):
        raise DataLoadError(
            "The uploaded file is not an Excel .xlsx workbook. "
            "Open it in Excel and use 'Save As' → 'Excel Workbook (*.xlsx)'."
        )
    try:
        workbook = pd.ExcelFile(io.BytesIO(raw), engine="openpyxl")
    except (zipfile.BadZipFile, KeyError, ValueError, OSError) as exc:
        raise DataLoadError(
            "The .xlsx file is damaged and cannot be opened. "
            f"Re-save it in Excel or generate it again. Details: {exc}"
        ) from exc

    with workbook:
        if SHEET_NAME not in workbook.sheet_names:
            found = ", ".join(repr(name) for name in workbook.sheet_names) or "none"
            raise DataLoadError(
                f"Sheet '{SHEET_NAME}' was not found (sheets in the file: {found}). "
                f"Rename the data sheet to '{SHEET_NAME}'."
            )
        # keep_default_na=False: text such as "n/a" or "NA" stays text and is reported by
        # validation; only truly empty cells become missing values.
        return pd.read_excel(
            workbook, sheet_name=SHEET_NAME, dtype=object, keep_default_na=False, na_values=[]
        )
