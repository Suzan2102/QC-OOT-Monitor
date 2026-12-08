---
title: Prompts Library
project: QC-OOT-Monitor
tags: [qc-oot-monitor, prompts, ai-assistant]
updated: 2026-12-05
---

# 04 – Prompts Library

ספריית הפרומפטים שנשלחו לעוזר ה-AI (Claude Code) בזמן הפיתוח, ומה יצא מכל אחד מהם.
חזרה ל-[[00_Project_Overview]] · יומן: [[01_Development_Log]].

> [!tip] עקרונות לפרומפט טוב
> - להגדיר מה **כן** לעשות ומה **לא** לעשות. למשל: לא לגשת ל-`.env`, לא לבצע commit.
> - לבקש בדיקה לפני שינוי. למשל: "Check whether X exists".
> - לשמור על היקף ה-MVP.
> - לבקש הסבר בעברית ולשמור על מונחים באנגלית.

---

## P-001 – יצירת קבצי dependencies
- **Phase:** [[01_Development_Log#01.B – Dependency files]]
- **Prompt (summary):** הפקודה `pip install -r requirements.in` נכשלה. צור את `requirements.in` (streamlit, pandas, numpy, openpyxl, plotly) ואת `requirements-dev.in` (pytest, ruff). בדוק קודם אם `requirements.txt` קיים. אל תיגש ל-`.env`.
- **Result:** נוצרו שני הקבצים. `requirements.txt` לא היה קיים באותו רגע.

## P-002 – יצירת README.md
- **Phase:** [[01_Development_Log#01.C – README.md]]
- **Prompt (summary):** צור `README.md` עם: תיאור, מטרות, היקף MVP (DEMO-P01, Purity %), נתונים סינתטיים מחוץ לפרויקט, I-MR, OOS/OOT דטרמיניסטי, טכנולוגיות, התקנה ב-CMD ו-Future development. בלי קוד אפליקציה ובלי commit.
- **Result:** נוצר `README.md`.

## P-003 – מבנה תיעוד Obsidian
- **Phase:** [[01_Development_Log#01.D – Obsidian documentation]]
- **Prompt (summary):** צור את `docs/` עם הקבצים 00–08 בעברית, עם wiki links, checklists ותבניות. הוסף `.obsidian/` ל-`.gitignore`. אל תמציא תוצאות. בלי קוד אפליקציה ובלי commit.
- **Result:** נוצרו 9 קבצי תיעוד, ו-`.gitignore` עודכן.

## P-004 – PHASE 01: Project setup
- **Phase:** [[01_Development_Log#PHASE 01 – Project setup (Windows environment & structure)]]
- **Prompt (summary):** פעל כ-senior Python developer וכמנחה סבלני. כבד את היקף ה-MVP. קרא את CLAUDE.md, PLAN.md ו-SPEC.md אם הם קיימים. בדוק את ה-branch וה-status. הצג תוכנית בעברית וחכה לאישור. צור את `src`, `tests`, `scripts` ו-`docs`, `README`, `.gitignore` וקבצי `requirements`. בלי לוגיקה ובלי commit. בסוף דווח על קבצים, בדיקות, בעיות פתוחות ובדיקה ידנית.
- **Constraints:** אין נתוני חברה, Priority, RAG, runtime AI, external APIs, ריבוי מוצרים או auto-refresh.
- **Result:** התוכנית הוצגה ואושרה ("Approved. Implement Phase 01 only."). המבנה הושלם, ו-pytest ו-Ruff עברו.
- **Lessons learned:** תבנית של "plan → approval → implement → report → stop" שומרת על שליטה בהיקף.

## P-005 – יצירת CLAUDE.md, PLAN.md, SPEC.md (טיוטה ראשונה)
- **Phase:** [[01_Development_Log#PHASE 02 – Documentation & specification]]
- **Prompt (summary):** חפש את CLAUDE.md, PLAN.md ו-SPEC.md. אם הם לא קיימים, צור אותם: 9 שלבים, DEMO-P01, Purity, Excel חיצוני, ≥ 30 baseline, I-MR, גבולות קבועים, OOT ו-OOS בלתי תלויים.
- **Result:** החיפוש לא מצא אף אחד מהקבצים, ולכן הם נוצרו. ההודעה הבאה (P-006) הגיעה באמצע העבודה ועצרה אותה.

## P-006 – PHASE 02 (הגדרה מלאה) + הבהרות
- **Phase:** [[01_Development_Log#PHASE 02 – Documentation & specification]]
- **Prompt (summary):** צור CLAUDE.md, PLAN.md, SPEC.md, docs/TEST_PLAN.md ו-docs/V2_BACKLOG.md. כלול פרטיות, ארכיטקטורה, schema, I-MR, OOT ו-OOS בלתי תלויים, baseline stability gate, העלאה ידנית ו-acceptance criteria. נתיב פלט רק ב-generator. מודולים: config, data_loader, validation, spc, detection, charts, app.
- **Clarifications after the plan:** (1) אין `V2_BACKLOG.md`, ו-`08_V2_Backlog.md` הוא המקור היחיד. (2) הגדרת ה-gate: G1–G5, חסימת monitoring, אין הסרה אוטומטית, גבולות קפואים, single-point rule.
- **Result:** ראו [[01_Development_Log#PHASE 02 – Documentation & specification]].
- **Lessons learned:** הודעה חדשה שמגיעה באמצע עבודה עלולה לסתור את הקודמת. עדיף לעצור, להשוות ולהציג תוכנית מעודכנת לפני שממשיכים.

## P-007 – אימות read-only סופי של PHASE 02
- **Prompt (summary):** קרא את CLAUDE, PLAN, SPEC, README ו-Obsidian. בדוק עקביות מול היקף ה-MVP (14 קריטריונים). הצג טבלת PASS/FAIL בעברית. אל תשנה קבצים.
- **Result:** 2 FAIL (A: OOS only בתרחיש `valid`; B: README), 2 הערות (C: מסמכים 00 ו-D-004; D: קובץ משובש).
- **Lessons learned:** אימות read-only מוצא סתירות **לוגיות**, לא רק טקסטואליות. כאן התגלה צירוף שלא יכול להתקבל בנתונים.

## P-008 – תיקון ממצאי האימות
- **Prompt (summary):** A: לא לשנות פרמטרים, לכסות OOS only ב-unit tests. B ו-C: תיקוני תיעוד בלבד. D: לזהות את הסיבה, לתקן בבטחה ולאמת. אחר כך אימות חוזר מלא, pytest ו-Ruff, ועדכון התיעוד.
- **Result:** ראו [[01_Development_Log#02.V – אימות סופי ותיקונים]].

## P-009 – PHASE 03: Synthetic data generator
- **Phase:** [[01_Development_Log#PHASE 03 – Synthetic data generator]]
- **Prompt (summary):** צור את `scripts/generate_demo_data.py` עם `--output` חובה, seed קבוע, גיליון `QC_RESULTS` ועמודות Sample_ID, Date, Product, Test, Result, Phase. Spec 96–100, ממוצע 98, 30 baseline ו-20 monitoring. אמת את ה-baseline לפני שמקבלים אותו. כלול תרחישים: נורמלי, I גבוה ו-I נמוך בתוך ה-Spec, מתחת ל-LSL, MR בלבד. ערכים 0–100. Manifest ב-Markdown. לא לדרוס בלי אישור. בלי UI.
- **Additional requirements (באמצע העבודה):** CMD ולא PowerShell. מיקום הקובץ `%USERPROFILE%\QC_DATA\DEMO-P01\Purity.xlsx`. OOS only ב-unit tests. להריץ את ה-generator בפועל ולוודא שהקובץ קיים. פקודות CMD.
- **Clarification:** "Approved". לפי ההמלצות: עדכון SPEC, ויתור על `unstable_baseline`, SD 0.3, עבודה על `main`.
- **Result:** ראו [[01_Development_Log#PHASE 03 – Synthetic data generator]].
- **Lessons learned:** הגדרת שלב מפורטת יכולה לסתור את SPEC שנכתב קודם. כדאי להציג את הסתירות בטבלה ולעדכן את המסמכים **באותו שלב**, כדי שהם לא יתיישנו.

## P-010 – PHASE 04: Config, loading & validation
- **Phase:** [[01_Development_Log#PHASE 04 – Configuration, loading & validation]]
- **Prompt (summary):** ממש `config.py`, `data_loader.py`, `validation.py`. קריאה מ-file-like object, גיליון `QC_RESULTS`. בדיקה של: עמודות מדויקות, קלט לא ריק, IDs ייחודיים, תאריכים תקינים, ייחודיים ובסדר כרונולוגי, Result סופי 0–100, DEMO-P01 ו-Purity, ערכי Phase, ≥ 30 baseline ו-≥ 1 monitoring, baseline לפני monitoring. דחייה של קבצים פגומים, תאריכים כפולים, ערכים חסרים, הגדרת Spec לא תקינה וסדר עמום. בלי מיון, השלמה או מחיקה. לא לכתוב לדיסק. בדיקות עם Excel בזיכרון. בלי SPC ובלי UI.
- **Clarification:** "Approved" לפי ההמלצות: `baseline`/`monitoring` באותיות קטנות, קבצים ב-`src/qc_oot_monitor/`, branch `phase/04-loading-validation`.
- **Result:** ראו [[01_Development_Log#PHASE 04 – Configuration, loading & validation]].
- **Lessons learned:** בדיקה שמכניסה כמה שגיאות יחד (T-VAL-13) מצאה המרה שקטה של pandas. בדיקה על הקובץ האמיתי מצאה שהוא נערך ידנית. שווה לבדוק גם את "הדרך המאושרת" וגם את הקובץ שבאמת קיים.

## P-011 – PHASE 05: SPC calculations & baseline gate
- **Phase:** [[01_Development_Log#PHASE 05 – SPC calculations & baseline gate]]
- **Prompt (summary):** ממש `spc.py` עם פונקציות pure ו-typed: ממוצע, MR עוקבים, $\overline{MR}$ בלי ה-MR הראשון, גבולות I ו-MR. ה-MR הראשון של ה-monitoring מול ה-baseline האחרון. להקפיא גבולות לפני ה-monitoring. לחסום ניתוח כשיש OOS ב-baseline, אותות I/MR, $\overline{MR}=0$ או מעט נתונים. בלי מחיקת נקודות ובלי "תיקון" ל-Spec. דיוק מלא, עיגול רק לתצוגה. בדיקות עם ערכי ייחוס שחושבו ביד, והוכחה שה-monitoring לא משנה גבולות. להפריד נוסחה ממדיניות. הקובץ `tests/test_statistics.py`.
- **Result:** ראו [[01_Development_Log#PHASE 05 – SPC calculations & baseline gate]].
- **Lessons learned:** הרצה של הקוד על הקובץ האמיתי **בקונסול** מצאה בעיה שהבדיקות לא מצאו (תווים מיוחדים). כדאי לבדוק גם איך התוצאה **מוצגת**, לא רק אם היא נכונה.

## P-012 – PHASE 06: Independent OOT/OOS detection
- **Phase:** [[01_Development_Log#PHASE 06 – Independent OOT and OOS detection]]
- **Prompt (summary):** ממש `detection.py` לשורות monitoring בלבד: `i_signal` (מחוץ לגבולות I), `mr_signal` (MR מעל UCL_MR), `oot = i OR mr`, `oos` (מחוץ ל-Spec). קטגוריות NORMAL, OOT, OOS, OOT_AND_OOS. הסברים דטרמיניסטיים עם הגבול וההפרש. שוויון אינו חריגה; לתעד את טיפול הדיוק. לבדוק את כל 8 הצירופים, שוויון, MR בלבד וצירופים. לציין ש-OOS בלבד לא מופיע ב-demo. בלי Nelson, חלונות נעים, AI או החלטות איכות.
- **Clarification:** "Approved": חריגת MR היא OOT (D-022), branch מ-`phase/05-spc-gate`, לא לגעת ב-`.gitignore`.
- **Result:** ראו [[01_Development_Log#PHASE 06 – Independent OOT and OOS detection]].
- **Lessons learned:** כשהגדרת שלב סותרת את ה-SPEC, כדאי להציג את **ההשפעה על הנתונים בפועל** (אילו שורות ישנו סיווג) לפני ההחלטה.

## P-013 – PHASE 07: Charts & Streamlit app
- **Phase:** [[01_Development_Log#PHASE 07 – Charts & Streamlit app]]
- **Prompt (summary):** ממש `app.py` ו-`charts.py`. באנר קבוע SYNTHETIC DATA ONLY, DEMO-P01 / Purity (%) קבועים. `st.file_uploader` ל-xlsx מכל תיקייה וכפתור Run Analysis. קריאה בזיכרון, בלי שמירה. שגיאות validation וניקוי תוצאות ישנות. 4 ספירות + סה"כ, שני גרפי I-MR עם גבולות קפואים והפרדה, Spec רק בגרף I, tooltips, טבלאות תוצאות וחריגות. צבעים ירוק/ענבר/אדום עם תוויות. שימוש חוזר במודולים. `config.toml` מקומי בלי telemetry. בלי APIs, DB, deployment או ריענון. להסביר הפעלה ועצירה.
- **Clarification:** "Approved": איחוד 07+08, `sys.path` ל-`src`, `analysis.py`, branch מ-`phase/06-detection`.
- **Result:** ראו [[01_Development_Log#PHASE 07 – Charts & Streamlit app]].
- **Lessons learned:** בדיקה בדפדפן מצאה שני דברים שהבדיקות האוטומטיות לא מצאו (tooltip ארוך, מספרים ארוכים בהודעות). בממשק כדאי תמיד להסתכל בעיניים.

## P-014 – PHASE 08: Premium UI/UX upgrade
- **Phase:** [[01_Development_Log#PHASE 08 – Premium UI/UX dashboard]]
- **Prompt (summary):** להפוך את האפליקציה לדשבורד מעבדה מקצועי: צבעי navy/teal, כרטיסים, אנימציות עדינות, לוגו הארגון מקומי (או placeholder), KPI לחיצים, התראות עם גבול וחריגה, מילון EN/HE, Knowledge Center, גרפים עם בחירת נקודות, מרכז חקירת חריגות, ניווט ב-9 סקציות. לשמור על כל החישובים. להציג תוכנית ולחכות.
- **Approval (P-014b):** אישור עם דרישות חובה, כולל ערכי רגרסיה: 30/20, 14/5/0/1, CL 98.004, LCL_I 97.696, UCL_I 98.311, MR-bar 0.116, UCL_MR 0.377.
- **Result:** ראו [[01_Development_Log#PHASE 08 – Premium UI/UX dashboard]].
- **Lessons learned:** (1) ערכי ייחוס שלא מתאימים לנתונים הם סימן לבדוק **איזה קובץ** משמש, לפני שמשנים קוד. (2) "snapshot לפני שינוי" הוא הדרך הפשוטה להוכיח שהעיצוב לא שינה חישובים. (3) עיצוב חייבים לבדוק בדפדפן: 3 בעיות נמצאו רק שם.

## P-015 – PHASE 08B: Final professional UI/UX refinement
- **Phase:** [[01_Development_Log#PHASE 08B – Final professional UI/UX refinement]]
- **Prompt (summary):** ליטוש בלי לבנות מחדש: דונאט ומחוון סטטוס ב-Overview; התראות עם סטטוס I/MR/Spec, כיוון וגודל; גרף I עם קו, הצללה, ערכים ליד הקווים, הבחנה בין סוגי אותות וזום; גרף MR עם tooltip קודם/נוכחי וזום; מסנני אותות ו-Clear filters; View Details עם סרגל מיקום, ראיות וצעדי חקירה לימודיים; Knowledge Center עם 18 מונחים; Reduce motion; רגרסיה מלאה מול `QC_OOT_Demo_Purity.xlsx`.
- **Clarification:** "Approved. Phase 08 has been committed" → branch `phase/08b-ui-refinement`.
- **Result:** ראו [[01_Development_Log#PHASE 08B – Final professional UI/UX refinement]].
- **Lessons learned:** (1) בדיקה ש"ערכי הייחוס לא כתובים בקוד" מצאה מספר בתוך docstring. (2) כדאי לבדוק מגבלה טכנית (לחיצה על pie) בדפדפן ולהסיר קוד שלא עובד, במקום להשאיר כפתור דקורטיבי.

## P-016 – PHASE 09: Release review
- **Phase:** [[01_Development_Log#PHASE 09 – Release review and final documentation]]
- **Prompt (summary):** סקירת המאגר מול מגבלות המנחה; README מלא; `PROJECT_SUMMARY_HE.md` ו-`DEMO_SCRIPT.md`; V2 בנפרד; סריקת קבצים והיסטוריה ל-secrets, מידע אמיתי וקובצי Excel; בדיקות סופיות; דיווח כן על חסמים.
- **Follow-ups:** (1) החלפת שם המוצר האמיתי בתיעוד לפני commit 08B; (2) ביקורת אבטחה read-only לפני פרסום; (3) "Part A + Part B": השלמת שלב 09, וחקירת פרטיות של ההיסטוריה בלי לשכתב אותה.
- **Result:** ראו [[01_Development_Log#PHASE 09 – Release review and final documentation]].
- **Lessons learned:** מידע שנכנס ל-commit נשאר בהיסטוריה גם אחרי שהוא נמחק מהקובץ. כדאי לסרוק לפני ה-push הראשון, לא אחריו.

---

## P-017 – Final release process
- **Phase:** [[01_Development_Log#PHASE 09 – Release review and final documentation]]
- **Prompt (summary):** לתקן את הוראות Python 3.12 ב-README, לאמת בהתקנה נקייה, להריץ 336 בדיקות, Ruff ו-`pip check`, להשלים תיעוד, לבצע commit ו-push רגיל ל-`main` ו-`dev`, ביקורת פרטיות מלאה, ליצור ולדחוף tag `v1.0.0` רק אחרי שכל הבדיקות עוברות, ולהכין קישור הגשה ותוכנית ניקוי. בלי force, בלי מחיקות ובלי שינוי נראות.
- **Result:** ראו [[01_Development_Log#PHASE 09 – Release review and final documentation]].
- **Lessons learned:** התקנה "נקייה" צריכה PATH נקי: בסשן עבודה `python` הצביע על סביבה ישנה, וזה היה מסתיר את בעיית הגרסה.

---

## P-018 – Scientific Premium UI ו-release `v1.1.0`
- **Phase:** [[01_Development_Log#UI refresh – Scientific premium (branch `ui/scientific-premium`, 2026-12-08)]]
- **Prompt (summary):** שדרוג ויזואלי מדעי: hero של מעבדה, אייקונים קוויים דקים, רקע מולקולרי עדין, כרטיסים וכותרות מלוטשים ולוגו placeholder ניטרלי. בלי שינוי בפונקציונליות ובסטטיסטיקה, SVG/CSS מקומי בלבד. אחרי אישור העיצוב: לוודא ש-336 הבדיקות נשמרות, Ruff, `pip check`, חישובים ללא שינוי, נכסים מקומיים ונקיים, ביקורת פרטיות, merge ל-`dev` ול-`main`, push רגיל ו-tag `v1.1.0`, תוך שמירה על `v1.0.0`.
- **Result:** ראו [[06_Test_Results#Release v1.1.0]].
- **Lessons learned:** `st.html` מסיר `<svg>` inline. רק בדיקה בדפדפן גילתה את זה, כי בדיקות AppTest רואות את ה-HTML לפני הסינון. ראו [[05_Errors_and_Solutions#E-011 – `st.html` מסיר SVG inline]].

---

## תבנית לפרומפט חדש (Prompt template)
```markdown
## P-XXX – <title>
- **Phase:** [[01_Development_Log#Phase N – ...]]
- **Prompt (summary):**
- **Constraints:** (no .env, no commit, MVP only...)
- **Result:**
- **Lessons learned:**
```
