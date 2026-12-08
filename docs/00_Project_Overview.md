---
title: Project Overview
project: QC-OOT-Monitor
tags: [qc-oot-monitor, overview, mvp]
updated: 2026-12-05
---

# 00 – Project Overview

> [!info] סטטוס נוכחי
> שלב **Setup / Documentation**. עדיין לא נכתב קוד אפליקציה (application code).
> כל הנתונים בפרויקט **סינתטיים ובדיוניים** (synthetic data only).

## תיאור הפרויקט
**QC-OOT-Monitor** היא אפליקציית Streamlit קטנה למעבדות Quality Control (QC).
האפליקציה מציגה מגמה של תוצאות בדיקה לאורך זמן באמצעות **I-MR control chart**,
ומסמנת תוצאות **OOT** (Out-of-Trend) ו-**OOS** (Out-of-Specification).

## מטרות (Objectives)
- להציג את היסטוריית התוצאות של בדיקה אחת כגרף מגמה ברור.
- לחשב גבולות בקרה (control limits) לפי שיטת I-MR. ראו [[07_Statistical_Methods]].
- לזהות OOS ו-OOT באמצעות **חישובי Python דטרמיניסטיים (deterministic)**. אין AI ואין ML בהחלטה.
- לשמור על פרויקט קטן, שקוף וקל לבדיקה.

## היקף MVP מאושר על-ידי המנחה (Instructor-approved MVP scope)

| פריט | ערך ב-MVP |
|---|---|
| Product | `DEMO-P01` (בדיוני) |
| Test | Purity (%) |
| Data source | Excel סינתטי (`.xlsx`, גיליון `QC_RESULTS`) שמעלים **ידנית** באפליקציה. Spec 96–100 %, ממוצע יעד 98 % |
| Data location | **מחוץ** לתיקיית הפרויקט. אין נתיב runtime קשיח |
| Baseline | ≥ 30 תצפיות, חייב לעבור את ה-baseline acceptance gate (G1–G5) |
| Monitoring | ≥ 1 תצפית |
| Chart | I-MR control chart, גבולות קפואים מה-baseline בלבד |
| Detection | OOT ו-OOS **בלתי תלויים**, single-point rule, חישוב דטרמיניסטי |
| Interface | Streamlit מקומי, ללא refresh אוטומטי |
| Excluded | Priority/ERP, RAG, runtime AI, External APIs, ריבוי מוצרים |

המקורות המחייבים: `CLAUDE.md` (כללים), `PLAN.md` (שלבים), `SPEC.md` (מפרט).

> [!warning] גבולות ההיקף
> כל מה שנמצא מחוץ לטבלה הזו שייך ל-[[08_V2_Backlog]] ולא ייושם ב-MVP.
> כל שינוי בהיקף מתועד ב-[[03_Decision_Log]].

## טכנולוגיות (Tech stack)
Python 3.12 · Streamlit · pandas · NumPy · openpyxl · Plotly · pytest · Ruff
פרטים והסברים נמצאים ב-[[02_Knowledge_Base]].

## מבנה הפרויקט (נכון לעכשיו)
```text
QC-OOT-Monitor/
├── CLAUDE.md             # permanent project rules
├── PLAN.md               # 9 development phases
├── SPEC.md               # functional & technical specification
├── app.py                # Streamlit UI (07)
├── .streamlit/          # config.toml: localhost only, no telemetry (07)
├── src/qc_oot_monitor/   # config, data_loader, validation (04), spc (05), detection (06), charts, analysis (07)
│   └── ui/               # dashboard (08): theme, glossary, view_model, components, sections, CSS, SVG
├── tests/                # pytest tests
├── scripts/              # generate_demo_data.py (Phase 03)
├── docs/                 # Obsidian vault (this folder)
├── .gitignore
├── pyproject.toml        # pytest + Ruff settings
├── README.md
├── requirements.in
├── requirements-dev.in
└── requirements.txt
```

## Checklist – התקדמות הפיתוח (Development progress)
פירוט מלא של כל שלב נמצא ב-[[01_Development_Log]]. המספור הוא של המנחה.

### PHASE 01 – Project setup ✅
- [x] בדיקת סביבת Windows ו-Python פעיל (`.venv`, Python 3.12.15)
- [x] תיקיות `src/`, `tests/`, `scripts/`, `docs/`
- [x] `README.md`, `.gitignore`, `requirements.in`, `requirements-dev.in`, `pyproject.toml`
- [x] `.gitignore` מחריג את `.venv`, caches, `.env`, secrets וכל קובצי Excel (נבדק עם `git check-ignore`)
- [x] Smoke tests: `6 passed`; Ruff: `All checks passed!`
- [ ] סקירה ואישור של המנחה

### PHASE 02 – Documentation & specification ✅
- [x] `CLAUDE.md`, `PLAN.md`, `SPEC.md` בתיקייה הראשית
- [x] [[TEST_PLAN]] – תוכנית בדיקות ו-traceability
- [x] [[08_V2_Backlog]] – ה-backlog היחיד
- [x] Baseline acceptance gate, OOT ו-OOS בלתי תלויים, העלאה ידנית – ראו [[07_Statistical_Methods]]
- [ ] סקירה ואישור של המנחה

### PHASE 03 – Synthetic data generator ✅
- [x] `scripts/generate_demo_data.py` (`--output` חובה, `--overwrite`, seed קבוע)
- [x] `Purity.xlsx` + `Purity_manifest.md` נוצרו ב-`%USERPROFILE%\QC_DATA\DEMO-P01\` (מחוץ ל-repo)
- [x] 35 בדיקות pytest עוברות, כולל OOS only ייעודי ([[06_Test_Results]])
- [ ] סקירה ואישור של המנחה

### שלבים הבאים (לפי `PLAN.md`)
### PHASE 04 – Config, loading & validation ✅
- [x] `config.py`, `data_loader.py`, `validation.py` ב-`src/qc_oot_monitor/`
- [x] טעינה מהזיכרון בלבד; נתיב נדחה; שום דבר לא נכתב לדיסק
- [x] כל השגיאות מוחזרות יחד, עם מספרי שורות ב-Excel (CFG, V01–V11)
- [x] 119 בדיקות pytest עוברות ([[06_Test_Results]])
- [ ] סקירה ואישור של המנחה

### PHASE 05 – SPC calculations & baseline gate ✅
- [x] `spc.py`: נוסחאות I-MR (נפרדות מהמדיניות) ו-gate G1–G5
- [x] גבולות קפואים (`ImrLimits`), שמשוחררים רק כש-gate עבר; בלי מחיקת נקודות ובלי "תיקון" ל-Spec
- [x] `tests/test_statistics.py`: 38 בדיקות עם ערכים שחושבו ביד; סה"כ 158 עוברות ([[06_Test_Results]])
- [ ] סקירה ואישור של המנחה

### PHASE 06 – Independent OOT/OOS detection ✅
- [x] `detection.py`: `i_signal`, `mr_signal`, `oot`, `oos`, category והסבר לכל שורת monitoring
- [x] חריגת MR היא OOT (D-022); אי-שוויון חזק; דיוק מלא בלי epsilon
- [x] `tests/test_detection.py`: 29 בדיקות, כולל כל 8 הצירופים; סה"כ 187 עוברות ([[06_Test_Results]])
- [ ] סקירה ואישור של המנחה

### PHASE 07 – Charts & Streamlit app ✅
- [x] `charts.py`, `analysis.py`, `app.py`, `.streamlit/config.toml`
- [x] באנר SYNTHETIC DATA ONLY, העלאה ידנית + Run analysis, ניקוי תוצאות ישנות, 4 ספירות + סה"כ, שני גרפים, טבלאות
- [x] localhost בלבד, בלי telemetry ובלי ריענון אוטומטי
- [x] 211 בדיקות עוברות; בדיקה ידנית בדפדפן ([[06_Test_Results]])
- [ ] סקירה ואישור של המנחה

### PHASE 08 – Premium UI/UX dashboard ✅
- [x] דשבורד מעבדה: ניווט ל-9 סקציות, כרטיסי KPI לחיצים, התראות עם גבול וחריגה, מילון דו-לשוני
- [x] שדות חריגה מובנים ב-`detection.py` (תוספת בלבד)
- [x] רגרסיה: התוצאות הסטטיסטיות זהות לפני ואחרי (snapshot מ-`60fdf06`)
- [x] 284 בדיקות עוברות; בדיקה ידנית בדפדפן ([[06_Test_Results]])
- [ ] סקירה ואישור של המנחה

### PHASE 08B – Final UI/UX refinement ✅
- [x] מחוון סטטוס, דונאט, זום בגרפים, מסנני I/MR/Spec, View Details מלא, מילון של 18 מונחים, Reduce motion
- [x] רגרסיה על הקובץ האמיתי: זהה בדיוק מלא
- [x] 336 בדיקות עוברות; בדיקה בדפדפן
- [ ] אישור סופי של המשתמשת ושל המנחה
### PHASE 09 – Release review & final documentation 🟡
- [x] README סופי, [[PROJECT_SUMMARY_HE]], [[DEMO_SCRIPT]], נתיבים כלליים
- [x] סריקת אבטחה: אין secrets ואין קובצי Excel במעקב או בהיסטוריה
- [x] 336 בדיקות עוברות
- [x] Fresh install: התקנה נקייה לפי README, 336 בדיקות עוברות
- [ ] הדגמה למנחה ואישורי המנחה
- [x] היסטוריית Git נוקתה ופורסמה ל-repository חדש ופרטי (`main`, `dev`)
- [x] tag `v1.0.0` (אחרי כל הבדיקות)
- [x] UI refresh מדעי (Scientific Premium), אושר ע"י המשתמשת: 347 בדיקות, tag `v1.1.0`
- [ ] פתיחה לציבור (החלטה ידנית של המשתמשת)

## ניווט
- [[01_Development_Log]] – יומן פיתוח לפי שלבים
- [[02_Knowledge_Base]] – מושגים ומונחים
- [[03_Decision_Log]] – החלטות והנימוקים להן
- [[04_Prompts_Library]] – פרומפטים שבהם השתמשנו
- [[05_Errors_and_Solutions]] – שגיאות ופתרונות
- [[06_Test_Results]] – תוצאות בדיקות
- [[07_Statistical_Methods]] – שיטות סטטיסטיות
- [[08_V2_Backlog]] – רעיונות לגרסה הבאה (ה-backlog היחיד)
- [[TEST_PLAN]] – תוכנית בדיקות
