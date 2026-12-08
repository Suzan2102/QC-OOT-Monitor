# PLAN.md – Development Plan (9 Phases)

Phase-by-phase plan for the instructor-approved MVP.
Rules: [CLAUDE.md](CLAUDE.md) · Specification: [SPEC.md](SPEC.md) · Tests: [docs/TEST_PLAN.md](docs/TEST_PLAN.md)
Progress log: `docs/01_Development_Log.md` · Future ideas: `docs/08_V2_Backlog.md`

**MVP scope (binding definition: SPEC §2):** one fictional product `DEMO-P01`, one test Purity (%),
synthetic Excel (LSL 96 %, USL 100 %, target 98 %) stored outside the repo and uploaded manually, ≥ 30 baseline and ≥ 1 monitoring
observations, I-MR limits frozen from the baseline, a baseline acceptance gate, and independent OOT and OOS
flags with deterministic calculations, running locally.
Excluded: Priority, RAG, runtime AI, external APIs, multiple products and automatic refresh.

Every phase follows the same cycle: **plan (Hebrew) → approval → implement → verify → document → stop**.
Commands are for **Windows CMD**, run from the project root with `.venv` active:

```cmd
cd /d "%USERPROFILE%\QC-OOT-Monitor"
.venv\Scripts\activate.bat
```

**Standard quality gate** (required at the end of every phase):

```cmd
python -m pytest -v
python -m ruff check .
python -m ruff format --check .
git status
```

---

## Phase 01 – Project setup ✅ Done
**Objective:** An isolated environment and the basic project structure.
- [x] `.venv` with Python 3.12, and dependencies installed
- [x] `src/qc_oot_monitor/`, `tests/`, `scripts/`, `docs/`
- [x] `README.md`, `.gitignore`, `requirements.in`, `requirements-dev.in`, `pyproject.toml`
- [x] Environment smoke tests

**Acceptance:** `pip check` is clean, the quality gate passes, and `git check-ignore` confirms that `.env`, `.venv/`, Excel files and caches are ignored.
**Git checkpoint:** Together with Phase 02 (no commits exist yet).

---

## Phase 02 – Documentation and specification ✅ Done (pending instructor review)
**Objective:** Define the rules, plan, specification and tests before writing any logic.
- [x] `CLAUDE.md`: permanent instructions, MVP and privacy rules, development, testing and Git rules
- [x] `PLAN.md`: this file
- [x] `SPEC.md`: architecture, data schema, I-MR, baseline gate, OOT/OOS, upload, acceptance criteria
- [x] `docs/TEST_PLAN.md`: test cases and traceability
- [x] `docs/08_V2_Backlog.md`: all future features (the single backlog)
- [x] Obsidian docs updated

**Acceptance:** All the files above exist. No application logic is added. The quality gate passes.
**Git checkpoint (done by the user):** The first commit on `main`:
```cmd
git add .
git status
git commit -m "Phase 01-02: project setup, rules, plan, specification and test plan"
```
Before committing, confirm that `git status` lists no `.env`, Excel, `.venv` or cache files.

---

## Phase 03 – Synthetic data generator ✅ Done (pending instructor review)
**Objective:** Create the synthetic workbook and its expected-results manifest **outside** the repository (SPEC §5.1–5.2a).
- [x] `scripts/generate_demo_data.py` with a required `--output`, an optional `--overwrite`, and fixed seed `20261205`
- [x] Sheet `QC_RESULTS`, columns `Sample_ID, Date, Product, Test, Result, Phase`. DEMO-P01, Purity, %, LSL 96, USL 100, target mean 98
- [x] 30 baseline rows, verified before writing: within spec, $\overline{MR}>0$, no I or MR signals
- [x] 20 monitoring rows: normal, high I inside spec, low I inside spec, below LSL, deliberate MR-only signal. Results within 0–100
- [x] Markdown manifest of expected scenarios, next to the workbook (not in the input columns)
- [x] Refuses: paths inside the repository, non-`.xlsx` files, overwriting without `--overwrite`
- [x] Re-reads the written workbook and verifies it independently
- [x] Tests (TEST_PLAN §3), including dedicated **OOS-only** classification tests of the generator's oracle (D-016)
- [x] Generated at `%USERPROFILE%\QC_DATA\DEMO-P01\Purity.xlsx`

```cmd
cd /d "%USERPROFILE%\QC-OOT-Monitor"
.venv\Scripts\activate.bat
python scripts\generate_demo_data.py --output "%USERPROFILE%\QC_DATA\DEMO-P01\Purity.xlsx"
echo %ERRORLEVEL%
dir "%USERPROFILE%\QC_DATA\DEMO-P01"
git status
```
To regenerate on purpose: add `--overwrite` (close the file in Excel first).

**Acceptance:** AC-01, AC-02. The workbook exists externally. No Excel file appears in `git status`. The quality gate passes.
**Git checkpoint:** Commit on `main` (no commit exists yet, so no branch): `Phase 03: synthetic demo data generator`.

---

## Phase 04 – Configuration, loading and validation ✅ Done (pending instructor review)
**Objective:** Read the uploaded bytes and validate the structure (SPEC §4, §5.2–5.3).
- [x] `config.py`: constants only, with no data path, plus `check_spec_config()`
- [x] `data_loader.py`: `.xlsx` bytes or file-like object → DataFrame, in memory only. Paths are refused
- [x] `validation.py`: all rules from §5.3 (CFG, V01–V11), returning every error with Excel row numbers
- [x] No sorting, filling in or dropping of rows. `Phase` must be exactly `baseline`/`monitoring` (D-020)
- [x] Tests with in-memory files (TEST_PLAN §4): `test_config.py`, `test_data_loader.py`, `test_validation.py`

**Acceptance:** AC-03. The quality gate passes.
**Git checkpoint:** Branch `phase/04-loading-validation` (created from `dev`). Commit (by the user) `Phase 04: config, data loading and validation`.

---

## Phase 05 – SPC calculations and baseline acceptance gate ✅ Done (pending instructor review)
**Objective:** I-MR formulas, frozen limits and the gate G1–G5 (SPEC §6–7).
- [x] `spc.py`: moving ranges, $\bar{x}$, $\overline{MR}$, I/MR limits, and a gate result with the reason for each condition
- [x] Formulas (`compute_imr_limits`) are separate from the minimum-30 policy (`evaluate_baseline_gate`)
- [x] Limits are calculated from the baseline only, frozen (`ImrLimits`, frozen dataclass), and released only when the gate passes
- [x] Baseline rows are never removed, and limits are never clamped to the spec
- [x] Tests in `tests/test_statistics.py`: hand-calculated values, a separate failure test for each gate condition, and proof that monitoring cannot change the limits (TEST_PLAN §5)

```cmd
python -m pytest tests	est_statistics.py -v
```

**Acceptance:** AC-04, AC-05, AC-06, AC-07. The quality gate passes.
**Git checkpoint:** Branch `phase/05-spc-gate` (created from `dev`). Commit (by the user) `Phase 05: I-MR calculations and baseline gate`.

---

## Phase 06 – Independent OOT and OOS detection ✅ Done (pending instructor review)
**Objective:** Single-point rule, independent flags for monitoring rows (SPEC §8, D-022).
- [x] `detection.py`: `i_signal`, `mr_signal`, `oot = i_signal OR mr_signal`, `oos`; category NORMAL / OOT / OOS / OOT_AND_OOS; deterministic explanations
- [x] Runs only when the gate passed (`MonitoringBlockedError` otherwise). First MR uses the last baseline result
- [x] Strict inequalities, full precision, no epsilon; rounding only in the explanation text
- [x] Tests in `tests/test_detection.py`: all 8 flag combinations, values on the limits, MR only, independence, demo dataset vs manifest (TEST_PLAN §6)

```cmd
python -m pytest tests\test_detection.py -v
```

**Acceptance:** AC-08. The quality gate passes.
**Git checkpoint:** Branch `phase/06-detection` (created from `phase/05-spc-gate`). Commit (by the user) `Phase 06: independent OOT and OOS detection`.

---

## Phase 07 – Charts and Streamlit application ✅ Done (pending instructor review)
**Objective:** Plotly I-MR charts and the local app with manual upload (SPEC §9). The former Phase 07 (charts) and Phase 08 (app) were combined, following the guide (D-023).
- [x] `charts.py`: I chart (baseline/monitoring separation, frozen CL/UCL/LCL, LSL/USL, categories) and MR chart. No Streamlit import
- [x] `analysis.py`: pipeline load → validate → gate → detection, no own calculations
- [x] `app.py`: SYNTHETIC DATA ONLY banner, fixed DEMO-P01 / Purity (%), upload, **Run analysis**, stale results cleared, errors, gate, 4 counts + total, charts, deviations and results tables
- [x] `.streamlit/config.toml`: `localhost` only, telemetry off, no file watcher / auto-refresh
- [x] Tests: `test_charts.py`, `test_analysis.py`, `test_app.py` (AppTest). Manual browser check

```cmd
python -m streamlit run app.py
```
Stop: **Ctrl+C** in the CMD window.

**Acceptance:** AC-09. The manual checks in TEST_PLAN §8 pass. The quality gate passes.
**Git checkpoint:** Branch `phase/07-charts-app` (created from `phase/06-detection`). Commit (by the user) `Phase 07: Plotly charts and Streamlit app`.

---

## Phase 08 – Premium UI/UX dashboard ✅ Done (pending instructor review)
**Objective:** A professional, interactive laboratory dashboard **without changing any statistical result** (D-024).
- [x] Regression snapshot taken **before** any change (commit `60fdf06`) for two synthetic datasets; `tests/test_regression.py` compares limits, gate, counts and all 20 rows exactly
- [x] `detection.py`: structured deviation fields (`i_limit_name`, `i_limit`, `i_excess`, `mr_limit`, `mr_excess`, `spec_limit_name`, `spec_limit`, `spec_excess`), additive only
- [x] `src/qc_oot_monitor/ui/`: `theme`, `glossary` (EN/HE), `view_model`, `assets` (pure) and `components`, `sections`, `state` (Streamlit), `styles.css`, local SVG assets
- [x] Sidebar navigation (9 sections), clickable KPI cards → filtered Deviation Investigation, animated counters, alert cards with exceeded limit and deviation, slow pulse for critical alerts, reduced-motion support
- [x] Chart point selection → sample details; bilingual tooltips; Statistical Knowledge Center
- [x] Optional local brand logo `assets/brand/logo.svg|png` (ignored by Git); neutral placeholder by default
- [x] Tests: `test_regression.py`, `test_ui_view_model.py`, `test_app.py` (end-to-end AppTest), updated `test_charts.py`; manual browser check

```cmd
python -m pytest -v
python -m ruff check .
python -m ruff format --check .
python -m pip check
python -m streamlit run app.py
```

**Acceptance:** all tests pass; reference values unchanged (30/20, 14/5/0/1, CL 98.004, LCL_I 97.696, UCL_I 98.311, MR-bar 0.116, UCL_MR 0.377).
**Git checkpoint:** Branch `phase/08-premium-ui` (from `phase/07-charts-app`, commit `60fdf06`). Commit (by the user) `Phase 08: premium UI/UX dashboard`.

---

## Phase 08B – Final professional UI/UX refinement ✅ Done (pending final approval)
**Objective:** Refine the approved Phase 08 dashboard without changing any statistical result (D-025).
- [x] Regression first: snapshot tests and the real `QC_OOT_Demo_Purity.xlsx` compared at full precision (limits, gate, 20 rows incl. explanations)
- [x] `detection.py` (additive): `previous_sample_id`, `previous_result` - the observation each MR was calculated from
- [x] Overview: monitoring status indicator, distribution donut with counts and percentages, clickable legend buttons
- [x] Alerts: I / MR / Spec yes-no tags, ▲▼ direction, deviation in percentage points; full explanation moved to View Details
- [x] I chart: monitoring line, phase shading, values beside CL/UCL/LCL/LSL/USL, six signal types (MR-only shown as a ring inside the I limits), Full view / Zoom / Reset zoom with a hidden-observations warning
- [x] MR chart: monitoring line, phase shading, values beside lines, "Moving Range (percentage points)", colour by the actual MR signal, previous/current tooltip, zoom
- [x] Deviation Investigation: I / MR / Spec filters, Clear filters, match count, Back buttons; KPI links reset signal filters
- [x] View Details: sample information, result-position scale, three evidence blocks, previous vs current comparison, educational investigation steps
- [x] Knowledge Center: 18 terms, 5 key principles, examples, illustration; Reduce motion switch; HPLC SVG
- [x] Tests: 336 passed (52 new); manual browser check

**Acceptance:** all tests pass; reference values unchanged; no reference value written in the app code.
**Git checkpoint:** Branch `phase/08b-ui-refinement` (from `b9f1e97`). Commit (by the user) `Phase 08B: final UI/UX refinement`.

---

## Phase 09 – End-to-end testing, final documentation and review ✅ Done (pending instructor review)
**Objective:** A complete MVP that can be presented.
- [x] End-to-end tests: synthetic file → validation → gate → limits → flags, compared to the expected values (`test_regression.py`, `test_detection.py`, `test_analysis.py`, `test_app.py`)
- [x] Complete the traceability table in TEST_PLAN (every AC → test → result)
- [x] Fresh-install check: new clone → new Python 3.12 `.venv` → `requirements.txt` → 336 tests, Ruff, `pip check` → app starts (README instructions corrected for Python 3.12)
- [x] Update the README run instructions (portable `%USERPROFILE%` paths, verified in `cmd.exe`) and complete the Obsidian docs
- [x] `docs/PROJECT_SUMMARY_HE.md` and `docs/DEMO_SCRIPT.md`
- [x] Security and privacy audit of tracked files and Git history (no secrets, no Excel files)
- [ ] Demo walkthrough for the instructor (script ready: `docs/DEMO_SCRIPT.md`)
- [x] Release tag `v1.0.0` (annotated) on the final documentation commit, created only after all checks pass
- [x] Resolve the Git-history privacy finding: history sanitized in a separate copy and published to a new private repository (`main`, `dev`); 17/17 privacy checks pass

**Acceptance:** AC-01 to AC-10 are all verified, and the instructor approves.
**Git checkpoint:** `main` = `dev` in the new private repository; annotated tag `v1.0.0`.

---

## UI refresh – Scientific Premium visual style ✅ Done (approved by the user) – `v1.1.0`
**Objective:** A more professional scientific look, with no functional or statistical change.
- [x] Original line-art laboratory hero, thin line icons instead of emoji, low-opacity molecular background, neutral scientific logo mark, polished cards and section headers (decision D-028)
- [x] All 336 `v1.0.0` tests kept and passing, plus 11 new visual-asset tests (347 passed); Ruff and `pip check` clean
- [x] Calculation modules, generator, fixtures and `app.py` unchanged since `v1.0.0`; reference values verified in the browser
- [x] Privacy audit of the full history and of all visual assets (20/20 PASS)

**Git checkpoint:** branch `ui/scientific-premium` merged into `dev` and `main` (no force-push); annotated tag `v1.1.0`. Tag `v1.0.0` is unchanged.
