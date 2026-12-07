"""Fonksiyon grafikleri (hesaplanan noktalar, doğrudan etiketli düz eğriler).

Kurallar: eğriler her zaman düz çizgi (4,5 px), sıra mavi -> koyu altın -> bordo; 3'ten fazlaysa grafik bölünür.
Kesikli çizgi yalnızca asimptot ve referans eğri içindir (gri). Önemli noktalar bordo.
"""
import math
from fractions import Fraction

from tema import DARK, GRAY, GRID, GARNET, CURVES, CURVE_W
from texsvg import lab, esc_attr

PI = math.pi


def plot(funcs, xmin, xmax, ymin, ymax, W=900, H=420, xt=(), yt=(), asym=(), pts=(), pad=(84, 34, 48, 50),
         label="Fonksiyon grafiği", grid=True, flabels=(), xn="x", yn="y", refs=()):
    """funcs: [(f, renk)] ya da [(f, renk, kalınlık)]; renk None ise CURVES sırası.
    xt/yt: [(değer, latex)]; asym: dikey asimptot x'leri; refs: [f] kesikli gri referans eğriler.
    pts: [(x, y, renk|None, latex, dx, dy)] (renk None -> bordo); flabels: [(latex, x, y, renk)]."""
    L, T, Rr, B = pad
    pw, ph = W - L - Rr, H - T - B
    X = lambda x: L + (x - xmin) / (xmax - xmin) * pw
    Y = lambda y: T + (ymax - y) / (ymax - ymin) * ph
    o = []
    if grid:
        for v, _ in xt:
            o.append(f'<line x1="{X(v):.1f}" y1="{T}" x2="{X(v):.1f}" y2="{T+ph}" stroke="{GRID}" stroke-width="1.5"/>')
        for v, _ in yt:
            o.append(f'<line x1="{L}" y1="{Y(v):.1f}" x2="{L+pw}" y2="{Y(v):.1f}" stroke="{GRID}" stroke-width="1.5"/>')
    for a in asym:
        o.append(f'<line x1="{X(a):.1f}" y1="{T}" x2="{X(a):.1f}" y2="{T+ph}" stroke="{GRAY}" stroke-width="2.5" stroke-dasharray="8 7"/>')
    y0 = Y(0) if ymin <= 0 <= ymax else T + ph
    x0 = X(0) if xmin <= 0 <= xmax else L
    o.append(f'<line x1="{L}" y1="{y0:.1f}" x2="{L+pw+14}" y2="{y0:.1f}" stroke="{DARK}" stroke-width="2.5"/>'
             f'<path d="M{L+pw+22} {y0:.1f} l-14 -7 v14 z" fill="{DARK}"/>')
    o.append(f'<line x1="{x0:.1f}" y1="{T+ph}" x2="{x0:.1f}" y2="{T-12}" stroke="{DARK}" stroke-width="2.5"/>'
             f'<path d="M{x0:.1f} {T-20} l-7 14 h14 z" fill="{DARK}"/>')
    o.append(lab(xn, L + pw + 10, y0 - 26, 26, DARK, "end") + lab(yn, x0 + 14, T - 14, 26, DARK, "start"))
    for v, t in xt:
        o.append(f'<line x1="{X(v):.1f}" y1="{y0-7:.1f}" x2="{X(v):.1f}" y2="{y0+7:.1f}" stroke="{DARK}" stroke-width="2"/>')
        if t:
            o.append(lab(t, X(v), y0 + 30, 22))
    for v, t in yt:
        o.append(f'<line x1="{x0-7:.1f}" y1="{Y(v):.1f}" x2="{x0+7:.1f}" y2="{Y(v):.1f}" stroke="{DARK}" stroke-width="2"/>')
        if t:
            o.append(lab(t, x0 - 12, Y(v), 22, DARK, "end"))

    def curve(f):
        segs, cur, n = [], [], 900
        for i in range(n + 1):
            x = xmin + (xmax - xmin) * i / n
            try:
                y = f(x)
            except (ZeroDivisionError, ValueError, OverflowError):
                y = None
            if isinstance(y, complex):  # ör. x ** 0.5, x < 0
                y = None
            if y is None or abs(y) > 1e3 or any(abs(x - a) < (xmax - xmin) / n * 0.6 for a in asym):
                if len(cur) > 1:
                    segs.append(cur)
                cur = []
                continue
            yc = max(min(y, ymax + (ymax - ymin) * 0.02), ymin - (ymax - ymin) * 0.02)
            cur.append((X(x), Y(yc)))
            if yc != y:
                if len(cur) > 1:
                    segs.append(cur)
                cur = []
        if len(cur) > 1:
            segs.append(cur)
        return " ".join("M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in s) for s in segs)

    for f in refs:
        o.append(f'<path d="{curve(f)}" fill="none" stroke="{GRAY}" stroke-width="3" stroke-dasharray="10 8"/>')
    for i, fn in enumerate(funcs):
        f, c = fn[0], fn[1] if len(fn) > 1 and fn[1] else CURVES[i % 3]
        w = fn[2] if len(fn) > 2 else CURVE_W
        o.append(f'<path d="{curve(f)}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>')
    for x, y, c, t, dx, dy in pts:
        c = c or GARNET
        o.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="8" fill="{c}"/>')
        if t:
            o.append(lab(t, X(x) + dx, Y(y) + dy, 22, c))
    for t, x, y, c in flabels:
        o.append(lab(t, X(x), Y(y), 26, c))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'aria-label="{esc_attr(label)}" style="width:{W}px;height:{H}px;flex-shrink:0">' + "".join(o) + "</svg>")


def pt(k, den=2):
    """k·π/den için LaTeX."""
    fr = Fraction(k, den)
    if fr == 0:
        return "0"
    s = "-" if fr < 0 else ""
    a, b = abs(fr.numerator), fr.denominator
    num = ("" if a == 1 else str(a)) + r"\pi"
    return s + (num if b == 1 else r"\frac{" + num + "}{" + str(b) + "}")
