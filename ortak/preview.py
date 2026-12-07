"""Önizleme ve taşma kontrolü (ortak; iki beceri de kullanır).

python3 preview.py <project_klasörü> <çıktı_klasörü> [slayt_id ...]

- Her slaydın PNG önizlemesini (960×540) üretir.
- 8'li temas sayfaları (sheetNN.png) oluşturur.
- Görünen öğelerin alt sınırı 1000 px'i ya da sağ sınırı 1800 px'i aşan slaytları OVER ile işaretler.
- 52 KB'ı aşan SVG'leri bildirir.
- Soru alanından altın ayraca taşan içeriği (formül, şekil, metin) bildirir.
- Her şekli (formül dışındaki SVG) gerçek boyutunun iki katında sekiller/<slayt>-<n>.png olarak kaydeder:
  etiket-çizgi çakışmaları temas sayfalarında görünmeyecek kadar küçük olabilir, bunlara tek tek bakılır.
"""
import glob
import json
import os
import re
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

proj, outdir = sys.argv[1], sys.argv[2]
only = sys.argv[3:]
os.makedirs(outdir, exist_ok=True)
def _oku(yol):
    with open(yol, encoding="utf-8") as f:
        return f.read()


deck = json.loads(_oku(os.path.join(proj, "deck.json")))
css = _oku(os.path.join(proj, "deck.css"))
ids = [i for i in deck["order"] if not only or i in only]
body = "".join(_oku(f"{proj}/slides/{i}.html").replace("<aside>", '<aside style="display:none">') for i in ids)
HERE = os.path.dirname(os.path.abspath(__file__))
FACES = (f"@font-face{{font-family:'DejaVu Sans';src:url('file://{HERE}/fonts/DejaVuSans.woff')}}"
         f"@font-face{{font-family:'DejaVu Sans Bold';src:url('file://{HERE}/fonts/DejaVuSans-Bold.woff')}}")
html = f"""<html><head><meta charset="utf-8"><style>{FACES}*{{margin:0;padding:0}} body{{background:#888}}
section{{width:1920px;height:1080px;position:relative;overflow:hidden;margin-bottom:20px}}
{css}</style></head><body>{body}</body></html>"""
hp = os.path.join(outdir, "_preview.html")
with open(hp, "w", encoding="utf-8") as f:
    f.write(html)

with sync_playwright() as p:
    exe = os.environ.get("CHROMIUM") or next(iter(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome")), None)
    b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
    pg = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=0.5)
    pg.goto("file://" + os.path.abspath(hp))
    pg.wait_for_timeout(500)
    rep = pg.evaluate("""() => [...document.querySelectorAll('section')].map(s => {
      const r = s.getBoundingClientRect(); let mb = 0, mr = 0;
      s.querySelectorAll('*').forEach(e => { if (e.closest('aside')) return; const q = e.getBoundingClientRect();
        if (q.width && q.height) { mb = Math.max(mb, q.bottom - r.top); mr = Math.max(mr, q.right - r.left); }});
      return [s.id, Math.round(mb), Math.round(mr)]; })""")
    over = [(sid, mb, mr) for sid, mb, mr in rep if mb > 1000 or mr > 1800]
    # soru alanından altın ayraca taşan içerik (sağdaki dikey ayraç ya da geniş sorularda alttaki yatay ayraç)
    ayrac = pg.evaluate("""() => { const out = [];
      document.querySelectorAll('section').forEach(s => {
        const q = s.querySelector('.qcols .qtext, .qwide .qtext, .qsplit .qleft'); if (!q) return;
        const r = q.getBoundingClientRect(), cs = getComputedStyle(q);
        const alt = !!q.closest('.qwide');
        const lim = alt ? r.bottom - parseFloat(cs.paddingBottom) : r.right - parseFloat(cs.paddingRight);
        let worst = 0;
        q.querySelectorAll('p, svg, .stc, .figrow, .qfig, .ftable, .mt').forEach(e => {
          const b = e.getBoundingClientRect(); worst = Math.max(worst, (alt ? b.bottom : b.right) - lim); });
        if (worst > 0.5) out.push([s.id, Math.round(worst)]);
      }); return out; }""")
    for sid in ids:
        pg.locator(f"section#{sid}").screenshot(path=os.path.join(outdir, f"{sid}.png"))
    # şekiller: 2× büyütülmüş tek tek görüntüler
    sd = os.path.join(outdir, "sekiller")
    os.makedirs(sd, exist_ok=True)
    for f in glob.glob(os.path.join(sd, "*.png")):
        os.remove(f)
    pg2 = b.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=2)
    pg2.goto("file://" + os.path.abspath(hp))
    pg2.wait_for_timeout(500)
    nfig = 0
    for sid in ids:
        figs = pg2.locator(f"section#{sid} svg:not([aria-label^='formül'])")
        for j in range(figs.count()):
            el = figs.nth(j)
            bb = el.bounding_box()
            if not bb or bb["width"] < 120 or bb["height"] < 80:
                continue
            el.screenshot(path=os.path.join(sd, f"{sid}-{j + 1}.png"))
            nfig += 1
    b.close()

for k in range(0, len(ids), 8):
    ims = [Image.open(os.path.join(outdir, f"{i}.png")) for i in ids[k:k + 8]]
    W, H = ims[0].size
    sh = Image.new("RGB", (W * 2 + 10, H * 4 + 30), "gray")
    for j, im in enumerate(ims):
        sh.paste(im, ((j % 2) * (W + 10), (j // 2) * (H + 10)))
    sh.save(os.path.join(outdir, f"sheet{k // 8:02d}.png"))

big = []
for f in glob.glob(os.path.join(proj, "slides", "*.html")):
    for s in re.findall(r"<svg.*?</svg>", _oku(f), re.S):
        if len(s.encode()) > 52000:
            big.append((os.path.basename(f), len(s.encode())))

print(f"{len(ids)} slayt önizlendi; {len(range(0, len(ids), 8))} temas sayfası.")
print("Taşan slaytlar:", over or "yok")
print("Ayıraca taşan sorular (slayt, px):", ayrac or "yok")
print("52 KB'ı aşan SVG:", big or "yok")
print(f"{nfig} şekil 2× büyütülerek {os.path.join(outdir, 'sekiller')} klasörüne kaydedildi; çakışma için tek tek bakın.")
