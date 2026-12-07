from texsvg import render, paths, SCALE, esc_attr
from tema import DARK, BLUE, CARD

ACC = BLUE   # aralık rengi
NAVY = DARK


def numline(lo, hi, width=1000, ticks=(), segs=(), color=ACC, bg=CARD, label_px=27,
            ink=NAVY, height=None, aria="Sayı doğrusu", above=()):
    """ticks: [(value, tex)], segs: [dict(a, b, ac, bc)] a/b None => infinity.
    above: [(x1, x2, tex)] braces/labels above axis (simple bracket)."""
    pad = 34
    top = 70 if above else 20
    ay = top + 22
    x0, x1 = pad, width - pad
    sx = lambda v: x0 + 30 + (v - lo) / (hi - lo) * (x1 - x0 - 60)
    els = []
    # axis
    els.append(f'<path fill="none" stroke="{ink}" stroke-width="3" d="M{x0+4} {ay} L{x1-4} {ay}"/>')
    els.append(f'<path fill="{ink}" d="M{x0-6} {ay} L{x0+18} {ay-10} L{x0+18} {ay+10}Z M{x1+6} {ay} L{x1-18} {ay-10} L{x1-18} {ay+10}Z"/>')
    tk = " ".join(f"M{sx(v):.1f} {ay-9} L{sx(v):.1f} {ay+9}" for v, _ in ticks)
    if tk:
        els.append(f'<path fill="none" stroke="{ink}" stroke-width="2.5" d="{tk}"/>')
    # segments
    dots = []
    for s in segs:
        a, b = s.get("a"), s.get("b")
        xa = x0 + 2 if a is None else sx(a)
        xb = x1 - 2 if b is None else sx(b)
        els.append(f'<path fill="none" stroke="{color}" stroke-width="9" d="M{xa:.1f} {ay} L{xb:.1f} {ay}"/>')
        if a is None:
            els.append(f'<path fill="{color}" d="M{x0-8} {ay} L{x0+20} {ay-13} L{x0+20} {ay+13}Z"/>')
        else:
            dots.append((xa, s.get("ac", True)))
        if b is None:
            els.append(f'<path fill="{color}" d="M{x1+8} {ay} L{x1-20} {ay-13} L{x1-20} {ay+13}Z"/>')
        else:
            dots.append((xb, s.get("bc", True)))
    for x, closed in dots:
        if closed:
            els.append(f'<circle cx="{x:.1f}" cy="{ay}" r="11" fill="{color}"/>')
        else:
            els.append(f'<circle cx="{x:.1f}" cy="{ay}" r="10" fill="{bg}" stroke="{color}" stroke-width="4"/>')
    sc = label_px * SCALE / 10
    for v, tex in ticks:
        if not tex:
            continue
        r = render(tex)
        w = r["w"] * sc
        e, _, _ = paths(tex, sc, sx(v) - w / 2, ay + 20, ink)
        els += e
    for (va, vb, tex) in above:
        xa, xb = sx(va), sx(vb)
        els.append(f'<path fill="none" stroke="{ink}" stroke-width="2.5" d="M{xa:.1f} {ay-16} L{xa:.1f} {ay-30} L{xb:.1f} {ay-30} L{xb:.1f} {ay-16}"/>')
        r = render(tex)
        w, h = r["w"] * sc, r["h"] * sc
        e, _, _ = paths(tex, sc, (xa + xb) / 2 - w / 2, ay - 36 - h, ink)
        els += e
    H = height or (ay + 20 + 52)
    W = width
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
            f'aria-label="{esc_attr(aria)}" style="width:{W}px;height:{H}px;flex-shrink:0">' + "".join(els) + "</svg>")
