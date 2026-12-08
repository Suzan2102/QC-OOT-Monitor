"""Bilingual (English / Hebrew) glossary and Statistical Knowledge Center content.

In Hebrew text, formulas are wrapped in U+2066 ... U+2069 (left-to-right isolate) so they are
not reordered by the right-to-left layout.

Pure data, no Streamlit. Every abbreviation shown in the app has an entry here.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Term:
    abbr: str
    name_en: str
    name_he: str
    en: str
    he: str


@dataclass(frozen=True)
class Topic:
    title_en: str
    title_he: str
    formula: str  # LaTeX, may be empty
    en: str
    he: str
    why_en: str
    why_he: str
    example_en: str = ""
    example_he: str = ""


TERMS: dict[str, Term] = {
    "QC": Term(
        "QC",
        "Quality Control",
        "בקרת איכות",
        "Laboratory testing that checks whether a product meets its requirements.",
        "בדיקות מעבדה שבודקות אם מוצר עומד בדרישות שלו.",
    ),
    "SPC": Term(
        "SPC",
        "Statistical Process Control",
        "בקרת תהליך סטטיסטית",
        "Using statistics to tell normal process variation from unusual changes.",
        "שימוש בסטטיסטיקה כדי להבחין בין שונות רגילה של התהליך לבין שינוי חריג.",
    ),
    "I": Term(
        "I",
        "Individuals chart",
        "גרף ערכים בודדים",
        "Control chart of each single result in time order.",
        "גרף בקרה שמציג כל תוצאה בודדת לפי סדר הזמן.",
    ),
    "MR": Term(
        "MR",
        "Moving Range",
        "טווח נע",
        "Absolute difference between a result and the previous one: |x_i - x_(i-1)|.",
        "ההפרש המוחלט בין תוצאה לתוצאה שלפניה: ⁦|x_i - x_(i-1)|⁩.",
    ),
    "CL": Term(
        "CL",
        "Center Line",
        "קו מרכז",
        "The baseline average. On the I chart it is the mean; on the MR chart it is MR-bar.",
        "הממוצע של תקופת הייחוס. בגרף I זה הממוצע, ובגרף MR זה MR-bar.",
    ),
    "UCL": Term(
        "UCL",
        "Upper Control Limit",
        "גבול בקרה עליון",
        "Mean + 2.66 x MR-bar. A result above it is an I-chart signal.",
        "הממוצע ועוד ⁦2.66 x MR-bar⁩. תוצאה מעליו היא אות בגרף I.",
    ),
    "LCL": Term(
        "LCL",
        "Lower Control Limit",
        "גבול בקרה תחתון",
        "Mean - 2.66 x MR-bar. A result below it is an I-chart signal.",
        "הממוצע פחות ⁦2.66 x MR-bar⁩. תוצאה מתחתיו היא אות בגרף I.",
    ),
    "MR-bar": Term(
        "MR-bar",
        "Average Moving Range",
        "ממוצע הטווח הנע",
        "Average of the baseline moving ranges (n - 1 values). It estimates short-term variation.",
        "ממוצע ערכי ה-MR של ה-baseline (⁦n - 1⁩ ערכים). אומדן לשונות לטווח קצר.",
    ),
    "UCL_MR": Term(
        "UCL_MR",
        "Upper Moving Range Control Limit",
        "גבול בקרה עליון של הטווח הנע",
        "3.267 x MR-bar. A jump larger than this between two results is an MR signal.",
        "⁦3.267 x MR-bar⁩. קפיצה גדולה מזה בין שתי תוצאות היא אות MR.",
    ),
    "CL_MR": Term(
        "CL_MR",
        "Moving Range Center Line",
        "קו מרכז של הטווח הנע",
        "The center line of the MR chart: equal to MR-bar.",
        "קו המרכז של גרף ה-MR: שווה ל-MR-bar.",
    ),
    "LCL_MR": Term(
        "LCL_MR",
        "Lower Moving Range Control Limit",
        "גבול בקרה תחתון של הטווח הנע",
        "Always 0 for moving ranges of two points, because an MR cannot be negative.",
        "תמיד 0 עבור טווח נע של שתי נקודות, כי MR לא יכול להיות שלילי.",
    ),
    "LSL": Term(
        "LSL",
        "Lower Specification Limit",
        "גבול מפרט תחתון",
        "Fixed acceptance limit (96 %). A result below it is OOS.",
        "גבול קבלה קבוע (96 %). תוצאה מתחתיו היא OOS.",
    ),
    "USL": Term(
        "USL",
        "Upper Specification Limit",
        "גבול מפרט עליון",
        "Fixed acceptance limit (100 %). A result above it is OOS.",
        "גבול קבלה קבוע (100 %). תוצאה מעליו היא OOS.",
    ),
    "OOT": Term(
        "OOT",
        "Out of Trend",
        "חריגה ממגמה",
        "An I-chart signal or an MR signal against the frozen control limits.",
        "אות בגרף I או אות MR מול גבולות הבקרה הקפואים.",
    ),
    "OOS": Term(
        "OOS",
        "Out of Specification",
        "חריגה ממפרט",
        "A result outside the specification limits LSL-USL. Checked independently of OOT.",
        "תוצאה מחוץ לגבולות המפרט ⁦LSL-USL⁩. נבדקת בנפרד מ-OOT.",
    ),
    "Baseline": Term(
        "Baseline",
        "Baseline period",
        "תקופת ייחוס",
        "At least 30 accepted results used to calculate the control limits.",
        "לפחות 30 תוצאות מאושרות שמהן מחושבים גבולות הבקרה.",
    ),
    "Monitoring": Term(
        "Monitoring",
        "Monitoring period",
        "תקופת ניטור",
        "New results compared with the frozen limits. They never change the limits.",
        "תוצאות חדשות שמושוות לגבולות הקפואים. הן לא משנות את הגבולות.",
    ),
    "Frozen limits": Term(
        "Frozen limits",
        "Frozen Control Limits",
        "גבולות בקרה קפואים",
        "Limits calculated once from the accepted baseline and then kept fixed.",
        "גבולות שמחושבים פעם אחת מה-baseline המאושר ואחר כך לא משתנים.",
    ),
}

# Other spellings used in the app that point to the same entry
ALIASES: dict[str, str] = {
    "UCL_I": "UCL",
    "LCL_I": "LCL",
    "CL_I": "CL",
    "Spec": "LSL",
}


def lookup(abbr: str) -> Term:
    """Glossary entry for an abbreviation (or one of its aliases)."""
    return TERMS[ALIASES.get(abbr, abbr)]


TOPICS: tuple[Topic, ...] = (
    Topic(
        "Moving range",
        "טווח נע (MR)",
        r"MR_i = \lvert x_i - x_{i-1} \rvert,\quad i = 2 \dots n",
        "The change between two consecutive results. The first result has no MR.",
        "השינוי בין שתי תוצאות עוקבות. לתוצאה הראשונה אין MR.",
        "Large jumps between consecutive samples can reveal sudden process changes.",
        "קפיצות גדולות בין דגימות עוקבות יכולות לחשוף שינוי פתאומי בתהליך.",
        "\u2066x = 10, 12, 11, 15, 13  ->  MR = 2, 1, 4, 2 (4 values for 5 results).",
        "\u2066x = 10, 12, 11, 15, 13  ->  MR = 2, 1, 4, 2 \u2069(4 ערכים עבור 5 תוצאות).",
    ),
    Topic(
        "Center line and average moving range",
        "קו מרכז וממוצע הטווח הנע",
        r"\bar{x} = \frac{1}{n}\sum x_i \qquad \overline{MR} = \frac{1}{n-1}\sum_{i=2}^{n} MR_i",
        "The mean is the expected level; MR-bar measures typical short-term variation.",
        "הממוצע הוא הרמה הצפויה; MR-bar מודד את השונות הרגילה לטווח קצר.",
        "Together they describe how the process normally behaves.",
        "יחד הם מתארים איך התהליך מתנהג בדרך כלל.",
        "Mean = 61 / 5 = 12.2;  MR-bar = (2 + 1 + 4 + 2) / 4 = 2.25.",
        "הממוצע: \u206661 / 5 = 12.2\u2069; MR-bar: \u2066(2 + 1 + 4 + 2) / 4 = 2.25\u2069.",
    ),
    Topic(
        "Individuals (I) chart limits",
        "גבולות גרף I",
        r"UCL_I,\ LCL_I = \bar{x} \pm 2.66\,\overline{MR} \qquad (2.66 = 3/d_2,\ d_2 = 1.128)",
        "About +/- 3 standard deviations around the mean, estimated from MR-bar.",
        "בערך 3 סטיות תקן מעל ומתחת לממוצע, לפי אומדן מ-MR-bar.",
        "A result outside these limits is unlikely by chance and deserves attention.",
        "תוצאה מחוץ לגבולות האלה לא סבירה במקרה, וכדאי לבדוק אותה.",
        "UCL = 12.2 + 2.66 x 2.25 = 18.185;  LCL = 12.2 - 5.985 = 6.215.",
        "\u05d2\u05d1\u05d5\u05dc \u05e2\u05dc\u05d9\u05d5\u05df: \u2066UCL = 12.2 + 2.66 x 2.25 "
        "= 18.185\u2069; "
        "\u05d2\u05d1\u05d5\u05dc \u05ea\u05d7\u05ea\u05d5\u05df: \u2066LCL = 12.2 - 5.985 = "
        "6.215\u2069.",
    ),
    Topic(
        "Moving range (MR) chart limits",
        "גבולות גרף MR",
        r"UCL_{MR} = 3.267\,\overline{MR} \qquad LCL_{MR} = 0 \qquad (3.267 = D_4)",
        "An MR above UCL_MR means an unusually large jump between two results.",
        "MR מעל UCL_MR פירושו קפיצה גדולה במיוחד בין שתי תוצאות.",
        "It detects sudden shifts even when both results are inside the I limits.",
        "הוא מזהה שינוי פתאומי גם כששתי התוצאות בתוך גבולות ה-I.",
        "UCL_MR = 3.267 x 2.25 = 7.351. A jump from 98.0 to 98.6 inside the spec can still be an "
        "MR signal if UCL_MR is 0.4.",
        "\u2066UCL_MR = 3.267 x 2.25 = 7.351\u2069. קפיצה מ-98.0 ל-98.6, בתוך המפרט, עדיין יכולה "
        "להיות אות MR אם \u2066UCL_MR = 0.4\u2069.",
    ),
    Topic(
        "Baseline acceptance gate (G1-G5)",
        "שער קבלת ה-baseline (G1-G5)",
        r"n \ge 30,\ \ LSL \le x_i \le USL,\ \ \overline{MR} > 0,\ \ "
        r"LCL_I \le x_i \le UCL_I,\ \ MR_i \le UCL_{MR}",
        "Limits are frozen only if the baseline is large enough, within spec and stable.",
        "הגבולות מוקפאים רק אם ה-baseline גדול מספיק, בתוך המפרט ויציב.",
        "Limits from an unstable baseline would hide real problems. No point is ever removed.",
        "גבולות מ-baseline לא יציב היו מסתירים בעיות אמיתיות. אף נקודה לא נמחקת.",
        "29 baseline results -> G1 fails and monitoring is blocked until the baseline is "
        "corrected outside the app.",
        "29 תוצאות baseline: G1 נכשל, וה-monitoring חסום עד שה-baseline יתוקן מחוץ לאפליקציה.",
    ),
    Topic(
        "OOT and OOS are independent",
        "OOT ו-OOS בלתי תלויים",
        r"oot = i\_signal \lor mr\_signal \qquad oos = (x < LSL) \lor (x > USL)",
        "OOT uses the frozen control limits; OOS uses only the specification.",
        "OOT משתמש בגבולות הבקרה הקפואים; OOS משתמש רק במפרט.",
        "A result can be OOT without OOS (early warning) or both (urgent).",
        "תוצאה יכולה להיות OOT בלי OOS (אזהרה מוקדמת), או שניהם (דחוף).",
        "Spec 96-100 %, UCL 98.3: a result of 98.7 is OOT but not OOS; a result of 95.7 below LCL "
        "is OOT and OOS.",
        "מפרט \u206696-100 %\u2069, \u2066UCL 98.3\u2069: תוצאה של 98.7 היא OOT אבל לא OOS; תוצאה "
        "של 95.7 מתחת ל-LCL היא OOT וגם OOS.",
    ),
    Topic(
        "Single-point rule and equality",
        "כלל נקודה בודדת ושוויון",
        r"x > UCL \Rightarrow \text{signal},\qquad x = UCL \Rightarrow \text{no signal}",
        "Strict inequalities, full precision, no tolerance. Rounding is for display only.",
        "אי-שוויון חזק, דיוק מלא, בלי סף סובלנות. עיגול רק לתצוגה.",
        "The same file always gives the same flags.",
        "אותו קובץ תמיד נותן אותם דגלים.",
        "UCL = 98.300: a result of exactly 98.300 is not flagged; 98.301 is.",
        "\u2066UCL = 98.300\u2069: תוצאה של בדיוק 98.300 לא מסומנת; 98.301 כן.",
    ),
)


# Key principles shown in the Knowledge Center (Phase 08B)
PRINCIPLES: tuple[tuple[str, str], ...] = (
    (
        "Statistical control limits are not specification limits. Control limits describe how "
        "the process usually behaves; specification limits define what is acceptable.",
        "גבולות בקרה סטטיסטיים אינם גבולות מפרט. גבולות הבקרה מתארים איך התהליך מתנהג בדרך "
        "כלל; גבולות המפרט קובעים מה מקובל.",
    ),
    (
        "A result can be within specification and still be statistically abnormal (OOT).",
        "תוצאה יכולה להיות בתוך המפרט ובכל זאת חריגה סטטיסטית (OOT).",
    ),
    (
        "An OOT signal is not proof of a manufacturing or analytical failure. It is a reason "
        "to look more closely, following the approved quality procedures.",
        "אות OOT אינו הוכחה לתקלה בייצור או בבדיקה. הוא סיבה לבדוק לעומק, לפי נהלי האיכות "
        "המאושרים.",
    ),
    (
        "This MVP uses single-point I and MR control-limit rules only. Run rules "
        "(Nelson / Western Electric) are not applied.",
        "ה-MVP משתמש רק בכללי נקודה בודדת לגבולות I ו-MR. כללי רצף "
        "(Nelson / Western Electric) לא מופעלים.",
    ),
    (
        "Control limits are calculated once from the accepted baseline and stay fixed during "
        "monitoring.",
        "גבולות הבקרה מחושבים פעם אחת מה-baseline המאושר, ונשארים קבועים לאורך ה-monitoring.",
    ),
)

# Educational investigation guidance shown in View Details (never a root cause or decision)
INVESTIGATION_STEPS: tuple[tuple[str, str], ...] = (
    (
        "Verify analytical result integrity (calculations, transcription, units).",
        "לוודא את תקינות התוצאה האנליטית (חישובים, העתקה, יחידות).",
    ),
    (
        "Review instrument performance (calibration, system suitability).",
        "לבדוק את ביצועי המכשיר (כיול, system suitability).",
    ),
    (
        "Review sample preparation (weighing, dilution, solutions).",
        "לבדוק את הכנת הדוגמה (שקילה, מיהול, תמיסות).",
    ),
    (
        "Compare consecutive measurements (the MR evidence).",
        "להשוות מדידות עוקבות (הראיות של ה-MR).",
    ),
    (
        "Review possible process changes (materials, equipment, operators).",
        "לבדוק שינויים אפשריים בתהליך (חומרים, ציוד, מפעילים).",
    ),
    (
        "Follow the applicable approved quality procedures.",
        "לפעול לפי נהלי האיכות המאושרים הרלוונטיים.",
    ),
)
INVESTIGATION_NOTE: tuple[str, str] = (
    "Educational guidance only. It does not identify a root cause and does not recommend "
    "release, rejection, retesting or production changes.",
    "הנחיה לימודית בלבד. היא לא מזהה סיבת שורש ולא ממליצה על שחרור, פסילה, בדיקה חוזרת "
    "או שינוי בייצור.",
)
