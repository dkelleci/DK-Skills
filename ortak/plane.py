"""Koordinat düzlemi SVG'leri (etiketler LaTeX yolları)."""
from figs import lab, svg, NAVY, ACC, BLUE
from tema import GRID as GRIDC, CARD as BG, GRAY


def plane(xmin, xmax, ymin, ymax, u=48, xt=(), yt=(), grid=False, items=(), lpx=26, aria="Koordinat düzlemi",
          origin=True, pad=40, axes=True, uy=None):
    uy = uy or u
    W = round((xmax - xmin) * u + 2 * pad + 80)
    H = round((ymax - ymin) * uy + 2 * pad + 20)
    X = lambda x: pad + (x - xmin) * u
    Y = lambda y: pad + 20 + (ymax - y) * uy
    b = ""
    if grid:
        d = ""
        for i in range(int(xmin), int(xmax) + 1):
            d += f"M{X(i):.1f} {Y(ymax):.1f} L{X(i):.1f} {Y(ymin):.1f} "
        for j in range(int(ymin), int(ymax) + 1):
            d += f"M{X(xmin):.1f} {Y(j):.1f} L{X(xmax):.1f} {Y(j):.1f} "
        b += f'<path fill="none" stroke="{GRIDC}" stroke-width="1.5" d="{d}"/>'
    if axes:
        if ymin <= 0 <= ymax:
            b += f'<path fill="none" stroke="{NAVY}" stroke-width="2.5" d="M{X(xmin)-20:.1f} {Y(0):.1f} L{X(xmax)+8:.1f} {Y(0):.1f}"/>'
            b += f'<path fill="{NAVY}" d="M{X(xmax)+24:.1f} {Y(0):.1f} L{X(xmax)+6:.1f} {Y(0)-8:.1f} L{X(xmax)+6:.1f} {Y(0)+8:.1f}Z"/>'
            b += lab("x", X(xmax) + 18, Y(0) + 22, lpx)
        if xmin <= 0 <= xmax:
            b += f'<path fill="none" stroke="{NAVY}" stroke-width="2.5" d="M{X(0):.1f} {Y(ymin)+20:.1f} L{X(0):.1f} {Y(ymax)-8:.1f}"/>'
            b += f'<path fill="{NAVY}" d="M{X(0):.1f} {Y(ymax)-24:.1f} L{X(0)-8:.1f} {Y(ymax)-6:.1f} L{X(0)+8:.1f} {Y(ymax)-6:.1f}Z"/>'
            b += lab("y", X(0) - 20, Y(ymax) - 14, lpx)
        if origin and xmin <= 0 <= xmax and ymin <= 0 <= ymax:
            b += lab("O", X(0) - 16, Y(0) + 18, lpx)
        tk = ""
        for v, t in xt:
            tk += f"M{X(v):.1f} {Y(0)-6:.1f} L{X(v):.1f} {Y(0)+6:.1f} "
            if t and not (t == '-1' and u < 60):
                b += lab(t, X(v), Y(0) + 24, lpx)
        for v, t in yt:
            tk += f"M{X(0)-6:.1f} {Y(v):.1f} L{X(0)+6:.1f} {Y(v):.1f} "
            if t and not (t == '-1' and u < 60):
                b += lab(t, X(0) - 10 - 7 * len(t), Y(v), lpx)
        if tk:
            b += f'<path fill="none" stroke="{NAVY}" stroke-width="2" d="{tk}"/>'
    dots = []
    for it in items:
        k = it[0]
        if k == "dash":
            _, x1, y1, x2, y2 = it
            b += f'<path fill="none" stroke="{GRAY}" stroke-width="2" stroke-dasharray="6 5" d="M{X(x1):.1f} {Y(y1):.1f} L{X(x2):.1f} {Y(y2):.1f}"/>'
        elif k == "seg":
            _, x1, y1, x2, y2, col, e1, e2 = it
            b += f'<path fill="none" stroke="{col}" stroke-width="4" stroke-linecap="round" d="M{X(x1):.1f} {Y(y1):.1f} L{X(x2):.1f} {Y(y2):.1f}"/>'
            if e1 is not None:
                dots.append((x1, y1, e1, col))
            if e2 is not None:
                dots.append((x2, y2, e2, col))
        elif k == "pt":
            _, x, y, c, col = it
            dots.append((x, y, c, col))
        elif k == "lab":
            _, x, y, t, dx, dy = it[:6]
            px = it[6] if len(it) > 6 else lpx
            col = it[7] if len(it) > 7 else NAVY
            b += lab(t, X(x) + dx, Y(y) + dy, px, col)
    for x, y, c, col in dots:
        if c:
            b += f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="7" fill="{col}"/>'
        else:
            b += f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="7" fill="{BG}" stroke="{col}" stroke-width="3"/>'
    return svg(W, H, b, aria)


def ints(a, b, skip0=True):
    return [(v, (str(v) if v >= 0 else "-" + str(-v))) for v in range(a, b + 1) if not (skip0 and v == 0)]


def line_clip(m, n, xmin, xmax, ymin, ymax):
    """y = m x + n doğrusunun pencere içindeki parçası; doğru pencereyi kesmiyorsa None."""
    pts = []
    for x in (xmin, xmax):
        y = m * x + n
        if ymin <= y <= ymax:
            pts.append((x, y))
    if m != 0:
        for y in (ymin, ymax):
            x = (y - n) / m
            if xmin < x < xmax:
                pts.append((x, y))
    pts = sorted(set(pts))
    if not pts:
        return None  # doğru pencereyi kesmiyor
    return pts[0], pts[-1]


def clip_seg(x1, y1, x2, y2, ymin, ymax):
    """Doğru parçasını yatay bantla [ymin, ymax] kırpar; dışarıda kalıyorsa None."""
    if y1 == y2:
        return (x1, y1, x2, y2) if ymin <= y1 <= ymax else None
    t = []
    for yb in (ymin, ymax):
        s = (yb - y1) / (y2 - y1)
        if 0 < s < 1:
            t.append(s)
    pts = [0.0] + sorted(t) + [1.0]
    best = None
    for a, b in zip(pts, pts[1:]):
        m = (a + b) / 2
        ym = y1 + m * (y2 - y1)
        if ymin - 1e-9 <= ym <= ymax + 1e-9:
            best = (x1 + a * (x2 - x1), y1 + a * (y2 - y1), x1 + b * (x2 - x1), y1 + b * (y2 - y1))
    return best


def abs_graph(m, n, c=0, sign=1, xmin=-5, xmax=5, ymin=-5, ymax=5, color=None, x_from=None, x_to=None,
              ends=(None, None), vertex_dot=False):
    """y = sign*|m*x + n| + c grafiğinin plane() öğeleri (iki kol, pencereye kırpılmış).
    x_from/x_to: tanım aralığı (verilmezse pencere); ends: tanım uçlarındaki nokta türü (True dolu, False boş)."""
    color = color or BLUE
    f = lambda x: sign * abs(m * x + n) + c
    a = xmin if x_from is None else x_from
    b = xmax if x_to is None else x_to
    x0 = -n / m if m != 0 else None  # m = 0: sabit fonksiyon, kırılma noktası yok
    xs = [a] + ([x0] if x0 is not None and a < x0 < b else []) + [b]
    items = []
    for p, q in zip(xs, xs[1:]):
        s = clip_seg(p, f(p), q, f(q), ymin, ymax)
        if s:
            items.append(("seg", s[0], s[1], s[2], s[3], color, None, None))
    if x_from is not None and ends[0] is not None and ymin <= f(a) <= ymax:
        items.append(("pt", a, f(a), ends[0], color))
    if x_to is not None and ends[1] is not None and ymin <= f(b) <= ymax:
        items.append(("pt", b, f(b), ends[1], color))
    if vertex_dot and x0 is not None and a <= x0 <= b:
        items.append(("pt", x0, f(x0), True, color))
    return items
