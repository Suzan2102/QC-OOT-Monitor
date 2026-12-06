"""Reusable Streamlit components for the dashboard (presentation only).

Every value that comes from the uploaded file (Sample_ID, explanations, ...) is HTML-escaped
before it is placed in custom HTML.
"""

from __future__ import annotations

import html
from pathlib import Path

import streamlit as st

from qc_oot_monitor import config
from qc_oot_monitor.ui import assets, glossary, state, theme
from qc_oot_monitor.ui import view_model as vm

CSS_PATH = Path(__file__).with_name("styles.css")
PROJECT_ROOT = Path(__file__).resolve().parents[3]

PILL_CLASS = {"NORMAL": "normal", "OOT": "oot", "OOS": "oos", "OOT_AND_OOS": "both"}
STATUS_CLASS = {"PASS": "pass", "FAIL": "fail", "NOT_EVALUATED": "na"}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


# --- Page furniture ------------------------------------------------------------------------
def inject_css() -> None:
    """Load the project stylesheet. `st.html` strips <style> tags, so markdown is used here;
    the CSS is a fixed project file, never content from the uploaded workbook."""
    st.markdown(f"<style>{CSS_PATH.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def term(abbr: str, text: str | None = None) -> str:
    """An abbreviation with an (i) tooltip in English and Hebrew (hover or keyboard focus)."""
    entry = glossary.lookup(abbr)
    return (
        f'<span class="term" tabindex="0">{esc(text or abbr)}'
        '<span class="i" aria-hidden="true">i</span>'
        f'<span class="tip" role="tooltip"><b>{esc(entry.abbr)} - {esc(entry.name_en)}</b><br>'
        f"{esc(entry.en)}"
        f'<span class="he"><b>{esc(entry.name_he)}</b><br>{esc(entry.he)}</span></span></span>'
    )


def category_pill(category: str) -> str:
    return f'<span class="pill {PILL_CLASS[category]}">{esc(vm.label(category))}</span>'


def status_pill(status: str) -> str:
    text = status.replace("_", " ")
    return f'<span class="pill {STATUS_CLASS.get(status, "na")}">{esc(text)}</span>'


def hero() -> None:
    logo, official = assets.logo_uri(PROJECT_ROOT)
    logo_alt = "Organisation logo" if official else "Neutral logo placeholder"
    st.html(
        '<div class="hero">'
        f'<img class="logo" src="{logo}" alt="{logo_alt}">'
        "<h1>QC OOT Monitor</h1>"
        '<p class="tagline">I-MR trend monitoring with independent OOT / OOS detection</p>'
        '<div class="chips">'
        f'<span class="chip">Product {esc(config.PRODUCT)}</span>'
        f'<span class="chip">Test {esc(config.TEST)} ({esc(config.UNIT)})</span>'
        f'<span class="chip">Spec {config.LSL:g}-{config.USL:g} {esc(config.UNIT)}</span>'
        '<span class="chip">Deterministic · local only</span>'
        "</div>"
        '<div class="art" aria-hidden="true">'
        f'<img class="chrom" src="{assets.asset_uri("chromatogram.svg")}" alt="">'
        f'<img class="mol" src="{assets.asset_uri("molecule.svg")}" alt="">'
        f'<img class="flask" src="{assets.asset_uri("flask.svg")}" alt="">'
        "</div></div>"
    )


def prototype_notice() -> None:
    st.html(
        '<div class="notice" role="note">⚠️ <span><b>SYNTHETIC DATA ONLY</b> - educational '
        "prototype for a QC training project. Educational QC laboratory prototype — synthetic data only. "
        "Do not upload real company, product, batch or laboratory data.</span></div>"
    )


def section_header(icon: str, title: str, subtitle: str) -> None:
    st.html(
        f'<div class="section-head"><div class="icon" aria-hidden="true">{esc(icon)}</div>'
        f"<div><h2>{esc(title)}</h2><p>{esc(subtitle)}</p></div></div>"
    )


def sidebar_brand(stage: str | None) -> None:
    logo, _ = assets.logo_uri(PROJECT_ROOT)
    colors = {
        None: "#94A3B8",
        "COMPLETE": theme.CATEGORY_COLORS["NORMAL"],
        "GATE_FAILED": theme.CATEGORY_COLORS["OOS"],
        "VALIDATION_FAILED": theme.CATEGORY_COLORS["OOS"],
        "LOAD_FAILED": theme.CATEGORY_COLORS["OOS"],
    }
    text = {
        None: "No analysis yet",
        "COMPLETE": "Analysis complete",
        "GATE_FAILED": "Monitoring blocked",
        "VALIDATION_FAILED": "Validation failed",
        "LOAD_FAILED": "File not readable",
    }
    st.html(
        f'<div class="side-brand"><img src="{logo}" alt="Logo"></div>'
        '<div class="side-title">QC OOT Monitor</div>'
        '<div class="side-sub">Educational prototype · synthetic data</div>'
        f'<div class="side-status"><span class="dot" style="background:{colors[stage]}"></span>'
        f"{esc(text[stage])}</div>"
    )


def empty_state(message: str) -> None:
    st.html(
        '<div class="card empty"><div class="big">🧪</div>'
        f"<p><b>No results to show yet.</b><br>{esc(message)}</p></div>"
    )
    st.button(
        "Go to Data Upload",
        key="empty_go_upload",
        icon=":material/upload_file:",
        on_click=state.go_to,
        args=("Data Upload",),
    )


def stat_cards(items: list[tuple[str, str, str]]) -> None:
    """Row of statistic cards: (label HTML, value text, note)."""
    columns = st.columns(len(items))
    for column, (label_html, value, note) in zip(columns, items, strict=True):
        column.html(
            f'<div class="card"><div class="stat-label">{label_html}</div>'
            f'<div class="stat-value">{esc(value)}</div>'
            f'<div class="stat-note">{esc(note)}</div></div>'
        )


def guide(text_en: str, text_he: str) -> None:
    st.html(
        f'<div class="guide"><b>How to read this chart.</b> {esc(text_en)}'
        f'<div class="he-block" style="margin-top:6px">{esc(text_he)}</div></div>'
    )


# --- KPI cards -----------------------------------------------------------------------------
def kpi_row(kpis: list[vm.Kpi]) -> None:
    """Clickable KPI cards. The button opens Deviation Investigation with that filter."""
    columns = st.columns(len(kpis))
    for column, kpi in zip(columns, kpis, strict=True):
        with column, st.container(key=f"kpi_{kpi.key}"):
            st.html(
                '<div class="kpi-head">'
                f'<span class="kpi-title"><span class="kpi-dot" style="background:{kpi.color}">'
                f"</span>{esc(kpi.title)}</span></div>"
                f'<div class="kpi-value" style="--target:{int(kpi.count)}" '
                f'aria-label="{int(kpi.count)}"><span class="sr">{int(kpi.count)}</span></div>'
            )
            st.button(
                "View results",
                key=f"view_{kpi.key}",
                icon=":material/arrow_forward:",
                icon_position="right",
                on_click=state.go_to,
                args=("Deviation Investigation", kpi.categories, ""),
                width="stretch",
            )


# --- Alert cards ---------------------------------------------------------------------------
def alert_card(alert: vm.Alert, index: int) -> bool:
    """One alert card. Returns True when its View details button was pressed."""
    severity = "crit" if alert.severity == "critical" else "warn"
    with st.container(key=f"alert_{severity}_{alert.category}_{index}"):
        breaches = "".join(
            f'<span class="breach"><b>{esc(b.source)}</b> · {esc(b.measured_name)} '
            f"{vm.fmt(b.measured)} {esc(b.direction)} {term(b.limit_name)} "
            f"{vm.fmt(b.limit_value)} · deviation <b>{vm.fmt(b.excess)}</b></span>"
            for b in alert.breaches
        )
        st.html(
            '<div class="alert-top">'
            f'<span class="alert-id">{esc(alert.sample_id)}</span>'
            f'<span class="alert-date">{esc(alert.date)}</span>{category_pill(alert.category)}'
            f'<span class="alert-result">{vm.fmt(alert.result)} {esc(config.UNIT)}</span></div>'
            f'<div class="breaches">{breaches}</div>'
            f'<div class="reason">{esc(alert.explanation)}</div>'
        )
        return st.button(
            "View details",
            key=f"details_{alert.sample_id}_{index}",
            icon=":material/open_in_full:",
            type="tertiary",
        )


def sample_detail(row: dict) -> None:
    """Detail card for one monitoring row (used by the dialog and chart selection)."""
    category = str(row["category"])
    breaches = vm.breaches_for(row)
    signals = [
        ("I signal", bool(row["i_signal"])),
        ("MR signal", bool(row["mr_signal"])),
        ("Spec violation (OOS)", bool(row["oos"])),
    ]
    signal_html = " ".join(
        f'<span class="pill {"fail" if on else "pass"}">{esc(name)}: {"yes" if on else "no"}</span>'
        for name, on in signals
    )
    breach_rows = "".join(
        f"<li>{esc(b.source)}: {esc(b.measured_name)} {vm.fmt(b.measured)} is {esc(b.direction)} "
        f"{term(b.limit_name)} {vm.fmt(b.limit_value)} by <b>{vm.fmt(b.excess)}</b></li>"
        for b in breaches
    )
    st.html(
        '<div class="card">'
        f'<div class="alert-top"><span class="alert-id">{esc(row[config.COL_SAMPLE_ID])}</span>'
        f'<span class="alert-date">{esc(vm.fmt_date(row[config.COL_DATE]))}</span>'
        f"{category_pill(category)}"
        f'<span class="alert-result">{vm.fmt(row[config.COL_RESULT])} '
        f"{esc(config.UNIT)}</span></div>"
        f'<p class="stat-note">{term("MR")} {vm.fmt(row["MR"])}</p>'
        f"<p>{signal_html}</p>"
        + (f"<ul>{breach_rows}</ul>" if breach_rows else "<p>No limit was exceeded.</p>")
        + f'<p class="reason"><b>Reason:</b> {esc(row["explanation"])}</p></div>'
    )


def baseline_detail(row: dict, mr: float | None) -> None:
    st.html(
        '<div class="card">'
        f'<div class="alert-top"><span class="alert-id">{esc(row[config.COL_SAMPLE_ID])}</span>'
        f'<span class="alert-date">{esc(vm.fmt_date(row[config.COL_DATE]))}</span>'
        '<span class="pill na">Baseline</span>'
        f'<span class="alert-result">{vm.fmt(row[config.COL_RESULT])} '
        f"{esc(config.UNIT)}</span></div>"
        f'<p class="stat-note">{term("MR")} {vm.fmt(mr)} · baseline points define the '
        f"{term('Frozen limits', 'frozen limits')} and are never flagged.</p></div>"
    )
