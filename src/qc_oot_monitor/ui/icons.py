"""Thin line icons (inline SVG, 24 x 24, 1.5 px stroke) - one consistent style, no Streamlit.

The icons are drawn for this project. Each call sets the stroke colour explicitly.
"""

from __future__ import annotations

import base64
import html

ICONS: dict[str, str] = {
    "dashboard": '<rect x="3.5" y="3.5" width="7" height="9" rx="1.5"/>'
    '<rect x="13.5" y="3.5" width="7" height="5" rx="1.5"/>'
    '<rect x="13.5" y="11.5" width="7" height="9" rx="1.5"/>'
    '<rect x="3.5" y="15.5" width="7" height="5" rx="1.5"/>',
    "donut": '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4"/>'
    '<path d="M12 3.5V8M20.5 12H16"/>',
    "alert": '<path d="M12 4 21 19.5H3Z"/><path d="M12 10v4.5M12 17.2v.1"/>',
    "octagon": '<path d="M8.3 3.5h7.4l4.8 4.8v7.4l-4.8 4.8H8.3l-4.8-4.8V8.3Z"/>'
    '<path d="M12 8v5M12 16.2v.1"/>',
    "check": '<circle cx="12" cy="12" r="8.5"/><path d="m8.2 12.4 2.6 2.6 5-5.4"/>',
    "compass": '<circle cx="12" cy="12" r="8.5"/><path d="m15.2 8.8-1.9 4.5-4.5 1.9 1.9-4.5Z"/>',
    "upload": '<path d="M12 15V4.5M8 8.5l4-4 4 4"/>'
    '<path d="M4.5 14.5v4a1.5 1.5 0 0 0 1.5 1.5h12a1.5 1.5 0 0 0 1.5-1.5v-4"/>',
    "limits": '<path d="M3.5 6.5h17M3.5 17.5h17" stroke-dasharray="2.2 2.2"/><path d="M3.5 12h17"/>'
    '<circle cx="9" cy="12" r="1.2"/><circle cx="15" cy="9.5" r="1.2"/>',
    "pulse": '<path d="M3 12h4l2.4-5.5 4 11 2.4-5.5H21"/>',
    "line_chart": '<path d="M4 4v16h16"/><path d="m7.5 14.5 3.5-4 3 2.5 4.5-6"/>',
    "range_chart": '<path d="M4 4v16h16"/><path d="M8.5 17v-3M12.5 17V9M16.5 17v-5.5"/>',
    "search": '<circle cx="10.8" cy="10.8" r="6.3"/><path d="m20 20-4.6-4.6"/>',
    "book": '<path d="M4 5.5A1.5 1.5 0 0 1 5.5 4H11v16H5.5A1.5 1.5 0 0 1 4 18.5Z"/>'
    '<path d="M20 5.5A1.5 1.5 0 0 0 18.5 4H13v16h5.5a1.5 1.5 0 0 0 1.5-1.5Z"/>',
    "info": '<circle cx="12" cy="12" r="8.5"/><path d="M12 11v5M12 8v.1"/>',
    "flask": '<path d="M9.5 3.5h5M10.5 3.5v6l-5.3 9.2A1.5 1.5 0 0 0 6.5 21h11a1.5 1.5 0 0 0 1.3-2.3'
    'L13.5 9.5v-6"/><path d="M7.6 15h8.8"/>',
    "molecule": '<circle cx="6" cy="7" r="2"/><circle cx="18" cy="7" r="2"/>'
    '<circle cx="12" cy="17.5" r="2"/>'
    '<path d="M7.9 7.6h8.2M7 8.8l3.9 7M17 8.8l-3.9 7"/>',
}


def svg(name: str, size: int = 20, color: str = "#0F766E") -> str:
    """Standalone SVG markup for a named icon (stroke colour baked in)."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.5" '
        f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</svg>'
    )


def icon(name: str, size: int = 20, color: str = "#0F766E", label: str | None = None) -> str:
    """Icon as an <img> with an SVG data URI.

    Streamlit's `st.html` sanitiser removes inline <svg> elements, but keeps images, so the icon
    is embedded as an image. Decorative (empty alt) unless `label` is given.
    """
    encoded = base64.b64encode(svg(name, size, color).encode("utf-8")).decode("ascii")
    alt = html.escape(label or "", quote=True)
    return (
        f'<img class="ico ico-{name}" src="data:image/svg+xml;base64,{encoded}" width="{size}" '
        f'height="{size}" alt="{alt}"{"" if label else ' aria-hidden="true"'}>'
    )
