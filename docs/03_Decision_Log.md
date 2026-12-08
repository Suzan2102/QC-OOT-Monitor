---
title: Decision Log
project: QC-OOT-Monitor
tags: [qc-oot-monitor, decisions, adr]
updated: 2026-12-05
---

# 03 – Decision Log

רישום ההחלטות בפרויקט (בסגנון ADR, Architecture Decision Record).
חזרה ל-[[00_Project_Overview]] · יומן הפיתוח: [[01_Development_Log]].

> [!note] סטטוסים
> `Accepted` – בתוקף · `Proposed` – ממתין לאישור · `Superseded` – הוחלף בהחלטה אחרת

---

## D-000 – היקף MVP מאושר על-ידי המנחה
- **Date:** 2026-12-05 (תועד)
- **Status:** Accepted
- **Decision:** מוצר אחד (`DEMO-P01`), בדיקה אחת (Purity %), נתוני Excel סינתטיים בלבד שנשמרים מחוץ לפרויקט ומועלים ידנית, ≥ 30 תצפיות baseline ו-≥ 1 תצפית monitoring, I-MR עם גבולות קפואים, baseline acceptance gate, ו-OOT ו-OOS בלתי תלויים בחישוב דטרמיניסטי. הרצה מקומית בלבד. אין Priority, RAG, runtime AI, External APIs, ריבוי מוצרים או refresh אוטומטי.
- **Updated:** 2026-12-05. הניסוח הורחב כדי להתאים ל-D-009 עד D-012. ההיקף עצמו לא השתנה.
- **Reason:** היקף קטן שאפשר להשלים, לבדוק ולהציג.
- **Consequences:** כל הרחבה עוברת ל-[[08_V2_Backlog]].

## D-001 – Virtual environment בשם .venv
- **Date:** Phase 0
- **Status:** Accepted
- **Decision:** סביבה וירטואלית בתיקייה `.venv` בתוך הפרויקט. התיקייה מוחרגת ב-`.gitignore`.
- **Reason:** בידוד התלויות של הפרויקט, ו-`.venv` הוא שם מקובל שעורכי קוד מזהים אוטומטית.

## D-002 – הפרדת runtime ו-dev dependencies
- **Date:** 2026-12-05
- **Status:** Accepted
- **Decision:** `requirements.in` לחבילות האפליקציה, ו-`requirements-dev.in` ל-pytest ול-Ruff.
- **Reason:** האפליקציה צריכה לרוץ בלי כלי פיתוח, וכך ברור מה נחוץ לכל מטרה.

## D-003 – הגדרת OOS ו-OOT ל-MVP
- **Date:** 2026-12-05
- **Status:** Superseded by D-009 (ההגדרה של "סטטוס אחד, ול-OOS יש עדיפות" בוטלה)
- **Decision:**
  - **OOS:** תוצאה מחוץ לגבולות ה-Spec.
  - **OOT:** תוצאה בתוך ה-Spec ומחוץ ל-UCL/LCL של גרף ה-I.
  - כל תוצאה מקבלת סטטוס אחד: `OK`, `OOT` או `OOS`. ל-OOS יש עדיפות.
- **Reason:** הגדרה פשוטה, חד-משמעית וניתנת לבדיקה ב-unit tests.
- **Open question:** גבולות ה-Spec הבדיוניים של Purity (%) עדיין לא נקבעו.
- **See:** [[07_Statistical_Methods]]

## D-004 – נתוני Excel מחוץ לפרויקט
- **Date:** 2026-12-05
- **Status:** Accepted
- **Decision:** קובצי ה-Excel הסינתטיים נשמרים מחוץ לתיקיית הפרויקט, בנתיב שמועבר ל-generator ב-`--output` (ראו D-012 ו-D-017). המיקום המוסכם הוא `%USERPROFILE%\QC_DATA\DEMO-P01\Purity.xlsx`. בנוסף, `*.xlsx`, `*.xls`, `*.xlsm` ו-`*.xlsb` מוחרגים ב-`.gitignore`.
- **Updated:** 2026-12-05. עודכן לפי D-012: הוסר נתיב הדוגמה הקבוע ונוספו הסיומות `xlsm` ו-`xlsb`.
- **Reason:** קבצי נתונים לא ייכנסו ל-Git, גם לא בטעות.

## D-005 – Obsidian vault בתוך docs ו-.obsidian מוחרג מ-Git
- **Date:** 2026-12-05
- **Status:** Accepted
- **Decision:** התיקייה `docs/` היא ה-Vault. קבצי ה-`.md` נשמרים ב-Git, והשורה `.obsidian/` נוספה ל-`.gitignore`.
- **Reason:** התיעוד הוא חלק מהפרויקט ונשמר עם הקוד. הגדרות Obsidian הן אישיות ומקומיות.

## D-006 – הסודות ב-.env לא נקראים ולא מתועדים
- **Date:** 2026-12-05
- **Status:** Accepted
- **Decision:** אסור לקרוא, להעתיק או לתעד את התוכן של `.env`.
- **Reason:** אבטחת מידע. `.env` מוחרג ב-`.gitignore`.

## D-007 – pyproject.toml להגדרות כלים ו-smoke test
- **Date:** 2026-12-05 (PHASE 01)
- **Status:** Accepted (אושר על-ידי המפתחת)
- **Decision:**
  - `pyproject.toml` מכיל **רק** הגדרות של pytest (`pythonpath = ["src"]`, `testpaths = ["tests"]`) ושל Ruff (py312, line-length 100, rules E/F/I/B/UP).
  - התלויות נשארות בקבצי ה-`.in`.
  - `tests/test_environment.py` בודק רק שהחבילות נטענות. הוא לא בודק לוגיקה.
- **Reason:** בלי tests, pytest מחזיר "no tests ran" (exit code 5). כך יש תוצאת בדיקה אמיתית כבר מהשלב הראשון.
- **Alternatives considered:** הגדרות ב-`pytest.ini` וב-`ruff.toml` נפרדים. נדחה כי קובץ אחד פשוט יותר.

## D-008 – מספור שלבים לפי המנחה
- **Date:** 2026-12-05
- **Status:** Accepted
- **Decision:** התיעוד עבר למספור PHASE 01, 02 וכן הלאה. השלבים הקודמים (venv, requirements, README, docs) אוחדו תחת PHASE 01.
- **Reason:** התאמה למסגרת הקורס.

## D-009 – OOT ו-OOS בלתי תלויים
- **Date:** 2026-12-05 (PHASE 02)
- **Status:** Accepted (דרישת המנחה)
- **Decision:** כל תצפית monitoring מקבלת שני דגלים נפרדים, `is_oot` ו-`is_oos`. דגל אחד לא מסתיר את השני. יש 4 תוצאות אפשריות. ערך בדיוק על גבול לא מסומן.
- **Reason:** OOT ו-OOS הם שני סוגים שונים של מידע איכותי, וכל אחד מהם מחייב טיפול משלו.
- **Supersedes:** D-003

## D-010 – גבולות בקרה קפואים מה-baseline
- **Date:** 2026-12-05
- **Status:** Accepted
- **Decision:** גבולות ה-I-MR מחושבים רק מ-30 תצפיות baseline לפחות, אחרי שה-gate עבר, ומוקפאים. תצפיות ה-monitoring לא משנות אותם.
- **Reason:** אם הגבולות מתעדכנים עם כל נקודה חדשה, מגמה איטית "נבלעת" בתוכם ולא מתגלה.

## D-011 – Baseline acceptance gate
- **Date:** 2026-12-05
- **Status:** Accepted (הובהר על-ידי המפתחת)
- **Decision:** ה-baseline מאושר רק אם: G1 יש בו ≥ 30 תצפיות, G2 כל התצפיות בתוך ה-Spec, G3 $\overline{MR} > 0$, G4 כל נקודות ה-I בתוך הגבולות, G5 כל נקודות ה-MR ≤ $UCL_{MR}$. אם תנאי נכשל, ה-monitoring נחסם ומוצג הסבר. **אין הסרה אוטומטית** של נקודות. משתמשים ב-single-point rule בלבד.
- **Alternatives considered:** חישוב OOS גם כשה-gate נכשל. נדחה, כי לפי ההבהרה כל ה-monitoring נחסם.
- **Consequences:** ~~ה-generator מייצר גם תרחיש `unstable_baseline`~~. עודכן ב-D-017: כשלי ה-gate נבדקים ב-unit tests בזיכרון, וה-generator מייצר workbook אחד.

## D-012 – העלאה ידנית ואין נתיב runtime קשיח
- **Date:** 2026-12-05
- **Status:** Accepted
- **Decision:** האפליקציה מקבלת קובץ Excel רק דרך `st.file_uploader`. הקובץ מעובד בזיכרון ולא נשמר. נתיב פלט מוגדר **רק** ב-generator, דרך הארגומנט `--output` (נתיב קובץ מלא), והוא חובה.
- **Reason:** פרטיות. אין נתיב נתונים בקוד, ואין נתונים ב-repo.
- **Supersedes:** את הרעיון הקודם של נתיב ברירת מחדל באפליקציה, שהופיע בטיוטה הראשונה של SPEC.

## D-013 – ארכיטקטורת מודולים
- **Date:** 2026-12-05
- **Status:** Accepted
- **Decision:** `config.py`, `data_loader.py`, `validation.py`, `spc.py`, `detection.py`, `charts.py`, ו-`app.py` בתיקייה הראשית. מודולי החישוב לא מייבאים Streamlit.
- **Reason:** הפרדה בין חישוב לממשק, כדי שאפשר יהיה לבדוק כל חלק בנפרד.
- **Open:** איך `app.py` מייבא את החבילה מ-`src` ייקבע ב-PHASE 08.

## D-014 – 08_V2_Backlog הוא מקור ה-backlog היחיד
- **Date:** 2026-12-05
- **Status:** Accepted
- **Decision:** לא נוצר `V2_BACKLOG.md`. כל הרעיונות לעתיד נמצאים ב-[[08_V2_Backlog]].
- **Reason:** למנוע כפילות ולשמור על מבנה ה-Obsidian.

## D-015 – גבולות Spec בדיוניים
- **Date:** 2026-12-05
- **Status:** Superseded by D-017 (הגדרת PHASE 03: LSL 96, USL 100)
- **Decision:** LSL = 98.0 %, USL = 102.0 %. הערכים יוגדרו כקבועים ב-`config.py`.

## D-016 – כיסוי OOS only באמצעות unit tests
- **Date:** 2026-12-05 (אימות PHASE 02, ממצא A)
- **Status:** Accepted (החלטת המפתחת)
- **Context:** בפרמטרים של תרחיש `valid` (כ-99.5 %, SD כ-0.3 %) גבולות הבקרה יוצאים בערך 98.6–100.4 %, כלומר כולם בתוך ה-Spec (98.0–102.0). לכן ערך מחוץ ל-Spec תמיד יסומן גם OOT, ו-"OOS only" לא יכול להתקבל בתרחיש הזה.
- **Decision:**
  - פרמטרי ה-generator **נשארים כפי שהם**.
  - "OOS only" נבדק ב-**unit tests ייעודיים**, עם קלטים סינתטיים וגבולות בקרה שמתאימים למקרה (T-DET-03).
  - תרחיש `valid` מדגים: OK, OOT only, OOT + OOS.
- **Alternatives considered:** לשנות את ה-baseline או את גבולות ה-Spec כדי שכל 4 הצירופים יופיעו בקובץ אחד. נדחה, כי זה מעוות נתונים באופן מלאכותי רק בשביל הדגמה.
- **Consequences:** עודכנו SPEC §5.1 ו-AC-08, PLAN שלב 03 ו-TEST_PLAN (T-GEN-06, T-DET-03, M-03, T-E2E-01).
- **Updated (PHASE 03):** ההחלטה עדיין בתוקף גם עם הפרמטרים החדשים (ממוצע 98, Spec 96–100). הגבולות בפועל הם 97.12–98.91, כלומר בתוך ה-Spec, ולכן גם כאן "OOS only" לא יכול להתקבל בקובץ. כבר בשלב 03 נוספו unit tests ייעודיים ל-OOS only על ה-oracle של ה-generator (T-GEN-14).

## D-017 – הגדרת נתוני ה-demo (PHASE 03)
- **Date:** 2026-12-05
- **Status:** Accepted (הגדרת PHASE 03 של המנחה)
- **Decision:**
  - הסקריפט `scripts/generate_demo_data.py`, עם `--output` חובה (נתיב קובץ) ו-`--overwrite` אופציונלי.
  - גיליון `QC_RESULTS`, עמודות `Sample_ID, Date, Product, Test, Result, Phase`. היחידה `%` לא נשמרת כעמודה.
  - LSL 96, USL 100, ממוצע יעד 98, SD 0.3 (אושר), seed `20261205`.
  - 30 תצפיות baseline ו-20 תצפיות monitoring.
  - תרחישים: נורמלי, I גבוה ו-I נמוך בתוך ה-Spec, מתחת ל-LSL, MR בלבד. הערכים בטווח 0–100.
  - workbook אחד, בלי תרחיש `unstable_baseline`.
  - מיקום: `%USERPROFILE%\QC_DATA\DEMO-P01\Purity.xlsx`.
- **Supersedes:** D-015 (Spec 98–102), וחלקים מ-D-011 ו-D-012 (שם הסקריפט, `--output-dir`, `unstable_baseline`).
- **Consequences:** עודכנו SPEC §4, §5.1–5.3 ו-AC-01/AC-08, PLAN, TEST_PLAN, README ו-`scripts/README.md`.

## D-018 – Manifest של תוצאות צפויות, מחוץ ל-repo
- **Date:** 2026-12-05
- **Status:** Accepted
- **Decision:** התוצאות הצפויות (OOT, OOS, MR signal ותרחיש לכל שורת monitoring) נרשמות ב-`<name>_manifest.md` ליד ה-workbook, ולא בעמודות הקלט. ה-manifest דטרמיניסטי ואין בו חותמות זמן.
- **Reason:** אם התשובות נמצאות בתוך קובץ הקלט, האפליקציה עלולה "לרמות". ה-manifest משמש מקור השוואה לבדיקות של שלבים 06 ו-09.

## D-019 – Oracle עצמאי בתוך ה-generator
- **Date:** 2026-12-05
- **Status:** Accepted
- **Decision:** ל-generator יש חישוב I-MR קטן ועצמאי (`check_baseline`, `classify`), נפרד מ-`spc.py` ומ-`detection.py` העתידיים. הוא משמש לאישור ה-fixture ולכתיבת ה-manifest. אחרי הכתיבה הקובץ נקרא מחדש וכל החישובים מבוצעים שוב.
- **Reason:** תוצאות צפויות שמחושבות באותו קוד שנבדק אינן בדיקה עצמאית. שני חישובים נפרדים שמסכימים זה עם זה מגבירים את הביטחון.
- **Trade-off:** כפילות קטנה של נוסחאות. זה מכוון.

## D-020 – כללי טעינה ו-validation (PHASE 04)
- **Date:** 2026-12-06
- **Status:** Accepted (אושר ע"י המשתמשת)
- **Decision:**
  1. `Phase` חייב להיות **בדיוק** `baseline` או `monitoring` (אותיות קטנות), לפי SPEC והקובץ הקיים. `Baseline` נדחה עם הודעה שמציגה את הערכים המותרים.
  2. הקבצים נמצאים ב-`src/qc_oot_monitor/` (ולא ב-`src/`), לפי מבנה החבילה.
  3. `load_workbook()` מקבל רק bytes או file-like object. נתיב נדחה (`TypeError`), כדי שלא יהיה נתיב קבוע באפליקציה.
  4. הערכים נקראים כמו שהם (`dtype=object`, `keep_default_na=False`). אין המרה, מיון, השלמה או מחיקה.
  5. התאריכים חייבים להיות ייחודיים לפי יום, ובסדר עולה **כמו שהם בקובץ**. תאריך כטקסט נדחה.
  6. בדיוק 6 העמודות (רגיש לאותיות). עמודה חסרה עוצרת את שאר הבדיקות; עמודה נוספת מדווחת והבדיקות ממשיכות.
- **Reason:** "אין המרה שקטה" ו"כל השגיאות יחד" עם מספרי שורות ב-Excel נותנים למשתמש הודעה שאפשר לפעול לפיה.

## D-021 – מימוש SPC וה-gate (PHASE 05)
- **Date:** 2026-12-06
- **Status:** Accepted (אושר ע"י המשתמשת)
- **Decision:**
  1. **שתי רמות:** נוסחאות (`compute_imr_limits`, ≥ 2 ערכים, בלי כלל ה-30) ומדיניות (`evaluate_baseline_gate`, G1–G5).
  2. הגבולות (`ImrLimits`, frozen) מוחזרים ב-`GateResult.limits` **רק** אם כל חמשת התנאים עברו. ה-invariant נאכף ב-`__post_init__`.
  3. המקדמים הם 2.66 ו-3.267 בדיוק. החישוב בדיוק מלא, ו-`DISPLAY_DECIMALS = 3` משמש רק לתצוגה.
  4. אין "תיקון" של גבולות ל-Spec או ל-0–100, ואין מחיקה או שינוי של נקודות.
  5. ב-G5 מדווח ה-Sample_ID של הנקודה השנייה בכל קפיצה.
  6. קובץ הבדיקות נקרא `tests/test_statistics.py`, כדי להתאים לפקודות המדריך.
  7. הודעות למשתמש ב-ASCII בלבד (E-006).
- **Reason:** הפרדה בין חשבון למדיניות מאפשרת לבדוק כל אחד בנפרד. גבולות שאי אפשר לשנות מונעים מה-monitoring "לזוז" את הגבולות.

## D-022 – חריגת MR היא OOT; מימוש detection (PHASE 06)
- **Date:** 2026-12-06
- **Status:** Accepted (אושר ע"י המשתמשת). מחכה לאישור המנחה.
- **Context:** SPEC §8 ו-§12.2 קבעו שחריגת MR ב-monitoring היא להצגה בלבד. הגדרת PHASE 06 קובעת `oot = i_signal OR mr_signal`.
- **Decision:**
  1. `oot = i_signal OR mr_signal`. שלושת הדגלים (`i_signal`, `mr_signal`, `oos`) נשמרים בנפרד בתוצאה.
  2. Category: `NORMAL`, `OOT`, `OOS`, `OOT_AND_OOS`. היא נשמרת כטקסט בטבלה.
  3. אי-שוויון חזק, דיוק מלא, בלי epsilon ובלי עיגול לפני השוואה. עיגול רק בהסבר (`<0.001` להפרש זעיר).
  4. ה-detection רץ רק אם ה-gate עבר (`MonitoringBlockedError`), ורק על שורות monitoring.
  5. ה-generator וה-manifest **לא שונו**. מיפוי: `Expected_OOT` ↔ `i_signal`, `Expected_MR_signal` ↔ `mr_signal`, `Expected_OOS` ↔ `oos`.
  6. ההסברים מתארים עובדות בלבד, בלי החלטת איכות.
- **Consequence:** בקובץ ה-demo שורות 5, 9, 13, 17 (חזרה לרמה אחרי קפיצה) ושורה 16 הן עכשיו OOT. סגירת SPEC §12.2.
- **Supersedes:** את ההגדרה "MR להצגה בלבד" ב-SPEC §8 הקודם.

## D-023 – אפליקציה, גרפים והגדרות מקומיות (PHASE 07)
- **Date:** 2026-12-06
- **Status:** Accepted (אושר ע"י המשתמשת)
- **Decision:**
  1. שלב 07 (גרפים) ושלב 08 (אפליקציה) ב-PLAN אוחדו לשלב 07, לפי המדריך. שלב 08 שמור להוראה הבאה.
  2. `app.py` מוסיף את `./src` ל-`sys.path` בתחילת הריצה, בלי `pip install -e .`.
  3. מודול חדש `analysis.py` מריץ את השלבים לפי הסדר ונעצר בשלב הראשון שנכשל. אין בו חישובים.
  4. הניתוח רץ רק בלחיצה על **Run analysis**. תוצאות נמחקות כשהקובץ מוחלף או מוסר (callback + SHA-256).
  5. `.streamlit/config.toml`: `localhost`, בלי telemetry, בלי file watcher, בלי tracebacks בדפדפן, עד 10MB.
  6. צבעים: ירוק NORMAL, ענבר OOT, אדום OOS/OOT_AND_OOS, תמיד עם תווית טקסט וסמל שונה.
  7. גבולות Spec מוצגים רק בגרף ה-I. כשה-gate נכשל מוצג baseline בלבד, בלי גבולות בקרה.
  8. הודעות ה-gate מעוגלות ל-3 ספרות (תצוגה בלבד).
- **Reason:** הפרדה בין ממשק לחישוב, שקיפות, ופרטיות (שום דבר לא יוצא מהמחשב ולא נשמר לדיסק).

## D-024 – Premium UI/UX dashboard (PHASE 08)
- **Date:** 2026-12-06
- **Status:** Accepted (אושר ע"י המשתמשת). מחכה לאישור המנחה.
- **Decision:**
  1. **רגרסיה קודם:** snapshot מ-`60fdf06` לשני מערכי נתונים סינתטיים, והשוואה **מדויקת** בכל הרצה.
  2. **שדות מובנים** ב-`detection.py` (תוספת בלבד), כדי שה-UI יציג את הגבול והחריגה בלי לחשב אותם שוב.
  3. **שכבת ui נפרדת:** `theme`, `glossary`, `view_model`, `assets` בלי Streamlit; `components`, `sections`, `state` עם Streamlit. מודולי החישוב לא השתנו (חוץ מהתוספת ב-detection).
  4. **ההעלאה בסרגל הצד**, כדי שהקובץ לא יאבד במעבר בין סקציות.
  5. **כרטיס KPI** = מיכל עם key וכפתור אמיתי. הלחיצה מעבירה ל-Deviation Investigation עם הסינון.
  6. **צבעים:** אמרלד, ענבר, אדום ואדום כהה. תמיד עם תווית טקסט וסמל.
  7. **אנימציות CSS בלבד:** מונה, פעימה איטית של 3 שניות, SVG. `prefers-reduced-motion` מבטל הכול.
  8. **לוגו:** רק מקובץ מקומי מורשה ב-`assets/brand/` (מוחרג מ-Git). ברירת מחדל: לוגו ניטרלי. הודעה קבועה "Educational QC laboratory prototype — synthetic data only.".
  9. **CSS** נטען דרך `st.markdown` (כי `st.html` מסיר `<style>`). התוכן מהקובץ תמיד עובר escaping.
- **Reason:** מראה מקצועי ואינטראקטיבי בלי לגעת בלוגיקה הסטטיסטית, בלי חבילות חדשות ובלי רשת.

## D-025 – Final UI/UX refinement (PHASE 08B)
- **Date:** 2026-12-06
- **Status:** Accepted (אושר ע"י המשתמשת). מחכה לאישור סופי ולאישור המנחה.
- **Decision:**
  1. תוספת ל-detection: `previous_sample_id`, `previous_result`. החישוב, הסיווג וההסבר לא השתנו.
  2. **Signal type** הוא פירוט תצוגתי בלבד מתוך שלושת הדגלים. ה-category השמור לא משתנה.
  3. **מחוון סטטוס** נגזר רק מהספירות: OOS או OOT & OOS → SPECIFICATION DEVIATION — INVESTIGATION REQUIRED; OOT → STATISTICAL SIGNALS DETECTED; אחרת NO DEVIATIONS DETECTED. אינו החלטת שחרור או מדד יכולת.
  4. **גרף MR צבוע לפי אות ה-MR בפועל**, לא לפי הסיווג הכללי (פותר את הבעיה הפתוחה משלב 07).
  5. **זום** משנה רק את חלון התצוגה; תצפיות מחוץ לחלון מוצגות באזהרה ולא נמחקות.
  6. **דונאט:** לחיצה על פרוסה לא נתמכת ב-Streamlit, ולכן כפתורי מקרא. קוד שלא עבד הוסר.
  7. **צעדי חקירה** לימודיים וקבועים, עם הבהרה שאינם מזהים סיבת שורש ואינם ממליצים על החלטה.
  8. ערכי הייחוס **לא נכתבים בקוד**; בדיקה אוטומטית אוכפת זאת.
  9. בעברית, נוסחאות עטופות ב-LTR isolate.
- **Reason:** מסך ברור יותר לחקירה, בלי לשנות את מנוע החישוב ובלי רכיבים שבירים.

## D-026 – שחרור: נתיבים כלליים וממצא פרטיות בהיסטוריה (PHASE 09)
- **Date:** 2026-12-08
- **Status:** Accepted ובוצע (2026-12-08): ניקוי בעותק נפרד ופרסום ל-repository חדש ופרטי
- **Decision:**
  1. נתיבים אישיים בתיעוד הוחלפו ב-`%USERPROFILE%\...`, שעובד ב-CMD בכל מחשב. ההתקנה ב-README היא מ-`requirements.txt` (גרסאות נעולות).
  2. שם מוצר אמיתי נמצא ב-commits ישנים. הוא הוסר מהקבצים הנוכחיים. **ההיסטוריה לא שוכתבה.** שתי דרכים נבחנו (שכתוב היסטוריה, או repo חדש); ההחלטה בידי המשתמשת, אחרי גיבוי מלא.
  3. **ניסוח ניטרלי:** כל הפניה לחברה הוחלפה ב-"Educational QC laboratory prototype — synthetic data only." (גרסה נוכחית; בהיסטוריה בשלב C).
  4. **זהות ל-commits עתידיים:** `git config --local user.email` = כתובת ה-noreply המאומתת. בהיסטוריה: `--mailmap` בשלב C.
  5. **אסטרטגיה (2b):** שכתוב בעותק נפרד עם `git filter-repo`, פרסום ל-repository חדש ופרטי, רק `main` ו-`dev`; `v1.0.0` ייווצר רק אחרי כל הבדיקות.
- **Reason:** פרסום ציבורי דורש שלא יהיה מידע אמיתי של חברה בשום commit נגיש.

---

## D-027 – Python 3.12 מפורש ו-tag שחרור (PHASE 09)
- **Date:** 2026-12-08
- **Status:** Accepted (אושר ע"י המשתמשת)
- **Decision:**
  1. ה-README יוצר את הסביבה עם `py -3.12 -m venv .venv` ובודק `python --version` לפני ואחרי. אם `py -3.12` לא מוצא את 3.12, משתמשים בנתיב המלא ל-`python.exe` של 3.12.
  2. tag `v1.0.0` (annotated, חותם noreply) נוצר על `main` רק אחרי: התקנה נקייה, 336 בדיקות, Ruff, `pip check` וביקורת פרטיות מלאה של מה שפורסם.
  3. ה-repository נשאר פרטי; פתיחה לציבור היא החלטה ידנית של המשתמשת.
- **Reason:** התקנה עצמאית של המנחה חייבת לעבוד גם במחשב עם כמה גרסאות Python.

---

## D-028 – שדרוג ויזואלי מדעי (UI refresh)
- **Date:** 2026-12-08
- **Status:** Accepted (התוכנית אושרה ע"י המשתמשת; merge, push ו-tag ממתינים לאישור נפרד)
- **Decision:**
  1. כל הגרפיקה היא SVG מקורי ומקומי שצויר לפרויקט: בלי תמונות שהורדו, בלי CDN ובלי חבילות חדשות.
  2. אייקונים קוויים אחידים (`ui/icons.py`, מודול טהור) במקום emoji. הם מוצגים כ-`<img>` עם data URI, כי `st.html` מסיר `<svg>` inline.
  3. רקע מולקולרי בשקיפות של 8% לכל היותר, כדי שכרטיסי KPI, התראות וגרפים יישארו הדומיננטיים.
  4. אין שינוי בחישובים, בסיווגים, בניווט או במפתחות (keys) של הרכיבים.
  5. העבודה נעשית ב-branch נפרד `ui/scientific-premium`; גרסה `v1.1.0` אפשרית רק אחרי אישור.
- **Reason:** מראה מקצועי של מעבדה מדעית, בלי להסיח את הדעת מהנתונים ובלי להוסיף סיכון.

---

## תבנית להחלטה חדשה (Decision template)
```markdown
## D-XXX – <title>
- **Date:** YYYY-MM-DD
- **Status:** Proposed / Accepted / Superseded by D-YYY
- **Context:**
- **Decision:**
- **Alternatives considered:**
- **Reason:**
- **Consequences:**
```
