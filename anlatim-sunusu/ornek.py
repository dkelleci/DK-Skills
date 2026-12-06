"""Kütüphaneyi deneyen küçük örnek deste.

python3 ornek.py /tmp/mas/project [regular_src bold_src]
python3 ../ortak/preview.py /tmp/mas/project /tmp/mas/shots
"""
import math, sys

from sunu import *

out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/mas/project"
fonts = tuple(sys.argv[2:4]) if len(sys.argv) > 3 else ("/_blob/REGULAR", "/_blob/BOLD")
d = Deste("Örnek · Trigonometrik Fonksiyonlar", out)
m = lambda t, px=32, c=DARK: M(t, px, c)
XT = [(k * PI / 2, pt(k)) for k in range(-4, 5) if k]

d.kapak("11. sınıf matematik · 3. tema: nicelikler ve değişimler (1)", "Trigonometrik Fonksiyonlar",
        "Ortak kütüphane denemesi", "MAT.11.3.1", r"g(x)=k\cdot f(mx\pm r)\pm s")

d.anlatim("parametreler", "Dönüşümler", "Parametrelerin grafiğe etkisi", '<div class="grid2">' +
          card("<h3>m: periyot</h3>" + m(r"T=\frac{2\pi}{|m|}\ \ (\sin,\cos)\qquad T=\frac{\pi}{|m|}\ \ (\tan,\cot)", 30)) +
          card("<h3>r: yatay öteleme</h3>" + m(r"mx+r=m\left(x+\frac{r}{m}\right)") + "<p>Grafik <b>r/m</b> birim kayar, <i>r</i> birim değil.</p>", "g") +
          card("<h3>k: genlik ve yansıma</h3>" + m(r"y=k\sin x") + "<p>Genlik |<i>k</i>| olur; <i>k</i> &lt; 0 ise grafik yansır.</p>") +
          card("<h3>s: dikey öteleme</h3>" + m(r"[\,s-|k|,\ s+|k|\,]") + "<p>Sinüs ve kosinüste görüntü kümesi.</p>", "g") + "</div>")

d.bolum("bolum", "Birinci bölüm", "Referans fonksiyonlar", "Grafikler ve nitel özellikler")

g2 = lambda x: 2 * math.sin(x - PI / 4)
gr = plot([(math.sin, None), (g2, None)], -2 * PI, 2 * PI, -2.6, 2.6, W=1660, H=430, xt=XT,
          yt=[(2, "2"), (1, "1"), (-1, "-1"), (-2, "-2")], pts=[(3 * PI / 4, 2, None, "", 0, 0)],
          label="y = sin x ve y = 2 sin(x − π/4) grafikleri",
          flabels=[(r"y=\sin x", -0.6 * PI, 1.3, BLUE), (r"y=2\sin\left(x-\frac{\pi}{4}\right)", 1.55 * PI, -2.25, GOLD2)])
d.anlatim("iki-egri", "Karşılaştırma", "İki fonksiyon aynı grafikte", f'<div class="figure">{gr}</div>' +
          TBL(["", "Genlik", "Periyot", "Öteleme", "Görüntü kümesi"],
              [[m(r"y=\sin x", 30, BLUE), m("1"), m(r"2\pi"), "—", m(r"[-1,\,1]")],
               [m(r"y=2\sin\left(x-\frac{\pi}{4}\right)", 30, GOLD2), m("2"), m(r"2\pi"), R(m(r"\frac{\pi}{4}"), "sağa"), m(r"[-2,\,2]")]],
              "1.6fr 0.7fr 0.8fr 0.9fr 1.1fr"),
          "Eğriler düz çizgi ve doğrudan etiketli. Bordo nokta: ikinci fonksiyonun en büyük değeri (x = 3π/4).")

tn = plot([(math.tan, None)], -2 * PI, 2 * PI, -4, 4, W=1660, H=430, xt=XT, yt=[(2, "2"), (-2, "-2")],
          asym=[-3 * PI / 2, -PI / 2, PI / 2, 3 * PI / 2], label="y = tan x grafiği ve asimptotları")
d.anlatim("tanjant", "Referans fonksiyon", m(r"f(x)=\tan x", 52), f'<div class="figure">{tn}</div>' +
          TBL(["Tanım kümesi", "Görüntü kümesi", "Periyot", "Teklik", "Artanlık"],
              [[m(r"x\neq\frac{\pi}{2}+k\pi", 30), m(r"\mathbb{R}"), m(r"\pi"), "Tek", "Her aralıkta artan"]],
              "1.4fr 1fr 0.8fr 0.8fr 1.3fr"), "Kesikli gri çizgiler yalnızca asimptotlar için kullanılır.")

d.anlatim("ornek", "Çözümlü örnek", "Parametrelerden özelliklere", '<div class="split"><div class="col">' +
          card(m(r"g(x)=3\sin\left(2x-\frac{\pi}{3}\right)+1", 36) + R("Genlik:", m(r"|k|=3")) + R("Periyot:", m(r"T=\frac{2\pi}{2}=\pi"))) +
          '</div><div class="col">' +
          card(m(r"2x-\frac{\pi}{3}=2\left(x-\frac{\pi}{6}\right)") + "<p>Grafik π/6 birim sağa kayar.</p>" +
               m(r"\text{Görüntü: }[1-3,\ 1+3]=[-2,\,4]"), "g") + "</div></div>" +
          hint("<p>Sık yapılan hata: öteleme miktarını π/3 sanmak. Önce <i>x</i>’in katsayısı paranteze alınır.</p>"), zemin="bg2")

d.soru("soru1", "Grafikten cebirsel ifadeye", "<p>Bir fonksiyon aşağıdaki biçimdedir:</p>" +
       m(r"y=a\sin(bx)+c\qquad(a>0,\ b>0)", 34) +
       "<p>En büyük değeri 3, en küçük değeri −1 ve periyodu 4’tür.</p><p>a) <i>a</i>, <i>b</i> ve <i>c</i> değerlerini bulunuz.</p>"
       "<p>b) Aynı fonksiyonu kosinüs fonksiyonuyla ifade ediniz.</p>")
d.soru("soru2", "En büyük değer", m(r"f(x)=2\sin\left(x-\frac{\pi}{4}\right),\quad x\in[0,2\pi]", 34) +
       "<p>fonksiyonu en büyük değerini hangi <i>x</i> değerinde alır?</p>" +
       secenekler([m(t) for t in [r"\frac{\pi}{4}", r"\frac{\pi}{2}", r"\frac{3\pi}{4}", r"\frac{5\pi}{4}", r"\frac{7\pi}{4}"]]))

d.ozet([("Periyot", m(r"T=\frac{2\pi}{|m|}\quad\text{ya da}\quad\frac{\pi}{|m|}", 30)),
        ("Görüntü kümesi", m(r"[\,s-|k|,\ s+|k|\,]", 30)),
        ("Öteleme", "<p><i>mx</i> + <i>r</i> içinde yatay öteleme <i>r</i>/<i>m</i> birimdir.</p>"),
        ("Yansıma", "<p><i>k</i> &lt; 0 ise grafik <i>x</i> eksenine göre yansır.</p>")])

d.write({"s1": ("Kapak ve anlatım", "cover"), "s2": ("Grafikler, örnek ve sorular", "bolum"), "s3": ("Özet", "ozet")}, fonts)
