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
HOME_TITLE = 'Jeremy Vital · On-chain evidence tools and coding-agent guardrails'
SITE_DESC = 'Jeremy Vital writes Python tools that read blockchain data and turn it into evidence anyone can re-check. Based in France, working in English and French.'
MULTICHAIN_TITLE = 'multichain-claim-evidence · Jeremy Vital'
MULTICHAIN_DESC = 'A stdlib-only Python tool that helps Multichain creditors build a verifiable evidence file for Form CWU-1. Anyone can re-check it offline or against their own RPC endpoints.'
GITHUB_URL = "https://github.com/triangulair"
LINKEDIN_URL = "https://www.linkedin.com/in/jeremy-vital-dev/"


def render_home() -> str:
    return '<section class="intro"><h1 class="home-title">Jeremy Vital</h1><p class="lede">I write Python tools that read blockchain data and turn it into evidence anyone can re-check. Based in France, working in English and French.</p><p class="intro-body">I spent three years at SKU Science (2018–2021) working full-stack on a B2B supply chain SaaS. The stack was Python, SQL and React, with Stripe 3D Secure for payments. In 2022, I worked on a 10-person ops team at Velodrome Finance and veDAO. We ran anti-bot and anti-Sybil launches for tens of thousands of users. I was also the liaison with security auditors. At Ledgity in 2023, I set up the rewards and airdrop program and its fraud prevention controls. I also led the bilingual FR/EN technical support team.</p><p class="intro-body">Since July 2025, I\'ve also been running coding-agent workflows with Claude Code, Codex and Gemini. My Python guardrails filter commands, paths and secrets before anything executes.</p></section><section class="open-source" aria-labelledby="oss-heading"><h2 id="oss-heading">Open-Source Tools</h2><ul class="project-list"><li class="project-item"><div class="project-head"><a class="project-link" href="/multichain-claim-evidence/">multichain-claim-evidence</a> <span class="project-meta">Python stdlib · PDF 1.4 · JSON-RPC</span></div><p class="project-desc">Helps creditors in the Multichain liquidation put together a verifiable evidence file for Form CWU-1. Anyone can re-check it offline or against their own RPC endpoints.</p></li><li class="project-item"><div class="project-head"><a class="project-link" href="https://github.com/triangulair/onchain-anomaly-checks">onchain-anomaly-checks</a> <span class="project-meta">Python · SQLite</span></div><p class="project-desc">Verifies ERC-20 deposit receipts with token-contract, finality, and (tx_hash, log_index) replay checks, flags outflow spikes and split-drain velocity, verifies pool reserves against internal accounting, and audits public JSON-RPC endpoints for silent blind spots.</p></li><li class="project-item"><div class="project-head"><a class="project-link" href="https://github.com/triangulair/Lighter-nov-2026-trace">Lighter-nov-2026-trace</a> <span class="project-meta">Python · DuneSQL</span></div><p class="project-desc">A read-only reconciliation on Ethereum L1 of the outflows tied to the November 2026 Lighter Perps incident. It tracks cross-chain flows through Midgard, filters out address poisoning and checks results directly against public RPCs.</p></li></ul></section>'


def render_multichain() -> str:
    return '<article class="note"><header class="note-header"><a class="back-link" href="/">← Back to home</a><h1>multichain-claim-evidence</h1><p class="note-dek">A stdlib-only Python tool that helps Multichain creditors build a verifiable evidence file for Form CWU-1.</p><div class="note-meta"><span>2026-12-19</span> · <span>Python 3.10+ stdlib only</span> · <a href="https://github.com/triangulair/multichain-claim-evidence">github.com/triangulair/multichain-claim-evidence</a></div></header><div class="prose"><h2>Why it exists</h2><p>Multichain Foundation Ltd. is in compulsory liquidation in the High Court of Singapore, under case <code>HC/CWU 134/2025</code>. Creditors file their claims on <code>Form CWU-1</code>. This tool turns a wallet\'s bridge history into evidence anyone can verify line by line.</p><p>The first drain of the Fantom MPC bridge landed on Ethereum on 2023-07-06 at 18:10:35 UTC, in block 17636491. Each historical anchor in the table below uses the last block strictly before its UTC cutoff. So <code>D1</code> reads block 17636490, the state right before the drain.</p><h2>What goes wrong in raw bridge claims</h2><ul><li>A local <code>withdraw()</code> on an <code>anyToken</code> burns to <code>0x0</code> without any cross-chain swap event. It looks like a bridge exit, but nothing crossed chains.</li><li>Archive nodes sometimes fail silently. The tool logs these reads as <code>UNREAD_ARCHIVE_STATE</code> and never coerces them to zero.</li><li>A balance stranded on one chain and an unsettled transfer can describe the same funds. Counting both doubles the claim.</li><li>Pre-drain and post-drain activity end up in the same total.</li></ul><h2>How it works</h2><p>The tool has two modes.</p><p><strong>Mode 1</strong> reads stranded balances on Fantom and on destination chains. It queries three pinned historical blocks plus the chain head. At the head it uses <code>finalized</code> on Ethereum and <code>latest</code> on Fantom. It also checks <code>underlying()</code> reserves.</p><p><strong>Mode 2</strong> covers unsettled outbound transfers. Each one is verified against the Anyswap V4, Anyswap V6 and Multichain V7 contracts. Settlement on the destination chain is matched by indexed hash or by <code>swapoutID</code>. When the payout was a representation token, the tool links it back to Mode 1 so the same funds aren\'t counted twice.</p><table><thead><tr><th>Anchor</th><th>Milestone</th><th>UTC cutoff</th><th>Ethereum block (&lt; cutoff)</th><th>Fantom block (&lt; cutoff)</th></tr></thead><tbody><tr><td><code>D1</code></td><td>Pre-drain cutoff</td><td>2023-07-06 18:10:35</td><td>17636490</td><td>65226333</td></tr><tr><td><code>COMMENCEMENT</code></td><td>Liquidation commencement</td><td>2025-04-13 00:00:00</td><td>22256323</td><td>108191056</td></tr><tr><td><code>WUO</code></td><td>Winding-up order</td><td>2025-05-09 00:00:00</td><td>22442219</td><td>109399299</td></tr></tbody></table><p>For the two 2025 court dates, <code>00:00:00 UTC</code> is a technical snapshot convention.</p><p>A claimant can add an optional EIP-191 <code>personal_sign</code> signature to prove control of the address. The tool verifies it offline with pure-Python <code>secp256k1</code> recovery. That means zero third-party cryptographic dependency to audit.</p><h2>Three reproducible outputs</h2><ul><li><code>claim_evidence.pdf</code>: an A4 annex in PDF 1.4, written with the standard library only. It prints full 66-character transaction hashes with clickable explorer links.</li><li><code>claim_evidence.json</code>: a canonical UTF-8 manifest with a minimal RPC transcript. Its SHA-256 digest shows whether anything changed.</li><li><code>claim_lines.csv</code>: the claim lines as plain CSV.</li></ul><h2>Offline demo and independent verification</h2><p>Three commands cover the whole loop.</p><div class="code-plate"><pre><code>python3 multichain_claim.py demo --out ./out\npython3 multichain_claim.py verify ./out/claim_evidence.json\npython3 multichain_claim.py verify ./out/live/claim_evidence.json --rpc "fantom=$FTM_RPC" --rpc "ethereum=$ETH_RPC"</code></pre></div><p>The first command builds a demo dossier offline. The second re-checks that dossier without touching the network. The third takes a real dossier from a live run and re-verifies it against your own archive RPC endpoints, so you don\'t have to trust mine.</p><p class="notice"><strong>Scope notice.</strong> This tool produces supporting technical evidence only. It is not legal advice and does not replace Form CWU-1. It is not affiliated with Multichain Foundation Ltd. or its liquidators.</p></div></article>'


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
