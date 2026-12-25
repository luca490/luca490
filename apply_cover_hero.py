"""Aplica no hero a capa estilo LinkedIn e o logo novo (cantos arredondados).

Uso (na pasta do repositório):  python apply_cover_hero.py
- Funciona com ou sem o apply_logo.py aplicado antes (o fix_stack.py é independente).
- Faz backup em scripts/sections.py.cover.bak
- Pode rodar mais de uma vez: se já estiver aplicado, não faz nada.
"""
import re
import shutil
import sys
from pathlib import Path

TARGET = Path("scripts/sections.py")

NEW_LOGO = '''LOGO_PATHS = (
    "M12.0 14.0L78.0 14.0 Q90.0 14.0 90.0 26.0L90.0 368.0 Q90.0 372.0 94.0 372.0L194.0 372.0 Q206.0 372.0 206.0 384.0L206.0 450.0 Q206.0 462.0 194.0 462.0L12.0 462.0 Q0.0 462.0 0.0 450.0L0.0 26.0 Q0.0 14.0 12.0 14.0ZM129.0 14.0L194.0 14.0 Q206.0 14.0 206.0 26.0L206.0 333.0 Q206.0 345.0 194.0 345.0L129.0 345.0 Q117.0 345.0 117.0 333.0L117.0 26.0 Q117.0 14.0 129.0 14.0ZM246.0 14.0L315.0 14.0 Q327.0 14.0 327.0 26.0L327.0 104.0 Q327.0 150.0 281.0 150.0L246.0 150.0 Q234.0 150.0 234.0 138.0L234.0 26.0 Q234.0 14.0 246.0 14.0ZM246.0 177.0L281.0 177.0 Q327.0 177.0 327.0 223.0L327.0 450.0 Q327.0 462.0 315.0 462.0L246.0 462.0 Q234.0 462.0 234.0 450.0L234.0 189.0 Q234.0 177.0 246.0 177.0ZM363.0 372.0L528.0 372.0 Q540.0 372.0 540.0 384.0L540.0 450.0 Q540.0 462.0 528.0 462.0L363.0 462.0 Q351.0 462.0 351.0 450.0L351.0 384.0 Q351.0 372.0 363.0 372.0ZM522.4 6.5L528.6 75.0 Q529.0 80.0 528.3 85.0L522.8 126.4 Q522.0 132.0 516.5 133.5L513.9 134.2 Q511.0 135.0 508.5 133.3L494.5 123.7 Q492.0 122.0 489.8 124.0L459.5 151.0 Q455.0 155.0 455.0 161.0L455.0 164.0 Q455.0 170.0 459.7 173.8L506.1 211.2 Q517.0 220.0 522.2 233.0L524.0 237.5 Q531.0 255.0 528.5 273.7L527.9 278.2 Q525.0 300.0 509.4 315.6L499.8 325.2 Q490.0 335.0 477.5 341.0L474.0 342.7 Q465.0 347.0 455.0 347.2L373.0 348.8 Q365.0 349.0 359.2 343.5L355.8 340.5 Q350.0 335.0 352.6 327.4L353.7 324.4 Q357.0 315.0 364.5 308.4L369.4 304.2 Q380.0 295.0 388.8 284.2L406.6 262.4 Q411.0 257.0 407.5 251.0L405.5 247.6 Q404.0 245.0 401.7 243.1L368.5 216.3 Q357.0 207.0 351.0 193.5L349.1 189.1 Q345.0 180.0 345.0 170.0L345.0 170.0 Q345.0 160.0 349.7 151.2L354.3 142.6 Q360.0 132.0 368.2 123.2L380.4 110.2 Q390.0 100.0 399.2 89.4L407.6 79.7 Q410.0 77.0 409.0 73.5L409.0 73.5 Q408.0 70.0 405.1 67.8L392.4 57.8 Q390.0 56.0 390.2 53.0L390.8 45.0 Q391.0 42.0 393.7 40.6L402.9 35.7 Q410.0 32.0 417.7 29.9L457.3 19.1 Q465.0 17.0 472.8 15.0L518.1 3.5 Q522.0 2.5 522.4 6.5Z")
LOGO_H = 463
'''

LOGO_FUNC = '''

def _logo(x, y, h=34, color="accent"):
    s = h / LOGO_H
    return (f'<g aria-hidden="true" transform="translate({x} {y}) scale({s:.4f})" fill="{{{{c:{color}}}}}">'
            f'<path d="{LOGO_PATHS}"/></g>')
'''

ID_ANCHOR = 'def _id(brand):\n    return brand["identity"]\n'

COVER_BLOCK = r'''# ── hero: capa (estilo capa do LinkedIn) ─────────────────────────────────

def hero_cover(brand):
    """Capa escura: curvas douradas e azuis, barras de gráfico, nome em dourado,
    subtítulo, divisória dourada e o logo LKS. Usa só as cores 'night' e 'glow',
    então fica igual nos temas claro e escuro."""
    import math
    me, cfg = _id(brand), brand.get("hero", {})
    W, H = 1000, 250
    C = lambda n: "{{c:%s}}" % n
    title = cfg.get("title") or me["name"]
    subtitle = cfg.get("subtitle") or me.get("role", "")
    tags = " \u2022 ".join(cfg.get("tags") or [])
    label = f"{title} — {subtitle}" + (f". {tags}" if tags else "")

    # texto (coluna central-direita)
    TX, TW = 505, 265
    ts = fit_size(title, TW, 42, 22, "bold", -.5)
    ss = fit_size(subtitle, TW, 19, 11)
    gs = fit_size(tags, TW, 16, 10) if tags else 16

    # curva dourada principal e feixe de curvas azuis
    xs = [-10, 172, 226, 246, 280, 324, 372, 452, 540, 620, 690]
    ys = [44, 44, 44, 62, 98, 150, 190, 200, 210, 196, 206]

    def curve(dy):
        y = [v + dy * math.exp(-((x - 330) / 130.0) ** 2) for x, v in zip(xs, ys)]
        p = [f"{a:.0f} {b:.1f}" for a, b in zip(xs, y)]
        return (f"M{p[0]} L{p[1]} C{p[2]} {p[3]} {p[4]} C{p[5]} {p[6]} {p[7]} "
                f"C{p[8]} {p[9]} {p[10]}")

    tail = " C752 214 800 226 850 230 H1010"
    gold = curve(0) + tail
    blues = "".join(
        f'<path d="{curve(d)}{tail}" fill="none" stroke="{C("heat4")}" stroke-width="{1.4 if abs(d) < 10 else 1}" opacity="{.95 if abs(d) < 10 else .5}"/>'
        for d in (-26, -18, -10, 10, 18, 26, 34))

    # barras de gráfico (silhuetas)
    bars = "".join(
        f'<rect x="{12 + i * 13}" y="{210 - (40 + (i * 37) % 80)}" width="8" height="{40 + (i * 37) % 80}" fill="{C("deep")}" opacity=".55"/>'
        for i in range(10))
    bars += "".join(
        f'<rect x="{338 + i * 14}" y="{196 - (26 + (i * 29) % 60)}" width="7" height="{26 + (i * 29) % 60}" fill="{C("heat4")}" opacity=".2"/>'
        for i in range(8))
    bars += "".join(
        f'<rect x="{944 + i * 14}" y="{H - 70 - i * 26}" width="8" height="{70 + i * 26}" fill="{C("heat4")}" opacity=".22"/>'
        for i in range(4))

    defs = (paper(W, H)
            + f'<linearGradient id="cvbg" x1="0" x2="1" y1="0" y2="1"><stop stop-color="{C("night")}"/>'
              f'<stop offset=".55" stop-color="{C("night2")}"/><stop offset="1" stop-color="{C("night")}"/></linearGradient>'
            + f'<radialGradient id="cvglow"><stop stop-color="{C("glow")}" stop-opacity=".9"/>'
              f'<stop offset="1" stop-color="{C("glow")}" stop-opacity="0"/></radialGradient>')

    return f"""{svg_open(W, H, label, "", defs)}
  <g clip-path="url(#paper-clip)">
    <rect width="{W}" height="{H}" fill="url(#cvbg)"/>
    {bars}
    <ellipse cx="880" cy="236" rx="190" ry="20" fill="url(#cvglow)" opacity=".28"/>
    {blues}
    <path d="{gold}" fill="none" stroke="{C("glow")}" stroke-width="5" opacity=".16"/>
    <path d="{gold}" fill="none" stroke="{C("glow")}" stroke-width="1.6"/>
    <path d="M700 246H800L826 228H1000" fill="none" stroke="{C("glow")}" stroke-width="1.2" opacity=".85"/>
    <path d="M760 250H832L852 238H1000" fill="none" stroke="{C("heat4")}" stroke-width="1" opacity=".5"/>
    <path d="M940 108L954 86L968 58L986 20" fill="none" stroke="{C("glow")}" stroke-width="1.4" opacity=".8"/>
    <g class="twinkle"><circle cx="345" cy="94" r="14" fill="url(#cvglow)" opacity=".7"/><circle cx="345" cy="94" r="2.6" fill="{C("glow")}"/></g>
    <g class="twinkle" style="animation-delay:-1.4s"><circle cx="986" cy="20" r="12" fill="url(#cvglow)" opacity=".7"/><circle cx="986" cy="20" r="2.6" fill="{C("glow")}"/></g>
    <g {F_BODY}>
      <text class="rise d1" x="{TX - 2}" y="112" font-size="{ts}" font-weight="700" letter-spacing="-.5" fill="{C("glow")}" {F_DISPLAY}>{esc(title)}</text>
      <text class="rise d2" x="{TX}" y="140" font-size="{ss}" letter-spacing=".6" fill="{C("on_night")}">{esc(subtitle)}</text>
      <rect class="rise d3" x="{TX}" y="153" width="150" height="2" fill="{C("glow")}"/>
      {f'<text class="rise d4" x="{TX}" y="180" font-size="{gs}" letter-spacing=".8" fill="{C("on_night")}">{esc(tags)}</text>' if tags else ""}
    </g>
    <rect x="790" y="72" width="2" height="106" fill="{C("glow")}" opacity=".85"/>
    <g class="rise d4">{_logo(814, 76, 98, "on_night")}</g>
  </g>
  {frame(W, H)}
</svg>"""
'''

NEW_HERO = '''LOGO_POS = {  # (x, y, altura) do logo em cada estilo de hero
    "stage": (40, 24, 34),
    "terminal": (40, 34, 38),
    "poster": (918, 18, 38),
    "editorial": None,  # sem espaço livre nesse layout
}


def hero(brand):
    if brand.get("hero", {}).get("layout") == "cover":  # capa estilo LinkedIn
        return hero_cover(brand)
    style = STYLE.get("hero")
    svg = {"editorial": hero_editorial, "terminal": hero_terminal, "poster": hero_poster,
           "stage": hero_stage}.get(style, hero_cards)(brand)
    pos = LOGO_POS.get(style, (40, 24, 34))  # padrão: o hero "soft"
    if not pos:
        return svg
    i = svg.rfind("</svg>")
    return svg[:i] + _logo(*pos) + "\\n" + svg[i:]
'''

LOGO_RE = re.compile(r'LOGO_PATHS = \((?:.|\n)*?"\)\n')
HERO_OLD_RE = re.compile(r"def hero\(brand\):\n(?:[ \t]+.*\n)+")
HERO_RE = re.compile(r'LOGO_POS = \{.*?return svg\[:i\] \+ _logo\(\*pos\) \+ "\\n" \+ svg\[i:\]\n', re.S)


def main():
    if not TARGET.exists():
        sys.exit("Não achei scripts/sections.py. Rode este script dentro da pasta do repositório.")

    raw = TARGET.read_bytes().decode("utf-8")
    crlf = "\r\n" in raw
    text = raw.replace("\r\n", "\n")

    if "def hero_cover" in text:
        print("A capa já está aplicada. Nada a fazer.")
        return

    has_logo = "LOGO_PATHS" in text
    if has_logo:  # logo antigo (apply_logo.py) já aplicado: troca pelo novo
        if not LOGO_RE.search(text) or "s = h / 450" not in text or not HERO_RE.search(text):
            sys.exit("O trecho do logo no sections.py está diferente do esperado. Nada foi alterado.")
    else:  # ainda sem logo: instala tudo
        if ID_ANCHOR not in text or not HERO_OLD_RE.search(text):
            sys.exit("Não encontrei _id(brand) ou hero(brand) no sections.py. Nada foi alterado.")

    shutil.copyfile(TARGET, TARGET.with_suffix(".py.cover.bak"))
    if has_logo:
        text = LOGO_RE.sub(lambda m: NEW_LOGO, text, count=1)
        text = text.replace("s = h / 450", "s = h / LOGO_H", 1)
        text = HERO_RE.sub(lambda m: COVER_BLOCK + "\n\n" + NEW_HERO, text, count=1)
    else:
        text = text.replace(ID_ANCHOR, ID_ANCHOR + "\n" + NEW_LOGO + LOGO_FUNC, 1)
        text = HERO_OLD_RE.sub(lambda m: COVER_BLOCK + "\n\n" + NEW_HERO, text, count=1)

    if crlf:
        text = text.replace("\n", "\r\n")
    TARGET.write_bytes(text.encode("utf-8"))
    print("Capa e logo novo aplicados em scripts/sections.py (backup: scripts/sections.py.cover.bak).")


if __name__ == "__main__":
    main()
