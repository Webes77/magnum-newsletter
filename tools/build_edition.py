#!/usr/bin/env python3
"""Build one This Week in AI edition from an edition JSON file and two images.

Reads edition.json (schema in tools/EDITION-SCHEMA.md), copies the hero and
Magnum images into assets/YYYY-MM-DD/, writes the dated issue page with the
structure of the 23 August 2026 edition in the
Magnum AI house style (29 September 2026), and sets the 1200x630 preview.

The hero and the preview are standing images (assets/standing/hero-cartoon.jpg and
assets/standing/preview.jpg, the same every edition) unless --hero or
--preview is given. The Magnum image is the only one that changes weekly.
It does not touch index.html, issues.json or git. Publishing is the job of
tools/publish_weekly_issue.py, which validates and pushes.

Usage:
    python3 tools/build_edition.py \
        --edition /path/to/edition.json \
        --magnum /path/to/magnum.png \
        [--hero /path/to/hero.png] [--preview /path/to/preview.jpg] \
        --repo /home/user/magnum-newsletter \
        [--out /path/for/finished.html] [--check]

--check runs the same validation the publisher runs and exits 1 on failure,
so copy problems are caught before anything is committed.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

BASE_URL = "https://webes77.github.io/magnum-newsletter"
# Since 1 November 2026 (James: "every newsletter has at least some picture" at the top),
# the page opens on a standing banner, the same every edition, cut from the share card's cartoon.
BANNER_FROM = "2026-11-01"
BANNER_URL = f"{BASE_URL}/assets/standing/banner.jpg"
BANNER_ALT = "Cartoon of a beach cafe table where a laptop works through a spreadsheet beside a Magnum AI coffee cup while a seagull eyes a croissant"
PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
STALE_RE = re.compile(r"\b(last week|this week|yesterday|earlier today|prior edition|previous issue)\b", re.I)
EM_DASH = "—"

REQUIRED_TOP = ("date", "display_date", "title", "dek", "hero_alt", "opener", "index", "sections", "signoff")
SOURCE_REQUIRED = ("The Newsline", "Looking Sideways", "The Odd One")  # must carry a source when present
SOURCE_NONE = ("Prompt of the Week", "The Magnum")  # never carry one
# Since 25 October 2026 (James): every story opens with three plain lines, and every
# story carries a picture. Older editions keep the rules they were built under.
RULES_FROM = "2026-10-25"
BRIEF_REQUIRED = ("The Newsline", "Looking Sideways", "The Win", "Tool of the Week")
# Round two, same day: the headline is the "what it is", so the brief carries why,
# what to do, and James's own verdict. Every story is said once.
BRIEF_KEYS = (("what", "What it is"), ("why", "Why it matters"), ("do", "What to do"), ("take", "My take"))
BRIEF_NEEDS = ("why", "do", "take")
BRIEF_MAX_WORDS = 30
HEADLINE_MAX_WORDS = 12
OPENER_MAX_WORDS = 80
DETAIL_MAX_WORDS = {"The Newsline": 170, "Looking Sideways": 170, "Tool of the Week": 170, "The Win": 280,
                    "The Odd One": 60, "Prompt of the Week": 60, "The Magnum": 60}
SPECIAL_NEWSLINE_MAX_WORDS = 450
PICTURE_REQUIRED = ("The Newsline", "Looking Sideways", "The Win", "Tool of the Week")
SECTION_ORDER = ("The Newsline", "Looking Sideways", "The Win", "Tool of the Week", "Prompt of the Week", "The Odd One", "The Magnum")

CSS = """    :root { --paper:#FBFBF9; --paper-2:#FFFFFF; --navy:#1F2A37; --ink:#1E1B17; --body:#1E1B17; --char:#1E1B17; --mute:#45433E; --rust:#EF4029; --coral-text:#C63A2A; --coral-bright:#FF6F5E; --tint:#FBE1D8; --on-navy:#F4F1EA; --on-navy-mute:#C8CDD3; --hair:#DADAD5; --display:'Oswald','Arial Narrow','Liberation Sans Narrow',sans-serif; --sans:'IBM Plex Sans',Arial,system-ui,sans-serif; --mono:'IBM Plex Mono',ui-monospace,'Courier New',monospace; color-scheme:light; }
    *,*::before,*::after { box-sizing:border-box; margin:0; padding:0; }
    html,body { background:#FBFBF9; color-scheme:light; }
    body { color:var(--body); font-family:var(--sans); font-size:17px; font-weight:500; line-height:1.65; -webkit-font-smoothing:antialiased; -webkit-text-size-adjust:100%; overflow-wrap:break-word;font-weight:500}
    .page { max-width:720px; margin:0 auto; background:#FBFBF9; }
    .masthead { background:var(--navy); color:var(--on-navy); border-bottom:4px solid var(--coral-bright); padding:26px 28px 28px; }
    .masthead-meta { display:flex; justify-content:space-between; gap:16px; flex-wrap:wrap; }
    .masthead-meta span { color:var(--coral-bright); font-family:var(--mono); font-size:12px; font-weight:500; letter-spacing:.22em; text-transform:uppercase; }
    .masthead-meta span + span { color:var(--on-navy-mute); }
    .masthead-title { margin-top:14px; color:var(--on-navy); font-family:var(--display); font-size:44px; font-weight:700; line-height:.95; text-transform:uppercase; }
    .hero-img,.magnum-img,.magnum-video { display:block; width:100%; height:auto; }
    .content { padding:36px 28px 0; }
    .date-line { margin-bottom:24px; color:var(--coral-text); font-family:var(--display); font-size:17px; font-weight:700; letter-spacing:.06em; text-transform:uppercase; }
    .opener-block { margin-bottom:44px; padding:22px 26px; background:var(--paper-2); border:2px solid var(--ink); }
    .opener-text { margin-bottom:16px; color:var(--char); font-size:17px; font-style:italic; line-height:1.7; }
    .opener-text:last-of-type { margin-bottom:24px; }
    .index-label { display:flex; align-items:center; gap:12px; margin-bottom:12px; color:var(--coral-text); font-family:var(--mono); font-size:12px; letter-spacing:.22em; text-transform:uppercase; }
    .index-label::after { content:""; flex:1; height:1px; background:var(--ink); }
    .index-list { list-style:none; }
    .index-list li { position:relative; padding-left:18px; color:var(--char); font-size:15.5px; line-height:1.6; margin-bottom:8px; }
    .index-list li::before { content:'\\00B7'; position:absolute; left:2px; color:var(--rust); font-weight:700; }
    .section { padding:0 0 48px; }
    .section-label { display:flex; align-items:center; gap:12px; margin-bottom:14px; color:var(--coral-text); font-family:var(--display); font-size:19px; font-weight:700; letter-spacing:.06em; text-transform:uppercase; }
    .section-label::after { content:""; flex:1; height:1px; background:var(--ink); }
    .section-headline { margin-bottom:20px; color:var(--ink); font-family:var(--display); font-size:34px; font-weight:600; line-height:1.05; text-transform:uppercase; }
    .section-headline em { font-style:normal; color:var(--rust); }
    .brief { margin:0 0 20px; }
    .brief p { margin:0 0 12px; color:var(--ink); font-size:17.5px; line-height:1.6; }
    .brief p strong { font-weight:700; }
    .brief p.take { margin-top:16px; padding:14px 16px; background:var(--tint); border-left:4px solid var(--rust); font-size:17px; }
    .brief p.take strong { display:block; margin-bottom:4px; color:var(--ink); font-family:var(--display); font-size:15px; font-weight:600; letter-spacing:.06em; text-transform:uppercase; }
    .edition-head { padding:26px 28px 6px; }
    .banner-img { display:block; width:100%; height:auto; margin:0 0 18px; border:2px solid var(--ink); background:var(--paper-2); }
    .edition-box { margin-top:14px; padding:18px 20px; border:2px solid var(--ink); background:#FFFFFF; }
    .edition-kicker { color:var(--coral-text); font-family:var(--display); font-size:19px; font-weight:700; letter-spacing:.06em; text-transform:uppercase; }
    .edition-greeting { color:var(--ink); font-size:20px; font-weight:700; line-height:1.4; }
    .edition-hook { margin-top:10px; color:var(--body); font-size:17px; line-height:1.65; }
    .edition-box .edition-kicker { margin-top:22px; padding-top:18px; border-top:1px solid var(--hair); }
    .edition-list { margin:12px 0 0; padding:0; list-style:none; }
    .edition-list li { margin:0 0 12px; }
    .edition-list a { display:block; color:var(--ink); font-size:17px; font-weight:600; line-height:1.45; text-decoration:none; }
    .edition-list a span { margin-right:6px; color:var(--coral-text); font-family:var(--display); font-weight:700; }
    .quiet .section-headline { font-family:var(--sans); font-size:28px; font-weight:700; line-height:1.22; text-transform:none; letter-spacing:-.005em; }
    .sec-num { margin-right:4px; }
    .opener-plain { margin:0 0 36px; padding-bottom:26px; border-bottom:2px solid var(--ink); }
    .opener-plain p { margin-bottom:12px; color:var(--body); font-size:17px; line-height:1.7; }
    .opener-plain p:last-child { margin-bottom:0; }
    .copy-btn { margin-left:12px; padding:6px 12px; border:2px solid var(--ink); background:var(--coral-bright); color:var(--ink); font-family:var(--mono); font-size:12px; font-weight:500; letter-spacing:.12em; text-transform:uppercase; cursor:pointer; }
    .copy-btn:active { background:var(--paper-2); }
    .prompt-row { display:flex; align-items:center; justify-content:space-between; margin:24px 0 10px; }
    .prompt-row .prompt-label { margin:0; }
    .signoff-who { display:flex; align-items:center; gap:16px; margin-top:20px; }
    .signoff-who img { width:76px; height:76px; object-fit:cover; object-position:30% 30%; border:2px solid var(--ink); border-radius:50%; }
    .signoff-who p { color:var(--ink); font-family:var(--display); font-size:20px; font-weight:600; line-height:1.2; }
    .signoff-who p span { display:block; color:var(--mute); font-family:var(--sans); font-size:14px; font-weight:400; }
    .quiet .source-credit { font-family:var(--sans); font-size:12.5px; letter-spacing:0; text-transform:none; }
    .quiet .source-link { font-family:var(--sans); font-size:15px; font-weight:600; letter-spacing:0; text-transform:none; text-decoration:underline; text-underline-offset:4px; }
    .body-text p { margin-bottom:16px; color:var(--body); font-size:17px; line-height:1.7; }
    .body-text p:last-child { margin-bottom:0; }
    .body-text.lead { margin-bottom:20px; }
    .tool-link { display:inline-block; min-height:44px; margin-top:20px; color:var(--coral-text); font-size:15.5px; font-weight:600; line-height:44px; text-decoration:underline; text-decoration-thickness:1px; text-underline-offset:4px; overflow-wrap:anywhere; }
    .tool-link:hover { color:var(--ink); }
    .source-figure { margin:0 0 22px; }
    .source-img { display:block; width:100%; height:auto; border:2px solid var(--ink); background:var(--paper-2); }
    .source-credit { margin-top:8px; color:var(--mute); font-family:var(--mono); font-size:11px; letter-spacing:.18em; text-transform:uppercase; }
    .source-link { display:inline-block; min-height:44px; margin-top:20px; color:var(--coral-text); font-family:var(--mono); font-size:12px; font-weight:500; letter-spacing:.18em; line-height:1.6; padding:12px 0; text-transform:uppercase; text-decoration:none; overflow-wrap:anywhere; }
    .source-link:hover { color:var(--ink); text-decoration:underline; text-underline-offset:4px; }
    .prompt-label { margin:24px 0 10px; color:var(--coral-text); font-family:var(--display); font-size:17px; font-weight:700; letter-spacing:.06em; text-transform:uppercase; }
    .prompt-box { margin:0 0 20px; padding:18px 20px; overflow-wrap:anywhere; background:var(--paper-2); border:2px solid var(--ink); }
    .prompt-box pre { margin:0; color:var(--char); font-family:var(--mono); font-size:13px; line-height:1.75; white-space:pre-wrap; word-break:break-word; }
    .prompt-use,.magnum-take { color:var(--char); font-size:15.5px; line-height:1.7; }
    .prompt-use strong,.magnum-take strong { color:var(--coral-text); font-family:var(--display); font-size:17px; font-weight:700; letter-spacing:.06em; text-transform:uppercase; }
    .magnum-img,.magnum-video { margin:0 0 18px; border:2px solid var(--ink); background:var(--paper-2); }
    .magnum-take { padding-top:14px; border-top:1px solid var(--hair); }
    .magnum-steps { margin:0 0 24px; padding-left:22px; color:var(--body); font-size:17px; line-height:1.7; }
    .magnum-steps li { margin-bottom:8px; padding-left:4px; }
    .magnum-after { margin-bottom:22px; }
    .signoff { margin:0 28px; padding:36px 0 44px; border-top:2px solid var(--ink); }
    .signoff-body { margin-bottom:16px; color:var(--body); font-size:17px; line-height:1.7; }
    .signoff-details { margin-top:22px; color:var(--mute); font-family:var(--mono); font-size:12px; letter-spacing:.18em; line-height:2; text-transform:uppercase; }
    .signoff-details a { color:var(--coral-text); text-decoration:none; }
    .signoff-details a:hover { text-decoration:underline; }
    .footer { padding:22px 28px; background:var(--navy); text-align:center; }
    .footer p { color:var(--on-navy-mute); font-family:var(--mono); font-size:11px; letter-spacing:.18em; line-height:1.7; text-transform:uppercase; }
    .footer a { color:var(--on-navy); }
    @media (max-width:600px) {
      .masthead { padding:20px 20px 22px; }
      .masthead-meta { flex-direction:column; gap:4px; }
      .masthead-title { font-size:36px; }
      .content { padding:30px 20px 0; }
      .opener-block { padding:18px 18px; }
      .section { padding-bottom:40px; }
      .section-headline { font-size:28px; }
      .edition-head { padding:22px 20px 4px; }
      .quiet .section-headline { font-size:25px; }
      .prompt-box { padding:14px 14px; }
      .prompt-box pre { font-size:12px; line-height:1.7; }
      .signoff { margin:0 20px; padding:32px 0 36px; }
    }
    @media print {
      html,body { background:#fff; }
      .masthead,.footer { -webkit-print-color-adjust:exact; print-color-adjust:exact; }
      .prompt-box { break-inside:avoid; }
    }"""


def esc(text: str) -> str:
    return html.escape(text, quote=False)


def attr(text: str) -> str:
    return html.escape(text, quote=True)


# Every heading carries one coral word (Magnum AI house style). An optional
# per-section "accent" key names the word; otherwise the longest word that is
# not a filler word is chosen. Purely presentational: the heading text itself
# is unchanged.
ACCENT_SKIP = {
    "about", "after", "again", "against", "always", "because", "before", "being", "between", "could",
    "doesn't", "every", "first", "from", "have", "into", "isn't", "just", "nobody", "nothing", "other",
    "really", "should", "something", "still", "that", "their", "there", "these", "they", "this", "those",
    "through", "until", "what", "when", "where", "which", "while", "with", "without", "would", "your",
}


def accent_heading(text: str, accent: str | None = None) -> str:
    words = list(re.finditer(r"[A-Za-z0-9][A-Za-z0-9'\u2019-]*", text))
    if not words:
        return esc(text)
    pick = None
    if accent:
        pick = next((w for w in words if w.group(0).lower() == accent.lower()), None)
    if pick is None:
        def score(w: re.Match) -> int:
            word = w.group(0).lower()
            bare = re.sub(r"['\u2019]s$", "", word)
            return -1 if word in ACCENT_SKIP or len(words) > 1 and len(bare) < 3 else len(bare)
        best = max(score(w) for w in words)
        pick = next(w for w in words if score(w) == best)
    a, b = pick.span()
    return f"{esc(text[:a])}<em>{esc(text[a:b])}</em>{esc(text[b:])}"


def paragraphs(items: list[str], cls: str | None = None) -> str:
    c = f' class="{cls}"' if cls else ""
    return "\n".join(f"          <p{c}>{esc(p)}</p>" for p in items)


def load_edition(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    missing = [k for k in REQUIRED_TOP if k not in data]
    if missing:
        raise ValueError(f"edition.json is missing: {', '.join(missing)}")
    date.fromisoformat(data["date"])
    labels = [s["label"] for s in data["sections"]]
    for label in labels:
        if label not in SECTION_ORDER:
            raise ValueError(f"unknown section label: {label}")
    if labels != [l for l in SECTION_ORDER if l in labels]:
        raise ValueError(f"sections out of order; expected the order {', '.join(SECTION_ORDER)}")
    for must in ("The Newsline", "Tool of the Week", "Prompt of the Week", "The Magnum"):
        if must not in labels:
            raise ValueError(f"required section missing: {must}")
    return data


def publisher_domain(url: str) -> str:
    host = (urlparse(url).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def render_source_image(src: dict) -> list[str]:
    url = src["image"]
    return [
        '        <figure class="source-figure">',
        f'          <img class="source-img" src="{attr(url)}" alt="{attr(src.get("image_alt", ""))}" '
        'loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.style.display=\'none\'" />',
        f'          <figcaption class="source-credit">Image: {esc(publisher_domain(url))}</figcaption>',
        "        </figure>",
    ]


def prompt_block(label: str, text: str, copy: bool) -> list[str]:
    if copy:
        head = (f'        <div class="prompt-row"><p class="prompt-label">{esc(label)}</p>'
                '<button class="copy-btn" type="button" data-copy>Copy</button></div>')
    else:
        head = f'        <p class="prompt-label">{esc(label)}</p>'
    return [head, f'        <div class="prompt-box"><pre>{esc(text)}</pre></div>']


def render_section(s: dict, magnum_url: str, new: bool = False, num: int = 0) -> str:
    label = s["label"]
    tag = "h1" if label == "The Newsline" else "h2"
    src = s.get("source") or {}
    sid = f' id="s{num:02d}"' if new and num else ""
    shown = f'<span class="sec-num">{num:02d}</span> {esc(label)}' if new and num else esc(label)
    out = [
        f'      <section class="section"{sid}>',
        f'        <p class="section-label">{shown}</p>',
        f'        <{tag} class="section-headline">{accent_heading(s["headline"], s.get("accent"))}</{tag}>',
    ]
    brief = []
    if s.get("brief"):
        if new:
            brief.append('        <div class="brief">')
            for key, name in BRIEF_KEYS:
                if s["brief"].get(key):
                    cls = ' class="take"' if key == "take" else ""
                    sep = "" if key == "take" else "."
                    brief.append(f'          <p{cls}><strong>{name}{sep}</strong> {esc(s["brief"][key])}</p>')
            brief.append("        </div>")
        else:
            brief.append('        <dl class="brief">')
            for key, name in BRIEF_KEYS:
                if s["brief"].get(key):
                    brief.append(f'          <div class="brief-row {key}"><dt>{name}</dt><dd>{esc(s["brief"][key])}</dd></div>')
            brief.append("        </dl>")
    if not new:
        out += brief
    if src.get("image"):
        out += render_source_image(src)
    elif s.get("illustration"):
        out += [
            '        <figure class="source-figure">',
            f'          <img class="source-img" src="{attr(s["illustration"])}" alt="{attr(s.get("illustration_alt", ""))}" loading="lazy" />',
            f'          <figcaption class="source-credit">{esc(s.get("illustration_credit") or "Illustration: Magnum AI")}</figcaption>',
            "        </figure>",
        ]
    # The Win is a story, so it tells the story first and the lesson after (James, 7 Nov 2026).
    story_first = label == "The Win" and bool(s.get("client"))
    # Since 15 November 2026 (James): a story says what happened before it says why it
    # matters. "lead" is one to three plain paragraphs shown above the brief.
    if new and s.get("lead") and label != "The Magnum" and not story_first:
        out += ['        <div class="body-text lead">', paragraphs(s["lead"]), "        </div>"]
    if new and label != "The Magnum" and not story_first:
        out += brief
    media = []
    if label == "The Magnum":
        if s.get("video_url"):
            poster = s.get("video_poster")
            # Without a poster, #t=0.1 makes Safari and iOS show the first frame instead of a blank box.
            src_url = s["video_url"] if poster or "#" in s["video_url"] else s["video_url"] + "#t=0.1"
            poster_attr = f' poster="{attr(poster)}"' if poster else ""
            media.append(
                f'        <video class="magnum-video" controls preload="metadata" playsinline{poster_attr} '
                f'aria-label="{attr(s["image_alt"])}"><source src="{attr(src_url)}" '
                f'type="video/mp4" /></video>'
            )
        else:
            media.append(f'        <img class="magnum-img" src="{magnum_url}" alt="{attr(s["image_alt"])}" />')
        if new:
            out += media + brief
    out += [
        '        <div class="body-text">',
        paragraphs(s.get("paragraphs", [])),
        "        </div>",
    ]
    if new and story_first:
        out += brief
    if s.get("paste"):
        out += prompt_block(s.get("paste_label") or "Paste this into any AI", s["paste"], new)
    if label == "Tool of the Week":
        link = s["link"]
        out.append(f'        <a class="tool-link" href="{attr(link["url"])}">{esc(link["text"])}</a>')
    if label == "Prompt of the Week":
        out += prompt_block("Prompt", s["prompt"], new)
        out += [
            '        <div class="body-text">',
            '          <p class="prompt-use"><strong>Use it for</strong><br />' + "<br />".join(esc(u) for u in s["use"]) + "</p>",
            "        </div>",
        ]
    if label == "The Magnum":
        video_prompt = s.get("video_prompt")
        if s.get("prompt"):
            out += prompt_block("The image prompt" if video_prompt else "Prompt", s["prompt"], new)
        if s.get("steps"):
            out.append('        <p class="prompt-label">How to use it</p>')
            out.append('        <ol class="magnum-steps">' + "".join(f"<li>{esc(x)}</li>" for x in s["steps"]) + "</ol>")
        if s.get("after"):
            out += ['        <div class="body-text magnum-after">', paragraphs(s["after"]), "        </div>"]
        if video_prompt:
            out += prompt_block("The video prompt", video_prompt, new)
        if not new:
            out += media
        # Optional since 6 Dec 2026: a link to something live the Magnum built (first used for a working prototype).
        if s.get("link"):
            link = s["link"]
            out.append(f'        <a class="tool-link" href="{attr(link["url"])}" target="_blank" rel="noopener">{esc(link["text"])}</a>')
        if s.get("take"):
            out.append(f'        <p class="magnum-take">Take from it:<br />{esc(s["take"])}</p>')
    if src.get("url"):
        out.append(
            f'        <a class="source-link" href="{attr(src["url"])}" target="_blank" rel="noopener">'
            f'{esc(src.get("text", ""))} &rarr;</a>'
        )
    out.append("      </section>")
    return "\n".join(out)


COPY_JS = """  <script>
  document.querySelectorAll('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var pre = b.parentNode.nextElementSibling.querySelector('pre');
      var text = pre.textContent;
      var done = function () { b.textContent = 'Copied'; setTimeout(function () { b.textContent = 'Copy'; }, 1800); };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () { fallback(); });
      } else { fallback(); }
      function fallback() {
        var r = document.createRange(); r.selectNodeContents(pre);
        var sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(r);
        try { document.execCommand('copy'); done(); } catch (e) {}
      }
    });
  });
  </script>"""


def render(data: dict, hero_url: str, magnum_url: str) -> str:
    d = data["date"]
    issue_url = f"{BASE_URL}/issues/{d}.html"
    preview_url = f"{BASE_URL}/assets/previews/{d}.jpg"
    full_title = f"This Week in AI, {data['display_date']} | {data['title']} | Magnum AI"
    index_items = "\n".join(
        f'          <li>{esc(i["label"])} &middot; {esc(i["line"])}</li>' for i in data["index"]
    )
    new = data["date"] >= RULES_FROM
    sections = "\n\n".join(render_section(s, magnum_url, new, n) for n, s in enumerate(data["sections"], 1))
    signoff = "\n".join(f'      <p class="signoff-body">{esc(p)}</p>' for p in data["signoff"])
    if new:
        contents = "\n".join(
            f'          <li><a href="#s{n:02d}"><span>{n:02d}</span> {esc(sec["headline"])}</a></li>'
            for n, sec in enumerate(data["sections"], 1)
        )
        banner = (f'      <img class="banner-img" src="{BANNER_URL}" alt="{attr(BANNER_ALT)}" />\n'
                  if d >= BANNER_FROM else "")
        top = f"""    <div class="edition-head">
{banner}      <p class="date-line">{esc(data['display_date'])}</p>
      <div class="edition-box">
        <p class="edition-greeting">{esc(data.get('greeting', 'Happy Sunday.'))}</p>
{paragraphs(data['opener']).replace('          <p', '        <p class="edition-hook"')}
        <p class="edition-kicker">In this edition</p>
        <ol class="edition-list">
{contents}
        </ol>
      </div>
    </div>
    <div class="content quiet">"""
        who = f"""      <div class="signoff-who"><img src="{hero_url}" alt="{attr(data['hero_alt'])}" /><p>James Wheable<span>Magnum AI, Gold Coast</span></p></div>"""
        script = COPY_JS
    else:
        top = f"""    <img class="hero-img" src="{hero_url}" alt="{attr(data['hero_alt'])}" />
    <div class="content">
      <p class="date-line">{esc(data['display_date'])}</p>
      <div class="opener-block">
{paragraphs(data['opener'], 'opener-text').replace('          <p', '        <p')}
        <p class="index-label">In this edition:</p>
        <ul class="index-list">
{index_items}
        </ul>
      </div>"""
        who = ""
        script = ""
    return f"""<!DOCTYPE html>
<html lang="en" style="background:#FBFBF9;">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0" />
  <meta name="format-detection" content="telephone=no" />
  <title>{esc(full_title)}</title>
  <meta name="description" content="{attr(data['dek'])}" />
  <link rel="canonical" href="{issue_url}" />
  <meta property="og:type" content="article" />
  <meta property="og:url" content="{issue_url}" />
  <meta property="og:title" content="{attr(full_title)}" />
  <meta property="og:description" content="{attr(data['dek'])}" />
  <meta property="og:image" content="{preview_url}" />
  <meta property="og:image:secure_url" content="{preview_url}" />
  <meta property="og:image:type" content="image/jpeg" />
  <meta property="og:image:width" content="1200" />
  <meta property="og:image:height" content="630" />
  <meta property="og:image:alt" content="{attr(data['hero_alt'])}" />
  <meta property="og:site_name" content="Magnum AI" />
  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{attr(full_title)}" />
  <meta name="twitter:description" content="{attr(data['dek'])}" />
  <meta name="twitter:image" content="{preview_url}" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <meta name="color-scheme" content="light" />
  <link href="https://fonts.googleapis.com/css2?family=Oswald:wght@500;600;700&amp;family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;1,400&amp;family=IBM+Plex+Mono:wght@400;500&amp;display=swap" rel="stylesheet" />
  <style>
{CSS}
  </style>
</head>
<body style="background:#FBFBF9;">
  <main class="page">
    <header class="masthead">
      <div class="masthead-meta"><span>Magnum AI &middot; Client Edition</span><span>magnumai.com.au</span></div>
      <p class="masthead-title">This Week in AI</p>
    </header>
{top}

{sections}
    </div>
    <div class="signoff">
{signoff}
{who}
      <p class="signoff-details">Magnum AI | <a href="https://magnumai.com.au">magnumai.com.au</a></p>
    </div>
    <div class="subscribe-slot" style="padding:0 16px 28px;"><div data-subscribe></div></div>
    <footer class="footer"><p>You're getting this because you're a Magnum AI client.</p></footer>
  </main>
{script}
  <script src="https://members.magnumai.com.au/assets/subscribe.js"></script>
</body>
</html>
"""


def find_ffmpeg() -> str | None:
    """ffmpeg from PATH, else the copy bundled with the imageio-ffmpeg package (pip install imageio-ffmpeg)."""
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def make_poster(video: str, out: Path) -> bool:
    """Grab a frame two seconds in (or the first frame for very short clips) as a JPEG poster."""
    exe = find_ffmpeg()
    if not exe:
        return False
    for ss in ("2", "0"):
        try:
            subprocess.run([exe, "-y", "-loglevel", "error", "-ss", ss, "-i", video, "-frames:v", "1",
                            "-q:v", "3", "-vf", "scale='min(1600,iw)':-2", str(out)],
                           check=True, timeout=120, capture_output=True)
        except Exception:
            continue
        if out.is_file() and out.stat().st_size > 0:
            return True
    return False


def check(page: str, data: dict) -> list[str]:
    """The publisher's validation, plus the house rules, run before anything is committed."""
    errors: list[str] = []
    d = data["date"]
    if PLACEHOLDER_RE.search(page):
        errors.append("unresolved {{PLACEHOLDER}} marker")
    body = re.search(r"<body\b[^>]*>(.*?)</body>", page, re.I | re.S)
    text = body.group(1) if body else page
    text = re.sub(r'<div\b[^>]*class="[^"]*\bprompt-box\b[^"]*"[^>]*>.*?</div>', " ", text, flags=re.I | re.S)
    text = re.sub(r"<[^>]+>", " ", text).replace("This Week in AI", "")
    m = STALE_RE.search(text)
    if m:
        errors.append(f"stale relative-time phrase in body copy: '{m.group(0)}' (use the date or 'this edition')")
    if EM_DASH in re.sub(r'\b(?:href|src)="[^"]*"', "", page):  # URLs are not copy
        errors.append("em dash in the page; use a comma, a full stop or a middot")
    if re.search(r"\bsolid\b", text, re.I):
        errors.append("the word 'solid' is banned")
    errors += check_sources(data)
    if re.search(r"<video\b(?![^>]*\bposter=)", page):
        errors.append("the Magnum video has no poster image (pip install imageio-ffmpeg, or pass --magnum-poster)")
    if f"{BASE_URL}/issues/{d}.html" not in page:
        errors.append("canonical issue URL missing")
    if f"{BASE_URL}/assets/previews/{d}.jpg" not in page:
        errors.append("preview URL missing")
    return errors


def check_sources(data: dict) -> list[str]:
    """Source rules from tools/EDITION-SCHEMA.md."""
    errors: list[str] = []
    for s in data["sections"]:
        label = s["label"]
        src = s.get("source")
        if src is None:
            if label in SOURCE_REQUIRED:
                errors.append(f"{label} must carry a source {{url, text}}")
            continue
        if label in SOURCE_NONE:
            errors.append(f"{label} carries no source; remove it")
        if not isinstance(src, dict):
            errors.append(f"{label}: source must be an object")
            continue
        if not str(src.get("url", "")).startswith("https://"):
            errors.append(f"{label}: source.url must start with https://")
        if not str(src.get("text", "")).strip():
            errors.append(f"{label}: source.text must not be empty")
        if src.get("image"):
            if not str(src["image"]).startswith("https://"):
                errors.append(f"{label}: source.image must start with https://")
            if not str(src.get("image_alt", "")).strip():
                errors.append(f"{label}: source.image needs image_alt")
    if data["date"] >= RULES_FROM:
        errors += check_briefs_and_pictures(data)
    for s in data["sections"]:
        if s.get("illustration") and not str(s.get("illustration_alt", "")).strip():
            errors.append(f"{s['label']}: an illustration needs illustration_alt")
        if s.get("illustration") and (s.get("source") or {}).get("image"):
            errors.append(f"{s['label']}: carries both a source image and an illustration; keep one")
    return errors


def words(text: str) -> int:
    return len(str(text).split())


def check_briefs_and_pictures(data: dict) -> list[str]:
    """The 25 October 2026 rules: each story said once, with James's take and a picture."""
    errors: list[str] = []
    if sum(words(p) for p in data["opener"]) > OPENER_MAX_WORDS:
        errors.append(f"the opener is over {OPENER_MAX_WORDS} words; one line, or James's own line from his week")
    if len(data["signoff"]) > 2:
        errors.append("the sign-off is two short lines at most")
    for s in data["sections"]:
        label = s["label"]
        b = s.get("brief")
        if words(s["headline"]) > HEADLINE_MAX_WORDS:
            errors.append(f"{label}: the headline is over {HEADLINE_MAX_WORDS} words")
        if b is None:
            if label in BRIEF_REQUIRED:
                errors.append(f"{label} must open with a brief {{why, do, take}}")
        else:
            if b.get("what"):
                errors.append(f"{label}: no 'what' line; the headline says what it is, so the story is said once")
            for key in BRIEF_NEEDS:
                if label == "The Win" and s.get("client") and key == "why":
                    continue  # the story shows why it matters
                line = str(b.get(key, "")).strip()
                name = dict(BRIEF_KEYS)[key]
                if not line:
                    errors.append(f"{label}: brief.{key} ({name}) is empty")
                elif words(line) > BRIEF_MAX_WORDS:
                    errors.append(f"{label}: brief.{key} ({name}) is over {BRIEF_MAX_WORDS} words")
        limit = DETAIL_MAX_WORDS.get(label)
        if limit and label == "The Newsline" and data.get("special"):
            limit = SPECIAL_NEWSLINE_MAX_WORDS  # a special edition James shaped by hand
        if limit and sum(words(p) for p in s.get("lead", []) + s.get("paragraphs", [])) > limit:
            errors.append(f"{label}: the detail under the brief is over {limit} words")
        if label == "The Win" and not s.get("client") and not (s.get("source") or {}).get("url"):
            errors.append("The Win must link to where the story is reported, or be one of James's client wins marked \"client\": true; never invented")
        if label == "The Win" and s.get("client") and (s.get("source") or {}).get("url"):
            errors.append("The Win: a client win carries no source link")
        if label in PICTURE_REQUIRED and not ((s.get("source") or {}).get("image") or s.get("illustration")):
            errors.append(f"{label} needs a picture: the article's own image or an illustration")
    return errors


def make_preview(hero: Path, out: Path) -> None:
    from PIL import Image, ImageOps

    out.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(hero) as image:
        image = ImageOps.exif_transpose(image).convert("RGB")
        preview = ImageOps.fit(image, (1200, 630), method=Image.Resampling.LANCZOS, centering=(0.5, 0.45))
        preview.save(out, "JPEG", quality=88, optimize=True, progressive=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build a This Week in AI edition from edition.json")
    parser.add_argument("--edition", required=True, type=Path)
    parser.add_argument("--magnum", type=Path, help="Magnum image (not needed when the edition's Magnum section already carries a video_url)")
    parser.add_argument("--magnum-video", type=Path, help="Local video file to self-host as the Magnum video; copied into assets/<date>/ and overrides any video_url already in edition.json")
    parser.add_argument("--magnum-poster", type=Path, help="Still shown on the Magnum video before it plays (default: a frame taken from the video)")
    parser.add_argument("--illustration", action="append", default=[], metavar="LABEL=PATH", help="Self-host an image made for a section with no source image, e.g. \"The Win=build/<date>/win.png\"; the section needs illustration_alt")
    parser.add_argument("--hero", type=Path, help="Hero image (default: the standing assets/standing/hero-cartoon.jpg, James at his desk with the Magnum badge, since 18 October 2026)")
    parser.add_argument("--preview", type=Path, help="1200x630 JPEG preview (default: the standing assets/standing/preview.jpg; pass 'crop' to crop the hero)")
    parser.add_argument("--repo", type=Path, default=Path("/home/user/magnum-newsletter"))
    parser.add_argument("--out", type=Path, help="Where to write the finished HTML (default: <repo>/build/<date>/finished.html)")
    parser.add_argument("--check", action="store_true", help="Validate and exit 1 on any failure")
    args = parser.parse_args()

    data = load_edition(args.edition)
    d = data["date"]
    repo = args.repo.resolve()
    if args.hero is None:
        args.hero = repo / "assets" / "standing" / "hero-cartoon.jpg"
    magnum_section = next(s for s in data["sections"] if s["label"] == "The Magnum")
    has_video = args.magnum_video is not None or bool(magnum_section.get("video_url"))
    if not has_video and args.magnum is None:
        raise ValueError("--magnum is required when the Magnum section has no video_url and no --magnum-video")
    required = [args.hero]
    if args.magnum_video is not None:
        required.append(args.magnum_video)
    elif not magnum_section.get("video_url"):
        required.append(args.magnum)
    for p in required:
        if not p.is_file():
            raise FileNotFoundError(p)

    asset_dir = repo / "assets" / d
    asset_dir.mkdir(parents=True, exist_ok=True)
    standing_dir = (repo / "assets" / "standing").resolve()
    hero_name = f"newsletter-hero-{d}{args.hero.suffix.lower()}"
    copies = []
    if args.hero.resolve().parent == standing_dir:
        # Any standing hero (the old hero.png or hero-cartoon.jpg) is served from where it sits.
        hero_url = f"{BASE_URL}/assets/standing/{args.hero.resolve().name}"
    else:
        copies.append((args.hero, asset_dir / hero_name))
        hero_url = f"{BASE_URL}/assets/{d}/{hero_name}"
    if args.magnum_video is not None:
        magnum_video_name = f"the-magnum-{d}{args.magnum_video.suffix.lower()}"
        copies.append((args.magnum_video, asset_dir / magnum_video_name))
        magnum_section["video_url"] = f"{BASE_URL}/assets/{d}/{magnum_video_name}"
        magnum_url = ""  # unused; the video renders straight from video_url
    elif has_video:
        magnum_url = ""  # unused; the video renders straight from the video_url already in edition.json
    else:
        magnum_name = f"the-magnum-{d}{args.magnum.suffix.lower()}"
        copies.append((args.magnum, asset_dir / magnum_name))
        magnum_url = f"{BASE_URL}/assets/{d}/{magnum_name}"
    for src, dest in copies:
        if src.resolve() != dest.resolve():
            shutil.copy2(src, dest)
    if magnum_section.get("video_url"):
        poster_name = f"the-magnum-{d}-poster.jpg"
        poster_path = asset_dir / poster_name
        if args.magnum_poster is not None:
            if not args.magnum_poster.is_file():
                raise FileNotFoundError(args.magnum_poster)
            from PIL import Image, ImageOps
            with Image.open(args.magnum_poster) as im:
                ImageOps.exif_transpose(im).convert("RGB").save(poster_path, "JPEG", quality=86, optimize=True)
            made = True
        elif args.magnum_video is not None:
            made = make_poster(str(args.magnum_video), poster_path)
        elif poster_path.is_file():
            made = True
        else:
            made = make_poster(magnum_section["video_url"], poster_path)
        if made:
            magnum_section["video_poster"] = f"{BASE_URL}/assets/{d}/{poster_name}"

    for spec in args.illustration:
        label, _, path = spec.partition("=")
        path = Path(path)
        if not path.is_file():
            raise FileNotFoundError(path)
        section = next((x for x in data["sections"] if x["label"] == label), None)
        if section is None or label == "The Magnum":
            raise ValueError(f"--illustration: no section labelled {label!r} that can carry one")
        slug = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
        name = f"{slug}-{d}.jpg"
        from PIL import Image, ImageOps
        with Image.open(path) as im:
            im = ImageOps.exif_transpose(im).convert("RGB")
            if im.width > 1600:
                im = im.resize((1600, round(im.height * 1600 / im.width)), Image.Resampling.LANCZOS)
            im.save(asset_dir / name, "JPEG", quality=88, optimize=True, progressive=True)
        section["illustration"] = f"{BASE_URL}/assets/{d}/{name}"

    page = render(data, hero_url, magnum_url)
    out = args.out or (repo / "build" / d / "finished.html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    preview = out.parent / "preview.jpg"
    if args.preview is not None and str(args.preview) == "crop":
        make_preview(args.hero, preview)
    else:
        src = args.preview or (repo / "assets" / "standing" / "preview.jpg")
        if not src.is_file():
            raise FileNotFoundError(src)
        shutil.copy2(src, preview)
        from PIL import Image
        with Image.open(preview) as im:
            if im.size != (1200, 630) or im.format != "JPEG":
                raise ValueError(f"preview must be a 1200x630 JPEG; got {im.size} {im.format}")

    errors = check(page, data)
    print(f"Written: {out}")
    print(f"Preview: {preview}")
    print(f"Assets:  {asset_dir}")
    if errors:
        print("CHECK FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1 if args.check else 0
    print("CHECK PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
