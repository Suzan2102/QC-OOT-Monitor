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


TERMS: dict[str, Term] = {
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
    "CL_MR": "CL",
    "LCL_MR": "LCL",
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
    ),
    Topic(
        "Center line and average moving range",
        "קו מרכז וממוצע הטווח הנע",
        r"\bar{x} = \frac{1}{n}\sum x_i \qquad \overline{MR} = \frac{1}{n-1}\sum_{i=2}^{n} MR_i",
        "The mean is the expected level; MR-bar measures typical short-term variation.",
        "הממוצע הוא הרמה הצפויה; MR-bar מודד את השונות הרגילה לטווח קצר.",
        "Together they describe how the process normally behaves.",
        "יחד הם מתארים איך התהליך מתנהג בדרך כלל.",
    ),
    Topic(
        "Individuals (I) chart limits",
        "גבולות גרף I",
        r"UCL_I,\ LCL_I = \bar{x} \pm 2.66\,\overline{MR} \qquad (2.66 = 3/d_2,\ d_2 = 1.128)",
        "About +/- 3 standard deviations around the mean, estimated from MR-bar.",
        "בערך 3 סטיות תקן מעל ומתחת לממוצע, לפי אומדן מ-MR-bar.",
        "A result outside these limits is unlikely by chance and deserves attention.",
        "תוצאה מחוץ לגבולות האלה לא סבירה במקרה, וכדאי לבדוק אותה.",
    ),
    Topic(
        "Moving range (MR) chart limits",
        "גבולות גרף MR",
        r"UCL_{MR} = 3.267\,\overline{MR} \qquad LCL_{MR} = 0 \qquad (3.267 = D_4)",
        "An MR above UCL_MR means an unusually large jump between two results.",
        "MR מעל UCL_MR פירושו קפיצה גדולה במיוחד בין שתי תוצאות.",
        "It detects sudden shifts even when both results are inside the I limits.",
        "הוא מזהה שינוי פתאומי גם כששתי התוצאות בתוך גבולות ה-I.",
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
    ),
    Topic(
        "OOT and OOS are independent",
        "OOT ו-OOS בלתי תלויים",
        r"oot = i\_signal \lor mr\_signal \qquad oos = (x < LSL) \lor (x > USL)",
        "OOT uses the frozen control limits; OOS uses only the specification.",
        "OOT משתמש בגבולות הבקרה הקפואים; OOS משתמש רק במפרט.",
        "A result can be OOT without OOS (early warning) or both (urgent).",
        "תוצאה יכולה להיות OOT בלי OOS (אזהרה מוקדמת), או שניהם (דחוף).",
    ),
    Topic(
        "Single-point rule and equality",
        "כלל נקודה בודדת ושוויון",
        r"x > UCL \Rightarrow \text{signal},\qquad x = UCL \Rightarrow \text{no signal}",
        "Strict inequalities, full precision, no tolerance. Rounding is for display only.",
        "אי-שוויון חזק, דיוק מלא, בלי סף סובלנות. עיגול רק לתצוגה.",
        "The same file always gives the same flags.",
        "אותו קובץ תמיד נותן אותם דגלים.",
    ),
)
