#!/usr/bin/env python3
"""Static site generator for tokenoverflow.xyz."""

from __future__ import annotations

import html
import shutil
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent
DIST_DIR = ROOT / "dist"
SITE_URL = "https://tokenoverflow.xyz"
SITE_TITLE = "tokenoverflow"
HOME_TITLE = "Jeremy Vital | Anti-Fraud, Crypto Operations & Technical Support (Python / SQL)"
SITE_DESC = (
    "Anti-fraud controls, crypto operations, and L2/L3 technical & API support. "
    "Python, SQL, Stripe 3D Secure. Based in France; open to Switzerland and EU remote (FR/EN)."
)
GITHUB_URL = "https://github.com/triangulair"
LINKEDIN_URL = "https://www.linkedin.com/in/jeremy-vital-dev/"


def render_home() -> str:
    return (
        '<section class="intro"><h1 class="home-title">Jeremy Vital</h1>'
        '<p class="lede">Anti-fraud controls, crypto operations, and L2/L3 technical and API support, '
        "backed by 3 years as a permanent full-stack developer at SKU Science "
        "(2018 to 2021: Python, SQL, React, Stripe 3D Secure, Selenium) and DeFi security and launch operations "
        "at Ledgity (2023) and Velodrome (2022). Based in France, available in English and French across "
        "European remote roles and French-speaking Switzerland.</p></section>"
        '<section class="open-source" aria-labelledby="oss-heading"><h2 id="oss-heading">Selected Open-Source</h2>'
        '<ul class="project-list">'
        '<li class="project-item"><div class="project-head">'
        f'<a class="project-link" href="{GITHUB_URL}/onchain-anomaly-checks">onchain-anomaly-checks</a>'
        '<span class="project-meta">Python · SQLite</span></div>'
        '<p class="project-desc">Deterministic Python stdlib and SQLite rules for deposit proof verification, '
        "ERC-20 outflow anomaly detection, public JSON-RPC read-state auditing, and deduplicated security alert triage.</p></li>"
        '<li class="project-item"><div class="project-head">'
        f'<a class="project-link" href="{GITHUB_URL}/Lighter-nov-2026-trace">Lighter-nov-2026-trace</a>'
        '<span class="project-meta">Python · DuneSQL</span></div>'
        '<p class="project-desc">Reproducible on-chain reconciliation of the 10.4M USDC Lighter Perps outflow: '
        "87 Ethereum transactions verified directly against public RPCs using a zero-dependency Python script and DuneSQL queries.</p></li>"
        '</ul></section>'
    )


def render_page(tmpl: Template, title: str, desc: str, path: str, body_class: str, content: str) -> str:
    return tmpl.substitute(
        page_title=html.escape(title),
        meta_description=html.escape(desc),
        canonical_url=html.escape(f"{SITE_URL}{path}"),
        body_class=body_class,
        github_url=html.escape(GITHUB_URL),
        linkedin_url=html.escape(LINKEDIN_URL),
        main_content=content,
    )


def main() -> None:
    tmpl = Template((ROOT / "templates" / "base.html").read_text(encoding="utf-8"))
    if DIST_DIR.is_symlink():
        raise RuntimeError("Refusing to remove symlink dist path")
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True)
    (DIST_DIR / "index.html").write_text(
        render_page(tmpl, HOME_TITLE, SITE_DESC, "/", "page-home", render_home()),
        encoding="utf-8",
    )
    nf = '<section class="not-found"><h1>Page not found</h1><p>No page exists at this path. Return to the <a href="/">home page</a>.</p></section>'
    (DIST_DIR / "404.html").write_text(
        render_page(tmpl, f"404 · {SITE_TITLE}", "Page not found.", "/404.html", "page-404", nf),
        encoding="utf-8",
    )
    shutil.copy2(ROOT / "static" / "style.css", DIST_DIR / "style.css")
    if (ROOT / "CNAME").is_file():
        shutil.copy2(ROOT / "CNAME", DIST_DIR / "CNAME")
    print(f"Built site into {DIST_DIR}")


if __name__ == "__main__":
    main()
