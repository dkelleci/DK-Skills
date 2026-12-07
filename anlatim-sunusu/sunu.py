"""anlatim-sunusu için deste kurucu (ortak tema ve araçlarla).

Kullanım:
    import sys; sys.path.insert(0, "/home/claude/dk-skills/anlatim-sunusu")
    from sunu import *
    d = Deste("Başlık", "/home/claude/sunu/project")
    d.kapak(...); d.bolum(...); d.anlatim(...); d.soru(...); d.cozumler(...); d.ozet(...)
    d.write(bolumler, fonts=(regular_src, bold_src))
"""
import datetime, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "ortak"))

import tema
from tema import DARK, BLUE, GARNET, GOLD, GOLD2, upper_tr
from texsvg import F, lab
from grafik import plot, pt, PI
from numline import numline
from plane import plane, ints
from sigdir import satirla, sigdir, svg_w, SORU_W, GENIS_W  # noqa: F401

M = F  # formül kısayolu: M(tex, px=32, renk=DARK)


def P(t, cls=""):
    return f'<p class="{cls}">{t}</p>' if cls else f"<p>{t}</p>"


_HTML = re.compile(r"<[A-Za-z/!][^>]*>")


def _html_mi(x):
    """Dize bir HTML öğesiyle (<svg ...>, <p>, <div ...> vb.) mi başlıyor? "< 5" ya da "<5" düz metindir."""
    return _HTML.match(x) is not None


def R(*parts):
    """Satır: metin ve formülleri yan yana dizer."""
    return '<div class="mrow">' + "".join(x if _html_mi(x) else P(x) for x in parts) + "</div>"


def head(kicker, title):
    """Üst başlık (bordo, Türkçe büyük harf) + başlık + altın alt çizgi."""
    return f'<div class="head"><p class="kicker">{upper_tr(kicker)}</p><h2>{title}</h2></div>'


def card(inner, strip="b"):
    """Beyaz kart + sol şerit: b mavi, g bordo, y altın."""
    cls = {"b": "strip", "g": "strip g", "y": "strip y"}[strip]
    return f'<div class="card"><div class="{cls}"></div><div class="cb">{inner}</div></div>'


def hint(inner):
    return f'<div class="hint">{inner}</div>'


def TBL(heads, rows, cols):
    """Formül içerebilen tablo (div ızgarası). cols örn. "1fr 1fr 2fr"."""
    o = [f'<div class="mt" style="grid-template-columns:{cols}">']
    o += [f'<div class="th">{h if _html_mi(h) else P(h)}</div>' for h in heads]
    for r in rows:
        o += [f'<div class="td">{(c if _html_mi(c) else P(c)) if c else ""}</div>' for c in r]
    return "".join(o) + "</div>"


def secenekler(items):
    """Beş seçenek A–E (Ç yok)."""
    return '<div class="opts">' + "".join(R(P(f"<b>{h})</b>"), x) for h, x in zip("ABCDE", items)) + "</div>"


class Deste:
    def __init__(self, title, out):
        self.title, self.out, self.slides, self.qn = title, out, [], 0

    def add(self, sid, cls, body, notes=""):
        aside = f"<aside>{notes}</aside>\n" if notes else ""
        self.slides.append((sid, f'<section id="{sid}" class="{cls}">\n{body}\n{aside}</section>\n'))

    def kapak(self, ust, baslik, alt, kod, formul=None, notes=""):
        f = F(formul, 56, GOLD) if formul else ""
        self.add("cover", "dark cover", f'<p class="kicker l">{upper_tr(ust)}</p><h1>{baslik}</h1>'
                 f'<p class="lead sub">{alt}</p>{f}<p class="tag">{kod}</p>', notes)

    def bolum(self, sid, ust, baslik, alt=""):
        self.add(sid, "div", f'<p class="kicker l">{upper_tr(ust)}</p><h1>{baslik}</h1>' + (P(alt, "lead") if alt else ""))

    def anlatim(self, sid, ust, baslik, body, notes="", zemin=""):
        """zemin="bg2": çözümlü örnek slaytı."""
        self.add(sid, zemin, head(ust, baslik) + body, notes)

    def soru(self, sid, baslik, body, notes=""):
        """Solda soru, altın dikey ayıraç (sorunun en geniş satırının 44 px sağında; alan 520–780 px,
        body içinde <div class="qfig"> varsa en çok 1020 px), sağda başlıksız boş çözüm alanı; düzey etiketi yok."""
        self.qn += 1
        self.add(sid, "", head(f"SORU {self.qn}", baslik) +
                 f'<div class="qsplit"><div class="qleft{" genis" if "qfig" in body else ""}">{body}</div><div class="qright"></div></div>',
                 notes or "Çözüm, Çözümler bölümünde.")

    def cozum(self, sid, items, notes=""):
        """items: [(başlık, html)] — slayt başına iki soru."""
        cards = "".join(card(f"<h3>{h}</h3>{b}", "y") for h, b in items)
        self.add(sid, "", head("ÇÖZÜMLER", "Soruların çözümleri") + f'<div class="grid2">{cards}</div>', notes)

    def ozet(self, items, baslik="Aklımızda kalsın"):
        """items: [(başlık, html)] — 4 kart."""
        cards = "".join(card(f"<h3>{h}</h3>{b}", "bg"[i % 2]) for i, (h, b) in enumerate(items))
        self.add("ozet", "dark", head("ÖZET", baslik) + f'<div class="grid2">{cards}</div>')

    def write(self, bolumler, fonts):
        """bolumler: {"s1": ("Kapak ve hedef", "cover"), ...}; fonts: (regular_src, bold_src)."""
        os.makedirs(self.out + "/slides", exist_ok=True)
        for f in glob.glob(self.out + "/slides/*.html"):
            os.remove(f)
        for sid, h in self.slides:
            with open(f"{self.out}/slides/{sid}.html", "w", encoding="utf-8") as f:
                f.write(h)
        with open(self.out + "/deck.css", "w", encoding="utf-8") as f:
            f.write(tema.base_css(os.path.join(HERE, "deck.css")))
        order = [s for s, _ in self.slides]
        deck = {"v": 5,
                "createdOnFiles": {"v": 1, "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
                "lists": "css", "format": {"v": 1, "shared": ["project/deck.css"]},
                "title": self.title, "cover": "cover", "order": order,
                "sections": {k: {"description": d, "start": s} for k, (d, s) in bolumler.items()},
                "faces": tema.faces(*fonts), "designSystems": []}
        with open(f"{self.out}/deck.json", "w", encoding="utf-8") as f:
            json.dump(deck, f, ensure_ascii=False, indent=1)
        print(f"{len(order)} slayt, {self.qn} soru -> {self.out}")
        try:
            import geo
            geo.rapor()
        except ImportError:
            pass
        return order
