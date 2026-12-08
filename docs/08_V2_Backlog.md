---
title: V2 Backlog
project: QC-OOT-Monitor
tags: [qc-oot-monitor, backlog, v2]
updated: 2026-12-05
---

# 08 – V2 Backlog

> [!important] Single source of truth
> זהו קובץ ה-backlog **היחיד** בפרויקט. אין קובץ `V2_BACKLOG.md` נפרד (ראו [[03_Decision_Log#D-014 – 08_V2_Backlog הוא מקור ה-backlog היחיד]]).

רעיונות לגרסאות הבאות. **אף פריט כאן לא נכלל ב-MVP**, ולא מממשים אותו בלי אישור של המנחה.
חזרה ל-[[00_Project_Overview]] · היקף ה-MVP: [[03_Decision_Log#D-000 – היקף MVP מאושר על-ידי המנחה]].

## נתונים והיקף
- [ ] תמיכה ביותר ממוצר אחד
- [ ] בדיקות נוספות: Assay, Impurities, Water content
- [ ] מסד נתונים (למשל SQLite) במקום העלאת Excel
- [ ] שמירת נתיב קובץ או הגדרות משתמש (ב-MVP: העלאה ידנית בלבד)
- [ ] גבולות Spec שניתן לערוך מתוך הממשק (ב-MVP: קבועים ב-`config.py`)

## אינטגרציות (אסורות ב-MVP)
- [ ] Priority ERP / LIMS
- [ ] RAG או עוזר AI בזמן ריצה, External AI APIs
- [ ] כל External API אחר

## סטטיסטיקה
- [ ] Nelson / Western Electric run rules (ב-MVP: single-point rule בלבד)
- [x] סימון OOT גם לפי חריגה בגרף ה-MR. **מומש כבר ב-MVP** בשלב 06 ([[03_Decision_Log#D-022 – חריגת MR היא OOT; מימוש detection (PHASE 06)]])
- [ ] Process capability: Cpk ו-Ppk
- [ ] EWMA ו-CUSUM charts
- [ ] עדכון baseline מבוקר (re-baselining) עם audit trail
- [ ] אפשרות **ידנית ומתועדת** להחריג נקודות baseline עם הצדקה (ב-MVP: אסור. אין הסרה אוטומטית)

## ממשק ודוחות
- [ ] ייצוא דוח PDF
- [ ] ייצוא טבלת התוצאות ל-Excel
- [ ] התראות (notifications) כשמתגלה OOT או OOS
- [ ] רענון אוטומטי או מעקב אחר קבצים (ב-MVP: אסור)
- [ ] לחיצה ישירה על פרוסה בגרף הדונאט כדי לסנן (Streamlit לא מעביר לחיצה על pie; דורש רכיב מותאם). ב-MVP: כפתורי מקרא (PHASE 08B)

## Compliance ואבטחה
- [ ] User login ו-roles
- [ ] Audit trail
- [ ] Electronic signatures
- [ ] התאמה לעקרונות Data Integrity (ALCOA+)
- [ ] ולידציה של המערכת (CSV/GAMP 5)

## Deployment
- [ ] פריסה לשרת משותף או לענן
- [ ] CI pipeline שמריץ pytest ו-Ruff

> [!note] איך מוסיפים פריט
> מוסיפים checkbox בקטגוריה המתאימה. אם הפריט משנה את היקף ה-MVP, מתעדים החלטה ב-[[03_Decision_Log]].
