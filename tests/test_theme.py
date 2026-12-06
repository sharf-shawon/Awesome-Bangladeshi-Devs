"""Regression tests for the site's theme configuration (issue #58)."""

import re
from pathlib import Path

BASE_TEMPLATE = Path(__file__).resolve().parents[1] / "site" / "_includes" / "base.njk"

DARK_MODE_RE = re.compile(
    r"darkMode\s*:\s*\[\s*['\"]selector['\"]\s*,\s*"
    r"['\"]\[data-theme=['\"]dark['\"]\]\s*['\"]\s*\]"
)


def test_tailwind_dark_mode_uses_the_explicit_theme_attribute():
    """`dark:` utilities must follow `data-theme`, not the OS preference.

    The page toggles `data-theme` on <html>. Without a custom selector,
    Tailwind defaults to the `prefers-color-scheme` media query, so visitors
    with a dark OS get dark cards and header on a white page.
    """
    html = BASE_TEMPLATE.read_text(encoding="utf-8")
    assert DARK_MODE_RE.search(html), (
        'Tailwind must bind its dark variant to [data-theme="dark"]'
    )


def test_tailwind_config_runs_after_the_cdn_script():
    """The Play CDN only accepts `tailwind.config` once it has loaded."""
    html = BASE_TEMPLATE.read_text(encoding="utf-8")
    assert "tailwind.config" in html, "Tailwind config block is missing"
    assert html.index("tailwind.config") > html.index("cdn.tailwindcss.com")
