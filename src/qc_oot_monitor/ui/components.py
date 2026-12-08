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
from qc_oot_monitor.ui.icons import ICONS, icon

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
    css = CSS_PATH.read_text(encoding="utf-8")
    css = css.replace("__MOLECULE_PATTERN__", assets.asset_uri("molecule_pattern.svg"))
    css = css.replace("__MOLECULE_PATTERN_DARK__", assets.asset_uri("molecule_pattern_dark.svg"))
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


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
        '<div class="art" aria-hidden="true">'
        f'<img class="hero-lab" src="{assets.asset_uri("hero_lab.svg")}" alt="">'
        "</div>"
        '<div class="hero-content">'
        f'<img class="logo" src="{logo}" alt="{logo_alt}">'
        '<div class="eyebrow">Statistical Quality Control · I-MR</div>'
        "<h1>QC OOT Monitor</h1>"
        '<p class="tagline">I-MR trend monitoring with independent OOT / OOS detection</p>'
        '<div class="chips">'
        f'<span class="chip">{icon("flask", 14, "#99F6E4")}Product {esc(config.PRODUCT)}</span>'
        f'<span class="chip">{icon("molecule", 14, "#99F6E4")}Test {esc(config.TEST)} '
        f"({esc(config.UNIT)})</span>"
        f'<span class="chip">{icon("limits", 14, "#99F6E4")}Spec {config.LSL:g}-{config.USL:g} '
        f"{esc(config.UNIT)}</span>"
        f'<span class="chip">{icon("check", 14, "#99F6E4")}Deterministic · local only</span>'
        "</div></div></div>"
    )


def prototype_notice() -> None:
    st.html(
        f'<div class="notice" role="note">{icon("alert", 18, "#B45309")}<span>'
        "<b>Educational QC laboratory prototype — synthetic data only.</b> "
        "Do not upload real company, product, batch or laboratory data.</span></div>"
    )


def section_header(icon_name: str, title: str, subtitle: str) -> None:
    """Section title with a thin line icon (falls back to plain text for unknown names)."""
    mark = icon(icon_name, 20) if icon_name in ICONS else esc(icon_name)
    st.html(
        f'<div class="section-head"><div class="icon" aria-hidden="true">{mark}</div>'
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
        f'<div class="card empty"><div class="big">{icon("flask", 36, "#0F766E")}</div>'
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


# --- Signals and status ------------------------------------------------------------------
def signal_tags(i_signal: bool, mr_signal: bool, oos: bool) -> str:
    """Three explicit yes/no tags: I chart, MR chart and specification."""
    items = (
        ("I signal", "yes" if i_signal else "no", i_signal),
        ("MR signal", "yes" if mr_signal else "no", mr_signal),
        ("Spec", "outside" if oos else "within", oos),
    )
    return "".join(
        f'<span class="pill {"fail" if bad else "pass"}">{esc(name)}: {esc(text)}</span>'
        for name, text, bad in items
    )


def status_banner(status: vm.Status) -> None:
    name, color = {
        "ok": ("check", "#10B981"),
        "warning": ("alert", "#B45309"),
        "critical": ("octagon", "#991B1B"),
    }[status.level]
    mark = icon(name, 26, color)
    st.html(
        f'<div class="status-banner {status.level}" role="status">'
        f'<span class="status-icon" aria-hidden="true">{mark}</span>'
        f'<div><div class="status-title">{esc(status.text)}</div>'
        '<div class="status-note">Derived only from the classifications below. It is not a '
        "release decision, a capability index (Cp/Cpk) or a validation statement.</div></div></div>"
    )


def back_buttons(prefix: str, results: bool = True) -> None:
    left, right, _ = st.columns([1, 1, 3])
    left.button(
        "Back to Overview",
        key=f"{prefix}_back_overview",
        icon=":material/arrow_back:",
        on_click=state.go_to,
        args=("Overview",),
        width="stretch",
    )
    if results:
        right.button(
            "Back to Results",
            key=f"{prefix}_back_results",
            icon=":material/table_view:",
            on_click=state.go_to,
            args=("Deviation Investigation",),
            width="stretch",
        )


# --- Alert cards ---------------------------------------------------------------------------
def _breach_chips(breaches: tuple[vm.Breach, ...]) -> str:
    return "".join(
        f'<span class="breach"><b>{esc(b.source)}</b> · {esc(b.measured_name)} '
        f"{vm.fmt(b.measured)} {vm.direction_arrow(b.direction)} {esc(b.direction)} "
        f"{term(b.limit_name)} {vm.fmt(b.limit_value)} · deviation "
        f"<b>{vm.fmt(b.excess)} pp</b></span>"
        for b in breaches
    )


def alert_card(alert: vm.Alert, index: int) -> bool:
    """One alert card. Returns True when its View details button was pressed.

    The card shows the numerical evidence; the full sentence explanation is in View details.
    """
    severity = "crit" if alert.severity == "critical" else "warn"
    kind = theme.SIGNAL_TYPE_LABELS[alert.signal_type]
    kind_html = f'<span class="alert-type">{esc(kind)}</span>' if kind != alert.title else ""
    with st.container(key=f"alert_{severity}_{alert.category}_{index}"):
        st.html(
            '<div class="alert-top">'
            f'<span class="alert-id">{esc(alert.sample_id)}</span>'
            f'<span class="alert-date">{esc(alert.date)}</span>{category_pill(alert.category)}'
            f"{kind_html}"
            f'<span class="alert-result">{vm.fmt(alert.result)} {esc(config.UNIT)}</span></div>'
            f'<div class="tags">{signal_tags(alert.i_signal, alert.mr_signal, alert.oos)}</div>'
            f'<div class="breaches">{_breach_chips(alert.breaches)}</div>'
        )
        return st.button(
            "View details",
            key=f"details_{alert.sample_id}_{index}",
            icon=":material/open_in_full:",
            type="tertiary",
        )


def sample_detail(row: dict) -> None:
    """Compact detail card for one monitoring row (used under the charts)."""
    category = str(row["category"])
    kind = vm.signal_type(row)
    breach_rows = "".join(f"<li>{esc(vm.breach_summary(b))}</li>" for b in vm.breaches_for(row))
    st.html(
        '<div class="card">'
        f'<div class="alert-top"><span class="alert-id">{esc(row[config.COL_SAMPLE_ID])}</span>'
        f'<span class="alert-date">{esc(vm.fmt_date(row[config.COL_DATE]))}</span>'
        f"{category_pill(category)}"
        f'<span class="alert-type">{esc(theme.SIGNAL_TYPE_LABELS[kind])}</span>'
        f'<span class="alert-result">{vm.fmt(row[config.COL_RESULT])} '
        f"{esc(config.UNIT)}</span></div>"
        f'<p class="stat-note">Previous: {esc(row["previous_sample_id"])} = '
        f"{vm.fmt(row['previous_result'])} % · {term('MR')} {vm.fmt(row['MR'])} pp</p>"
        f'<div class="tags">{signal_tags(row["i_signal"], row["mr_signal"], row["oos"])}</div>'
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


def evidence_card(title: str, verdict: str, bad: bool, lines: list[str]) -> str:
    """HTML for one assessment block (I chart, MR chart or specification)."""
    items = "".join(f"<li>{line}</li>" for line in lines)
    return (
        f'<div class="card evidence {"bad" if bad else "ok"}"><div class="stat-label">{title}</div>'
        f'<div class="verdict">{esc(verdict)}</div><ul>{items}</ul></div>'
    )


def reduced_motion_css() -> None:
    """Applied when the user switches on 'Reduce motion' in the sidebar."""
    st.markdown(
        "<style>*, *::before, *::after { animation: none !important; transition: none "
        "!important; } .kpi-value { --kpi: var(--target); } .hero .art { display: none; }</style>",
        unsafe_allow_html=True,
    )
