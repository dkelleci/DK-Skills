# kaynak-uyarlama

`kaynak-uyarlama` becerisinin araç kütüphanesi. Bir öğrenme çıktısına ait kaynak PDF'ten, tablette ders anlatmaya uygun Slides sunusu üretirken kullanılır.

## Dosyalar

| Dosya | İş |
|---|---|
| `texsvg.py` | LaTeX → düzleştirilmiş SVG (glifler ve çizgiler tek yol; önbellekli). `formula_svg(tex, px)` |
| `numline.py` | Sayı doğrusu: açık/kapalı uçlar, sınırsız aralıklar, üst etiketler. `numline(lo, hi, width, ticks, segs)` |
| `plane.py` | Koordinat düzlemi: eksenler, tikler, ızgara, doğru parçaları, dolu/boş noktalar, kesikli kılavuzlar, ayrı x/y ölçeği. `plane(...)`, `ints()`, `line_clip()`; mutlak değer grafikleri için `abs_graph(m, n, c, sign, …)` (y = sign·|mx + n| + c, pencereye kırpılmış iki kol) ve `clip_seg()` |
| `figs.py` | Genel çizim yardımcıları (`lab`, `rect`, `arrow`, `dim`), işaret tablosu (`isaret`), hazır alan modelleri (`fig_kare_farki`, `fig_tam_kare`) |
| `slides.py` | Deste ve slayt türleri: `Deck.cover`, `hedef`, `divider`, `concept`, `question`, `summary`, `write`; içerik yardımcıları `F`, `st`, `card`, `example`, `dtable`, `ptable`, `vtable`, `blank_line` |
| `preview.py` | Playwright önizlemesi, 8'li temas sayfaları, taşma ve SVG boyutu denetimi |
| `deck.css` | Sunu teması (krem/lacivert/turuncu, Space Grotesk + Inter) |
| `ornek.py` | Küçük deneme destesi |

## Gereksinimler

`pdflatex` (lmodern, amsmath, amssymb, preview), `pdftocairo` (poppler), Python 3 + `playwright` + `Pillow`.

## Kullanım

```bash
git clone --depth 1 https://github.com/dkelleci/dk-skills
cd dk-skills/kaynak-uyarlama
python3 ornek.py /tmp/ornek/project          # deneme
python3 preview.py /tmp/ornek/project /tmp/ornek/shots
```

Gerçek bir sunu için bu klasördeki modülleri içe aktaran bir `build.py` yazılır:

```python
import sys; sys.path.insert(0, "/home/claude/dk-skills/kaynak-uyarlama")
from slides import *
d = Deck("MAT.9.2.1 Doğrusal Fonksiyonlar", "/home/claude/sunu/project")
d.cover(...); d.hedef(...); d.divider(...); d.concept(...); d.question(...); d.summary(...)
d.write({"s0": ("Kapak ve dersin hedefi", "cover"), ...})
```

Ardından `project/deck.json`, `project/deck.css` ve kapak ilk gönderide, kalan slaytlar ikinci gönderide Slides artifact'ına yayımlanır.

## Bilinen kurallar (kodda uygulanır)

- Soru slaytlarında zorluk etiketi yok; çözüm alanı boş ve başlıksız.
- Birim 60 px'ten küçükse koordinat düzleminde −1 tik etiketleri yazılmaz (O ile çakışır).
- Düzlem sağa 80 px, üste 20 px fazladan boşluk bırakır (doğru etiketleri kesilmesin).
- Mutlak değer için `\lvert … \rvert` kullanılır.
- Izgara sütunları sabit px'tir; `1fr` geniş SVG'lerle Slides'ta bozulur.
- Form içeren tablolar `<table>` ile değil, `.ftable` div ızgarasıyla kurulur.

Yeni bir çizim türü gerektiğinde ilgili modüle eklenir ve bu depoya işlenir; böylece sonraki sunular hazır bulur.
