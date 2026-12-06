"""Regression: statistical results must stay identical to the pre-UI-upgrade snapshot (Phase 08).

The snapshots in `tests/fixtures/` were produced with commit 60fdf06 (end of Phase 07), before
any Phase 08 change. They hold synthetic values only (no Excel file is stored in the repository).
Comparison is exact: same floats, same flags, same categories, same explanations.
"""

import datetime as dt
import io
import json
from pathlib import Path

import pytest

from qc_oot_monitor.analysis import Stage, run_analysis
from xlsx_factory import make_xlsx

FIXTURES = Path(__file__).parent / "fixtures"


def load(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def workbook_from_inputs(inputs: list[dict]) -> bytes:
    rows = [
        [
            r["Sample_ID"],
            dt.date.fromisoformat(r["Date"]),
            "DEMO-P01",
            "Purity",
            r["Result"],
            r["Phase"],
        ]
        for r in inputs
    ]
    return make_xlsx(rows)


def generator_workbook() -> bytes:
    import generate_demo_data as gen

    data, _, _ = gen.build_dataset()
    buffer = io.BytesIO()
    data.to_excel(buffer, sheet_name="QC_RESULTS", index=False)
    return buffer.getvalue()


CASES = {
    "qc_oot_demo": (
        "regression_qc_oot_demo.json",
        lambda: workbook_from_inputs(load("regression_qc_oot_demo.json")["inputs"]),
    ),
    "generator_demo": ("regression_generator_demo.json", generator_workbook),
}


@pytest.fixture(params=sorted(CASES), scope="module")
def case(request):
    fixture_name, build = CASES[request.param]
    expected = load(fixture_name)
    result = run_analysis(build())
    assert result.stage is Stage.COMPLETE
    return expected, result


def test_limits_are_identical(case):
    expected, result = case
    limits = result.gate.limits
    for key, value in expected["limits"].items():
        assert getattr(limits, key) == value, key  # exact, full precision


def test_gate_is_identical(case):
    expected, result = case
    actual = [
        [c.code, str(c.status), c.message, list(c.sample_ids)] for c in result.gate.conditions
    ]
    assert actual == expected["gate"]


def test_counts_are_identical(case):
    expected, result = case
    assert result.counts == expected["counts"]


def test_every_monitoring_row_is_identical(case):
    expected, result = case
    keys = ("Sample_ID", "Result", "MR", "i_signal", "mr_signal", "oot", "oos", "category")
    flag_keys = {"i_signal", "mr_signal", "oot", "oos"}
    actual = [
        {k: (bool(v) if k in flag_keys else v) for k, v in row.items()}
        for row in result.flags[[*keys, "explanation"]].to_dict("records")
    ]
    assert len(actual) == len(expected["rows"]) == 20
    for got, want in zip(actual, expected["rows"], strict=True):
        assert {k: got[k] for k in keys} == {k: want[k] for k in keys}
        assert got["explanation"] == want["explanation"]


def test_user_reference_values_for_qc_oot_demo():
    """The values the user asked to keep (rounded to 3 decimals for display)."""
    result = run_analysis(workbook_from_inputs(load("regression_qc_oot_demo.json")["inputs"]))
    lim = result.gate.limits
    assert lim.n == 30 and result.counts["TOTAL"] == 20
    shown = [round(v, 3) for v in (lim.i_cl, lim.i_lcl, lim.i_ucl, lim.mr_bar, lim.mr_ucl)]
    assert shown == [98.004, 97.696, 98.311, 0.116, 0.377]
    assert result.counts == {"NORMAL": 14, "OOT": 5, "OOS": 0, "OOT_AND_OOS": 1, "TOTAL": 20}
