"""Sunuyu vektör PDF olarak basar ve denetler (ortak; iki beceri de kullanır).

python3 vektor_pdf.py <project_klasörü> <çıktı.pdf>

- project/deck.json sırasındaki slaytları Chromium ile 1920×1080 sayfalara basar (1440×810 pt).
- Metin seçilebilir kalır, formül ve şekiller SVG olduğu için vektördür, DejaVu yazı tipleri gömülür.
- Konuşmacı notları (<aside>) PDF'e girmez.
- Unvan (Title) ve XMP meta verisi boş bırakılır: Chromium varsayılan olarak HTML başlığını/dosya adını Unvan'a
  yazar ve Acrobat bunu dosya adı yerine gösterir. Basımdan sonra pikepdf ile silinir (`pip install pikepdf`).
- Basıştan sonra denetler: `pdfimages -list` ile resim sayısı 0, `pdffonts` ile tüm yazı tipleri gömülü,
  sayfa sayısı slayt sayısına eşit olmalı. Biri tutmazsa hata koduyla çıkar.

Slides türünün kendi "PDF olarak indir" dışa aktarması her slaytı tek bir resim olarak kaydeder
(görünmez OCR katmanlı, ~5 MB); teslim PDF'i her zaman bu betikle üretilir.
Var olan bir Slides artifact'ı için: list_files + read_file(paths) ile project/deck.json, project/deck.css
ve project/slides/*.html dosyalarını aynı düzende bir klasöre indirip bu betiğe verin.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

import pikepdf
from playwright.sync_api import sync_playwright

proj, out = sys.argv[1], os.path.abspath(sys.argv[2])
deck = json.load(open(os.path.join(proj, "deck.json"), encoding="utf-8"))
css = open(os.path.join(proj, "deck.css"), encoding="utf-8").read()
ids = deck["order"]
body = "\n".join(open(os.path.join(proj, "slides", f"{i}.html"), encoding="utf-8").read() for i in ids)
HERE = os.path.dirname(os.path.abspath(__file__))
# Sistemde tam DejaVu varsa o kullanılır (depodaki woff alt kümesinde ₁ ₂ gibi bazı karakterler yok);
# yoksa depodaki woff dosyalarına düşülür.
FACES = (f"@font-face{{font-family:'DejaVu Sans';src:local('DejaVu Sans'),url('file://{HERE}/fonts/DejaVuSans.woff')}}"
         f"@font-face{{font-family:'DejaVu Sans Bold';src:local('DejaVu Sans Bold'),url('file://{HERE}/fonts/DejaVuSans-Bold.woff')}}")
html = f"""<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><title></title><style>
{FACES}
@page {{ size: 1920px 1080px; margin: 0; }}
html, body {{ margin: 0; padding: 0; }}
{css}
section {{ width: 1920px; height: 1080px; overflow: hidden; position: relative; break-after: page; }}
section:last-of-type {{ break-after: auto; }}
aside {{ display: none !important; }}
* {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
</style></head><body>{body}</body></html>"""
fd, hp = tempfile.mkstemp(suffix=".html")
with os.fdopen(fd, "w", encoding="utf-8") as f:
    f.write(html)

with sync_playwright() as p:
    exe = os.environ.get("CHROMIUM") or next(iter(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome")), None)
    b = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    pg.goto("file://" + hp)
    pg.evaluate("document.fonts.ready")
    pg.pdf(path=out, width="1920px", height="1080px", print_background=True,
           margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
    b.close()
os.remove(hp)

# Unvan (Title) ve XMP meta verisini sil: Acrobat dosya adını göstersin
with pikepdf.open(out, allow_overwriting_input=True) as pdf:
    if "/Title" in pdf.docinfo:
        del pdf.docinfo["/Title"]
    if "/Metadata" in pdf.Root:
        del pdf.Root["/Metadata"]
    pdf.save(out)

# denetim
hata = []
imgs = subprocess.run(["pdfimages", "-list", out], capture_output=True, text=True, check=True).stdout.splitlines()[2:]
if imgs:
    hata.append(f"PDF'te {len(imgs)} resim var (0 olmalı)")
fonts = subprocess.run(["pdffonts", out], capture_output=True, text=True, check=True).stdout.splitlines()[2:]
gomulu_degil = [l.split()[0] for l in fonts if l.split()[-5] != "yes"]
if gomulu_degil:
    hata.append("gömülmemiş yazı tipi: " + ", ".join(gomulu_degil))
info = subprocess.run(["pdfinfo", out], capture_output=True, text=True, check=True).stdout
sayfa = int(next(l for l in info.splitlines() if l.startswith("Pages:")).split()[1])
if sayfa != len(ids):
    hata.append(f"sayfa sayısı {sayfa}, slayt sayısı {len(ids)}")
print(f"{out}: {sayfa} sayfa, {os.path.getsize(out) // 1024} KB, resim {len(imgs)}, yazı tipi {len(fonts)} (hepsi gömülü)"
      if not hata else f"{out}: DENETİM BAŞARISIZ")
for h in hata:
    print("  -", h)
sys.exit(1 if hata else 0)
