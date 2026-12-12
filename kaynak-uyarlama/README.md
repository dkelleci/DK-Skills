# kaynak-uyarlama

`kaynak-uyarlama` becerisinin araç kütüphanesi. Bir öğrenme çıktısına ait kaynak PDF'ten, tablette ders anlatmaya uygun Slides sunusu üretirken kullanılır.

## Dosyalar

| Dosya | İş |
|---|---|
| `slides.py` | Deste ve slayt türleri: `Deck.cover`, `hedef`, `divider`, `concept`, `question`, `summary`, `write`; içerik yardımcıları `F`, `G` (soru alanına sığan verilenler bloğu), `st`, `card`, `example`, `dtable`, `ptable`, `vtable`, `blank_line`; `sigdir` (şekli alana sığana dek küçültür) |
| `deck.css` | Bu beceriye özgü düzen sınıfları; renk ve yazı tipleri `../ortak/` temasından gelir |
| `ornek.py` | Küçük deneme destesi |

Formül motoru, çizim araçları (`texsvg`, `numline`, `plane`, `figs`, `grafik`), önizleme (`preview.py`), vektör PDF basımı (`vektor_pdf.py`), tema ve yazı tipleri `../ortak/` klasöründedir; `slides.py` bu klasörü kendisi içe aktarma yoluna ekler.

## Gereksinimler

`xelatex` (fontspec, unicode-math, amsmath, preview; DejaVu Sans ve DejaVu Math TeX Gyre), `pdftocairo` (poppler), Python 3 + `playwright` + `Pillow` + `pikepdf` (PDF Unvan alanını temizlemek için).

## Kullanım

```bash
git clone --depth 1 https://github.com/dkelleci/dk-skills
cd dk-skills/kaynak-uyarlama
python3 ornek.py /tmp/ornek/project          # deneme
python3 ../ortak/preview.py /tmp/ornek/project /tmp/ornek/shots
python3 ../ortak/vektor_pdf.py /tmp/ornek/project /tmp/ornek/ornek.pdf   # teslim PDF'i
```

Gerçek bir sunu için bu klasördeki modülleri içe aktaran bir `build.py` yazılır:

```python
import sys; sys.path.insert(0, "/home/claude/dk-skills/kaynak-uyarlama")
from slides import *
d = Deck("MAT.9.2.1 Doğrusal Fonksiyonlar", "/home/claude/sunu/project")
d.cover(...); d.hedef(...); d.divider(...); d.concept(...); d.question(...); d.summary(...)
d.write({"s0": ("Kapak ve dersin hedefi", "cover"), ...}, fonts=(regular_src, bold_src))
```

`fonts`: Slides artifact'ı oluşturulduktan sonra `../ortak/fonts/DejaVuSans.woff` ve `DejaVuSans-Bold.woff` `upload_asset` ile yüklenir; dönen `/_blob/...` adresleri verilir. Ardından `project/deck.json`, `project/deck.css` ve kapak ilk gönderide, kalan slaytlar ikinci gönderide Slides artifact'ına yayımlanır.

## Bilinen kurallar (kodda uygulanır)

- Soru slaytlarında zorluk etiketi yok; çözüm alanı boş, başlıksız ve çerçevesiz, soru metninden altın çizgiyle ayrılır.
- Birim 60 px'ten küçükse koordinat düzleminde −1 tik etiketleri yazılmaz (O ile çakışır).
- Düzlem sağa 80 px, üste 20 px fazladan boşluk bırakır (doğru etiketleri kesilmesin).
- Mutlak değer için `\lvert … \rvert` kullanılır.
- Izgara sütunları sabit px'tir; `1fr` geniş SVG'lerle Slides'ta bozulur.
- Form içeren tablolar `<table>` ile değil, `.ftable` div ızgarasıyla kurulur.
- Soru alanı en çok 780 px (yanında çizim varsa 1020 px). Formül ve şekil satıra kırılamadığı için bunu aşan içerik altın ayracın üstüne biner: verilenler `G(...)` ile (dar sütunda `maxw=` sütun genişliği), şekiller `sigdir(fn, u, maxw)` ile yazılır (`SORU_W` = 736, `GENIS_W` = 976 içerik genişliği). `preview.py` taşanları "Ayıraca taşan sorular" diye listeler; liste boş olmalı.

- Teslim PDF'i `../ortak/vektor_pdf.py` ile basılır: resim sayısı 0, yazı tipleri gömülü olmalı (betik denetler). Slides'ın kendi PDF dışa aktarması slaytları resim olarak kaydettiği için kullanılmaz.

Yeni bir çizim türü gerektiğinde ilgili modüle eklenir ve bu depoya işlenir; böylece sonraki sunular hazır bulur.

## Şekil denetimi (`ortak/geo.py`, otomatik)

Her `Geo.svg()` çağrısında çizim hesapla denetlenir; sonuçlar build sonunda **"Şekil uyarıları"** başlığıyla listelenir (`Deck.write` yazdırır; elle: `geo.rapor()`). Uyarılar hata değildir, sunu yine üretilir ve yayımlanabilir; ama her uyarı ya düzeltilir ya da teslim özetinde slaytıyla birlikte belirtilir.

- **Etiket–çizgi çakışması:** `side()` ve `txt()` etiketlerinin kutusu (4 px payla) tüm çizgiler, yaylar, işaretler, noktalar ve öteki etiketlerle karşılaştırılır. Çakışan `side()` etiketi için önce başka yerler denenir (kenarın öbür yanı, kenar boyunca kaydırma, biraz uzaklaştırma); `txt()` etiketi küçük adımlarla itilir.
- **Kısa parça:** etiket, yazıldığı parçadan uzunsa uyarılır.
- **Nokta–doğru:** `g.on("M", "B", "E")` ile M'nin BE doğrusu üzerinde çizilmiş bir parçada olması gerektiği bildirilir; değilse uyarılır (doğru çizgisi noktaya kadar uzatılmamış gibi yapım hataları).
- **Bilgi soru metnindeyse etiket şart değil:** Uzunlukların hepsini şekle yazmak zorunlu değildir. Soru metninde de yazılı olan bir değerin etiketi `metinde=True` ile işaretlenir (`g.side(..., metinde=True)`, `g.txt(..., metinde=True)`); yer bulamazsa ya da parçaya sığmazsa **ilk geri dönüş olarak şekilden kaldırılır** ve bu da uyarı listesinde görünür. Sorulan değer (x, ?) ve yalnızca şekilde verilen bilgi asla `metinde=True` yapılmaz.
- Çözülemeyen uyarıda sıra: etiketi `metinde=True` yapmak (bilgi metindeyse) → şekli büyütmek ya da yerleşimi değiştirmek → sorudaki oranları, etiket rahat sığacak biçimde değiştirmek → olmuyorsa yayımlamak ve teslim özetinde o slaytı belirtmek.
- `preview.py`, her şekli gerçek boyutunun iki katında `sekiller/<slayt>-<n>.png` olarak da kaydeder; temas sayfalarında görünmeyecek kadar küçük çakışmalar için bunlara tek tek bakılır.
