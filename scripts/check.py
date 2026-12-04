#!/usr/bin/env python3
# Profile README Studio · (c) 2026 Emilly Budri · MIT · https://github.com/emillybudri/profile-readme-studio
"""Quality gate for the profile. Run before every commit:

    python scripts/check.py

Fails (exit 1) on anything that breaks on GitHub or hurts accessibility;
warns on things worth a second look.
"""

import os
import re
import sys
import xml.dom.minidom

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
errors, warnings = [], []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def check_svg(path, master=False):
    name = os.path.relpath(path, ROOT)
    with open(path, encoding="utf-8") as f:
        svg = f.read()
    if not master:
        try:
            xml.dom.minidom.parseString(svg.encode("utf-8"))
        except Exception as e:
            err(f"{name}: not valid XML ({e})")
            return
    size = len(svg.encode("utf-8"))
    if size > 1_000_000:
        err(f"{name}: {size // 1024} KB, GitHub may refuse to show it (keep under ~300 KB)")
    elif size > 300_000:
        warn(f"{name}: {size // 1024} KB, heavy for a profile (embedded images? compress them)")
    if "<script" in svg:
        err(f"{name}: <script> is stripped by GitHub and does nothing")
    if "<foreignObject" in svg:
        err(f"{name}: <foreignObject> renders inconsistently inside <img>; draw with SVG shapes")
    for m in re.finditer(r'(?:href|src)="(https?:[^"]+)"', svg):
        err(f"{name}: external resource {m.group(1)[:60]} will not load inside <img>; inline it as data: URI")
    if "@import" in svg or "url(http" in svg:
        err(f"{name}: external CSS/fonts do not load inside <img>; use system font stacks")
    if "@keyframes" in svg and "prefers-reduced-motion" not in svg:
        err(f"{name}: animated but has no @media (prefers-reduced-motion: reduce) fallback")
    if 'aria-hidden="true"' not in svg and not re.search(r'aria-label="[^"]+"|<title>[^<]+</title>', svg):
        warn(f"{name}: no aria-label/<title>; describe the card for screen readers")
    # animation classes on elements that also carry a transform attribute
    animated = set(re.findall(r"\.([a-zA-Z][\w-]*)\{[^}]*animation:[^}]*\}", svg))
    for m in re.finditer(r'<(\w+)([^>]*?)\sclass="([^"]+)"([^>]*?)>', svg):
        attrs = m.group(2) + m.group(4)
        classes = set(m.group(3).split())
        if " transform=" in attrs and classes & animated:
            hits = classes & animated
            # harmless when the keyframes never touch transform
            moving = [c for c in hits if re.search(r"\." + re.escape(c) + r"\{[^}]*animation:\s*(\w+)", svg)
                      and _moves(svg, re.search(r"\." + re.escape(c) + r"\{[^}]*animation:\s*(\w+)", svg).group(1))]
            if moving:
                err(f"{name}: <{m.group(1)} class=\"{' '.join(moving)}\" transform=…> the animation replaces the "
                    f"transform and the element jumps; wrap it: <g class=\"…\"><g transform=\"…\">")
    if master:
        raw = [h for h in re.findall(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", svg)
               if not re.search(r'id="' + re.escape(h[1:]), svg)]
        if raw:
            err(f"{name}: raw colors {sorted(set(raw))[:5]} in a master; use {{{{c:role}}}} tokens so dark mode works")


def _moves(svg, keyframes):
    m = re.search(r"@keyframes\s+" + re.escape(keyframes) + r"\s*\{(.*?)\}\s*\}", svg, re.S)
    return bool(m and "transform" in m.group(1))


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    if not os.path.isdir(ASSETS):
        print("no assets/ folder: run python scripts/build.py first")
        return 1
    src = os.path.join(ASSETS, "src")
    if os.path.isdir(src):
        for f in sorted(os.listdir(src)):
            if f.endswith(".svg"):
                check_svg(os.path.join(src, f), master=True)
    for f in sorted(os.listdir(ASSETS)):
        if not f.endswith(".svg"):
            continue
        check_svg(os.path.join(ASSETS, f))
        if not f.endswith("-dark.svg") and not os.path.exists(os.path.join(ASSETS, f[:-4] + "-dark.svg")):
            warn(f"assets/{f}: no dark twin (assets/{f[:-4]}-dark.svg)")

    readme = os.path.join(ROOT, "README.md")
    if os.path.exists(readme):
        with open(readme, encoding="utf-8") as f:
            md = f.read()
        for m in re.finditer(r"<img\b[^>]*>", md):
            tag = m.group(0)
            src_m = re.search(r'src="([^"]+)"', tag)
            if not re.search(r'alt="', tag):
                err(f"README.md: <img src={src_m.group(1) if src_m else '?'}> has no alt attribute")
            elif re.search(r'alt=""', tag) and "divider" not in tag:
                warn(f"README.md: empty alt on {src_m.group(1) if src_m else '?'} (fine only for decoration)")
            if src_m and src_m.group(1).startswith("./") and not os.path.exists(os.path.join(ROOT, src_m.group(1)[2:])):
                err(f"README.md: {src_m.group(1)} does not exist")
        if "prefers-color-scheme: dark" not in md:
            warn("README.md: no <picture> dark sources; the cards will look the same in both themes")

    for w in warnings:
        print("warn ", w)
    for e in errors:
        print("ERROR", e)
    print(f"\n{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
