"""LaTeX -> düzleştirilmiş SVG yolu (glifler tek dolgu yolu, çizgiler tek çizgi yolu).

Motor: xelatex + fontspec + unicode-math, metin DejaVu Sans, matematik DejaVu Math TeX Gyre.
Formüller \\mbox içinde dizilir (satır kırılmaz). Ölçek: px * SCALE / 10.
"""
import hashlib, json, os, re, subprocess

from tema import DARK

SCALE = 1.2
CACHE = os.environ.get("DK_TEX_CACHE", os.path.expanduser("~/.cache/dk-ortak-tex"))
os.makedirs(CACHE, exist_ok=True)

PREAMBLE = r"""\documentclass{article}
\usepackage{fontspec}\usepackage{amsmath}\usepackage{unicode-math}
\setmainfont{DejaVu Sans}\setmathfont{DejaVu Math TeX Gyre}
\usepackage[active,tightpage]{preview}\setlength\PreviewBorder{0.6pt}
\begin{document}
"""

TOK = re.compile(r"[MLCQZmlcqz]|-?\d*\.?\d+(?:e-?\d+)?")


def _tx(d, a, b, c, dd, e, f):
    toks = TOK.findall(d)
    out, i = [], 0
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            out.append(t)
            i += 1
            continue
        x = float(toks[i]); y = float(toks[i + 1]); i += 2
        out.append((a * x + c * y + e, b * x + dd * y + f))
    return out


def _parse_matrix(s):
    if not s:
        return (1, 0, 0, 1, 0, 0)
    m = re.search(r"matrix\(([^)]*)\)", s)
    return tuple(float(x) for x in re.split(r"[ ,]+", m.group(1).strip()))


def render(tex, display=True):
    """dict döndürür: fills (pt koordinatlı belirteç listeleri), strokes [(belirteçler, kalınlık)], w, h.
    display=False metin içi (\\textstyle) dizgi; "TEXT:..." ön eki düz metin."""
    key = hashlib.md5(("xe-dv|" + tex + str(display)).encode()).hexdigest()
    cp = os.path.join(CACHE, key + ".json")
    if os.path.exists(cp):
        with open(cp, encoding="utf-8") as f:
            return json.load(f)
    wd = os.path.join(CACHE, key)
    os.makedirs(wd, exist_ok=True)
    if tex.startswith("TEXT:"):
        body = r"\begin{preview}\mbox{" + tex[5:] + r"}\end{preview}"
    else:
        body = r"\begin{preview}\mbox{$" + (r"\displaystyle " if display else "") + tex + r"$}\end{preview}"
    with open(os.path.join(wd, "f.tex"), "w", encoding="utf-8") as f:
        f.write(PREAMBLE + body + "\n\\end{document}\n")
    r = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", "f.tex"],
                       cwd=wd, capture_output=True, text=True)
    if not os.path.exists(os.path.join(wd, "f.pdf")):
        raise RuntimeError("LaTeX hatası: " + tex + "\n" + r.stdout[-1500:])
    subprocess.run(["pdftocairo", "-svg", "f.pdf", "f.svg"], cwd=wd, check=True)
    with open(os.path.join(wd, "f.svg"), encoding="utf-8") as f:
        svg = f.read()
    W, H = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
    glyphs = {g: d for g, d in re.findall(r'<g id="([^"]+)">\s*<path[^>]*?d="([^"]*)"', svg)}
    fills, strokes = [], []
    for m in re.finditer(r'<use xlink:href="#([^"]+)" x="([-\d.]+)" y="([-\d.]+)"', svg):
        d = glyphs.get(m.group(1))
        if d:
            fills.append(_tx(d, 1, 0, 0, 1, float(m.group(2)), float(m.group(3))))
    body_svg = svg.split("</defs>", 1)[1] if "</defs>" in svg else svg
    for m in re.finditer(r"<path ([^>]*)/>", body_svg):
        attrs = m.group(1)
        dm = re.search(r'\bd="([^"]*)"', attrs)
        if not dm:
            continue
        mt = _parse_matrix((re.search(r'transform="([^"]*)"', attrs) or [None, None])[1])
        toks = _tx(dm.group(1), *mt)
        if 'fill="none"' in attrs:
            sw = float(re.search(r'stroke-width="([\d.]+)"', attrs).group(1))
            strokes.append([toks, sw * abs(mt[0] * mt[3] - mt[1] * mt[2]) ** 0.5])
        else:
            fills.append(toks)
    res = {"fills": fills, "strokes": strokes, "w": W, "h": H}
    with open(cp, "w", encoding="utf-8") as f:
        json.dump(res, f)
    return res


def esc_attr(s):
    """SVG/HTML öznitelik değeri için kaçış (aria-label vb.)."""
    return str(s).replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def _fmt(toks, s, dx, dy):
    return " ".join(t if isinstance(t, str) else f"{t[0]*s+dx:.1f} {t[1]*s+dy:.1f}" for t in toks).replace(" Z", "Z")


def paths(tex, scale, dx=0, dy=0, color=DARK, display=True):
    """Sol üst köşesi (dx, dy) olan SVG öğeleri; (öğeler, w, h) döndürür."""
    r = render(tex, display)
    els = []
    if r["fills"]:
        els.append(f'<path fill="{color}" d="{" ".join(_fmt(t, scale, dx, dy) for t in r["fills"])}"/>')
    byw = {}
    for toks, w in r["strokes"]:
        byw.setdefault(round(w * scale, 2), []).append(_fmt(toks, scale, dx, dy))
    for w, ds in byw.items():
        els.append(f'<path fill="none" stroke="{color}" stroke-width="{w}" d="{" ".join(ds)}"/>')
    return els, r["w"] * scale, r["h"] * scale


def lab(tex, cx, cy, px=27, color=DARK, anchor="middle"):
    """Çizim içi etiket; (cx, cy) merkez (anchor="start"/"end" ile sol/sağ hizalı)."""
    sc = px * SCALE / 10
    r = render(tex)
    w, h = r["w"] * sc, r["h"] * sc
    x = cx - w / 2 if anchor == "middle" else (cx if anchor == "start" else cx - w)
    return "".join(paths(tex, sc, x, cy - h / 2, color)[0])


def formula_svg(tex, px=32, color=DARK, display=True, label=None):
    """Tek başına SVG; (svg, W, H) döndürür."""
    sc = px * SCALE / 10
    els, w, h = paths(tex, sc, 0, 0, color, display)
    W, H = round(w, 1), round(h, 1)
    lb = esc_attr(label or tex)
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'aria-label="{lb}" style="width:{W}px;height:{H}px;flex-shrink:0">' + "".join(els) + "</svg>")
    return s, W, H


def F(tex, px=32, color=DARK, label=None):
    """Kısayol: formül SVG'si."""
    return formula_svg(tex, px, color, True, label)[0]
