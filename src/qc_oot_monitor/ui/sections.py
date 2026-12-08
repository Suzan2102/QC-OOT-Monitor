"""The nine dashboard sections (presentation only; results come from `analysis.run_analysis`)."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from qc_oot_monitor import charts, config, spc
from qc_oot_monitor.analysis import AnalysisResult, Stage
from qc_oot_monitor.ui import components as ui
from qc_oot_monitor.ui import glossary, state, theme
from qc_oot_monitor.ui import view_model as vm
from qc_oot_monitor.ui.components import esc, term

_NO_TOOLBAR = {"displayModeBar": False}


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


def _data_row(result: AnalysisResult, sample_id: str) -> dict:
    return result.data.loc[result.data[config.COL_SAMPLE_ID] == sample_id].iloc[0].to_dict()


def _bilingual(en: str, he: str) -> None:
    st.html(f'<div class="guide">{en}<div class="he-block" style="margin-top:6px">{he}</div></div>')


# --- View Details ----------------------------------------------------------------------------
def _assessments(row: dict, lim) -> str:
    """HTML for the three evidence blocks. Every number comes from the detection row."""
    breaches = {b.source: b for b in vm.breaches_for(row)}
    result = vm.fmt(row[config.COL_RESULT])

    i_lines = [
        f"Result: <b>{result} %</b>",
        f"{term('LCL_I')} {vm.fmt(lim.i_lcl)} · {term('CL')} {vm.fmt(lim.i_cl)} · "
        f"{term('UCL_I')} {vm.fmt(lim.i_ucl)}",
    ]
    if (b := breaches.get("I chart")) is not None:
        i_lines.append(esc(vm.breach_summary(b)))
    i_block = ui.evidence_card(
        "Individuals chart assessment",
        "I signal" if row["i_signal"] else "Within I limits",
        bool(row["i_signal"]),
        i_lines,
    )

    mr_lines = [
        f"Previous: {esc(row['previous_sample_id'])} = {vm.fmt(row['previous_result'])} %",
        f"Current: {esc(row[config.COL_SAMPLE_ID])} = {result} %",
        f"{term('MR')} = |current − previous| = <b>{vm.fmt(row['MR'])} pp</b>",
        f"{term('UCL_MR')} {vm.fmt(lim.mr_ucl)} pp",
    ]
    if (b := breaches.get("MR chart")) is not None:
        mr_lines.append(esc(vm.breach_summary(b)))
    mr_block = ui.evidence_card(
        "Moving range assessment",
        "MR signal" if row["mr_signal"] else "Within UCL_MR",
        bool(row["mr_signal"]),
        mr_lines,
    )

    spec_lines = [f"{term('LSL')} {config.LSL:.3f} · {term('USL')} {config.USL:.3f}"]
    if (b := breaches.get("Specification")) is not None:
        spec_lines.append(esc(vm.breach_summary(b)))
    spec_block = ui.evidence_card(
        "Specification assessment",
        "Outside specification (OOS)" if row["oos"] else "Within specification",
        bool(row["oos"]),
        spec_lines,
    )
    return f'<div class="evidence-grid">{i_block}{mr_block}{spec_block}</div>'


@st.dialog("Sample investigation", width="large")
def details_dialog(sample_id: str) -> None:
    result: AnalysisResult | None = st.session_state.get(state.RESULT_KEY)
    row = _flag_row(result, sample_id) if result is not None and result.flags is not None else None
    if row is None:
        st.warning("This sample is no longer part of the current analysis.")
        return
    lim = result.gate.limits
    data_row = _data_row(result, sample_id)
    category = str(row["category"])
    kind = vm.signal_type(row)
    info = [
        ("Sample ID", esc(sample_id)),
        ("Date", esc(vm.fmt_date(row[config.COL_DATE]))),
        ("Product", esc(data_row[config.COL_PRODUCT])),
        ("Test", esc(data_row[config.COL_TEST])),
        ("Measured result", f"{vm.fmt(row[config.COL_RESULT])} {esc(config.UNIT)}"),
        ("Classification", ui.category_pill(category)),
        ("Signal type", esc(theme.SIGNAL_TYPE_LABELS[kind])),
    ]
    st.html(
        '<div class="card"><div class="stat-label">Sample information</div>'
        '<div class="info-grid">'
        + "".join(f"<div><span>{k}</span><b>{v}</b></div>" for k, v in info)
        + "</div></div>"
    )
    st.markdown(
        "**Result position** - specification limits (red, dotted) and control limits (teal, dashed)"
    )
    st.plotly_chart(
        charts.build_position_indicator(
            float(row[config.COL_RESULT]), lim, color=theme.CATEGORY_COLORS[category]
        ),
        key=f"position_{sample_id}",
        config=_NO_TOOLBAR,
        width="stretch",
    )
    st.html(_assessments(row, lim))
    st.plotly_chart(
        charts.build_mr_comparison(
            str(row["previous_sample_id"]),
            float(row["previous_result"]),
            sample_id,
            float(row[config.COL_RESULT]),
            float(row["MR"]),
            lim.mr_ucl,
        ),
        key=f"mr_compare_{sample_id}",
        config=_NO_TOOLBAR,
        width="stretch",
    )
    st.html(f'<div class="card reason"><b>Reason:</b> {esc(row["explanation"])}</div>')
    with st.expander("Suggested investigation steps (educational)"):
        steps_en = "".join(f"<li>{esc(en)}</li>" for en, _ in glossary.INVESTIGATION_STEPS)
        steps_he = "".join(f"<li>{esc(he)}</li>" for _, he in glossary.INVESTIGATION_STEPS)
        st.html(
            f"<ol>{steps_en}</ol><ol class='he-block'>{steps_he}</ol>"
            f"<p class='stat-note'>{esc(glossary.INVESTIGATION_NOTE[0])}</p>"
            f"<p class='stat-note he-block'>{esc(glossary.INVESTIGATION_NOTE[1])}</p>"
        )
    left, right = st.columns(2)
    if left.button(
        "Open in Deviation Investigation",
        key="dialog_open_investigation",
        icon=":material/troubleshoot:",
        on_click=state.go_to,
        args=("Deviation Investigation", vm.CATEGORY_ORDER, sample_id),
        width="stretch",
    ):
        st.rerun()
    if right.button(
        "Back to Overview",
        key="dialog_back_overview",
        icon=":material/arrow_back:",
        on_click=state.go_to,
        args=("Overview",),
        width="stretch",
    ):
        st.rerun()


def _alerts(result: AnalysisResult, limit: int | None = None) -> None:
    alerts = vm.build_alerts(result.flags)
    if not alerts:
        st.success("No deviations: every monitoring result is **Normal**.")
        return
    critical = sum(a.severity == "critical" for a in alerts)
    st.html(
        f'<div class="alert-panel-head" role="alert">{ui.icon("alert", 18, "#991B1B")} '
        f"{len(alerts)} deviation(s) detected · "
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
            if st.button(
                "View details",
                key=f"select_details_{sample_id}",
                type="tertiary",
                icon=":material/open_in_full:",
            ):
                details_dialog(sample_id)
        elif sample_id in baseline_ids:
            position = baseline_ids.index(sample_id)
            ui.baseline_detail(baseline.iloc[position].to_dict(), baseline_mr[position])


def _zoom_controls(chart: str) -> str:
    """Full view / zoom to control limits, plus Reset zoom. Returns the selected mode."""
    key = state.ZOOM_KEYS[chart]
    if key not in st.session_state:
        st.session_state[key] = vm.ZOOM_FULL
    left, right = st.columns([3, 1])
    with left:
        mode = st.segmented_control("View", vm.ZOOM_OPTIONS, key=key, label_visibility="collapsed")
    right.button(
        "Reset zoom",
        key=f"reset_zoom_{chart}",
        icon=":material/zoom_out_map:",
        on_click=state.reset_zoom,
        args=(chart,),
        width="stretch",
    )
    return mode or vm.ZOOM_FULL


def _hidden_warning(hidden: list[tuple[str, float]], unit: str) -> None:
    if not hidden:
        return
    listed = ", ".join(f"{sid} ({vm.fmt(value)}{unit})" for sid, value in hidden[:8])
    more = f" and {len(hidden) - 8} more" if len(hidden) > 8 else ""
    st.warning(
        f"**{len(hidden)} observation(s) outside the zoomed view** - not removed, just not "
        f"visible: {listed}{more}. Use **Full view** to see them.",
        icon=":material/visibility_off:",
    )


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
        ui.status_banner(vm.monitoring_status(result.counts))
        ui.section_header(
            "dashboard", "Monitoring status", "Click a card to open the filtered results."
        )
        ui.kpi_row(vm.build_kpis(result.counts))
        st.write("")
        left, right = st.columns([2, 3], gap="large")
        with left:
            ui.section_header("donut", "Distribution", "Share of the monitoring results.")
            _distribution(result)
        with right:
            ui.section_header("alert", "Critical alerts", "Specification deviations first.")
            _alerts(result, limit=3)
    st.write("")
    ui.section_header("compass", "Explore", "Jump to any part of the dashboard.")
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


def _distribution(result: AnalysisResult) -> None:
    shares = vm.distribution(result.counts)
    # Streamlit does not report clicks on pie slices, so the legend buttons below are the
    # working way to open the filtered results (no decorative click handler).
    st.plotly_chart(
        charts.build_distribution_donut(shares, shares[0].percent),
        key="distribution_donut",
        config=_NO_TOOLBAR,
        width="stretch",
    )
    for share in shares:
        st.button(
            f"{share.label} · {share.count} ({share.percent:.1f} %)",
            key=f"dist_{share.category}",
            icon=":material/filter_alt:",
            on_click=state.go_to,
            args=("Deviation Investigation", (share.category,), ""),
            width="stretch",
        )
    st.caption(
        "Percentages describe this monitoring set only. They are not a capability index "
        "(Cp/Cpk), a stability claim or a release decision."
    )


def data_upload(result: AnalysisResult | None) -> None:
    ui.section_header(
        "upload", "Data Upload", "Manual upload of the synthetic workbook (in memory)."
    )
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
        "limits", "Baseline & Control Limits", "Acceptance gate G1-G5 and the frozen I-MR limits."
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
    ui.section_header("pulse", "Monitoring Dashboard", "Status counts and deviation alerts.")
    if not _needs(result, complete=True):
        return
    ui.status_banner(vm.monitoring_status(result.counts))
    ui.kpi_row(vm.build_kpis(result.counts))
    st.write("")
    _alerts(result)


def individuals_chart(result: AnalysisResult | None) -> None:
    ui.section_header("line_chart", "Individuals Chart", "Each result against the frozen I limits.")
    if not _needs(result):
        return
    ui.back_buttons("i_chart")
    limits = result.gate.limits if result.gate else None
    y_range, hidden, revision = None, [], None
    if limits is not None:
        mode = _zoom_controls("i")
        revision = f"{mode}-{st.session_state.get(state.ZOOM_NONCE_KEYS['i'], 0)}"
        if mode == vm.ZOOM_LIMITS:
            y_range = vm.zoom_range(limits.i_lcl, limits.i_ucl)
            points = list(
                zip(
                    result.data[config.COL_SAMPLE_ID].astype(str),
                    result.data[config.COL_RESULT].astype(float),
                    strict=True,
                )
            )
            hidden = vm.outside_view(points, y_range)
    event = st.plotly_chart(
        charts.build_i_chart(
            result.data, limits, result.flags, y_range=y_range, uirevision=revision
        ),
        key="i_chart",
        on_select="rerun",
        selection_mode=("points", "box"),
        width="stretch",
    )
    _hidden_warning(hidden, " %")
    _bilingual(
        "<b>How to read this chart.</b> Grey points are the baseline that defined the frozen "
        "limits; the shaded areas mark the baseline and monitoring periods, and a thin line "
        "connects the monitoring results in time order. A point outside the teal dashed "
        "UCL/LCL lines is an <b>I signal</b> (OOT). The red dotted LSL/USL lines are the "
        "specification: a point outside them is <b>OOS</b>. A hollow ring marked "
        "<b>MR only</b> is <i>inside</i> the I limits: it is OOT only because of a large jump "
        "from the previous result (see the Moving Range chart).",
        "<b>איך לקרוא את הגרף.</b> הנקודות האפורות הן ה-baseline שממנו חושבו הגבולות הקפואים; "
        "הרקע המוצלל מסמן את תקופת ה-baseline ואת תקופת ה-monitoring, וקו דק מחבר את תוצאות "
        "ה-monitoring לפי סדר הזמן. נקודה מחוץ לקווי UCL/LCL המקווקווים היא <b>אות I</b> (OOT). "
        "הקווים האדומים המנוקדים הם גבולות המפרט LSL/USL: נקודה מחוצה להם היא <b>OOS</b>. "
        "טבעת ריקה עם התווית <b>MR only</b> נמצאת <i>בתוך</i> גבולות ה-I: היא OOT רק בגלל "
        "קפיצה גדולה מהתוצאה הקודמת (ראו את גרף ה-MR).",
    )
    _chart_selection(result, event)


def moving_range_chart(result: AnalysisResult | None) -> None:
    ui.section_header("range_chart", "Moving Range Chart", "Jumps between consecutive results.")
    if not _needs(result):
        return
    ui.back_buttons("mr_chart")
    limits = result.gate.limits if result.gate else None
    y_range, hidden, revision = None, [], None
    if limits is not None:
        mode = _zoom_controls("mr")
        revision = f"{mode}-{st.session_state.get(state.ZOOM_NONCE_KEYS['mr'], 0)}"
        if mode == vm.ZOOM_LIMITS:
            y_range = vm.mr_zoom_range(limits.mr_ucl)
            baseline, _ = spc.split_phases(result.data)
            baseline_mr = spc.moving_ranges(baseline[config.COL_RESULT].astype(float)).tolist()
            points = list(
                zip(
                    baseline[config.COL_SAMPLE_ID].astype(str).tolist()[1:],
                    baseline_mr,
                    strict=True,
                )
            )
            if result.flags is not None:
                points += list(
                    zip(
                        result.flags[config.COL_SAMPLE_ID].astype(str),
                        result.flags["MR"],
                        strict=True,
                    )
                )
            hidden = vm.outside_view(points, y_range)
    event = st.plotly_chart(
        charts.build_mr_chart(
            result.data, limits, result.flags, y_range=y_range, uirevision=revision
        ),
        key="mr_chart",
        on_select="rerun",
        selection_mode=("points", "box"),
        width="stretch",
    )
    _hidden_warning(hidden, " pp")
    _bilingual(
        "<b>How to read this chart.</b> Each point is MR = |current result − previous result|, "
        "in percentage points (the first baseline result has no MR). Monitoring points are "
        "coloured by the <b>actual MR signal</b>: amber diamonds are above UCL_MR, teal circles "
        "are not. The overall classification is shown in the tooltip. "
        "<b>Why can a result be within specification and still have an MR signal?</b> The "
        "specification asks whether one result is acceptable; the MR chart asks whether the "
        "change from the previous result is unusually large for this process. A jump from "
        "95.7 to 98.0 ends inside the specification, yet the jump itself is abnormal.",
        "<b>איך לקרוא את הגרף.</b> כל נקודה היא MR = |התוצאה הנוכחית − התוצאה הקודמת|, "
        "ביחידות של נקודות אחוז (לתוצאת ה-baseline הראשונה אין MR). נקודות ה-monitoring "
        "צבועות לפי <b>אות ה-MR בפועל</b>: מעוין ענבר מעל UCL_MR, ועיגול טורקיז לא. הסיווג "
        "הכללי מופיע בחלונית שעולה במעבר עכבר. <b>למה תוצאה יכולה להיות בתוך המפרט ועדיין "
        "לקבל אות MR?</b> המפרט בודק אם תוצאה אחת מקובלת; גרף ה-MR בודק אם השינוי מהתוצאה "
        "הקודמת גדול באופן חריג לתהליך הזה. קפיצה מ-95.7 ל-98.0 מסתיימת בתוך המפרט, אבל "
        "הקפיצה עצמה חריגה.",
    )
    _chart_selection(result, event)


def deviation_investigation(result: AnalysisResult | None) -> None:
    ui.section_header(
        "search", "Deviation Investigation", "Filter, search and inspect every monitoring result."
    )
    if not _needs(result, complete=True):
        return
    ui.back_buttons("deviation", results=False)
    defaults = {
        state.FILTER_KEY: list(vm.CATEGORY_ORDER),
        state.DEV_I_KEY: "Any",
        state.DEV_MR_KEY: "Any",
        state.DEV_SPEC_KEY: "Any",
        state.QUERY_KEY: "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    with st.container(border=True):
        top_left, top_right = st.columns([3, 2])
        with top_left:
            selected = st.pills(
                "Classification",
                options=list(vm.CATEGORY_ORDER),
                selection_mode="multi",
                format_func=vm.label,
                key=state.FILTER_KEY,
            )
        with top_right:
            query = st.text_input(
                "Search Sample ID",
                key=state.QUERY_KEY,
                placeholder="e.g. 042",
                icon=":material/search:",
            )
        c1, c2, c3, c4 = st.columns([2, 2, 2, 1.4])
        i_choice = c1.segmented_control(
            "I signal",
            vm.SIGNAL_FILTER_OPTIONS,
            key=state.DEV_I_KEY,
            help="Result outside LCL_I/UCL_I",
        )
        mr_choice = c2.segmented_control(
            "MR signal", vm.SIGNAL_FILTER_OPTIONS, key=state.DEV_MR_KEY, help="MR above UCL_MR"
        )
        spec_choice = c3.segmented_control(
            "Spec violation",
            vm.SIGNAL_FILTER_OPTIONS,
            key=state.DEV_SPEC_KEY,
            help="Result outside LSL/USL (OOS)",
        )
        c4.button(
            "Clear filters",
            key="clear_filters",
            icon=":material/filter_alt_off:",
            on_click=state.clear_filters,
            width="stretch",
        )
    filtered = vm.filter_flags(
        result.flags,
        selected or [],
        query or "",
        i_signal=i_choice or "Any",
        mr_signal=mr_choice or "Any",
        spec_violation=spec_choice or "Any",
    )
    st.html(
        f'<div class="match-count"><b>{len(filtered)}</b> of {len(result.flags)} monitoring '
        "results match the filters.</div>"
    )
    alerts = vm.build_alerts(filtered)
    if alerts:
        columns = st.columns(2)
        for index, alert in enumerate(alerts):
            with columns[index % 2]:
                if ui.alert_card(alert, 100 + index):
                    details_dialog(alert.sample_id)
    elif not filtered.empty:
        st.success("The selected rows are all **Normal** - no limit was exceeded.")
    else:
        st.info("No monitoring result matches these filters. Use **Clear filters** to reset.")
    table = vm.investigation_table(filtered)
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        column_config={
            "Result": st.column_config.NumberColumn(format="%.3f", help="Purity (%)"),
            "MR": st.column_config.NumberColumn(
                format="%.3f", help="Moving range, percentage points"
            ),
            "I signal": st.column_config.CheckboxColumn(help="Result outside LCL_I/UCL_I"),
            "MR signal": st.column_config.CheckboxColumn(help="MR above UCL_MR"),
            "Spec violation": st.column_config.CheckboxColumn(help="Result outside LSL/USL (OOS)"),
            "Exceeded limits": st.column_config.TextColumn(
                help="Limit value and deviation (percentage points)"
            ),
            "Reason": st.column_config.TextColumn(width="large"),
        },
    )


def knowledge_center(result: AnalysisResult | None) -> None:  # noqa: ARG001
    ui.section_header(
        "book", "Statistical Knowledge Center", "What each calculation means - English and Hebrew."
    )
    principles = "".join(
        f"<li><span>{esc(en)}</span><span class='he-block'>{esc(he)}</span></li>"
        for en, he in glossary.PRINCIPLES
    )
    st.html(
        f'<div class="card principles"><div class="stat-label">Key principles · '
        f"עקרונות מרכזיים</div><ol>{principles}</ol></div>"
    )
    st.write("")
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.markdown("**Control limits are not specification limits** (illustrative numbers)")
        st.plotly_chart(
            charts.build_limits_illustration(),
            key="illustration",
            config=_NO_TOOLBAR,
            width="stretch",
        )
    with right:
        _bilingual(
            "The teal band is the range of normal process variation (control limits, from the "
            "baseline). The red lines are the acceptance limits (specification). The amber "
            "point is inside the specification but outside the control limits: <b>OOT, not "
            "OOS</b>.",
            "הפס הטורקיז הוא טווח השונות הרגילה של התהליך (גבולות בקרה, מה-baseline). הקווים "
            "האדומים הם גבולות הקבלה (מפרט). הנקודה הכתומה בתוך המפרט אבל מחוץ לגבולות "
            "הבקרה: <b>OOT, לא OOS</b>.",
        )
    st.write("")
    rows = "".join(
        f"<tr><td><b>{esc(t.abbr)}</b></td><td>{esc(t.name_en)}<br>"
        f'<span class="stat-note">{esc(t.en)}</span></td>'
        f'<td class="he-block">{esc(t.name_he)}<br>'
        f'<span class="stat-note">{esc(t.he)}</span></td></tr>'
        for t in glossary.TERMS.values()
    )
    st.html(
        '<div class="card"><div class="stat-label">Glossary · מילון מונחים '
        f"({len(glossary.TERMS)})</div>"
        '<table style="width:100%;border-collapse:collapse;font-size:.86rem">'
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
            en.markdown(
                f"{topic.en}\n\n**Example:** {topic.example_en}\n\n"
                f"**Why it matters:** {topic.why_en}"
            )
            he.html(
                f'<div class="he-block">{esc(topic.he)}<br><br><b>דוגמה:</b> '
                f"{esc(topic.example_he)}<br><br><b>למה זה חשוב:</b> {esc(topic.why_he)}</div>"
            )


def about(result: AnalysisResult | None) -> None:  # noqa: ARG001
    ui.section_header("info", "About the Project", "Purpose, scope, privacy and architecture.")
    st.html(
        '<div class="card">'
        "<p><b>QC OOT Monitor</b> is an <b>educational prototype</b> built by a QC laboratory "
        "manager learning software development. It monitors the Purity (%) results of one "
        f"fictional product (<code>{esc(config.PRODUCT)}</code>) with I-MR control charts.</p>"
        "<ul>"
        "<li><b>Synthetic data only.</b> No real company, product, batch or laboratory data.</li>"
        "<li><b>Educational QC laboratory prototype — synthetic data only.</b> "
        "Not a validated GMP tool. "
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
