"""Genel çizim yardımcıları ve hazır alan modelleri (etiketler LaTeX yolları)."""
from texsvg import render, paths

NAVY = "#1F2A37"
ACC = "#E07A2F"
BLUE = "#2F6FB0"
LBLUE = "#CFE0F2"
LORA = "#F7D9C2"
GRAY = "#D9D4CC"


def lab(tex, cx, cy, px=27, color=NAVY):
    """label centered at (cx, cy)"""
    sc = px * 1.42 / 10
    r = render(tex)
    w, h = r["w"] * sc, r["h"] * sc
    e, _, _ = paths(tex, sc, cx - w / 2, cy - h / 2, color)
    return "".join(e)


def svg(W, H, body, aria):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'aria-label="{aria}">' + body + "</svg>")


def rect(x, y, w, h, fill, stroke=NAVY, sw=2.5, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'


def arrow(x1, y1, x2, y2, color=NAVY):
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    hx, hy = x2 - 18 * math.cos(ang), y2 - 18 * math.sin(ang)
    px, py = -math.sin(ang) * 9, math.cos(ang) * 9
    return (f'<path fill="none" stroke="{color}" stroke-width="3" d="M{x1} {y1} L{hx:.1f} {hy:.1f}"/>'
            f'<path fill="{color}" d="M{x2} {y2} L{hx+px:.1f} {hy+py:.1f} L{hx-px:.1f} {hy-py:.1f}Z"/>')


def dim(x1, y1, x2, y2, tex, off=(0, 0), px=27):
    """dimension line with end ticks and centered label offset"""
    body = f'<path fill="none" stroke="{NAVY}" stroke-width="2" d="M{x1} {y1} L{x2} {y2}"/>'
    if y1 == y2:
        body += f'<path fill="none" stroke="{NAVY}" stroke-width="2" d="M{x1} {y1-8} L{x1} {y1+8} M{x2} {y2-8} L{x2} {y2+8}"/>'
    else:
        body += f'<path fill="none" stroke="{NAVY}" stroke-width="2" d="M{x1-8} {y1} L{x1+8} {y1} M{x2-8} {y2} L{x2+8} {y2}"/>'
    body += lab(tex, (x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1], px)
    return body


def fig_kare_farki():
    # left: square x with corner y removed; right: rectangle (x+y) by (x-y)
    s, t = 200, 76  # x, y in px
    ox, oy = 60, 58
    b = ""
    b += f'<path fill="{LBLUE}" stroke="{NAVY}" stroke-width="2.5" d="M{ox} {oy} L{ox+s-t} {oy} L{ox+s-t} {oy+t} L{ox+s} {oy+t} L{ox+s} {oy+s} L{ox} {oy+s}Z"/>'
    b += rect(ox + s - t, oy, t, t, "none", NAVY, 2, "8 6")
    b += f'<path fill="none" stroke="{NAVY}" stroke-width="2" stroke-dasharray="6 6" d="M{ox} {oy+t} L{ox+s-t} {oy+t}"/>'
    b += dim(ox, oy + s + 26, ox + s, oy + s + 26, "x", (0, 22))
    b += dim(ox - 26, oy, ox - 26, oy + s, "x", (-20, 0))
    b += dim(ox + s - t, oy - 18, ox + s, oy - 18, "y", (0, -20), 30)
    b += lab(r"x^2-y^2", ox + (s - t) / 2 + 30, oy + t + (s - t) / 2, 30)
    b += arrow(ox + s + 40, oy + s / 2, ox + s + 120, oy + s / 2, ACC)
    # rectangle
    rx, ry = ox + s + 160, oy + t
    W, H = s + t, s - t
    b += rect(rx, ry, s, H, LBLUE)
    b += rect(rx + s, ry, t, H, LORA)
    b += dim(rx, ry + H + 26, rx + W, ry + H + 26, "x+y", (0, 24))
    b += dim(rx + W + 26, ry, rx + W + 26, ry + H, "x-y", (40, 0))
    return svg(rx + W + 160, oy + s + 70, b, "İki kare farkının alan modeli")


def fig_tam_kare():
    A, B = 250, 110; ox, oy = 70, 50
    b = rect(ox, oy, A, A, LBLUE) + rect(ox + A, oy, B, A, LORA) + rect(ox, oy + A, A, B, LORA) + rect(ox + A, oy + A, B, B, "#E9EEF4")
    b += lab("a^2", ox + A / 2, oy + A / 2, 32) + lab("ab", ox + A + B / 2, oy + A / 2, 32) + lab("ab", ox + A / 2, oy + A + B / 2, 32) + lab("b^2", ox + A + B / 2, oy + A + B / 2, 32)
    b += dim(ox, oy - 22, ox + A, oy - 22, "a", (0, -20)) + dim(ox + A, oy - 22, ox + A + B, oy - 22, "b", (0, -20))
    b += dim(ox - 24, oy, ox - 24, oy + A, "a", (-20, 0)) + dim(ox - 24, oy + A, ox - 24, oy + A + B, "b", (-20, 0))
    return svg(ox + A + B + 30, oy + A + B + 30, b, "Tam kare alan modeli")


def isaret(zero, left, right, fn="f(x)"):
    """İşaret tablosu: zero = sıfırın LaTeX'i, left/right = "+" ya da "-"."""
    W, H = 560, 130
    b = f'<path fill="none" stroke="{NAVY}" stroke-width="2.5" d="M20 65 L{W-20} 65 M130 10 L130 {H-10}"/>'
    b += lab("x", 75, 37, 28) + lab(fn, 75, 97, 28)
    b += lab(r"-\infty", 165, 37, 28) + lab(r"+\infty", W - 50, 37, 28) + lab(zero, (130 + W) / 2 + 15, 37, 28)
    b += f'<path fill="none" stroke="{NAVY}" stroke-width="2" stroke-dasharray="5 5" d="M{(130+W)/2+15} 60 L{(130+W)/2+15} {H-10}"/>'
    b += lab(left, (130 + (130 + W) / 2) / 2 + 20, 97, 32) + lab(right, ((130 + W) / 2 + W) / 2, 97, 32)
    return svg(W, H, b, "İşaret tablosu")
