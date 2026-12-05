"""LaTeX -> flattened SVG path data (fills merged, strokes merged)."""
import hashlib, json, os, re, subprocess

CACHE = os.environ.get("KU_CACHE", os.path.expanduser("~/.cache/kaynak-uyarlama"))
os.makedirs(CACHE, exist_ok=True)

PREAMBLE = r"""\documentclass[10pt]{article}
\usepackage[T1]{fontenc}\usepackage[utf8]{inputenc}\usepackage{lmodern}
\usepackage{amsmath,amssymb}
\usepackage[active,tightpage]{preview}\setlength\PreviewBorder{0pt}
\begin{document}
"""

TOK = re.compile(r"[MLCQZmlcqz]|-?\d*\.?\d+(?:e-?\d+)?")


def _tx(d, a, b, c, dd, e, f):
    toks = TOK.findall(d)
    out, i, cmd = [], 0, None
    while i < len(toks):
        t = toks[i]
        if t.isalpha():
            cmd = t
            out.append(t)
            i += 1
            if t in "Zz":
                continue
            continue
        x = float(toks[i]); y = float(toks[i + 1]); i += 2
        X = a * x + c * y + e
        Y = b * x + dd * y + f
        out.append((X, Y))
    return out


def _parse_matrix(s):
    if not s:
        return (1, 0, 0, 1, 0, 0)
    m = re.search(r"matrix\(([^)]*)\)", s)
    v = [float(x) for x in re.split(r"[ ,]+", m.group(1).strip())]
    return tuple(v)


def render(tex, display=False):
    """Return dict: fills (list of token lists, pt coords), strokes [(tokens, width)], w, h, depth."""
    key = hashlib.md5((tex + str(display)).encode()).hexdigest()
    cp = os.path.join(CACHE, key + ".json")
    if os.path.exists(cp):
        return json.load(open(cp))
    wd = os.path.join(CACHE, key)
    os.makedirs(wd, exist_ok=True)
    body = (r"\begin{preview}$\displaystyle " + tex + r"$\end{preview}") if display else (r"\begin{preview}$" + tex + r"$\end{preview}")
    if tex.startswith("TEXT:"):
        body = r"\begin{preview}" + tex[5:] + r"\end{preview}"
    open(os.path.join(wd, "f.tex"), "w").write(PREAMBLE + body + "\n\\end{document}\n")
    r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "f.tex"], cwd=wd, capture_output=True, text=True)
    if not os.path.exists(os.path.join(wd, "f.pdf")):
        raise RuntimeError("LaTeX failed: " + tex + "\n" + r.stdout[-1500:])
    subprocess.run(["pdftocairo", "-svg", "f.pdf", "f.svg"], cwd=wd, check=True)
    svg = open(os.path.join(wd, "f.svg")).read()
    W = float(re.search(r'width="([\d.]+)"', svg).group(1))
    H = float(re.search(r'height="([\d.]+)"', svg).group(1))
    glyphs = {}
    for m in re.finditer(r'<g id="(glyph-[\d-]+)">\s*<path[^>]*d="([^"]*)"', svg):
        glyphs[m.group(1)] = m.group(2)
    fills, strokes = [], []
    for m in re.finditer(r'<use xlink:href="#(glyph-[\d-]+)" x="([-\d.]+)" y="([-\d.]+)"', svg):
        d = glyphs.get(m.group(1))
        if d:
            fills.append(_tx(d, 1, 0, 0, 1, float(m.group(2)), float(m.group(3))))
    body_svg = svg.split("</defs>", 1)[1]
    for m in re.finditer(r"<path ([^>]*)/>", body_svg):
        attrs = m.group(1)
        d = re.search(r'\bd="([^"]*)"', attrs).group(1)
        mt = _parse_matrix((re.search(r'transform="([^"]*)"', attrs) or [None, None])[1])
        toks = _tx(d, *mt)
        if 'fill="none"' in attrs:
            sw = float(re.search(r'stroke-width="([\d.]+)"', attrs).group(1))
            sc = (abs(mt[0] * mt[3] - mt[1] * mt[2])) ** 0.5
            strokes.append([toks, sw * sc])
        else:
            fills.append(toks)
    # depth from log: preview prints nothing; approximate baseline via tex height later
    res = {"fills": fills, "strokes": strokes, "w": W, "h": H}
    json.dump(res, open(cp, "w"))
    return res


def _fmt(toks, s, dx, dy):
    parts = []
    for t in toks:
        if isinstance(t, str):
            parts.append(t)
        else:
            parts.append(f"{t[0]*s+dx:.1f} {t[1]*s+dy:.1f}")
    return " ".join(parts).replace(" Z", "Z")


def paths(tex, scale, dx=0, dy=0, color="#1F2A37", display=False):
    """SVG elements for tex placed with top-left at (dx,dy) in px; returns (elements, w, h)."""
    r = render(tex, display)
    els = []
    if r["fills"]:
        d = " ".join(_fmt(t, scale, dx, dy) for t in r["fills"])
        els.append(f'<path fill="{color}" d="{d}"/>')
    if r["strokes"]:
        byw = {}
        for toks, w in r["strokes"]:
            byw.setdefault(round(w * scale, 1), []).append(_fmt(toks, scale, dx, dy))
        for w, ds in byw.items():
            els.append(f'<path fill="none" stroke="{color}" stroke-width="{w}" d="{" ".join(ds)}"/>')
    return els, r["w"] * scale, r["h"] * scale


def formula_svg(tex, px=32, color="#1F2A37", display=False, label=None):
    scale = px * 1.42 / 10
    pad = 2
    els, w, h = paths(tex, scale, pad, pad, color, display)
    W, H = round(w + 2 * pad), round(h + 2 * pad)
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
         f'aria-label="{label or "formül"}">' + "".join(els) + "</svg>")
    return s, W, H
