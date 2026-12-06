---
title: Statistical Methods
project: QC-OOT-Monitor
tags: [qc-oot-monitor, statistics, spc, i-mr]
updated: 2026-12-05
---

# 07 – Statistical Methods

השיטות הסטטיסטיות ב-MVP. כל החישובים **דטרמיניסטיים** ונעשים ב-Python, עם pandas ו-NumPy.
המקור המחייב הוא `SPEC.md` (§6–8). בדיקות: [[TEST_PLAN]] · מונחים: [[02_Knowledge_Base]] · חזרה ל-[[00_Project_Overview]].

> [!info] טרם מומש
> המסמך מתאר את השיטה המתוכננת. הקוד ייכתב בשלבים PHASE 05 ו-PHASE 06.

## 1. זרימת העבודה (Flow)
1. **Validation:** בדיקת מבנה הקובץ.
2. **Baseline acceptance gate:** ה-baseline מאושר רק אם כל התנאים G1–G5 מתקיימים.
3. **Frozen limits:** חישוב גבולות I-MR מה-baseline בלבד, והקפאה שלהם.
4. **Detection:** בדיקה של כל תצפית monitoring. OOT ו-OOS נבדקים באופן **בלתי תלוי**.

אם ה-gate נכשל, **ה-monitoring חסום** ושלב 4 לא מתבצע.

## 2. נוסחאות I-MR (baseline בלבד)
עבור תוצאות baseline $x_1 \dots x_n$, כאשר $n \ge 30$:

$$MR_i = |x_i - x_{i-1}|, \quad i = 2, \dots, n$$
$$\bar{x} = \frac{1}{n}\sum x_i \qquad \overline{MR} = \frac{1}{n-1}\sum_{i=2}^{n} MR_i$$

| Chart | CL | UCL | LCL |
|---|---|---|---|
| I | $\bar{x}$ | $\bar{x} + 2.66\,\overline{MR}$ | $\bar{x} - 2.66\,\overline{MR}$ |
| MR | $\overline{MR}$ | $3.267\,\overline{MR}$ | $0$ |

> [!note] מאיפה מגיעים המקדמים?
> $2.66 = 3/d_2$, כאשר $d_2 = 1.128$ עבור moving range של 2 תצפיות. לכן $\overline{MR}/d_2$ הוא אומדן ל-σ, והגבולות הם בערך ±3σ.
> $3.267 = D_4$ עבור $n=2$.

### 2a. הנחות המימוש (PHASE 05, `spc.py`)
1. **הנתונים כבר עברו validation** (PHASE 04): הם בסדר כרונולוגי, וה-baseline לפני ה-monitoring. `spc.py` **לא ממיין**.
2. **ל-MR הראשון אין ערך:** לנקודה הראשונה אין נקודה קודמת. לכן יש $n-1$ ערכי MR, ו-$\overline{MR}$ מחולק ב-$n-1$ ולא ב-$n$.
3. **המקדמים מדויקים כפי שהם ב-SPEC:** 2.66 ו-3.267. לא מחשבים $3/1.128 = 2.6596…$.
4. **דיוק מלא:** אין עיגול בחישוב. העיגול (3 ספרות, `DISPLAY_DECIMALS`) נעשה רק בתצוגה.
5. **אין "תיקון" של גבולות:** אם $UCL_I > USL$, או אפילו מעל 100, הגבול נשאר. גבולות בקרה ≠ גבולות Spec.
6. **הפרדה בין נוסחה למדיניות:** `compute_imr_limits` עושה רק חשבון (מספיקים 2 ערכים). `evaluate_baseline_gate` מחיל את המדיניות (G1–G5, מינימום 30).

> [!example] דוגמה שחושבה ביד (מתוך `tests/test_statistics.py`)
> $x = 10, 12, 11, 15, 13$
> - $MR = 2, 1, 4, 2$, ולכן $\overline{MR} = 9/4 = 2.25$
> - $\bar{x} = 61/5 = 12.2$
> - $UCL_I = 12.2 + 2.66 \cdot 2.25 = 18.185$, ו-$LCL_I = 6.215$
> - $UCL_{MR} = 3.267 \cdot 2.25 = 7.35075$, ו-$LCL_{MR} = 0$

## 3. Baseline acceptance gate

| # | תנאי | כלל |
|---|---|---|
| G1 | מספיק נתונים | $n \ge 30$ |
| G2 | בתוך ה-Spec | $LSL \le x_i \le USL$ לכל נקודת baseline |
| G3 | יש שונות | $\overline{MR} > 0$ |
| G4 | גרף I בשליטה | $LCL_I \le x_i \le UCL_I$ לכל נקודת baseline |
| G5 | גרף MR בשליטה | $MR_i \le UCL_{MR}$ לכל MR של baseline |

- כשתנאי נכשל, מוצג הסבר ברור: איזה תנאי נכשל ואילו Sample_IDs מעורבים. **ה-monitoring חסום:** `GateResult.limits` הוא `None`, ובלי גבולות אין ניתוח.
- ב-G5 מוצג ה-Sample_ID של הנקודה **השנייה** בכל קפיצה ($MR_i$ שייך לנקודה $i$).
- **אסור** להסיר או לשנות נקודות baseline חריגות באופן אוטומטי. תיקון ה-baseline הוא החלטה ידנית מחוץ לאפליקציה.
- אם G3 נכשל, או שיש פחות מ-2 ערכים, אי אפשר לחשב גבולות, ולכן G4 ו-G5 מסומנים "not evaluated".
- נקודה שנמצאת **בדיוק על** גבול נחשבת בתוך הגבול.

## 4. Frozen limits
- הגבולות מחושבים פעם אחת, מה-baseline בלבד, אחרי שה-gate עבר.
- תצפיות ה-monitoring רק **מושוות** לגבולות ולא משנות אותם.
- ה-MR של נקודת ה-monitoring הראשונה מחושב מול נקודת ה-baseline האחרונה (`monitoring_moving_ranges`).
- **איך זה מובטח בקוד:** `ImrLimits` הוא frozen dataclass, ולכן ניסיון לשנות אותו נכשל. `monitoring_moving_ranges` לא מקבלת גבולות ולא מחזירה גבולות.

## 5. זיהוי OOT ו-OOS (Single-point rule, independent)

| Flag | כלל | משתמש ב- |
|---|---|---|
| `is_oos` | $x < LSL$ או $x > USL$ | גבולות Spec בלבד |
| `is_oot` | $x < LCL_I$ או $x > UCL_I$ | גבולות I קפואים בלבד |

- שני הדגלים **בלתי תלויים**. יש 4 תוצאות אפשריות: OK, OOT only, OOS only, OOT + OOS.
- "OOS only" אפשרי רק כשגבול בקרה נמצא **מחוץ** ל-Spec. בקובץ ה-demo הגבולות (97.12–98.91) נמצאים בתוך ה-Spec (96–100), ולכן המקרה הזה נבדק ב-unit tests ייעודיים ([[03_Decision_Log#D-016 – כיסוי OOS only באמצעות unit tests]]).
- אי-שוויון חזק: ערך **בדיוק על** הגבול **לא** מסומן.
- חריגה בגרף ה-MR בתקופת ה-monitoring מוצגת לידיעה בלבד ואינה דגל OOT. זו נקודה פתוחה למנחה.
- Nelson / Western Electric rules נמצאים **מחוץ להיקף**. ראו [[08_V2_Backlog]].

## 6. Spec limits (בדיוניים)
LSL = **96.0 %**, USL = **100.0 %** ([[03_Decision_Log#D-017 – הגדרת נתוני ה-demo (PHASE 03)]]).

## 6a. ערכים בפועל בקובץ ה-demo (PHASE 03)
החישוב נעשה על-ידי ה-oracle העצמאי של ה-generator, מתוך 30 תצפיות ה-baseline. ב-PHASE 05 `spc.py` חישב **אותם ערכים** (±1e-9) על הקובץ החיצוני, וכל תנאי ה-gate עברו:

| Statistic | Value |
|---|---|
| $\bar{x}$ (CL_I) | 98.0160 |
| $\overline{MR}$ | 0.3369 |
| LCL_I | 97.1199 |
| UCL_I | 98.9121 |
| UCL_MR | 1.1006 |

**דוגמה ללמידה – "MR carry-over":** נקודת קפיצה אחת (spike) יוצרת שני אותות MR: אחד בשורה שלה ואחד בשורה הבאה, כשהתהליך חוזר לרמה הרגילה. לכן ב-manifest יש אותות MR גם בשורות "נורמליות" שבאות מיד אחרי אות. אות ה-MR-only המכוון הוא קפיצה בין שתי נקודות שכל אחת מהן בתוך גבולות ה-I.

## 7. נקודות פתוחות
- [x] גבולות ה-Spec נקבעו ב-PHASE 03: 96–100
- [ ] אישור המנחה שחריגת MR בתקופת ה-monitoring היא להצגה בלבד
