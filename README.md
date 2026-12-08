# QC-OOT-Monitor

A small Streamlit application for Quality Control (QC) laboratories that monitors
analytical test results over time with I-MR statistical control charts and flags
**Out-of-Trend (OOT)** and **Out-of-Specification (OOS)** results.

> **Status:** Planning / setup stage. Application code has not been written yet.
> All data used by this project is **synthetic and fictional**.

---

## Objectives

- Show the history of one QC test result as an easy-to-read trend.
- Calculate I-MR (Individuals and Moving Range) control limits.
- Detect OOS results (outside the specification limits).
- Detect OOT results (outside the frozen I-chart limits, or a moving range above the MR-chart limit), independently of OOS.
- Base every flag on **deterministic, reproducible Python calculations**.
  No AI or machine-learning model decides whether a result is OOT or OOS.
- Keep the project small, transparent, and easy to review.

---

## MVP Scope (instructor-approved)

The first version is intentionally limited to:

| Item | MVP value |
|---|---|
| Product | `DEMO-P01` (fictional) |
| Test | Purity (%) |
| Data source | Synthetic Excel (`.xlsx`) files, uploaded manually in the app |
| Data location | **Outside** the project directory |
| Baseline | ≥ 30 observations, must pass the baseline acceptance gate |
| Monitoring | ≥ 1 observation |
| Chart type | I-MR control chart, limits frozen from the baseline |
| Detection | Independent OOT and OOS flags, deterministic Python rules |
| Interface | Local Streamlit app, no automatic refresh |

Not included: Priority/ERP, RAG, runtime AI, external APIs, multiple products or tests,
automatic refresh.

### Data

- Only **synthetic** data is used. No real product, batch, or laboratory data.
- The synthetic generator `scripts/generate_demo_data.py` writes the workbook to an
  **external path** that you pass with `--output`. It also writes an expected-results manifest
  next to it. It refuses paths inside the repository and does not overwrite without `--overwrite`.
- The app has **no hardcoded data path**. You upload the Excel file manually, and it is
  processed in memory only.
- Sheet `QC_RESULTS`, columns: `Sample_ID`, `Date`, `Product`, `Test`, `Result`, `Phase`
  (`baseline` / `monitoring`). Synthetic spec: LSL 96 %, USL 100 %. The full schema is in
  [SPEC.md](SPEC.md) §5.2.

### Generate the synthetic demo data (Windows CMD)

```cmd
cd /d "%USERPROFILE%\QC-OOT-Monitor"
.venv\Scripts\activate.bat
python scripts\generate_demo_data.py --output "%USERPROFILE%\QC_DATA\DEMO-P01\Purity.xlsx"
dir "%USERPROFILE%\QC_DATA\DEMO-P01"
```

### I-MR control chart

For results `x1 ... xn`:

- Moving range: `MR_i = |x_i - x_(i-1)|`
- Individuals (I) chart:
  - Center line `CL = mean(x)`
  - `UCL = mean(x) + 2.66 × mean(MR)`
  - `LCL = mean(x) - 2.66 × mean(MR)`
- Moving Range (MR) chart:
  - Center line `CL = mean(MR)`
  - `UCL = 3.267 × mean(MR)`
  - `LCL = 0`

### OOS and OOT detection

- Control limits are calculated from **at least 30 baseline observations** and
  then kept **fixed**. Monitoring observations are compared to them.
- The baseline must pass an **acceptance gate**: it must be within spec, with all I and MR
  points within their control limits and an average moving range above zero.
  If the gate fails, monitoring is blocked.
- **OOS:** the result is outside the specification limits for Purity (%).
  The specification limits are fictional and configurable.
- **OOT:** the result is outside the frozen I-chart control limits (UCL/LCL), **or** its moving
  range is above the MR-chart UCL.
- OOT and OOS are evaluated **independently**. A result can be NORMAL, OOT, OOS,
  or OOT_AND_OOS. Full details are in [SPEC.md](SPEC.md).

---

## Project structure

```text
QC-OOT-Monitor/
├── CLAUDE.md             # permanent project rules
├── PLAN.md               # 9 development phases
├── SPEC.md               # functional and technical specification
├── app.py                # Streamlit app (UI only)
├── .streamlit/config.toml # local-only binding, no telemetry, no auto-refresh
├── src/qc_oot_monitor/   # config, data_loader, validation, spc, detection, charts, analysis
│   └── ui/               # dashboard: theme, glossary, view_model, components, sections, CSS, SVG
├── tests/                # pytest tests
├── scripts/              # generate_demo_data.py (synthetic data generator)
├── docs/                 # Obsidian vault: documentation (Hebrew), incl. TEST_PLAN.md
├── pyproject.toml        # pytest and Ruff settings
├── requirements.in       # runtime dependencies
├── requirements-dev.in   # development dependencies
└── requirements.txt      # pinned versions
```

Excel data files are **not** stored here. They are kept outside the project and are
excluded by `.gitignore`.

---

## Technologies

| Technology | Purpose |
|---|---|
| Python 3.12 | Core language |
| Streamlit | Web user interface |
| pandas | Data loading and handling |
| NumPy | Numerical calculations |
| openpyxl | Reading Excel (`.xlsx`) files |
| Plotly | Interactive control charts |
| pytest | Unit tests (development) |
| Ruff | Linting and formatting (development) |

Dependencies are listed in `requirements.in` (runtime) and
`requirements-dev.in` (development).

---

## Setup (Windows CMD)

Run these commands from the project folder.

### 1. Create the virtual environment (first time only)

```cmd
python -m venv .venv
```

### 2. Activate the virtual environment

```cmd
.venv\Scripts\activate.bat
```

### 3. Install dependencies

```cmd
python -m pip install --upgrade pip
python -m pip install -r requirements.in
python -m pip install -r requirements-dev.in
```

### 4. Check the installation

```cmd
python -m pip list
```

### 5. Deactivate when finished

```cmd
deactivate
```

### 6. Run the app

```cmd
cd /d "%USERPROFILE%\QC-OOT-Monitor"
.venv\Scripts\activate.bat
python -m streamlit run app.py
```

- The browser opens `http://localhost:8501`. The app listens on **this computer only**
  (`.streamlit/config.toml`: `server.address = "localhost"`), and usage telemetry is off.
- Click **Upload**, choose the synthetic workbook from any local folder (for example
  `%USERPROFILE%\QC_DATA\DEMO-P01\Purity.xlsx`), then press **Run analysis**.
- The file is read in memory and never saved. Nothing refreshes automatically.
- **Stop the app:** press **Ctrl+C** in the CMD window (close the browser tab as well).

### 7. Dashboard tour (Phase 08)

| Section | What you can do |
|---|---|
| Overview | KPI cards (click → filtered results), critical alerts, quick navigation |
| Data Upload | File summary, validation errors with row numbers, data preview |
| Baseline & Control Limits | Gate G1–G5, frozen CL / LCL_I / UCL_I / MR-bar / UCL_MR |
| Monitoring Dashboard | All alert cards: sample, result, exceeded limit, deviation, reason, **View details** |
| Individuals / Moving Range Chart | Click or box-select points to see sample details; reading guide (EN/HE) |
| Deviation Investigation | Classification filter, Sample ID search, signal columns, reasons |
| Statistical Knowledge Center | Bilingual glossary (15 terms) and formulas |
| About the Project | Purpose, scope, privacy, architecture |

**Phase 08B refinements:** a monitoring status indicator and distribution donut on the Overview;
zoom controls (Full view / Zoom to control limits / Reset zoom) with a warning that lists
observations outside the zoomed view; MR tooltips with the previous and current results;
I / MR / Spec filters with **Clear filters**; a full **View Details** investigation view; a
**Reduce motion** switch in the sidebar; and an 18-term bilingual glossary.

**Optional logo.** To show an authorised organisation logo, place it at
`assets\brand\logo.svg` or `assets\brand\logo.png` in the project folder. This folder is
excluded from Git. Without it, a neutral placeholder is shown. The app always states that it is
an educational prototype with synthetic data, educational QC laboratory prototype — synthetic data only.

---

## Future Development (not part of the MVP)

All future ideas (excluded from the current MVP) are kept in one place:
[docs/08_V2_Backlog.md](docs/08_V2_Backlog.md).

The development phases are listed in [PLAN.md](PLAN.md).

---

## Disclaimer

This is an educational project. All products, batches, and results are fictional.
It is not a validated system and must not be used for real GMP decisions.
