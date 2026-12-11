#!/usr/bin/env python3
"""Build static GitHub Pages output with WOS mounted at <BASE_PATH>/wos."""

import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_WEBSITE = ROOT / "static-wos" / "website"
OUT_DIR = ROOT / "site"

EXCLUDED_DIRS = {"800"}
EXCLUDED_REL_FILES = {
    Path("home/comp15.mp4"),
    Path("home/comp15.m3u8"),
    Path("home/comp16.mp4"),
    Path("home/comp16.m3u8"),
    Path("home/comp16_h264.m3u8"),
}

SPA_SUBPAGES = [
    "careers",
    "collaboration",
    "campaignlist",
    "nft200",
    "nft200characters",
    "fmgallery",
    "freemint",
    "freeminting",
    "privacy",
    "terms",
]


def is_excluded_file(rel_file: Path) -> bool:
    if rel_file in EXCLUDED_REL_FILES:
        return True
    if rel_file.parent == Path("home") and rel_file.name.startswith("comp16_h264_") and rel_file.suffix == ".ts":
        return True
    if rel_file.parent == Path("genesis") and rel_file.suffix.lower() == ".png":
        return True
    return False


def copy_website(src: Path, dst: Path) -> None:
    for root, dirs, files in os.walk(src):
        rel_root = Path(root).relative_to(src)
        if rel_root == Path("."):
            dirs[:] = [d for d in dirs if d not in EXCLUDED_DIRS]
        target_dir = dst / rel_root
        target_dir.mkdir(parents=True, exist_ok=True)
        for filename in files:
            rel_file = rel_root / filename
            if is_excluded_file(rel_file):
                continue
            shutil.copy2(Path(root) / filename, target_dir / filename)


def patch_html(html: str, wos_base: str) -> str:
    attr_pattern = re.compile(
        r"""((?:href|src|action|content)\s*=\s*["'])/(?!/)""",
        re.IGNORECASE,
    )
    css_url_pattern = re.compile(
        r"""(url\(\s*["']?)/(?!/)""",
        re.IGNORECASE,
    )
    html = attr_pattern.sub(lambda m: m.group(1) + wos_base + "/", html)
    html = css_url_pattern.sub(lambda m: m.group(1) + wos_base + "/", html)

    base_js = json.dumps(wos_base)
    bootstrap = (
        f"<script>"
        f"window.__WOS_BASE__={base_js};"
        f"(function(){{"
        f"var r=sessionStorage.getItem('__wos_spa_redirect__');"
        f"if(r){{sessionStorage.removeItem('__wos_spa_redirect__');"
        f"if(r.indexOf({base_js}+'/')===0){{window.history.replaceState(null,'',r);}}}}"
        f"}})();"
        f"</script>"
    )
    return re.sub(r"(<head\b[^>]*>)", lambda m: m.group(1) + "\n    " + bootstrap, html, count=1, flags=re.IGNORECASE)


def patch_css(css: str, wos_base: str) -> str:
    css_url_pattern = re.compile(r"""(url\(\s*["']?)/(?!/)""", re.IGNORECASE)
    return css_url_pattern.sub(lambda m: m.group(1) + wos_base + "/", css)


def patch_main_js(js: str, wos_base: str) -> str:
    literal_replacements = [
        ('r.p="/"', f'r.p="{wos_base}/"'),
        (
            '_I.render((0,je.jsx)(G,{children:(0,je.jsx)(PI,{})}))',
            f'_I.render((0,je.jsx)(G,{{basename:"{wos_base}",children:(0,je.jsx)(PI,{{}})}}))',
        ),
        ('loadPath:"/locales/', f'loadPath:"{wos_base}/locales/'),
        ('addPath:"/locales/', f'addPath:"{wos_base}/locales/'),
        ('"/home/comp15_h264.m3u8"', f'"{wos_base}/home/comp15_h264.m3u8"'),
        ('"/200/api/merkle-proof/"', f'"{wos_base}/200/api/merkle-proof/"'),
        ('"/genesis/"', f'"{wos_base}/genesis/"'),
        (
            'concat("skuld"===n||"genesis"===n||"mock"===n?o:r,".png")',
            'concat("skuld"===n||"genesis"===n||"mock"===n?o:r,".webp")',
        ),
        ('"/skuld/', f'"{wos_base}/skuld/'),
        ('"/api/settings.json"', f'"{wos_base}/api/settings.json"'),
        ('href:"/"', f'href:"{wos_base}/"'),
        ('window.location.pathname="/nft200"', f'window.location.pathname="{wos_base}/nft200"'),
    ]
    for old, new in literal_replacements:
        if old not in js:
            raise RuntimeError(f"Expected pattern not found in main JS bundle: {old}")
        js = js.replace(old, new)

    js = re.sub(
        r'href:"/(careers|collaboration|whitepaper|campaignlist|myauction|privacy|terms|fmgallery|freeminting|nft200characters|auction|history|freemint\b)',
        lambda m: f'href:"{wos_base}/{m.group(1)}',
        js,
    )
    js = re.sub(
        r'window\.location\.href="/(nft200|login|inventory|userprofile|changepassword|#)',
        lambda m: f'window.location.href="{wos_base}/{m.group(1)}',
        js,
    )
    return js


def write_root_redirect(out_dir: Path, wos_base: str) -> None:
    target = f"{wos_base}/"
    target_js = json.dumps(target)
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <meta http-equiv="refresh" content="0; url={target}" />
    <title>Redirecting to World of Slaves...</title>
    <script>window.location.replace({target_js});</script>
</head>
<body>
    <p>Redirecting to <a href="{target}">{target}</a>...</p>
</body>
</html>
"""
    (out_dir / "index.html").write_text(html, encoding="utf-8")


def write_404_spa_fallback(out_dir: Path, wos_base: str) -> None:
    target = f"{wos_base}/"
    base_js = json.dumps(wos_base)
    target_js = json.dumps(target)
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <title>Redirecting...</title>
    <script>
        (function () {{
            var base = {base_js};
            var full = window.location.pathname + window.location.search + window.location.hash;
            if (window.location.pathname === base || window.location.pathname.indexOf(base + '/') === 0) {{
                sessionStorage.setItem('__wos_spa_redirect__', full);
            }}
            window.location.replace({target_js});
        }})();
    </script>
</head>
<body>
    <p>Redirecting to <a href="{target}">{target}</a>...</p>
</body>
</html>
"""
    (out_dir / "404.html").write_text(html, encoding="utf-8")


def main() -> None:
    base_path = os.environ.get("BASE_PATH", "").strip().rstrip("/")
    if base_path and not base_path.startswith("/"):
        base_path = "/" + base_path
    wos_base = f"{base_path}/wos"

    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    wos_dir = OUT_DIR / "wos"
    wos_dir.mkdir(parents=True, exist_ok=True)

    copy_website(SRC_WEBSITE, wos_dir)

    (OUT_DIR / ".nojekyll").write_text("", encoding="utf-8")
    write_root_redirect(OUT_DIR, wos_base)
    write_404_spa_fallback(OUT_DIR, wos_base)

    # Patch main HTML files
    patched_index = patch_html((wos_dir / "index.html").read_text(encoding="utf-8"), wos_base)
    (wos_dir / "index.html").write_text(patched_index, encoding="utf-8")

    nft200_path = wos_dir / "nft200.html"
    if nft200_path.exists():
        patched_nft200 = patch_html(nft200_path.read_text(encoding="utf-8"), wos_base)
        nft200_path.write_text(patched_nft200, encoding="utf-8")

    # Ensure clean HTTP 200 entry points for SPA sub-routes
    for route in SPA_SUBPAGES:
        route_dir = wos_dir / route
        route_dir.mkdir(parents=True, exist_ok=True)
        (route_dir / "index.html").write_text(patched_index, encoding="utf-8")

    # Patch CSS files
    for css_path in (wos_dir / "static" / "css").glob("*.css"):
        css_path.write_text(patch_css(css_path.read_text(encoding="utf-8"), wos_base), encoding="utf-8")

    # Patch main React bundle
    main_js_candidates = list((wos_dir / "static" / "js").glob("main.*.js"))
    if not main_js_candidates:
        raise RuntimeError("Could not find main.*.js in static/js")
    for js_path in main_js_candidates:
        js_path.write_text(patch_main_js(js_path.read_text(encoding="utf-8"), wos_base), encoding="utf-8")

    total_bytes = sum(p.stat().st_size for p in OUT_DIR.rglob("*") if p.is_file())
    print(f"Built GitHub Pages site at {OUT_DIR}")
    print(f"BASE_PATH={base_path or '/'} -> WOS_BASE={wos_base}")
    print(f"Total output size: {total_bytes / (1024 * 1024):.2f} MB")


if __name__ == "__main__":
    main()
