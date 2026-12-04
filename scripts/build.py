#!/usr/bin/env python3
# Profile README Studio · (c) 2026 Emilly Budri · MIT · https://github.com/emillybudri/profile-readme-studio
"""Build every card of the profile, in light and dark.

    python scripts/build.py              all cards (telemetry calls the GitHub API)
    python scripts/build.py --offline    skip telemetry (no network)
    python scripts/build.py --only hero  one card
    python scripts/build.py --readme     also (re)write README.md from brand.json
    python scripts/build.py --preview    also write preview.html (both themes side by side)
    python scripts/build.py --demo       telemetry with sample data (no token, no network)

Order of precedence for a card called <name>:
  1. assets/src/<name>.svg   your own hand-drawn master (tokens, no raw hex)
  2. the generator in sections.py / daily.py / telemetry.py
"""

import argparse
import html
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import daily
import sections
import telemetry
import theme

ROOT = theme.ROOT
DYNAMIC = {"daily", "telemetry"}


def section_list(brand):
    out = []
    for s in brand.get("sections", []):
        out.append(s if isinstance(s, dict) else {"id": s})
    return out


def master_for(name, brand):
    src = os.path.join(ROOT, "assets", "src", f"{name}.svg")
    if os.path.exists(src):
        with open(src, encoding="utf-8") as f:
            return f.read()
    if name in sections.GENERATORS:
        return sections.GENERATORS[name](brand)
    if name == "daily":
        return daily.build(brand)
    if name == "telemetry":
        telemetry.USER = telemetry.USER or brand["identity"]["github"]
        return telemetry.build(brand)
    raise SystemExit(f"no master or generator for '{name}': add assets/src/{name}.svg")


def alt_text(name):
    try:
        with open(os.path.join(ROOT, "assets", f"{name}.svg"), encoding="utf-8") as f:
            m = re.search(r'aria-label="([^"]*)"', f.read(2000))
    except FileNotFoundError:
        return ""
    alt = html.unescape(m.group(1)) if m else ""
    return alt if len(alt) <= 300 else alt[:297].rsplit(" ", 1)[0] + "…"


def picture(name, link=None):
    alt = html.escape(alt_text(name), quote=True)
    pic = (f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="./assets/{name}-dark.svg" />\n'
           f'  <img src="./assets/{name}.svg" alt="{alt}" width="100%" />\n</picture>')
    return f'<a href="{link}">\n{pic}\n</a>' if link else pic


def readme(brand):
    me = brand["identity"]
    parts = [f"<!-- Built with profile-readme-studio. Edit brand.json, then run: python scripts/build.py --readme -->", ""]
    for s in section_list(brand):
        name = s["id"]
        if s.get("heading"):
            parts += [f"## {s['heading']}", ""]
        if name == "divider":
            parts += ['<div align="center"><picture><source media="(prefers-color-scheme: dark)" srcset="./assets/divider-dark.svg" />'
                      '<img src="./assets/divider.svg" alt="" width="100%" /></picture></div>', ""]
            continue
        parts += [picture(name, s.get("link")), ""]
        if s.get("note"):
            parts += [s["note"], ""]

    # plain-text links: searchable, clickable, readable by screen readers
    links = [(label, url) for label, url in (
        ("Website", me.get("website_url")), ("LinkedIn", me.get("linkedin_url")),
        ("Email", f"mailto:{me['email']}" if me.get("email") else None)) if url]
    if links:
        parts += ['<p align="center">' + " · ".join(f'<a href="{u}">{l}</a>' for l, u in links) + "</p>", ""]
    with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(parts))


def preview(names):
    cards = "\n".join(
        f'<section><h2>{n}</h2><div class="pair"><div class="light"><img src="assets/{n}.svg"></div>'
        f'<div class="dark"><img src="assets/{n}-dark.svg"></div></div></section>' for n in names)
    page = f"""<!doctype html><meta charset="utf-8"><title>Profile preview</title>
<style>
 body{{margin:0;font:14px system-ui;background:#eee}} h2{{font-weight:600;margin:24px 24px 8px;color:#555}}
 .pair{{display:grid;grid-template-columns:1fr 1fr}} .pair>div{{padding:24px}} img{{width:100%;display:block}}
 .light{{background:#ffffff}} .dark{{background:#0d1117}}
</style>
<p style="padding:0 24px">Left: GitHub light theme · Right: GitHub dark theme (#0d1117).</p>
{cards}"""
    with open(os.path.join(ROOT, "preview.html"), "w", encoding="utf-8") as f:
        f.write(page)


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--offline", action="store_true")
    ap.add_argument("--readme", action="store_true")
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--demo", action="store_true")
    args = ap.parse_args()
    if args.demo:
        telemetry.DEMO = True

    brand = theme.load_brand()
    brand["_font"] = theme.fonts(brand)
    names = []
    for s in section_list(brand):
        if s["id"] not in names:
            names.append(s["id"])
    # hand-drawn extras that are not in the section list still get themed
    src = os.path.join(ROOT, "assets", "src")
    if os.path.isdir(src):
        names += [f[:-4] for f in sorted(os.listdir(src)) if f.endswith(".svg") and f[:-4] not in names]

    for name in names:
        if args.only and name != args.only:
            continue
        if args.offline and name == "telemetry":
            if not os.path.exists(os.path.join(ROOT, "assets", "telemetry.svg")):
                print("telemetry skipped (offline)")
            continue
        theme.render(name, master_for(name, brand), brand)
        print("rendered", name)

    if args.readme:
        readme(brand)
        print("README.md written")
    if args.preview:
        preview([n for n in names if n != "divider"] + ["divider"])
        print("preview.html written — open it in a browser")


if __name__ == "__main__":
    main()
