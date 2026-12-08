"""Session-state keys and navigation callbacks (Streamlit).

Callbacks run *before* the next script run, so they may safely set the values of widgets
(navigation radio, category filter, search box) that are created later in that run.
"""

from __future__ import annotations

import hashlib
from collections.abc import Iterable

import streamlit as st

from qc_oot_monitor.ui.view_model import CATEGORY_ORDER, SECTIONS, ZOOM_FULL

RESULT_KEY = "analysis_result"
DIGEST_KEY = "analysis_digest"
FILE_NAME_KEY = "analysis_file_name"
UPLOAD_KEY = "upload"
NAV_KEY = "nav"
FILTER_KEY = "dev_filter"
QUERY_KEY = "dev_query"
SELECTED_KEY = "selected_sample"
DEV_I_KEY = "dev_i_signal"
DEV_MR_KEY = "dev_mr_signal"
DEV_SPEC_KEY = "dev_spec"
REDUCE_MOTION_KEY = "reduce_motion"
ZOOM_KEYS = {"i": "zoom_i", "mr": "zoom_mr"}
ZOOM_NONCE_KEYS = {"i": "zoom_i_nonce", "mr": "zoom_mr_nonce"}


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def clear_results() -> None:
    """Forget the previous analysis (called when the upload changes or a new run starts)."""
    for key in (RESULT_KEY, DIGEST_KEY, FILE_NAME_KEY, SELECTED_KEY):
        st.session_state.pop(key, None)


def go_to(section: str, categories: Iterable[str] | None = None, query: str | None = None) -> None:
    """Navigate to a section, optionally with a category filter and a Sample_ID search."""
    if section not in SECTIONS:
        raise ValueError(f"Unknown section: {section}")
    st.session_state[NAV_KEY] = section
    if categories is not None:
        st.session_state[FILTER_KEY] = [c for c in CATEGORY_ORDER if c in set(categories)]
        # A KPI / alert link shows exactly its own rows: reset the signal filters.
        for key in (DEV_I_KEY, DEV_MR_KEY, DEV_SPEC_KEY):
            st.session_state[key] = "Any"
    if query is not None:
        st.session_state[QUERY_KEY] = query


def clear_filters() -> None:
    """Reset every Deviation Investigation filter (all classifications, any signal, no search)."""
    st.session_state[FILTER_KEY] = list(CATEGORY_ORDER)
    for key in (DEV_I_KEY, DEV_MR_KEY, DEV_SPEC_KEY):
        st.session_state[key] = "Any"
    st.session_state[QUERY_KEY] = ""


def reset_zoom(chart: str) -> None:
    """Back to the full view and discard any zoom made with the mouse (new uirevision)."""
    st.session_state[ZOOM_KEYS[chart]] = ZOOM_FULL
    st.session_state[ZOOM_NONCE_KEYS[chart]] = st.session_state.get(ZOOM_NONCE_KEYS[chart], 0) + 1
