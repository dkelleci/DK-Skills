# DK-Skills

Claude becerilerinin (skill) kullandığı araç kodları. Her beceri kendi klasöründedir.

| Klasör | Beceri | İş |
|---|---|---|
| [`kaynak-uyarlama/`](kaynak-uyarlama/) | kaynak-uyarlama | Öğrenme çıktısı kaynak PDF'inden tablet uyumlu ders anlatım sunusu |
| [`anlatim-sunusu/`](anlatim-sunusu/) | anlatim-sunusu | MEB öğrenme çıktısına dayalı konu anlatım sunusu (deste kurucu `sunu.py`) |
| [`ortak/`](ortak/) | iki sunu becerisi | Ortak görsel tema (lacivert, bordo, altın; DejaVu), LaTeX→SVG formül motoru (xelatex), sayı doğrusu, koordinat düzlemi, fonksiyon grafiği, çizim yardımcıları, soru alanına sığdırma (`sigdir.py`), yazı tipi dosyaları, önizleme ve taşma denetimi, şekil denetimi (etiket–çizgi çakışması, kısa parça, nokta–doğru; `geo.py`), vektör PDF basımı ve denetimi (`vektor_pdf.py`) |

Görsel tasarım yalnızca `ortak/` içinde değiştirilir (`tema.py` renk ve yazı tipleri, `temel.css` temel stiller); iki beceri de oradan alır.

## Teslim PDF'i (iki beceri için kural)

Sununun PDF'i **her zaman vektör basılır, resim içermez**: metin seçilebilir, formül ve şekiller vektör, DejaVu yazı tipleri gömülü.
Slides türünün kendi "PDF olarak indir" dışa aktarması kullanılmaz; o her slaytı tek bir resim olarak kaydeder (~5 MB, görünmez OCR katmanı).

```bash
python3 ortak/vektor_pdf.py /home/claude/sunu/project "/mnt/project-files/sunular/<ad>.pdf"
```

Betik basıştan sonra denetler ve biri tutmazsa hata koduyla çıkar: `pdfimages -list` ile resim sayısı **0**, `pdffonts` ile tüm yazı tipleri gömülü, sayfa sayısı = slayt sayısı. Konuşmacı notları (`<aside>`) PDF'e girmez.
Var olan bir Slides artifact'ının PDF'i için `project/deck.json`, `project/deck.css` ve `project/slides/*.html` aynı düzende bir klasöre indirilip betiğe verilir.
