"""Tests for scripts/generate_demo_data.py (Phase 03).

All files are written to pytest's tmp_path, which is outside the project directory.
"""

import re

import numpy as np
import pandas as pd
import pytest

import generate_demo_data as gen

FILE_NAME = "Purity.xlsx"


@pytest.fixture
def generated(tmp_path):
    output = tmp_path / "DEMO-P01" / FILE_NAME
    assert gen.main(["--output", str(output)]) == 0
    return output


def baseline_and_monitoring(data: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    baseline = data.loc[data["Phase"] == "baseline", "Result"].to_numpy()
    monitoring = data.loc[data["Phase"] == "monitoring", "Result"].to_numpy()
    return baseline, monitoring


# --- Command-line safety (T-GEN-01..04) ------------------------------------------------
def test_output_argument_is_required():
    with pytest.raises(SystemExit) as exc:
        gen.main([])
    assert exc.value.code == 2


def test_refuses_path_inside_project():
    target = gen.PROJECT_ROOT / "should_not_be_created.xlsx"
    assert gen.main(["--output", str(target)]) == 1
    assert not target.exists()


def test_refuses_non_xlsx_extension(tmp_path):
    target = tmp_path / "Purity.csv"
    assert gen.main(["--output", str(target)]) == 1
    assert not target.exists()


def test_refuses_overwrite_without_flag(generated):
    before = generated.stat().st_mtime_ns
    assert gen.main(["--output", str(generated)]) == 1
    assert generated.stat().st_mtime_ns == before


def test_overwrite_allowed_with_flag(generated):
    assert gen.main(["--output", str(generated), "--overwrite"]) == 0


def test_creates_workbook_and_manifest_outside_project(generated):
    assert generated.exists()
    assert gen.manifest_path_for(generated).exists()
    assert not gen.is_inside_project(generated)


# --- Workbook structure (T-GEN-05) -------------------------------------------------------
def test_sheet_name_and_columns(generated):
    sheets = pd.ExcelFile(generated).sheet_names
    assert sheets == ["QC_RESULTS"]
    data = gen.read_workbook(generated)
    assert list(data.columns) == ["Sample_ID", "Date", "Product", "Test", "Result", "Phase"]


def test_row_counts_and_constant_fields(generated):
    data = gen.read_workbook(generated)
    assert len(data) == 50
    assert (data["Phase"] == "baseline").sum() == 30
    assert (data["Phase"] == "monitoring").sum() == 20
    assert set(data["Product"]) == {"DEMO-P01"}
    assert set(data["Test"]) == {"Purity"}
    assert data["Sample_ID"].is_unique
    assert data["Date"].is_monotonic_increasing


def test_results_within_0_100(generated):
    data = gen.read_workbook(generated)
    assert data["Result"].between(0, 100).all()


def test_no_expected_flags_in_input_columns(generated):
    data = gen.read_workbook(generated)
    assert not any("oot" in c.lower() or "oos" in c.lower() for c in data.columns)


# --- Determinism (T-GEN-04) ------------------------------------------------------------
def test_two_runs_produce_identical_data_and_manifest(tmp_path):
    first = tmp_path / "a" / FILE_NAME
    second = tmp_path / "b" / FILE_NAME
    assert gen.main(["--output", str(first)]) == 0
    assert gen.main(["--output", str(second)]) == 0
    pd.testing.assert_frame_equal(gen.read_workbook(first), gen.read_workbook(second))
    manifest_a = gen.manifest_path_for(first).read_text(encoding="utf-8")
    manifest_b = gen.manifest_path_for(second).read_text(encoding="utf-8")
    assert manifest_a == manifest_b


# --- Baseline fixture acceptance (T-GEN-06) --------------------------------------------
def test_written_baseline_passes_all_gate_conditions(generated):
    """Recompute from the file with plain formulas, independent of the generator."""
    baseline, _ = baseline_and_monitoring(gen.read_workbook(generated))
    mrs = np.abs(np.diff(baseline))
    mr_bar = mrs.mean()
    mean = baseline.mean()
    assert len(baseline) >= 30
    assert ((baseline >= 96) & (baseline <= 100)).all()
    assert mr_bar > 0
    assert ((baseline >= mean - 2.66 * mr_bar) & (baseline <= mean + 2.66 * mr_bar)).all()
    assert (mrs <= 3.267 * mr_bar).all()


def test_target_mean_close_to_98(generated):
    baseline, _ = baseline_and_monitoring(gen.read_workbook(generated))
    assert abs(baseline.mean() - 98.0) < 0.2


# --- Monitoring scenarios (T-GEN-07) ---------------------------------------------------
def test_monitoring_contains_all_designed_scenarios(generated):
    data = gen.read_workbook(generated)
    baseline, monitoring = baseline_and_monitoring(data)
    mean = baseline.mean()
    mr_bar = np.abs(np.diff(baseline)).mean()
    lcl, ucl, ucl_mr = mean - 2.66 * mr_bar, mean + 2.66 * mr_bar, 3.267 * mr_bar
    previous = np.concatenate([[baseline[-1]], monitoring[:-1]])
    mr = np.abs(monitoring - previous)
    oot = (monitoring < lcl) | (monitoring > ucl)
    oos = (monitoring < 96) | (monitoring > 100)
    mr_signal = mr > ucl_mr

    assert ((monitoring > ucl) & ~oos).any(), "high I signal inside spec"
    assert ((monitoring < lcl) & ~oos).any(), "low I signal inside spec"
    assert (monitoring < 96).any(), "below-LSL result"
    assert (mr_signal & ~oot & ~oos).any(), "MR-only signal"
    assert (~oot & ~oos & ~mr_signal).sum() >= 10, "normal observations"


def test_designed_positions_have_intended_flags():
    _, _, expected = gen.build_dataset()
    by_scenario = expected.set_index("Scenario")
    assert bool(by_scenario.loc[gen.HIGH_I, "Expected_OOT"]) is True
    assert bool(by_scenario.loc[gen.HIGH_I, "Expected_OOS"]) is False
    assert bool(by_scenario.loc[gen.LOW_I, "Expected_OOT"]) is True
    assert bool(by_scenario.loc[gen.LOW_I, "Expected_OOS"]) is False
    assert bool(by_scenario.loc[gen.BELOW_LSL, "Expected_OOS"]) is True
    mr_only = by_scenario.loc[gen.MR_ONLY]
    assert (mr_only["Expected_OOT"], mr_only["Expected_OOS"]) == (False, False)
    assert bool(mr_only["Expected_MR_signal"]) is True


# --- Manifest (T-GEN-08) -----------------------------------------------------------------
def test_manifest_matches_workbook(generated):
    data = gen.read_workbook(generated)
    text = gen.manifest_path_for(generated).read_text(encoding="utf-8")
    rows = re.findall(r"^\| (\d+) \| (DEMO-P01-S\d{3}) \| [\d-]+ \| ([\d.]+) \|", text, re.M)
    assert len(rows) == 20
    monitoring = data[data["Phase"] == "monitoring"].reset_index(drop=True)
    for i, (position, sample_id, result) in enumerate(rows):
        assert int(position) == i + 1
        assert sample_id == monitoring.loc[i, "Sample_ID"]
        assert float(result) == pytest.approx(monitoring.loc[i, "Result"], abs=1e-9)
    assert "Synthetic data only" in text
    assert "OOS-only" in text


# --- Independent oracle: baseline check -----------------------------------------------
def test_check_baseline_rejects_constant_values():
    problems = gen.check_baseline(np.full(30, 98.0))
    assert any(p.startswith("G3") for p in problems)


def test_check_baseline_rejects_too_few_and_out_of_spec():
    values = np.array([98.0, 97.9, 98.1] * 9 + [95.0])  # 28 values, one below LSL
    problems = gen.check_baseline(values)
    assert any(p.startswith("G1") for p in problems)
    assert any(p.startswith("G2") for p in problems)


def test_check_baseline_rejects_i_signal():
    values = np.array([98.0, 98.1] * 15)
    values[10] = 99.5  # within spec, far outside I limits
    problems = gen.check_baseline(values)
    assert any(p.startswith("G4") for p in problems)


# --- Independent oracle: classification, incl. dedicated OOS-only tests (D-016) --------
WIDE = gen.Limits(mean=98.0, mr_bar=0.5, lcl_i=95.0, ucl_i=101.0, ucl_mr=1.6)  # wider than spec
NARROW = gen.Limits(mean=98.0, mr_bar=0.3, lcl_i=97.2, ucl_i=98.8, ucl_mr=1.0)


@pytest.mark.parametrize(
    ("value", "previous", "limits", "oot", "oos"),
    [
        (98.0, 98.0, NARROW, False, False),  # OK
        (99.2, 98.8, NARROW, True, False),  # OOT only
        (95.5, 96.0, WIDE, False, True),  # OOS only: below LSL, inside wide control limits
        (100.5, 100.0, WIDE, False, True),  # OOS only: above USL, inside wide control limits
        (95.0, 96.0, NARROW, True, True),  # OOT + OOS
    ],
)
def test_classify_four_outcomes_including_oos_only(value, previous, limits, oot, oos):
    flags = gen.classify(value, previous, limits)
    assert (flags["oot"], flags["oos"]) == (oot, oos)


@pytest.mark.parametrize("value", [96.0, 100.0])
def test_classify_value_on_spec_limit_is_not_oos(value):
    assert gen.classify(value, value, WIDE)["oos"] is False


@pytest.mark.parametrize("value", [97.2, 98.8])
def test_classify_value_on_control_limit_is_not_oot(value):
    assert gen.classify(value, value, NARROW)["oot"] is False


def test_classify_mr_signal_is_independent_of_i_and_spec():
    flags = gen.classify(98.6, 97.4, NARROW)  # both inside limits, MR 1.2 > 1.0
    assert (flags["oot"], flags["oos"], flags["mr_signal"]) == (False, False, True)
