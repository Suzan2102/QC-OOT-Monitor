"""QC OOT Monitor - local Streamlit dashboard (SPEC §9). Educational prototype, synthetic data only.

Run (Windows CMD, from the project root, with .venv active):
    python -m streamlit run app.py
Stop: press Ctrl+C in the CMD window.

The uploaded workbook is read as bytes in memory and is never written to disk.
All calculations come from the `qc_oot_monitor` package; the UI only displays results.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Make the package in ./src importable without installing it (D-023).
_SRC = Path(__file__).resolve().parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

import streamlit as st  # noqa: E402

from qc_oot_monitor.analysis import run_analysis  # noqa: E402
from qc_oot_monitor.ui import components as ui  # noqa: E402
from qc_oot_monitor.ui import sections, state  # noqa: E402
from qc_oot_monitor.ui import view_model as vm  # noqa: E402


def sidebar() -> str:
    """Upload, Run analysis and navigation. Returns the selected section."""
    brand = st.sidebar.container()
    with st.sidebar:
        uploaded = st.file_uploader(
            "Synthetic workbook (.xlsx)",
            type=["xlsx"],
            key=state.UPLOAD_KEY,
            on_change=state.clear_results,
            help="Choose a file from any local folder. It is read in memory and never saved.",
        )
        raw = uploaded.getvalue() if uploaded is not None else None
        if raw is None:
            state.clear_results()
        elif st.session_state.get(state.DIGEST_KEY) not in (None, state.digest(raw)):
            state.clear_results()  # a different file than the one analysed

        if st.button(
            "Run analysis",
            key="run_analysis",
            type="primary",
            disabled=raw is None,
            icon=":material/play_arrow:",
            width="stretch",
        ):
            state.clear_results()
            st.session_state[state.RESULT_KEY] = run_analysis(raw)
            st.session_state[state.DIGEST_KEY] = state.digest(raw)
            st.session_state[state.FILE_NAME_KEY] = uploaded.name

        st.caption("NAVIGATION")
        section = st.radio(
            "Navigation",
            vm.SECTIONS,
            key=state.NAV_KEY,
            format_func=lambda s: f"{vm.SECTION_ICONS[s]} {s}",
            label_visibility="collapsed",
        )
        st.toggle(
            "Reduce motion",
            key=state.REDUCE_MOTION_KEY,
            help="Turn off all animations (counters, pulsing alerts, illustrations).",
        )
        st.html(
            '<div class="side-foot">Educational prototype · synthetic data only · '
            "educational QC laboratory prototype — synthetic data only. Runs locally; nothing is uploaded "
            "to the internet.</div>"
        )
    result = st.session_state.get(state.RESULT_KEY)
    with brand:
        ui.sidebar_brand(None if result is None else result.stage.value)
    return section


def main() -> None:
    st.set_page_config(
        page_title="QC OOT Monitor (synthetic)",
        page_icon="🧪",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    ui.inject_css()
    section = sidebar()
    if st.session_state.get(state.REDUCE_MOTION_KEY):
        ui.reduced_motion_css()
    ui.prototype_notice()
    sections.render(section, st.session_state.get(state.RESULT_KEY))


main()
