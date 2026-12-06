"""Tests for spc.py: I-MR formulas, frozen limits and the baseline gate (TEST_PLAN §5).

Reference values are calculated by hand (shown in the comments), not with the code under test.
"""

import dataclasses

import numpy as np
import pandas as pd
import pytest

from qc_oot_monitor import config, spc
from qc_oot_monitor.spc import Status

TOL = 1e-9

# Hand-calculated reference A: x = 10, 12, 11, 15, 13
#   MR = |12-10|, |11-12|, |15-11|, |13-15| = 2, 1, 4, 2
#   mean = 61 / 5 = 12.2          MR̄ = 9 / 4 = 2.25 (n − 1 = 4, first MR undefined)
#   I UCL = 12.2 + 2.66·2.25 = 12.2 + 5.985 = 18.185
#   I LCL = 12.2 − 5.985 = 6.215
#   MR UCL = 3.267·2.25 = 7.35075, MR LCL = 0
SERIES_A = [10.0, 12.0, 11.0, 15.0, 13.0]

# Hand-calculated reference B: 30 values alternating 97.9, 98.1
#   mean = (15·97.9 + 15·98.1) / 30 = 98.0      every MR = 0.2  →  MR̄ = 0.2
#   I UCL = 98.0 + 2.66·0.2 = 98.532   I LCL = 97.468   MR UCL = 3.267·0.2 = 0.6534
SERIES_B = [97.9, 98.1] * 15


def ids(n: int) -> list[str]:
    return [f"S{i:02d}" for i in range(1, n + 1)]


def status(result: spc.GateResult, code: str) -> Status:
    return next(c.status for c in result.conditions if c.code == code)


def condition(result: spc.GateResult, code: str) -> spc.GateCondition:
    return next(c for c in result.conditions if c.code == code)


# --- T-SPC-01: moving ranges ------------------------------------------------------------
def test_spc_01_moving_ranges_hand_values():
    assert spc.moving_ranges(SERIES_A).tolist() == [2.0, 1.0, 4.0, 2.0]


def test_moving_ranges_has_n_minus_1_values():
    assert len(spc.moving_ranges(SERIES_B)) == 29
    assert spc.moving_ranges([5.0]).size == 0


# --- T-SPC-02 / 03: mean, MR̄ and limits ------------------------------------------------
def test_spc_02_03_limits_match_hand_calculation_a():
    limits = spc.compute_imr_limits(SERIES_A)
    assert limits.n == 5
    assert limits.mean == pytest.approx(12.2, abs=TOL)
    assert limits.mr_bar == pytest.approx(2.25, abs=TOL)
    assert limits.i_cl == pytest.approx(12.2, abs=TOL)
    assert limits.i_ucl == pytest.approx(18.185, abs=TOL)
    assert limits.i_lcl == pytest.approx(6.215, abs=TOL)
    assert limits.mr_cl == pytest.approx(2.25, abs=TOL)
    assert limits.mr_ucl == pytest.approx(7.35075, abs=TOL)
    assert limits.mr_lcl == 0.0


def test_spc_02_03_limits_match_hand_calculation_b():
    limits = spc.compute_imr_limits(SERIES_B)
    assert limits.mean == pytest.approx(98.0, abs=TOL)
    assert limits.mr_bar == pytest.approx(0.2, abs=TOL)
    assert limits.i_ucl == pytest.approx(98.532, abs=TOL)
    assert limits.i_lcl == pytest.approx(97.468, abs=TOL)
    assert limits.mr_ucl == pytest.approx(0.6534, abs=TOL)


def test_mr_bar_excludes_the_undefined_first_mr():
    # x = 1, 3: one MR = 2. Dividing by n (=2) would give 1.0; the correct n − 1 gives 2.0
    assert spc.compute_imr_limits([1.0, 3.0]).mr_bar == pytest.approx(2.0, abs=TOL)


def test_full_precision_no_rounding():
    # x = 0.1, 0.2, 0.4: mean = 0.7/3 = 0.2333…, MR̄ = (0.1 + 0.2)/2 = 0.15
    limits = spc.compute_imr_limits([0.1, 0.2, 0.4])
    assert limits.mean == pytest.approx(0.7 / 3, abs=1e-15)
    assert limits.mean != round(limits.mean, config.DISPLAY_DECIMALS)
    assert limits.i_ucl == pytest.approx(0.7 / 3 + 2.66 * 0.15, abs=1e-15)


def test_limits_agree_with_independent_generator_oracle():
    import generate_demo_data as gen

    data, oracle, _ = gen.build_dataset()
    baseline = data.loc[data["Phase"] == "baseline", "Result"].to_numpy()
    limits = spc.compute_imr_limits(baseline)
    assert limits.mean == pytest.approx(oracle.mean, abs=TOL)
    assert limits.mr_bar == pytest.approx(oracle.mr_bar, abs=TOL)
    assert limits.i_lcl == pytest.approx(oracle.lcl_i, abs=TOL)
    assert limits.i_ucl == pytest.approx(oracle.ucl_i, abs=TOL)
    assert limits.mr_ucl == pytest.approx(oracle.ucl_mr, abs=TOL)
    # The values in the Phase 03 manifest (rounded there for display only)
    assert [round(v, 4) for v in (limits.i_lcl, limits.mean, limits.i_ucl, limits.mr_ucl)] == [
        97.1199,
        98.0160,
        98.9121,
        1.1006,
    ]


def test_formula_function_has_no_minimum_30_policy():
    assert spc.compute_imr_limits(SERIES_A).n == 5  # formulas work with 5 values …
    gate = spc.evaluate_baseline_gate(SERIES_A, ids(5), lsl=0.0, usl=100.0)
    assert status(gate, "G1") is Status.FAIL  # … but the policy rejects them


@pytest.mark.parametrize("bad", [[], [98.0], [98.0, float("nan")], [98.0, float("inf")]])
def test_formula_function_rejects_too_few_or_non_finite(bad):
    with pytest.raises(ValueError):
        spc.compute_imr_limits(bad)


def test_limits_are_not_clamped_to_specification():
    # x alternates 96.5, 99.5: mean 98, MR̄ 3 → I UCL = 98 + 7.98 = 105.98, LCL = 90.02
    values = [96.5, 99.5] * 15
    gate = spc.evaluate_baseline_gate(values, ids(30))
    assert gate.passed
    assert gate.limits.i_ucl == pytest.approx(105.98, abs=TOL)  # above USL and above 100
    assert gate.limits.i_lcl == pytest.approx(90.02, abs=TOL)  # below LSL


# --- T-SPC-04 / 05: frozen limits and monitoring MR -------------------------------------
def test_spc_05_first_monitoring_mr_uses_last_baseline():
    # last baseline 13 → monitoring 16, 15: MR = |16-13|, |15-16| = 3, 1
    assert spc.monitoring_moving_ranges(13.0, [16.0, 15.0]).tolist() == [3.0, 1.0]


def make_frame(baseline: list[float], monitoring: list[float]) -> pd.DataFrame:
    n = len(baseline) + len(monitoring)
    return pd.DataFrame(
        {
            "Sample_ID": ids(n),
            "Date": pd.date_range("2026-01-05", periods=n, freq="D"),
            "Product": "DEMO-P01",
            "Test": "Purity",
            "Result": baseline + monitoring,
            "Phase": ["baseline"] * len(baseline) + ["monitoring"] * len(monitoring),
        }
    )


@pytest.mark.parametrize("monitoring", [[98.0], [95.0, 99.9, 50.0], [100.0] * 40])
def test_spc_04_monitoring_rows_do_not_change_limits(monitoring):
    reference = spc.evaluate_baseline(make_frame(SERIES_B, []), min_n=30)
    with_monitoring = spc.evaluate_baseline(make_frame(SERIES_B, monitoring))
    assert reference.limits == with_monitoring.limits
    assert with_monitoring.limits.i_ucl == pytest.approx(98.532, abs=TOL)


def test_frozen_limits_cannot_be_modified():
    limits = spc.compute_imr_limits(SERIES_B)
    with pytest.raises(dataclasses.FrozenInstanceError):
        limits.i_ucl = 120.0  # type: ignore[misc]


def test_monitoring_mr_function_does_not_touch_limits():
    limits = spc.compute_imr_limits(SERIES_B)
    before = dataclasses.asdict(limits)
    spc.monitoring_moving_ranges(SERIES_B[-1], [95.0, 99.0])
    assert dataclasses.asdict(limits) == before


def test_calculation_is_deterministic():
    assert spc.compute_imr_limits(SERIES_B) == spc.compute_imr_limits(list(SERIES_B))


def test_split_phases_keeps_file_order_and_does_not_modify_input():
    df = make_frame(SERIES_B, [98.0, 97.0])
    before = df.copy(deep=True)
    baseline, monitoring = spc.split_phases(df)
    pd.testing.assert_frame_equal(df, before)
    assert baseline["Sample_ID"].tolist() == ids(30)
    assert monitoring["Sample_ID"].tolist() == ["S31", "S32"]


# --- Gate G1–G5 (T-GATE) ----------------------------------------------------------------
def test_gate_01_valid_baseline_passes_and_releases_limits():
    gate = spc.evaluate_baseline_gate(SERIES_B, ids(30))
    assert gate.passed and gate.failed == ()
    assert [c.code for c in gate.conditions] == ["G1", "G2", "G3", "G4", "G5"]
    assert gate.limits == spc.compute_imr_limits(SERIES_B)


def test_gate_02_g1_29_points_fail_only_g1():
    gate = spc.evaluate_baseline_gate(SERIES_B[:29], ids(29))
    assert [c.code for c in gate.failed] == ["G1"]
    assert "Only 29" in condition(gate, "G1").message
    assert gate.limits is None  # analysis blocked


def test_gate_03_g2_point_below_lsl_fails_with_sample_id():
    # Same series B, with LSL 97.95: the 15 points of 97.9 are OOS. I/MR limits are unchanged.
    gate = spc.evaluate_baseline_gate(SERIES_B, ids(30), lsl=97.95)
    assert [c.code for c in gate.failed] == ["G2"]
    assert condition(gate, "G2").sample_ids == tuple(ids(30)[0::2])
    assert gate.limits is None


def test_gate_03b_single_oos_point_is_named():
    values = list(SERIES_B)
    values[4] = 95.5  # below LSL 96 (also an I signal and MR signal)
    gate = spc.evaluate_baseline_gate(values, ids(30))
    assert condition(gate, "G2").sample_ids == ("S05",)
    assert not gate.passed


def test_gate_04_point_exactly_on_lsl_passes():
    gate = spc.evaluate_baseline_gate(SERIES_B, ids(30), lsl=97.9, usl=98.1)
    assert status(gate, "G2") is Status.PASS
    assert gate.passed


def test_gate_05_g3_zero_mr_bar_fails_and_g4_g5_not_evaluated():
    gate = spc.evaluate_baseline_gate([98.0] * 30, ids(30))
    assert status(gate, "G3") is Status.FAIL
    assert status(gate, "G4") is Status.NOT_EVALUATED
    assert status(gate, "G5") is Status.NOT_EVALUATED
    assert gate.limits is None


def test_gate_06_g4_trend_fails_only_g4():
    # x_i = 97 + 0.1·i (i = 0…29): every MR = 0.1, mean = 98.45
    # I limits = 98.45 ± 0.266 → 98.184 … 98.716. MR UCL = 0.3267 ≥ 0.1 (G5 passes).
    values = [97.0 + 0.1 * i for i in range(30)]
    gate = spc.evaluate_baseline_gate(values, ids(30))
    assert [c.code for c in gate.failed] == ["G4"]
    flagged = condition(gate, "G4").sample_ids
    assert "S01" in flagged and "S30" in flagged and "S15" not in flagged


def test_gate_07_g5_single_jump_fails_only_g5():
    # 98.0/98.1 alternating, with points 15–16 = 97.85 → 98.25 (a jump of 0.40).
    # mean = 98.05, MR̄ = 3.5/29 ≈ 0.12069, UCL_MR ≈ 0.39429 < 0.40 → G5 fails.
    # I limits ≈ 97.729 … 98.371, all points inside → G4 passes.
    values = [98.0, 98.1] * 15
    values[14], values[15] = 97.85, 98.25
    gate = spc.evaluate_baseline_gate(values, ids(30))
    assert [c.code for c in gate.failed] == ["G5"]
    assert condition(gate, "G5").sample_ids == ("S16",)


def test_gate_08_several_failures_reported_together():
    values = [97.0 + 0.1 * i for i in range(29)]  # 29 points (G1) and a trend (G4)
    gate = spc.evaluate_baseline_gate(values, ids(29), usl=99.5)  # 99.6…99.8 above USL (G2)
    assert {c.code for c in gate.failed} == {"G1", "G2", "G4"}


@pytest.mark.parametrize("values", [[], [98.0]])
def test_insufficient_data_blocks_analysis(values):
    gate = spc.evaluate_baseline_gate(values, ids(len(values)))
    assert status(gate, "G1") is Status.FAIL
    assert status(gate, "G3") is Status.FAIL
    assert status(gate, "G4") is Status.NOT_EVALUATED
    assert gate.limits is None


def test_values_exactly_on_both_spec_limits_pass():
    # x = 0, 1, 0, 1 with LSL = 0 and USL = 1: every point is exactly on a spec limit
    gate = spc.evaluate_baseline_gate([0.0, 1.0, 0.0, 1.0], ids(4), lsl=0.0, usl=1.0, min_n=4)
    assert status(gate, "G2") is Status.PASS
    assert gate.passed


def test_gate_09_failed_gate_does_not_change_or_remove_baseline():
    df = make_frame([98.0] * 30, [97.0])
    before = df.copy(deep=True)
    gate = spc.evaluate_baseline(df)
    assert not gate.passed
    pd.testing.assert_frame_equal(df, before)  # same 31 rows, same values

    values = np.array([97.0 + 0.1 * i for i in range(30)])  # fails G4
    original = values.copy()
    assert not spc.evaluate_baseline_gate(values, ids(30)).passed
    np.testing.assert_array_equal(values, original)  # nothing removed or changed


def test_gate_result_invariant_limits_only_when_passed():
    limits = spc.compute_imr_limits(SERIES_B)
    failed = spc.GateCondition("G1", "Enough data", Status.FAIL, "x")
    with pytest.raises(ValueError):
        spc.GateResult((failed,), limits)


def test_gate_rejects_invalid_configuration_and_mismatched_ids():
    with pytest.raises(ValueError, match="Invalid gate configuration"):
        spc.evaluate_baseline_gate(SERIES_B, ids(30), lsl=100.0, usl=96.0)
    with pytest.raises(ValueError, match="sample IDs"):
        spc.evaluate_baseline_gate(SERIES_B, ids(29))


def test_demo_dataset_passes_gate_with_real_sample_ids():
    import generate_demo_data as gen

    data, _, _ = gen.build_dataset()
    gate = spc.evaluate_baseline(data)
    assert gate.passed
    assert gate.limits.n == 30


def test_gate_messages_are_plain_ascii_for_the_windows_console():
    # The CMD console (cp1255) cannot print characters such as "≥" or "MR̄" (E-006).
    gates = [
        spc.evaluate_baseline_gate(SERIES_B, ids(30)),
        spc.evaluate_baseline_gate([98.0] * 30, ids(30)),
        spc.evaluate_baseline_gate([97.0 + 0.1 * i for i in range(29)], ids(29), usl=99.5),
    ]
    for gate in gates:
        for c in gate.conditions:
            c.message.encode("ascii")


def test_gate_messages_round_values_for_display_only():
    values = [97.0 + 0.1 * i for i in range(30)]  # G4 fails; limits 98.184 … 98.716
    gate = spc.evaluate_baseline_gate(values, ids(30))
    message = condition(gate, "G4").message
    assert "98.184 to 98.716" in message
    assert "98.18400000" not in message  # no full-precision noise in the text
