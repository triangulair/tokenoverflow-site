#!/usr/bin/env python3
"""Static site generator for tokenoverflow.xyz."""

from __future__ import annotations

import datetime
import html
import re
import shutil
from dataclasses import dataclass
from pathlib import Path
from string import Template
from xml.sax.saxutils import escape as xml_escape

import markdown

ROOT = Path(__file__).resolve().parent
DIST_DIR = ROOT / "dist"
SITE_URL = "https://tokenoverflow.xyz"
SITE_TITLE = "tokenoverflow"
SITE_DESC = "Jeremy Vital: security tooling, read-only on-chain investigations, and pragmatic Python automation."
GITHUB_URL = "https://github.com/triangulair"
LINKEDIN_URL = "https://www.linkedin.com/in/jeremy-vital-dev/"
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")


@dataclass(frozen=True)
class Note:
    slug: str
    title: str
    date: datetime.date
    summary: str
    tags: tuple[str, ...]
    body_html: str


def parse_note(path: Path, md: markdown.Markdown) -> Note | None:
    slug = path.stem
    if not SLUG_RE.fullmatch(slug):
        raise ValueError(f"Invalid note slug: {slug!r}")
    raw = path.read_text(encoding="utf-8")
    if not raw.startswith("---\n") or "\n---\n" not in raw:
        raise ValueError(f"Invalid frontmatter in {path.name}")
    head, body = raw.split("\n---\n", 1)
    meta: dict[str, str] = {}
    for line in head.splitlines()[1:]:
        if line.strip():
            key, sep, val = line.partition(":")
            if not sep:
                raise ValueError(f"Malformed frontmatter line in {path.name}: {line!r}")
            meta[key.strip().lower()] = val.strip()
    if meta.get("draft", "").lower() == "true":
        return None
    for req in ("title", "date", "summary"):
        if not meta.get(req):
            raise ValueError(f"Missing required field {req!r} in {path.name}")
    tags = tuple(t.strip() for t in meta.get("tags", "").split(",") if t.strip())
    md.reset()
    return Note(slug, meta["title"], datetime.date.fromisoformat(meta["date"]), meta["summary"], tags, md.convert(body.strip()))


def render_tags(tags: tuple[str, ...]) -> str:
    return '<ul class="tag-list">' + "".join(f'<li class="tag">{html.escape(t)}</li>' for t in tags) + "</ul>" if tags else ""


def render_home(notes: list[Note]) -> str:
    entries = "".join(
        f'<li class="note-entry"><time class="note-date" datetime="{n.date.isoformat()}">{n.date.isoformat()}</time>'
        f'<div class="note-body"><a class="note-link" href="/notes/{n.slug}/">{html.escape(n.title)}</a>'
        f'<p class="note-summary">{html.escape(n.summary)}</p>{render_tags(n.tags)}</div></li>'
        for n in notes
    )
    notes_section = (
        f'<section class="notes-index" aria-labelledby="notes-heading"><h2 id="notes-heading">Field Notes</h2>'
        f'<ol class="note-list">{entries}</ol></section>'
        if entries
        else ""
    )
    return (
        '<section class="intro"><p class="lede">Independent technical showcase by <strong>Jeremy Vital</strong>: '
        "read-only on-chain investigations, crypto anti-fraud, and pragmatic Python tooling. "
        f'<a href="{LINKEDIN_URL}">LinkedIn</a> · <a href="{GITHUB_URL}">GitHub</a>.</p></section>'
        '<section class="open-source" aria-labelledby="oss-heading"><h2 id="oss-heading">Selected Open-Source</h2>'
        '<ul class="project-list">'
        '<li class="project-item"><div class="project-head">'
        f'<a class="project-link" href="{GITHUB_URL}/Lighter-nov-2026-trace">Lighter-nov-2026-trace</a>'
        '<span class="project-meta">Python · DuneSQL</span></div>'
        '<p class="project-desc">Public cross-chain trace of the 10.4M USDC Lighter Perps outflow: '
        "87 Ethereum transactions verified directly against public RPCs using a zero-dependency Python script and DuneSQL queries (structured with AI assistance).</p></li>"
        '<li class="project-item"><div class="project-head">'
        f'<a class="project-link" href="{GITHUB_URL}/onchain-anomaly-checks">onchain-anomaly-checks</a>'
        '<span class="project-meta">Python · SQLite</span></div>'
        '<p class="project-desc">Four deterministic read-only anomaly checks: '
        "deposit proof verification, ERC-20 outflow spikes, RPC read-state auditing, and deduplicated CISA KEV alert triage, "
        "built only on the Python standard library and SQLite (structured with AI assistance).</p></li>"
        '<li class="project-item"><div class="project-head">'
        f'<a class="project-link" href="{GITHUB_URL}/spartacus-deflect-multichain-writeup">spartacus-deflect-multichain-writeup</a>'
        '<span class="project-meta">On-Chain · Write-up</span></div>'
        '<p class="project-desc">Anonymized on-chain investigation of treasury flows during the Multichain bridge incident: '
        "Etherscan and DeBank reconciliation, off-UI liquidity tracing, and smart contract analysis.</p></li>"
        '</ul></section>'
        f"{notes_section}"
    )


def render_note(note: Note, newer: Note | None, older: Note | None) -> str:
    iso = note.date.isoformat()
    links = [
        f'<a class="pager-link pager-{cls}" href="/notes/{target.slug}/">'
        f'<span class="pager-dir">{label}</span><span>{html.escape(target.title)}</span></a>'
        for cls, label, target in (("newer", "Newer", newer), ("older", "Older", older))
        if target is not None
    ]
    pager = f'<nav class="note-pager" aria-label="Adjacent notes">{"".join(links)}</nav>' if links else ""
    back_svg = (
        '<svg class="back-icon" width="14" height="14" viewBox="0 0 14 14" aria-hidden="true">'
        '<path d="M9 2.5L4.5 7 9 11.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="square"/></svg>'
    )
    return (
        '<article class="note"><header class="note-header">'
        f'<a class="back-link" href="/">{back_svg}All notes</a>'
        f"<h1>{html.escape(note.title)}</h1>"
        f'<p class="note-dek">{html.escape(note.summary)}</p>'
        f'<div class="note-meta"><time class="note-date" datetime="{iso}">{iso}</time>'
        f"{render_tags(note.tags)}</div></header>"
        f'<div class="prose">{note.body_html}</div>{pager}</article>'
    )


def render_feed(notes: list[Note]) -> str:
    updated = f"{notes[0].date.isoformat()}T00:00:00Z" if notes else datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT00:00:00Z")
    entries = "\n".join(
        f'  <entry><title>{xml_escape(n.title)}</title><link href="{SITE_URL}/notes/{n.slug}/"/>'
        f'<id>{SITE_URL}/notes/{n.slug}/</id><updated>{n.date.isoformat()}T00:00:00Z</updated>'
        f'<summary>{xml_escape(n.summary)}</summary><content type="html">{xml_escape(n.body_html)}</content></entry>'
        for n in notes
    )
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n<feed xmlns="http://www.w3.org/2005/Atom">\n'
        f'  <title>{SITE_TITLE}</title><link href="{SITE_URL}/"/><link href="{SITE_URL}/feed.xml" rel="self"/>\n'
        f'  <id>{SITE_URL}/</id><updated>{updated}</updated><author><name>Jeremy Vital ({SITE_TITLE})</name></author>\n{entries}\n</feed>\n'
    )


def render_page(tmpl: Template, title: str, desc: str, path: str, body_class: str, content: str, has_notes: bool) -> str:
    nav_notes_aria = ' aria-current="page"' if body_class == "page-home" else ""
    return tmpl.substitute(
        page_title=html.escape(title), meta_description=html.escape(desc),
        canonical_url=html.escape(f"{SITE_URL}{path}"), body_class=body_class,
        feed_head='\n<link rel="alternate" type="application/atom+xml" title="tokenoverflow" href="/feed.xml">' if has_notes else "",
        nav_notes=f'<a class="nav-notes"{nav_notes_aria} href="/#notes-heading">Notes</a>\n      ' if has_notes else "",
        og_type="article" if body_class == "page-note" else "website",
        nav_rss='\n      <a href="/feed.xml">RSS</a>' if has_notes else "",
        footer_rss='\n    <a href="/feed.xml">RSS feed</a>' if has_notes else "",
        main_content=content,
    )


def main() -> None:
    tmpl = Template((ROOT / "templates" / "base.html").read_text(encoding="utf-8"))
    md = markdown.Markdown(
        extensions=["fenced_code", "codehilite", "tables"],
        extension_configs={"codehilite": {"css_class": "codehilite", "guess_lang": False}},
    )
    notes = sorted(
        (n for p in sorted((ROOT / "content" / "notes").glob("*.md")) if (n := parse_note(p, md)) is not None),
        key=lambda n: (n.date, n.slug),
        reverse=True,
    )
    has_notes = bool(notes)
    if DIST_DIR.exists():
        if DIST_DIR.resolve() != (ROOT / "dist").resolve():
            raise RuntimeError("Refusing to remove unexpected dist path")
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True)
    (DIST_DIR / "index.html").write_text(render_page(tmpl, SITE_TITLE, SITE_DESC, "/", "page-home", render_home(notes), has_notes), encoding="utf-8")
    for idx, note in enumerate(notes):
        out = DIST_DIR / "notes" / note.slug
        out.mkdir(parents=True, exist_ok=True)
        body = render_note(note, notes[idx - 1] if idx > 0 else None, notes[idx + 1] if idx + 1 < len(notes) else None)
        (out / "index.html").write_text(render_page(tmpl, f"{note.title} · {SITE_TITLE}", note.summary, f"/notes/{note.slug}/", "page-note", body, has_notes), encoding="utf-8")
    home_label = "field notes index" if has_notes else "home page"
    nf = f'<section class="not-found"><h1>Page not found</h1><p>No page exists at this path. Return to the <a href="/">{home_label}</a>.</p></section>'
    (DIST_DIR / "404.html").write_text(render_page(tmpl, f"404 · {SITE_TITLE}", "Page not found.", "/404.html", "page-404", nf, has_notes), encoding="utf-8")
    if has_notes:
        (DIST_DIR / "feed.xml").write_text(render_feed(notes), encoding="utf-8")
    shutil.copy2(ROOT / "static" / "style.css", DIST_DIR / "style.css")
    if (ROOT / "CNAME").is_file():
        shutil.copy2(ROOT / "CNAME", DIST_DIR / "CNAME")
    print(f"Built {len(notes)} notes into {DIST_DIR}")


if __name__ == "__main__":
    main()
