# DK-Skills

Claude becerilerinin (skill) kullandığı araç kodları. Her beceri kendi klasöründedir.

| Klasör | Beceri | İş |
|---|---|---|
| [`kaynak-uyarlama/`](kaynak-uyarlama/) | kaynak-uyarlama | Öğrenme çıktısı kaynak PDF'inden tablet uyumlu ders anlatım sunusu |
| [`anlatim-sunusu/`](anlatim-sunusu/) | anlatim-sunusu | MEB öğrenme çıktısına dayalı konu anlatım sunusu (deste kurucu `sunu.py`) |
| [`ortak/`](ortak/) | iki sunu becerisi | Ortak görsel tema (lacivert, bordo, altın; DejaVu), LaTeX→SVG formül motoru (xelatex), sayı doğrusu, koordinat düzlemi, fonksiyon grafiği, çizim yardımcıları, soru alanına sığdırma (`sigdir.py`), yazı tipi dosyaları, önizleme ve taşma denetimi |

Görsel tasarım yalnızca `ortak/` içinde değiştirilir (`tema.py` renk ve yazı tipleri, `temel.css` temel stiller); iki beceri de oradan alır.
