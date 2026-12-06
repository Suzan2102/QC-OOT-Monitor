"""Tests for detection.py: independent OOT/OOS flags for monitoring rows (TEST_PLAN §6).

Controlled limits are built by hand, so every expected flag can be checked by eye.
Values used for "exactly on the limit" are exactly representable in binary (97.0, 0.5, ...).
"""

import math

import pandas as pd
import pytest

from qc_oot_monitor import detection, spc
from qc_oot_monitor.detection import Category, MonitoringBlockedError, classify_point


def make_limits(i_lcl: float, i_ucl: float, mr_ucl: float) -> spc.ImrLimits:
    mean = (i_lcl + i_ucl) / 2
    mr_bar = mr_ucl / 3.267
    return spc.ImrLimits(
        n=30,
        mean=mean,
        mr_bar=mr_bar,
        i_cl=mean,
        i_ucl=i_ucl,
        i_lcl=i_lcl,
        mr_cl=mr_bar,
        mr_ucl=mr_ucl,
        mr_lcl=0.0,
    )


# Spec is the default 96-100 %.
NARROW = make_limits(97.0, 99.0, 1.0)  # control limits inside the spec
WIDE = make_limits(95.0, 101.0, 1.0)  # control limits wider than the spec (allows OOS only)


# --- All 8 combinations of (i_signal, mr_signal, oos) -----------------------------------
@pytest.mark.parametrize(
    ("limits", "result", "mr", "i_signal", "mr_signal", "oos", "category"),
    [
        (NARROW, 98.0, 0.5, False, False, False, Category.NORMAL),
        (WIDE, 95.5, 0.5, False, False, True, Category.OOS),  # OOS only
        (NARROW, 98.0, 1.5, False, True, False, Category.OOT),  # MR only
        (WIDE, 95.5, 1.5, False, True, True, Category.OOT_AND_OOS),
        (NARROW, 99.5, 0.5, True, False, False, Category.OOT),  # I only, inside spec
        (NARROW, 95.5, 0.5, True, False, True, Category.OOT_AND_OOS),
        (NARROW, 99.5, 1.5, True, True, False, Category.OOT),
        (NARROW, 100.5, 1.5, True, True, True, Category.OOT_AND_OOS),
    ],
)
def test_all_eight_flag_combinations(limits, result, mr, i_signal, mr_signal, oos, category):
    flags = classify_point(result, mr, limits)
    assert (flags.i_signal, flags.mr_signal, flags.oos) == (i_signal, mr_signal, oos)
    assert flags.oot == (i_signal or mr_signal)
    assert flags.category is category


def test_oos_only_upper_side():
    flags = classify_point(100.5, 0.5, WIDE)
    assert (flags.oot, flags.oos, flags.category) == (False, True, Category.OOS)


# --- Equality is not an exceedance -------------------------------------------------------
@pytest.mark.parametrize("result", [97.0, 99.0])
def test_result_exactly_on_i_limit_is_not_i_signal(result):
    assert classify_point(result, 0.5, NARROW).i_signal is False


@pytest.mark.parametrize("result", [96.0, 100.0])
def test_result_exactly_on_spec_limit_is_not_oos(result):
    flags = classify_point(result, 0.5, WIDE)
    assert flags.oos is False and flags.category is Category.NORMAL


def test_mr_exactly_on_ucl_mr_is_not_mr_signal():
    assert classify_point(98.0, 1.0, NARROW).mr_signal is False


def test_smallest_step_above_limit_is_a_signal_and_shown_as_less_than_0_001():
    just_above = math.nextafter(99.0, math.inf)
    flags = classify_point(just_above, 0.5, NARROW)
    assert flags.i_signal is True
    assert "by <0.001" in flags.explanation


def test_mr_from_two_decimal_results_carries_float_error_and_is_not_rounded():
    # 98.69 - 97.34 is 1.3499999999999943 in binary, not 1.35. No rounding before comparing:
    mr = abs(98.69 - 97.34)
    assert mr != 1.35
    assert classify_point(98.0, mr, make_limits(97.0, 99.0, 1.35)).mr_signal is False


# --- Independence ------------------------------------------------------------------------
def test_spec_change_does_not_change_i_or_mr_signal():
    a = classify_point(99.5, 1.5, NARROW, lsl=96.0, usl=100.0)
    b = classify_point(99.5, 1.5, NARROW, lsl=99.6, usl=99.9)
    assert (a.i_signal, a.mr_signal) == (b.i_signal, b.mr_signal) == (True, True)
    assert (a.oos, b.oos) == (False, True)


def test_control_limit_change_does_not_change_oos():
    a = classify_point(95.5, 0.5, NARROW)
    b = classify_point(95.5, 0.5, WIDE)
    assert a.oos is b.oos is True
    assert (a.i_signal, b.i_signal) == (True, False)


# --- Explanations ------------------------------------------------------------------------
def test_explanation_names_limit_and_difference():
    flags = classify_point(99.46, 1.73, make_limits(97.12, 98.912, 1.101))
    assert flags.explanation == (
        "Result 99.460 is above UCL_I 98.912 by 0.548. "
        "MR 1.730 is above UCL_MR 1.101 by 0.629. "
        "Within specification 96-100 %."
    )


def test_explanation_for_below_lsl():
    flags = classify_point(95.2, 2.0, make_limits(97.12, 98.912, 1.101))
    assert "Result 95.200 is below LCL_I 97.120 by 1.920." in flags.explanation
    assert "Result is below LSL 96 % by 0.800 (OOS)." in flags.explanation


def test_explanation_is_deterministic_and_ascii():
    first = classify_point(95.5, 1.5, WIDE).explanation
    assert first == classify_point(95.5, 1.5, WIDE).explanation
    first.encode("ascii")


def test_explanation_contains_no_quality_decision():
    text = classify_point(100.5, 1.5, NARROW).explanation.lower()
    for word in ("reject", "release", "investigate", "fail", "pass"):
        assert word not in text


# --- detect_monitoring on a DataFrame ----------------------------------------------------
SERIES_B = [97.9, 98.1] * 15  # mean 98.0, MR-bar 0.2 -> I 97.468-98.532, UCL_MR 0.6534


def make_frame(baseline: list[float], monitoring: list[float]) -> pd.DataFrame:
    n = len(baseline) + len(monitoring)
    return pd.DataFrame(
        {
            "Sample_ID": [f"S{i:02d}" for i in range(1, n + 1)],
            "Date": pd.date_range("2026-01-05", periods=n, freq="D"),
            "Product": "DEMO-P01",
            "Test": "Purity",
            "Result": baseline + monitoring,
            "Phase": ["baseline"] * len(baseline) + ["monitoring"] * len(monitoring),
        }
    )


def test_only_monitoring_rows_are_flagged_and_first_mr_uses_last_baseline():
    df = make_frame(SERIES_B, [97.4, 97.5, 98.0])
    out = detection.detect_monitoring(df, spc.evaluate_baseline(df))
    assert out["Sample_ID"].tolist() == ["S31", "S32", "S33"]
    assert list(out.columns) == list(detection.RESULT_COLUMNS)
    # last baseline 98.1 -> 97.4: MR = 0.7 > 0.6534 and 97.4 < LCL 97.468 (OOT).
    # 97.5 is inside 97.468-98.532 with MR 0.1, and 98.0 with MR 0.5: both NORMAL.
    assert out["MR"].tolist() == pytest.approx([0.7, 0.1, 0.5], abs=1e-9)
    assert out["category"].tolist() == ["OOT", "NORMAL", "NORMAL"]
    assert out["mr_signal"].tolist() == [True, False, False]
    assert out["i_signal"].tolist() == [True, False, False]


def test_failed_gate_blocks_detection():
    df = make_frame([98.0] * 30, [97.0])
    gate = spc.evaluate_baseline(df)
    with pytest.raises(MonitoringBlockedError, match="G3"):
        detection.detect_monitoring(df, gate)


def test_input_is_not_modified():
    df = make_frame(SERIES_B, [99.0, 95.0])
    before = df.copy(deep=True)
    detection.detect_monitoring(df, spc.evaluate_baseline(df))
    pd.testing.assert_frame_equal(df, before)


def test_detection_is_deterministic():
    df = make_frame(SERIES_B, [99.0, 95.0, 98.0])
    gate = spc.evaluate_baseline(df)
    pd.testing.assert_frame_equal(
        detection.detect_monitoring(df, gate), detection.detect_monitoring(df, gate)
    )


def test_invalid_spec_is_rejected():
    df = make_frame(SERIES_B, [98.0])
    with pytest.raises(ValueError, match="Invalid specification"):
        detection.detect_monitoring(df, spc.evaluate_baseline(df), lsl=100.0, usl=96.0)


# --- Demo dataset (Phase 03), built in memory --------------------------------------------
def test_demo_dataset_matches_manifest_flags():
    import generate_demo_data as gen

    data, _, expected = gen.build_dataset()
    out = detection.detect_monitoring(data, spc.evaluate_baseline(data))
    assert len(out) == 20
    # Manifest column mapping (D-022): Expected_OOT is the I-chart signal only.
    assert out["i_signal"].tolist() == expected["Expected_OOT"].tolist()
    assert out["mr_signal"].tolist() == expected["Expected_MR_signal"].tolist()
    assert out["oos"].tolist() == expected["Expected_OOS"].tolist()
    assert out["MR"].round(2).tolist() == expected["MR"].tolist()


def test_demo_dataset_categories_and_no_oos_only():
    import generate_demo_data as gen

    data, _, _ = gen.build_dataset()
    out = detection.detect_monitoring(data, spc.evaluate_baseline(data))
    by_position = dict(enumerate(out["category"], start=1))
    assert [p for p, c in by_position.items() if c == "OOT"] == [4, 5, 8, 9, 13, 16, 17]
    assert [p for p, c in by_position.items() if c == "OOT_AND_OOS"] == [12]
    # The demo limits (about 97.12-98.91) lie inside the spec, so OOS only cannot occur (D-016).
    assert "OOS" not in set(out["category"])
