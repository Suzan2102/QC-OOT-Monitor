---
title: Test Results
project: QC-OOT-Monitor
tags: [qc-oot-monitor, testing, pytest]
updated: 2026-12-05
---

# 06 – Test Results

תוצאות בדיקות אמיתיות בלבד: pytest, Ruff ובדיקות ידניות.
חזרה ל-[[00_Project_Overview]] · שיטות: [[07_Statistical_Methods]] · יומן: [[01_Development_Log]].

> [!info] מצב נוכחי
> הורצו smoke tests של הסביבה, בדיקות של ה-generator (PHASE 03) בדיקות של `config`, `data_loader` ו-`validation` (PHASE 04), בדיקות של `spc.py` (PHASE 05) ובדיקות של `detection.py` (PHASE 06), ובדיקות של הגרפים, ה-pipeline והאפליקציה (PHASE 07), ובדיקות רגרסיה ו-UI (PHASE 08).

## בדיקות סביבה (Environment checks)

| Date | Phase | Check | Command | Actual result |
|---|---|---|---|---|
| 2026-12-05 | 01 | Python in `.venv` | `.venv\Scripts\python.exe --version` | `Python 3.12.15` |
| 2026-12-05 | 01 | Dependency consistency | `python -m pip check` | `No broken requirements found.` |
| 2026-12-05 | 01 | Installed packages | `python -m pip list` | streamlit 1.68.0, pandas 3.1.2, numpy 2.5.5, openpyxl 3.1.5, plotly 7.2.0, pytest 9.2.0, ruff 0.17.6 |

## Unit tests (pytest)

| Date | Phase | Command | Passed | Failed | Notes |
|---|---|---|---|---|---|
| 2026-12-05 | 01 | `python -m pytest -v` | 6 | 0 | `tests/test_environment.py`: 5 חבילות runtime + `qc_oot_monitor`. זמן ריצה 4.15s |
| 2026-12-05 | 02 | `python -m pytest -q` | 6 | 0 | אין שינוי בקוד. 2.08s |
| 2026-12-05 | 02 (re-verification) | `python -m pytest -v` | 6 | 0 | 2.26s |
| 2026-12-05 | 03 | `python -m pytest -v` | 35 | 0 | 6 environment + 29 generator (`tests/test_generate_demo_data.py`), כולל OOS only ייעודי. 3.70s |
| 2026-12-06 | 04 (first run) | `python -m pytest -q` | 113 | 1 | ❌ T-VAL-13: `n/a` הפך לערך חסר ([[05_Errors_and_Solutions#E-005 – pandas הופך טקסט כמו "n/a" לערך חסר]]) |
| 2026-12-06 | 04 (after fix) | `python -m pytest -q` | 119 | 0 | 6 env + 29 generator + 18 config + 20 loader + 46 validation |
| 2026-12-06 | 05 | `python -m pytest tests/test_statistics.py -q` | 37 | 0 | עבר בהרצה הראשונה. 0.90s |
| 2026-12-06 | 05 (final) | `python -m pytest -q` | 158 | 0 | 6 env + 29 generator + 18 config + 20 loader + 47 validation + 38 statistics |
| 2026-12-06 | 06 (first run) | `python -m pytest tests/test_detection.py -q` | 27 | 2 | ❌ (1) ציפייה שגויה בבדיקה: 97.5 בתוך הגבולות (97.468) ולכן NORMAL; (2) pandas שמר את ה-category כטקסט, וההשוואה `is Category.OOT` נכשלה |
| 2026-12-06 | 06 (after fix) | `python -m pytest tests/test_detection.py -q` | 29 | 0 | 0.69s |
| 2026-12-06 | 06 (final) | `python -m pytest -q` | 187 | 0 | + 29 detection |
| 2026-12-06 | 07 | `python -m pytest tests/test_analysis.py tests/test_charts.py tests/test_app.py -q` | 23 | 0 | עבר בהרצה הראשונה |
| 2026-12-06 | 07 (final) | `python -m pytest -q` | 211 | 0 | + 7 analysis + 10 charts + 6 app + 1 statistics |
| 2026-12-06 | 08 (regression first) | `python -m pytest tests/test_regression.py -q` | 9 | 0 | snapshot מ-`60fdf06`, לפני כל שינוי |
| 2026-12-06 | 08 (charts redesign) | `python -m pytest tests/test_charts.py -q` | 6 | 4 | ❌ מכוון: הבדיקות בדקו צבעים/תוויות ישנים. עודכנו → 12 passed |
| 2026-12-06 | 08 (app rewrite) | `python -m pytest -q` | 220 | 2 | ❌ מכוון: בדיקות Phase 07 של המבנה הישן. נכתבו מחדש |
| 2026-12-06 | 08 (final) | `python -m pytest -v` | 284 | 0 | + 9 regression + 46 ui_view_model + 22 app (e2e) + 2 charts |
| 2026-12-06 | 08B (baseline) | `python -m pytest tests/test_regression.py -q` | 9 | 0 | לפני כל שינוי |
| 2026-12-06 | 08B (charts) | `python -m pytest tests/test_charts.py -q` | 17 | 4 | ❌ מכוון: קיבוץ לפי signal type והצללה. נכתב מחדש → 21 passed |
| 2026-12-06 | 08B (new tests) | `python -m pytest -q` | 290 / 334 | 3 / 2 | ❌ מכוון: מילון/CSS; ואז 2 ממצאים אמיתיים (97.696 ב-docstring, דוגמה עברית בלי עברית). תוקנו |
| 2026-12-06 | 08B (final) | `python -m pytest -v` | 336 | 0 | 21 charts, 75 ui_view_model, 36 app, 9 regression |

## Lint & format (Ruff)

| Date | Phase | Command | Result |
|---|---|---|---|
| 2026-12-05 | 01 | `python -m ruff check .` | `All checks passed!` |
| 2026-12-05 | 01 | `python -m ruff format --check .` | `13 files already formatted` |
| 2026-12-05 | 02 | `python -m ruff check .` | `All checks passed!` |
| 2026-12-05 | 02 | `python -m ruff format --check .` | `17 files already formatted` |
| 2026-12-05 | 02 (re-verification) | `python -m ruff check .` | `All checks passed!` |
| 2026-12-05 | 02 (re-verification) | `python -m ruff format --check .` | `17 files already formatted` |
| 2026-12-05 | 03 (first run) | `python -m ruff check .` | ❌ 4× E501 ([[05_Errors_and_Solutions#E-004 – Ruff: שורות ארוכות (E501) ופורמט]]) |
| 2026-12-05 | 03 (after fix) | `python -m ruff check .` | `All checks passed!` |
| 2026-12-05 | 03 (after fix) | `python -m ruff format --check .` | `19 files already formatted` |
| 2026-12-06 | 04 (first run) | `python -m ruff check .` | ❌ 2× B905 (`zip()` בלי `strict=`), 2× I001 (סדר imports) |
| 2026-12-06 | 04 (after fix) | `python -m ruff check .` | `All checks passed!` |
| 2026-12-06 | 04 (after fix) | `python -m ruff format --check .` | `26 files already formatted` |
| 2026-12-06 | 05 | `python -m ruff check .` | `All checks passed!` |
| 2026-12-06 | 05 | `python -m ruff format --check .` | `28 files already formatted` |
| 2026-12-06 | 06 (first run) | `python -m ruff check .` | ❌ 1× E501 ב-`detection.py` |
| 2026-12-06 | 06 (after fix) | `python -m ruff check .` | `All checks passed!` |
| 2026-12-06 | 06 (after fix) | `python -m ruff format --check .` | `30 files already formatted` |
| 2026-12-06 | 07 | `python -m ruff check .` | ❌ במהלך העבודה: E501 (×2), B905 (×1). אחרי תיקון: `All checks passed!` |
| 2026-12-06 | 07 | `python -m ruff format --check .` | `36 files already formatted` |
| 2026-12-06 | 08 | `python -m ruff check .` | ❌ בדרך: E501 ×6, I001 ×1. אחרי תיקון: `All checks passed!` |
| 2026-12-06 | 08 | `python -m ruff format --check .` | `46 files already formatted` |
| 2026-12-06 | 08 | `python -m pip check` | `No broken requirements found.` |
| 2026-12-06 | 08B | `python -m ruff check .` | בדרך: E501 (שורות ארוכות במילון ובקומפוננטה). סופי: `All checks passed!` |
| 2026-12-06 | 08B | `python -m ruff format --check .` | `46 files already formatted` |
| 2026-12-06 | 08B | `python -m pip check` | `No broken requirements found.` |

## PHASE 03 – generator execution (actual)

| Check | Command (CMD) | Actual result |
|---|---|---|
| יצירה | `python scripts\generate_demo_data.py --output "%USERPROFILE%\QC_DATA\DEMO-P01\Purity.xlsx"` | exit 0. `30 baseline + 20 monitoring`. `LCL_I=97.1199 CL=98.0160 UCL_I=98.9121 UCL_MR=1.1006`. `Baseline: accepted (G1-G5 PASS); workbook re-read and verified` |
| הקובץ קיים | `dir "%USERPROFILE%\QC_DATA\DEMO-P01"` | `Purity.xlsx` 6,595 bytes · `Purity_manifest.md` 4,187 bytes |
| סירוב לדריסה | הרצה חוזרת בלי `--overwrite` | `ERROR: file already exists ...`, exit **1** |
| קריאה עצמאית | pandas `read_excel` | sheet `QC_RESULTS`. 6 עמודות. 50 שורות (30/20). Result 95.20–99.46 |
| אין נתונים ב-repo | `git status` | אין `.xlsx` ואין manifest |

## PHASE 04 – validation of the external workbook (actual)
| Check | Method | Actual result |
|---|---|---|
| טעינה | `load_workbook(Path(...).read_bytes())` (לזיכרון בלבד) | 50 שורות, 6 עמודות, `baseline` 30 / `monitoring` 20 |
| Validation | `validate(df)` | ❌ שגיאה אחת: `V08 'Product' must be exactly 'DEMO-P01', found '<redacted product name>' at rows 2…51` |
| השוואה ל-generator | `build_dataset()` מול הקובץ | 5 עמודות זהות; `Product` שונה ב-50 שורות. הקובץ נערך ידנית (09:58, 10,280 bytes) |
| יצירה מחדש | `generate_demo_data.py --output ... --overwrite` | exit 0. `G1-G5 PASS; workbook re-read and verified`. 6,595 / 4,187 bytes |
| Validation אחרי יצירה מחדש | `validate(load_workbook(...))` | ✅ **0 issues**. 50 שורות, `Product` = `DEMO-P01` |

## PHASE 05 – SPC on the external workbook (actual)
| Check | Result |
|---|---|
| Validation | 0 issues |
| Gate | G1 `n = 30 >= 30` · G2 `All results within 96-100 %` · G3 `MR-bar = 0.33689655172413635` · G4 PASS · G5 PASS |
| Limits | `mean=98.0160 MRbar=0.3369 LCL_I=97.1199 UCL_I=98.9121 UCL_MR=1.1006`, זהה ל-manifest |
| Monitoring MR > UCL_MR | שורות 4, 5, 9, 12, 13, 16, 17 (MR16 = 1.35), זהה ל-manifest |
| הדפסה ראשונה | ❌ `UnicodeEncodeError` (E-006). אחרי התיקון ✅ |

## PHASE 06 – detection on the external workbook (actual)
Validation 0 · gate passed · 20 monitoring rows: **12 NORMAL, 7 OOT, 1 OOT_AND_OOS**, ואין OOS בלבד.

| Rows | i_signal | mr_signal | oos | Category |
|---|---|---|---|---|
| 4 | ✓ | ✓ | ✗ | OOT |
| 8 | ✓ | ✗ | ✗ | OOT |
| 5, 9, 13, 16, 17 | ✗ | ✓ | ✗ | OOT |
| 12 | ✓ | ✓ | ✓ | OOT_AND_OOS |
| 1–3, 6–7, 10–11, 14–15, 18–20 | ✗ | ✗ | ✗ | NORMAL |

- שורה 16: `Result 98.690 is within I limits 97.120-98.912. MR 1.350 is above UCL_MR 1.101 by 0.249. Within specification 96-100 %.`
- שורה 12: `Result 95.200 is below LCL_I 97.120 by 1.920. MR 2.870 is above UCL_MR 1.101 by 1.769. Result is below LSL 96 % by 0.800 (OOS).`
- הדגלים זהים ל-manifest לפי המיפוי של D-022.

## PHASE 07 – app checks (actual)
| Check | Result |
|---|---|
| `curl http://localhost:8501/_stcore/health` | `ok` |
| `netstat -ano` | `TCP 127.0.0.1:8501 LISTENING`, מקומי בלבד |
| דפדפן: מסך פתיחה | באנר, מוצר קבוע, Run analysis לא פעיל |
| דפדפן: קובץ תקין | 12 NORMAL · 7 OOT · 0 OOS · 1 OOT_AND_OOS · 20 TOTAL; גבולות 97.120 / 98.016 / 98.912; UCL_MR 1.101 |
| דפדפן: קובץ לא תקין | V07 שורה 2, V08 שורה 5, V09 שורה 40; אין גרפים |
| דפדפן: gate נכשל | Monitoring blocked (G2, G4, G5), `DEMO-P01-S010` |
| דפדפן: הסרת קובץ | התוצאות נמחקו |
| עצירה | התהליך נעצר; פורט 8501 סגור |

## PHASE 08 – UI checks (actual)
בדפדפן, עם עותק זמני של `QC_OOT_Demo_Purity.xlsx` (נמחק בסוף):

| Check | Result |
|---|---|
| שרת | `127.0.0.1:8501` בלבד |
| KPI | Normal **14** · OOT only **5** · OOS only **0** · OOT & OOS **1** · Total **20** (המונה מסתיים בערך הנכון) |
| Baseline & Control Limits | G1–G5 PASS; CL **98.004**, LCL_I **97.696**, UCL_I **98.311**, MR-bar **0.116**, UCL_MR **0.377**, n = 30 |
| התראה קריטית | SYN-045 · 2026-02-14 · 95.700 % · OOT & OOS · LCL_I 97.696 (1.996) · UCL_MR 0.377 (2.023) · LSL 96 (0.300) |
| לחיצה על KPI "OOT only" | Deviation Investigation, סינון OOT only, 5 of 20 |
| View details → Open in Deviation Investigation | dialog עם הדגלים; ניווט עם חיפוש `SYN-035`, 1 of 20 |
| Tooltip | UCL: אנגלית + עברית |
| בחירת נקודה בגרף I | כרטיס הפרטים של SYN-045 |
| קובץ לא תקין אחרי תקין | התוצאות נמחקו מיד; אחרי Run: 2 שגיאות (V07 שורה 2, V08 שורה 5), סטטוס "Validation failed" |
| בעיות שתוקנו בדרך | E-007 (CSS לא נטען), E-008 (אייקונים כטקסט), כרטיס בתוך כרטיס, שם קובץ לא קריא, נוסחה הפוכה בעברית |

## PHASE 08B – UI checks (actual)
**רגרסיה על `%USERPROFILE%\QC_DATA\DEMO-P01\QC_OOT_Demo_Purity.xlsx` (קריאה לזיכרון):** limits identical (full precision) **True** · 20 rows identical incl. explanation **True** · gate identical **True** · 14/5/0/1/20 · CL 98.004, LCL_I 97.696, UCL_I 98.311, MR-bar 0.116, UCL_MR 0.377, n = 30.

בדפדפן (עותק זמני, נמחק בסוף):

| Check | Result |
|---|---|
| שרת | `127.0.0.1:8501` בלבד |
| Overview | SPECIFICATION DEVIATION — INVESTIGATION REQUIRED; KPI 14/5/0/1/20; דונאט 70.0 % |
| לחיצה על פרוסה בדונאט | ❌ לא מעבירה אירוע ל-Python (צפוי). הקוד הוסר; כפתורי המקרא עובדים (בדיקה אוטומטית) |
| כרטיס התראה | I signal: yes · MR signal: yes · Spec: outside; ▼ LCL_I 97.696 by 1.996 pp; ▲ UCL_MR 0.377 by 2.023 pp; ▼ LSL 96.000 by 0.300 pp |
| גרף I | ערכים ליד הקווים, הצללה, קו monitoring, 3 טבעות "MR only" בתוך גבולות I |
| זום I | חלון סביב הגבולות + אזהרה "1 observation(s) outside the zoomed view … SYN-045 (95.700 %)" |
| View Details SYN-045 | מידע (DEMO-P01, Purity), סרגל מיקום עם 95.7 משמאל ל-LSL, 3 הערכות, "Previous: SYN-044 = 98.100 %", MR = 2.400 pp |
| גרף MR | צבע לפי אות MR; tooltip SYN-046: Previous SYN-045 = 95.700, Current 98.020, MR 2.320, UCL_MR 0.377, deviation 1.943, MR signal yes, OOT only |
| Deviation Investigation | מסנני I/MR/Spec, Clear filters, "20 of 20" |
| **דורש אישור ידני שלך** | מראה כללי, Reduce motion בעין, וכל הסקציות עם הקובץ המקורי מ-`QC_DATA` |

## PHASE 09 – final checks (actual, 2026-12-08)
| Check | Result |
|---|---|
| `python -m pytest -v` | **336 passed** |
| `python -m ruff check .` | `All checks passed!` |
| `python -m ruff format --check .` | `48 files already formatted` |
| `python -m pip check` | `No broken requirements found.` |
| הוראות README ב-`cmd.exe` | `activate.bat`, ייבוא, מחולל ל-`%TEMP%` exit 0, קובץ קיים exit 1, נתיב בתוך הפרויקט exit 1 |
| סריקת secrets בכל ההיסטוריה (9 דפוסים) | 0 |
| קובצי Excel / ZIP / `.env` במעקב או בהיסטוריה | 0 |
| החרגות `.env`, `.venv`, `assets/brand`, `.obsidian`, Excel | כולן תקינות |
| שם מוצר אמיתי | 0 בקבצים הנוכחיים · **קיים ב-6 commits ישנים** (חסם שחרור) |
| Fresh install | 🔲 לא בוצע (המשתמשת) |

## PHASE 09 – Stage A (actual, 2026-12-08)
| Check | Result |
|---|---|
| Backup bundle (outside OneDrive) | `git bundle verify` OK · restore test: 8 commits, 12 refs, `main` tree identical |
| `python -m pytest -v` | **336 passed** |
| `python -m pytest tests/test_regression.py -q` | 9 passed · real workbook identical to snapshot |
| Ruff / format / pip check | `All checks passed!` · `48 files already formatted` · `No broken requirements found.` |
| Privacy scan of 62 project files | product name 0 · company abbreviation 0 · user path 0 · personal email 0 · secrets 0 |
| GitHub visibility (anonymous page) | HTTP 200, `"public":true` - **still public** |

## PHASE 09 – Stages B, C, E: sanitized publication (actual, 2026-12-08)
| # | Check | Result |
|---|---|---|
| 1 | Local backup outside OneDrive (2 bundles, refs lists, SHA-256) | ✅ PASS · `git bundle verify` OK · restore test: 9 commits, refs identical, `fsck` 0, **336 passed** |
| 2 | Backup access restricted to the owner only | ✅ PASS |
| 3 | `main` and `dev` fast-forwarded to the Phase 09 commit before sanitizing | ✅ PASS |
| 4 | History rewritten **only in a separate copy** (`git filter-repo` 2.47.0, `--replace-text`, `--replace-message`, `--mailmap`) | ✅ PASS · original repository refs unchanged |
| 5 | Privacy audit of every object in the sanitized copy (233 objects) | ✅ **17 PASS / 0 FAIL** |
| 6 | Original local repository cannot push (push URL disabled + `pre-push` hook) | ✅ PASS · both push attempts refused |
| 7 | Destination: new repository, private, empty before push | ✅ PASS · 0 refs, anonymous view 404 |
| 8 | Published refs | ✅ PASS · only `main` and `dev` (`cc2c4e5`), no tags, no force, no mirror push |
| 9 | Fresh clone from GitHub: `python -m pytest -v` | ✅ **336 passed** · same 336 test IDs as before |
| 10 | Ruff / format / pip check | ✅ `All checks passed!` · `48 files already formatted` · `No broken requirements found.` |
| 11 | Privacy audit of everything GitHub serves (mirror clone, 233 objects) | ✅ **17 PASS / 0 FAIL** |
| 12 | Privacy scan of the 62 working-tree files (source, tests, docs) | ✅ 5/5 PASS |
| 13 | 9 milestones: messages, author and commit dates; final tree identical to Phase 09 | ✅ PASS |
| 14 | Regression on the reference workbook · app health on `127.0.0.1` | ✅ identical (14/5/0/1/20) · `ok` |
| 15 | Both GitHub repositories private (anonymous view) | ✅ 404 / 404 |
| 16 | Documentation complete (README sections, summary, demo script, Obsidian, 153 links) | ✅ PASS |

## PHASE 09 – Final release verification
Fresh installation following the corrected README (clean PATH, new clone, Windows CMD):

| # | Check | Result |
|---|---|---|
| 1 | `py -3.12 --version` on the development machine | not found (Python 3.12 installed via `uv`) → README fallback with the full path to `python.exe` used |
| 2 | Plain `python` in a new CMD window | Python 3.14 → not used, as the README now states |
| 3 | `python --version` after activating `.venv` | **Python 3.12.15** |
| 4 | `pip install -r requirements.txt` · installed versions vs pins | exit 0 · identical |
| 5 | `python -m pip check` | `No broken requirements found.` |
| 6 | `python -m pytest -q` | **336 passed** |
| 7 | `python -m ruff check .` · `python -m ruff format --check .` | `All checks passed!` · `48 files already formatted` |
| 8 | Generator to an external path · second run without `--overwrite` | exit 0 · exit 1 (refused) |
| 9 | Synthetic data and expected statistics (generator snapshot and reference workbook) | 10/10 PASS · CL 98.004, LCL_I 97.696, UCL_I 98.311, MR-bar 0.116, UCL_MR 0.377 · 14/5/0/1 |
| 10 | Streamlit app | health `ok`, page HTTP 200, listening on `127.0.0.1` |

The final privacy audit of the published history and the creation of tag `v1.0.0` follow this
commit; their results are reported to the user and recorded in the release notes of the tag.

## UI refresh – Scientific premium
| # | Check | Result |
|---|---|---|
| 1 | `python -m pytest -q` | **347 passed** (336 existing + 11 new: icons, assets, CSS tokens, no emoji) |
| 2 | `python -m ruff check .` · `python -m ruff format --check .` | `All checks passed!` · all files formatted |
| 3 | Browser (Streamlit on localhost, synthetic demo workbook) | Overview, Baseline & Control Limits and Individuals Chart render; icons, hero and background are visible |
| 4 | Reference values on screen | 14/5/0/1 · CL 98.004 · LCL_I 97.696 · UCL_I 98.311 · MR-bar 0.116 · UCL_MR 0.377 (unchanged) |
| 5 | First browser run | Section icon tiles were empty → E-011 → fixed and re-checked |

## Release v1.1.0
| # | Check | Result |
|---|---|---|
| 1 | Tests of `v1.0.0` still present (collected test IDs compared) | 336 at `v1.0.0` · 347 now · **0 missing** |
| 2 | `python -m pytest -q` | **347 passed** |
| 3 | Regression, statistics and detection subset (`-k "regression or statistic or detection"`) | 79 passed |
| 4 | Calculation code, generator, fixtures and `app.py` vs `v1.0.0` (`git diff`) | no changes |
| 5 | `python -m ruff check .` · `python -m ruff format --check .` | `All checks passed!` · `49 files already formatted` |
| 6 | `python -m pip check` | `No broken requirements found.` |
| 7 | Privacy audit of the sanitized repository (all Git objects, identities, tracked files, 8 SVG assets) | **20/20 PASS** |

## Documentation checks (PHASE 02)

| Date | Check | Result |
|---|---|---|
| 2026-12-05 | CLAUDE.md, PLAN.md, SPEC.md, docs/TEST_PLAN.md, docs/08_V2_Backlog.md קיימים | True ×5 |
| 2026-12-05 | `docs/V2_BACKLOG.md` לא קיים (אין כפילות) | False ✅ |
| 2026-12-05 | אין לוגיקת אפליקציה (קובצי `.py`) | רק `__init__.py` ו-`test_environment.py` |
| 2026-12-05 | אין קובצי Excel ב-repo | 0 |

## Git ignore checks

| Date | Phase | Command | Result |
|---|---|---|---|
| 2026-12-05 | 01 | `git check-ignore -v .env .venv/ data.xlsx data.xlsm data.xlsb secrets/x.txt ...` | כולם מוחרגים ✅ |
| 2026-12-05 | 01 | `git check-ignore src/... tests/... scripts/... pyproject.toml docs/*.md` | אף אחד לא מוחרג (exit 1) ✅ |

## PHASE 02 – final re-verification
אימות חוזר אחרי תיקון הממצאים A–D (2026-12-05).

| Check | Command / Method | Actual result |
|---|---|---|
| 5 קבצים נדרשים | `Test-Path` | True ×5 |
| אין `V2_BACKLOG.md` בשום מקום | חיפוש רקורסיבי | False ✅ |
| הקובץ המשובש הוסר | חיפוש `tatus*` בתיקייה הראשית | False ✅ |
| שלמות הגיבוי | SHA-256 של המקור מול הגיבוי | זהה (`1FABD982…C15B`), 33,366 bytes |
| ביטויים ישנים (10 תבניות) | סקריפט Python read-only | 0 התאמות (אחרי עדכון D-000) |
| Wiki links | סקריפט Python (79 קישורים מחוץ לבלוקי קוד) | 0 שבורים |
| מונחי היקף בקובצי הליבה | סקריפט Python | כל המונחים קיימים ב-SPEC וב-README. CLAUDE ו-PLAN הושלמו (≥ 1 monitoring, סיכום היקף) |
| אין לוגיקת אפליקציה | רשימת `.py` | רק `__init__.py` ו-`test_environment.py`. `app.py` לא קיים |
| אין Excel ב-repo | חיפוש | 0 |
| `.env` | `git check-ignore` / `git ls-files --cached` | מוחרג, ולא ב-index |

## בדיקות מתוכננות
כל מקרי הבדיקה המתוכננים (T-GEN, T-VAL, T-SPC, T-GATE, T-DET, T-CHT, M, T-E2E) נמצאים ב-[[TEST_PLAN]].

## Commands (Windows CMD)
```cmd
.venv\Scripts\activate.bat
python -m pytest -v
python -m ruff check .
python -m ruff format --check .
```
