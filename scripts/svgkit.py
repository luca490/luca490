# Profile README Studio · (c) 2026 Emilly Budri · MIT · https://github.com/emillybudri/profile-readme-studio
"""Shared drawing helpers for every generator.

Everything here returns SVG markup strings that use {{c:role}} color tokens,
so the theme engine can render them in light and dark.

GitHub shows profile SVGs through <img>: no JavaScript, no external fonts,
no external images, no clickable links inside. CSS animations and SMIL work.
These helpers stay inside those rules.
"""

from xml.sax.saxutils import escape

# Average glyph width as a fraction of font size. SVG cannot measure text,
# so layouts estimate. Values are tuned for Segoe UI / SF / Helvetica.
WIDTH = {"body": 0.53, "display": 0.56, "bold": 0.60, "mono": 0.61, "caps": 0.68}

MONO_STACK = "'SFMono-Regular', 'Cascadia Code', Consolas, Menlo, monospace"
SERIF_STACK = "Georgia, 'Iowan Old Style', 'Palatino Linotype', 'Times New Roman', serif"

# ── art directions ───────────────────────────────────────────────────────
# A direction is a set of drawing decisions shared by every card. The kit
# ships four very different starting points; the skill is expected to tune
# them (brand.json → style) or invent a new one with hand-drawn masters.
#
#   radius   corner radius of cards (chips follow it)
#   bg       "gradient" soft paper · "flat" one surface color
#   texture  None · "dots" · "grid" · "columns" (editorial hairlines)
#   decor    "organic" blobs and stars · "geometric" flat shapes · "lines" hairline marks · "none"
#   frame    "soft" tinted 2px · "hairline" 1px line · "heavy" 3px ink, hard shadows on chips
#   hero     "cards" · "editorial" · "terminal" · "poster" · "stage" (dark stage with orbit monogram)
#   footer   "plain" · "stage" (dark stage)
#   fonts    default font stacks for the direction (brand.json fonts still win)
STYLES = {
    "soft": {"radius": 20, "bg": "gradient", "texture": None, "decor": "organic", "frame": "soft",
             "hero": "cards", "footer": "plain", "fonts": {}},
    "editorial": {"radius": 4, "bg": "flat", "texture": "columns", "decor": "lines", "frame": "hairline",
                  "hero": "editorial", "footer": "plain", "fonts": {"display": SERIF_STACK}},
    "terminal": {"radius": 10, "bg": "flat", "texture": "dots", "decor": "none", "frame": "hairline",
                 "hero": "terminal", "footer": "plain", "mono_text": True,
                 "fonts": {"display": MONO_STACK, "body": MONO_STACK}},
    "poster": {"radius": 0, "bg": "flat", "texture": "grid", "decor": "geometric", "frame": "heavy",
               "hero": "poster", "footer": "plain", "fonts": {}},
}
STYLE = dict(STYLES["soft"])


def set_style(brand):
    """Load the direction named in brand.json → style.direction, then its overrides."""
    cfg = dict(brand.get("style", {}))
    base = STYLES.get(cfg.pop("direction", "soft"), STYLES["soft"])
    STYLE.clear()
    STYLE.update(base)
    STYLE.update(cfg)
    return STYLE


def radius(default=20):
    return STYLE.get("radius", default)

BASE_CSS = """
      .rise{animation:rise .9s cubic-bezier(.16,1,.3,1) both}
      .d1{animation-delay:.08s}.d2{animation-delay:.18s}.d3{animation-delay:.28s}
      .d4{animation-delay:.38s}.d5{animation-delay:.48s}.d6{animation-delay:.58s}
      @keyframes rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:translateY(0)}}
      .drift{animation:drift 14s ease-in-out infinite}
      .drift2{animation:drift2 18s ease-in-out infinite}
      @keyframes drift{0%,100%{transform:translate(0,0)}50%{transform:translate(14px,-12px)}}
      @keyframes drift2{0%,100%{transform:translate(0,0) scale(1)}50%{transform:translate(-16px,10px) scale(1.06)}}
      .float{animation:float 7s ease-in-out infinite}
      @keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-9px)}}
      .twinkle{animation:twinkle 4s ease-in-out infinite}
      @keyframes twinkle{0%,100%{opacity:.25}50%{opacity:1}}
      .live{animation:live 2.4s ease-in-out infinite}
      @keyframes live{0%,100%{opacity:1}50%{opacity:.25}}
      .spin{animation:spin 40s linear infinite}
      @keyframes spin{to{transform:rotate(360deg)}}
      .pop{animation:pop .6s cubic-bezier(.3,1.4,.5,1) both;transform-box:fill-box;transform-origin:center}
      @keyframes pop{from{opacity:0;transform:scale(.6)}to{opacity:1;transform:scale(1)}}
      .grow{animation:grow 1.1s cubic-bezier(.16,1,.3,1) .3s both}
      @keyframes grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
      .draw{stroke-dasharray:600;stroke-dashoffset:600;animation:draw 2.2s ease-out .3s forwards}
      @keyframes draw{to{stroke-dashoffset:0}}
"""

REDUCED = """
      @media (prefers-reduced-motion: reduce){
        *{animation:none !important}
        .draw{stroke-dashoffset:0}
      }
"""


def esc(text):
    return escape(str(text), {'"': "&quot;"})


def text_width(text, size, kind="body", spacing=0):
    if STYLE.get("mono_text") and kind in ("body", "display", "bold"):
        kind = "mono"
    return len(str(text)) * size * WIDTH[kind] + max(0, len(str(text)) - 1) * spacing


def fit_size(text, max_width, start, minimum, kind="display", spacing=0):
    """Largest font size (stepping down) that keeps text inside max_width."""
    size = start
    while size > minimum and text_width(text, size, kind, spacing) > max_width:
        size -= 1
    return size


def wrap(text, max_width, size, kind="body", max_lines=None):
    """Greedy word wrap using the width estimate. Adds an ellipsis if cut."""
    words, lines, line = str(text).split(), [], ""
    for word in words:
        trial = f"{line} {word}".strip()
        if line and text_width(trial, size, kind) > max_width:
            lines.append(line)
            line = word
        else:
            line = trial
    if line:
        lines.append(line)
    if max_lines and len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(".,;:") + "…"
    return lines


def initials(name, override=None):
    if override:
        return override
    parts = [p for p in str(name).split() if p[:1].isalpha()]
    return ("".join(p[0] for p in parts[:2]) or "?").upper()


def svg_open(width, height, label, css="", extra_defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-label="{esc(label)}">\n'
            f'  <title>{esc(label)}</title>\n'
            f'  <defs>\n{extra_defs}\n    <style>{BASE_CSS}{css}{REDUCED}    </style>\n  </defs>\n')


def paper(width, height, rx=None, gid="paper"):
    """Card background (gradient or flat, per direction), texture pattern and clip."""
    rx = radius() if rx is None else rx
    if STYLE.get("bg") == "flat":
        stops = ('<stop offset="0" stop-color="{{c:surface}}"/>'
                 '<stop offset="1" stop-color="{{c:bg}}"/>')
    else:
        stops = ('<stop offset="0" stop-color="{{c:surface}}"/>'
                 '<stop offset=".55" stop-color="{{c:bg}}"/>'
                 '<stop offset="1" stop-color="{{c:bg2}}"/>')
    tex = STYLE.get("texture")
    pattern = ""
    if tex == "dots":
        pattern = ('<pattern id="tex" width="18" height="18" patternUnits="userSpaceOnUse">'
                   '<circle cx="2" cy="2" r="1.1" fill="{{c:line}}"/></pattern>')
    elif tex == "grid":
        pattern = ('<pattern id="tex" width="40" height="40" patternUnits="userSpaceOnUse">'
                   '<path d="M40 0H0V40" fill="none" stroke="{{c:line}}" stroke-width="1" opacity=".7"/></pattern>')
    elif tex == "columns":
        pattern = ('<pattern id="tex" width="83.333" height="10" patternUnits="userSpaceOnUse">'
                   '<path d="M0 0V10" stroke="{{c:line}}" stroke-width="1" opacity=".55"/></pattern>')
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2=".8" y2="1">{stops}</linearGradient>{pattern}'
            f'<clipPath id="{gid}-clip"><rect width="{width}" height="{height}" rx="{rx}"/></clipPath>')


def texture(width, height):
    """The direction's texture over the paper (empty when it has none)."""
    return f'<rect width="{width}" height="{height}" fill="url(#tex)"/>' if STYLE.get("texture") else ""


def frame(width, height, rx=None):
    rx = radius() if rx is None else rx
    kind = STYLE.get("frame", "soft")
    if kind == "heavy":
        return (f'<rect x="1.5" y="1.5" width="{width - 3}" height="{height - 3}" rx="{max(rx - 1.5, 0)}" '
                f'fill="none" stroke="{{{{c:ink}}}}" stroke-width="3"/>')
    if kind == "hairline":
        return (f'<rect x=".75" y=".75" width="{width - 1.5}" height="{height - 1.5}" rx="{max(rx - .75, 0)}" '
                f'fill="none" stroke="{{{{c:line}}}}" stroke-width="1.5"/>')
    return (f'<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="{max(rx - 1, 0)}" '
            f'fill="none" stroke="{{{{c:accent}}}}" stroke-opacity=".18" stroke-width="2"/>')


def window_chrome(x, y, w, h, title="", rx=14, fill="surface"):
    """A little app window: rounded card, title bar, three dots."""
    rx = min(rx, radius(rx))
    heavy = STYLE.get("frame") == "heavy"
    shadow = (f'<rect x="{x + 6}" y="{y + 6}" width="{w}" height="{h}" rx="{rx}" fill="{{{{c:ink}}}}"/>'
              if heavy and x + w + 6 <= 1000 else "")
    stroke = 'stroke="{{c:ink}}" stroke-width="2.5"' if heavy else 'stroke="{{c:line}}" stroke-width="1.4"'
    return (shadow + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{{{{c:{fill}}}}}" {stroke}/>'
            + f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{{{{c:{fill}}}}}" stroke="{{{{c:line}}}}" stroke-width="1.4"/>'
            f'<path d="M{x} {y + 34}H{x + w}" stroke="{{{{c:line}}}}" stroke-width="1.2"/>'
            f'<g><circle cx="{x + 20}" cy="{y + 17}" r="4.5" fill="{{{{c:accent}}}}"/>'
            f'<circle cx="{x + 35}" cy="{y + 17}" r="4.5" fill="{{{{c:accent}}}}" opacity=".55"/>'
            f'<circle cx="{x + 50}" cy="{y + 17}" r="4.5" fill="{{{{c:accent}}}}" opacity=".28"/></g>'
            + (f'<text x="{x + w / 2}" y="{y + 21.5}" text-anchor="middle" font-size="11" '
               f'fill="{{{{c:ink3}}}}" font-family="{{{{t:_font.mono}}}}">{esc(title)}</text>' if title else ""))


def pill(x, y, label, size=12, fill="surface", stroke="line", ink="ink2", dot=None, pad=14, h=30):
    w = text_width(label, size) + pad * 2 + (14 if dot else 0)
    tx = x + pad + (14 if dot else 0)
    rx = min(h / 2, max(radius(h / 2) * 0.75, 0)) if STYLE.get("radius", 20) < 12 else h / 2
    out = ""
    width = 1.2
    if STYLE.get("frame") == "heavy":
        out += f'<rect x="{x + 3}" y="{y + 3}" width="{w:.0f}" height="{h}" rx="{rx}" fill="{{{{c:ink}}}}"/>'
        stroke, width = "ink", 2
    out += (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h}" rx="{rx}" fill="{{{{c:{fill}}}}}" '
            f'stroke="{{{{c:{stroke}}}}}" stroke-width="{width}"/>')
    if dot:
        out += f'<circle cx="{x + pad + 4}" cy="{y + h / 2}" r="4" fill="{{{{c:{dot}}}}}"/>'
    out += (f'<text x="{tx:.0f}" y="{y + h / 2 + size * 0.36:.1f}" font-size="{size}" '
            f'fill="{{{{c:{ink}}}}}">{esc(label)}</text>')
    return out, w


def sparkle(cx, cy, r=6, color="accent", cls="twinkle", delay=0):
    """A small accent mark: four-point star (organic), plus sign (lines),
    tilted square (geometric) or nothing (none)."""
    decor = STYLE.get("decor", "organic")
    if decor == "none":
        return ""
    if decor == "lines":
        return (f'<path class="{cls}" style="animation-delay:{delay}s" d="M{cx - r} {cy}H{cx + r}M{cx} {cy - r}V{cy + r}" '
                f'stroke="{{{{c:{color}}}}}" stroke-width="1.4"/>')
    if decor == "geometric":
        s = r * 1.1
        return (f'<rect class="{cls}" style="animation-delay:{delay}s" x="{cx - s / 2}" y="{cy - s / 2}" width="{s}" height="{s}" '
                f'transform="rotate(45 {cx} {cy})" fill="{{{{c:{color}}}}}"/>' if cls != "twinkle" else
                f'<g class="{cls}" style="animation-delay:{delay}s"><rect x="{cx - s / 2}" y="{cy - s / 2}" width="{s}" height="{s}" '
                f'transform="rotate(45 {cx} {cy})" fill="{{{{c:{color}}}}}"/></g>')
    k = r * 0.28
    return (f'<path class="{cls}" style="animation-delay:{delay}s" fill="{{{{c:{color}}}}}" '
            f'd="M{cx} {cy - r} Q{cx + k} {cy - k} {cx + r} {cy} Q{cx + k} {cy + k} {cx} {cy + r} '
            f'Q{cx - k} {cy + k} {cx - r} {cy} Q{cx - k} {cy - k} {cx} {cy - r}Z"/>')


def blob(cx, cy, r, seed=0, fill="accent_wash", cls="drift", opacity=1):
    """Organic closed shape built from 6 smooth curves around a center.
    In other directions: a flat circle (geometric) or nothing (lines, none)."""
    import math
    decor = STYLE.get("decor", "organic")
    if decor in ("lines", "none"):
        return ""
    if decor == "geometric":
        return (f'<g class="{cls}"><circle cx="{cx}" cy="{cy}" r="{r * .8:.0f}" fill="{{{{c:{fill}}}}}" '
                f'opacity="{opacity}"/></g>')
    wobble = [1.0, 0.82, 1.12, 0.9, 1.05, 0.86, 1.1, 0.95]
    pts = []
    n = 6
    for i in range(n):
        a = 2 * math.pi * i / n
        rr = r * wobble[(i + seed) % len(wobble)]
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d = f"M{(pts[0][0] + pts[1][0]) / 2:.1f} {(pts[0][1] + pts[1][1]) / 2:.1f}"
    for i in range(n):
        p1, p2 = pts[(i + 1) % n], pts[(i + 2) % n]
        d += f" Q{p1[0]:.1f} {p1[1]:.1f} {(p1[0] + p2[0]) / 2:.1f} {(p1[1] + p2[1]) / 2:.1f}"
    return f'<path class="{cls}" d="{d}Z" fill="{{{{c:{fill}}}}}" opacity="{opacity}"/>'


# ── icon set ─────────────────────────────────────────────────────────────
# Stroke icons on a 48×48 grid, drawn with currentColor-free tokens.
# Use icon(name, x, y, size, color).

ICONS = {
    "heart": '<path d="M24 40C10 31 6 24 6 17a9 9 0 0 1 18-3 9 9 0 0 1 18 3c0 7-4 14-18 23Z"/>',
    "bolt": '<path d="M27 4 9 27h14l-3 17 19-24H25l2-16Z"/>',
    "layers": '<path d="m24 6 19 10-19 10L5 16 24 6Z"/><path d="m5 24 19 10 19-10"/><path d="m5 32 19 10 19-10"/>',
    "code": '<path d="m17 14-10 10 10 10"/><path d="m31 14 10 10-10 10"/><path d="m27 9-6 30"/>',
    "compass": '<circle cx="24" cy="24" r="18"/><path d="m31 17-4 10-10 4 4-10 10-4Z"/>',
    "spark": '<path d="M24 4v10M24 34v10M4 24h10M34 24h10M10 10l7 7M31 31l7 7M38 10l-7 7M17 31l-7 7"/>',
    "shield": '<path d="M24 4 8 10v12c0 10 7 18 16 22 9-4 16-12 16-22V10L24 4Z"/><path d="m17 24 5 5 9-10"/>',
    "chart": '<path d="M6 42h36"/><path d="M12 34V24M22 34V14M32 34V20M42 34V8" stroke-width="5" stroke-linecap="round"/>',
    "users": '<circle cx="18" cy="16" r="7"/><path d="M5 40c1-8 6-12 13-12s12 4 13 12"/><circle cx="34" cy="18" r="5"/><path d="M33 28c6 0 10 4 10 11"/>',
    "leaf": '<path d="M40 8C18 8 8 18 8 32c0 4 1 6 2 8 20 0 30-12 30-32Z"/><path d="M10 40c8-10 15-17 22-22"/>',
    "palette": '<path d="M24 6C13 6 6 14 6 23c0 9 7 15 14 15 3 0 4-2 4-4 0-3-2-4-2-6 0-2 2-3 4-3h5c7 0 11-4 11-9 0-6-8-10-18-10Z"/><circle cx="15" cy="20" r="2.5"/><circle cx="22" cy="13" r="2.5"/><circle cx="31" cy="14" r="2.5"/>',
    "rocket": '<path d="M28 6c8 0 14 6 14 14L26 36l-14-14L28 6Z"/><circle cx="31" cy="17" r="3.5"/><path d="M14 30 8 36M18 34l-6 8M12 24l-6 2 4-8 6-2"/>',
    "cursor": '<path d="M10 6v30l8-7 6 13 6-3-6-12h11L10 6Z"/>',
    "book": '<path d="M24 12c-6-4-12-5-18-4v30c6-1 12 0 18 4 6-4 12-5 18-4V8c-6-1-12 0-18 4Z"/><path d="M24 12v30"/>',
    "terminal": '<rect x="5" y="8" width="38" height="32" rx="5"/><path d="m13 20 6 5-6 5M23 31h11"/>',
    "globe": '<circle cx="24" cy="24" r="18"/><path d="M6 24h36M24 6c6 6 8 12 8 18s-2 12-8 18c-6-6-8-12-8-18s2-12 8-18Z"/>',
    "brain": '<path d="M19 8a7 7 0 0 0-7 7 7 7 0 0 0-4 12 7 7 0 0 0 6 11 6 6 0 0 0 10 2V10a6 6 0 0 0-5-2Z"/><path d="M29 8a7 7 0 0 1 7 7 7 7 0 0 1 4 12 7 7 0 0 1-6 11 6 6 0 0 1-10 2"/>',
    "camera": '<rect x="5" y="14" width="38" height="26" rx="6"/><circle cx="24" cy="27" r="7"/><path d="M17 14l3-6h8l3 6"/>',
    "music": '<path d="M18 36V10l22-4v26"/><circle cx="13" cy="36" r="5"/><circle cx="35" cy="32" r="5"/>',
    "database": '<ellipse cx="24" cy="11" rx="16" ry="6"/><path d="M8 11v26c0 3 7 6 16 6s16-3 16-6V11M8 24c0 3 7 6 16 6s16-3 16-6"/>',
    "cloud": '<path d="M14 38a9 9 0 0 1-1-18 12 12 0 0 1 23-2 9 9 0 0 1 0 20H14Z"/>',
    "game": '<rect x="4" y="14" width="40" height="22" rx="11"/><path d="M14 21v8M10 25h8"/><circle cx="31" cy="23" r="2"/><circle cx="36" cy="28" r="2"/>',
    "lock": '<rect x="9" y="21" width="30" height="21" rx="5"/><path d="M15 21v-6a9 9 0 0 1 18 0v6"/><circle cx="24" cy="31" r="3"/>',
    "star": '<path d="m24 5 6 12 13 2-9 9 2 13-12-6-12 6 2-13-9-9 13-2 6-12Z"/>',
}


def icon(name, x, y, size=44, color="accent", width=2.6, cls=""):
    body = ICONS.get(name, ICONS["spark"])
    s = size / 48
    g = (f'<g transform="translate({x} {y}) scale({s:.3f})" fill="none" '
         f'stroke="{{{{c:{color}}}}}" stroke-width="{width / s:.2f}" stroke-linecap="round" '
         f'stroke-linejoin="round">{body}</g>')
    # an animated class must never sit on an element that has a transform
    # attribute: the CSS animation would replace the translate and the icon jumps.
    return f'<g class="{cls}">{g}</g>' if cls else g
