"""Aplica o logo LKS (vetor) no hero do Profile README Studio.

Uso (na pasta do repositório):  python apply_logo.py
- Faz backup em scripts/sections.py.bak
- Pode rodar mais de uma vez: se o logo já estiver aplicado, não faz nada.
"""
import re
import shutil
import sys
from pathlib import Path

TARGET = Path("scripts/sections.py")

LOGO_BLOCK = '''

# ── logo LKS (vetor; cor segue a paleta) ─────────────────────────────────

LOGO_PATHS = ("M0 0H90V360H210V450H0Z M120 0H210V330H120Z "
              "M240 0H330V95A45 45 0 0 1 285 140H240Z "
              "M240 160H285A45 45 0 0 1 330 205V450H240Z "
              "M360 360H540V450H360Z "
              "M540 0L409 42L433 65L361 150L445 240L361 330H451L540 240L451 147L483 110L511 134Z")


def _logo(x, y, h=34, color="accent"):
    s = h / 450
    return (f'<g aria-hidden="true" transform="translate({x} {y}) scale({s:.4f})" fill="{{{{c:{color}}}}}">'
            f'<path d="{LOGO_PATHS}"/></g>')
'''

NEW_HERO = '''LOGO_POS = {  # (x, y, altura) do logo em cada estilo de hero
    "stage": (40, 24, 34),
    "terminal": (40, 34, 38),
    "poster": (918, 18, 38),
    "editorial": None,  # sem espaço livre nesse layout
}


def hero(brand):
    style = STYLE.get("hero")
    svg = {"editorial": hero_editorial, "terminal": hero_terminal, "poster": hero_poster,
           "stage": hero_stage}.get(style, hero_cards)(brand)
    pos = LOGO_POS.get(style, (40, 24, 34))  # padrão: o hero "soft"
    if not pos:
        return svg
    i = svg.rfind("</svg>")
    return svg[:i] + _logo(*pos) + "\\n" + svg[i:]
'''


def main():
    if not TARGET.exists():
        sys.exit("Não achei scripts/sections.py. Rode este script dentro da pasta do repositório.")

    raw = TARGET.read_bytes().decode("utf-8")
    crlf = "\r\n" in raw
    text = raw.replace("\r\n", "\n")

    if "LOGO_PATHS" in text:
        print("O logo já está aplicado. Nada a fazer.")
        return

    anchor = 'def _id(brand):\n    return brand["identity"]\n'
    if anchor not in text:
        sys.exit("Não encontrei a função _id(brand). O arquivo está diferente do esperado; nada foi alterado.")

    hero_re = re.compile(r"def hero\(brand\):\n(?:[ \t]+.*\n)+")
    if not hero_re.search(text):
        sys.exit("Não encontrei a função hero(brand). O arquivo está diferente do esperado; nada foi alterado.")

    shutil.copyfile(TARGET, TARGET.with_suffix(".py.bak"))

    text = text.replace(anchor, anchor + LOGO_BLOCK, 1)
    text = hero_re.sub(lambda m: NEW_HERO, text, count=1)

    if crlf:
        text = text.replace("\n", "\r\n")
    TARGET.write_bytes(text.encode("utf-8"))
    print("Logo aplicado em scripts/sections.py (backup: scripts/sections.py.bak).")


if __name__ == "__main__":
    main()