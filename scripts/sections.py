# Profile README Studio · (c) 2026 Emilly Budri · MIT · https://github.com/emillybudri/profile-readme-studio
"""Generators for the static sections: hero, divider, about, stack, pillars, footer.

Each function reads brand.json and returns a master SVG (color tokens only).
A hand-drawn file in assets/src/<name>.svg always wins over the generator,
so you can start from the generated art and then make it fully your own.
"""

from svgkit import (STYLE, esc, fit_size, frame, icon, initials, paper, pill, radius,
                    sparkle, svg_open, text_width, texture, window_chrome, wrap, blob)

F_DISPLAY = 'font-family="{{t:_font.display}}"'
F_BODY = 'font-family="{{t:_font.body}}"'
F_MONO = 'font-family="{{t:_font.mono}}"'
WIDTH_MONO = 0.61


def _id(brand):
    return brand["identity"]


# ── logo LKS (vetor; cor segue a paleta) ─────────────────────────────────

LOGO_PATHS = (
    "M12.0 14.0L78.0 14.0 Q90.0 14.0 90.0 26.0L90.0 368.0 Q90.0 372.0 94.0 372.0L194.0 372.0 Q206.0 372.0 206.0 384.0L206.0 450.0 Q206.0 462.0 194.0 462.0L12.0 462.0 Q0.0 462.0 0.0 450.0L0.0 26.0 Q0.0 14.0 12.0 14.0ZM129.0 14.0L194.0 14.0 Q206.0 14.0 206.0 26.0L206.0 333.0 Q206.0 345.0 194.0 345.0L129.0 345.0 Q117.0 345.0 117.0 333.0L117.0 26.0 Q117.0 14.0 129.0 14.0ZM246.0 14.0L315.0 14.0 Q327.0 14.0 327.0 26.0L327.0 104.0 Q327.0 150.0 281.0 150.0L246.0 150.0 Q234.0 150.0 234.0 138.0L234.0 26.0 Q234.0 14.0 246.0 14.0ZM246.0 177.0L281.0 177.0 Q327.0 177.0 327.0 223.0L327.0 450.0 Q327.0 462.0 315.0 462.0L246.0 462.0 Q234.0 462.0 234.0 450.0L234.0 189.0 Q234.0 177.0 246.0 177.0ZM363.0 372.0L528.0 372.0 Q540.0 372.0 540.0 384.0L540.0 450.0 Q540.0 462.0 528.0 462.0L363.0 462.0 Q351.0 462.0 351.0 450.0L351.0 384.0 Q351.0 372.0 363.0 372.0ZM522.4 6.5L528.6 75.0 Q529.0 80.0 528.3 85.0L522.8 126.4 Q522.0 132.0 516.5 133.5L513.9 134.2 Q511.0 135.0 508.5 133.3L494.5 123.7 Q492.0 122.0 489.8 124.0L459.5 151.0 Q455.0 155.0 455.0 161.0L455.0 164.0 Q455.0 170.0 459.7 173.8L506.1 211.2 Q517.0 220.0 522.2 233.0L524.0 237.5 Q531.0 255.0 528.5 273.7L527.9 278.2 Q525.0 300.0 509.4 315.6L499.8 325.2 Q490.0 335.0 477.5 341.0L474.0 342.7 Q465.0 347.0 455.0 347.2L373.0 348.8 Q365.0 349.0 359.2 343.5L355.8 340.5 Q350.0 335.0 352.6 327.4L353.7 324.4 Q357.0 315.0 364.5 308.4L369.4 304.2 Q380.0 295.0 388.8 284.2L406.6 262.4 Q411.0 257.0 407.5 251.0L405.5 247.6 Q404.0 245.0 401.7 243.1L368.5 216.3 Q357.0 207.0 351.0 193.5L349.1 189.1 Q345.0 180.0 345.0 170.0L345.0 170.0 Q345.0 160.0 349.7 151.2L354.3 142.6 Q360.0 132.0 368.2 123.2L380.4 110.2 Q390.0 100.0 399.2 89.4L407.6 79.7 Q410.0 77.0 409.0 73.5L409.0 73.5 Q408.0 70.0 405.1 67.8L392.4 57.8 Q390.0 56.0 390.2 53.0L390.8 45.0 Q391.0 42.0 393.7 40.6L402.9 35.7 Q410.0 32.0 417.7 29.9L457.3 19.1 Q465.0 17.0 472.8 15.0L518.1 3.5 Q522.0 2.5 522.4 6.5Z")
LOGO_H = 463


def _logo(x, y, h=34, color="accent"):
    s = h / LOGO_H
    return (f'<g aria-hidden="true" transform="translate({x} {y}) scale({s:.4f})" fill="{{{{c:{color}}}}}">'
            f'<path d="{LOGO_PATHS}"/></g>')


# ── hero ─────────────────────────────────────────────────────────────────

def hero_stage(brand):
    me, hero_cfg = _id(brand), brand.get("hero", {})
    W, H, BAND = 1000, 340, 46
    name = me["name"]
    role = hero_cfg.get("kicker") or me.get("role", "")
    tagline = hero_cfg.get("tagline") or me.get("tagline", "")
    mono = initials(name, me.get("monogram"))
    keywords = hero_cfg.get("ticker") or [i for g in brand.get("stack", []) for i in g["items"]][:12]

    name_size = fit_size(name, 470, 58, 30, "bold", -1)
    tag_lines = wrap(tagline, 440, 17, max_lines=2)
    label = f"{name} — {role}. {tagline}"

    css = """
      .ticker{animation:ticker 32s linear infinite}
      @keyframes ticker{from{transform:translateX(0)}to{transform:translateX(RUN)}}
      .wave{animation:wave 11s ease-in-out infinite;transform-origin:600px 150px}
      @keyframes wave{0%,100%{transform:translateX(-6px) scaleX(1)}50%{transform:translateX(10px) scaleX(1.04)}}
      .mono-in{animation:mono 1.3s cubic-bezier(.16,1,.3,1) .3s both;transform-origin:805px 148px}
      @keyframes mono{from{opacity:0;transform:scale(.86) rotate(-6deg)}to{opacity:1;transform:scale(1) rotate(0)}}
      .orbit{transform-origin:805px 148px}
"""
    defs = (paper(W, H)
            + '<linearGradient id="night" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{{c:night}}"/>'
              '<stop offset=".65" stop-color="{{c:night2}}"/><stop offset="1" stop-color="{{c:night}}"/></linearGradient>'
            + '<linearGradient id="ribbon" x1="0" y1="1" x2="1" y2="0"><stop stop-color="{{c:accent_strong}}"/>'
              '<stop offset=".55" stop-color="{{c:accent}}"/><stop offset="1" stop-color="{{c:glow}}"/></linearGradient>'
            + '<linearGradient id="band" x1="0" x2="1"><stop stop-color="{{c:night2}}"/>'
              '<stop offset=".5" stop-color="{{c:deep}}"/><stop offset="1" stop-color="{{c:night2}}"/></linearGradient>'
            + '<radialGradient id="mist"><stop stop-color="{{c:accent_soft}}" stop-opacity=".45"/>'
              '<stop offset="1" stop-color="{{c:accent_soft}}" stop-opacity="0"/></radialGradient>'
            + '<radialGradient id="halo"><stop stop-color="{{c:glow}}" stop-opacity=".45"/>'
              '<stop offset="1" stop-color="{{c:glow}}" stop-opacity="0"/></radialGradient>'
            + f'<clipPath id="right"><path d="M590 -40 C520 40 580 90 622 132 C696 206 618 246 586 {H - BAND} H1040 V-40Z"/></clipPath>')

    wave = lambda dx: (f'M{560 + dx} -40 C{490 + dx} 40 {550 + dx} 90 {592 + dx} 132 '
                       f'C{666 + dx} 206 {588 + dx} 246 {556 + dx} {H - BAND} H1040 V-40Z')

    # ticker: one run of keywords, drawn twice so the loop is seamless
    items, x = [], 0
    for kw in keywords:
        items.append(f'<text x="{x:.0f}" y="0">{esc(kw.upper())}</text>')
        x += text_width(kw.upper(), 12, "caps", 2.2) + 22
        items.append(f'<path transform="translate({x:.0f} -4)" d="M0 -5 Q1.4 -1.4 5 0 Q1.4 1.4 0 5 Q-1.4 1.4 -5 0 Q-1.4 -1.4 0 -5Z" fill="{{{{c:glow}}}}"/>')
        x += 22
    run = max(x, W)
    ticker = "".join(items)

    links, lx = [], 40
    for item in hero_cfg.get("chips") or [me.get("website"), "@" + me.get("github", ""), me.get("location")]:
        if not item or item == "@":
            continue
        p, w = pill(lx, 0, item, 12.5, dot="accent" if not links else None)
        links.append(p)
        lx += w + 10

    tag_svg = "".join(f'<text x="40" y="{204 + i * 26}" font-size="17" fill="{{{{c:ink2}}}}">{esc(t)}</text>'
                      for i, t in enumerate(tag_lines))
    pill_y = 204 + len(tag_lines) * 26 + 6

    css = css.replace("RUN", f"-{run:.0f}px")
    return f"""{svg_open(W, H, label, css, defs)}
  <g clip-path="url(#paper-clip)">
    <rect width="{W}" height="{H}" fill="url(#paper)"/>{texture(W, H)}{texture(W, H)}
    <ellipse class="drift2" cx="150" cy="10" rx="210" ry="120" fill="url(#mist)"/>
    {blob(40, 300, 120, 1, "accent_wash", "drift")}
    {blob(120, -20, 90, 3, "accent_wash", "drift2", .8)}
    <g fill="none" stroke="{{{{c:accent_soft}}}}" stroke-width="1" opacity=".7">
      <ellipse class="drift2" cx="80" cy="40" rx="120" ry="96" stroke-dasharray="2 5"/>
      <circle class="float" cx="512" cy="232" r="7"/>
      <circle class="float" style="animation-delay:-3s" cx="470" cy="60" r="4"/>
    </g>
    {sparkle(520, 120, 7, "accent", "twinkle", .5)}

    <g class="wave">
      <path d="{wave(-30)}" fill="{{{{c:accent_wash}}}}"/>
      <path d="{wave(-16)}" fill="url(#ribbon)"/>
      <path d="{wave(-5)}" fill="{{{{c:surface}}}}"/>
      <path d="{wave(0)}" fill="url(#night)"/>
      <path d="{wave(14)}" fill="none" stroke="{{{{c:glow}}}}" stroke-opacity=".55"/>
    </g>

    <g clip-path="url(#right)">
      <ellipse cx="805" cy="148" rx="190" ry="150" fill="url(#halo)"/>
      <g class="orbit spin" fill="none" stroke="{{{{c:glow}}}}" stroke-opacity=".5">
        <circle cx="805" cy="148" r="112" stroke-dasharray="3 9"/>
        <circle cx="917" cy="148" r="5" fill="{{{{c:glow}}}}"/>
      </g>
      <circle cx="805" cy="148" r="84" fill="none" stroke="{{{{c:glow}}}}" stroke-opacity=".35"/>
      <g class="mono-in">
        <circle cx="805" cy="148" r="70" fill="{{{{c:night2}}}}" stroke="{{{{c:glow}}}}" stroke-width="1.5"/>
        <text x="805" y="{148 + fit_size(mono, 100, 58, 30, 'bold') * .35:.0f}" text-anchor="middle" font-size="{fit_size(mono, 100, 58, 30, 'bold')}" font-weight="700" letter-spacing="-1" fill="{{{{c:on_night}}}}" {F_DISPLAY}>{esc(mono)}</text>
      </g>
      {sparkle(700, 70, 6, "glow", "twinkle", 1.2)}
      {sparkle(930, 250, 8, "glow", "twinkle", 2.1)}
      {sparkle(960, 60, 4, "on_night", "twinkle", .3)}
    </g>

    <g {F_BODY}>
      <g class="rise d1">
        <circle class="live" cx="45" cy="78" r="4.5" fill="{{{{c:accent}}}}"/>
        <text x="58" y="82.5" font-size="12" font-weight="600" letter-spacing="3" fill="{{{{c:accent}}}}">{esc(role.upper())}</text>
      </g>
      <text class="rise d2" x="37" y="{88 + name_size}" font-size="{name_size}" font-weight="700" letter-spacing="-1" fill="{{{{c:ink}}}}" {F_DISPLAY}>{esc(name)}</text>
      <rect class="rise d3 grow" style="transform-origin:40px 0" x="40" y="{104 + name_size}" width="86" height="5" rx="2.5" fill="url(#ribbon)"/>
      <g class="rise d4">{tag_svg}</g>
      <g class="rise d5"><g transform="translate(0 {pill_y})">{"".join(links)}</g></g>
    </g>

    <rect y="{H - BAND}" width="{W}" height="{BAND}" fill="url(#band)"/>
    <g class="ticker" font-size="12" font-weight="600" letter-spacing="2.2" fill="{{{{c:on_night}}}}" {F_BODY}>
      <g transform="translate(24 {H - BAND / 2 + 4.5})">{ticker}</g>
      <g transform="translate({24 + run:.0f} {H - BAND / 2 + 4.5})">{ticker}</g>
    </g>
  </g>
  {frame(W, H)}
</svg>"""


# ── divider ──────────────────────────────────────────────────────────────

def divider(brand):
    css = """
      .runner{animation:runner 7s ease-in-out infinite}
      @keyframes runner{0%{transform:translateX(0);opacity:0}10%,90%{opacity:1}100%{transform:translateX(900px);opacity:0}}
"""
    defs = ('<linearGradient id="fade" x1="0" x2="1"><stop stop-color="{{c:accent}}" stop-opacity="0"/>'
            '<stop offset=".5" stop-color="{{c:accent}}" stop-opacity=".55"/>'
            '<stop offset="1" stop-color="{{c:accent}}" stop-opacity="0"/></linearGradient>')
    return f"""{svg_open(1000, 36, "", css, defs).replace(' role="img" aria-label=""', ' aria-hidden="true"').replace('<title></title>', '')}
  <rect x="50" y="17.5" width="900" height="1.2" fill="url(#fade)"/>
  <circle class="runner" cx="50" cy="18" r="2.6" fill="{{{{c:accent}}}}"/>
  <g transform="translate(500 18)">
    <rect x="-7" y="-7" width="14" height="14" rx="3" transform="rotate(45)" fill="{{{{c:bg}}}}" stroke="{{{{c:accent}}}}" stroke-width="1.4"/>
    <circle r="2.4" fill="{{{{c:accent}}}}"/>
  </g>
</svg>"""


# ── about / manifesto ────────────────────────────────────────────────────

def _prototype(x, y):
    """Illustration: a tiny app window with a card, skeleton text and a cursor
    that glides in and clicks the button (ripple)."""
    return f"""
    <g class="float" style="animation-duration:9s">
      {window_chrome(x, y, 380, 236, "", 16)}
      <rect x="{x + 18}" y="{y + 50}" width="70" height="170" rx="10" fill="{{{{c:inset}}}}"/>
      {"".join(f'<rect x="{x + 30}" y="{y + 66 + i * 24}" width="{46 - i * 6}" height="8" rx="4" fill="{{{{c:line}}}}"/>' for i in range(5))}
      <rect x="{x + 104}" y="{y + 50}" width="258" height="96" rx="12" fill="url(#cardArt)"/>
      {blob(x + 320, y + 120, 34, 2, "glow", "drift", .55)}
      {sparkle(x + 140, y + 80, 9, "on_night", "twinkle", .4)}
      <rect x="{x + 104}" y="{y + 160}" width="170" height="10" rx="5" fill="{{{{c:ink}}}}" opacity=".75"/>
      <rect x="{x + 104}" y="{y + 180}" width="220" height="8" rx="4" fill="{{{{c:line}}}}"/>
      <rect x="{x + 104}" y="{y + 196}" width="150" height="8" rx="4" fill="{{{{c:line}}}}"/>
      <rect x="{x + 286}" y="{y + 190}" width="76" height="28" rx="14" fill="{{{{c:accent}}}}"/>
      <text x="{x + 324}" y="{y + 208}" text-anchor="middle" font-size="11" font-weight="700" fill="{{{{c:surface}}}}">GO</text>
      <circle class="ripple" cx="{x + 324}" cy="{y + 204}" r="14" fill="none" stroke="{{{{c:accent}}}}" stroke-width="2"/>
      <g class="cursor"><path transform="translate({x + 336} {y + 206}) scale(.5)" d="M10 6v30l8-7 6 13 6-3-6-12h11L10 6Z" fill="{{{{c:ink}}}}" stroke="{{{{c:surface}}}}" stroke-width="2.5"/></g>
    </g>"""


def about(brand):
    cfg = brand.get("about", {})
    kicker = cfg.get("kicker", "ABOUT")
    headline = cfg.get("headline", "")
    highlight = cfg.get("highlight", "")
    body = cfg.get("body", "")
    chips = cfg.get("chips", [])[:3]

    head_lines = wrap(headline, 470, 30, "bold", 3)
    body_lines = wrap(body, 470, 15, max_lines=5)
    H = max(330, 120 + len(head_lines) * 38 + len(body_lines) * 24 + 40)

    def paint(line):
        if highlight and highlight in line:
            a, b = line.split(highlight, 1)
            return f'{esc(a)}<tspan fill="{{{{c:accent}}}}">{esc(highlight)}</tspan>{esc(b)}'
        return esc(line)

    heads = "".join(f'<text x="64" y="{112 + i * 38}" font-size="30" font-weight="700" letter-spacing="-.6" fill="{{{{c:ink}}}}" {F_DISPLAY}>{paint(t)}</text>'
                    for i, t in enumerate(head_lines))
    by = 112 + len(head_lines) * 38 + 14
    bodies = "".join(f'<text x="64" y="{by + i * 24}" font-size="15" fill="{{{{c:ink2}}}}">{esc(t)}</text>'
                     for i, t in enumerate(body_lines))

    css = """
      .cursor{animation:cursor 6s cubic-bezier(.6,0,.3,1) infinite}
      @keyframes cursor{0%{transform:translate(-160px,-120px);opacity:0}15%{opacity:1}45%,70%{transform:translate(0,0);opacity:1}100%{transform:translate(0,0);opacity:0}}
      .ripple{opacity:0;transform-origin:center;transform-box:fill-box;animation:ripple 6s ease-out infinite}
      @keyframes ripple{0%,44%{opacity:0;transform:scale(.6)}48%{opacity:.9}70%,100%{opacity:0;transform:scale(1.8)}}
"""
    defs = (paper(1000, H)
            + '<linearGradient id="cardArt" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{{c:accent_strong}}"/>'
              '<stop offset=".6" stop-color="{{c:accent}}"/><stop offset="1" stop-color="{{c:secondary}}"/></linearGradient>')

    chip_svg, cx = [], 580
    for i, c in enumerate(chips):
        p, w = pill(0, 0, c, 12, "surface", "line", "ink", ("accent", "secondary", "tertiary")[i])
        pos = ((560, 52), (880, 96), (600, H - 52))[i]
        chip_svg.append(f'<g class="float" style="animation-delay:-{i * 2}s"><g class="pop" style="animation-delay:{.6 + i * .15}s"><g transform="translate({pos[0]} {pos[1]})">{p}</g></g></g>')

    return f"""{svg_open(1000, H, f"{kicker}: {headline} {body}", css, defs)}
  <g clip-path="url(#paper-clip)">
    <rect width="1000" height="{H}" fill="url(#paper)"/>{texture(1000, H)}
    {blob(-20, 40, 150, 4, "accent_wash", "drift", .7)}
    <path d="M40 34V{H - 34}" stroke="{{{{c:accent}}}}" stroke-width="3" stroke-linecap="round"/>
    <circle class="drift2" cx="520" cy="44" r="16" fill="none" stroke="{{{{c:accent_soft}}}}" stroke-dasharray="3 4"/>
    <g {F_BODY}>
      <text class="rise d1" x="64" y="62" font-size="12" font-weight="600" letter-spacing="3" fill="{{{{c:accent}}}}">{esc(kicker.upper())}</text>
      <g class="rise d2">{heads}</g>
      <g class="rise d3">{bodies}</g>
      <g class="rise d4">{_prototype(586, (H - 236) / 2)}</g>
      {"".join(chip_svg)}
    </g>
  </g>
  {frame(1000, H)}
</svg>"""


# ── stack ────────────────────────────────────────────────────────────────

def stack(brand):
    groups = brand.get("stack", [])
    me = _id(brand)
    label = "Tools: " + ", ".join(i for g in groups for i in g["items"])
    colors = ("accent", "secondary", "tertiary")
    # o rótulo mais longo decide onde fica a divisória e onde começam os chips
    LABEL_MAX = 190
    label_size = 11
    def _label_w(size):
        return max((text_width(g["group"].upper(), size, "caps", 2.2) for g in groups), default=0) * 1.06
    while label_size > 9.5 and _label_w(label_size) > LABEL_MAX:
        label_size -= 0.5
    DIV_X = max(190, 68 + _label_w(label_size) + 22)
    X0, X1, ROW, CHIP_H = DIV_X + 24, 966, 42, 30

    rows_svg, y, n = [], 70, 0
    for gi, g in enumerate(groups):
        x, line_y, chips = X0, y, []
        for item in g["items"]:
            w = text_width(item, 12.5) + 44
            if x + w > X1:
                x, line_y = X0, line_y + ROW
            p, _ = pill(0, 0, item, 12.5, "surface", "line", "ink", colors[(gi + len(chips)) % 3])
            chips.append(f'<g class="pop" style="animation-delay:{.15 + n * .03:.2f}s"><g transform="translate({x:.0f} {line_y})">{p}</g></g>')
            x += w + 10
            n += 1
        block_h = line_y - y + CHIP_H
        rows_svg.append(
            f'<g class="rise" style="animation-delay:{gi * .08:.2f}s">'
            f'{icon(g.get("icon", "spark"), 36, y + block_h / 2 - 11, 22, colors[gi % 3], 2.2)}'
            f'<text x="68" y="{y + block_h / 2 + 4:.0f}" font-size="{label_size:g}" font-weight="700" letter-spacing="2.2" fill="{{{{c:{colors[gi % 3]}}}}}">{esc(g["group"].upper())}</text>'
            f'</g>' + "".join(chips))
        y = line_y + CHIP_H + 26
        if gi < len(groups) - 1:
            rows_svg.append(f'<path d="M36 {y - 13}H966" stroke="{{{{c:line}}}}" stroke-dasharray="2 5"/>')
    H = y + 14

    return f"""{svg_open(1000, H, label, "", "")}
  {window_chrome(1, 1, 998, H - 2, f"{me.get('github', 'me')} / toolkit", 18, "surface")}
  <path d="M{DIV_X:.0f} 50V{H - 18}" stroke="{{{{c:line}}}}"/>
  <g {F_BODY}>{"".join(rows_svg)}</g>
</svg>"""


# ── pillars ──────────────────────────────────────────────────────────────

def pillars(brand):
    items = brand.get("pillars", [])[:3]
    colors = ("accent", "secondary", "tertiary")
    cols = []
    max_lines = 0
    for i, p in enumerate(items):
        lines = wrap(p["text"], 262, 14, max_lines=5)
        max_lines = max(max_lines, len(lines))
        x = 40 + i * 320
        body = "".join(f'<text x="{x}" y="{170 + j * 22}" font-size="14" fill="{{{{c:ink2}}}}">{esc(t)}</text>'
                       for j, t in enumerate(lines))
        c = colors[i]
        cols.append(f"""
    <g class="rise d{i + 1}">
      <circle class="float" style="animation-delay:-{i * 2}s" cx="{x + 26}" cy="56" r="30" fill="{{{{c:accent_wash}}}}"/>
      {icon(p.get("icon", "spark"), x + 6, 36, 40, c, 2.4)}
      <text x="{x + 240}" y="58" text-anchor="end" font-size="13" letter-spacing="2" fill="{{{{c:ink3}}}}" {F_MONO}>{i + 1:02d}</text>
      <rect class="grow" style="transform-origin:{x}px 0;animation-delay:{.4 + i * .15}s" x="{x}" y="104" width="44" height="4" rx="2" fill="{{{{c:{c}}}}}"/>
      <text x="{x}" y="140" font-size="21" font-weight="700" letter-spacing="-.3" fill="{{{{c:ink}}}}" {F_DISPLAY}>{esc(p["title"])}</text>
      {body}
    </g>""")
    H = 170 + max_lines * 22 + 30
    seps = "".join(f'<path d="M{20 + i * 320} 40V{H - 40}" stroke="{{{{c:line}}}}"/>' for i in (1, 2))
    label = "Principles: " + "; ".join(f'{p["title"]} — {p["text"]}' for p in items)
    return f"""{svg_open(1000, H, label, "", "")}
  {seps}
  <g {F_BODY}>{"".join(cols)}</g>
</svg>"""


# ── footer ───────────────────────────────────────────────────────────────

def footer_stage(brand):
    me, cfg = _id(brand), brand.get("footer", {})
    W, H = 1000, 300
    kicker = cfg.get("kicker", "LET'S BUILD SOMETHING")
    headline = cfg.get("headline", "Let's talk?")
    sub = cfg.get("sub", "")
    links = cfg.get("links") or [x for x in (me.get("website"), me.get("linkedin"), me.get("email")) if x]

    head_lines = wrap(headline, 760, 36, "bold", 2)
    hs = "".join(f'<text x="500" y="{126 + i * 44}" font-size="36" font-weight="700" letter-spacing="-.8" fill="{{{{c:on_night}}}}" {F_DISPLAY}>{esc(t)}</text>'
                 for i, t in enumerate(head_lines))
    sy = 126 + len(head_lines) * 44 - 6

    pills, widths = [], []
    for i, l in enumerate(links[:4]):
        p, w = pill(0, 0, l, 13, "night2", "glow", "on_night", "glow" if i == 0 else None, 18, 34)
        pills.append(p)
        widths.append(w)
    total = sum(widths) + 12 * (len(widths) - 1)
    px, row = 500 - total / 2, []
    for p, w in zip(pills, widths):
        row.append(f'<g transform="translate({px:.0f} 0)">{p}</g>')
        px += w + 12

    defs = ('<linearGradient id="nightbg" x2="1" y2="1"><stop stop-color="{{c:night}}"/>'
            '<stop offset="1" stop-color="{{c:night2}}"/></linearGradient>'
            '<linearGradient id="ribbon" x2="1"><stop stop-color="{{c:deep}}"/>'
            '<stop offset="1" stop-color="{{c:night2}}"/></linearGradient>'
            f'<clipPath id="fclip"><rect width="{W}" height="{H}" rx="{radius()}"/></clipPath>')
    label = f"{kicker}. {headline} {sub} " + " · ".join(links)
    return f"""{svg_open(W, H, label, "", defs)}
  <g clip-path="url(#fclip)">
    <rect width="{W}" height="{H}" fill="url(#nightbg)"/>
    <g class="drift">
      <path d="M-70 170 C50 110 90 220 210 220 S340 310 440 350 V400 H-70Z" fill="url(#ribbon)" opacity=".9"/>
      <path d="M-70 188 C50 128 90 238 210 238 S340 318 420 340" fill="none" stroke="{{{{c:glow}}}}" stroke-opacity=".6"/>
    </g>
    <g class="drift2">
      <path d="M860 -60 C780 6 910 30 880 100 S930 226 1040 250 V-60Z" fill="url(#ribbon)" opacity=".9"/>
      <path d="M884 -60 C804 6 934 30 904 100 S954 226 1064 250" fill="none" stroke="{{{{c:glow}}}}" stroke-opacity=".5"/>
    </g>
    <g fill="none" stroke="{{{{c:glow}}}}" stroke-opacity=".6">
      <circle class="float" cx="70" cy="60" r="9"/><circle class="float" style="animation-delay:-2s" cx="950" cy="160" r="7"/>
    </g>
    {sparkle(160, 90, 7, "glow", "twinkle", .3)}
    {sparkle(840, 250, 9, "glow", "twinkle", 1.4)}
    {sparkle(800, 60, 4, "on_night", "twinkle", 2.2)}
    <g text-anchor="middle" {F_BODY}>
      <text class="rise d1" x="500" y="74" font-size="12" font-weight="600" letter-spacing="3.4" fill="{{{{c:glow}}}}">{esc(kicker.upper())}</text>
      <g class="rise d2">{hs}</g>
      {f'<text class="rise d3" x="500" y="{sy + 22}" font-size="15" fill="{{{{c:on_night2}}}}">{esc(sub)}</text>' if sub else ""}
    </g>
    <g class="rise d4" text-anchor="start" {F_BODY}><g transform="translate(0 {sy + 46})">{"".join(row)}</g></g>
  </g>
</svg>"""


# ── hero: editorial ──────────────────────────────────────────────────────

def hero_editorial(brand):
    """Magazine cover: a huge name with an accent full stop, hairline rules,
    three columns of facts, keywords set in small caps along the bottom."""
    me, cfg = _id(brand), brand.get("hero", {})
    W, H = 1000, 340
    name = me["name"]
    role = cfg.get("kicker") or me.get("role", "")
    tagline = cfg.get("tagline") or me.get("tagline", "")
    keywords = cfg.get("ticker") or [i for g in brand.get("stack", []) for i in g["items"]][:8]
    size = fit_size(name + ".", 900, 96, 44, "bold", -2)
    tag = wrap(tagline, 300, 15, max_lines=3)
    facts = [x for x in (me.get("location"), me.get("website"), "@" + me.get("github", "")) if x and x != "@"]
    issue = cfg.get("issue", "PROFILE · " + str(__import__("datetime").date.today().year))
    kw = "  /  ".join(k.upper() for k in keywords)
    col = lambda x, title, lines, d: (
        f'<g class="rise {d}"><text x="{x}" y="232" font-size="10.5" font-weight="700" letter-spacing="2.4" fill="{{{{c:accent}}}}">{esc(title)}</text>'
        + "".join(f'<text x="{x}" y="{256 + i * 21}" font-size="15" fill="{{{{c:ink2}}}}">{esc(t)}</text>' for i, t in enumerate(lines)) + "</g>")
    return f"""{svg_open(W, H, f"{name} — {role}. {tagline}", "", paper(W, H))}
  <g clip-path="url(#paper-clip)">
    <rect width="{W}" height="{H}" fill="url(#paper)"/>{texture(W, H)}
    <g {F_BODY}>
      <g class="rise d1">
        <text x="40" y="46" font-size="11" letter-spacing="2.4" fill="{{{{c:ink3}}}}" {F_MONO}>{esc(issue.upper())}</text>
        <text x="960" y="46" text-anchor="end" font-size="11" letter-spacing="2.4" fill="{{{{c:ink3}}}}" {F_MONO}>{esc(role.upper())}</text>
      </g>
      <path class="grow" style="transform-origin:40px 0" d="M40 62H960" stroke="{{{{c:ink}}}}" stroke-width="1.5"/>
      <text class="rise d2" x="34" y="{80 + size * .82:.0f}" font-size="{size}" font-weight="700" letter-spacing="-2" fill="{{{{c:ink}}}}" {F_DISPLAY}>{esc(name)}<tspan fill="{{{{c:accent}}}}">.</tspan></text>
      <path class="grow" style="transform-origin:40px 0;animation-delay:.5s" d="M40 204H960" stroke="{{{{c:line}}}}" stroke-width="1.5"/>
      {col(40, "WHAT I DO", wrap(role, 280, 15, max_lines=3), "d3")}
      {col(360, "THE PROMISE", tag, "d4")}
      {col(680, "FIND ME", facts[:3], "d5")}
      <rect class="grow" style="transform-origin:40px 0;animation-delay:.7s" x="40" y="306" width="48" height="4" fill="{{{{c:accent}}}}"/>
      <text class="rise d6" x="104" y="312" font-size="10.5" letter-spacing="1.6" fill="{{{{c:ink3}}}}" {F_MONO}>{esc(kw)}</text>
    </g>
  </g>
  {frame(W, H)}
</svg>"""


# ── hero: terminal ───────────────────────────────────────────────────────

def hero_terminal(brand):
    """A terminal that types the introduction line by line (clip rect grows
    with steps()), identity on the left over a dot grid."""
    me, cfg = _id(brand), brand.get("hero", {})
    W, H = 1000, 340
    name, role = me["name"], cfg.get("kicker") or me.get("role", "")
    stack = [i for g in brand.get("stack", []) for i in g["items"]][:4]
    lines = cfg.get("terminal") or [
        ["$", "whoami"], ["→", role],
        ["$", "cat stack.txt"], ["→", " · ".join(stack)],
        ["$", "echo $CONTACT"], ["→", me.get("website") or me.get("email") or "@" + me.get("github", "")],
    ]
    rows, clips, css_rows = [], [], []
    y = 112
    for i, (sym, text) in enumerate(lines[:7]):
        text = text if len(text) <= 40 else text[:39] + "…"
        prompt = sym == "$"
        clips.append(f'<clipPath id="l{i}"><rect class="type t{i}" x="562" y="{y - 17}" width="380" height="24"/></clipPath>')
        rows.append(f'<g clip-path="url(#l{i})"><text x="564" y="{y}" fill="{{{{c:glow}}}}">{esc(sym)} '
                    f'<tspan fill="{{{{c:{"on_night" if prompt else "on_night2"}}}}}">{esc(text)}</tspan></text></g>')
        css_rows.append(f".t{i}{{animation-delay:{.6 + i * 1.1:.1f}s}}")
        last_y, last_len = y, len(text) + 2
        y += 28 if prompt else 34
    caret_x = 564 + last_len * 14 * WIDTH_MONO + 4
    css = ("\n      .type{transform-box:fill-box;transform-origin:left;animation:type 1s steps(30) both}"
           "\n      @keyframes type{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
           "\n      .caret{animation:caret 1s steps(1) infinite}@keyframes caret{50%{opacity:0}}"
           "\n      " + "".join(css_rows) + "\n")
    name_size = fit_size(name, 460, 46, 26, "bold", -1)
    return f"""{svg_open(W, H, f"{name} — {role}", css, paper(W, H) + "".join(clips) + '<linearGradient id="term" x2="1" y2="1"><stop stop-color="{{c:night}}"/><stop offset="1" stop-color="{{c:night2}}"/></linearGradient>')}
  <g clip-path="url(#paper-clip)">
    <rect width="{W}" height="{H}" fill="url(#paper)"/>{texture(W, H)}
    <g {F_BODY}>
      <g class="rise d1"><circle class="live" cx="45" cy="92" r="4.5" fill="{{{{c:live}}}}"/>
        <text x="58" y="96.5" font-size="12" letter-spacing="2" fill="{{{{c:accent}}}}" {F_MONO}>ONLINE{(" · " + esc(me["location"].upper())) if me.get("location") else ""}</text></g>
      <text class="rise d2" x="40" y="{118 + name_size}" font-size="{name_size}" font-weight="700" letter-spacing="-1" fill="{{{{c:ink}}}}" {F_DISPLAY}>{esc(name)}</text>
      <rect class="grow" style="transform-origin:40px 0" x="40" y="{136 + name_size}" width="64" height="4" fill="{{{{c:accent}}}}"/>
      {"".join(f'<text class="rise d3" x="40" y="{176 + name_size + i * 24}" font-size="15" fill="{{{{c:ink2}}}}">{esc(t)}</text>' for i, t in enumerate(wrap(cfg.get("tagline") or me.get("tagline", ""), 440, 15, max_lines=3)))}
      <text class="rise d4" x="40" y="300" font-size="12" fill="{{{{c:ink3}}}}" {F_MONO}>$ git clone github.com/{esc(me.get("github", ""))}</text>
    </g>
    <g class="float" style="animation-duration:9s">
      <rect x="532" y="44" width="430" height="256" rx="{min(radius(14), 14)}" fill="url(#term)" stroke="{{{{c:glow}}}}" stroke-opacity=".35"/>
      <path d="M532 76H962" stroke="{{{{c:glow}}}}" stroke-opacity=".2"/>
      <circle cx="554" cy="60" r="5" fill="{{{{c:tertiary}}}}"/><circle cx="571" cy="60" r="5" fill="{{{{c:secondary}}}}"/><circle cx="588" cy="60" r="5" fill="{{{{c:accent_soft}}}}"/>
      <text x="747" y="64" text-anchor="middle" font-size="11" fill="{{{{c:on_night2}}}}" {F_MONO}>~/{esc(me.get("github", ""))} — zsh</text>
      <g font-size="14" {F_MONO}>{"".join(rows)}
        <rect class="caret" x="{caret_x:.0f}" y="{last_y - 13}" width="8" height="16" fill="{{{{c:glow}}}}"/></g>
    </g>
  </g>
  {frame(W, H)}
</svg>"""


# ── hero: poster ─────────────────────────────────────────────────────────

def hero_poster(brand):
    """Bold poster: name stacked huge, ink outlines, hard shadows, flat
    geometric shapes that float, a solid ink marquee at the bottom."""
    me, cfg = _id(brand), brand.get("hero", {})
    W, H, BAND = 1000, 340, 44
    name, role = me["name"], cfg.get("kicker") or me.get("role", "")
    words = name.split()
    lines = [" ".join(words[:-1]), words[-1]] if len(words) > 1 else [name]
    size = min(fit_size(l.upper(), 560, 78, 34, "caps") for l in lines)
    keywords = cfg.get("ticker") or [i for g in brand.get("stack", []) for i in g["items"]][:10]
    items, x = [], 0
    for k in keywords:
        items.append(f'<text x="{x:.0f}" y="0">{esc(k.upper())}</text>')
        x += text_width(k.upper(), 14, "caps", 1.5) + 18
        items.append(f'<rect x="{x:.0f}" y="-10" width="10" height="10" transform="rotate(45 {x + 5:.0f} -5)" fill="{{{{c:accent_soft}}}}"/>')
        x += 28
    run = max(x, W)
    css = ("\n      .ticker{animation:ticker 26s linear infinite}"
           f"\n      @keyframes ticker{{to{{transform:translateX(-{run:.0f}px)}}}}\n")
    chips, cx = [], 40
    for i, c in enumerate([me.get("website"), "@" + me.get("github", ""), me.get("location")]):
        if not c or c == "@":
            continue
        p, w = pill(cx, 0, c, 13, ("accent_wash", "surface", "surface")[i % 3], "ink", "ink", None, 14, 32)
        chips.append(p)
        cx += w + 14
    name_svg = "".join(f'<text x="38" y="{70 + (i + 1) * size * .92:.0f}" font-size="{size}" font-weight="900" letter-spacing="-1" fill="{{{{c:{"ink" if i == 0 else "accent"}}}}}" {F_DISPLAY}>{esc(l.upper())}</text>'
                       for i, l in enumerate(lines))
    top = 70 + len(lines) * size * .92
    return f"""{svg_open(W, H, f"{name} — {role}", css, paper(W, H))}
  <g clip-path="url(#paper-clip)">
    <rect width="{W}" height="{H}" fill="url(#paper)"/>{texture(W, H)}
    <g class="float"><circle cx="800" cy="130" r="96" fill="{{{{c:accent}}}}" stroke="{{{{c:ink}}}}" stroke-width="3"/></g>
    <g class="drift"><rect x="840" y="150" width="110" height="110" transform="rotate(12 895 205)" fill="{{{{c:secondary}}}}" stroke="{{{{c:ink}}}}" stroke-width="3"/></g>
    <g class="drift2"><path d="M650 286 A70 70 0 0 1 790 286Z" fill="{{{{c:tertiary}}}}" stroke="{{{{c:ink}}}}" stroke-width="3"/></g>
    <g class="twinkle"><path d="M700 60l8 18 18 8-18 8-8 18-8-18-18-8 18-8z" fill="{{{{c:ink}}}}"/></g>
    <g {F_BODY}>
      <g class="rise d1"><rect x="40" y="34" width="{text_width(role.upper(), 11, 'caps', 2) + 24:.0f}" height="26" fill="{{{{c:ink}}}}"/>
        <text x="52" y="51.5" font-size="11" font-weight="700" letter-spacing="2" fill="{{{{c:bg}}}}">{esc(role.upper())}</text></g>
      <g class="rise d2">{name_svg}</g>
      <g class="rise d4"><g transform="translate(0 {min(top + 22, H - BAND - 46):.0f})">{"".join(chips)}</g></g>
    </g>
    <rect y="{H - BAND}" width="{W}" height="{BAND}" fill="{{{{c:ink}}}}"/>
    <g class="ticker" font-size="14" font-weight="800" letter-spacing="1.5" fill="{{{{c:bg}}}}" {F_BODY}>
      <g transform="translate(24 {H - BAND / 2 + 5})">{"".join(items)}</g>
      <g transform="translate({24 + run:.0f} {H - BAND / 2 + 5})">{"".join(items)}</g>
    </g>
  </g>
  {frame(W, H)}
</svg>"""


# ── footer: plain ────────────────────────────────────────────────────────

def footer_plain(brand):
    """Footer for every direction but "soft": the call to action on the card
    paper, links as a list of rows with arrows."""
    me, cfg = _id(brand), brand.get("footer", {})
    W, H = 1000, 260
    kicker = cfg.get("kicker", "Let's build something")
    headline = cfg.get("headline", "Let's talk?")
    sub = cfg.get("sub", "")
    links = (cfg.get("links") or [x for x in (me.get("website"), me.get("linkedin"), me.get("email")) if x])[:4]
    heads = wrap(headline, 560, 34, "bold", 2)
    hs = "".join(f'<text x="40" y="{108 + i * 42}" font-size="34" font-weight="700" letter-spacing="-.8" fill="{{{{c:ink}}}}" {F_DISPLAY}>{esc(t)}</text>'
                 for i, t in enumerate(heads))
    sy = 108 + len(heads) * 42
    rows = []
    row_h = 44
    y0 = (H - row_h * len(links)) / 2
    for i, l in enumerate(links):
        y = y0 + i * row_h
        rows.append(f'<g class="rise d{i + 2}"><path d="M660 {y + row_h:.0f}H960" stroke="{{{{c:line}}}}"/>'
                    f'<text x="660" y="{y + 28:.0f}" font-size="14" fill="{{{{c:ink}}}}">{esc(l)}</text>'
                    f'<path d="M944 {y + 23:.0f}h14m-6-6 6 6-6 6" fill="none" stroke="{{{{c:accent}}}}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>')
    label = f"{kicker}. {headline} {sub} " + " · ".join(links)
    return f"""{svg_open(W, H, label, "", paper(W, H))}
  <g clip-path="url(#paper-clip)">
    <rect width="{W}" height="{H}" fill="url(#paper)"/>{texture(W, H)}
    {blob(560, 250, 90, 2, "accent_wash", "drift", .8)}
    {sparkle(600, 50, 7, "accent", "twinkle", .4)}
    <g {F_BODY}>
      <text class="rise d1" x="40" y="58" font-size="11.5" font-weight="700" letter-spacing="3" fill="{{{{c:accent}}}}">{esc(kicker.upper())}</text>
      <g class="rise d2">{hs}</g>
      {f'<text class="rise d3" x="40" y="{sy + 4}" font-size="15" fill="{{{{c:ink2}}}}">{esc(sub)}</text>' if sub else ""}
      <path d="M620 40V{H - 40}" stroke="{{{{c:line}}}}"/>
      {"".join(rows)}
    </g>
  </g>
  {frame(W, H)}
</svg>"""


# ── hero: floating cards ─────────────────────────────────────────────────

def hero_cards(brand):
    """Soft, friendly: text left; on the right a color mesh with a floating
    profile card (avatar, name, availability), a "currently" note and a badge."""
    me, cfg = _id(brand), brand.get("hero", {})
    W, H = 1000, 340
    name = me["name"]
    role = cfg.get("kicker") or me.get("role", "")
    tagline = cfg.get("tagline") or me.get("tagline", "")
    mono = initials(name, me.get("monogram"))
    status = cfg.get("status", "Open to new projects")
    current = cfg.get("currently") or ("Building with " + ", ".join([i for g in brand.get("stack", []) for i in g["items"]][:2]))
    badge_icon = cfg.get("icon", "spark")
    name_size = fit_size(name, 480, 56, 30, "bold", -1)
    tag_lines = wrap(tagline, 450, 17, max_lines=3)
    chips, cx = [], 40
    for i, k in enumerate((cfg.get("ticker") or [i for g in brand.get("stack", []) for i in g["items"]])[:4]):
        p, w = pill(cx, 0, k, 12.5, "surface", "line", "ink2", ("accent", "secondary", "tertiary", "accent")[i])
        if cx + w > 540:
            break
        chips.append(f'<g class="pop" style="animation-delay:{.5 + i * .1:.1f}s"><g transform="translate(0 0)">{p}</g></g>')
        cx += w + 10
    R = radius(20)
    defs = (paper(W, H)
            + '<linearGradient id="avatar" x1="0" y1="0" x2="1" y2="1"><stop stop-color="{{c:accent}}"/><stop offset="1" stop-color="{{c:secondary}}"/></linearGradient>'
            + '<filter id="lift" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="{{c:accent_strong}}" flood-opacity=".18"/></filter>')
    ty = 108 + name_size
    return f"""{svg_open(W, H, f"{name} — {role}. {tagline}", "", defs)}
  <g clip-path="url(#paper-clip)">
    <rect width="{W}" height="{H}" fill="url(#paper)"/>{texture(W, H)}
    {blob(800, 110, 190, 0, "accent_wash", "drift")}
    {blob(930, 300, 120, 3, "accent_soft", "drift2", .45)}
    {blob(600, 320, 90, 5, "accent_wash", "drift2", .9)}
    {sparkle(560, 70, 8, "accent", "twinkle", .2)}
    {sparkle(960, 50, 6, "tertiary", "twinkle", 1.3)}

    <g {F_BODY}>
      <text class="rise d1" x="40" y="78" font-size="12" font-weight="600" letter-spacing="3" fill="{{{{c:accent}}}}">{esc(role.upper())}</text>
      <text class="rise d2" x="37" y="{84 + name_size}" font-size="{name_size}" font-weight="700" letter-spacing="-1" fill="{{{{c:ink}}}}" {F_DISPLAY}>{esc(name)}</text>
      <g class="rise d3">{"".join(f'<text x="40" y="{ty + 28 + i * 25}" font-size="17" fill="{{{{c:ink2}}}}">{esc(t)}</text>' for i, t in enumerate(tag_lines))}</g>
      <g transform="translate(0 {min(ty + 40 + len(tag_lines) * 25, H - 52)})">{"".join(chips)}</g>

      <g class="float"><g filter="url(#lift)">
        <rect x="640" y="58" width="270" height="168" rx="{R}" fill="{{{{c:surface}}}}" stroke="{{{{c:line}}}}"/>
        <circle cx="690" cy="110" r="30" fill="url(#avatar)"/>
        <text x="690" y="118" text-anchor="middle" font-size="21" font-weight="700" fill="{{{{c:surface}}}}" {F_DISPLAY}>{esc(mono)}</text>
        <text x="734" y="104" font-size="15" font-weight="700" fill="{{{{c:ink}}}}">{esc(name if len(name) <= 18 else name.split()[0])}</text>
        <text x="734" y="124" font-size="11.5" fill="{{{{c:ink3}}}}">@{esc(me.get("github", ""))}</text>
        <rect x="662" y="158" width="226" height="1" fill="{{{{c:line}}}}"/>
        <circle class="live" cx="672" cy="190" r="5" fill="{{{{c:live}}}}"/>
        <text x="686" y="194.5" font-size="12.5" fill="{{{{c:ink2}}}}">{esc(status)}</text>
      </g></g>
      <g class="float" style="animation-delay:-2.5s"><g filter="url(#lift)">
        <rect x="566" y="214" width="230" height="64" rx="{min(R, 16)}" fill="{{{{c:surface}}}}" stroke="{{{{c:line}}}}"/>
        <text x="584" y="238" font-size="9.5" font-weight="700" letter-spacing="2" fill="{{{{c:accent}}}}">CURRENTLY</text>
        <text x="584" y="260" font-size="13" fill="{{{{c:ink}}}}">{esc(current if len(current) <= 28 else current[:27] + "…")}</text>
      </g></g>
      <g class="float" style="animation-delay:-4s"><g filter="url(#lift)">
        <circle cx="918" cy="250" r="34" fill="{{{{c:surface}}}}" stroke="{{{{c:line}}}}"/>
        {icon(badge_icon, 900, 232, 36, "accent", 2.4)}
      </g></g>
    </g>
  </g>
  {frame(W, H)}
</svg>"""


# ── hero: capa (estilo capa do LinkedIn) ─────────────────────────────────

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


LOGO_POS = {  # (x, y, altura) do logo em cada estilo de hero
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
    return svg[:i] + _logo(*pos) + "\n" + svg[i:]


def footer(brand):
    return footer_stage(brand) if STYLE.get("footer") == "stage" else footer_plain(brand)


GENERATORS = {
    "hero": hero, "divider": divider, "about": about,
    "stack": stack, "pillars": pillars, "footer": footer,
}
