"""Build small `.xlsx` workbooks in memory for tests. Nothing is written to disk."""

from __future__ import annotations

import datetime as dt
import io

import openpyxl

COLUMNS = ["Sample_ID", "Date", "Product", "Test", "Result", "Phase"]
START = dt.date(2026, 1, 5)


def valid_rows(n_baseline: int = 30, n_monitoring: int = 3) -> list[list[object]]:
    """Rows of a valid dataset: unique IDs, consecutive dates, baseline before monitoring."""
    rows: list[list[object]] = []
    for i in range(n_baseline + n_monitoring):
        phase = "baseline" if i < n_baseline else "monitoring"
        result = 98.0 + (0.1 if i % 2 else -0.1)
        rows.append(
            [f"T-{i + 1:03d}", START + dt.timedelta(days=i), "DEMO-P01", "Purity", result, phase]
        )
    return rows


def make_xlsx(
    rows: list[list[object]],
    columns: list[str] | None = None,
    sheet: str = "QC_RESULTS",
    extra_sheets: tuple[str, ...] = (),
) -> bytes:
    """Return the bytes of a workbook with one header row and the given data rows."""
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = sheet
    worksheet.append(COLUMNS if columns is None else columns)
    for row in rows:
        worksheet.append(row)
    for name in extra_sheets:
        workbook.create_sheet(name)
    buffer = io.BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()
