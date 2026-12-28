#!/usr/bin/env python3
"""Patch the static Altísima mirror for P0-4: missing assets, OpenTable, wp-json."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

IMAGE_REMAP = {
    "/wp-content/uploads/2021/06/Altisima-Winery-logo_horizontalFinaL_OL_2.10.2021.png":
        "/wp-content/uploads/2021/06/cropped-Altisima-Winery-logo_Email2-scaled-1080x555.png",
    "/wp-content/uploads/2020/08/horticulture-vegetable-produce-image.jpg":
        "/wp-content/uploads/2024/08/20230314_Altisima_Food_Drink-23-1024x684.jpg",
    "/wp-content/uploads/2020/08/woman-portrait-quote.png":
        "/wp-content/uploads/2020/08/woman-portrait-quote.jpg",
    "/wp-content/uploads/2020/08/avatar-female-1.jpg":
        "/wp-content/uploads/2020/08/avatar-female-1.jpg",
    "/wp-content/uploads/2020/08/avatar-female-2.jpg":
        "/wp-content/uploads/2020/08/avatar-female-2.jpg",
    "/wp-content/uploads/2020/08/avatar-male-1.jpg":
        "/wp-content/uploads/2020/08/avatar-male-1.jpg",
    "/wp-content/uploads/2020/08/avatar-male-2.jpg":
        "/wp-content/uploads/2020/08/avatar-male-2.jpg",
    "/wp-content/uploads/2020/08/avatar-female-3.jpg":
        "/wp-content/uploads/2020/08/avatar-female-3.jpg",
    "/wp-content/uploads/2020/08/avatar-male-3.jpg":
        "/wp-content/uploads/2020/08/avatar-male-3.jpg",
}

# Horizontal logo img: force clean attributes when rewriting the homepage logo.
LOGO_IMG_RE = re.compile(
    r'<img([^>]*?)src="/wp-content/uploads/2021/06/Altisima-Winery-logo_horizontalFinaL_OL_2\.10\.2021\.png"([^>]*?)/?>',
    re.I,
)

OPENTABLE_SCRIPT_RE = re.compile(
    r"(?:<div class=\"opentable-wrapper\">\s*)?"
    r"<script[^>]+src=['\"]//www\.opentable\.com/widget/reservation/loader\?[^'\"]+['\"][^>]*>\s*</script>"
    r"(?:\s*</div>)?",
    re.I,
)

OPENTABLE_CTA = (
    '<div class="opentable-wrapper altisima-opentable-cta">'
    '<a class="elementor-button elementor-button-link elementor-size-sm altisima-reserve-btn" '
    'href="https://www.opentable.com/restaurant/profile/1238563" '
    'target="_blank" rel="noopener noreferrer" '
    'aria-label="Reserve a table at Gaspar\'s Restaurant on OpenTable">'
    '<span class="elementor-button-content-wrapper">'
    '<span class="elementor-button-text">Reserve a Table on OpenTable</span>'
    '</span></a></div>'
)

# Drop discovery/API link tags that 403 on the static host.
WP_JSON_LINK_RE = re.compile(
    r'<link[^>]+href="/wp-json/[^"]*"[^>]*/?>',
    re.I,
)
XMLRPC_LINK_RE = re.compile(
    r'<link[^>]+href="/xmlrpc\.php[^"]*"[^>]*/?>',
    re.I,
)
# Compact combined link line on many pages:
API_W_LINK_RE = re.compile(
    r'<link rel="https://api\.w\.org/" href="/wp-json/"\s*/?>',
    re.I,
)

STATIC_JS_TAG = (
    '<script id="altisima-static-js" src="/js/altisima-static.js" defer></script>\n'
)

OPENTABLE_CSS = """
/* Fast OpenTable CTA (replaces hanging remote widget loader) */
.altisima-opentable-cta {
  width: 100%;
  max-width: 1000px;
  margin: 0 auto;
  display: flex;
  justify-content: center;
  padding: 8px 16px 24px;
}
.altisima-reserve-btn {
  display: inline-flex !important;
  align-items: center;
  justify-content: center;
  min-height: 48px;
  padding: 14px 28px !important;
  background: #1a472a !important;
  color: #fff !important;
  border-radius: 4px;
  text-decoration: none !important;
  font-weight: 600;
  letter-spacing: 0.02em;
  transition: background 0.2s ease, transform 0.2s ease;
}
.altisima-reserve-btn:hover,
.altisima-reserve-btn:focus {
  background: #14351f !important;
  color: #fff !important;
  transform: translateY(-1px);
}
"""


def patch_logo_img(html: str) -> str:
    def repl(m: re.Match) -> str:
        return (
            '<img decoding="async" loading="lazy" width="1080" height="555" '
            'src="/wp-content/uploads/2021/06/cropped-Altisima-Winery-logo_Email2-scaled-1080x555.png" '
            'class="attachment-full size-full" '
            'alt="Altísima Winery logo — eagle with outstretched wings and elegant wordmark" '
            'style="width:100%;max-width:540px;height:auto;" />'
        )

    return LOGO_IMG_RE.sub(repl, html)


def ensure_static_js(html: str) -> str:
    if "altisima-static.js" in html:
        return html
    # Insert before </body>
    if "</body>" in html.lower():
        return re.sub(r"</body>", STATIC_JS_TAG + "</body>", html, count=1, flags=re.I)
    return html + STATIC_JS_TAG


def ensure_opentable_css(html: str) -> str:
    if "altisima-reserve-btn" in html and ".altisima-reserve-btn" in html:
        return html
    if "altisima-opentable-cta" not in html and "opentable.com/widget" not in html:
        # Page never had OpenTable — still inject CSS only when CTA present after patch
        pass
    if "/* OpenTable widget centering" in html:
        return html.replace(
            "/* OpenTable widget centering (desktop + mobile) */",
            OPENTABLE_CSS + "\n/* OpenTable widget centering (desktop + mobile) */",
            1,
        )
    # Fallback: inject before </head>
    if "</head>" in html.lower():
        return re.sub(
            r"</head>",
            f"<style id=\"altisima-opentable-cta-css\">{OPENTABLE_CSS}</style>\n</head>",
            html,
            count=1,
            flags=re.I,
        )
    return html


def strip_wp_api_links(html: str) -> str:
    html = WP_JSON_LINK_RE.sub("", html)
    html = XMLRPC_LINK_RE.sub("", html)
    html = API_W_LINK_RE.sub("", html)
    # Clean doubled spaces left in compact head lines
    html = re.sub(r"(<link[^>]+>){2,}", lambda m: m.group(0), html)
    return html


def remap_images(html: str) -> str:
    # Special-case homepage horizontal logo with proper attributes
    html = patch_logo_img(html)
    for old, new in IMAGE_REMAP.items():
        if old != new:
            html = html.replace(old, new)
    return html


def replace_opentable(html: str) -> str:
    if "opentable.com/widget/reservation/loader" not in html:
        return html
    html = OPENTABLE_SCRIPT_RE.sub(OPENTABLE_CTA, html)
    # Any residual loader references
    html = re.sub(
        r"<script[^>]+opentable\.com/widget/reservation/loader[^>]*>\s*</script>",
        OPENTABLE_CTA,
        html,
        flags=re.I,
    )
    return ensure_opentable_css(html)


def patch_file(path: Path) -> bool:
    original = path.read_text(encoding="utf-8", errors="replace")
    html = original
    html = remap_images(html)
    html = replace_opentable(html)
    html = strip_wp_api_links(html)
    html = ensure_static_js(html)
    if html != original:
        path.write_text(html, encoding="utf-8")
        return True
    return False


def main() -> None:
    files = [ROOT / "index.html"] + sorted((ROOT / "public").rglob("*.html"))
    # Skip plugin/theme html if any
    files = [f for f in files if "wp-content/plugins" not in str(f) and "wp-content/themes" not in str(f)]
    changed = 0
    for f in files:
        if patch_file(f):
            changed += 1
            print(f"patched {f.relative_to(ROOT)}")
    print(f"done: {changed}/{len(files)} files changed")


if __name__ == "__main__":
    main()
