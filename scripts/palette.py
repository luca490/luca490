#!/usr/bin/env python3
# Profile README Studio · (c) 2026 Emilly Budri · MIT · https://github.com/emillybudri/profile-readme-studio
"""Derive a complete light + dark palette from one to three brand colors.

Usage:
    python scripts/palette.py "#7e22ce"
    python scripts/palette.py "#0f766e" --secondary "#f59e0b" --tertiary "#e11d48"
    python scripts/palette.py "#7e22ce" --write        # saves into brand.json

Every text role is pushed until it meets WCAG AA (4.5:1) against the
background it sits on, in both themes. The report printed at the end lists
the final contrast ratios so you can show them to the person.

Standard library only.
"""

import argparse
import colorsys
import json
import os
import sys

WHITE, BLACK = "#ffffff", "#000000"


# ── color math ────────────────────────────────────────────────────────────

def _rgb(hex_):
    h = hex_.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(f"not a hex color: {hex_}")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hex(rgb):
    return "#" + "".join(f"{max(0, min(255, round(c))):02x}" for c in rgb)


def mix(a, b, t):
    """Blend color a toward b by t (0 = a, 1 = b)."""
    ra, rb = _rgb(a), _rgb(b)
    return _hex(tuple(x + (y - x) * t for x, y in zip(ra, rb)))


def luminance(hex_):
    def chan(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (chan(c) for c in _rgb(hex_))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def ensure(fg, bg, target=4.5, toward=None):
    """Move fg toward black or white until it reaches `target` contrast on bg."""
    toward = toward or (BLACK if luminance(bg) > 0.35 else WHITE)
    t, out = 0.0, fg
    while contrast(out, bg) < target and t < 1:
        t += 0.02
        out = mix(fg, toward, t)
    return out


def saturate(hex_, amount):
    r, g, b = (c / 255 for c in _rgb(hex_))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    s = max(0, min(1, s * amount))
    return _hex(tuple(c * 255 for c in colorsys.hls_to_rgb(h, l, s)))


def rotate(hex_, degrees):
    r, g, b = (c / 255 for c in _rgb(hex_))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    h = (h + degrees / 360) % 1
    return _hex(tuple(c * 255 for c in colorsys.hls_to_rgb(h, l, s)))


# ── palette ───────────────────────────────────────────────────────────────

def derive(accent, secondary=None, tertiary=None):
    accent = _hex(_rgb(accent))
    secondary = _hex(_rgb(secondary)) if secondary else rotate(accent, -40)
    tertiary = _hex(_rgb(tertiary)) if tertiary else rotate(accent, 40)
    ink_base = mix(BLACK, accent, 0.10)

    light = {
        "bg": mix(WHITE, accent, 0.035),
        "bg2": mix(WHITE, accent, 0.10),
        "surface": mix(WHITE, accent, 0.012),
        "inset": mix(WHITE, accent, 0.06),
        "line": mix(WHITE, accent, 0.20),
        "ink": ink_base,
        "accent_soft": mix(accent, WHITE, 0.45),
        "accent_wash": mix(accent, WHITE, 0.86),
        "live": "#16a34a",
    }
    light["ink2"] = ensure(mix(ink_base, WHITE, 0.38), light["bg2"], 6.0)
    light["ink3"] = ensure(mix(ink_base, WHITE, 0.50), light["bg2"], 4.5)
    light["accent"] = ensure(accent, light["bg2"], 4.5)
    light["accent_strong"] = ensure(mix(accent, BLACK, 0.25), light["bg2"], 7.0)
    light["secondary"] = ensure(secondary, light["bg2"], 4.5)
    light["tertiary"] = ensure(tertiary, light["bg2"], 4.5)

    dark = {
        "bg": mix(BLACK, accent, 0.06),
        "bg2": mix(BLACK, accent, 0.12),
        "surface": mix(BLACK, accent, 0.09),
        "inset": mix(BLACK, accent, 0.16),
        "line": mix(BLACK, accent, 0.30),
        "ink": mix(WHITE, accent, 0.04),
        "accent_wash": mix(BLACK, accent, 0.22),
        "live": "#4ade80",
    }
    dark["ink2"] = ensure(mix(WHITE, accent, 0.25), dark["surface"], 7.0)
    dark["ink3"] = ensure(mix(WHITE, accent, 0.40), dark["surface"], 4.5)
    dark["accent"] = ensure(saturate(accent, 1.05), dark["surface"], 4.5, WHITE)
    dark["accent_strong"] = ensure(mix(accent, WHITE, 0.55), dark["surface"], 7.0, WHITE)
    dark["accent_soft"] = mix(accent, BLACK, 0.25)
    dark["secondary"] = ensure(secondary, dark["surface"], 4.5, WHITE)
    dark["tertiary"] = ensure(tertiary, dark["surface"], 4.5, WHITE)

    # contribution heat scale: empty → strongest
    light.update({f"heat{i}": mix(light["inset"], light["accent"], t)
                  for i, t in enumerate((0.0, 0.25, 0.5, 0.75, 1.0))})
    light["heat0"] = mix(WHITE, accent, 0.09)
    dark.update({f"heat{i}": mix(dark["inset"], dark["accent"], t)
                 for i, t in enumerate((0.0, 0.3, 0.55, 0.8, 1.0))})

    # the "night" band (hero right side, footer) is dark in both themes
    for theme in (light, dark):
        theme["night"] = mix(BLACK, accent, 0.10)
        theme["night2"] = mix(BLACK, accent, 0.38)
        theme["on_night"] = mix(WHITE, accent, 0.05)
        theme["on_night2"] = ensure(mix(WHITE, accent, 0.45), theme["night2"], 4.5, WHITE)
        theme["glow"] = mix(accent, WHITE, 0.35)
        theme["deep"] = mix(accent, BLACK, 0.30)          # saturated, always dark enough for white text

    order = ["bg", "bg2", "surface", "inset", "line", "ink", "ink2", "ink3",
             "accent", "accent_strong", "accent_soft", "accent_wash",
             "secondary", "tertiary", "live", "heat0", "heat1", "heat2", "heat3",
             "heat4", "night", "night2", "on_night", "on_night2", "glow", "deep"]
    return {"light": {k: light[k] for k in order}, "dark": {k: dark[k] for k in order}}


def report(pal):
    rows = []
    for mode, p in pal.items():
        for fg, bg in (("ink", "bg2"), ("ink2", "bg2"), ("ink3", "bg2"),
                       ("accent", "bg2"), ("secondary", "bg2"), ("tertiary", "bg2"),
                       ("on_night", "night"), ("on_night2", "night2"), ("on_night", "deep")):
            if mode == "dark" and bg == "bg2" and fg not in ("on_night",):
                bg = "surface"
            ratio = contrast(p[fg], p[bg])
            rows.append(f"  {mode:5}  {fg:10} on {bg:8} {ratio:5.2f}:1  {'AA' if ratio >= 4.5 else 'LOW'}")
    return "\n".join(rows)


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("accent", help="main brand color, e.g. #7e22ce")
    ap.add_argument("--secondary")
    ap.add_argument("--tertiary")
    ap.add_argument("--write", action="store_true", help="save into brand.json next to scripts/")
    args = ap.parse_args()

    pal = derive(args.accent, args.secondary, args.tertiary)
    if args.write:
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "brand.json")
        with open(path, encoding="utf-8") as f:
            brand = json.load(f)
        brand["palette"] = pal
        with open(path, "w", encoding="utf-8") as f:
            json.dump(brand, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print(f"palette written to {path}", file=sys.stderr)
    else:
        print(json.dumps(pal, indent=2))
    print("\ncontrast check\n" + report(pal), file=sys.stderr)


if __name__ == "__main__":
    main()
