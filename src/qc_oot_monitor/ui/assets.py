"""Local visual assets (no network). The official logo is optional and never stored in Git.

Brand logo: put an authorised file at `<project>/assets/brand/logo.svg` or `logo.png`.
That folder is excluded by `.gitignore`. Without it, a neutral placeholder is shown.
"""

from __future__ import annotations

import base64
from pathlib import Path

ASSET_DIR = Path(__file__).resolve().parent / "assets"
BRAND_DIR_PARTS = ("assets", "brand")
BRAND_FILES = ("logo.svg", "logo.png")
_MIME = {".svg": "image/svg+xml", ".png": "image/png"}


def find_brand_logo(project_root: Path) -> Path | None:
    """The locally supplied logo file, or None when it is not present."""
    folder = project_root.joinpath(*BRAND_DIR_PARTS)
    for name in BRAND_FILES:
        candidate = folder / name
        if candidate.is_file():
            return candidate
    return None


def data_uri(path: Path) -> str:
    """Embed a local image as a data URI (no file is served, nothing is downloaded)."""
    mime = _MIME[path.suffix.lower()]
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def asset_uri(name: str) -> str:
    """Data URI of a bundled asset, for example `asset_uri("flask.svg")`."""
    return data_uri(ASSET_DIR / name)


def logo_uri(project_root: Path) -> tuple[str, bool]:
    """(data URI, is_official). Falls back to the neutral placeholder."""
    logo = find_brand_logo(project_root)
    if logo is None:
        return asset_uri("logo_placeholder.svg"), False
    return data_uri(logo), True
