"""The nine dashboard sections (presentation only; results come from `analysis.run_analysis`)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from qc_oot_monitor import charts, config, spc
from qc_oot_monitor.analysis import AnalysisResult, Stage
from qc_oot_monitor.ui import components as ui
from qc_oot_monitor.ui import glossary, state
from qc_oot_monitor.ui import view_model as vm
from qc_oot_monitor.ui.components import esc, term


# --- Shared helpers ------------------------------------------------------------------------
def _needs(result: AnalysisResult | None, complete: bool = False) -> bool:
    """Show an empty/blocked state and return False when the section cannot be drawn."""
    if result is None:
        ui.empty_state("Upload the synthetic workbook in the sidebar and press Run analysis.")
        return False
    if result.stage in (Stage.LOAD_FAILED, Stage.VALIDATION_FAILED):
        st.error("The last file was rejected. See **Data Upload** for the list of problems.")
        st.button(
            "Open Data Upload",
            key="blocked_go_upload",
            on_click=state.go_to,
            args=("Data Upload",),
            icon=":material/upload_file:",
        )
        return False
    if complete and result.stage is Stage.GATE_FAILED:
        st.error(
            "**Monitoring blocked.** The baseline acceptance gate failed, so no OOT/OOS flags "
            "were produced. See **Baseline & Control Limits**."
        )
        st.button(
            "Open Baseline & Control Limits",
            key="blocked_go_baseline",
            on_click=state.go_to,
            args=("Baseline & Control Limits",),
            icon=":material/straighten:",
        )
        return False
    return True


def _flag_row(result: AnalysisResult, sample_id: str) -> dict | None:
    rows = result.flags.loc[result.flags[config.COL_SAMPLE_ID] == sample_id]
    return None if rows.empty else rows.iloc[0].to_dict()


@st.dialog("Sample details", width="large")
def details_dialog(sample_id: str) -> None:
    result: AnalysisResult | None = st.session_state.get(state.RESULT_KEY)
    row = _flag_row(result, sample_id) if result is not None and result.flags is not None else None
    if row is None:
        st.warning("This sample is no longer part of the current analysis.")
        return
    ui.sample_detail(row)
    if st.button(
        "Open in Deviation Investigation",
        key="dialog_open_investigation",
        icon=":material/troubleshoot:",
        on_click=state.go_to,
        args=("Deviation Investigation", vm.CATEGORY_ORDER, sample_id),
    ):
        st.rerun()


def _alerts(result: AnalysisResult, limit: int | None = None) -> None:
    alerts = vm.build_alerts(result.flags)
    if not alerts:
        st.success("No deviations: every monitoring result is **Normal**.")
        return
    critical = sum(a.severity == "critical" for a in alerts)
    st.html(
        f'<div class="alert-panel-head" role="alert">🚨 {len(alerts)} deviation(s) detected · '
        f"{critical} critical ({term('OOS')} or OOT &amp; OOS) · "
        f"{len(alerts) - critical} {term('OOT')} only</div>"
    )
    shown = alerts if limit is None else alerts[:limit]
    for index, alert in enumerate(shown):
        if ui.alert_card(alert, index):
            details_dialog(alert.sample_id)
    if limit is not None and len(alerts) > limit:
        st.button(
            f"See all {len(alerts)} deviations",
            key="overview_all_alerts",
            on_click=state.go_to,
            args=("Deviation Investigation", ("OOT", "OOS", "OOT_AND_OOS"), ""),
            icon=":material/arrow_forward:",
        )


def _chart_selection(result: AnalysisResult, event: object) -> None:
    points = []
    if event is not None and getattr(event, "selection", None) is not None:
        points = list(event.selection.get("points", []))
    ids = vm.selected_sample_ids(points, result.data)
    if not ids:
        st.caption(
            "Tip: click a point (or drag a box) on the chart to see the sample details here."
        )
        return
    baseline, _ = spc.split_phases(result.data)
    baseline_ids = baseline[config.COL_SAMPLE_ID].astype(str).tolist()
    baseline_mr = [None, *spc.moving_ranges(baseline[config.COL_RESULT].astype(float)).tolist()]
    st.markdown(f"**Selected sample(s): {len(ids)}**")
    for sample_id in ids[:6]:
        if result.flags is not None and (row := _flag_row(result, sample_id)) is not None:
            ui.sample_detail(row)
        elif sample_id in baseline_ids:
            position = baseline_ids.index(sample_id)
            ui.baseline_detail(baseline.iloc[position].to_dict(), baseline_mr[position])


# --- Sections ------------------------------------------------------------------------------
def overview(result: AnalysisResult | None) -> None:
    ui.hero()
    if result is None:
        st.html(
            '<div class="card"><b>Getting started</b><ol style="margin:.4rem 0 0 1.1rem">'
            "<li>Upload the synthetic <code>.xlsx</code> workbook in the sidebar.</li>"
            "<li>Press <b>Run analysis</b>.</li>"
            "<li>Review the KPI cards, alerts, charts and the deviation investigation.</li>"
            "</ol></div>"
        )
    elif _needs(result, complete=True):
        ui.section_header("📊", "Monitoring status", "Click a card to open the filtered results.")
        ui.kpi_row(vm.build_kpis(result.counts))
        st.write("")
        ui.section_header("🚨", "Critical alerts", "Most severe deviations first.")
        _alerts(result, limit=3)
    st.write("")
    ui.section_header("🧭", "Explore", "Jump to any part of the dashboard.")
    targets = [
        ("Baseline & Control Limits", "Gate G1-G5 and the frozen limits."),
        ("Individuals Chart", "Each result against UCL/LCL and the spec."),
        ("Moving Range Chart", "Jumps between consecutive results."),
        ("Statistical Knowledge Center", "Formulas and bilingual glossary."),
    ]
    for column, (section, text) in zip(st.columns(len(targets)), targets, strict=True):
        with column, st.container(border=True):
            st.markdown(f"**{section}**")
            st.caption(text)
            st.button(
                "Open",
                key=f"nav_card_{section}",
                icon=vm.SECTION_ICONS[section],
                on_click=state.go_to,
                args=(section,),
                width="stretch",
            )


def data_upload(result: AnalysisResult | None) -> None:
    ui.section_header("📂", "Data Upload", "Manual upload of the synthetic workbook (in memory).")
    st.html(
        '<div class="card"><b>Expected workbook</b> - sheet <code>QC_RESULTS</code> with exactly '
        "these columns: <code>Sample_ID, Date, Product, Test, Result, Phase</code>. "
        f"Product <code>{esc(config.PRODUCT)}</code>, Test <code>{esc(config.TEST)}</code>, "
        f"at least {config.MIN_BASELINE} {term('Baseline', 'baseline')} rows followed by at least "
        f"{config.MIN_MONITORING} {term('Monitoring', 'monitoring')} row. The file is read in "
        "memory and never saved. Use the <b>Upload</b> box in the sidebar.</div>"
    )
    st.write("")
    if result is None:
        st.info("No file analysed yet. Choose a file in the sidebar and press **Run analysis**.")
        return
    name = st.session_state.get(state.FILE_NAME_KEY, "uploaded file")
    if result.stage is Stage.LOAD_FAILED:
        st.error(f"**{name}: the file could not be read.** {result.load_error}")
        return
    if result.stage is Stage.VALIDATION_FAILED:
        lines = "\n".join(f"- `{i.rule}` {i.message}" for i in result.issues)
        st.error(
            f"**{name}: validation failed - {len(result.issues)} problem(s).** "
            f"Nothing was analysed.\n\n{lines}"
        )
        return
    baseline, monitoring = spc.split_phases(result.data)
    st.success(f"**{name}**: validation passed.")
    ui.stat_cards(
        [
            ("Rows", str(len(result.data)), "data rows in QC_RESULTS"),
            (term("Baseline"), str(len(baseline)), f"minimum {config.MIN_BASELINE}"),
            (term("Monitoring"), str(len(monitoring)), f"minimum {config.MIN_MONITORING}"),
            ("Stage", result.stage.value.replace("_", " ").title(), "pipeline status"),
        ]
    )
    with st.expander("Preview the uploaded data", expanded=False):
        preview = result.data.copy()
        preview[config.COL_DATE] = pd.to_datetime(preview[config.COL_DATE]).dt.strftime("%Y-%m-%d")
        st.dataframe(preview, hide_index=True, width="stretch")


def baseline_limits(result: AnalysisResult | None) -> None:
    ui.section_header(
        "📏", "Baseline & Control Limits", "Acceptance gate G1-G5 and the frozen I-MR limits."
    )
    if not _needs(result):
        return
    gate = result.gate
    if gate.passed:
        st.success("**Baseline accepted.** All gate conditions passed; the limits are frozen.")
    else:
        failed = ", ".join(c.code for c in gate.failed)
        st.error(
            f"**Monitoring blocked.** Failed: {failed}. No OOT/OOS flags were produced and no "
            "baseline point was removed. Correct the baseline outside the app."
        )
    rows = "".join(
        f"<tr><td><b>{esc(c.code)}</b></td><td>{esc(c.name)}</td>"
        f"<td>{ui.status_pill(str(c.status))}</td><td>{esc(c.message)}</td>"
        f"<td>{esc(', '.join(c.sample_ids)) or '-'}</td></tr>"
        for c in gate.conditions
    )
    st.html(
        '<div class="card"><table style="width:100%;border-collapse:collapse;font-size:.88rem">'
        "<thead><tr style='text-align:left;color:#64748B'><th>Gate</th><th>Condition</th>"
        "<th>Status</th><th>Explanation</th><th>Sample_IDs</th></tr></thead>"
        f"<tbody>{rows}</tbody></table></div>"
    )
    st.write("")
    if gate.limits is None:
        st.info("Control limits are not established because the gate failed.")
        return
    lim = gate.limits
    ui.stat_cards(
        [
            (term("CL", "CL (mean)"), vm.fmt(lim.i_cl), "I-chart center line"),
            (term("LCL_I"), vm.fmt(lim.i_lcl), "mean - 2.66 x MR-bar"),
            (term("UCL_I"), vm.fmt(lim.i_ucl), "mean + 2.66 x MR-bar"),
        ]
    )
    st.write("")
    ui.stat_cards(
        [
            (term("MR-bar"), vm.fmt(lim.mr_bar), "average moving range"),
            (term("UCL_MR"), vm.fmt(lim.mr_ucl), "3.267 x MR-bar"),
            (f"{term('LSL')} / {term('USL')}", f"{config.LSL:g} / {config.USL:g}", "specification"),
        ]
    )
    st.caption(
        f"n baseline = {lim.n}. Values are rounded to {config.DISPLAY_DECIMALS} decimals for "
        "display only; all calculations use full precision."
    )


def monitoring_dashboard(result: AnalysisResult | None) -> None:
    ui.section_header("🩺", "Monitoring Dashboard", "Status counts and deviation alerts.")
    if not _needs(result, complete=True):
        return
    ui.kpi_row(vm.build_kpis(result.counts))
    st.write("")
    _alerts(result)


def individuals_chart(result: AnalysisResult | None) -> None:
    ui.section_header("📈", "Individuals Chart", "Each result against the frozen I limits.")
    if not _needs(result):
        return
    limits = result.gate.limits if result.gate else None
    event = st.plotly_chart(
        charts.build_i_chart(result.data, limits, result.flags),
        key="i_chart",
        on_select="rerun",
        selection_mode=("points", "box"),
        width="stretch",
    )
    ui.guide(
        "Grey points are the baseline that defined the frozen limits; coloured points are "
        "monitoring results. A point outside the dashed teal UCL/LCL lines is an I-chart signal "
        "(OOT). The red dotted LSL/USL lines are the specification: a point outside them is OOS. "
        "The two checks are independent.",
        "הנקודות האפורות הן ה-baseline שממנו חושבו הגבולות הקפואים; הנקודות הצבעוניות הן תוצאות "
        "ה-monitoring. נקודה מחוץ לקווי UCL/LCL המקווקווים היא אות בגרף I (OOT). הקווים האדומים "
        "המנוקדים הם גבולות המפרט LSL/USL: נקודה מחוצה להם היא OOS. שתי הבדיקות בלתי תלויות.",
    )
    _chart_selection(result, event)


def moving_range_chart(result: AnalysisResult | None) -> None:
    ui.section_header("📉", "Moving Range Chart", "Jumps between consecutive results.")
    if not _needs(result):
        return
    limits = result.gate.limits if result.gate else None
    event = st.plotly_chart(
        charts.build_mr_chart(result.data, limits, result.flags),
        key="mr_chart",
        on_select="rerun",
        selection_mode=("points", "box"),
        width="stretch",
    )
    ui.guide(
        "Each point is the absolute difference from the previous result (the first baseline "
        "result has none). A point above the dashed UCL_MR line is an MR signal - an unusually "
        "large jump - and makes the result OOT. Points are coloured by the row's overall "
        "classification, so an amber point below UCL_MR is OOT because of its I-chart signal.",
        "כל נקודה היא ההפרש המוחלט מהתוצאה הקודמת (לתוצאת ה-baseline הראשונה אין MR). נקודה מעל "
        "קו UCL_MR היא אות MR - קפיצה גדולה במיוחד - והופכת את התוצאה ל-OOT. הצבע הוא של הסיווג "
        "הכללי של השורה, ולכן נקודה כתומה מתחת ל-UCL_MR היא OOT בגלל אות בגרף I.",
    )
    _chart_selection(result, event)


def deviation_investigation(result: AnalysisResult | None) -> None:
    ui.section_header(
        "🔎", "Deviation Investigation", "Filter, search and inspect every monitoring result."
    )
    if not _needs(result, complete=True):
        return
    if state.FILTER_KEY not in st.session_state:
        st.session_state[state.FILTER_KEY] = list(vm.CATEGORY_ORDER)
    left, right = st.columns([3, 2])
    with left:
        selected = st.pills(
            "Classification",
            options=list(vm.CATEGORY_ORDER),
            selection_mode="multi",
            format_func=vm.label,
            key=state.FILTER_KEY,
        )
    with right:
        query = st.text_input(
            "Search Sample ID",
            key=state.QUERY_KEY,
            placeholder="e.g. 042",
            icon=":material/search:",
        )
    filtered = vm.filter_flags(result.flags, selected or [], query or "")
    st.caption(f"Showing **{len(filtered)}** of {len(result.flags)} monitoring results.")
    alerts = vm.build_alerts(filtered)
    if alerts:
        columns = st.columns(2)
        for index, alert in enumerate(alerts):
            with columns[index % 2]:
                if ui.alert_card(alert, 100 + index):
                    details_dialog(alert.sample_id)
    elif not filtered.empty:
        st.success("The selected rows are all **Normal** - no limit was exceeded.")
    table = vm.investigation_table(filtered)
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        column_config={
            "Result": st.column_config.NumberColumn(format="%.3f", help="Purity (%)"),
            "MR": st.column_config.NumberColumn(format="%.3f", help=glossary.lookup("MR").en),
            "I signal": st.column_config.CheckboxColumn(help="Result outside LCL_I/UCL_I"),
            "MR signal": st.column_config.CheckboxColumn(help="MR above UCL_MR"),
            "Spec violation": st.column_config.CheckboxColumn(help="Result outside LSL/USL (OOS)"),
            "Exceeded limits": st.column_config.TextColumn(help="Limit value and deviation"),
            "Reason": st.column_config.TextColumn(width="large"),
        },
    )


def knowledge_center(result: AnalysisResult | None) -> None:  # noqa: ARG001
    ui.section_header(
        "🎓", "Statistical Knowledge Center", "What each calculation means - English and Hebrew."
    )
    rows = "".join(
        f"<tr><td><b>{esc(t.abbr)}</b></td><td>{esc(t.name_en)}<br>"
        f'<span class="stat-note">{esc(t.en)}</span></td>'
        f'<td class="he-block">{esc(t.name_he)}<br>'
        f'<span class="stat-note">{esc(t.he)}</span></td></tr>'
        for t in glossary.TERMS.values()
    )
    st.html(
        '<div class="card"><table style="width:100%;border-collapse:collapse;font-size:.86rem">'
        "<thead><tr style='text-align:left;color:#64748B'><th>Term</th><th>English</th>"
        "<th style='text-align:right'>עברית</th></tr></thead>"
        f"<tbody>{rows}</tbody></table></div>"
    )
    st.write("")
    for topic in glossary.TOPICS:
        with st.expander(f"{topic.title_en} · {topic.title_he}"):
            if topic.formula:
                st.latex(topic.formula)
            en, he = st.columns(2)
            en.markdown(f"{topic.en}\n\n**Why it matters:** {topic.why_en}")
            he.html(
                f'<div class="he-block">{esc(topic.he)}<br><br><b>למה זה חשוב:</b> '
                f"{esc(topic.why_he)}</div>"
            )


def about(result: AnalysisResult | None) -> None:  # noqa: ARG001
    ui.section_header("ℹ️", "About the Project", "Purpose, scope, privacy and architecture.")
    st.html(
        '<div class="card">'
        "<p><b>QC OOT Monitor</b> is an <b>educational prototype</b> built by a QC laboratory "
        "manager learning software development. It monitors the Purity (%) results of one "
        f"fictional product (<code>{esc(config.PRODUCT)}</code>) with I-MR control charts.</p>"
        "<ul>"
        "<li><b>Synthetic data only.</b> No real company, product, batch or laboratory data.</li>"
        "<li><b>Educational QC laboratory prototype — synthetic data only</b> and not a validated GMP tool. "
        "Any organisation logo is shown only from a locally supplied, authorised file.</li>"
        "<li><b>Deterministic Python</b> calculations: frozen limits from a baseline of at least "
        "30 results, a baseline acceptance gate, and independent OOT / OOS flags.</li>"
        "<li><b>Local only:</b> no database, no external API, no AI at runtime, no automatic "
        "refresh. The uploaded file stays in memory.</li>"
        "<li><b>Architecture:</b> data_loader → validation → spc (gate + limits) → detection "
        "→ charts / dashboard. The UI never recalculates statistics.</li>"
        "</ul></div>"
    )


RENDERERS = {
    "Overview": overview,
    "Data Upload": data_upload,
    "Baseline & Control Limits": baseline_limits,
    "Monitoring Dashboard": monitoring_dashboard,
    "Individuals Chart": individuals_chart,
    "Moving Range Chart": moving_range_chart,
    "Deviation Investigation": deviation_investigation,
    "Statistical Knowledge Center": knowledge_center,
    "About the Project": about,
}


def render(section: str, result: AnalysisResult | None) -> None:
    RENDERERS[section](result)
