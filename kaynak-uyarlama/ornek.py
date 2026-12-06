"""Kütüphaneyi deneyen küçük örnek deste.

python3 ornek.py /tmp/ornek/project [regular_src bold_src]
python3 ../ortak/preview.py /tmp/ornek/project /tmp/ornek/shots
"""
import sys

from slides import *
from figs import fig_kare_farki, isaret, BLUE
from plane import plane, ints

out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/ornek/project"
fonts = tuple(sys.argv[2:4]) if len(sys.argv) > 3 else ("/_blob/REGULAR", "/_blob/BOLD")
d = Deck("Örnek Deste", out)

d.cover("9. SINIF MATEMATİK · ÖRNEK", "Kaynak Uyarlama Örneği", "Kütüphane denemesi", "MAT.9.X.X", "2 kavram · 2 soru")
d.hedef("Örnek öğrenme çıktısı metni", [("a", "<b>Belirler</b>."), ("b", "<b>İlişkilendirir</b>."), ("c", "<b>Kullanır</b>.")])
d.divider("bolum-a", "A", "Örnek bölüm", "Alt başlık", ["Kavram 1", "Kavram 2"])
d.concept("k1", "KAVRAM 1 · İKİ KARE FARKI", "İki kare farkı", f'''
<div class="row2">{card(F(r"x^2-y^2=(x-y)(x+y)", 40))}{card(fig_kare_farki())}</div>
{example(F(r"53^2-47^2=6\cdot100=600"))}''')
d.question("s01", "Kavram 1 · İki kare farkı", f'''
{F(r"\frac{(2{,}75)^2-(2{,}25)^2}{(3{,}25)^2-(2{,}75)^2}", 36)}
<p><b>işleminin sonucu kaçtır?</b></p>''', "Kaynak: örnek.")
g = plane(-4, 4, -4, 4, u=48, xt=ints(-3, 3), yt=ints(-3, 3), items=[("seg", -4, -2, 2, 4, BLUE, None, None)])
d.concept("k2", "KAVRAM 2 · İŞARET", "İşaret tablosu", f'<div class="grid2">{card(isaret("2", "-", "+"))}{card(g)}</div>')
d.question("s02", "Kavram 2 · İşaret", f'''
<div class="qfig"><div class="stc"><p><b>[−3, 2) aralığını sayı doğrusunda gösteriniz.</b></p></div></div>
{blank_line(-4, 4)}''', wide=True)
d.summary([("Bir", "metin"), ("İki", "metin"), ("Üç", "metin"), ("Dört", "metin")])
d.write({"s0": ("Kapak", "cover"), "s1": ("Örnek bölüm", "bolum-a"), "s2": ("Özet", "ozet")}, fonts)
