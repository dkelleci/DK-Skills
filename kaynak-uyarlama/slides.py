"""Kaynak uyarlama sunuları için slayt yardımcıları.

Kullanım:
    from slides import *
    d = Deck("MAT.9.2.1 Doğrusal Fonksiyonlar", out="/tmp/deck/project")
    d.cover(...); d.hedef(...); d.divider(...); d.concept(...); d.question(...)
    d.write(sections={...}, fonts=(regular_src, bold_src))

Görsel tema ve çizim/formül araçları ortak/ klasöründen gelir (anlatim-sunusu ile aynı).
"""
import datetime
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "ortak"))

import tema
from texsvg import formula_svg
from numline import numline
from sigdir import satirla, sigdir, svg_w, SORU_W, GENIS_W  # noqa: F401

NAVY, CREAM, ACC, BLUE = tema.DARK, tema.BG, tema.GARNET, tema.BLUE  # eski adlar (geriye uyum)

# ---------------------------------------------------------------- küçük yardımcılar

def F(tex, px=32, color=NAVY, label=None):
    """LaTeX formülü -> gömülü SVG (displaystyle)."""
    s, _, _ = formula_svg(tex, px, color, display=True, label=label or "formül")
    return s


def G(*lines, px=32, maxw=SORU_W):
    """Verilenler bloğu: formül satırları virgüllerinden bölünüp maxw'ye sığacak biçimde dizilir
    (soru alanını aşıp altın ayıraca binmesin). Dar sütunda maxw o sütunun genişliği verilir."""
    return '<div class="stc">' + "".join(F(t, px) for t in satirla(lines, px, maxw)) + "</div>"


def NL(*a, **k):
    """Sayı doğrusu (numline.numline ile aynı parametreler)."""
    return numline(*a, **k)


def blank_line(lo, hi):
    """Öğrencinin çizeceği boş, numaralı sayı doğrusu."""
    return numline(lo, hi, 1000, ticks(lo, hi), [], aria="Boş sayı doğrusu", label_px=30)


def ticks(a, b, step=1):
    out, v = [], a
    while v <= b + 1e-9:
        out.append((v, str(v) if v >= 0 else "-" + str(-v)))
        v += step
    return out


def P(t, cls=""):
    return f'<p class="{cls}">{t}</p>' if cls else f"<p>{t}</p>"


def Q(t):
    """Tırnak içinde önerme metni."""
    return P("“" + t + "”")


def st(num, inner):
    """Öncül satırı: I. + içerik (formül ya da metin)."""
    return f'<div class="st"><p class="rn">{num}</p><div class="stc">{inner}</div></div>'


def card(inner, cls="card"):
    """cls: "card", "card ex" (örnek), "card note" (bilgi notu), "card dk" (koyu slayt).
    Görünüm: ince kenarlı beyaz kart + sol şerit (ayrı div); not kartında şerit yok."""
    if "note" in cls:
        return f'<div class="{cls}"><div class="cb">{inner}</div></div>'
    strip = "strip y" if "dk" in cls else "strip"
    return f'<div class="{cls}"><div class="{strip}"></div><div class="cb">{inner}</div></div>'


def example(inner):
    return card(f'<p class="exl">Örnek</p>{inner}', "card ex")


def dtable(head, rows, cols):
    """Düz metin tablo (div ızgarası). cols örn. "260px 1fr"."""
    g = f'style="grid-template-columns:{cols}"'
    h = "".join(f"<p>{x}</p>" for x in head)
    r = "".join(f'<div class="ftr" {g}>' + "".join(f"<p>{x}</p>" for x in row) + "</div>" for row in rows)
    return f'<div class="ftable"><div class="fth" {g}>{h}</div>{r}</div>'


def ptable(rows, cols="120px 1fr"):
    """Önerme tablosu: rows = [("p:", html), ...]."""
    g = f'style="grid-template-columns:{cols}"'
    r = "".join(f'<div class="ftr" {g}><p class="rn">{k}</p>{v}</div>' for k, v in rows)
    return f'<div class="ftable ptab">{r}</div>'


def vtable(rows, head_w="200px"):
    """Yatay değer tablosu: rows = [("x", ["1","2"]), ("f(x)", ["3","5"])]."""
    n = len(rows[0][1])
    g = f'style="grid-template-columns:{head_w} ' + " ".join(["1fr"] * n) + '"'
    out = ""
    for i, (h, vals) in enumerate(rows):
        cls = "fth" if i == 0 else "ftr"
        out += f'<div class="{cls}" {g}><p>{h}</p>' + "".join(f"<p>{v}</p>" for v in vals) + "</div>"
    return f'<div class="ftable vt">{out}</div>'


# LaTeX kısayolları
ve, veya = r"\ \text{ve}\ ", r"\ \text{veya}\ "
N, Z, Q_, R = r"\mathbb{N}", r"\mathbb{Z}", r"\mathbb{Q}", r"\mathbb{R}"


# ---------------------------------------------------------------- deste

class Deck:
    def __init__(self, title, out):
        self.title = title
        self.out = out
        self.slides = []
        self.qn = 0

    def add(self, sid, cls, inner, notes=""):
        note = f"<aside>{notes}</aside>" if notes else ""
        self.slides.append((sid, f'<section id="{sid}" class="{cls}">\n{inner}\n{note}\n</section>\n'))

    # --- slayt türleri
    def cover(self, kicker, title, sub, code, counts, notes=""):
        """kicker: '9. SINIF MATEMATİK · 1. TEMA: SAYILAR' (Türkçe büyük harf elle)."""
        self.add("cover", "dark cover", f'''<p class="kicker l">{kicker}</p>
<h1>{title}</h1>
<p class="csub">{sub}</p>
<div class="crow"><p class="tag">{code}</p><p class="tag ghost">{counts}</p></div>''', notes)

    def hedef(self, outcome_text, components, notes=""):
        """components: [("a", "… <b>belirler</b>."), ...] — 3 kart önerilir."""
        cards = "".join(card(f'<p class="cnum">{k}</p><p>{v}</p>') for k, v in components)
        self.add("hedef", "light", f'''<div class="head"><p class="kicker">DERSİN HEDEFİ</p>
<h2>{outcome_text}</h2></div>
<div class="grid3">{cards}</div>
<p class="small">Akış: her kavramda önce tanım ve özellik, sonra örnek, ardından uygulama soruları.</p>''', notes)

    def divider(self, sid, letter, title, sub, items):
        lis = "".join(f"<li>{i}</li>" for i in items)
        self.add(sid, "div divider",
                 f'<p class="dletter">BÖLÜM {letter}</p>\n<h1>{title}</h1>\n<p class="dsub">{sub}</p>\n<ul class="dlist">{lis}</ul>')

    def concept(self, sid, kicker, title, body, notes=""):
        """kicker: 'KAVRAM 3 · SAYI KÜMELERİ'."""
        self.add(sid, "light concept", f'<div class="head"><p class="kicker">{kicker}</p>\n<h2>{title}</h2></div>\n<div class="cbody">{body}</div>', notes)

    def question(self, sid, kavram, body, notes="", wide=False):
        """Soru slaytı: zorluk etiketi yok, çözüm alanı boş ve başlıksız (altın ayıraçla ayrılır).
        wide=False: soru solda, çözüm alanı sağda; wide=True: soru üstte, alan altta.
        Grafikli sorularda body içinde <div class="qfig"><div class="stc">metin</div>SVG</div>."""
        self.qn += 1
        head = f'<div class="qhead"><p class="kicker">SORU {self.qn}</p><p class="kav">{kavram}</p></div>'
        wk = '<div class="work"></div>'
        lay = "qwide" if wide else "qcols"
        qt = "qtext genis" if (not wide and "qfig" in body) else "qtext"  # yanında çizim olan soru metni daha geniş
        self.add(sid, "light question", f'{head}\n<div class="{lay}"><div class="{qt}">{body}</div>{wk}</div>', notes)

    def summary(self, items):
        """items: [(başlık, metin)] — 4 kart."""
        cards = "".join(card(f"<h3>{h}</h3><p>{t}</p>", "card dk") for h, t in items)
        self.add("ozet", "dark summary", f'''<div class="head"><p class="kicker l">ÖZET</p>
<h2 class="lt">Bu derste neler öğrendik?</h2></div>
<div class="grid4">{cards}</div>''')

    # --- yazma
    def write(self, sections, fonts):
        """sections: {"s0": ("Kapak ve dersin hedefi", "cover"), ...}
        fonts: (regular_src, bold_src) — ortak/fonts/*.woff dosyalarının upload_asset ile alınan /_blob/... adresleri."""
        os.makedirs(self.out + "/slides", exist_ok=True)
        for f in glob.glob(self.out + "/slides/*.html"):
            os.remove(f)
        for sid, html in self.slides:
            with open(f"{self.out}/slides/{sid}.html", "w", encoding="utf-8") as f:
                f.write(html)
        with open(self.out + "/deck.css", "w", encoding="utf-8") as f:
            f.write(tema.base_css(os.path.join(HERE, "deck.css")))
        order = [s for s, _ in self.slides]
        deck = {
            "v": 5,
            "createdOnFiles": {"v": 1, "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
            "lists": "css",
            "format": {"v": 1, "shared": ["project/deck.css"]},
            "title": self.title,
            "cover": "cover",
            "order": order,
            "sections": {k: {"description": d, "start": s} for k, (d, s) in sections.items()},
            "faces": tema.faces(*fonts),
            "designSystems": [],
        }
        with open(f"{self.out}/deck.json", "w", encoding="utf-8") as f:
            json.dump(deck, f, ensure_ascii=False, indent=1)
        print(f"{len(order)} slayt, {self.qn} soru -> {self.out}")
        try:
            import geo
            geo.rapor()
        except ImportError:
            pass
        return order
