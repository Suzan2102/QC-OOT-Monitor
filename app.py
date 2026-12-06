"""QC-OOT-Monitor - local Streamlit app (SPEC §9). Synthetic data only.

Run (Windows CMD, from the project root, with .venv active):
    python -m streamlit run app.py
Stop: press Ctrl+C in the CMD window.

The uploaded workbook is read as bytes in memory and is never written to disk.
All calculations come from the `qc_oot_monitor` package; this file only displays results.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

# Make the package in ./src importable without installing it (D-023).
_SRC = Path(__file__).resolve().parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from qc_oot_monitor import charts, config  # noqa: E402
from qc_oot_monitor.analysis import AnalysisResult, Stage, run_analysis  # noqa: E402
from qc_oot_monitor.detection import Category  # noqa: E402

RESULT_KEY = "analysis_result"
DIGEST_KEY = "analysis_digest"
UPLOAD_KEY = "upload"

# Streamlit colour names: green = NORMAL, orange (amber) = OOT, red = OOS / OOT_AND_OOS
CATEGORY_COLOR = {
    Category.NORMAL.value: "green",
    Category.OOT.value: "orange",
    Category.OOS.value: "red",
    Category.OOT_AND_OOS.value: "red",
}
CELL_STYLE = {
    Category.NORMAL.value: "background-color: #e8f5e9; color: #1b5e20",
    Category.OOT.value: "background-color: #fff3e0; color: #8a4b00",
    Category.OOS.value: "background-color: #ffebee; color: #b71c1c",
    Category.OOT_AND_OOS.value: "background-color: #ffebee; color: #b71c1c",
}
NUMBER_FORMAT = f"%.{config.DISPLAY_DECIMALS}f"


# --- Session state: never show results that belong to another (or no) file ---------------
def clear_results() -> None:
    st.session_state.pop(RESULT_KEY, None)
    st.session_state.pop(DIGEST_KEY, None)


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


# --- Display helpers ---------------------------------------------------------------------
def label(category: str) -> str:
    return f":{CATEGORY_COLOR[category]}[**{category}**]"


def style_category(value: object) -> str:
    return CELL_STYLE.get(str(value), "")


def show_header() -> None:
    st.error(
        "**SYNTHETIC DATA ONLY** - educational demo. Do not upload real company, product, "
        "batch or laboratory data.",
        icon="⚠️",
    )
    st.title("QC-OOT-Monitor")
    st.markdown(
        f"**Product:** `{config.PRODUCT}` &nbsp;·&nbsp; **Test:** {config.TEST} ({config.UNIT}) "
        f"&nbsp;·&nbsp; **Spec:** {config.LSL:g}-{config.USL:g} {config.UNIT} (fixed)"
    )


def show_validation_errors(result: AnalysisResult) -> None:
    if result.stage is Stage.LOAD_FAILED:
        st.error(f"**The file could not be read.** {result.load_error}")
        return
    lines = "\n".join(f"- `{i.rule}` {i.message}" for i in result.issues)
    st.error(
        f"**Validation failed: {len(result.issues)} problem(s).** Nothing was analysed.\n\n{lines}"
    )


def show_gate(result: AnalysisResult) -> None:
    gate = result.gate
    rows = [
        {
            "Condition": c.code,
            "Name": c.name,
            "Status": str(c.status),
            "Explanation": c.message,
            "Sample_IDs": ", ".join(c.sample_ids),
        }
        for c in gate.conditions
    ]
    if gate.passed:
        st.success("**Baseline accepted:** all gate conditions G1-G5 passed. Limits are frozen.")
    else:
        failed = ", ".join(c.code for c in gate.failed)
        st.error(
            f"**Monitoring blocked.** The baseline gate failed ({failed}). No OOT/OOS flags were "
            "produced and no baseline point was removed. Correct the baseline outside the app."
        )
    with st.expander("Baseline acceptance gate (G1-G5)", expanded=not gate.passed):
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")


def show_limits(result: AnalysisResult) -> None:
    lim = result.gate.limits
    cols = st.columns(6)
    for col, (name, value) in zip(
        cols,
        [
            ("CL (mean)", lim.i_cl),
            ("LCL_I", lim.i_lcl),
            ("UCL_I", lim.i_ucl),
            ("MR-bar", lim.mr_bar),
            ("UCL_MR", lim.mr_ucl),
            ("n baseline", lim.n),
        ],
        strict=True,
    ):
        shown = str(value) if isinstance(value, int) else f"{value:.{config.DISPLAY_DECIMALS}f}"
        col.metric(name, shown)


def show_counts(result: AnalysisResult) -> None:
    counts = result.counts
    cols = st.columns(5)
    for col, category in zip(cols, [c.value for c in Category], strict=False):
        col.metric(category, counts[category])
        col.markdown(label(category))
    cols[4].metric("TOTAL monitoring", counts["TOTAL"])


def flags_table(frame: pd.DataFrame, with_flags: bool) -> None:
    shown = frame.copy()
    shown[config.COL_DATE] = pd.to_datetime(shown[config.COL_DATE]).dt.strftime("%Y-%m-%d")
    columns = [config.COL_SAMPLE_ID, config.COL_DATE, config.COL_RESULT, "MR"]
    if with_flags:
        columns += ["i_signal", "mr_signal", "oot", "oos"]
    columns += ["category", "explanation"]
    styled = shown[columns].style.map(style_category, subset=["category"])
    st.dataframe(
        styled,
        hide_index=True,
        width="stretch",
        column_config={
            config.COL_RESULT: st.column_config.NumberColumn(format=NUMBER_FORMAT),
            "MR": st.column_config.NumberColumn(format=NUMBER_FORMAT),
            "explanation": st.column_config.TextColumn("Reason", width="large"),
        },
    )


def show_charts(result: AnalysisResult) -> None:
    limits = result.gate.limits if result.gate else None
    st.plotly_chart(charts.build_i_chart(result.data, limits, result.flags), width="stretch")
    st.plotly_chart(charts.build_mr_chart(result.data, limits, result.flags), width="stretch")


def show_result(result: AnalysisResult) -> None:
    if result.stage in (Stage.LOAD_FAILED, Stage.VALIDATION_FAILED):
        show_validation_errors(result)
        return
    st.success("Validation passed.")
    show_gate(result)
    if result.stage is Stage.GATE_FAILED:
        show_charts(result)  # baseline only, no control limits
        return
    st.subheader("Frozen control limits")
    show_limits(result)
    st.subheader("Monitoring status")
    show_counts(result)
    show_charts(result)
    st.subheader("Deviations (not NORMAL)")
    deviations = result.deviations
    if deviations.empty:
        st.info("No deviations: every monitoring result is NORMAL.")
    else:
        flags_table(deviations, with_flags=False)
    st.subheader("All monitoring results")
    flags_table(result.flags, with_flags=True)
    st.caption(
        "Flags are deterministic single-point rules (SPEC §8). They are information for a "
        "qualified person; the app makes no quality decision."
    )


# --- Page --------------------------------------------------------------------------------
def main() -> None:
    st.set_page_config(page_title="QC-OOT-Monitor (synthetic)", page_icon="🧪", layout="wide")
    show_header()

    uploaded = st.file_uploader(
        "Upload the synthetic workbook (.xlsx, sheet QC_RESULTS)",
        type=["xlsx"],
        key=UPLOAD_KEY,
        on_change=clear_results,
        help="Choose a file from any local folder. It is read in memory and never saved.",
    )
    if uploaded is None:
        clear_results()
        st.info("Upload a .xlsx file, then press **Run analysis**.")
    raw = uploaded.getvalue() if uploaded is not None else None
    if raw is not None and st.session_state.get(DIGEST_KEY) not in (None, digest(raw)):
        clear_results()  # a different file than the one analysed

    if st.button("Run analysis", type="primary", disabled=raw is None):
        clear_results()
        st.session_state[RESULT_KEY] = run_analysis(raw)
        st.session_state[DIGEST_KEY] = digest(raw)

    result = st.session_state.get(RESULT_KEY)
    if result is not None:
        show_result(result)
    elif raw is not None:
        st.info("File selected. Press **Run analysis** to analyse it.")


main()
