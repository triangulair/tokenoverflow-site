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
HOME_TITLE = "Jeremy Vital | Crypto Anti-Fraud, Python/SQL Tooling & AI Agent Workflows"
SITE_DESC = (
    "Crypto anti-fraud and technical operations, Python and SQL automation, "
    "and coding-agent workflows. Based in France (English and French)."
)
MULTICHAIN_TITLE = "multichain-claim-evidence | Design & Verification Overview"
MULTICHAIN_DESC = (
    "How multichain-claim-evidence builds and verifies a reproducible Form CWU-1 blockchain "
    "evidence annex for the Multichain liquidation in Singapore (HC/CWU 134/2025)."
)
GITHUB_URL = "https://github.com/triangulair"
LINKEDIN_URL = "https://www.linkedin.com/in/jeremy-vital-dev/"


def render_home() -> str:
    return (
        '<section class="intro"><h1 class="home-title">Jeremy Vital</h1>'
        '<p class="lede">I combine crypto anti-fraud and technical operations with Python and SQL '
        "automation and coding-agent workflows. In DeFi, I built a deposit anti-fraud workflow and "
        "supervised the technical support team at Ledgity. Earlier, I supervised a 10-person "
        "operations team and managed the external security audit partnership and developer "
        "coordination across veDAO and Velodrome. Before that, I spent three years as a full-stack "
        "developer at SKU Science building Python and SQL back-ends, REST APIs, and Stripe 3D "
        "Secure payments. "
        "Since July 2025, I also run multi-agent coding workflows with Python pre-execution guards "
        "and local TypeScript/SQLite tools. Based in France, working in English and French.</p></section>"
        '<section class="open-source" aria-labelledby="oss-heading"><h2 id="oss-heading">Open-Source Tools</h2>'
        '<ul class="project-list">'
        '<li class="project-item"><div class="project-head">'
        '<a class="project-link" href="/multichain-claim-evidence/">multichain-claim-evidence</a>'
        '<span class="project-meta">Python stdlib · PDF 1.4 · JSON-RPC</span></div>'
        '<p class="project-desc">Builds and verifies a reproducible blockchain evidence annex for '
        "Form CWU-1 in the Multichain Foundation liquidation in Singapore (HC/CWU 134/2025). "
        "Separates depegged holdings from unsettled outbound bridge transfers to reduce double-counting risk.</p></li>"
        '<li class="project-item"><div class="project-head">'
        f'<a class="project-link" href="{GITHUB_URL}/onchain-anomaly-checks">onchain-anomaly-checks</a>'
        '<span class="project-meta">Python · SQLite</span></div>'
        '<p class="project-desc">Zero-dependency Python and SQLite checks for deposit proof verification, '
        "ERC-20 outflow spikes, lagging or rate-limited JSON-RPC nodes, and duplicate security alerts.</p></li>"
        '<li class="project-item"><div class="project-head">'
        f'<a class="project-link" href="{GITHUB_URL}/Lighter-nov-2026-trace">Lighter-nov-2026-trace</a>'
        '<span class="project-meta">Python · DuneSQL</span></div>'
        '<p class="project-desc">Read-only on-chain reconciliation of the November 2026 Lighter Perps outflow. '
        "A zero-dependency Python script verifies tracked Ethereum transactions via public RPCs, while DuneSQL queries trace internal refunds.</p></li>"
        "</ul></section>"
    )


def render_multichain() -> str:
    return (
        '<article class="note">'
        '<header class="note-header">'
        '<a class="back-link" href="/">← Back to home</a>'
        "<h1>multichain-claim-evidence</h1>"
        '<p class="note-dek">A read-only Python tool that builds and verifies a blockchain evidence '
        "annex for Form CWU-1 in the Multichain Foundation liquidation in Singapore (HC/CWU 134/2025).</p>"
        '<div class="note-meta">'
        "<span>2026-12-19</span>"
        "<span>Python 3.10+ stdlib only</span>"
        f'<a href="{GITHUB_URL}/multichain-claim-evidence">github.com/triangulair/multichain-claim-evidence</a>'
        "</div></header>"
        '<div class="prose">'
        "<h2>Why it exists</h2>"
        "<p>Creditors of Multichain Foundation Ltd. (in compulsory liquidation, High Court of Singapore "
        "<code>HC/CWU 134/2025</code>) submit proofs of debt using <code>Form CWU-1</code>. If assets were "
        "stranded by the July 2023 bridge collapse, screenshots of an old web dashboard are weak supporting records.</p>"
        "<p>A useful technical annex states exact units per asset, separates provenance before and after the MPC drain, "
        "and lets an independent analyst re-check every figure against the chain. This tool grew out of preparing "
        "a technical evidence file for the Multichain liquidation, packaged so creditors can generate verifiable "
        "annexes locally.</p>"
        "<h2>What goes wrong in raw bridge claims</h2>"
        "<ul>"
        "<li><strong>Double counting across modes</strong>. When destination liquidity was insufficient, some "
        "bridge transfers left recipients holding representation tokens. Counting both the original outbound "
        "transfer and the resulting token balance overstates the exposure.</li>"
        "<li><strong>Wrong cutoff timestamp</strong>. The first Fantom MPC drain transaction on Ethereum settled on "
        "<code>2023-07-06 18:10:35 UTC</code> at block <code>17636491</code>, not on July 7 at midnight. "
        "Tokens bought on a DEX later that evening are secondary acquisitions and are flagged separately.</li>"
        "<li><strong>Local burns mistaken for bridges</strong>. Calling <code>withdraw()</code> on an "
        "<code>anyToken</code> burns to <code>0x0</code> locally without emitting a cross-chain swap event.</li>"
        "<li><strong>Silent archive failures</strong>. Free RPC nodes without 2023 historical state often fail "
        "or get misread as zero balance. Here, an unread state is logged as <code>UNREAD_ARCHIVE_STATE</code> "
        "and never coerced to zero.</li>"
        "</ul>"
        "<h2>How it works</h2>"
        "<p>The CLI uses only the Python standard library and never asks for a private key or sends a transaction. "
        "It separates exposures into two modes that are never added together:</p>"
        "<ul>"
        "<li><strong>Mode 1 (stranded balances)</strong>. Reads registered Multichain token balances on destination "
        "chains such as Fantom at three pinned historical blocks plus the chain head. It uses <code>finalized</code> "
        "on Ethereum and <code>latest</code> on Fantom, and checks <code>underlying()</code> reserves to flag "
        "redeemable tokens.</li>"
        "<li><strong>Mode 2 (unsettled outbound transfers)</strong>. Verifies user-supplied transaction receipts "
        "against registered Anyswap V4, V6, and Multichain V7 contracts to reject spoofed logs. It checks "
        "destination settlement by indexed hash or <code>swapoutID</code> and links any representation-token "
        "payout back to Mode 1 so it is counted once.</li>"
        "</ul>"
        "<p>Each historical anchor selects the last block strictly before its UTC snapshot cutoff. For the two "
        "2025 court dates, <code>00:00:00 UTC</code> is an explicit technical snapshot convention rather than "
        "a court registry filing timestamp:</p>"
        "<table>"
        "<thead><tr><th>Anchor</th><th>UTC snapshot cutoff</th><th>Ethereum block (&lt; cutoff)</th><th>Fantom block (&lt; cutoff)</th></tr></thead>"
        "<tbody>"
        "<tr><td><code>D1</code> · Pre-drain state</td><td>2023-07-06 18:10:35</td><td>17636490</td><td>65226333</td></tr>"
        "<tr><td><code>COMMENCEMENT</code> · 2025-04-13</td><td>2025-04-13 00:00:00</td><td>22256323</td><td>108191056</td></tr>"
        "<tr><td><code>WUO</code> · 2025-05-09</td><td>2025-05-09 00:00:00</td><td>22442219</td><td>109399299</td></tr>"
        "</tbody></table>"
        "<p>For externally owned accounts, an optional EIP-191 <code>personal_sign</code> signature demonstrates "
        "control of the address at signing time. A pure-Python <code>secp256k1</code> recovery verifies it offline.</p>"
        "<h2>Three reproducible outputs</h2>"
        "<p>Given identical inputs and pinned RPC responses, the tool produces byte-identical files stamped with "
        "the same SHA-256 manifest digest:</p>"
        "<ul>"
        "<li><code>claim_evidence.pdf</code>: a pure-stdlib PDF 1.4 A4 annex with a Page 1 reconciliation "
        "schedule and a coverage report. Per-exposure pages print every full 66-character transaction "
        "hash on its own line with a clickable explorer link.</li>"
        "<li><code>claim_evidence.json</code>: the canonical UTF-8 manifest and minimal RPC transcript for "
        "automated replay.</li>"
        "<li><code>claim_lines.csv</code>: one row per exposure formatted for spreadsheet or SQL review by a "
        "liquidation analyst.</li>"
        "</ul>"
        "<h2>Offline demo and independent verification</h2>"
        "<p>The demo runs offline on five synthetic edge cases with Python 3.10 or newer:</p>"
        '<div class="code-plate"><pre><code>python3 multichain_claim.py demo --out ./out\n'
        "python3 multichain_claim.py verify ./out/claim_evidence.json\n"
        'python3 multichain_claim.py verify ./out/live/claim_evidence.json --rpc "fantom=$FTM_RPC" --rpc "ethereum=$ETH_RPC"</code></pre></div>'
        "<p>Passing archive RPC endpoints to <code>verify</code> re-reads every receipt, pinned block hash, "
        "balance, and EIP-191 signature independently against the chain.</p>"
        '<p class="notice"><strong>Scope notice.</strong> This tool provides supporting technical evidence '
        "for a proof of debt. It does not replace Form CWU-1 or provide legal advice. Claim assessment and "
        "valuation are outside its scope.</p>"
        "</div></article>"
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
    mc_dir = DIST_DIR / "multichain-claim-evidence"
    mc_dir.mkdir(parents=True)
    (mc_dir / "index.html").write_text(
        render_page(
            tmpl,
            MULTICHAIN_TITLE,
            MULTICHAIN_DESC,
            "/multichain-claim-evidence/",
            "page-note",
            render_multichain(),
        ),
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
