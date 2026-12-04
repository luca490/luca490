#!/usr/bin/env python3
# Profile README Studio · (c) 2026 Emilly Budri · MIT · https://github.com/emillybudri/profile-readme-studio
"""The theme engine: one master SVG in, a light and a dark SVG out.

Masters (hand-drawn files in assets/src/ and everything the generators
produce) never contain raw hex colors. They use tokens:

    {{c:accent}}        a color role from brand.json → palette.light / .dark
    {{t:identity.name}} a text value from brand.json (XML-escaped)

render() resolves the tokens twice and writes:

    assets/<name>.svg        light theme (the <img> fallback)
    assets/<name>-dark.svg   dark theme  (<source media="(prefers-color-scheme: dark)">)

An unknown token is an error, never a silent blank.
"""

import json
import os
import re
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOKEN = re.compile(r"\{\{([ct]):([a-zA-Z0-9_.\-]+)\}\}")
CREDIT = "<!-- made with Profile README Studio by Emilly Budri · github.com/emillybudri/profile-readme-studio -->"

FONT_STACKS = {
    "display": "'Segoe UI Variable Display', 'Segoe UI', 'SF Pro Display', -apple-system, 'Helvetica Neue', Arial, sans-serif",
    "body": "'Segoe UI', 'SF Pro Text', -apple-system, 'Helvetica Neue', Arial, sans-serif",
    "mono": "'SFMono-Regular', 'Cascadia Code', Consolas, Menlo, monospace",
}


def load_brand(root=ROOT):
    with open(os.path.join(root, "brand.json"), encoding="utf-8") as f:
        return json.load(f)


def lookup(data, path):
    cur = data
    for part in path.split("."):
        if isinstance(cur, list):
            cur = cur[int(part)]
        elif isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            raise KeyError(path)
    return cur


def resolve(svg, brand, mode):
    if "palette" not in brand:
        raise SystemExit('brand.json has no palette yet: run  python scripts/palette.py "#yourcolor" --write')
    palette = brand["palette"][mode]

    def sub(m):
        kind, key = m.group(1), m.group(2)
        if kind == "c":
            if key not in palette:
                raise KeyError(f"unknown color role {{{{c:{key}}}}} (see palette in brand.json)")
            return palette[key]
        try:
            return escape(str(lookup(brand, key)), {'"': "&quot;"})
        except (KeyError, IndexError, ValueError):
            raise KeyError(f"unknown text token {{{{t:{key}}}}} (see brand.json)") from None

    return TOKEN.sub(sub, svg)


def fonts(brand):
    """Font stacks: brand.json fonts > the art direction's fonts > defaults.
    Also activates the art direction for the generators."""
    import svgkit
    style = svgkit.set_style(brand)
    custom = brand.get("fonts", {})
    return {k: custom.get(k) or style.get("fonts", {}).get(k) or v for k, v in FONT_STACKS.items()}


def render(name, master, brand=None, root=ROOT):
    """Write assets/<name>.svg and assets/<name>-dark.svg from a master."""
    brand = brand or load_brand(root)
    out = os.path.join(root, "assets")
    os.makedirs(out, exist_ok=True)
    for suffix, mode in ((".svg", "light"), ("-dark.svg", "dark")):
        svg = resolve(master, brand, mode)
        if CREDIT not in svg:
            svg = re.sub(r"(<svg\b[^>]*>)", lambda m: m.group(1) + "\n" + CREDIT, svg, count=1)
        svg = "\n".join(line.rstrip() for line in svg.strip().splitlines()) + "\n"
        with open(os.path.join(out, name + suffix), "w", encoding="utf-8", newline="\n") as f:
            f.write(svg)
    return name


def render_sources(brand=None, root=ROOT):
    """Render every hand-drawn master in assets/src/."""
    brand = brand or load_brand(root)
    src = os.path.join(root, "assets", "src")
    done = []
    if os.path.isdir(src):
        for file in sorted(os.listdir(src)):
            if file.endswith(".svg"):
                with open(os.path.join(src, file), encoding="utf-8") as f:
                    done.append(render(file[:-4], f.read(), brand, root))
    return done


if __name__ == "__main__":
    print("rendered:", ", ".join(render_sources()) or "nothing in assets/src/")
