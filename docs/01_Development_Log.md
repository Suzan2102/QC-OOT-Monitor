---
title: Development Log
project: QC-OOT-Monitor
tags: [qc-oot-monitor, dev-log]
updated: 2026-12-05
---

# 01 – Development Log

יומן כרונולוגי של שלבי הפיתוח, לפי המספור של המנחה (PHASE 01, 02 וכן הלאה).
כל שלב כולל: **Purpose → Steps / Commands → Verification (actual results) → Decisions → Status**.

> [!important] כלל
> רושמים רק מה שבוצע ונבדק בפועל. אין להמציא תוצאות.
> שגיאות נרשמות ב-[[05_Errors_and_Solutions]], והחלטות ב-[[03_Decision_Log]].

חזרה ל-[[00_Project_Overview]].

---

## PHASE 01 – Project setup (Windows environment & structure)
- **Date:** 2026-12-05. שלב 01.A בוצע לפני כן, והתאריך שלו לא תועד.
- **Purpose:** סביבת Python מבודדת, מבנה תיקיות בסיסי, קבצי dependencies, `.gitignore` ותיעוד. **ללא לוגיקה של האפליקציה.**
- **Status:** ✅ Done (מחכה לסקירה של המנחה)

### 01.A – Virtual environment & installation
- **Commands (Windows CMD):**
  ```cmd
  python -m venv .venv
  .venv\Scripts\activate.bat
  python -m pip install -r requirements.in
  python -m pip install -r requirements-dev.in
  ```
- **Verification (actual):**
  - Python פעיל: `.venv\Scripts\python.exe` → `Python 3.12.15` (`VIRTUAL_ENV` מצביע על `.venv`)
  - `python -m pip check` → `No broken requirements found.`
  - חבילות מותקנות: `streamlit==1.68.0`, `pandas==3.1.2`, `numpy==2.5.5`, `openpyxl==3.1.5`, `plotly==7.2.0`, `pytest==9.2.0`, `ruff==0.17.6`
- **Decisions:** [[03_Decision_Log#D-001 – Virtual environment בשם .venv]]

### 01.B – Dependency files
- התחלה בשגיאה: הקובץ `requirements.in` לא היה קיים. ראו [[05_Errors_and_Solutions#E-001 – requirements.in not found]].
- נוצרו `requirements.in` (streamlit, pandas, numpy, openpyxl, plotly) ו-`requirements-dev.in` (pytest, ruff).
- ב-PHASE 01 בדקתי ששני הקבצים תואמים לדרישה. הם לא שונו.
- **Decisions:** [[03_Decision_Log#D-002 – הפרדת runtime ו-dev dependencies]]

### 01.C – README.md
- נוצר `README.md` עם מטרות, היקף MVP, I-MR, OOS/OOT, טכנולוגיות והתקנה ב-CMD.
- ב-PHASE 01 נוסף פרק **Project structure**.
- **Decisions:** [[03_Decision_Log#D-003 – הגדרת OOS ו-OOT ל-MVP]], [[03_Decision_Log#D-004 – נתוני Excel מחוץ לפרויקט]]

### 01.D – Obsidian documentation
- נוצרה `docs/` עם הקבצים `00`–`08`, ונוספה השורה `.obsidian/` ל-`.gitignore`.
- **Decisions:** [[03_Decision_Log#D-005 – Obsidian vault בתוך docs ו-.obsidian מוחרג מ-Git]]

### 01.E – Folder structure, tool config, .gitignore hardening
- **Files created:**
  - `src/qc_oot_monitor/__init__.py` – סימון חבילה ו-`__version__`. אין בו לוגיקה.
  - `tests/test_environment.py` – smoke tests לטעינת החבילות.
  - `scripts/README.md` – הסבר על התיקייה. סקריפט הנתונים יגיע בשלב מאוחר יותר.
  - `pyproject.toml` – הגדרות pytest ו-Ruff בלבד.
- **Files modified:**
  - `.gitignore` – נוספו `*.xlsm`, `*.xlsb`, `secrets/`, `*.pem`, `*.key`, `.coverage`, `htmlcov/`. לא הוסר אף כלל.
  - `README.md` – נוסף פרק Project structure.
- **Verification (actual):**

  | Command | Result |
  |---|---|
  | `python -m pytest -v` | `6 passed in 4.15s` |
  | `python -m ruff check .` | `All checks passed!` |
  | `python -m ruff format --check .` | `13 files already formatted` (2 `.py` ו-11 `.md`) |
  | `git check-ignore -v ...` | מוחרגים: `.env`, `.venv/`, `*.xlsx`, `*.xlsm`, `*.xlsb`, `secrets/`, `.obsidian/`, `.pytest_cache/`, `.ruff_cache/`, `__pycache__/` |
  | `git check-ignore` על `src`, `tests`, `scripts`, `pyproject.toml`, `docs/*.md` | לא מוחרגים (exit 1) ✅ |

- **Decisions:** [[03_Decision_Log#D-007 – pyproject.toml להגדרות כלים ו-smoke test]], [[03_Decision_Log#D-008 – מספור שלבים לפי המנחה]]

### Git state at end of PHASE 01
- Branch: `main`. **אין commits.** לא בוצע commit או push.
- הקבצים החדשים ב-`src/`, `tests/`, `scripts/`, `docs/` ו-`pyproject.toml` עדיין untracked.

---

## PHASE 02 – Documentation & specification
- **Date:** 2026-12-05
- **Purpose:** לכתוב את הכללים, התוכנית, המפרט ותוכנית הבדיקות **לפני** שכותבים לוגיקה. **לא נכתב קוד אפליקציה.**
- **Status:** ✅ Done (מחכה לסקירה של המנחה)

### Steps
1. **חיפוש:** הקבצים `CLAUDE.md`, `PLAN.md` ו-`SPEC.md` לא נמצאו בשום מקום בפרויקט (מחוץ ל-`.venv` ול-`.git`).
2. **טיוטה ראשונה** לפי הבקשה הראשונה ([[04_Prompts_Library#P-005 – יצירת CLAUDE.md, PLAN.md, SPEC.md (טיוטה ראשונה)]]).
3. באמצע העבודה הגיעה הגדרה מלאה של PHASE 02 ([[04_Prompts_Library#P-006 – PHASE 02 (הגדרה מלאה) + הבהרות]]). העבודה נעצרה, הוצגה תוכנית מעודכנת, והתוכנית אושרה עם הבהרות.
4. **הגרסה הסופית:**
   - `CLAUDE.md` – כללים קבועים, הגבלות MVP, פרטיות, כללי פיתוח ובדיקות, Obsidian, Git.
   - `PLAN.md` – 9 שלבים, עם משימות, פקודות, acceptance ו-Git checkpoint לכל שלב.
   - `SPEC.md` – פרטיות, schema, validation, baseline gate G1–G5, נוסחאות I-MR, frozen limits, OOT ו-OOS בלתי תלויים, העלאה ידנית, ארכיטקטורה של 7 מודולים, AC-01–AC-10.
   - `docs/TEST_PLAN.md` – מקרי בדיקה לכל שלב וטבלת traceability.
   - `docs/08_V2_Backlog.md` – עודכן ומוגדר כ-backlog היחיד. **לא** נוצר `V2_BACKLOG.md`.
   - עודכנו גם: `README.md` (תיאור OOT ו-OOS והוספת ה-gate), `docs/00`, `02`, `03`, `04`, `06`, `07`.

### Verification (actual)

| Check | Command | Result |
|---|---|---|
| 5 הקבצים קיימים | `Test-Path` | CLAUDE.md, PLAN.md, SPEC.md, docs/TEST_PLAN.md, docs/08_V2_Backlog.md → True |
| אין backlog כפול | `Test-Path docs\V2_BACKLOG.md` | False ✅ |
| אין לוגיקת אפליקציה | רשימת קובצי `.py` | רק `src/qc_oot_monitor/__init__.py` ו-`tests/test_environment.py`. `app.py` לא קיים |
| אין Excel ב-repo | חיפוש `*.xlsx/xlsm/xlsb/xls` | 0 קבצים |
| Tests | `python -m pytest -q` | `6 passed in 2.08s` |
| Lint | `python -m ruff check .` | `All checks passed!` |
| Format | `python -m ruff format --check .` | `17 files already formatted` |
| `.env` | `git check-ignore -v .env` / `git ls-files --cached .env` | מוחרג (`.gitignore:6`), לא נמצא ב-index |

### Decisions
[[03_Decision_Log#D-009 – OOT ו-OOS בלתי תלויים]] · [[03_Decision_Log#D-010 – גבולות בקרה קפואים מה-baseline]] · [[03_Decision_Log#D-011 – Baseline acceptance gate]] · [[03_Decision_Log#D-012 – העלאה ידנית ואין נתיב runtime קשיח]] · [[03_Decision_Log#D-013 – ארכיטקטורת מודולים]] · [[03_Decision_Log#D-014 – 08_V2_Backlog הוא מקור ה-backlog היחיד]] · [[03_Decision_Log#D-015 – גבולות Spec בדיוניים]]

### Unresolved issues
- המנחה צריך לאשר את גבולות ה-Spec הבדיוניים (98.0–102.0 %).
- המנחה צריך לאשר שחריגת MR בתקופת ה-monitoring היא להצגה בלבד.
- איך `app.py` מייבא את `src` ייקבע ב-PHASE 08.

### 02.V – אימות סופי ותיקונים
- **אימות read-only ראשון** מצא 2 כשלים ו-2 הערות:
  - **A:** "OOS only" לא יכול להתקבל בתרחיש `valid`.
  - **B:** ב-README נשארו פרטים מהגרסה המוקדמת.
  - **C:** חוסר עקביות קטן ב-`00` וב-D-004.
  - **D:** קובץ לא צפוי בתיקייה הראשית.
- **החלטות המפתחת:**
  - A: פרמטרי ה-generator נשארים, ו-"OOS only" נבדק ב-unit tests ([[03_Decision_Log#D-016 – כיסוי OOS only באמצעות unit tests]]).
  - B ו-C: תיקוני תיעוד בלבד.
  - D: לזהות את הסיבה, לתקן ולאמת.
- **תיקונים שבוצעו:**
  - `README.md`: הגדרת OOT, טבלת MVP (baseline, monitoring, gate, upload, exclusions), נתונים (`--output-dir`, אין נתיב runtime, 7 עמודות), מבנה עם CLAUDE, PLAN ו-SPEC, Python 3.12, והפניה ל-`08_V2_Backlog` במקום רשימה כפולה.
  - `SPEC.md` §5.1 ו-AC-08; `PLAN.md` (סיכום היקף, שלבים 03 ו-06); `CLAUDE.md` (≥ 1 monitoring).
  - `docs/00` (טבלת MVP); `docs/03` (D-000 ו-D-004 עודכנו, D-016 חדש); `docs/05` (E-002); `docs/07`; `docs/TEST_PLAN.md` (T-GEN-06, T-DET-03, M-03, T-E2E-01).
  - **הקובץ המשובש:** פלט `git diff` שנשמר דרך הפקודה `s` של `less`. הקובץ גובה מחוץ לפרויקט, ה-SHA-256 תאם, ורק אז הוא הוסר ([[05_Errors_and_Solutions#E-002 – Stray file "tatus --shortdir CLAUDE.md PLAN.md SPEC.md" in project root]]).
- **אימות חוזר (actual):** ראו [[06_Test_Results#PHASE 02 – final re-verification]].

### Git state at end of PHASE 02
- Branch: `main`, ועדיין אין commits. לא בוצע commit או push.
- `CLAUDE.md`, `PLAN.md`, `SPEC.md` ו-`docs/TEST_PLAN.md` הם untracked. 10 קבצים מסומנים `AM`, כלומר שונו אחרי ה-staging.
- הקובץ המשובש הוסר ולא מופיע ב-`git status`.

---

## PHASE 03 – Synthetic data generator
- **Date:** 2026-12-05
- **Purpose:** ליצור workbook סינתטי שאפשר לשחזר, ומחוץ ל-repo. ליד ה-workbook נכתב manifest עם התוצאות הצפויות. **לא נכתב UI ולא נכתבה לוגיקת אפליקציה** (`src/` לא השתנה).
- **Status:** ✅ Done (מחכה לסקירה של המנחה)
- **Git:** העבודה נעשתה על `main`, כי עדיין אין commit שאפשר לפצל ממנו branch. לא בוצע commit או push.

### Files
| File | Change |
|---|---|
| `scripts/generate_demo_data.py` | **חדש**: generator, oracle עצמאי, manifest, הגנות |
| `tests/test_generate_demo_data.py` | **חדש**: 29 בדיקות (כולל parametrize) |
| `pyproject.toml` | הנתיב `scripts` נוסף ל-`pythonpath` של pytest |
| `scripts/README.md` | נכתב מחדש: שימוש, אפשרויות, כללי בטיחות |
| `SPEC.md` | §4 (Spec 96–100), §5.1–5.3 (סקריפט, schema, manifest, validation), §9.2, §10, AC-01, AC-08, §12 |
| `PLAN.md` | שלב 03 סומן כבוצע, עם פקודות CMD. Spec נוסף לסיכום ההיקף |
| `README.md` | פרק Data ופקודות CMD ליצירת הקובץ |
| `docs/00`, `01`, `02`, `03`, `04`, `05`, `06`, `07`, `TEST_PLAN` | עודכנו |

### Commands (Windows CMD, actual)
```cmd
cd /d "%USERPROFILE%\QC-OOT-Monitor"
.venv\Scripts\activate.bat
python scripts\generate_demo_data.py --output "%USERPROFILE%\QC_DATA\DEMO-P01\Purity.xlsx"
dir "%USERPROFILE%\QC_DATA\DEMO-P01"
```

### Verification (actual)
- **הרצת ה-generator:** exit 0. הפלט:
  - `Rows: 30 baseline + 20 monitoring`
  - `Limits: LCL_I=97.1199 CL=98.0160 UCL_I=98.9121 UCL_MR=1.1006`
  - `Baseline: accepted (G1-G5 PASS); workbook re-read and verified`
- **`dir`:** `Purity.xlsx` (6,595 bytes) ו-`Purity_manifest.md` (4,187 bytes) קיימים.
- **הרצה שנייה בלי `--overwrite`:** `ERROR: file already exists ...` ו-exit **1** (נבדק בקובץ `.cmd`, ראו [[05_Errors_and_Solutions#E-003 – CMD מציג ERRORLEVEL ישן באותה שורה]]).
- **קריאה עצמאית עם pandas:**
  - גיליונות: `['QC_RESULTS']`.
  - עמודות: `Sample_ID, Date, Product, Test, Result, Phase`.
  - 50 שורות (30 baseline ו-20 monitoring). Result בין 95.20 ל-99.46.
- **`git status`:** אין קובצי `.xlsx` ואין manifest ב-repo.
- **Tests:** `35 passed`. **Ruff:** check ו-format נקיים. ראו [[06_Test_Results]].

### Monitoring scenarios (מתוך ה-manifest)
| # | Result | Scenario | OOT | OOS | MR signal |
|---|---|---|---|---|---|
| 4 | 99.46 | high I signal inside spec | yes | no | yes |
| 5 | 97.73 | MR carry-over | no | no | yes |
| 8 | 96.56 | low I signal inside spec | yes | no | no |
| 9 | 97.96 | MR carry-over | no | no | yes |
| 12 | 95.20 | below LSL | yes | yes | yes |
| 13 | 97.37 | MR carry-over | no | no | yes |
| 15 | 97.34 | MR-only pair: first point | no | no | no |
| 16 | 98.69 | **deliberate MR-only signal** | no | no | yes |
| 17 | 97.57 | MR carry-over | no | no | yes |
| 10 שורות אחרות | – | normal | no | no | no |

### Decisions
[[03_Decision_Log#D-017 – הגדרת נתוני ה-demo (PHASE 03)]] · [[03_Decision_Log#D-018 – Manifest של תוצאות צפויות, מחוץ ל-repo]] · [[03_Decision_Log#D-019 – Oracle עצמאי בתוך ה-generator]] · עדכון של [[03_Decision_Log#D-016 – כיסוי OOS only באמצעות unit tests]]

### Unresolved issues
- **שורה 17:** ה-MR שלה (1.12) קרוב ל-UCL_MR (1.1006). התוצאה דטרמיניסטית ומתועדת, אבל יש בה מרווח קטן. אם המנחה יעדיף מרווח גדול יותר, אפשר לשנות את המיקום המתוכנן.
- **Bytes:** קובץ ה-`.xlsx` לא זהה ביט-אחר-ביט בין הרצות, כי openpyxl כותב חותמות זמן. **הנתונים** וה-manifest זהים.
- **אישור המנחה:** עדיין לא התקבלה החלטה אם חריגת MR בתקופת ה-monitoring היא להצגה בלבד.

## PHASE 04 – Configuration, loading & validation
- **Date:** 2026-12-06
- **Purpose:** לקרוא את קובץ ה-Excel שהמשתמש מעלה, **בזיכרון בלבד**, ולבדוק שהמבנה והתוכן תקינים לפני כל חישוב. אין SPC ואין UI בשלב הזה.
- **Status:** ✅ Done (מחכה לסקירה של המנחה)
- **Git:** branch חדש `phase/04-loading-validation` נוצר מ-`dev`. לא בוצע commit או push.

### Files
| File | Change |
|---|---|
| `src/qc_oot_monitor/config.py` | **חדש**: קבועים (מוצר, בדיקה, יחידה, LSL/USL, מינימום, schema, קבועי I-MR) ו-`check_spec_config()`. אין נתיב |
| `src/qc_oot_monitor/data_loader.py` | **חדש**: `load_workbook()` מ-bytes או file-like object. נתיב נדחה. `DataLoadError` עם הוראות |
| `src/qc_oot_monitor/validation.py` | **חדש**: `validate()` מחזיר רשימת `ValidationIssue` (rule, message, rows) |
| `tests/xlsx_factory.py` | **חדש**: בניית workbooks קטנים בזיכרון לבדיקות |
| `tests/test_config.py` · `test_data_loader.py` · `test_validation.py` | **חדש**: 18 + 20 + 46 בדיקות |
| `SPEC.md` | §5.2 (כללי עמודות ותאריכים), §5.3 (טבלת כללים CFG, V01–V11), §10, AC-03 |
| `PLAN.md` | שלב 04 סומן כבוצע |
| `docs/00`, `01`, `02`, `03`, `04`, `05`, `06`, `TEST_PLAN` | עודכנו |

### Commands (Windows CMD)
```cmd
git switch -c phase/04-loading-validation
python -m pytest -v
python -m ruff check .
python -m ruff format --check .
git status
```

### Verification (actual)
- **Tests:** `119 passed` (6 environment + 29 generator + 18 config + 20 loader + 46 validation).
- **Ruff:** בהרצה הראשונה 2× B905 ו-2× I001, ואחרי תיקון E501 אחד. בסוף `All checks passed!` ו-`26 files already formatted`.
- **באג שנמצא ע"י בדיקה:** pandas הפך את הטקסט `"n/a"` לערך חסר בשקט. תוקן ([[05_Errors_and_Solutions#E-005 – pandas הופך טקסט כמו "n/a" לערך חסר]]).
- **בדיקה על הקובץ החיצוני** (`Purity.xlsx`, נקרא לזיכרון בלבד): 50 שורות (30/20). התקבלה שגיאה אחת: `V08 'Product' must be exactly 'DEMO-P01', found '<redacted product name>' at rows 2…51`.
  - השוואה ל-generator: `Sample_ID`, `Date`, `Test`, `Result`, `Phase` זהים; רק `Product` שונה.
  - הקובץ נשמר ב-09:58 (ה-generator רץ ב-09:44) והגודל עלה מ-6,595 ל-10,280 bytes, כלומר הוא נערך ידנית ב-Excel אחרי שנוצר.
  - הוולידציה עשתה בדיוק מה שצריך: דחתה את הקובץ עם הודעה ברורה. הקובץ **לא שונה** על-ידי.

### Decisions
[[03_Decision_Log#D-020 – כללי טעינה ו-validation (PHASE 04)]]

### Unresolved issues
- ~~**הקובץ החיצוני נערך:** `Product` = `<redacted product name>`.~~ ✅ נפתר 2026-12-06: לבקשת המשתמשת הקובץ נוצר מחדש עם `--overwrite`. exit 0, אותם גבולות (`LCL_I=97.1199 CL=98.0160 UCL_I=98.9121 UCL_MR=1.1006`), `Purity.xlsx` 6,595 bytes, `Purity_manifest.md` 4,187 bytes. `validate()` → **0 issues**, `Product` = `DEMO-P01` בלבד.
- **תאריכים כטקסט נדחים:** רק תא שמעוצב כ-Date ב-Excel מתקבל. זה מכוון (אין המרה שקטה), אבל כדאי שהמנחה יאשר.
- **אישור המנחה:** חריגת MR ב-monitoring (משלב 03) עדיין פתוחה.

## PHASE 05 – SPC calculations & baseline gate
- **Date:** 2026-12-06
- **Purpose:** לחשב את גבולות ה-I-MR מה-baseline בלבד, ולהפעיל את ה-gate G1–G5 שמחליט אם מותר לנתח את ה-monitoring. אין detection ואין UI בשלב הזה.
- **Status:** ✅ Done (מחכה לסקירה של המנחה)
- **Git:** branch חדש `phase/05-spc-gate` נוצר מ-`dev`. לא בוצע commit, push או merge.

### Files
| File | Change |
|---|---|
| `src/qc_oot_monitor/spc.py` | **חדש**: `moving_ranges`, `compute_imr_limits`, `monitoring_moving_ranges` (נוסחאות); `evaluate_baseline_gate`, `evaluate_baseline` (מדיניות); `split_phases`; `ImrLimits`, `GateCondition`, `GateResult`, `Status` |
| `src/qc_oot_monitor/config.py` | `DISPLAY_DECIMALS = 3`; הודעה ב-ASCII |
| `src/qc_oot_monitor/data_loader.py`, `validation.py` | הודעות למשתמש ב-ASCII בלבד ([[05_Errors_and_Solutions#E-006 – הודעות עם תווים מיוחדים קורסות בקונסול של Windows]]) |
| `tests/test_statistics.py` | **חדש**: 38 בדיקות |
| `tests/test_config.py`, `test_validation.py` | התאמה ל-ASCII ובדיקת ASCII אחת חדשה |
| `SPEC.md` | §6 (מימוש, נוסחה מול מדיניות, אין "תיקון"), §7.3 |
| `PLAN.md`, `docs/TEST_PLAN.md` | שלב 05 ✅; T-SPC-01…10, T-GATE-01…11; traceability AC-04…AC-07 |
| `docs/00`–`07` | עודכנו |

### Commands (Windows CMD)
```cmd
git switch -c phase/05-spc-gate
python -m pytest tests\test_statistics.py -v
python -m pytest -v
python -m ruff check .
python -m ruff format --check .
```

### Verification (actual)
- **`tests/test_statistics.py`:** `37 passed` כבר בהרצה הראשונה. אחרי שנוספה בדיקת ASCII: 38.
- **כל הבדיקות:** `158 passed` (6 env + 29 generator + 18 config + 20 loader + 47 validation + 38 statistics).
- **Ruff:** `All checks passed!`, `28 files already formatted`.
- **הקובץ החיצוני** (נקרא לזיכרון בלבד): validation 0 שגיאות → G1–G5 כולם PASS. `n=30 mean=98.0160 MRbar=0.3369 LCL_I=97.1199 UCL_I=98.9121 UCL_MR=1.1006`, זהה ל-manifest. אותות MR ב-monitoring בשורות 4, 5, 9, 12, 13, 16, 17 (MR16 = 1.35), זהה ל-manifest.
- **שגיאה שנמצאה:** ההדפסה של הודעות ה-gate בקונסול קרסה (`UnicodeEncodeError`, cp1255), ראו E-006.

### Decisions
[[03_Decision_Log#D-021 – מימוש SPC וה-gate (PHASE 05)]]

### Unresolved issues
- **G5 ו-MR carry-over ב-baseline:** קפיצה בודדת יוצרת לפעמים שני MR גבוהים. ה-gate מסמן כל MR שמעל הגבול, ולא "מבין" שמדובר באותה קפיצה. זה תואם ל-SPEC.
- **אישור המנחה:** חריגת MR ב-monitoring היא להצגה בלבד (נשאר פתוח משלב 03).
- **הודעות ה-gate מציגות ערכים בדיוק מלא** (למשל `MR-bar = 0.33689655172413635`). העיגול לתצוגה ייעשה ב-UI (שלב 08).

## PHASE 06 – Independent OOT and OOS detection
- **Date:** 2026-12-06
- **Purpose:** לסמן כל שורת monitoring בדגלים עצמאיים (`i_signal`, `mr_signal`, `oot`, `oos`), בקטגוריה ובהסבר. אין גרפים ואין UI בשלב הזה.
- **Status:** ✅ Done (מחכה לסקירה של המנחה)
- **Git:** branch חדש `phase/06-detection` נוצר מ-`phase/05-spc-gate` (שבו ה-commit `c25e372` של המשתמשת). לא בוצע commit, push או merge. השינוי הפתוח ב-`.gitignore` (שורה `git status`) **לא נגעתי בו**.

### Files
| File | Change |
|---|---|
| `src/qc_oot_monitor/detection.py` | **חדש**: `Category`, `PointFlags`, `MonitoringBlockedError`, `classify_point`, `category_for`, `detect_monitoring` |
| `tests/test_detection.py` | **חדש**: 29 בדיקות |
| `SPEC.md` | §8 נכתב מחדש (D-022, דיוק מספרי, מיפוי ל-manifest), §9.2, §10, AC-08, §12.2 נסגר |
| `README.md` | הגדרת OOT כוללת חריגת MR |
| `PLAN.md`, `docs/TEST_PLAN.md` | שלב 06 ✅; T-DET-01…14; traceability AC-05, AC-08 |
| `docs/00`–`04`, `06`, `07` | עודכנו |

### Commands (Windows CMD)
```cmd
git switch -c phase/06-detection
python -m pytest tests\test_detection.py -v
python -m pytest -v
python -m ruff check .
python -m ruff format --check .
```

### Verification (actual)
- **הרצה ראשונה:** 27 עברו, 2 נכשלו. (1) ציפייה שגויה שלי בבדיקה; (2) pandas שומר את ה-category כטקסט. התיקון: ה-category נשמר במפורש כטקסט (`.value`), וההשוואות ב-`==`.
- **Ruff:** E501 אחד, תוקן.
- **סופי:** `187 passed`, `All checks passed!`, `30 files already formatted`.
- **הקובץ החיצוני:** 12 NORMAL, 7 OOT, 1 OOT_AND_OOS. הדגלים זהים ל-manifest. ראו [[06_Test_Results]].

### Decisions
[[03_Decision_Log#D-022 – חריגת MR היא OOT; מימוש detection (PHASE 06)]]

### Unresolved issues
- **אישור המנחה:** ההגדרה `oot = i_signal OR mr_signal`. היא הופכת 4 שורות "חזרה לרמה" (5, 9, 13, 17) ל-OOT, כי קפיצה אחת יוצרת שתי חריגות MR.
- **שורה 17:** MR 1.12 מול UCL_MR 1.1006, מרווח קטן (ידוע משלב 03). עכשיו זה משנה את הקטגוריה ל-OOT.
- **`.gitignore`:** יש בו שורה `git status` שלא נשמרה ב-commit. כדאי למחוק אותה ידנית.

## PHASE 07 – Charts & Streamlit app
- **Date:** 2026-12-06
- **Purpose:** להציג את התוצאות: אפליקציית Streamlit מקומית עם העלאה ידנית, שני גרפי I-MR ב-Plotly, ספירות וטבלאות. בלי חישובים חדשים.
- **Status:** ✅ Done (מחכה לסקירה של המנחה)
- **Git:** branch חדש `phase/07-charts-app` נוצר מ-`phase/06-detection` (commit `b857c01` של המשתמשת). לא בוצע commit, push או merge.

### Files
| File | Change |
|---|---|
| `app.py` | **חדש**: ממשק Streamlit בלבד |
| `.streamlit/config.toml` | **חדש**: `localhost`, `gatherUsageStats=false`, `fileWatcherType="none"`, `runOnSave=false`, `maxUploadSize=10`, `showErrorDetails="none"` |
| `src/qc_oot_monitor/charts.py` | **חדש**: `build_i_chart`, `build_mr_chart` |
| `src/qc_oot_monitor/analysis.py` | **חדש**: `run_analysis`, `AnalysisResult`, `Stage` |
| `src/qc_oot_monitor/spc.py` | הודעות ה-gate מציגות ערכים מעוגלים ל-3 ספרות (תצוגה בלבד) |
| `tests/test_charts.py` (10), `test_analysis.py` (7), `test_app.py` (6) | **חדש** |
| `tests/test_statistics.py` | בדיקה אחת חדשה (עיגול בהודעות) |
| `README.md`, `SPEC.md` (§9, §10), `PLAN.md` (07 אוחד, 08 שמור), `docs/TEST_PLAN.md` (§7–8) | עודכנו |

### Commands (Windows CMD)
```cmd
git switch -c phase/07-charts-app
python -m pytest -v
python -m ruff check .
python -m ruff format --check .
python -m streamlit run app.py
```

### Verification (actual)
- **Tests:** `211 passed`. **Ruff:** `All checks passed!`, `36 files already formatted`.
- **שרת:** `/_stcore/health` → `ok`; `netstat`: `TCP 127.0.0.1:8501 LISTENING` (רק המחשב המקומי).
- **בדיקה בדפדפן** (עותקים זמניים ב-scratchpad, נמחקו בסוף):
  - מסך פתיחה: באנר, DEMO-P01 / Purity (%), כפתור לא פעיל.
  - קובץ תקין: לא נותח עד הלחיצה. אחרי Run analysis: gate עבר, גבולות 98.016 / 97.120 / 98.912 / 0.337 / 1.101, ספירות 12 / 7 / 0 / 1 / 20, שני גרפים וטבלאות.
  - קובץ לא תקין: 3 שגיאות (V07, V08, V09) עם שורות, בלי גרפים.
  - קובץ שנכשל ב-gate: "Monitoring blocked" (G2, G4, G5), `DEMO-P01-S010`, baseline בלבד.
  - הסרת/החלפת קובץ: התוצאות הקודמות נמחקו מיד.
- **שני שיפורים שנמצאו בבדיקה בדפדפן ותוקנו:** (1) ההסבר ב-tooltip היה שורה ארוכה אחת שיצאה מהמסך → משפט בכל שורה; (2) הודעות ה-gate הציגו מספרים בדיוק מלא (`96.6299287356322`) → 3 ספרות.

### Decisions
[[03_Decision_Log#D-023 – אפליקציה, גרפים והגדרות מקומיות (PHASE 07)]]

### Unresolved issues
- **צבע ב-MR chart:** הנקודות נצבעות לפי הקטגוריה של השורה. לכן נקודה שהיא OOT בגלל I בלבד (שורה 8, MR 0.96) מופיעה בכתום בגרף ה-MR, למרות שה-MR שלה מתחת לגבול. ה-tooltip מסביר את הסיבה.
- **העלאה מ-`QC_DATA` בבדיקה האוטומטית:** כלי הדפדפן לא מורשה לקרוא מהתיקייה הזו, ולכן הבדיקה נעשתה עם עותק זהה שה-generator יצר. כדאי שתבדקי פעם אחת ידנית עם הקובץ המקורי.
- **תוויות "OOT" על הגרף** יכולות לחפוף כשנקודות קרובות.
- **אישור המנחה:** `oot = i_signal OR mr_signal` (D-022), ואיחוד שלבים 07–08.

## PHASE 08 – Premium UI/UX dashboard
- **Date:** 2026-12-06
- **Purpose:** להפוך את האפליקציה לדשבורד מעבדה מקצועי ואינטראקטיבי, **בלי לשנות אף תוצאה סטטיסטית**.
- **Status:** ✅ Done (מחכה לאישור סופי של המשתמשת ושל המנחה)
- **Git:** branch חדש `phase/08-premium-ui` נוצר מ-`phase/07-charts-app` (commit `60fdf06` של המשתמשת). לא בוצע commit, push או merge.

### נתוני הרגרסיה
- המשתמשת שלחה ערכי ייחוס (14/5/0/1, CL 98.004…) שלא התאימו ל-`Purity.xlsx` (12/7/0/1, CL 98.016…).
- בדיקה read-only מצאה קובץ חדש בתיקייה: `QC_OOT_Demo_Purity.xlsx` (נוצר 18:31, Sample_ID `SYN-001…SYN-050`). הקוד **הקיים** נתן עליו בדיוק את ערכי הייחוס.
- לפני כל שינוי נשמר snapshot של התוצאות (שני מערכי נתונים) ב-`tests/fixtures/*.json` (ערכים סינתטיים בלבד, בלי קובץ Excel).

### Files
| File | Change |
|---|---|
| `src/qc_oot_monitor/detection.py` | שדות מובנים: `i_limit_name`, `i_limit`, `i_excess`, `mr_limit`, `mr_excess`, `spec_limit_name`, `spec_limit`, `spec_excess` (תוספת בלבד; ההסבר משתמש באותם מספרים) |
| `src/qc_oot_monitor/charts.py` | עיצוב חדש: פס בקרה, צבעי קטגוריות חדשים, תוויות, hover כהה. ה-API לא השתנה |
| `src/qc_oot_monitor/ui/` | **חדש**: `theme.py`, `glossary.py`, `view_model.py`, `assets.py` (pure); `state.py`, `components.py`, `sections.py` (Streamlit); `styles.css`; `assets/*.svg` (לוגו ניטרלי, בקבוק, כרומטוגרמה, מולקולה) |
| `app.py` | נכתב מחדש: סרגל צד עם העלאה, Run analysis וניווט |
| `.streamlit/config.toml` | `[theme]` עם צבע טורקיז |
| `.gitignore` | `assets/brand/` |
| `tests/test_regression.py`, `tests/fixtures/*.json`, `tests/test_ui_view_model.py` | **חדש** |
| `tests/test_app.py` | נכתב מחדש: 22 בדיקות end-to-end |
| `tests/test_charts.py` | עודכן לצבעים ולתוויות החדשים |
| `PLAN.md`, `README.md`, `SPEC.md` (§8, §9.2, §10), `docs/TEST_PLAN.md` | עודכנו |

### Verification (actual)
- **pytest:** `284 passed`. **Ruff:** `All checks passed!`, `46 files already formatted`. **pip check:** `No broken requirements found.`
- **רגרסיה:** 9/9 עוברות. הגבולות, ה-gate, הספירות וכל 20 השורות (כולל טקסט ההסבר) זהים ל-snapshot.
- **בדיקות שנכשלו בדרך (מכוון):** 4 בדיקות גרפים שבדקו את הצבעים והתוויות הישנים, ו-2 בדיקות אפליקציה שבדקו את המבנה הישן. עודכנו.
- **שרת:** `127.0.0.1:8501` בלבד.
- **בדפדפן** (עותק זמני של `QC_OOT_Demo_Purity.xlsx`, נמחק בסוף): ראו [[06_Test_Results#PHASE 08 – UI checks (actual)]].
- **בעיות שנמצאו בדפדפן ותוקנו:** [[05_Errors_and_Solutions#E-007 – `st.html` מסיר תגיות `<style>`]], [[05_Errors_and_Solutions#E-008 – אייקונים מוצגים כטקסט ("play_arrow")]], כרטיס בתוך כרטיס (key של הכפתור התחיל ב-`kpi_`), שם קובץ לא קריא בסרגל, ונוסחה שהתהפכה בטקסט העברי.

### Decisions
[[03_Decision_Log#D-024 – Premium UI/UX dashboard (PHASE 08)]]

### Unresolved issues
- **הלוגו של הארגון:** לא נוסף. יש לוגו ניטרלי עד שתוסיפי קובץ מורשה ל-`assets\brand\`. צריך אישור לשימוש במותג ואישור המנחה.
- **שני קבצים ב-`QC_DATA`:** `Purity.xlsx` (12/7/0/1) ו-`QC_OOT_Demo_Purity.xlsx` (14/5/0/1). שניהם נבדקים ברגרסיה.
- **מבנה CSS:** חלק מהעיצוב תלוי במבנה הפנימי של Streamlit 1.68, ועדכון גרסה בעתיד עלול לשנות אותו.
- **אישור המנחה** ל-D-022 (MR = OOT) ול-D-024.

## PHASE 08B – Final professional UI/UX refinement
- **Date:** 2026-12-06
- **Purpose:** ליטוש סופי של הדשבורד מאושר שלב 08, **בלי לשנות אף תוצאה סטטיסטית**.
- **Status:** ✅ Done (מחכה לאישור סופי)
- **Git:** המשתמשת עשתה commit לשלב 08 (`b9f1e97`). branch חדש `phase/08b-ui-refinement`. לא בוצע commit, push או merge.

### Files
| File | Change |
|---|---|
| `src/qc_oot_monitor/detection.py` | תוספת: `previous_sample_id`, `previous_result` |
| `src/qc_oot_monitor/charts.py` | קו monitoring, הצללת תקופות, ערכים ליד הקווים, 6 סוגי אותות, זום (`y_range`, `uirevision`), MR לפי אות בפועל, tooltip קודם/נוכחי, דונאט, סרגל מיקום, השוואת MR, איור לימודי |
| `src/qc_oot_monitor/ui/view_model.py` | `signal_type`, `monitoring_status`, `distribution`, מסנני אותות, `zoom_range`, `mr_zoom_range`, `outside_view`, `breach_summary` |
| `src/qc_oot_monitor/ui/glossary.py` | 18 מונחים (QC, CL_MR, LCL_MR), דוגמאות לכל נושא, 5 עקרונות, 6 צעדי חקירה לימודיים |
| `src/qc_oot_monitor/ui/components.py`, `sections.py`, `state.py`, `theme.py`, `styles.css` | מחוון סטטוס, כרטיס התראה עם תגים וחצים, View Details מלא, מסננים, Back buttons, Reduce motion |
| `src/qc_oot_monitor/ui/assets/hplc.svg` | **חדש** |
| `app.py` | מתג Reduce motion |
| `tests/test_charts.py` (21), `test_ui_view_model.py` (75), `test_app.py` (36) | עודכנו/הורחבו |
| `PLAN.md`, `README.md`, `SPEC.md`, `docs/TEST_PLAN.md`, `docs/08_V2_Backlog.md` | עודכנו |

### Verification (actual)
- **רגרסיה לפני כל שינוי:** `9 passed`. גם הקובץ האמיתי ב-`QC_DATA` הושווה ל-snapshot: זהה.
- **אחרי:** הקובץ האמיתי שוב זהה **בדיוק מלא** (גבולות, gate, 20 שורות כולל הסבר). תצוגה: CL 98.004, LCL_I 97.696, UCL_I 98.311, MR-bar 0.116, UCL_MR 0.377, n = 30; 14/5/0/1.
- **pytest:** `336 passed`. **Ruff:** נקי, `46 files already formatted`. **pip check:** תקין.
- **בדיקות שנכשלו בדרך:** 4 בדיקות גרפים (מבנה ישן, מכוון); 3 בדיקות מילון/CSS (מכוון); 2 ממצאים אמיתיים מבדיקות חדשות: (1) המספר 97.696 הופיע בדוגמה בתוך docstring; (2) דוגמה "בעברית" בלי מילה עברית. שניהם תוקנו.
- **בדפדפן:** ראו [[06_Test_Results#PHASE 08B – UI checks (actual)]].

### Decisions
[[03_Decision_Log#D-025 – Final UI/UX refinement (PHASE 08B)]]

### Unresolved issues
- **לחיצה על פרוסה בדונאט לא אפשרית ב-Streamlit.** הוסר קוד שניסה לעשות זאת; כפתורי המקרא עושים את הסינון (נוסף ל-[[08_V2_Backlog]]).
- **תוויות בגרף I** ("I+MR", "MR only") יכולות לחפוף כשנקודות קרובות.
- **"Reduce motion"** מסתיר את האיורים המונפשים, כי אי אפשר לעצור אנימציה בתוך תמונת SVG מבחוץ.
- **לוגו הארגון:** עדיין placeholder ניטרלי עד שיסופק קובץ מורשה.
- **אישור המנחה:** D-022, D-024, D-025.

## PHASE 09 – Release review and final documentation
- **Date:** 2026-12-08
- **Purpose:** סקירה סופית, השלמת התיעוד, ובדיקת מוכנות לפרסום ציבורי.
- **Status:** 🟡 התיעוד הושלם; השחרור **חסום** (ראו למטה)
- **Git:** `main` = `dev` = `origin/main` = `origin/dev` = `bf83a03` (נדחף על-ידי המשתמשת). branch חדש `phase/09-release-review`. לא בוצע commit, push, merge או tag.

### Files
| File | Change |
|---|---|
| `README.md` | נכתב מחדש: התקנה מ-`requirements.txt`, `git clone`, מחולל, העלאה ידנית, נוסחאות, שער G1–G5, OOT/OOS, סיור בדשבורד, Limitations, תוצאות בדיקות, V2 |
| `docs/PROJECT_SUMMARY_HE.md` | **חדש**: סיכום בעברית למנחה |
| `docs/DEMO_SCRIPT.md` | **חדש**: תסריט הדגמה של 12–15 דקות עם שלושה תרחישים |
| `PLAN.md`, `SPEC.md`, `scripts/README.md`, `docs/00`, `01`, `03`, `04`, `06` | נתיבים אישיים → `%USERPROFILE%\...` (22 החלפות) |
| `PLAN.md`, `docs/TEST_PLAN.md`, `docs/00`, `01`, `03`, `04`, `06` | סטטוס שלב 09 ותוצאות |

### Verification (actual)
- **CMD אמיתי** (`cmd.exe`): `cd /d`, `activate.bat`, ייבוא החבילות, מחולל ל-`%TEMP%` (exit 0), סירוב לקובץ קיים (exit 1), סירוב לנתיב בתוך הפרויקט (exit 1), `pip check`. התיקייה הזמנית נמחקה.
- **תרחישי ההדגמה** נבדקו בזיכרון על קובץ הייחוס: עותק לא תקין → `V07` שורה 2, `V08` שורה 5; baseline עם 95.5 בשורה 11 → G2, G4, G5.
- **pytest:** `336 passed` · **Ruff:** `All checks passed!`, `48 files already formatted` · **pip check:** תקין.
- **אבטחה:** 0 ממצאים לדפוסי secrets בכל ההיסטוריה; אין קובצי Excel, ZIP או `.env` במעקב או בהיסטוריה; ההחרגות של `.env`, `.venv`, `assets/brand`, `.obsidian` וקובצי Excel תקינות.

### Stage A – neutral wording and local identity (2026-12-08)
- **גיבוי לפני שינוי:** `C:\QC_BACKUP\2026-12-08\QC-OOT-Monitor_pre-stageA.bundle` (מחוץ ל-OneDrive). `git bundle verify` תקין; שחזור לבדיקה: 8 commits, 12 refs, ה-tree של `main` זהה; תיקיית הבדיקה נמחקה. SHA-256 נשמר לצדו.
- **הפניות לחברה:** הוחלפו בגרסה הנוכחית ב-9 קבצים. בממשק: **"Educational QC laboratory prototype — synthetic data only."** העיצוב לא השתנה.
- **`git config --local user.email`:** כתובת ה-noreply המאומתת של GitHub.
- **בדיקות:** `336 passed`; רגרסיה `9 passed`; הקובץ האמיתי זהה ל-snapshot; Ruff נקי; `48 files already formatted`; `pip check` תקין.
- **סריקת פרטיות (62 קבצים, במעקב ולא במעקב):** שם מוצר 0 · קיצור החברה 0 · שם משתמש/נתיב אישי 0 · מייל אישי 0 · secrets 0.
- **ממצא:** בדיקה אנונימית של דף ה-repository ב-GitHub החזירה HTTP 200 ו-`"public":true`, כלומר ה-repository **עדיין ציבורי** בזמן הבדיקה.

### Stages B, C, E – backup, sanitization and private publication (2026-12-08)
- **B – גיבוי:** שני bundles מחוץ ל-OneDrive, עם רשימות refs ו-SHA-256, והרשאה לבעלים בלבד. שחזור לבדיקה: 9 commits, `fsck` נקי, 336 בדיקות עוברות.
- **C – ניקוי:** `main` ו-`dev` קודמו (fast-forward) ל-commit של Phase 09. ההיסטוריה שוכתבה **בעותק נפרד בלבד** עם `git filter-repo`: שם המוצר האמיתי, קיצור שם החברה, נתיבים אישיים והמייל האישי הוחלפו. 9 אבני הדרך נשמרו עם אותן הודעות ותאריכים; ה-tree הסופי זהה ל-Phase 09. בדיקת פרטיות: 17 PASS / 0 FAIL.
- **E – פרסום פרטי:** ה-repository הישן שונה שמו ונשאר פרטי. נוצר repository חדש, פרטי וריק. נדחפו **רק** `main` ו-`dev` (`cc2c4e5`), בלי force ובלי mirror. ה-repository המקומי המקורי חסום לדחיפה (push URL מנוטרל + `pre-push` hook).
- **אימות על clone חדש מ-GitHub:** `336 passed` (אותם 336 מזהי בדיקות), Ruff ו-`pip check` נקיים, בדיקת פרטיות 17 PASS / 0 FAIL, אפליקציה תקינה. ראו [[06_Test_Results]].

### Final release (2026-12-08)
- **README:** הוראות ההתקנה נכתבו מחדש ל-Python 3.12 במפורש (`py -3.12 -m venv .venv`, בדיקת גרסה לפני ואחרי, חלופה עם נתיב מלא ל-`python.exe`). הסיבה: בחלון CMD חדש `python` עלול להיות גרסה אחרת (במחשב הפיתוח: 3.14), ו-`py -3.12` לא מוצא Python שהותקן דרך `uv`. ראו [[05_Errors_and_Solutions#E-010 – `python -m venv` יצר סביבה בגרסה הלא נכונה]].
- **Fresh install לפי ה-README המתוקן:** clone חדש, PATH נקי, Python 3.12.15, `requirements.txt` (הגרסאות זהות בדיוק), `pip check` תקין, **336 passed**, Ruff נקי, המחולל כותב מחוץ לפרויקט, האפליקציה עולה על `127.0.0.1`, ערכי הייחוס זהים (10/10).
- **tag `v1.0.0`:** annotated, נוצר רק אחרי שכל הבדיקות עברו, על ה-commit שמכיל את התיעוד הזה. התוצאות בפועל: [[06_Test_Results#PHASE 09 – Final release verification]].

### Release blockers
1. ~~**שם מוצר אמיתי בהיסטוריית Git**~~ ✅ נפתר: ההיסטוריה נוקתה ופורסמה ל-repository חדש ופרטי (Stages B–E). (6 commits, כבר ב-`origin`). הוסר מהקבצים הנוכחיים. דרכי טיפול: [[03_Decision_Log#D-026 – שחרור: נתיבים כלליים וממצא פרטיות בהיסטוריה (PHASE 09)]].
2. ~~**Fresh install** לא בוצע~~ ✅ בוצע (Final release).
3. **אישורי המנחה** לשלבים ולהחלטות D-022, D-024, D-025.
4. **מייל אישי** במטא-דאטה של ה-commits (יהיה גלוי ב-repo ציבורי).

## UI refresh – Scientific premium (branch `ui/scientific-premium`, 2026-12-08)
- **מטרה:** שדרוג ויזואלי בלבד, בלי שינוי בפונקציונליות, בסטטיסטיקה או בניווט. ההחלטה: [[03_Decision_Log#D-028 – שדרוג ויזואלי מדעי (UI refresh)]].
- **Hero:** איור קווי מקורי `assets/hero_lab.svg` (מכשיר HPLC, מסך עם chromatogram, ארלנמייר, מבחנות, פיפטה, מבנה מולקולרי ורשת מדידה עדינה). האיור "נמס" לתוך הבאנר עם mask ומוסתר כש-Reduce motion פעיל.
- **אייקונים:** מודול טהור חדש `ui/icons.py`: 16 אייקונים קוויים בסגנון אחיד (24×24, קו 1.5px). הם מחליפים את ה-emoji בכותרות הסעיפים, בהודעת ה-prototype, ב-status banner, בלוח ההתראות, ב-empty state ובשבבי ה-hero. אייקוני Material של Streamlit הוצגו במשקל דק (300).
- **רקע מולקולרי:** `molecule_pattern.svg` (בהיר, לאזור הראשי) ו-`molecule_pattern_dark.svg` (לסרגל הצד), בשקיפות של 8% לכל היותר.
- **לוגו:** `logo_placeholder.svg` עוצב מחדש כסימן מדעי ניטרלי (משושה כפול + "QC"), בלי מיתוג אמיתי. שם הקובץ וטקסט ה-alt לא השתנו.
- **ליטוש:** כותרות סעיפים עם אריח לבן וקו תחתון מדורג, צללים רכים יותר, פס צבע דק יותר בכרטיסי KPI, ותיבת אייקון ב-status banner.
- **בעיה שנמצאה:** `st.html` מסיר אלמנטי `<svg>` inline, ולכן האייקונים לא הוצגו. הפתרון: כל אייקון מוצג כ-`<img>` עם SVG data URI. ראו [[05_Errors_and_Solutions#E-011 – `st.html` מסיר SVG inline]].
- **בדיקות:** **347 passed** (336 + 11 חדשות), Ruff נקי. ערכי הייחוס לא השתנו (14/5/0/1, CL 98.004, LCL_I 97.696, UCL_I 98.311, MR-bar 0.116, UCL_MR 0.377), ונבדקו בדפדפן. [[06_Test_Results#UI refresh – Scientific premium]].
- **Git:** commit על `ui/scientific-premium` בלבד. בלי merge, בלי push ובלי tag עד לאישור המשתמשת.
- **שחרור `v1.1.0`** (אחרי אישור המשתמשת):
  - כל 336 הבדיקות של `v1.0.0` עדיין קיימות ועוברות (השוואת test IDs: 0 חסרות). סה"כ **347 passed**.
  - אין שינוי מאז `v1.0.0` במודולי החישוב, במחולל, ב-fixtures וב-`app.py` (`git diff` ריק).
  - ביקורת פרטיות של ה-repository הנקי בלבד: **20/20 PASS**, כולל כל קובצי ה-SVG (מקומיים, בלי קישורים חיצוניים, scripts או תמונות מוטמעות).
  - merge ל-`dev` ול-`main` ו-push רגיל (בלי force). tag `v1.1.0` annotated. `v1.0.0` נשמר כמו שהוא.
  - התוצאות: [[06_Test_Results#Release v1.1.0]].

---

## תבנית לשלב חדש (Phase template)
```markdown
## PHASE NN – <name>
- **Date:** YYYY-MM-DD
- **Purpose:**
- **Commands:**
  ```cmd
  ```
- **Files created / modified:**
- **Verification (actual):**
- **Decisions:** [[03_Decision_Log#D-XXX – ...]]
- **Errors:** [[05_Errors_and_Solutions#E-XXX – ...]] (if any)
- **Unresolved issues:**
- **Status:** ✅ Done / 🟡 In progress / ❌ Blocked
```
