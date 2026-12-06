"""Colour palette shared by the charts and the app (no Streamlit import)."""

from __future__ import annotations

NAVY = "#0B2545"
NAVY_2 = "#13315C"
TEAL = "#0F766E"
TURQUOISE = "#14B8A6"
SOFT_GRAY = "#F1F5F9"
SLATE = "#64748B"
INK = "#0F172A"
WHITE = "#FFFFFF"

BASELINE_COLOR = "#64748B"  # slate: reference period
CENTER_LINE_COLOR = NAVY
CONTROL_LIMIT_COLOR = TEAL
CONTROL_BAND_COLOR = "rgba(20, 184, 166, 0.08)"
SPEC_LIMIT_COLOR = "#DC2626"

# Category colours (D-024): emerald / amber / red / deep red
CATEGORY_COLORS: dict[str, str] = {
    "NORMAL": "#10B981",
    "OOT": "#F59E0B",
    "OOS": "#EF4444",
    "OOT_AND_OOS": "#991B1B",
}
CATEGORY_SYMBOLS: dict[str, str] = {
    "NORMAL": "circle",
    "OOT": "diamond",
    "OOS": "square",
    "OOT_AND_OOS": "x",
}
# Display labels. The stored category values do not change.
CATEGORY_LABELS: dict[str, str] = {
    "NORMAL": "Normal",
    "OOT": "OOT only",
    "OOS": "OOS only",
    "OOT_AND_OOS": "OOT & OOS",
}
# Short text drawn next to abnormal points in the charts
CATEGORY_SHORT: dict[str, str] = {
    "NORMAL": "",
    "OOT": "OOT",
    "OOS": "OOS",
    "OOT_AND_OOS": "OOT+OOS",
}
