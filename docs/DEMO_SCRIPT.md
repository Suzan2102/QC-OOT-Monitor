---
title: Demo Script
project: QC-OOT-Monitor
tags: [qc-oot-monitor, demo, presentation]
updated: 2026-12-08
---

# QC-OOT-Monitor – תסריט הדגמה (Demo Script)

משך מתוכנן: **12–15 דקות**. כל הנתונים סינתטיים.
חזרה ל-[[PROJECT_SUMMARY_HE]] · [[00_Project_Overview]]

## 0. הכנה (לפני ההדגמה)
פקודות Windows CMD. התיקייה `%USERPROFILE%\QC-OOT-Monitor` היא דוגמה; התאימי אותה למיקום הפרויקט.

```cmd
cd /d "%USERPROFILE%\QC-OOT-Monitor"
.venv\Scripts\activate.bat
python -m pytest -q
python -m streamlit run app.py
```

הכיני שלושה קבצים **מחוץ לפרויקט**:

| קובץ | איך מכינים | תוצאה צפויה |
|---|---|---|
| קובץ תקין | `QC_OOT_Demo_Purity.xlsx` (קובץ הייחוס), או `Purity.xlsx` מהמחולל: `python scripts\generate_demo_data.py --output "%USERPROFILE%\QC_DATA\DEMO-P01\Purity.xlsx"` | עובר validation ו-gate |
| קובץ לא תקין | עותק של הקובץ התקין. ב-Excel: בתא `Result` של שורה 2 לכתוב `n/a`, וב-`Product` של שורה 5 לכתוב `DEMO-P02` | 2 שגיאות עם מספרי שורות |
| baseline לא יציב | עותק נוסף. ב-Excel: לשנות תוצאת baseline אחת (למשל שורה 11) ל-`95.5` | "Monitoring blocked" |

> [!tip] סגרי את הקבצים ב-Excel לפני ההעלאה. לעולם אל תעלי נתונים אמיתיים.

## 1. פתיחה (1 דקה)
**מה להראות:** ה-Overview בלי קובץ: ההודעה "Educational QC laboratory prototype — synthetic data only.", ה-Hero (איור קווי של מעבדה) ו-"Getting started".
**מה לומר:** "זו אפליקציה מקומית שמנטרת תוצאות Purity של מוצר בדיוני אחד. היא מחשבת גבולות בקרה מ-baseline, מקפיאה אותם, ובודקת כל תוצאה חדשה מול גבולות הבקרה ומול המפרט, בנפרד. בלי AI ובלי רשת."

## 2. העלאה וניתוח (1–2 דקות)
1. בסרגל הצד: **Upload** → הקובץ התקין.
2. להראות שעדיין **לא** בוצע ניתוח (כפתור Run analysis פעיל, אין תוצאות).
3. ללחוץ **Run analysis**.

**מה לומר:** "הקובץ נקרא בזיכרון בלבד ולא נשמר. הניתוח רץ רק כשאני לוחצת."

## 3. Overview (2 דקות)
**צפוי עם `QC_OOT_Demo_Purity.xlsx`:** מחוון "SPECIFICATION DEVIATION — INVESTIGATION REQUIRED"; KPI ‏14 / 5 / 0 / 1 / 20; דונאט 70.0 %.
(עם `Purity.xlsx` מהמחולל: 12 / 7 / 0 / 1.)

**מה לומר:** "המחוון נגזר רק מהסיווגים. אחוז ה-Normal אינו Cpk ואינו החלטת שחרור."
**פעולה:** ללחוץ **View results** בכרטיס "OOT only" → מעבר למרכז החקירה עם 5 תוצאות.

## 4. Baseline & Control Limits (1–2 דקות)
**צפוי:** G1–G5 ‏PASS; ‏CL 98.004, ‏LCL_I 97.696, ‏UCL_I 98.311, ‏MR-bar 0.116, ‏UCL_MR 0.377, ‏n = 30.
**מה לומר:** "הגבולות מחושבים רק מה-baseline ונשארים קבועים. אם תנאי נכשל, ה-monitoring נחסם ואף נקודה לא נמחקת אוטומטית." להצביע על ⓘ ליד UCL להסבר דו-לשוני.

## 5. Individuals Chart (2 דקות)
1. להראות את ההצללה baseline/monitoring, את הערכים ליד הקווים, ואת הטבעות "MR only".
2. **Zoom to control limits** → אזהרה על נקודה מחוץ לתצוגה (SYN-045). **Reset zoom**.
3. ללחוץ על הנקודה האדומה → כרטיס פרטים.

**מה לומר:** "טבעת MR only נמצאת בתוך גבולות ה-I. היא OOT בגלל קפיצה מהתוצאה הקודמת. הזום רק משנה את התצוגה; אף נקודה לא נמחקת."

## 6. Moving Range Chart (1–2 דקות)
לעבור עם העכבר על SYN-046: Previous SYN-045 = 95.700, Current 98.020, MR = 2.320 pp, מעל UCL_MR.
**מה לומר:** "תוצאה יכולה להיות בתוך המפרט ועדיין לקבל אות MR, כי הקפיצה עצמה חריגה לתהליך."

## 7. Deviation Investigation ו-View Details (2–3 דקות)
1. מסננים: **MR signal = Yes** (6 תוצאות), אחר כך **Clear filters**.
2. **View details** של SYN-045: מידע, סרגל מיקום (95.7 משמאל ל-LSL), שלוש הערכות, השוואת MR, צעדי חקירה לימודיים.

**מה לומר:** "צעדי החקירה הם הנחיה לימודית. המערכת לא קובעת סיבת שורש ולא ממליצה על שחרור, פסילה או בדיקה חוזרת."

## 8. קובץ לא תקין (1 דקה)
להעלות את הקובץ הלא תקין → התוצאות הקודמות נמחקות מיד → **Run analysis** → ב-Data Upload: ‏`V07` שורה 2 ו-`V08` שורה 5. אין גרפים.

## 9. baseline לא יציב (1 דקה)
להעלות את הקובץ עם 95.5 → **Run analysis** → "Monitoring blocked" (G2, G4, G5) ו-Sample_ID; גרף baseline בלבד.

## 10. סיום (1 דקה)
- Knowledge Center: "גבולות בקרה ≠ גבולות מפרט", ו-5 העקרונות.
- About: היקף, פרטיות, ארכיטקטורה.
- לעצור: **Ctrl+C** ב-CMD.

## שאלות צפויות
| שאלה | תשובה קצרה |
|---|---|
| למה 2.66 ו-3.267? | ⁦2.66 = 3/d₂⁩ ו-⁦3.267 = D₄⁩ עבור טווח נע של 2 תצפיות |
| למה חריגת MR היא OOT? | החלטה D-022; שלושת הדגלים נשמרים בנפרד כך שהסיבה תמיד גלויה |
| למה אין Nelson rules? | מחוץ להיקף ה-MVP; ב-[[08_V2_Backlog]] |
| איפה הנתונים נשמרים? | בשום מקום. הקובץ נקרא בזיכרון בלבד |
