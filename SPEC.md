# SPEC.md – Functional and Technical Specification

**Project:** QC-OOT-Monitor · **Version:** MVP 0.1 (draft for instructor review) · **Date:** 2026-12-05
Rules: [CLAUDE.md](CLAUDE.md) · Plan: [PLAN.md](PLAN.md) · Tests: [docs/TEST_PLAN.md](docs/TEST_PLAN.md)

> All data is **synthetic and fictional**. This is an educational tool, not a validated GMP system.

---

## 1. Purpose
Monitor the Purity (%) results of one fictional product over time:
1. Accept a baseline only if it passes the **baseline acceptance gate** (§6).
2. Calculate the I-MR control limits from the accepted baseline and **freeze** them.
3. Compare each monitoring observation to the frozen limits (**OOT**) and to the specification (**OOS**).
   The two checks are **independent** of each other.

## 2. Scope

| In scope (MVP) | Out of scope → `docs/08_V2_Backlog.md` |
|---|---|
| Product `DEMO-P01` (fictional) | Real company data, multiple products |
| Test: Purity (%) | Other tests |
| Synthetic Excel, stored outside the repo, uploaded manually | Priority/ERP/LIMS, databases, saved paths |
| I-MR with frozen baseline limits | Nelson/Western Electric rules, Cpk, EWMA, CUSUM |
| Baseline acceptance gate | Automatic exclusion of baseline outliers |
| Single-point rule, independent OOT and OOS | RAG, runtime AI, external AI APIs, any external API |
| Local Streamlit app, manual upload | Automatic refresh, login, cloud deployment |

## 3. Privacy constraints
- Synthetic data only. Real company, product, batch or laboratory data is not used.
- Excel files are stored **outside the repository** and are excluded by `.gitignore`.
- The app has **no hardcoded data path**. The user uploads the file with `st.file_uploader`.
- The uploaded file is processed **in memory** and is never written to disk by the app.
- No network calls (apart from the local Streamlit server), no AI services, and `.env` is never read.

## 4. Product and test definition (in `config.py`)

| Parameter | Value |
|---|---|
| Product code | `DEMO-P01` |
| Test name | `Purity` |
| Unit | `%` |
| Lower Specification Limit (LSL) | **96.0 %** (synthetic, defined in Phase 03) |
| Upper Specification Limit (USL) | **100.0 %** (synthetic, defined in Phase 03) |
| Minimum baseline observations | 30 |
| Minimum monitoring observations | 1 |

The unit (`%`) is a fixed constant in `config.py`. It is **not** a workbook column.

## 5. Data

### 5.1 Data generation (Phase 03, implemented)
- `scripts/generate_demo_data.py` creates **one** workbook and a Markdown manifest.
- `--output` is a **required** argument: the full path of the `.xlsx` file. It is the only place
  in the project where a data path is given. The agreed external location is
  `%USERPROFILE%\QC_DATA\DEMO-P01\Purity.xlsx`.
- The generator **refuses**:
  - paths inside the repository;
  - a non-`.xlsx` extension;
  - overwriting an existing workbook or manifest, unless `--overwrite` is given.
- It uses a fixed random seed (`20261205`), so the data is deterministic. The `.xlsx` bytes may
  differ between runs because of file timestamps, but the data and the manifest are identical.
- Content: target mean 98 %, process SD 0.3 %, results rounded to 2 decimals and kept within 0–100.
  - **30 baseline** results. Before writing, the generator verifies them with its own independent
    I-MR check: all results within spec, $\overline{MR} > 0$, and no I or MR signals.
    If the check fails, nothing is written.
  - **20 monitoring** results: normal observations, a high I signal inside spec, a low I signal
    inside spec, a below-LSL result (which is also OOT), and a deliberate MR-only signal
    (a jump between two points that are both inside the I limits).
    Designed values are placed relative to the frozen limits.
- After writing, the workbook is **re-read and recomputed**. The file is kept only if everything matches.
- With these parameters the frozen I-chart limits (≈ 97.12–98.91 %) lie inside the specification,
  so an "OOS only" result cannot occur in this dataset. The baseline and spec are **not** changed
  to force it. "OOS only" is covered by dedicated unit tests (D-016, T-DET-03).
- Gate failures (G1–G5) are tested with in-memory unit tests (Phase 05), not with a second workbook.

### 5.2 Data schema
File type `.xlsx`, sheet **`QC_RESULTS`**, one row per sample:

| Column | Type | Rule |
|---|---|---|
| `Sample_ID` | text | Unique, not blank, for example `DEMO-P01-S001` |
| `Date` | date | A real Excel date (not text). Unique: one observation per calendar date |
| `Product` | text | Exactly `DEMO-P01` (case-sensitive) |
| `Test` | text | Exactly `Purity` (case-sensitive) |
| `Result` | number | Purity in %. A finite number (not text), within 0–100 inclusive |
| `Phase` | text | Exactly `baseline` or `monitoring` (lowercase, D-020) |

Exactly these six columns, with these names (case-sensitive), and no extra columns.
Rows must **already** be in strictly increasing `Date` order in the file. The app never sorts them.

### 5.2a Expected-results manifest
- The manifest is written next to the workbook as `<name>_manifest.md` (outside the repository).
- It records the seed, spec limits, frozen limits, gate checks, and the expected OOT, OOS and
  MR-signal results for each monitoring row.
- Expected results are **never** stored in the workbook's input columns.

### 5.3 Loading and validation rules (`data_loader.py`, `validation.py`)
**Loading** (`load_workbook`) reads bytes or a file-like object **in memory only**. A file path is
refused (`TypeError`), and nothing is written to disk. Cell values are read as they are
(`dtype=object`): text such as `n/a` stays text, and only truly empty cells are empty.
The upload is rejected (`DataLoadError`) if it is empty, is not an `.xlsx` workbook, is damaged,
or has no `QC_RESULTS` sheet.

**Validation** (`validate`) returns **all** failures, each with a rule code, a clear message that
says how to fix it, and the Excel row numbers (the header is row 1). If any rule fails, the file
is rejected. Nothing is sorted, filled in, corrected or removed.

| Code | Rule |
|---|---|
| CFG | The spec configuration is valid: LSL and USL are finite numbers within 0–100 and LSL < USL; minimum counts are whole numbers ≥ 1 |
| V01 | Exactly the six required columns (§5.2), case-sensitive. Missing columns stop further checks |
| V02 | At least one data row |
| V03 | No empty cells in the required columns; completely empty rows are reported, not dropped |
| V04 | `Sample_ID` is text and unique |
| V05 | `Date` is a real Excel date |
| V06 | Dates are unique (by calendar day) and in strictly increasing order as stored |
| V07 | `Result` is a finite number within 0–100 |
| V08 | Only `DEMO-P01` and `Purity` |
| V09 | `Phase` is only `baseline` or `monitoring` |
| V10 | At least 30 `baseline` rows and at least 1 `monitoring` row |
| V11 | All baseline rows come **before** all monitoring rows |

Validation checks the file structure only. Statistical acceptance is checked by the gate (§6).

## 6. Baseline acceptance gate (`spc.py`)

The baseline is accepted **only if all** of these conditions pass:

| # | Condition | Rule |
|---|---|---|
| G1 | Enough data | $n_{baseline} \ge 30$ |
| G2 | Within specification | $LSL \le x_i \le USL$ for every baseline $x_i$ |
| G3 | Positive variation | $\overline{MR} > 0$ |
| G4 | I chart in control | $LCL_I \le x_i \le UCL_I$ for every baseline $x_i$ |
| G5 | MR chart in control | $MR_i \le UCL_{MR}$ for every baseline $MR_i$ |

- If **any** condition fails, **monitoring is blocked**: no OOT or OOS flags are produced for
  monitoring observations. The app shows a clear explanation that names each failed
  condition and the Sample_IDs involved.
- Abnormal baseline observations are **never** removed or changed automatically. Correcting the
  baseline is a manual decision made outside the app.
- When G3 fails, or there are fewer than 2 baseline values, G4 and G5 are reported as
  "not evaluated", because the limits cannot be computed.
- The limits are released (frozen) **only** when all five conditions pass. Without them,
  monitoring cannot be analysed.
- Control limits are **never clamped** to the specification or to 0–100.

**Implementation (`spc.py`, Phase 05).** The formulas and the policy are separate:

| Level | Function | Role |
|---|---|---|
| Formulas | `moving_ranges`, `compute_imr_limits`, `monitoring_moving_ranges` | Arithmetic only. No minimum-30 rule and no spec. `compute_imr_limits` needs ≥ 2 values and returns a frozen `ImrLimits` |
| Policy | `evaluate_baseline_gate`, `evaluate_baseline` | G1–G5, each PASS / FAIL / NOT_EVALUATED with a message and the Sample_IDs. Returns `GateResult` (limits only if passed) |
| Helper | `split_phases` | Baseline and monitoring rows in file order, without sorting or modifying the input |

For G5, the Sample_ID listed is the **second** point of each jump (MR_i belongs to point i).
User-facing messages are plain ASCII (for example `>=`, `MR-bar`) so they print in the Windows console.
- A value exactly on a limit counts as **within** that limit.

## 7. Statistical method

### 7.1 I-MR formulas (baseline only)
For baseline results $x_1 \dots x_n$ ($n \ge 30$), in data order:

$$MR_i = |x_i - x_{i-1}|, \quad i = 2 \dots n$$
$$\bar{x} = \frac{1}{n}\sum_{i=1}^{n} x_i \qquad \overline{MR} = \frac{1}{n-1}\sum_{i=2}^{n} MR_i$$

| Chart | CL | UCL | LCL |
|---|---|---|---|
| I | $\bar{x}$ | $\bar{x} + 2.66\,\overline{MR}$ | $\bar{x} - 2.66\,\overline{MR}$ |
| MR | $\overline{MR}$ | $3.267\,\overline{MR}$ | $0$ |

Here $2.66 = 3/d_2$ and $3.267 = D_4$, with $d_2 = 1.128$ for moving ranges of 2.

### 7.2 Frozen limits
- The limits are calculated **only from baseline observations**, once, after the gate passes.
- Monitoring observations are **compared** to these frozen limits and never change them.
- The MR of the first monitoring point uses the last baseline point:
  $MR = |x_{first\ monitoring} - x_{last\ baseline}|$.

### 7.3 Numerical rules
- Calculations use full floating-point precision. Values are rounded only for display
  (`config.DISPLAY_DECIMALS = 3`).
- The constants are exactly 2.66 and 3.267 (not $3/1.128 = 2.6596…$).
- The results are deterministic: the same file always gives the same limits, gate result and flags.

## 8. OOT and OOS detection (`detection.py`, Phase 06, D-022)

This step runs **only if the baseline gate passed** (otherwise `MonitoringBlockedError`).
It applies to **monitoring rows only**, in file order, with the frozen limits.

| Flag | Rule (single-point rule) | Uses |
|---|---|---|
| `i_signal` | $x < LCL_I$ **or** $x > UCL_I$ | Frozen I-chart limits |
| `mr_signal` | $MR > UCL_{MR}$ (the first monitoring MR uses the last baseline result) | Frozen MR-chart limit |
| `oot` | `i_signal` **or** `mr_signal` | Control limits only |
| `oos` | $x < LSL$ **or** $x > USL$ | Specification limits only |

- `oot` and `oos` are **independent**; neither hides the other. The category is
  `NORMAL`, `OOT`, `OOS` or `OOT_AND_OOS`. The three underlying flags are always kept, so the
  reason for an OOT (I chart, MR chart or both) is visible.
- Strict inequalities: a value **exactly on** a limit is **not** an exceedance.
- **Numerical precision:** comparisons use full floating-point precision, with no tolerance
  (epsilon) and no rounding before comparing. An MR computed from two-decimal results can carry
  a tiny binary error (for example $98.69 - 97.34 = 1.3499999999999943$); it is compared as is.
  Rounding (3 decimals) is used only in the explanation text; a positive difference smaller
  than 0.0005 is shown as `<0.001`.
- Each row gets a deterministic, ASCII explanation that names the exceeded limit and the
  difference, for example `Result 99.460 is above UCL_I 98.912 by 0.548.` It states facts only
  and makes no quality decision.
- Output columns: `Sample_ID, Date, Result, MR, i_signal, mr_signal, oot, oos, category, explanation`.
  The input is not modified.
- Out of scope: Nelson/Western Electric run rules, rolling windows, AI, automatic quality decisions.
- With the demo limits (≈ 97.12–98.91 %) inside the specification, **OOS only cannot occur** in
  the demo workbook. It is covered by unit tests with control limits wider than the spec (D-016).
- Manifest mapping: the Phase 03 manifest's `Expected_OOT` column is the **I-chart signal**.
  Compare `Expected_OOT` ↔ `i_signal`, `Expected_MR_signal` ↔ `mr_signal`, `Expected_OOS` ↔ `oos`.

## 9. Application (local Streamlit)

### 9.1 Running
```cmd
.venv\Scripts\activate.bat
python -m streamlit run app.py
```
The app runs locally at `http://localhost:8501`.

### 9.2 Screens and behaviour
1. **Upload**: `st.file_uploader`, `.xlsx` only. Processing starts only after the user uploads a file.
   There is no automatic refresh and no file watching.
2. **Validation**: a success message, or the list of validation errors (§5.3). If validation fails, processing stops.
3. **Baseline gate**: a status for each condition G1–G5 (pass/fail) and the Sample_IDs involved.
   If the gate fails, a clear "Monitoring blocked" explanation is shown, and only the baseline
   charts are displayed.
4. **Summary**: product, test, n baseline / n monitoring, $\bar{x}$, $\overline{MR}$, I and MR limits, LSL/USL.
5. **I chart (Plotly)**: baseline and monitoring points drawn differently, CL/UCL/LCL and LSL/USL
   lines, with OOT and OOS points highlighted differently.
6. **MR chart (Plotly)**: MR values with $CL_{MR}$ and $UCL_{MR}$.
7. **Results table**: Sample_ID, Date, Result, MR, `i_signal`, `mr_signal`, `oot`, `oos`, category, explanation.

## 10. Architecture

```text
app.py  (Streamlit UI only)
  │ uploaded bytes
  ▼
data_loader.py ──► validation.py ──► spc.py (limits + gate) ──► detection.py
                                          │                          │
                                          └──────► charts.py ◄───────┘
config.py  ◄── constants used by all modules
```

| Module | Responsibility | Imports Streamlit? |
|---|---|---|
| `src/qc_oot_monitor/config.py` | Constants: product, test, unit, LSL/USL, minimum counts, column names, sheet name, I-MR constants. **No data path.** | No |
| `src/qc_oot_monitor/data_loader.py` | Read the uploaded `.xlsx` bytes from memory into a DataFrame (paths refused, nothing written to disk) | No |
| `src/qc_oot_monitor/validation.py` | Schema and content validation (§5.3). Returns a list of `ValidationIssue` (rule, message, rows) | No |
| `src/qc_oot_monitor/spc.py` | Moving ranges, frozen I-MR limits, baseline acceptance gate (§6–7) | No |
| `src/qc_oot_monitor/detection.py` | Monitoring flags `i_signal`, `mr_signal`, `oot`, `oos`, category and explanation (§8) | No |
| `src/qc_oot_monitor/charts.py` | Build the Plotly I and MR figures from computed results | No |
| `app.py` (project root) | Streamlit layout: upload, messages, tables, and display of the figures | Yes |
| `scripts/generate_demo_data.py` | Synthetic Excel and manifest generator with the required `--output` | No |

The way `app.py` imports the `src` package is decided in Phase 08.

## 11. Acceptance criteria (MVP)
| ID | Criterion |
|---|---|
| AC-01 | The generator writes the workbook and manifest only to the given external `--output` path. It refuses paths inside the repo, a non-`.xlsx` extension, and overwriting without `--overwrite` |
| AC-02 | Running the generator twice with the same arguments produces identical data |
| AC-03 | Every loading and validation rule in §5.3 rejects a matching invalid file with a specific, actionable message, and all failures are reported together |
| AC-04 | I-MR values match hand calculations within 1e-9 |
| AC-05 | Each gate condition G1–G5 can fail on its own. A failure blocks monitoring and is explained |
| AC-06 | Baseline rows are never removed or changed by the app |
| AC-07 | The limits come from the baseline only and do not change when monitoring rows are added |
| AC-08 | All eight combinations of `i_signal`, `mr_signal` and `oos`, and the four categories (NORMAL, OOT, OOS, OOT_AND_OOS), are detected correctly in unit tests, and values exactly on a limit are not flagged. The demo workbook shows NORMAL, OOT (I only, MR only, both) and OOT_AND_OOS, matching its manifest |
| AC-09 | The app works only through manual upload, has no hardcoded data path, and does not refresh automatically |
| AC-10 | `pytest`, `ruff check` and `ruff format --check` all pass |

Full test cases: [docs/TEST_PLAN.md](docs/TEST_PLAN.md).

## 12. Open points for the instructor
1. ~~Confirm the fictional spec limits~~. Resolved: the Phase 03 definition sets LSL 96 % and USL 100 % (D-017).
2. ~~Confirm that a monitoring MR above $UCL_{MR}$ is display-only~~. Resolved by the Phase 06
   definition: an MR above $UCL_{MR}$ is an OOT signal (`mr_signal`, D-022). Instructor to confirm.
