# CLAUDE.md – Permanent Project Instructions

Instructions for any AI coding assistant (and human developer) working on **QC-OOT-Monitor**.
Read this file, [PLAN.md](PLAN.md), [SPEC.md](SPEC.md) and [docs/TEST_PLAN.md](docs/TEST_PLAN.md)
before starting any work.

---

## 1. Project in one sentence

A local Streamlit app that monitors **synthetic** Purity (%) results of one fictional product
(`DEMO-P01`) with I-MR control charts. Control limits are frozen from an accepted baseline, and
OOT and OOS are flagged **independently** using deterministic Python calculations.

## 2. Instructor-approved MVP restrictions (do not change without instructor approval)

**In scope:**
- One fictional product: `DEMO-P01`
- One test: Purity (%)
- Synthetic Excel data only, stored **outside** the repository
- Manual Excel upload in the app (`st.file_uploader`)
- I-MR charts. Limits are calculated and frozen from **≥ 30 baseline observations**.
  At least **1 monitoring observation** is required.
- A baseline acceptance gate (SPEC §6). If the gate fails, monitoring is blocked.
- Single-point control-limit rule only
- Independent OOT and OOS detection, deterministic Python only
- Local execution only

**Out of scope (forbidden in the MVP):**
- Real company, product, batch or laboratory data
- Priority ERP or any ERP/LIMS integration
- RAG, runtime AI, LLM calls, or any external AI API
- Any external API or network call at runtime
- Multiple products or multiple tests
- Automatic refresh, scheduling or file watching
- Nelson/Western Electric run rules, databases, login, cloud deployment

All future ideas go to **`docs/08_V2_Backlog.md`**, the single source of truth for the backlog.

## 3. Privacy and security rules
- **Never** open, read, print, copy or document the contents of `.env` or any secrets file.
- Data is synthetic only. Never use, request or paste real company data.
- Excel files are **never** stored in the repository. `.gitignore` excludes `*.xlsx`, `*.xlsm`, `*.xlsb` and `*.xls`.
- The app has **no hardcoded data path**. The user uploads the file manually, and it is processed
  in memory only and is never saved to disk by the app.
- Only the synthetic data generator takes an output path, through a **required command-line argument**.
  It refuses paths inside the repository.
- The app makes no network calls besides the local Streamlit server.

## 4. Working method (every phase)
1. Read `CLAUDE.md`, `PLAN.md`, `SPEC.md` and `docs/TEST_PLAN.md`. Run `git branch --show-current` and `git status`.
2. Present a short plan **in simple Hebrew** and **wait for approval**.
3. Work on **one phase only**, as defined in `PLAN.md`.
4. After implementation, report: changed files, the exact test commands and their **actual** results,
   unresolved issues, and manual verification steps.
5. Update the Obsidian documentation (section 7).
6. **Stop** at the end of the phase.

Communication: explanations in Hebrew, keeping professional terms in English.
The user is a QC laboratory manager learning software development, so explain clearly and patiently.

## 5. Development rules
- Python 3.12, virtual environment in `.venv` (Windows CMD: `.venv\Scripts\activate.bat`).
- Package code is in `src/qc_oot_monitor/`, tests in `tests/`, and the generator in `scripts/`.
- Planned modules and their responsibilities are listed in SPEC §8. Keep those boundaries:
  calculation modules (`validation`, `spc`, `detection`) never import Streamlit.
- Runtime dependencies go in `requirements.in` and dev dependencies in `requirements-dev.in`.
  Do not add packages without approval.
- Calculations are **pure and deterministic**: the same input always gives the same output.
  The app uses no randomness. The generator uses a **fixed seed**.
- Never silently drop, edit or exclude baseline observations.
- Small, readable functions with type hints and short docstrings.
- Do not invent results, completed tasks or test outcomes.

## 6. Testing rules
- Follow `docs/TEST_PLAN.md`. Each calculation gets unit tests with hand-checkable expected values.
- A phase is done only when all of these pass:
  ```cmd
  python -m pytest -v
  python -m ruff check .
  python -m ruff format --check .
  ```
- Report the real output. A failing test is reported as failing.

## 7. Obsidian documentation requirements (`docs/`)
After every completed phase, update the relevant files:

| File | Update when |
|---|---|
| `00_Project_Overview.md` | Phase checklist changes |
| `01_Development_Log.md` | Every phase: purpose, commands, actual results, decisions |
| `02_Knowledge_Base.md` | New concepts or terms |
| `03_Decision_Log.md` | Any decision or scope clarification |
| `04_Prompts_Library.md` | Every phase prompt (summary) |
| `05_Errors_and_Solutions.md` | Every real error, using the template |
| `06_Test_Results.md` | Every test or lint run (actual results) |
| `07_Statistical_Methods.md` | Any change to formulas or rules |
| `08_V2_Backlog.md` | Any idea outside the MVP |
| `TEST_PLAN.md` | Test cases added or changed |

Write in Hebrew with English terms and `[[wiki links]]`. Record only real results.
`.obsidian/` is ignored by Git, and the Markdown notes are tracked.

## 8. Git workflow
- The assistant **never** commits, pushes or merges automatically. The user does it, or explicitly asks for it.
- Before any commit, run `git status` and confirm that no `.env`, Excel or cache files are staged.
- After the first commit on `main`, each phase gets its own branch: `phase/NN-short-name`.
  The user reviews the work and then merges it into `main`.
- Commit message style: `Phase NN: <short description>`.
- The Git checkpoints for each phase are in `PLAN.md`.
