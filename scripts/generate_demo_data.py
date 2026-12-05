"""Generate a reproducible synthetic QC workbook for DEMO-P01 / Purity (%).

SYNTHETIC DATA ONLY. No real company, product, batch or laboratory data.

The workbook and its Markdown manifest are written ONLY to the external path given
by --output. Paths inside the project directory are refused, and existing files are
never overwritten unless --overwrite is given.

Usage (Windows CMD):
    python scripts\\generate_demo_data.py --output "C:\\...\\QC_DATA\\DEMO-P01\\Purity.xlsx"

The I-MR checks in this script are a small, independent "oracle" used only to
accept the fixture and to write the expected scenarios into the manifest.
The application's own calculations (src/qc_oot_monitor/spc.py, Phase 05) are separate.
"""

import argparse
import os
import sys
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# --- Fixture definition (synthetic, fixed) ---------------------------------------
SEED = 20261205
PRODUCT = "DEMO-P01"
TEST = "Purity"
UNIT = "%"
LSL = 96.0
USL = 100.0
TARGET_MEAN = 98.0
PROCESS_SD = 0.3
N_BASELINE = 30
N_MONITORING = 20
DECIMALS = 2
START_DATE = date(2026, 1, 5)
SHEET_NAME = "QC_RESULTS"
COLUMNS = ["Sample_ID", "Date", "Product", "Test", "Result", "Phase"]
RESULT_MIN, RESULT_MAX = 0.0, 100.0

# I-MR constants for moving ranges of 2 observations
I_FACTOR = 2.66  # 3 / d2, d2 = 1.128
MR_FACTOR = 3.267  # D4

# --- Monitoring scenarios ------------------------------------------------------------
NORMAL = "normal"
CARRY_OVER = "normal (MR carry-over after previous signal)"
HIGH_I = "high I signal inside spec"
LOW_I = "low I signal inside spec"
BELOW_LSL = "below LSL"
MR_PAIR_START = "MR-only pair: first point"
MR_ONLY = "deliberate MR-only signal"

# 1-based monitoring position -> designed scenario. All other positions are NORMAL.
DESIGN = {4: HIGH_I, 8: LOW_I, 12: BELOW_LSL, 15: MR_PAIR_START, 16: MR_ONLY}
SIGNAL_SCENARIOS = {HIGH_I, LOW_I, BELOW_LSL, MR_ONLY}


class FixtureError(RuntimeError):
    """The generated data does not meet the fixture requirements."""


@dataclass(frozen=True)
class Limits:
    """Frozen I-MR limits calculated from the baseline only."""

    mean: float
    mr_bar: float
    lcl_i: float
    ucl_i: float
    ucl_mr: float


# --- Independent I-MR oracle ---------------------------------------------------------
def moving_ranges(values: np.ndarray) -> np.ndarray:
    """Absolute differences between consecutive values."""
    return np.abs(np.diff(np.asarray(values, dtype=float)))


def compute_limits(baseline: np.ndarray) -> Limits:
    """I-MR limits from baseline values only."""
    values = np.asarray(baseline, dtype=float)
    mean = float(values.mean())
    mr_bar = float(moving_ranges(values).mean())
    return Limits(
        mean=mean,
        mr_bar=mr_bar,
        lcl_i=mean - I_FACTOR * mr_bar,
        ucl_i=mean + I_FACTOR * mr_bar,
        ucl_mr=MR_FACTOR * mr_bar,
    )


def check_baseline(baseline: np.ndarray, lsl: float = LSL, usl: float = USL) -> list[str]:
    """Return the list of failed baseline acceptance conditions (empty list = accepted)."""
    values = np.asarray(baseline, dtype=float)
    problems: list[str] = []
    if len(values) < N_BASELINE:
        problems.append(f"G1: only {len(values)} baseline observations (minimum {N_BASELINE})")
    if ((values < lsl) | (values > usl)).any():
        problems.append("G2: baseline observation outside specification")
    mrs = moving_ranges(values)
    if len(mrs) == 0 or float(mrs.mean()) <= 0:
        problems.append("G3: average moving range is not greater than zero")
        return problems  # limits cannot be computed; G4/G5 not evaluated
    limits = compute_limits(values)
    if ((values < limits.lcl_i) | (values > limits.ucl_i)).any():
        problems.append("G4: baseline I point outside I-chart control limits")
    if (mrs > limits.ucl_mr).any():
        problems.append("G5: baseline moving range above MR-chart UCL")
    return problems


def classify(
    value: float, previous: float, limits: Limits, lsl: float = LSL, usl: float = USL
) -> dict[str, float | bool]:
    """Independent single-point flags. Values exactly on a limit are not flagged."""
    mr = abs(value - previous)
    return {
        "mr": mr,
        "oot": value < limits.lcl_i or value > limits.ucl_i,
        "oos": value < lsl or value > usl,
        "mr_signal": mr > limits.ucl_mr,
    }


# --- Data construction ---------------------------------------------------------------
def designed_value(scenario: str, limits: Limits) -> float:
    """Place a designed monitoring value relative to the frozen limits."""
    if scenario == HIGH_I:
        value = limits.ucl_i + 0.5 * (USL - limits.ucl_i)
    elif scenario == LOW_I:
        value = limits.lcl_i - 0.5 * (limits.lcl_i - LSL)
    elif scenario == BELOW_LSL:
        value = LSL - 0.8
    elif scenario == MR_PAIR_START:
        value = limits.mean - 0.75 * (limits.mean - limits.lcl_i)
    elif scenario == MR_ONLY:
        value = limits.mean + 0.75 * (limits.ucl_i - limits.mean)
    else:
        raise ValueError(f"Unknown scenario: {scenario}")
    return round(value, DECIMALS)


def expected_scenarios(
    baseline: np.ndarray, monitoring: np.ndarray, limits: Limits
) -> pd.DataFrame:
    """Expected flags for every monitoring observation (for the manifest)."""
    rows = []
    previous = float(baseline[-1])
    previous_scenario = None
    for position, value in enumerate(monitoring, start=1):
        flags = classify(float(value), previous, limits)
        scenario = DESIGN.get(position, NORMAL)
        if scenario == NORMAL and flags["mr_signal"] and previous_scenario in SIGNAL_SCENARIOS:
            scenario = CARRY_OVER
        rows.append(
            {
                "Position": position,
                "Result": float(value),
                "MR": round(float(flags["mr"]), DECIMALS),
                "Scenario": scenario,
                "Expected_OOT": bool(flags["oot"]),
                "Expected_OOS": bool(flags["oos"]),
                "Expected_MR_signal": bool(flags["mr_signal"]),
            }
        )
        previous = float(value)
        previous_scenario = scenario
    return pd.DataFrame(rows)


def verify_scenarios(expected: pd.DataFrame) -> list[str]:
    """Check that each scenario has exactly the intended flags."""
    wanted = {
        NORMAL: (False, False, False),
        CARRY_OVER: (False, False, True),
        HIGH_I: (True, False, None),
        LOW_I: (True, False, None),
        BELOW_LSL: (True, True, None),
        MR_PAIR_START: (False, False, False),
        MR_ONLY: (False, False, True),
    }
    problems = []
    for row in expected.itertuples(index=False):
        oot, oos, mr_signal = wanted[row.Scenario]
        actual = (row.Expected_OOT, row.Expected_OOS, row.Expected_MR_signal)
        if (
            actual[0] != oot
            or actual[1] != oos
            or (mr_signal is not None and actual[2] != mr_signal)
        ):
            problems.append(f"position {row.Position} ({row.Scenario}) has flags {actual}")
        if not RESULT_MIN <= row.Result <= RESULT_MAX:
            problems.append(f"position {row.Position} result {row.Result} outside 0-100")
    for scenario in (HIGH_I, LOW_I, BELOW_LSL, MR_ONLY):
        if scenario not in set(expected["Scenario"]):
            problems.append(f"missing scenario: {scenario}")
    return problems


def build_dataset(seed: int = SEED) -> tuple[pd.DataFrame, Limits, pd.DataFrame]:
    """Build the workbook rows, frozen limits and expected scenarios. Deterministic."""
    rng = np.random.default_rng(seed)
    baseline = np.round(rng.normal(TARGET_MEAN, PROCESS_SD, N_BASELINE), DECIMALS)
    problems = check_baseline(baseline)
    if problems:
        raise FixtureError("Baseline rejected: " + "; ".join(problems))
    limits = compute_limits(baseline)

    monitoring = np.round(rng.normal(TARGET_MEAN, PROCESS_SD, N_MONITORING), DECIMALS)
    for position, scenario in DESIGN.items():
        monitoring[position - 1] = designed_value(scenario, limits)

    expected = expected_scenarios(baseline, monitoring, limits)
    problems = verify_scenarios(expected)
    if problems:
        raise FixtureError("Monitoring scenarios rejected: " + "; ".join(problems))

    results = np.concatenate([baseline, monitoring])
    n = len(results)
    data = pd.DataFrame(
        {
            "Sample_ID": [f"{PRODUCT}-S{i:03d}" for i in range(1, n + 1)],
            "Date": [START_DATE + timedelta(days=i) for i in range(n)],
            "Product": PRODUCT,
            "Test": TEST,
            "Result": results.astype(float),
            "Phase": ["baseline"] * N_BASELINE + ["monitoring"] * N_MONITORING,
        },
        columns=COLUMNS,
    )
    expected.insert(1, "Sample_ID", data["Sample_ID"].iloc[N_BASELINE:].to_list())
    expected.insert(2, "Date", data["Date"].iloc[N_BASELINE:].to_list())
    return data, limits, expected


# --- Files -----------------------------------------------------------------------------
def manifest_path_for(output: Path) -> Path:
    return output.with_name(f"{output.stem}_manifest.md")


def is_inside_project(path: Path) -> bool:
    return path == PROJECT_ROOT or PROJECT_ROOT in path.parents


def read_workbook(path: Path) -> pd.DataFrame:
    data = pd.read_excel(path, sheet_name=SHEET_NAME)
    data["Date"] = pd.to_datetime(data["Date"]).dt.date
    return data


def verify_written(path: Path, data: pd.DataFrame, expected: pd.DataFrame) -> list[str]:
    """Re-read the workbook and recompute everything independently."""
    problems = []
    back = read_workbook(path)
    if list(back.columns) != COLUMNS:
        return [f"columns {list(back.columns)} != {COLUMNS}"]
    if not back.equals(data):
        problems.append("workbook content differs from generated data")
    baseline = back.loc[back["Phase"] == "baseline", "Result"].to_numpy()
    monitoring = back.loc[back["Phase"] == "monitoring", "Result"].to_numpy()
    problems += check_baseline(baseline)
    recomputed = expected_scenarios(baseline, monitoring, compute_limits(baseline))
    columns = ["Result", "MR", "Expected_OOT", "Expected_OOS", "Expected_MR_signal"]
    if not recomputed[columns].equals(expected[columns]):
        problems.append("recomputed expectations differ from manifest expectations")
    return problems


def render_manifest(
    workbook_name: str, data: pd.DataFrame, limits: Limits, expected: pd.DataFrame
) -> str:
    """Deterministic Markdown manifest (no timestamps)."""
    yes = {True: "yes", False: "no"}
    counts = expected["Scenario"].value_counts()
    lines = [
        f"# Synthetic fixture manifest – {workbook_name}",
        "",
        "> **Synthetic data only.** Generated by `scripts/generate_demo_data.py`.",
        "> Expected results are recorded here, not in the workbook input columns.",
        "",
        "## Fixture",
        "",
        "| Item | Value |",
        "|---|---|",
        f"| Workbook | `{workbook_name}`, sheet `{SHEET_NAME}` |",
        f"| Columns | {', '.join(f'`{c}`' for c in COLUMNS)} |",
        f"| Product / Test / Unit | `{PRODUCT}` / `{TEST}` / `{UNIT}` |",
        f"| Random seed | `{SEED}` |",
        f"| Target mean / process SD | {TARGET_MEAN} / {PROCESS_SD} |",
        f"| Specification (synthetic) | LSL = {LSL}, USL = {USL} |",
        f"| Observations | {N_BASELINE} baseline + {N_MONITORING} monitoring = {len(data)} |",
        f"| Result range | {data['Result'].min():.2f} – {data['Result'].max():.2f} "
        "(allowed 0–100) |",
        "",
        "## Frozen baseline limits (independently computed)",
        "",
        "| Statistic | Value |",
        "|---|---|",
        f"| Mean (CL_I) | {limits.mean:.4f} |",
        f"| Average MR (CL_MR) | {limits.mr_bar:.4f} |",
        f"| LCL_I = mean − 2.66·MR̄ | {limits.lcl_i:.4f} |",
        f"| UCL_I = mean + 2.66·MR̄ | {limits.ucl_i:.4f} |",
        f"| UCL_MR = 3.267·MR̄ | {limits.ucl_mr:.4f} |",
        "",
        "## Baseline acceptance (verified before writing)",
        "",
        f"- G1: {N_BASELINE} observations (≥ {N_BASELINE}) – PASS",
        "- G2: all baseline results within specification – PASS",
        "- G3: average MR > 0 – PASS",
        "- G4: no baseline I point outside I-chart limits – PASS",
        "- G5: no baseline MR above UCL_MR – PASS",
        "",
        "## Rules used",
        "",
        "- OOT: result < LCL_I or result > UCL_I (single-point rule).",
        "- OOS: result < LSL or result > USL. Evaluated independently of OOT.",
        "- MR signal: MR > UCL_MR (display only in the MVP, not an OOT flag).",
        "- Values exactly on a limit are not flagged.",
        "- MR of the first monitoring point uses the last baseline point.",
        "",
        "## Expected monitoring results",
        "",
        "| # | Sample_ID | Date | Result | MR | Scenario | OOT | OOS | MR signal |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for row in expected.itertuples(index=False):
        lines.append(
            f"| {row.Position} | {row.Sample_ID} | {row.Date.isoformat()} | {row.Result:.2f} "
            f"| {row.MR:.2f} | {row.Scenario} | {yes[row.Expected_OOT]} "
            f"| {yes[row.Expected_OOS]} | {yes[row.Expected_MR_signal]} |"
        )
    lines += [
        "",
        "## Scenario summary",
        "",
        "| Scenario | Count |",
        "|---|---|",
    ]
    for scenario in (NORMAL, CARRY_OVER, HIGH_I, LOW_I, BELOW_LSL, MR_PAIR_START, MR_ONLY):
        lines.append(f"| {scenario} | {int(counts.get(scenario, 0))} |")
    lines += [
        "",
        "## Notes",
        "",
        "- With these limits the I-chart limits lie inside the specification, so an",
        "  **OOS-only** result cannot occur in this dataset. OOS-only is covered by dedicated",
        "  unit tests with suitable synthetic limits (decision D-016).",
        "- The below-LSL result is therefore both OOS and OOT.",
        "- A single spike creates MR signals on its own row and on the next row",
        "  (`MR carry-over`). The deliberate MR-only signal is the jump inside the I limits.",
        "",
    ]
    return "\n".join(lines)


# --- Command line ------------------------------------------------------------------------
def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate the synthetic DEMO-P01 Purity workbook (external path only)."
    )
    parser.add_argument(
        "--output", required=True, help="Full path of the .xlsx file, outside the project."
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow replacing an existing workbook and manifest.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    output = Path(args.output).expanduser().resolve()
    manifest = manifest_path_for(output)

    if output.suffix.lower() != ".xlsx":
        print(f"ERROR: --output must end with .xlsx: {output}", file=sys.stderr)
        return 1
    if is_inside_project(output):
        print(f"ERROR: refusing to write inside the project: {output}", file=sys.stderr)
        return 1
    existing = [p for p in (output, manifest) if p.exists()]
    if existing and not args.overwrite:
        names = ", ".join(str(p) for p in existing)
        print(f"ERROR: file already exists (use --overwrite to replace): {names}", file=sys.stderr)
        return 1

    try:
        data, limits, expected = build_dataset()
    except FixtureError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    output.parent.mkdir(parents=True, exist_ok=True)
    temp = output.with_name(f"{output.stem}.tmp.xlsx")
    with pd.ExcelWriter(temp, engine="openpyxl") as writer:
        data.to_excel(writer, sheet_name=SHEET_NAME, index=False)
    problems = verify_written(temp, data, expected)
    if problems:
        temp.unlink(missing_ok=True)
        print("ERROR: verification failed: " + "; ".join(problems), file=sys.stderr)
        return 1
    try:
        os.replace(temp, output)
    except PermissionError:
        temp.unlink(missing_ok=True)
        print(f"ERROR: cannot replace {output}. Is it open in Excel?", file=sys.stderr)
        return 1
    manifest.write_text(render_manifest(output.name, data, limits, expected), encoding="utf-8")

    print(f"Workbook : {output}")
    print(f"Manifest : {manifest}")
    print(f"Rows     : {N_BASELINE} baseline + {N_MONITORING} monitoring")
    print(
        f"Limits   : LCL_I={limits.lcl_i:.4f}  CL={limits.mean:.4f}  "
        f"UCL_I={limits.ucl_i:.4f}  UCL_MR={limits.ucl_mr:.4f}"
    )
    print("Baseline : accepted (G1-G5 PASS); workbook re-read and verified")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
