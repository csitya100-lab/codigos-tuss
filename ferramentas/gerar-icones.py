"""Gera os ícones do app (PWA) a partir de formas geométricas simples.

Fundo vermelho-tijolo e a sigla TUSS em branco, desenhada com retângulos e
arcos (sem fontes nem imagens de terceiros). Requer Pillow:  pip install pillow
Uso, a partir da raiz do repositório:  python ferramentas/gerar-icones.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

TIJOLO = (184, 50, 27, 255)  # #b8321b
BRANCO = (255, 255, 255, 255)
SS = 8  # desenha 8x maior e reduz: bordas suaves
SAIDA = Path(__file__).resolve().parent.parent / "icons"

TRACO = 0.22  # espessura da letra, em fração da altura
LARG = {"T": 0.74, "U": 0.70, "S": 0.70}
ESPACO = {("T", "U"): 0.06, ("U", "S"): 0.11, ("S", "S"): 0.11}
PALAVRA = "TUSS"


def largura_palavra():
    total = sum(LARG[c] for c in PALAVRA)
    total += sum(ESPACO[(a, b)] for a, b in zip(PALAVRA, PALAVRA[1:]))
    return total  # em alturas de letra


def letra(d, c, x, y, h):
    w = TRACO * h
    lw = LARG[c] * h
    if c == "T":
        d.rectangle([x, y, x + lw, y + w], fill=BRANCO)
        d.rectangle([x + lw / 2 - w / 2, y, x + lw / 2 + w / 2, y + h], fill=BRANCO)
    elif c == "U":
        r = lw / 2
        cy = y + h - r
        d.rectangle([x, y, x + w, cy + 1], fill=BRANCO)
        d.rectangle([x + lw - w, y, x + lw, cy + 1], fill=BRANCO)
        d.arc([x, y + h - 2 * r, x + lw, y + h], 0, 180, fill=BRANCO, width=round(w))
    elif c == "S":
        ry = (h + w) / 4  # dois laços empilhados que dividem o traço do meio
        d.arc([x, y, x + lw, y + 2 * ry], 90, 340, fill=BRANCO, width=round(w))
        d.arc([x, y + 2 * ry - w, x + lw, y + h], 270, 160, fill=BRANCO, width=round(w))


def icone(tam, larg_texto, arredondado):
    """larg_texto: largura de TUSS em fração do ícone."""
    S = tam * SS
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if arredondado:
        d.rounded_rectangle([0, 0, S - 1, S - 1], radius=round(S * 0.22), fill=TIJOLO)
    else:
        d.rectangle([0, 0, S, S], fill=TIJOLO)
    h = larg_texto * S / largura_palavra()
    x = (S - larg_texto * S) / 2
    y = (S - h) / 2
    for i, c in enumerate(PALAVRA):
        letra(d, c, x, y, h)
        x += LARG[c] * h
        if i + 1 < len(PALAVRA):
            x += ESPACO[(c, PALAVRA[i + 1])] * h
    return img.resize((tam, tam), Image.Resampling.LANCZOS)


def main():
    SAIDA.mkdir(exist_ok=True)
    # "any": quadrado de cantos arredondados, sigla grande
    icone(192, 0.74, True).save(SAIDA / "icon-192.png", optimize=True)
    icone(512, 0.74, True).save(SAIDA / "icon-512.png", optimize=True)
    # "maskable": fundo até a borda, sigla dentro da zona segura central
    # (o Android recorta o ícone em círculo, gota etc.)
    icone(192, 0.55, False).save(SAIDA / "icon-maskable-192.png", optimize=True)
    icone(512, 0.55, False).save(SAIDA / "icon-maskable-512.png", optimize=True)
    # iPhone/iPad: quadrado cheio, sem transparência (o iOS arredonda sozinho)
    icone(180, 0.70, False).convert("RGB").save(SAIDA / "apple-touch-icon.png", optimize=True)
    print("Ícones gravados em", SAIDA)


if __name__ == "__main__":
    main()
