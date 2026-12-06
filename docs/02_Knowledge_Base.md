---
title: Knowledge Base
project: QC-OOT-Monitor
tags: [qc-oot-monitor, knowledge-base, glossary]
updated: 2026-12-05
---

# 02 – Knowledge Base

מושגים מקצועיים בפרויקט. ההסברים בעברית, והמונחים נשארים באנגלית.
חזרה ל-[[00_Project_Overview]].

## מושגי איכות (QC concepts)

| מונח | הסבר |
|---|---|
| **QC (Quality Control)** | בקרת איכות: בדיקות מעבדה שמוודאות שהמוצר עומד בדרישות. |
| **Specification (Spec)** | גבולות קבילות מוגדרים מראש, LSL ו-USL. תוצאה מחוץ להם נחשבת OOS. |
| **OOS – Out-of-Specification** | תוצאה מחוץ לגבולות ה-Specification. |
| **OOT – Out-of-Trend** | תוצאה שחורגת מהמגמה הסטטיסטית הצפויה. ב-MVP: מחוץ לגבולות ה-I הקפואים, **או** שה-MR שלה מעל UCL_MR (D-022). נבדק **בנפרד** מ-OOS, ולכן תוצאה יכולה להיות OOT ו-OOS גם יחד. |
| **Baseline** | תקופת הייחוס: לפחות 30 תוצאות שמהן מחושבים גבולות הבקרה. |
| **Monitoring** | תוצאות חדשות שמושוות לגבולות שהוקפאו. |
| **Baseline acceptance gate** | 5 תנאים (G1–G5) שה-baseline חייב לעמוד בהם. אם אחד נכשל, ה-monitoring חסום. ראו [[07_Statistical_Methods]]. |
| **Frozen limits** | גבולות בקרה שחושבו פעם אחת מה-baseline ולא משתנים. |
| **Single-point rule** | נקודה אחת מחוץ לגבולות מספיקה כדי לסמן אותה. ב-MVP אין run rules. |
| **Batch / Lot** | אצווה: יחידת ייצור אחת שנבדקת. |
| **Purity (%)** | אחוז הטוהר של החומר. זו הבדיקה היחידה ב-MVP. |
| **Synthetic data** | נתונים מומצאים שנוצרו לצורכי פיתוח. אין בהם מידע אמיתי. |
| **Fixture** | סט נתוני בדיקה קבוע וידוע מראש. כאן: `Purity.xlsx`. |
| **Manifest** | קובץ שמתאר את ה-fixture ואת **התוצאות הצפויות** (`Purity_manifest.md`). מחזיק את "התשובות" מחוץ לקובץ הקלט. |
| **Random seed** | מספר שמאתחל את מחולל המספרים האקראיים. אותו seed נותן תמיד אותם מספרים, ולכן התוצאה ניתנת לשחזור (reproducible). |
| **Oracle (test oracle)** | חישוב עצמאי שקובע מה התוצאה הנכונה, ומולו בודקים את הקוד. ראו [[03_Decision_Log#D-019 – Oracle עצמאי בתוך ה-generator]]. |
| **MR carry-over** | קפיצה בנקודה אחת יוצרת אות MR גם בשורה הבאה, כשהתהליך חוזר לרמה הרגילה. |
| **Validation** | בדיקה שהקובץ תקין (מבנה ותוכן) לפני כל חישוב. מחזירה **את כל** השגיאות יחד. |
| **In-memory file / BytesIO** | קובץ שנמצא רק בזיכרון של המחשב ולא נשמר בדיסק. כך האפליקציה מקבלת את ההעלאה. |
| **File-like object** | אובייקט שאפשר לקרוא ממנו כמו מקובץ (`read()`), למשל ה-`UploadedFile` של Streamlit. |
| **Exception** | שגיאה שהקוד "זורק" ועוצרת את הפעולה. כאן `DataLoadError` כשאי אפשר לקרוא את הקובץ בכלל. |
| **Silent conversion** | שינוי נתונים בלי להודיע, למשל טקסט `n/a` שהופך לערך חסר. אסור בפרויקט. |
| **Pure function** | פונקציה שהתוצאה שלה תלויה רק בקלט, ושלא משנה שום דבר מחוץ לה. אותו קלט נותן תמיד אותה תוצאה. |
| **Frozen dataclass** | אובייקט ש"ננעל" אחרי שנוצר. כאן `ImrLimits`: אי אפשר לשנות את הגבולות אחרי החישוב. |
| **Formula vs. policy** | נוסחה = חשבון בלבד (`compute_imr_limits`). מדיניות = כללים שמחליטים אם מותר להשתמש בתוצאה (G1–G5, מינימום 30). |
| **Clamping** | "חיתוך" ערך לטווח מסוים. אסור לעשות את זה לגבולות הבקרה, למשל להוריד UCL ל-USL. |
| **Hand-calculated reference** | ערך צפוי שחושב ביד (או במחשבון), ולא בקוד שנבדק. |
| **i_signal / mr_signal** | הדגלים הבסיסיים של OOT: חריגה בגרף ה-I, וחריגה בגרף ה-MR. `oot` = אחד מהם לפחות. |
| **Category** | סיכום של שני הדגלים העצמאיים: `NORMAL`, `OOT`, `OOS`, `OOT_AND_OOS`. |
| **Floating-point precision** | המחשב שומר מספרים בבסיס 2, ולכן 98.69 − 97.34 יוצא 1.3499999999999943. בפרויקט משווים בדיוק המלא ומעגלים רק בתצוגה. |
| **Epsilon (tolerance)** | סף סובלנות קטן להשוואת מספרים. בפרויקט **לא** משתמשים בו, כדי שהכלל יהיה פשוט ושקוף. |
| **localhost / 127.0.0.1** | הכתובת של המחשב עצמו. שרת שמאזין לה לא נגיש ממחשבים אחרים ברשת. |
| **Telemetry** | שליחת נתוני שימוש ליצרן התוכנה. ב-Streamlit כובה (`gatherUsageStats = false`). |
| **Session state** | הזיכרון של Streamlit בין לחיצות של אותו משתמש. כאן נשמרת תוצאת הניתוח האחרונה, ונמחקת כשהקובץ משתנה. |
| **Stale results** | תוצאות ישנות שכבר לא שייכות לקובץ שמוצג. האפליקציה מוחקת אותן. |
| **Tooltip / hover** | חלונית קטנה שמופיעה כשמעבירים את העכבר על נקודה בגרף. |
| **AppTest** | כלי של Streamlit שמריץ את האפליקציה בתוך pytest, בלי דפדפן. |
| **SHA-256** | "טביעת אצבע" של קובץ. אם הקובץ משתנה, גם הטביעה משתנה. משמשת לזהות שהועלה קובץ אחר. |
| **Exit code / ERRORLEVEL** | הקוד שתוכנה מחזירה בסיום: 0 = הצלחה, ערך אחר = כשלון. ב-CMD רואים אותו עם `echo %ERRORLEVEL%`. |

## מושגים סטטיסטיים (Statistical concepts)
פירוט מלא ב-[[07_Statistical_Methods]].

| מונח | הסבר |
|---|---|
| **SPC – Statistical Process Control** | בקרת תהליך באמצעות סטטיסטיקה. |
| **I-MR chart** | זוג גרפים: Individuals (ערכים בודדים) ו-Moving Range (הפרש בין תוצאות עוקבות). |
| **CL / UCL / LCL** | Center Line, Upper Control Limit ו-Lower Control Limit. |
| **Control limits ≠ Spec limits** | גבולות בקרה מחושבים מהנתונים. גבולות Spec נקבעים מראש. |
| **Deterministic calculation** | אותו קלט נותן תמיד אותו פלט. אין אקראיות ואין מודל AI. |

## כלים (Tools)

| כלי | תפקיד בפרויקט |
|---|---|
| **Python 3.12** | שפת הפיתוח |
| **venv (`.venv`)** | סביבה וירטואלית מבודדת לכל פרויקט |
| **pip** | התקנת חבילות |
| **Streamlit** | ממשק Web מקומי |
| **pandas** | טבלאות נתונים (DataFrame) |
| **NumPy** | חישובים נומריים |
| **openpyxl** | קריאת קבצי `.xlsx` (pandas משתמש בה ברקע) |
| **Plotly** | גרפים אינטראקטיביים |
| **pytest** | Unit tests. תוצאות יירשמו ב-[[06_Test_Results]] |
| **Ruff** | Linter ו-formatter |
| **Git** | ניהול גרסאות |
| **Obsidian** | ניהול התיעוד שבתיקייה `docs/` |

## קבצי Dependencies
- `requirements.in` – runtime dependencies, בלי גרסאות.
- `requirements-dev.in` – כלי פיתוח (pytest, ruff).
- `requirements.txt` – גרסאות נעולות (pinned) לשחזור מדויק של הסביבה.

## Obsidian – תחביר שימושי
- `[[File_Name]]` – קישור פנימי (wiki link)
- `[[File_Name#Heading]]` – קישור לכותרת מסוימת בקובץ
- `- [ ]` / `- [x]` – checklist
- `> [!note]`, `> [!warning]` – Callouts
- Frontmatter (`---` בראש הקובץ) – מאפיינים ו-tags
