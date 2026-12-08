---
title: Test Plan
project: QC-OOT-Monitor
tags: [qc-oot-monitor, testing, test-plan]
updated: 2026-12-05
---

# TEST_PLAN – תוכנית בדיקות

תוכנית הבדיקות של ה-MVP. **זהו תכנון בלבד.** תוצאות אמיתיות נרשמות ב-[[06_Test_Results]].
מקורות: `SPEC.md` (דרישות), `PLAN.md` (שלבים) · שיטות: [[07_Statistical_Methods]] · חזרה ל-[[00_Project_Overview]].

## 1. עקרונות
- כל פונקציית חישוב נבדקת ב-**pytest** מול ערכים שאפשר לחשב ידנית.
- הבדיקות משתמשות בנתונים סינתטיים קטנים בזיכרון או ב-`tmp_path`. **אין קובצי Excel בתוך ה-repo.**
- כל בדיקה דטרמיניסטית ואין בה אקראיות. ה-generator נבדק עם seed קבוע.
- **Quality gate** בסוף כל שלב:
  ```cmd
  python -m pytest -v
  python -m ruff check .
  python -m ruff format --check .
  ```
- סימון: 🔲 = מתוכנן · ✅ = עבר (עם הפניה ל-[[06_Test_Results]]) · ❌ = נכשל

## 2. Environment (PHASE 01) – קיים

| ID | Test | Expected | Status |
|---|---|---|---|
| T-ENV-01 | Import streamlit, pandas, numpy, openpyxl, plotly | כל החבילות נטענות | ✅ |
| T-ENV-02 | Import `qc_oot_monitor` | `__version__ == "0.1.0"` | ✅ |

## 3. Synthetic data generator (PHASE 03) – מומש

קובץ הבדיקות: `tests/test_generate_demo_data.py`. כל הקבצים נכתבים ל-`tmp_path`, שנמצא מחוץ לפרויקט.

| ID | Test | Expected | AC | Status |
|---|---|---|---|---|
| T-GEN-01 | הרצה ללא `--output` | שגיאת argparse (exit 2), שום קובץ לא נוצר | AC-01 | ✅ |
| T-GEN-02 | `--output` בתוך ה-repo | סירוב (exit 1), הקובץ לא נוצר | AC-01 | ✅ |
| T-GEN-03 | `--output` עם סיומת שאינה `.xlsx` | סירוב (exit 1) | AC-01 | ✅ |
| T-GEN-04 | קובץ קיים ללא `--overwrite` | סירוב, והקובץ לא שונה. עם `--overwrite` הכתיבה מצליחה | AC-01 | ✅ |
| T-GEN-05 | נתיב חיצוני ב-`tmp_path` | נוצרים workbook ו-manifest | AC-01 | ✅ |
| T-GEN-06 | Schema | גיליון יחיד `QC_RESULTS`. 6 העמודות בסדר הנכון. אין עמודות של דגלים צפויים | AC-01 | ✅ |
| T-GEN-07 | ספירות ושדות קבועים | 30 baseline ו-20 monitoring. DEMO-P01, Purity. Sample_ID ייחודי ותאריכים עולים | AC-01 | ✅ |
| T-GEN-08 | טווח ערכים | כל ה-Result בין 0 ל-100 | AC-01 | ✅ |
| T-GEN-09 | דטרמיניזם | שתי הרצות נותנות נתונים זהים ו-manifest זהה | AC-02 | ✅ |
| T-GEN-10 | Baseline gate (חישוב עצמאי בתוך הבדיקה) | G1–G5 עוברים על הנתונים שנקראו מהקובץ | AC-05 | ✅ |
| T-GEN-11 | תרחישי monitoring | יש I גבוה בתוך ה-Spec, I נמוך בתוך ה-Spec, מתחת ל-LSL, MR בלבד, ו-10 נורמליים לפחות | AC-08 | ✅ |
| T-GEN-12 | Manifest מול workbook | 20 השורות תואמות: Position, Sample_ID, Result | AC-08 | ✅ |
| T-GEN-13 | Oracle: `check_baseline` | מזהה G1, G2, G3 ו-G4 בקלטים שבנויים לכך | AC-05 | ✅ |
| T-GEN-14 | Oracle: `classify`, כולל **OOS only** ייעודי (D-016) | 4 הצירופים. גבול בדיוק על LSL, USL, LCL או UCL לא מסומן. MR signal בלתי תלוי | AC-08 | ✅ |

> [!note] "OOS only" במודול האפליקציה
> T-GEN-14 בודק את ה-oracle של ה-generator. מודול האפליקציה `detection.py` ייבדק בנפרד בשלב 06 (T-DET-03).

## 4. Loading and validation (PHASE 04) – מומש
כל הקבצים נבנים **בזיכרון** (`tests/xlsx_factory.py`, `BytesIO`), בלי generator ובלי דיסק.
הקבצים: `tests/test_config.py`, `tests/test_data_loader.py`, `tests/test_validation.py`.

| ID | Test | Expected | AC | Status |
|---|---|---|---|---|
| T-VAL-01 | קובץ תקין | אין שגיאות. ה-DataFrame לא משתנה | AC-03 | ✅ |
| T-VAL-02 | חסר הגיליון `QC_RESULTS` | `DataLoadError` שמציג את שמות הגיליונות שנמצאו | AC-03 | ✅ |
| T-VAL-03 | חסרה עמודה / עמודה נוספת / אותיות שונות בשם | V01 עם שם העמודה | AC-03 | ✅ |
| T-VAL-04 | תא ריק, תא עם רווחים בלבד, שורה ריקה לגמרי | V03 עם העמודה ומספר השורה ב-Excel | AC-03 | ✅ |
| T-VAL-05 | `Result` טקסט (`"98.5"`, `"<0.05"`, `"98%"`), bool, inf, מחוץ ל-0–100 | V07. הקצוות 0 ו-100 מתקבלים | AC-03 | ✅ |
| T-VAL-06 | `Date` טקסט או מספר; תאריך כפול (גם באותו יום בשעות שונות); סדר הפוך | V05 / V06 עם השורות | AC-03 | ✅ |
| T-VAL-07 | `Sample_ID` כפול או מספרי | V04 עם ה-ID והשורות | AC-03 | ✅ |
| T-VAL-08 | מוצר או בדיקה אחרים (גם אותיות קטנות או רווח מיותר) | V08 | AC-03 | ✅ |
| T-VAL-09 | `Phase` לא חוקי (`Baseline`, `MONITORING`, `validation`) | V09 | AC-03 | ✅ |
| T-VAL-10 | 29 תצפיות baseline | V10 (מינימום 30) | AC-03 | ✅ |
| T-VAL-11 | 0 תצפיות monitoring | V10 | AC-03 | ✅ |
| T-VAL-12 | baseline אחרי monitoring | V11 עם השורה | AC-03 | ✅ |
| T-VAL-13 | כמה שגיאות באותו קובץ | **כל** השגיאות מוחזרות יחד | AC-03 | ✅ |
| T-VAL-14 | גיליון עם כותרות בלבד / גיליון ריק לגמרי | V02 / V01 | AC-03 | ✅ |
| T-VAL-15 | הגדרת Spec לא תקינה (LSL ≥ USL, NaN, inf, מחוץ ל-0–100, מינימום 0) | CFG | AC-03 | ✅ |
| T-VAL-16 | הנתונים של ה-generator (בזיכרון) | אין שגיאות (תאימות לשלב 03) | AC-03 | ✅ |
| T-LOAD-01 | bytes ו-file-like object (גם אחרי קריאה קודמת) | נטען, הסדר נשמר, ערכים לא מומרים | AC-03 | ✅ |
| T-LOAD-02 | נתיב (`str`/`Path`) או סוג אחר | `TypeError`: רק נתונים בזיכרון | AC-09 | ✅ |
| T-LOAD-03 | קובץ ריק, CSV, xlsx פגום, ZIP שאינו workbook | `DataLoadError` עם הוראה מה לעשות | AC-03 | ✅ |
| T-LOAD-04 | טקסט כמו `n/a`, `NA`, `-` | נשאר טקסט ולא הופך לערך חסר | AC-03 | ✅ |
| T-LOAD-05 | טעינה לא כותבת לדיסק | התיקייה הנוכחית נשארת ריקה | AC-09 | ✅ |
| T-CFG-01 | קבועים לפי SPEC §4, ואין נתיב נתונים ב-`config.py` | עובר | AC-09 | ✅ |

## 5. SPC calculations and baseline gate (PHASE 05) – מומש
הקובץ: `tests/test_statistics.py` (38 בדיקות). ערכי הייחוס חושבו ביד ומופיעים בהערות שבקובץ.

| ID | Test | Expected | AC | Status |
|---|---|---|---|---|
| T-SPC-01 | Moving ranges ל-10, 12, 11, 15, 13 | 2, 1, 4, 2 (n − 1 ערכים) | AC-04 | ✅ |
| T-SPC-02 | $\bar{x}$, $\overline{MR}$, I limits (סדרה A, סדרה B) | 12.2 / 2.25 / 18.185 / 6.215; 98.0 / 0.2 / 98.532 / 97.468 (±1e-9) | AC-04 | ✅ |
| T-SPC-03 | MR limits | 7.35075 ו-0.6534; $LCL_{MR}=0$ | AC-04 | ✅ |
| T-SPC-04 | הוספת שורות monitoring (כולל קיצוניות); ניסיון לשנות `ImrLimits` | הגבולות זהים; `FrozenInstanceError` | AC-07 | ✅ |
| T-SPC-05 | MR של נקודת ה-monitoring הראשונה | 13 → 16, 15: MR = 3, 1 | AC-04 | ✅ |
| T-SPC-06 | $\overline{MR}$ מחולק ב-n − 1 | 1, 3 → 2.0 (לא 1.0) | AC-04 | ✅ |
| T-SPC-07 | דיוק מלא | 0.1, 0.2, 0.4 → mean = 0.7/3, לא מעוגל | AC-04 | ✅ |
| T-SPC-08 | השוואה ל-oracle העצמאי של ה-generator | זהה (±1e-9); 97.1199 / 98.0160 / 98.9121 / 1.1006 | AC-04 | ✅ |
| T-SPC-09 | נוסחה מול מדיניות | 5 ערכים: הנוסחה עובדת, ה-gate נכשל ב-G1 | AC-05 | ✅ |
| T-SPC-10 | אין "תיקון" לגבולות | 96.5/99.5: UCL 105.98, LCL 90.02 | AC-04 | ✅ |
| T-GATE-01 | baseline תקין | עובר, והגבולות משוחררים | AC-05 | ✅ |
| T-GATE-02 | G1: 29 תצפיות | רק G1 נכשל; אין גבולות | AC-05 | ✅ |
| T-GATE-03 | G2: נקודות מתחת ל-LSL | רק G2 נכשל + Sample_IDs | AC-05 | ✅ |
| T-GATE-04 | G2: נקודה בדיוק על LSL/USL | עובר | AC-05 | ✅ |
| T-GATE-05 | G3: כל הערכים זהים | נכשל. G4 ו-G5 "NOT_EVALUATED" | AC-05 | ✅ |
| T-GATE-06 | G4: מגמה ($97 + 0.1i$) | רק G4 נכשל + Sample_IDs | AC-05 | ✅ |
| T-GATE-07 | G5: קפיצה אחת של 0.40 > 0.394 | רק G5 נכשל, `S16` | AC-05 | ✅ |
| T-GATE-08 | כמה תנאים נכשלים יחד | G1, G2, G4 מדווחים יחד | AC-05 | ✅ |
| T-GATE-09 | אחרי gate שנכשל | ה-DataFrame והמערך לא השתנו | AC-06 | ✅ |
| T-GATE-10 | 0 או 1 ערכים | G1 ו-G3 נכשלים, G4 "NOT_EVALUATED" | AC-05 | ✅ |
| T-GATE-11 | הודעות | ASCII בלבד (מודפסות ב-CMD) | AC-05 | ✅ |

## 6. Detection (PHASE 06) – מומש
הקובץ: `tests/test_detection.py` (29 בדיקות). הגבולות נבנים ביד בכל בדיקה: NARROW = I 97–99 ו-UCL_MR 1.0; WIDE = I 95–101 ו-UCL_MR 1.0; Spec 96–100.

| ID | Test | Expected | AC | Status |
|---|---|---|---|---|
| T-DET-01 | כל 8 הצירופים של (`i_signal`, `mr_signal`, `oos`) | הדגלים, `oot = i OR mr` והקטגוריה נכונים | AC-08 | ✅ |
| T-DET-02 | בתוך ה-Spec ומחוץ ל-UCL_I (99.5, NARROW) | `OOT` | AC-08 | ✅ |
| T-DET-03 | **OOS only:** 95.5 ו-100.5 עם WIDE | `oot=False`, `oos=True`, `OOS` | AC-08 | ✅ |
| T-DET-04 | מחוץ ל-Spec ומחוץ לגבולות הבקרה | `OOT_AND_OOS` | AC-08 | ✅ |
| T-DET-05 | בדיוק על LCL_I/UCL_I (97.0, 99.0) ועל UCL_MR (1.0) | אין דגל | AC-08 | ✅ |
| T-DET-06 | בדיוק על LSL/USL (96.0, 100.0) | `oos=False` | AC-08 | ✅ |
| T-DET-07 | Gate נכשל | `MonitoringBlockedError`, אין דגלים | AC-05 | ✅ |
| T-DET-08 | עצמאות: שינוי Spec לא משנה `i/mr_signal`; שינוי גבולות לא משנה `oos` | מתקיים | AC-08 | ✅ |
| T-DET-09 | MR בלבד (98.0, MR 1.5) | `OOT` עם `i_signal=False` | AC-08 | ✅ |
| T-DET-10 | הצעד הקטן ביותר מעל הגבול (`nextafter`) | חריגה, וההסבר מציג `<0.001` | AC-08 | ✅ |
| T-DET-11 | MR מתוצאות עם 2 ספרות (1.3499999999999943) | נשווה כמו שהוא, בלי עיגול | AC-08 | ✅ |
| T-DET-12 | הסברים: גבול + הפרש, דטרמיניסטי, ASCII, בלי החלטת איכות | מתקיים | AC-08 | ✅ |
| T-DET-13 | `detect_monitoring`: רק שורות monitoring, MR ראשון מה-baseline, הקלט לא משתנה | מתקיים | AC-06 | ✅ |
| T-DET-14 | נתוני ה-demo (בזיכרון) מול ה-manifest | `i_signal`↔`Expected_OOT`, `mr_signal`↔`Expected_MR_signal`, `oos`↔`Expected_OOS`; אין `OOS` בלבד | AC-08 | ✅ |

## 7. Charts, pipeline and app (PHASE 07) – מומש
הקבצים: `tests/test_charts.py` (10), `tests/test_analysis.py` (7), `tests/test_app.py` (6).

| ID | Test | Expected | Status |
|---|---|---|---|
| T-CHT-01 | I chart | traces נפרדים ל-baseline (1–30) ול-monitoring (31–50); קווי CL/UCL/LCL/LSL/USL מהגבולות הקפואים | ✅ |
| T-CHT-02 | צבעים לפי קטגוריה | ירוק NORMAL, ענבר OOT, אדום OOS/OOT_AND_OOS; סמל שונה; תווית טקסט | ✅ |
| T-CHT-03 | MR chart | CL_MR, UCL_MR, LCL_MR = 0; **אין** LSL/USL; MR מתחיל בתצפית 2 | ✅ |
| T-CHT-04 | אין import של Streamlit ב-`charts.py` | מתקיים | ✅ |
| T-CHT-05 | ערכי ה-MR בגרף = ה-MR של detection (אין חישוב כפול) | זהים | ✅ |
| T-CHT-06 | Tooltip | Sample_ID, סטטוס, הסבר (משפט בכל שורה) | ✅ |
| T-CHT-07 | Gate נכשל | baseline + LSL/USL בלבד; הכותרת אומרת "gate failed" | ✅ |
| T-APP-01 | `run_analysis` על נתוני ה-demo | COMPLETE; 12/7/0/1, TOTAL 20; 8 חריגות | ✅ |
| T-APP-02 | קובץ לא xlsx / ריק / פגום | LOAD_FAILED | ✅ |
| T-APP-03 | תוכן לא תקין | VALIDATION_FAILED עם כל השגיאות | ✅ |
| T-APP-04 | Gate נכשל | GATE_FAILED; אין flags | ✅ |
| T-APP-05 | AppTest: באנר, מוצר קבוע, כפתור לא פעיל בלי קובץ, אין גרפים | מתקיים | ✅ |
| T-APP-06 | AppTest: תוצאה ישנה נמחקת כשאין קובץ | מתקיים | ✅ |
| T-APP-07 | `config.toml`: localhost, בלי telemetry, בלי file watcher | מתקיים | ✅ |
| T-APP-08 | `app.py` בלי נתיב נתונים, בלי כתיבה לדיסק, בלי רשת | מתקיים | ✅ |

## 8. Manual app checks (PHASE 07) – בוצעו בדפדפן (2026-12-06)
הבדיקה בוצעה עם עותקים זמניים ב-scratchpad: `Purity.xlsx` (נוצר ע"י ה-generator), עותק לא תקין ועותק שנכשל ב-gate. העותקים נמחקו בסוף.

| ID | Step | Expected | AC | Result |
|---|---|---|---|---|
| M-01 | `python -m streamlit run app.py` | נפתח ב-`localhost:8501`; מאזין ל-`127.0.0.1` בלבד | AC-09 | ✅ health `ok`, `127.0.0.1:8501 LISTENING` |
| M-02 | פתיחה בלי קובץ | באנר, הנחיה, כפתור לא פעיל, אין עיבוד | AC-09 | ✅ |
| M-03 | העלאת `Purity.xlsx` → Run analysis | gate עובר; 12/7/0/1; גרפים; טבלאות תואמות ל-manifest (D-022) | AC-08 | ✅ |
| M-04 | עותק עם נקודת baseline 95.5 (שורה 11) | "Monitoring blocked" (G2, G4, G5) ו-`DEMO-P01-S010`; baseline בלבד | AC-05 | ✅ |
| M-05 | עותק לא תקין (`n/a`, `DEMO-P02`, `Monitoring`) | 3 שגיאות עם שורות; אין גרפים | AC-03 | ✅ |
| M-06 | העלאת קובץ בלי ללחוץ | אין ניתוח עד הלחיצה; אין refresh אוטומטי | AC-09 | ✅ |
| M-07 | הסרת/החלפת קובץ | התוצאות הקודמות נמחקות מיד | AC-09 | ✅ |
| M-08 | `git status` | אין קובצי Excel ב-repo | AC-01 | ✅ |

## 8a. Premium UI/UX and regression (PHASE 08) – מומש
| ID | Test | Expected | Status |
|---|---|---|---|
| T-REG-01…04 | `test_regression.py`: שני מערכי נתונים סינתטיים מול snapshot מ-`60fdf06` | גבולות (float מדויק), G1–G5, ספירות, ו-20 שורות (דגלים, קטגוריה, הסבר) זהים | ✅ |
| T-REG-05 | ערכי הייחוס של המשתמשת | 30/20 · 14/5/0/1 · 98.004 / 97.696 / 98.311 / 0.116 / 0.377 | ✅ |
| T-UI-01 | שדות מובנים ב-detection | גבול + חריגה נכונים; `None` כשאין חריגה או בשוויון | ✅ |
| T-UI-02 | KPI ו-filter | 5 כרטיסים; סינון לפי קטגוריה; חיפוש טקסט (לא regex) | ✅ |
| T-UI-03 | התראות | סדר: חמור קודם; הגבול והחריגה מהשדות המובנים | ✅ |
| T-UI-04 | מילון | 15 מונחים בעברית ובאנגלית; נוסחאות מבודדות LTR בעברית | ✅ |
| T-UI-05 | לוגו | placeholder בלי קובץ; קובץ מקומי כשקיים; `assets/brand/` ב-`.gitignore` | ✅ |
| T-UI-06 | CSS/SVG | reduced-motion, פעימה איטית 3s, בלי `@import` / CDN / script | ✅ |
| T-APP-E2E | `test_app.py` (22, AppTest): העלאה → Run → כל 9 הסקציות; לחיצת KPI → טבלה מסוננת (14/5/0/1/20); View details → dialog → ניווט; חיפוש; קובץ לא תקין מחליף תוצאות; החלפה/הסרה מנקה; gate נכשל; Sample_ID עם HTML עובר escaping | ✅ |
| M-UI | בדיקה בדפדפן עם `QC_OOT_Demo_Purity.xlsx` | ראו [[06_Test_Results]] | ✅ |

## 8b. Final UI/UX refinement (PHASE 08B) – מומש
| ID | Test | Expected | Status |
|---|---|---|---|
| T-08B-01 | רגרסיה: snapshot + הקובץ האמיתי (דיוק מלא) | גבולות, gate, 20 שורות (כולל הסבר) זהים | ✅ |
| T-08B-02 | `previous_sample_id`/`previous_result` | ה-MR הראשון מול ה-baseline האחרון; SYN-046 ← SYN-045 | ✅ |
| T-08B-03 | signal type: כל 8 הצירופים | NORMAL, I_ONLY, MR_ONLY, I_AND_MR, OOS_ONLY, OOT_AND_OOS | ✅ |
| T-08B-04 | מחוון סטטוס ודונאט | נגזרים מהספירות; 70.0 / 25.0 / 0.0 / 5.0 % | ✅ |
| T-08B-05 | סינון I / MR / Spec + Clear filters | 3 / 6 / 1 שורות; ניקוי → 20 | ✅ |
| T-08B-06 | KPI מאפס מסנני אותות | אחרי Spec=Yes, לחיצה על OOT מציגה 5 | ✅ |
| T-08B-07 | זום I ו-MR + Reset | אזהרה עם SYN-045 (I) ו-SYN-045/046 (MR); אחרי Reset אין אזהרה; אף נקודה לא נמחקת | ✅ |
| T-08B-08 | גרפים | קו monitoring, הצללה, ערכים ליד הקווים, טבעת MR only בתוך גבולות I, MR לפי אות בפועל, tooltip עם קודם/נוכחי | ✅ |
| T-08B-09 | View Details | מידע, סרגל מיקום שלא חותך תוצאה (95.7, 98.0, 101.5), שלוש הערכות, השוואת MR, צעדי חקירה | ✅ |
| T-08B-10 | Knowledge Center | 18 מונחים, 5 עקרונות, דוגמאות בעברית | ✅ |
| T-08B-11 | Reduce motion | CSS שמבטל אנימציה ומסתיר איורים מונפשים | ✅ |
| T-08B-12 | ערכי הייחוס לא כתובים בקוד | 98.004 / 97.696 / 98.311 / 0.116 / 0.377 לא מופיעים ב-`app.py` וב-`src/` | ✅ |
| M-08B | בדיקה בדפדפן עם `QC_OOT_Demo_Purity.xlsx` | ראו [[06_Test_Results]] | ✅ |

## 9. End-to-end (PHASE 09)

| ID | Test | Expected | AC | Status |
|---|---|---|---|---|
| T-E2E-01 | generator → loader → validation → gate → detection | הדגלים זהים ל-manifest | AC-01–AC-08 | ✅ `test_detection.py::test_demo_dataset_matches_manifest_flags`, `test_regression.py` |
| T-E2E-02 | אותו זרם עם baseline לא יציב (בזיכרון) | monitoring חסום | AC-05 | ✅ `test_analysis.py::test_failed_gate_blocks_monitoring`, `test_app.py::test_gate_failure_blocks_monitoring_in_ui` |
| T-E2E-03 | התקנה נקייה ב-`.venv` חדש | כל הבדיקות עוברות | AC-10 | 🔲 **פתוח**: לא הורד (המשתמשת בחרה להריץ בעצמה) |
| T-E2E-04 | הוראות README ב-CMD (`%USERPROFILE%`) | הפקודות עובדות | AC-09 | ✅ הורץ ב-`cmd.exe` (2026-12-08) |

## 10. Traceability (AC → tests)

| AC | Tests | Status |
|---|---|---|
| AC-01 | T-GEN-01…08, M-07 | ✅ (M-07: אין קובץ Excel במעקב או בהיסטוריה, נבדק 2026-12-08) |
| AC-02 | T-GEN-09 | ✅ (Phase 03) |
| AC-03 | T-VAL-01…16, T-LOAD-01…05, T-APP-02/03, M-05 | ✅ |
| AC-04 | T-SPC-01…03, 05…08, 10 | ✅ |
| AC-05 | T-GATE-01…08, 10, 11, T-SPC-09, T-DET-07, M-04 | ✅ |
| AC-06 | T-GATE-09 | ✅ |
| AC-07 | T-SPC-04 | ✅ |
| AC-08 | T-DET-01…14, M-03 | ✅ |
| AC-09 | T-LOAD-02/05, T-CFG-01, T-APP-05…08, M-01, M-02, M-06, M-07 | ✅ |
| AC-10 | Quality gate, T-E2E-03 | ✅ pytest / Ruff / pip check · 🔲 T-E2E-03 (fresh install) |
