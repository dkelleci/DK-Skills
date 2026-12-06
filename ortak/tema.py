"""Ortak görsel tema (C paleti: lacivert, bordo, altın; DejaVu yazı tipleri).

matematik-anlatim-sunusu ve kaynak-uyarlama aynı değerleri buradan alır.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))

# --- renkler
DARK = "#152A52"    # metin, başlık, koyu zemin (kapak, özet), tablo başlık satırı
BLUE = "#1D4F91"    # 1. eğri, örnek kartı şeridi, vurgu
GARNET = "#8E1E46"  # üst başlık (kicker), bölüm geçişi zemini, önemli nokta
GOLD = "#D9A82E"    # başlık alt çizgisi, soru ayıracı, koyu zeminde vurgu
GOLD2 = "#A57A12"   # 2. eğri (koyu altın)
BG = "#FBF8F1"      # ana zemin
BG2 = "#F4EFE4"     # ikinci zemin (çözümlü örnek)
CARD = "#FFFFFF"    # kart zemini
LINE = "#E6DECD"    # kart kenarı, tablo çizgisi
SUB = "#DCE3F0"     # koyu zeminde ikincil metin
GRAY = "#9AA3B2"    # asimptot, kılavuz, referans eğri (kesikli)
GRID = "#E2DCD2"    # ızgara
LBLUE = "#D6E2F2"   # alan modeli dolgusu (açık mavi)
LGOLD = "#F3E3B8"   # alan modeli dolgusu (açık altın)
LGARNET = "#EBD3DC" # alan modeli dolgusu (açık bordo)

CURVES = [BLUE, GOLD2, GARNET]  # eğri sırası; 3'ten fazlaysa grafik bölünür
CURVE_W = 4.5

# --- yazı tipleri
FONT = "'DejaVu Sans', Verdana, sans-serif"
FONT_B = "'DejaVu Sans Bold', 'DejaVu Sans', Verdana, sans-serif"
FONT_FILES = {
    "regular": os.path.join(HERE, "fonts", "DejaVuSans.woff"),
    "bold": os.path.join(HERE, "fonts", "DejaVuSans-Bold.woff"),
}


def faces(regular_src, bold_src):
    """deck.json "faces" girdisi. src: upload_asset'in döndürdüğü /_blob/... adresleri."""
    return {"dejavu-sans": {"family": "DejaVu Sans", "src": regular_src},
            "dejavu-sans-bold": {"family": "DejaVu Sans Bold", "src": bold_src}}


# --- Türkçe büyük harf (CSS text-transform kullanılmaz)
def upper_tr(s):
    return s.replace("i", "İ").replace("ı", "I").upper()


def fill(text):
    """@AD@ yer tutucularını tema değerleriyle doldurur."""
    for k, v in globals().items():
        if k.isupper() and isinstance(v, str):
            text = text.replace(f"@{k}@", v)
    return text


def base_css(*extra_paths):
    """Ortak temel CSS + (varsa) beceriye özgü CSS dosyaları, yer tutucular doldurulmuş."""
    parts = [os.path.join(HERE, "temel.css"), *extra_paths]
    return "\n".join(fill(open(p, encoding="utf-8").read()) for p in parts)
