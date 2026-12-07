"""Soru alanına sığdırma yardımcıları (iki beceri de kullanır).

Soru alanı en çok 780 px (yanında çizim olan soruda 1020 px), sağında 44 px boşluk ve altın ayıraç var.
Formül ve şekil SVG olduğu için satıra kırılamaz; alanı aşarsa ayracın üstüne biner. Bu yardımcılar
içeriği baştan sığdırır; ortak/preview.py de taşanları "Ayıraca taşan sorular" diye raporlar.

    from sigdir import satirla, sigdir, SORU_W, GENIS_W
    satirla([r"|AB|=6,\\ |AC|=8,\\ |BC|=7"], px=32, maxw=SORU_W)  -> sığan TeX satırları
    sigdir(sekil_fn, u=40, maxw=SORU_W)                            -> sığana dek u küçültülmüş SVG'ler
"""
import re

from texsvg import formula_svg

SORU_W = 780 - 44     # soru alanında içeriğin en geniş hâli
GENIS_W = 1020 - 44   # yanında çizim olan soru (genis)


def svg_w(svg):
    """SVG'nin piksel genişliği (width özniteliği)."""
    return float(re.search(r'width="([\d.]+)', svg).group(1))


def tex_w(tex, px=32):
    return formula_svg(tex, px)[1]


def satirla(lines, px=32, maxw=SORU_W, sep=r",\ "):
    """Formül satırlarını sep ayracından bölüp maxw'ye sığacak biçimde yeniden dizer.
    Tek başına sığmayan parça varsa uyarır (parçayı küçültmek ya da yeniden yazmak gerekir)."""
    atoms = [a for t in lines for a in t.split(sep)]
    out, cur = [], None
    for a in atoms:
        cand = a if cur is None else cur + sep + a
        if cur is not None and tex_w(cand, px) > maxw:
            out.append(cur)
            cur = a
        else:
            cur = cand
    if cur is not None:
        out.append(cur)
    for t in out:
        if tex_w(t, px) > maxw:
            print(f"UYARI: formül {maxw:.0f} px'e sığmıyor: {t}")
    return out


def sigdir(fn, u, maxw=SORU_W, gap=32, **kw):
    """fn(u=..., **kw) bir SVG ya da SVG demeti döndüren çizim fonksiyonu. Toplam genişlik (aradaki
    gap boşluklarıyla) maxw'yi aşıyorsa u küçültülerek yeniden çizilir; her zaman demet döndürür.
    Aynı nesnenin şekilleri tek çağrıda çizildiği için ölçekleri eşit kalır."""
    uu = u
    for _ in range(8):
        r = fn(u=uu, **kw)
        figs = r if isinstance(r, tuple) else (r,)
        w = sum(svg_w(f) for f in figs) + gap * (len(figs) - 1)
        if w <= maxw:
            return figs
        uu *= maxw / w * 0.98
    raise ValueError(f"şekil {maxw} px'e sığmadı: {getattr(fn, '__name__', fn)}")
