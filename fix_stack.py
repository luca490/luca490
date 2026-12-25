"""Corrige o card "stack": rótulos de grupo longos não vazam mais por cima dos chips.

Uso (na pasta do repositório):  python fix_stack.py
- Faz backup em scripts/sections.py.stack.bak
- Pode rodar mais de uma vez: se já estiver corrigido, não faz nada.
"""
import shutil
import sys
from pathlib import Path

TARGET = Path("scripts/sections.py")

OLD_SETUP = '''    X0, X1, ROW, CHIP_H = 214, 966, 42, 30
    colors = ("accent", "secondary", "tertiary")
'''

NEW_SETUP = '''    colors = ("accent", "secondary", "tertiary")
    # o rótulo mais longo decide onde fica a divisória e onde começam os chips
    LABEL_MAX = 190
    label_size = 11
    def _label_w(size):
        return max((text_width(g["group"].upper(), size, "caps", 2.2) for g in groups), default=0) * 1.06
    while label_size > 9.5 and _label_w(label_size) > LABEL_MAX:
        label_size -= 0.5
    DIV_X = max(190, 68 + _label_w(label_size) + 22)
    X0, X1, ROW, CHIP_H = DIV_X + 24, 966, 42, 30
'''

OLD_LABEL = 'font-size="11" font-weight="700" letter-spacing="2.2"'
NEW_LABEL = 'font-size="{label_size:g}" font-weight="700" letter-spacing="2.2"'

OLD_DIV = '<path d="M190 50V{H - 18}"'
NEW_DIV = '<path d="M{DIV_X:.0f} 50V{H - 18}"'


def replace_once(text, old, new, name):
    n = text.count(old)
    if n != 1:
        sys.exit(f"Não consegui aplicar ({name}: encontrei {n} ocorrências, esperava 1). Nada foi alterado.")
    return text.replace(old, new, 1)


def main():
    if not TARGET.exists():
        sys.exit("Não achei scripts/sections.py. Rode este script dentro da pasta do repositório.")

    raw = TARGET.read_bytes().decode("utf-8")
    crlf = "\r\n" in raw
    text = raw.replace("\r\n", "\n")

    if "DIV_X" in text:
        print("A correção já está aplicada. Nada a fazer.")
        return

    text = replace_once(text, OLD_SETUP, NEW_SETUP, "medidas do stack")
    text = replace_once(text, OLD_LABEL, NEW_LABEL, "tamanho do rótulo")
    text = replace_once(text, OLD_DIV, NEW_DIV, "divisória")

    shutil.copyfile(TARGET, TARGET.with_suffix(".py.stack.bak"))
    if crlf:
        text = text.replace("\n", "\r\n")
    TARGET.write_bytes(text.encode("utf-8"))
    print("Correção aplicada em scripts/sections.py (backup: scripts/sections.py.stack.bak).")


if __name__ == "__main__":
    main()
