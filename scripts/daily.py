#!/usr/bin/env python3
# Profile README Studio · (c) 2026 Emilly Budri · MIT · https://github.com/emillybudri/profile-readme-studio
"""The daily card: one item per day from data/daily.json.

The pick is a fixed rotation by date (date.toordinal() % len(items)):
nothing repeats until every item has appeared, and the order is stable,
so re-running the workflow on the same day never changes the card.

data/daily.json
{
  "label": "UX LAW OF THE DAY",              small caps line above the title
  "footnote": "A NEW ONE EVERY MORNING",     tiny mono line at the bottom
  "items": [
    {
      "title": "Fitts's Law",
      "text":  "The time to reach a target depends on its distance and size.",
      "source": "Paul Fitts, 1954",          optional attribution
      "icon":  "cursor",                     optional, any name from svgkit.ICONS
      "art":   "<g>…</g>"                    optional, your own 360×170 drawing
    }
  ]
}

`art` is a snippet drawn in a 360×170 box with {{c:role}} color tokens. When
it is missing, the card draws a framed illustration around the item's icon.
"""

import json
import os
from datetime import datetime, timedelta, timezone

import theme
from svgkit import STYLE, esc, fit_size, icon, paper, frame, radius, sparkle, svg_open, texture, wrap, blob

ROOT = theme.ROOT


def pick(items, day):
    return day.toordinal() % len(items), items[day.toordinal() % len(items)]


def default_art(item, n, total):
    """Rings, orbiting dot, the icon at the center and a counter badge."""
    decor = STYLE.get("decor", "organic")
    backdrop = {
        "organic": '<ellipse cx="180" cy="85" rx="150" ry="70" fill="{{c:accent_wash}}" opacity=".7"/>',
        "geometric": '<rect x="110" y="20" width="140" height="130" fill="{{c:accent_wash}}" stroke="{{c:ink}}" stroke-width="2"/>',
        "lines": '<path d="M20 85H340M180 10V160" stroke="{{c:line}}"/>',
        "none": "",
    }.get(decor, "")
    return f"""
      {backdrop}
      {blob(70, 140, 50, 2, "accent_wash", "drift")}
      <g fill="none" stroke="{{{{c:accent_soft}}}}">
        <circle cx="180" cy="85" r="58" stroke-dasharray="3 6"/>
        <circle cx="180" cy="85" r="40"/>
      </g>
      <g class="spin" style="transform-origin:180px 85px;animation-duration:14s">
        <circle cx="238" cy="85" r="5" fill="{{{{c:secondary}}}}"/>
      </g>
      <circle cx="180" cy="85" r="30" fill="{{{{c:surface}}}}" stroke="{{{{c:accent}}}}" stroke-width="1.6"/>
      {icon(item.get("icon", "spark"), 164, 69, 32, "accent", 2.4, "float")}
      {sparkle(92, 40, 7, "accent", "twinkle", .2)}
      {sparkle(286, 136, 9, "tertiary", "twinkle", 1.1)}
      {sparkle(300, 36, 4, "secondary", "twinkle", 2)}
      <g transform="translate(276 16)">
        <rect width="70" height="24" rx="12" fill="{{{{c:surface}}}}" stroke="{{{{c:line}}}}"/>
        <text x="35" y="16" text-anchor="middle" font-size="11" fill="{{{{c:ink3}}}}" font-family="{{{{t:_font.mono}}}}">{n + 1:02d} / {total:02d}</text>
      </g>"""


def build(brand, now=None):
    cfg = brand.get("daily", {})
    path = os.path.join(ROOT, cfg.get("file", "data/daily.json"))
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    items = data["items"]
    offset = cfg.get("utc_offset_hours", 0)
    now = now or datetime.now(timezone(timedelta(hours=offset)))
    n, item = pick(items, now.date())

    title = item["title"]
    title_size = fit_size(title, 500, 30, 20, "bold")
    lines = wrap(item["text"], 500, 14.5, max_lines=4)
    text = "".join(f'<text x="44" y="{150 + i * 23}" font-size="14.5" fill="{{{{c:ink2}}}}">{esc(t)}</text>'
                   for i, t in enumerate(lines))
    src_y = 150 + len(lines) * 23 + 6
    source = (f'<text x="44" y="{src_y}" font-size="12" font-style="italic" fill="{{{{c:ink3}}}}">— {esc(item["source"])}</text>'
              if item.get("source") else "")
    H = max(262, src_y + 58)
    date_txt = now.strftime(cfg.get("date_format", "%Y.%m.%d"))
    label = f'{data.get("label", "Of the day")} {date_txt}: {title}. {item["text"]}'

    css = ""
    defs = (paper(1000, H)
            + '<linearGradient id="rule" x1="0" x2="1"><stop stop-color="{{c:accent}}"/><stop offset="1" stop-color="{{c:secondary}}"/></linearGradient>'
            + f'<clipPath id="box"><rect x="596" y="{(H - 170) / 2:.0f}" width="360" height="170" rx="{radius(20)}"/></clipPath>')
    art = item.get("art") or default_art(item, n, len(items))
    box_y = (H - 170) / 2

    master = f"""{svg_open(1000, H, label, css, defs)}
  <g clip-path="url(#paper-clip)">
    <rect width="1000" height="{H}" fill="url(#paper)"/>{texture(1000, H)}
    {blob(20, H, 130, 5, "accent_wash", "drift", .8)}
    <path d="M18 24V{H - 24}" stroke="{{{{c:accent}}}}" stroke-width="4" stroke-linecap="round"/>
    <path d="M940 1H999V60Z" fill="{{{{c:line}}}}"/>
    <g font-family="{{{{t:_font.body}}}}">
      <g class="rise d1">
        <circle class="live" cx="49" cy="52" r="4.5" fill="{{{{c:live}}}}"/>
        <text x="62" y="56.5" font-size="11.5" font-weight="600" letter-spacing="3" fill="{{{{c:accent}}}}">{esc(data.get("label", "OF THE DAY").upper())} · {esc(date_txt)}</text>
      </g>
      <text class="rise d2" x="42" y="{82 + title_size}" font-size="{title_size}" font-weight="700" letter-spacing="-.4" fill="{{{{c:ink}}}}" font-family="{{{{t:_font.display}}}}">{esc(title)}</text>
      <rect class="rise d3 grow" style="transform-origin:44px 0" x="44" y="{96 + title_size}" width="80" height="4" rx="2" fill="url(#rule)"/>
      <g class="rise d3">{text}{source}</g>
      <text class="rise d4" x="44" y="{H - 26}" font-size="9.5" letter-spacing="1.4" fill="{{{{c:ink3}}}}" font-family="{{{{t:_font.mono}}}}">{esc(data.get("footnote", "").upper())}</text>
      <g class="rise d4">
        <rect x="596" y="{box_y:.0f}" width="360" height="170" rx="{radius(20)}" fill="{{{{c:surface}}}}" stroke="{{{{c:line}}}}" stroke-width="1.5"/>
        <g clip-path="url(#box)"><g transform="translate(596 {box_y:.0f})">{art}</g></g>
      </g>
    </g>
  </g>
  {frame(1000, H)}
</svg>"""
    return master


if __name__ == "__main__":
    brand = theme.load_brand()
    brand["_font"] = theme.fonts(brand)
    theme.render("daily", build(brand), brand)
    print("daily card rendered in both themes")
