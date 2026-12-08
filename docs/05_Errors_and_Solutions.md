---
title: Errors and Solutions
project: QC-OOT-Monitor
tags: [qc-oot-monitor, errors, troubleshooting]
updated: 2026-12-05
---

# 05 – Errors and Solutions

תיעוד השגיאות שהתרחשו בפועל, הסיבה לכל אחת והפתרון.
חזרה ל-[[00_Project_Overview]] · יומן: [[01_Development_Log]].

> [!warning] אבטחה
> לפני שמדביקים הודעת שגיאה, בודקים שאין בה סיסמאות, טוקנים או תוכן מ-`.env`.

---

## E-001 – requirements.in not found
- **Date:** 2026-12-05
- **Phase:** [[01_Development_Log#01.B – Dependency files]]
- **Severity:** Low
- **Command:**
  ```cmd
  python -m pip install -r requirements.in
  ```
- **Symptom:** ההתקנה נכשלה כי הקובץ `requirements.in` לא היה קיים.
- **Root cause:** קובץ ה-dependencies עוד לא נוצר בפרויקט.
- **Solution:** נוצרו `requirements.in` ו-`requirements-dev.in`.
- **Verification:** שני הקבצים קיימים, והחבילות מותקנות ב-`.venv` (ראו [[01_Development_Log#01.A – Virtual environment & installation]]).
- **Prevention:** לבדוק שקובץ קיים (`dir requirements.in`) לפני שמריצים פקודה שתלויה בו.
- **Status:** ✅ Resolved

## E-002 – Stray file "tatus --shortdir CLAUDE.md PLAN.md SPEC.md" in project root
- **Date:** 2026-12-05 (הקובץ נוצר ב-09:18:54, והכתיבה האחרונה אליו הייתה ב-09:19:06)
- **Phase:** [[01_Development_Log#PHASE 02 – Documentation & specification]]
- **Severity:** Low (לא נפגע אף קובץ של הפרויקט)
- **Environment:** Windows 11 · Git for Windows · pager `less` (ברירת המחדל של Git)
- **Symptom:** בתיקייה הראשית הופיע קובץ untracked בשם `tatus --shortdir CLAUDE.md PLAN.md SPEC.md` בגודל 33,366 bytes.
- **Investigation (actual):**
  - התוכן: 451 שורות של פלט `git diff`, צבעוני (קודי ANSI), כולל אזהרות `LF will be replaced by CRLF`.
  - ה-diff כולל רק את 9 הקבצים שהיו במצב `AM`: README ו-docs 00–04, 06–08.
  - נמצאו 0 התאמות למילים password, token, api_key ו-secret. אין בו תוכן מ-`.env`.
- **Root cause (הסבר סביר ביותר):** הפקודה `git diff` הציגה את הפלט בתוך ה-pager `less`. אחר כך הוקלד הטקסט `git status --short` ומיד אחריו `dir CLAUDE.md PLAN.md SPEC.md`. ב-`less`, האות **`s`** פותחת את הפקודה "save to log file", ולכן מה שהוקלד אחריה (`tatus --short` ואחריו `dir ...`) הפך לשם הקובץ, ו-less שמר בו את כל ה-diff. זה מסביר את השם, את קודי הצבע, את האזהרות (Git שולח גם את stderr ל-pager) ואת ההפרש של 12 שניות בין זמן היצירה לזמן הכתיבה האחרונה.
- **Solution:**
  1. הקובץ הועתק לגיבוי מחוץ לפרויקט (scratchpad, `stray_git_diff_capture_2026-12-05.txt`).
  2. SHA-256 של המקור ושל הגיבוי זהה (`1FABD982…C15B`).
  3. רק אחרי ההתאמה הקובץ הוסר מהפרויקט.
  - לא אבד תוכן תקין: הקובץ הכיל רק **תצוגה** של הבדלים, וגרסת העבודה העדכנית של כל הקבצים נמצאת בפרויקט.
- **Verification:** הקובץ לא מופיע יותר ב-`git status`. הגיבוי קיים בגודל 33,366 bytes. pytest ו-Ruff עוברים (ראו [[06_Test_Results]]).
- **Prevention:**
  - לצאת מ-`less` עם **`q`** לפני שמקלידים פקודה חדשה.
  - או להריץ בלי pager: `git --no-pager diff`.
  - להריץ `git status` לפני `git add .`.
- **Status:** ✅ Resolved

## E-003 – CMD מציג ERRORLEVEL ישן באותה שורה
- **Date:** 2026-12-05
- **Phase:** [[01_Development_Log#PHASE 03 – Synthetic data generator]]
- **Severity:** Low (בעיה באופן הבדיקה, לא בקוד)
- **Command:**
  ```cmd
  python scripts\generate_demo_data.py --output "..." & echo exit=%ERRORLEVEL%
  ```
- **Symptom:** הסקריפט הדפיס `ERROR: file already exists`, אבל השורה הראתה `exit=0`.
- **Root cause:** ב-CMD, המשתנה `%ERRORLEVEL%` מוחלף בערך שלו **כשהשורה נקראת**, כלומר לפני שהפקודה רצה. לכן מוצג הערך מהפקודה הקודמת.
- **Solution:** להריץ את `echo %ERRORLEVEL%` **בשורה נפרדת**. כשבדקנו כך, התקבל `exit=1` כצפוי.
- **Prevention:** בתיעוד, הפקודה `echo %ERRORLEVEL%` תמיד מופיעה בשורה משלה.
- **Status:** ✅ Resolved

## E-004 – Ruff: שורות ארוכות (E501) ופורמט
- **Date:** 2026-12-05
- **Phase:** [[01_Development_Log#PHASE 03 – Synthetic data generator]]
- **Severity:** Low
- **Command:** `python -m ruff check .` / `python -m ruff format --check .`
- **Error message:** 4× `E501 Line too long (10x > 100)`, ו-`2 files would be reformatted`.
- **Root cause:** בקוד החדש היו שורות ארוכות מ-100 תווים (המגבלה ב-`pyproject.toml`).
- **Solution:** קיצור ידני של שתי שורות, הרצת `ruff format` על שני הקבצים החדשים בלבד, ושכתוב קטן של assert בבדיקה.
- **Verification:** `All checks passed!` ו-`19 files already formatted`. 35 בדיקות עוברות.
- **Status:** ✅ Resolved

## E-005 – pandas הופך טקסט כמו "n/a" לערך חסר
- **Date:** 2026-12-06
- **Phase:** [[01_Development_Log#PHASE 04 – Configuration, loading & validation]]
- **Severity:** Medium (הודעת שגיאה מטעה למשתמש)
- **Command:** `python -m pytest -v`
- **Error message:** `test_val_13_all_errors_are_returned_together`: `Extra items in the left set: 'V07'`
- **Symptom:** תא `Result` עם הטקסט `n/a` דווח כ"תא ריק" (V03) ולא כ"חייב להיות מספר" (V07).
- **Root cause:** כברירת מחדל `pd.read_excel` הופך מחרוזות כמו `n/a`, `NA`, `NaN`, `null` לערך חסר (NaN). זו המרה שקטה.
- **Solution:** ב-`load_workbook` נוספו `keep_default_na=False, na_values=[]`. עכשיו רק תא ריק באמת נחשב ריק (`""`).
- **Verification:** בדיקה חדשה `test_text_like_missing_markers_stay_text` (5 מקרים). `119 passed`.
- **Prevention:** לקרוא נתונים "כמו שהם" ולתת ל-validation להחליט.
- **Status:** ✅ Resolved

## E-006 – הודעות עם תווים מיוחדים קורסות בקונסול של Windows
- **Date:** 2026-12-06
- **Phase:** [[01_Development_Log#PHASE 05 – SPC calculations & baseline gate]]
- **Severity:** Medium
- **Environment:** Windows 11 · קונסול עם קידוד cp1255 · Python 3.12
- **Error message:**
  ```text
  UnicodeEncodeError: 'charmap' codec can't encode character '\u2265' in position 7
  ```
- **Symptom:** הדפסה של הודעת G1 (`n = 30 ≥ 30`) קרסה. כל הבדיקות עברו, כי הן לא מדפיסות לקונסול.
- **Root cause:** הקונסול של Windows משתמש בקידוד cp1255, שאין בו את התווים `≥`, `≤`, `MR̄`, `–` ו-`→`.
- **Solution:** הודעות למשתמש ב-`spc.py`, `validation.py`, `config.py` ו-`data_loader.py` נכתבות ב-ASCII בלבד (`>=`, `<=`, `MR-bar`, `-`). ההערות וה-docstrings לא שונו.
- **Verification:** שתי בדיקות חדשות (`.encode("ascii")`) ל-gate ול-validation. ההדפסה על הקובץ האמיתי עבדה. `158 passed`.
- **Prevention:** הודעות למשתמש ב-ASCII. מונחים מתמטיים יוצגו ב-UI בעיצוב מתאים.
- **Status:** ✅ Resolved

## E-007 – `st.html` מסיר תגיות `<style>`
- **Date:** 2026-12-06
- **Phase:** [[01_Development_Log#PHASE 08 – Premium UI/UX dashboard]]
- **Severity:** Medium (העיצוב לא נטען)
- **Symptom:** בדפדפן הופיע מראה ברירת המחדל של Streamlit, והלוגו היה ענק. בדיקת JavaScript: `ourStyles: 0`, כלומר אין `<style>` בדף.
- **Root cause:** `st.html` מנקה (sanitizes) את ה-HTML ומסיר תגיות `<style>`.
- **Solution:** טעינת קובץ ה-CSS הקבוע דרך `st.markdown(..., unsafe_allow_html=True)`. תוכן מהקובץ שמועלה ממשיך לעבור escaping.
- **Verification:** העיצוב נטען בדפדפן. בדיקות AppTest עוברות.
- **Status:** ✅ Resolved

## E-008 – אייקונים מוצגים כטקסט ("play_arrow")
- **Date:** 2026-12-06
- **Phase:** [[01_Development_Log#PHASE 08 – Premium UI/UX dashboard]]
- **Severity:** Low
- **Symptom:** במקום אייקונים הופיעו מילים כמו `play_arrow`, `straighten`, `upload`.
- **Root cause:** כלל CSS שהחיל את הגופן על כל אלמנט עם class `st-*` דרס גם את גופן האייקונים (Material Symbols).
- **Solution:** הגופן מוחל רק על מיכלי האפליקציה, ונוסף כלל ששומר `Material Symbols Rounded` על `stIconMaterial`.
- **Verification:** האייקונים מוצגים נכון בדפדפן.
- **Status:** ✅ Resolved

## E-009 – טקסט עברי מ-heredoc לא תאם לקובץ
- **Date:** 2026-12-06
- **Phase:** [[01_Development_Log#PHASE 08B – Final professional UI/UX refinement]]
- **Severity:** Low (כלי עבודה בלבד; הקוד תקין)
- **Symptom:** החלפת טקסט שכלל עברית נכשלה ב-`AssertionError`, למרות שהטקסט נראה זהה.
- **Root cause:** הטקסט העברי שהוקלד בפקודת ה-shell עבר קידוד שונה מזה שבקובץ (UTF-8).
- **Solution:** עריכות של שורות עבריות נעשו בלי להקליד עברית: פיצול אוטומטי לפי אורך, או `\u05xx` escapes בקוד המקור.
- **Verification:** `ruff check` נקי; הבדיקות שמוודאות אותיות עבריות במילון עוברות.
- **Status:** ✅ Resolved

---

## E-010 – `python -m venv` יצר סביבה בגרסה הלא נכונה
- **Date:** 2026-12-08
- **Phase:** [[01_Development_Log#PHASE 09 – Release review and final documentation]]
- **Severity:** Medium (התקנה עצמאית של המנחה עלולה להיכשל או לרוץ על גרסה לא נתמכת)
- **Symptom:** ב-CMD חדש, `python --version` החזיר Python 3.14, ו-`py -3.12` החזיר *No suitable Python runtime found*, למרות ש-3.12 מותקן (דרך `uv`).
- **Root cause:** ה-README השתמש ב-`python -m venv`, שתלוי בסדר ה-PATH. Python שהותקן דרך `uv` לא נרשם תחת `-3.12` ב-launcher.
- **Solution:** README: בדיקת גרסה, `py -3.12 -m venv .venv`, בדיקת `python --version` אחרי ההפעלה, וחלופה עם נתיב מלא.
- **Verification:** התקנה נקייה לפי ה-README המתוקן: Python 3.12.15, 336 passed, Ruff ו-`pip check` נקיים.
- **Status:** ✅ Resolved

---

## E-011 – `st.html` מסיר SVG inline
- **Date:** 2026-12-08
- **Phase:** [[01_Development_Log#UI refresh – Scientific premium (branch `ui/scientific-premium`, 2026-12-08)]]
- **Severity:** Low (ויזואלי בלבד)
- **Symptom:** אריחי האייקון בכותרות הסעיפים הופיעו ריקים. בדיקה בדפדפן: `innerHTML` של האריח היה ריק.
- **Root cause:** ה-sanitizer של `st.html` מסיר את האלמנטים `<svg>` ו-`<path>`, אבל משאיר `<img>`.
- **Solution:** `icons.icon()` בונה `<img>` עם `data:image/svg+xml;base64,...` וצבע קו מפורש.
- **Verification:** האייקונים מוצגים בדפדפן; בדיקה חדשה מוודאת שה-data URI מפוענח בדיוק ל-SVG המקורי.
- **Status:** ✅ Resolved

---

## תבנית לשגיאה חדשה (Error template)
```markdown
## E-XXX – <short error title>
- **Date:** YYYY-MM-DD
- **Phase:** [[01_Development_Log#Phase N – ...]]
- **Severity:** Low / Medium / High
- **Environment:** Windows 11 · CMD · Python 3.12 · .venv active? yes/no
- **Command / Action:**
  ```cmd
  ```
- **Error message (exact, without secrets):**
  ```text
  ```
- **Symptom:** מה ראינו
- **Root cause:** למה זה קרה
- **Solution:** מה תיקן את הבעיה (פקודות או שינויים)
- **Verification:** איך בדקנו שהתיקון עובד (תוצאה בפועל)
- **Prevention:** איך נמנעים מזה בעתיד
- **Related:** [[03_Decision_Log#D-XXX – ...]]
- **Status:** ✅ Resolved / 🟡 Workaround / ❌ Open
```
