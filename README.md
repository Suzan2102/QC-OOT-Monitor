# QC-OOT-Monitor

A local Streamlit dashboard for Quality Control (QC) laboratories. It monitors the Purity (%)
results of **one fictional product** with I-MR statistical control charts and flags
**Out-of-Trend (OOT)** and **Out-of-Specification (OOS)** results, using deterministic Python
calculations.

**Version:** `v1.1.0` (Scientific Premium visual style). The first release `v1.0.0` is kept.

> **Educational prototype · synthetic data only.** All products, batches and results are
> fictional. This is not a validated GMP system and must not be used for real quality decisions.

---

## Contents

1. [Objectives](#objectives) · 2. [MVP scope](#mvp-scope-instructor-approved) ·
3. [Installation](#installation-windows-cmd) · 4. [Synthetic data](#generate-the-external-synthetic-workbook) ·
5. [Run the app](#run-the-app-and-upload-the-workbook) · 6. [Statistical method](#statistical-method) ·
7. [OOT and OOS](#oot-and-oos-definitions) · 8. [Dashboard](#dashboard-tour) ·
9. [Limitations](#limitations) · 10. [Test results](#test-results) ·
11. [Project structure](#project-structure) · 12. [V2](#future-development-v2)

---

## Objectives

- Show the history of one QC test result as an easy-to-read trend.
- Calculate I-MR (Individuals and Moving Range) control limits from an accepted baseline and freeze them.
- Detect OOS results (outside the specification) and OOT results (outside the frozen control
  limits), **independently**.
- Base every flag on **deterministic, reproducible Python calculations**. No AI or
  machine-learning model decides whether a result is OOT or OOS.

## MVP scope (instructor-approved)

| Item | MVP value |
|---|---|
| Product | `DEMO-P01` (fictional) |
| Test | Purity (%) · synthetic specification LSL 96 %, USL 100 % |
| Data | Synthetic Excel (`.xlsx`) stored **outside** the project and uploaded manually |
| Baseline | ≥ 30 observations, must pass the baseline acceptance gate (G1–G5) |
| Monitoring | ≥ 1 observation |
| Charts | I and MR charts, limits frozen from the baseline |
| Detection | Independent OOT and OOS flags, single-point rule |
| Runtime | Local Streamlit app, no automatic refresh, no network calls |

Not included: Priority/ERP/LIMS, RAG, runtime AI, external APIs, databases, multiple products
or tests, automatic refresh, run rules (Nelson / Western Electric).

---

## Installation (Windows CMD)

Requirements: Windows 10/11, **Python 3.12** (64-bit) and Git. All commands are for **CMD**
(not PowerShell). The examples clone the project into `%USERPROFILE%\QC-OOT-Monitor`; change
the path if you prefer another folder.

### 1. Check that Python 3.12 is available

```cmd
py -0p
py -3.12 --version
```

- `py -3.12 --version` must print `Python 3.12.x`.
- If it prints *No suitable Python runtime found*, install Python 3.12 (64-bit) from
  python.org and open a **new** CMD window. If Python 3.12 is installed in another way (for
  example with `uv`), use the full path of its `python.exe` in step 3 instead of `py -3.12`.
- Do **not** rely on plain `python` to create the environment: on many computers it points to a
  different version (for example Anaconda or Python 3.14). If an Anaconda or another virtual
  environment is active, run `conda deactivate` or `deactivate` first.

### 2. Get the code

```cmd
cd /d "%USERPROFILE%"
git clone https://github.com/Suzan2102/QC-OOT-Monitor.git QC-OOT-Monitor
cd /d "%USERPROFILE%\QC-OOT-Monitor"
```

### 3. Create the virtual environment with Python 3.12 and install the dependencies

```cmd
py -3.12 -m venv .venv
.venv\Scripts\activate.bat
python --version
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip check
```

- After activation, `python --version` must print `Python 3.12.x`. If it does not, delete the
  environment (`deactivate`, then `rmdir /s /q .venv`) and repeat step 3 with the correct
  interpreter, for example `"C:\Path\To\Python312\python.exe" -m venv .venv`.
- `requirements.txt` holds the **pinned** versions used during development (runtime and
  development tools: pytest, Ruff). `requirements.in` (runtime) and `requirements-dev.in`
  (pytest, Ruff) list the direct dependencies without versions.
- To leave the virtual environment: `deactivate`.

### 4. Check the installation

```cmd
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
```

Expected: `336 passed`, `All checks passed!`, `48 files already formatted`.

## Generate the external synthetic workbook

The generator writes the workbook **outside the repository**, to the path given with the
required `--output` argument, plus an expected-results manifest next to it. It uses a fixed
seed (`20261205`), so the data is reproducible.

```cmd
cd /d "%USERPROFILE%\QC-OOT-Monitor"
.venv\Scripts\activate.bat
python scripts\generate_demo_data.py --output "%USERPROFILE%\QC_DATA\DEMO-P01\Purity.xlsx"
echo %ERRORLEVEL%
dir "%USERPROFILE%\QC_DATA\DEMO-P01"
```

- Exit code `0` = written; `1` = refused (path inside the repository, not `.xlsx`, or the file
  already exists). Run `echo %ERRORLEVEL%` on its **own line**.
- To regenerate on purpose, close the file in Excel and add `--overwrite`.
- Workbook: sheet `QC_RESULTS`, columns `Sample_ID, Date, Product, Test, Result, Phase`,
  with `Phase` = `baseline` or `monitoring` (lowercase). Full schema: [SPEC.md](SPEC.md) §5.2.
- Details: [scripts/README.md](scripts/README.md).

## Run the app and upload the workbook

```cmd
cd /d "%USERPROFILE%\QC-OOT-Monitor"
.venv\Scripts\activate.bat
python -m streamlit run app.py
```

1. The browser opens `http://localhost:8501`. The app listens on **this computer only**
   (`.streamlit/config.toml`: `server.address = "localhost"`), and usage telemetry is off.
2. In the sidebar, click **Upload** and choose the workbook from any local folder, for example
   `%USERPROFILE%\QC_DATA\DEMO-P01\Purity.xlsx`.
3. Press **Run analysis**. Nothing is analysed before you press it, and nothing refreshes
   automatically.
4. The file is read **in memory** and never saved by the app. Changing or removing the file
   clears the previous results.
5. **Stop the app:** press **Ctrl+C** in the CMD window, then close the browser tab.

---

## Statistical method

All limits are calculated **only from the baseline** results `x1 … xn`, in file order, and then
**frozen**. Calculations use full precision; values are rounded to 3 decimals for display only.

| Quantity | Formula |
|---|---|
| Moving range | `MR_i = \|x_i − x_(i−1)\|`, for i = 2 … n (the first result has no MR) |
| Mean (I-chart CL) | `x̄ = Σ x_i / n` |
| Average moving range | `MR̄ = Σ MR_i / (n − 1)` |
| I chart | `UCL_I = x̄ + 2.66 × MR̄`, `LCL_I = x̄ − 2.66 × MR̄` (2.66 = 3 / d2, d2 = 1.128) |
| MR chart | `CL_MR = MR̄`, `UCL_MR = 3.267 × MR̄` (D4), `LCL_MR = 0` |
| First monitoring MR | `\|x_first monitoring − x_last baseline\|` |

**Baseline acceptance gate.** The limits are frozen only if all conditions pass; otherwise
monitoring is blocked and no point is ever removed:

| Gate | Condition |
|---|---|
| G1 | n ≥ 30 baseline results |
| G2 | every baseline result within LSL–USL |
| G3 | MR̄ > 0 |
| G4 | every baseline result within LCL_I–UCL_I |
| G5 | every baseline MR ≤ UCL_MR |

A value **exactly on** a limit counts as within the limit (strict inequalities for signals).

## OOT and OOS definitions

For each **monitoring** result (only when the gate passed):

| Flag | Rule | Uses |
|---|---|---|
| `i_signal` | result < LCL_I or result > UCL_I | frozen I-chart limits |
| `mr_signal` | MR > UCL_MR | frozen MR-chart limit |
| **OOT** | `i_signal` OR `mr_signal` | control limits only |
| **OOS** | result < LSL or result > USL | specification only |

OOT and OOS are **independent**. The category is `NORMAL`, `OOT` (OOT only), `OOS` (OOS only)
or `OOT_AND_OOS`. Each result also gets a deterministic explanation that names the exceeded
limit and the deviation in percentage points. Control limits are **not** specification limits:
a result can be within specification and still be OOT. An OOT signal is a reason to look
closer, not proof of a failure.

---

## Dashboard tour

| Section | What you can do |
|---|---|
| Overview | Status indicator, KPI cards (click → filtered results), distribution donut, critical alerts |
| Data Upload | File summary, validation errors with Excel row numbers, data preview |
| Baseline & Control Limits | Gate G1–G5 and the frozen CL / LCL_I / UCL_I / MR-bar / UCL_MR |
| Monitoring Dashboard | Alert cards: sample, result, I / MR / Spec status, exceeded limit, deviation, **View details** |
| Individuals Chart | Baseline/monitoring shading, values beside each limit, signal types, Full view / Zoom / Reset zoom |
| Moving Range Chart | MR coloured by the actual MR signal, previous/current results in the tooltip, zoom |
| Deviation Investigation | Filters (classification, I, MR, Spec), Sample ID search, Clear filters, table with reasons |
| Statistical Knowledge Center | 18-term English/Hebrew glossary, formulas, examples, key principles |
| About the Project | Purpose, scope, privacy and architecture |

**View details** opens a sample investigation view: sample information, a scale showing the
result against LSL, LCL, CL, UCL and USL, separate I / MR / specification assessments, the
previous-versus-current comparison and educational investigation steps (no automatic decision).
A **Reduce motion** switch in the sidebar turns off all animations.

**Visual style.** The hero shows an original line drawing of an analytical laboratory, section
headers use thin line icons, and a faint molecular pattern sits behind the content. All of it
is local SVG drawn for this project. There are no downloaded images and no network requests.
No third-party images, icon sets or fonts are included, so no third-party licence applies to
the visual assets in `src/qc_oot_monitor/ui/assets/` and `src/qc_oot_monitor/ui/icons.py`.

**Optional logo.** An authorised organisation logo can be placed locally at
`assets\brand\logo.svg` or `assets\brand\logo.png`. This folder is excluded from Git. Without
it a neutral placeholder is shown.

---

## Limitations

- **Educational prototype**, not a validated system (no CSV / GAMP 5, audit trail, electronic
  signatures or user management).
- **One fictional product and one test**; the specification (96–100 %) is fixed in
  `src/qc_oot_monitor/config.py`.
- **Single-point rule only.** Run rules (Nelson / Western Electric), EWMA, CUSUM and capability
  indices (Cp/Cpk) are not implemented.
- The I-MR constants assume individual measurements that are roughly independent and normally
  distributed; the app does not test these assumptions.
- The baseline must be corrected **outside** the app; points are never excluded automatically.
- Results must already be in chronological order with unique dates; the app does not sort.
- Dates must be real Excel date cells; text dates are rejected.
- Local use only: no database, no export, no automatic refresh.
- Pie-slice clicks in the donut are not supported by Streamlit; use the buttons below it.
- Part of the styling relies on Streamlit 1.68 internals and may need adjustment after upgrades.

---

## Test results

Actual results of the `v1.1.0` release run (Windows 11, Python 3.12.15, Streamlit 1.68.0):

| Command | Result |
|---|---|
| `python -m pytest -v` | **347 passed** (all 336 tests of `v1.0.0` + 11 visual-asset tests) |
| `python -m ruff check .` | `All checks passed!` |
| `python -m ruff format --check .` | `49 files already formatted` |
| `python -m pip check` | `No broken requirements found.` |
| Fresh installation for `v1.0.0` (new clone, new Python 3.12 venv, `requirements.txt`, steps 1–4 above) | 336 passed · Ruff clean · app starts on `127.0.0.1` |

The tests cover the generator, loading and validation, I-MR formulas with hand-calculated
values, the baseline gate, OOT/OOS detection (all flag combinations and values exactly on a
limit), charts, the full in-memory pipeline, the Streamlit app (AppTest) and an exact
regression check against snapshots of two synthetic datasets. Details:
[docs/06_Test_Results.md](docs/06_Test_Results.md) and [docs/TEST_PLAN.md](docs/TEST_PLAN.md).

---

## Project structure

```text
QC-OOT-Monitor/
├── app.py                  # Streamlit app (presentation only)
├── .streamlit/config.toml  # localhost only, no telemetry, no auto-refresh
├── src/qc_oot_monitor/     # config, data_loader, validation, spc, detection, charts, analysis
│   └── ui/                 # dashboard: theme, glossary, view_model, components, sections, CSS, SVG
├── scripts/                # generate_demo_data.py (external synthetic workbook)
├── tests/                  # pytest tests and synthetic regression fixtures
├── docs/                   # Obsidian vault (Hebrew), project summary, demo script, test plan
├── CLAUDE.md · PLAN.md · SPEC.md
├── pyproject.toml          # pytest and Ruff settings
└── requirements.txt / requirements.in / requirements-dev.in
```

Excel files are **never** stored in the repository (`.gitignore` excludes `*.xlsx`, `*.xls`,
`*.xlsm`, `*.xlsb`).

Documentation: [docs/PROJECT_SUMMARY_HE.md](docs/PROJECT_SUMMARY_HE.md) (Hebrew summary),
[docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) (presentation script), [SPEC.md](SPEC.md),
[PLAN.md](PLAN.md).

## Future development (V2)

Everything outside the MVP is documented separately in
[docs/08_V2_Backlog.md](docs/08_V2_Backlog.md), the single source for future ideas.

---

## Disclaimer

This is an educational project created for a QC software-development course. All products,
batches and results are fictional and synthetic. It is not an official system of any company,
it is not validated, and it must not be used for real GMP decisions.
