"""Düzlem geometrisi çizimleri: nokta, doğru parçası, ışın, doğru, açı yayı, eşit uzunluk ve
paralellik işaretleri, dolgulu çokgen (etiketler LaTeX yolları).

Kullanım:
    g = Geo(u=70)                       # u: birim başına piksel
    g.p("A", 0, 3); g.p("B", -2, 0); g.p("C", 3, 0)
    g.seg("A", "B"); g.seg("B", "C"); g.seg("C", "A")
    g.ang("B", "C", "A", "70^\\circ")  # B köşesinde BC'den BA'ya (saat yönünün tersine) yay
    g.tick("A", "B", 2)
    s = g.svg("ABC üçgeni")

Dünya koordinatları y yukarı. Çizim, nokta ve etiketleri saracak biçimde otomatik kırpılır.
Yardımcılar: pol(P, uzunluk, derece) kutupsal nokta, inter(P1, d1, P2, d2) iki ışının kesişimi,
angle_at(V, A, B) V köşesindeki açının ölçüsü (derece, 0–180), refl(P, A, B) AB doğrusuna göre yansıma.
Kenar uzunluğu etiketi: g.side("A", "B", "12") (şeklin dışına; ref ve flip ile yön seçilir).
"""
import math
from texsvg import render, paths
from tema import DARK, BLUE, GARNET, GOLD2, GRAY  # noqa: F401
import texsvg

SC = texsvg.SCALE

# Şekil denetimi uyarıları (etiket-çizgi çakışması, kısa parça, doğru dışında kalan nokta).
# Hata değildir: çizim yine üretilir; uyarılar build sonunda listelenir (slides.Deck.write, rapor()).
UYARILAR = []


def uyari(msg):
    if msg not in UYARILAR:
        UYARILAR.append(msg)


def rapor(out=None):
    """Toplanan şekil uyarılarını yazdırır ve listeyi döndürür."""
    import sys as _s
    out = out or _s.stdout
    if UYARILAR:
        print(f"Şekil uyarıları ({len(UYARILAR)}):", file=out)
        for m in UYARILAR:
            print("  - " + m, file=out)
    else:
        print("Şekil uyarıları: yok", file=out)
    return list(UYARILAR)


def pol(P, r, deg):
    a = math.radians(deg)
    return (P[0] + r * math.cos(a), P[1] + r * math.sin(a))


def inter(P1, d1, P2, d2):
    """P1'den d1 derece ve P2'den d2 derece doğrultusundaki doğruların kesişimi."""
    a1, a2 = math.radians(d1), math.radians(d2)
    u1, u2 = (math.cos(a1), math.sin(a1)), (math.cos(a2), math.sin(a2))
    den = u1[0] * u2[1] - u1[1] * u2[0]
    if abs(den) < 1e-12:
        raise ValueError(f"inter: doğrultular paralel ({d1}° ve {d2}°)")
    t = ((P2[0] - P1[0]) * u2[1] - (P2[1] - P1[1]) * u2[0]) / den
    return (P1[0] + t * u1[0], P1[1] + t * u1[1])


def direc(A, B):
    return math.degrees(math.atan2(B[1] - A[1], B[0] - A[0]))


def angle_at(V, A, B):
    a = abs(direc(V, A) - direc(V, B)) % 360
    return 360 - a if a > 180 else a


def refl(P, A, B):
    dx, dy = B[0] - A[0], B[1] - A[1]
    t = ((P[0] - A[0]) * dx + (P[1] - A[1]) * dy) / (dx * dx + dy * dy)
    F = (A[0] + t * dx, A[1] + t * dy)
    return (2 * F[0] - P[0], 2 * F[1] - P[1])


def lerp(A, B, t):
    return (A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t)


def _seg_in_rect(P, Q, x0, y0, x1, y1):
    """PQ doğru parçasının [x0,x1]×[y0,y1] dikdörtgeni içinde kalan uzunluğu (Liang–Barsky)."""
    dx, dy = Q[0] - P[0], Q[1] - P[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, P[0] - x0), (dx, x1 - P[0]), (-dy, P[1] - y0), (dy, y1 - P[1])):
        if abs(p) < 1e-12:
            if q < 0:
                return 0.0
        else:
            r = q / p
            if p < 0:
                t0 = max(t0, r)
            else:
                t1 = min(t1, r)
            if t0 > t1:
                return 0.0
    return (t1 - t0) * math.hypot(dx, dy)


def _uzak(P, A, B):
    """P noktasının AB doğrusuna uzaklığı (dünya birimi)."""
    L = math.dist(A, B)
    if L < 1e-12:
        return math.dist(P, A)
    return abs((B[0] - A[0]) * (A[1] - P[1]) - (A[0] - P[0]) * (B[1] - A[1])) / L


def _ov(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    return w * h if w > 0 and h > 0 else 0.0


def _arcpts(C, r, a0, a1, n=12):
    return [pol(C, r, a0 + (a1 - a0) * i / n) for i in range(n + 1)]


def _lrad(t, r, px, lr):
    if lr is not None:
        return lr
    rd = render(t)
    w, h = rd["w"] * px * SC / 10, rd["h"] * px * SC / 10
    return r + 6 + 0.42 * math.hypot(w, h)


class Geo:
    def __init__(self, u=70, pad=14, lpx=26, sw=3.5):
        self.u, self.pad, self.lpx, self.sw = u, pad, lpx, sw
        self.P = {}
        self.ops = []          # (tür, veri) — çizim sırası
        self.ext = []          # sınır kutusu için dünya noktaları
        self.labs = []         # (tex, dünya x, dünya y, piksel dx, dy, px, renk)
        self._side = {}        # labs indeksi -> (a, b, d, flip, px): side() etiketleri yeniden konabilir
        self._on = []          # (nokta adı, a, b): nokta, ab doğrusu üzerinde çizilmiş bir parçada olmalı
        self._metinde = set()  # labs indeksleri: bilgisi soru metninde de olan, gerekirse kaldırılabilen etiketler

    # ---- noktalar
    def _q(self, a):
        return self.P[a] if isinstance(a, str) else a

    def p(self, name, x, y=None, pos=None, show=True, dot=False, d=26, tex=None):
        """Nokta ekle. pos: etiketin noktaya göre yönü (derece); None ise ağırlık merkezinden uzağa."""
        if y is None:
            x, y = x
        self.P[name] = (x, y)
        self.ext.append((x, y))
        if show:
            self.ops.append(("plab", (name, pos, d, tex)))
        if dot:
            self.ops.append(("dot", ((x, y), DARK)))
        return (x, y)

    # ---- çizgiler
    def seg(self, a, b, col=DARK, w=None, dash=None):
        A, B = self._q(a), self._q(b)
        self.ext += [A, B]
        self.ops.append(("line", (A, B, col, w or self.sw, dash, None)))

    def ray(self, a, b, ext=0.9, col=DARK, w=None, arrow=True, dash=None):
        """a'dan b'ye ışın; b'nin ext birim ötesine uzar, ucunda ok."""
        A, B = self._q(a), self._q(b)
        L = math.dist(A, B)
        if L < 1e-12:
            raise ValueError(f"ray: {a} ve {b} noktaları aynı, doğrultu belirsiz")
        E = lerp(A, B, (L + ext) / L)
        self.ext += [A, E]
        self.ops.append(("line", (A, E, col, w or self.sw, dash, "end" if arrow else None)))
        return E

    def line(self, a, b, e1=0.8, e2=0.8, col=DARK, w=None, dash=None, arrows=False):
        A, B = self._q(a), self._q(b)
        L = math.dist(A, B)
        if L < 1e-12:
            raise ValueError(f"line: {a} ve {b} noktaları aynı, doğrultu belirsiz")
        S, E = lerp(A, B, -e1 / L), lerp(A, B, (L + e2) / L)
        self.ext += [S, E]
        self.ops.append(("line", (S, E, col, w or self.sw, dash, "both" if arrows else None)))
        return S, E

    def poly(self, pts, fill, stroke=None, w=None, op=1.0):
        Q = [self._q(a) for a in pts]
        self.ext += Q
        self.ops.append(("poly", (Q, fill, stroke, w or self.sw, op)))

    def circle(self, c, r, fill="none", stroke=DARK, w=None):
        C = self._q(c)
        self.ext += [(C[0] - r, C[1] - r), (C[0] + r, C[1] + r)]
        self.ops.append(("circ", (C, r, fill, stroke, w or self.sw)))

    def arc(self, c, r, a0, a1, col=DARK, w=None, fill=None):
        """Merkez c, yarıçap r (birim), a0'dan a1'e (derece, saat yönünün tersine) yay; fill verilirse daire dilimi."""
        C = self._q(c)
        for t in range(0, 11):
            self.ext.append(pol(C, r, a0 + (a1 - a0) * t / 10))
        self.ops.append(("arcw", (C, r, a0, a1, col, w or self.sw, fill)))

    def dot(self, a, col=DARK):
        self.ops.append(("dot", (self._q(a), col)))

    # ---- işaretler
    def ang(self, v, a, b, t=None, r=34, col=GARNET, right=False, fill=None, lr=None, n=1, tcol=None, lpx=None,
            big=False):
        """v köşesindeki açı yayı (va ile vb arasındaki küçük açı; big=True ise saat yönünün tersine va'dan vb'ye,
        180°'den büyük olabilir); t etiketi açıortay doğrultusunda."""
        V, A, B = self._q(v), self._q(a), self._q(b)
        if not big and (direc(V, B) - direc(V, A)) % 360 > 180:
            A, B = B, A
        self.ops.append(("ang", (V, A, B, t, r, col, right, fill, lr, n, tcol, lpx)))
        if t:
            a0, a1 = direc(V, A), direc(V, B)
            if a1 < a0:
                a1 += 360
            m = math.radians((a0 + a1) / 2)
            rr = _lrad(t, r, lpx or self.lpx, lr) / self.u
            self.ext.append((V[0] + rr * math.cos(m), V[1] + rr * math.sin(m)))

    def tick(self, a, b, n=1, col=DARK):
        self.ops.append(("tick", (self._q(a), self._q(b), n, col)))

    def par(self, a, b, n=1, col=DARK, t=0.5):
        self.ops.append(("par", (self._q(a), self._q(b), n, col, t)))

    def side(self, a, b, t, ref=None, d=12, px=None, col=DARK, flip=False, metinde=False):
        """a-b kenarının ortasına uzunluk etiketi; ref noktasından (varsayılan: noktaların ağırlık merkezi)
        uzak yana, etiket kutusu kenara d piksel mesafede. flip=True öbür yana koyar."""
        A, B = self._q(a), self._q(b)
        M = lerp(A, B, 0.5)
        if ref is None:
            pts = list(self.P.values())
            ref = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
        else:
            ref = self._q(ref)
        g = direc(A, B)
        n = (math.cos(math.radians(g + 90)), math.sin(math.radians(g + 90)))
        if ((M[0] - ref[0]) * n[0] + (M[1] - ref[1]) * n[1] < 0) != flip:
            n = (-n[0], -n[1])
        w, h = self._labsize(t, px or self.lpx)
        dist = d + 0.5 * (abs(n[0]) * w + abs(n[1]) * h)
        self._side[len(self.labs)] = (A, B, d, n)
        self.txt(M[0], M[1], t, px=px, col=col, dx=n[0] * dist, dy=-n[1] * dist, metinde=metinde)

    def on(self, name, a, b):
        """Denetim: name noktası ab doğrusu üzerindeki çizilmiş bir parçanın üzerinde olmalı
        (ör. g.on("M", "B", "E"): M, d2 doğrusu çizgisinin dışında kalırsa uyarı verir)."""
        self._on.append((name, a, b))

    def txt(self, x, y, tex, px=None, col=DARK, dx=0, dy=0, metinde=False):
        """metinde=True: bu bilgi soru metninde de yazılı; etiket yer bulamazsa şekilden kaldırılabilir.
        Sorulan değer (x, ?) ya da yalnızca şekilde verilen bilgi için kullanılmaz."""
        if metinde:
            self._metinde.add(len(self.labs))
        if not isinstance(x, (int, float)):
            dx, dy = y if isinstance(y, tuple) else (0, 0)
            x, y = self._q(x)
        self.labs.append((tex, x, y, dx, dy, px or self.lpx, col))
        self.ext.append((x, y))

    # ---- çıktı
    def svg(self, aria="Geometrik şekil", W=None, H=None, fit=None):
        """fit=(en, boy): birim ölçeği şekil bu kutuya sığacak biçimde seçilir (etiketler sabit boyutlu)."""
        if fit:
            for _ in range(4):
                bw, bh = self._bbox_px()
                k = min((fit[0] - 2 * self.pad) / max(bw, 1), (fit[1] - 2 * self.pad) / max(bh, 1))
                self.u *= k
        u, pad = self.u, self.pad
        labs = self._fix_labels(u, aria, check=not getattr(self, "_olcum", False))
        plabs, angpos = self._place(u, labs)
        boxes = []
        for tex, x, y in plabs:
            boxes.append((tex, x, y, 0, 0, self.lpx))
        for tex, x, y, dx, dy, px, col in labs:
            boxes.append((tex, x, y, dx, dy, px))
        xs = [p[0] for p in self.ext]
        ys = [p[1] for p in self.ext]
        for tex, x, y, dx, dy, px in boxes:
            r = render(tex)
            w, h = r["w"] * px * SC / 10 / u, r["h"] * px * SC / 10 / u
            xs += [x + dx / u - w / 2, x + dx / u + w / 2]
            ys += [y - dy / u - h / 2, y - dy / u + h / 2]
        for i, (k, d) in enumerate(self.ops):
            if k == "ang" and d[3]:
                t, lpx = d[3], d[11]
                px = lpx or self.lpx
                Pm = angpos[i]
                rd = render(t)
                w, h = rd["w"] * px * SC / 10 / u, rd["h"] * px * SC / 10 / u
                xs += [Pm[0] - w / 2, Pm[0] + w / 2]
                ys += [Pm[1] - h / 2, Pm[1] + h / 2]
        xmin, xmax, ymin, ymax = min(xs), max(xs), min(ys), max(ys)
        Wd = round((xmax - xmin) * u + 2 * pad)
        Hd = round((ymax - ymin) * u + 2 * pad)
        ox = pad if W is None else (W - (xmax - xmin) * u) / 2
        oy = pad if H is None else (H - (ymax - ymin) * u) / 2
        W, H = W or Wd, H or Hd
        X = lambda x: ox + (x - xmin) * u
        Y = lambda y: oy + (ymax - y) * u
        S = lambda P: f"{X(P[0]):.1f} {Y(P[1]):.1f}"
        b = ""
        late = ""
        for i, (k, d) in enumerate(self.ops):
            if k == "poly":
                Q, fill, stroke, w, op = d
                st = f' stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round"' if stroke else ""
                o = f' fill-opacity="{op}"' if op < 1 else ""
                b += f'<path fill="{fill}"{o}{st} d="M' + " L".join(S(q) for q in Q) + 'Z"/>'
            elif k == "circ":
                C, r, fill, stroke, w = d
                b += f'<circle cx="{X(C[0]):.1f}" cy="{Y(C[1]):.1f}" r="{r*u:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>'
            elif k == "arcw":
                C, r, a0, a1, col, w, fill = d
                P0, P1 = pol(C, r, a0), pol(C, r, a1)
                lg = 1 if (a1 - a0) % 360 > 180 else 0
                if fill:
                    b += (f'<path fill="{fill}" stroke="none" d="M{S(C)} L{S(P0)} A{r*u:.1f} {r*u:.1f} 0 {lg} 0 {S(P1)}Z"/>')
                if col:
                    b += (f'<path fill="none" stroke="{col}" stroke-width="{w}" d="M{S(P0)} A{r*u:.1f} {r*u:.1f} 0 {lg} 0 {S(P1)}"/>')
            elif k == "ang":
                V, A, B, t, r, col, right, fill, lr, n, tcol, lpx = d
                a0, a1 = direc(V, A), direc(V, B)
                if a1 < a0:
                    a1 += 360
                if right:
                    s = 18 / u
                    P1, P3 = pol(V, s, a0), pol(V, s, a1)
                    P2 = (P1[0] + P3[0] - V[0], P1[1] + P3[1] - V[1])
                    b += f'<path fill="none" stroke="{col}" stroke-width="2.5" d="M{S(P1)} L{S(P2)} L{S(P3)}"/>'
                else:
                    for j in range(n):
                        rr = (r + 7 * j) / u
                        P0, P1 = pol(V, rr, a0), pol(V, rr, a1)
                        lg = 1 if a1 - a0 > 180 else 0
                        if fill and j == 0:
                            b += (f'<path fill="{fill}" stroke="none" d="M{S(V)} L{S(P0)} A{rr*u:.1f} {rr*u:.1f} 0 {lg} 0 {S(P1)}Z"/>')
                        b += (f'<path fill="none" stroke="{col}" stroke-width="2.5" d="M{S(P0)} A{rr*u:.1f} {rr*u:.1f} 0 {lg} 0 {S(P1)}"/>')
                if t:
                    Pm = angpos[i]
                    late += self._lab(t, X(Pm[0]), Y(Pm[1]), lpx or self.lpx, tcol or col)
            elif k == "line":
                A, B, col, w, dash, arr = d
                ds = f' stroke-dasharray="{dash}"' if dash else ""
                A2, B2 = A, B
                L = math.dist(A, B) * u
                if arr in ("end", "both") and L > 20:
                    B2 = lerp(A, B, (L - 14) / L)
                if arr == "both" and L > 20:
                    A2 = lerp(A, B, 14 / L)
                b += f'<path fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"{ds} d="M{S(A2)} L{S(B2)}"/>'
                for P0, P1 in ([(A, B)] if arr == "end" else [(A, B), (B, A)] if arr == "both" else []):
                    g = direc(P0, P1)
                    H1, H2 = pol(P1, 18 / u, g + 180 - 22), pol(P1, 18 / u, g + 180 + 22)
                    b += f'<path fill="{col}" d="M{S(P1)} L{S(H1)} L{S(H2)}Z"/>'

            elif k == "tick":
                A, B, n, col = d
                M = lerp(A, B, 0.5)
                g = direc(A, B)
                for i in range(n):
                    off = (i - (n - 1) / 2) * 7 / u
                    C = pol(M, off, g)
                    P1, P2 = pol(C, 10 / u, g + 90), pol(C, 10 / u, g - 90)
                    b += f'<path fill="none" stroke="{col}" stroke-width="2.5" d="M{S(P1)} L{S(P2)}"/>'
            elif k == "par":
                A, B, n, col, t = d
                M = lerp(A, B, t)
                g = direc(A, B)
                for i in range(n):
                    C = pol(M, (i - (n - 1) / 2) * 12 / u, g)
                    P1, P2 = pol(C, -9 / u, g + 35), pol(C, -9 / u, g - 35)
                    P1 = pol(C, 12 / u, g + 180 - 35)
                    P2 = pol(C, 12 / u, g + 180 + 35)
                    b += f'<path fill="none" stroke="{col}" stroke-width="2.5" d="M{S(P1)} L{S(C)} L{S(P2)}"/>'
            elif k == "dot":
                P, col = d
                late += f'<circle cx="{X(P[0]):.1f}" cy="{Y(P[1]):.1f}" r="5.5" fill="{col}"/>'
        for tex, x, y in plabs:
            late += self._lab(tex, X(x), Y(y), self.lpx, DARK)
        for tex, x, y, dx, dy, px, col in labs:
            late += self._lab(tex, X(x) + dx, Y(y) + dy, px, col)
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
                f'aria-label="{texsvg.esc_attr(aria)}" style="width:{W}px;height:{H}px;flex-shrink:0">' + b + late + "</svg>")

    def _labsize(self, tex, px):
        rd = render(tex)
        return rd["w"] * px * SC / 10, rd["h"] * px * SC / 10

    def _segs(self, u):
        """Çizimdeki tüm çizgi, yay ve işaretlerin piksel (y yukarı) parçaları."""
        segs = []
        for k, d in self.ops:
            if k == "line":
                segs.append((d[0], d[1]))
            elif k == "poly" and d[2]:
                Q = d[0]
                segs += list(zip(Q, Q[1:] + Q[:1]))
            elif k in ("circ",) and d[3] and d[3] != "none":
                pts = _arcpts(d[0], d[1], 0, 360, 24)
                segs += list(zip(pts, pts[1:]))
            elif k == "arcw" and d[4]:
                pts = _arcpts(d[0], d[1], d[2], d[3])
                segs += list(zip(pts, pts[1:]))
            elif k == "ang":
                V, A, B, t, r, col, right, fill, lr, n, tcol, lpx = d
                a0, a1 = direc(V, A), direc(V, B)
                if a1 < a0:
                    a1 += 360
                for i in range(n):
                    pts = _arcpts(V, (r + 7 * i) / u, a0, a1, 8)
                    segs += list(zip(pts, pts[1:]))
            elif k == "tick":
                A, B, n, col = d
                M_ = lerp(A, B, 0.5)
                g = direc(A, B)
                segs.append((pol(M_, 12 / u, g + 90), pol(M_, 12 / u, g - 90)))
            elif k == "par":
                A, B, n, col, t = d
                M_ = lerp(A, B, t)
                segs.append((pol(M_, 12 / u, direc(A, B)), pol(M_, 12 / u, direc(A, B) + 180)))
        return [((P[0] * u, P[1] * u), (Q[0] * u, Q[1] * u)) for P, Q in segs]

    def _place(self, u, labs=None):
        """Nokta ve açı etiketlerini çizgilerle ve birbirleriyle çakışmayacak yerlere koyar (dünya koordinatı)."""
        labs = self.labs if labs is None else labs
        segs = self._segs(u)
        dots = [(d[0][0] * u, d[0][1] * u) for k, d in self.ops if k == "dot"]
        boxes = []
        for tex, x, y, dx, dy, px, col in labs:
            w, h = self._labsize(tex, px)
            cx, cy = x * u + dx, y * u - dy
            boxes.append((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))

        def score(cx, cy, w, h, pen):
            m = 4
            x0, y0, x1, y1 = cx - w / 2 - m, cy - h / 2 - m, cx + w / 2 + m, cy + h / 2 + m
            sc = pen
            for P, Q in segs:
                sc += 3 * _seg_in_rect(P, Q, x0, y0, x1, y1)
            for D in dots:
                if x0 - 5 < D[0] < x1 + 5 and y0 - 5 < D[1] < y1 + 5:
                    sc += 60
            bx = (x0, y0, x1, y1)
            for b in boxes:
                sc += _ov(bx, b) * 0.8
            return sc

        cen = (sum(p[0] for p in self.P.values()) / max(len(self.P), 1),
               sum(p[1] for p in self.P.values()) / max(len(self.P), 1))
        plabs = []
        for k, d in self.ops:
            if k != "plab":
                continue
            name, pos, dd, tex = d
            P = self.P[name]
            tex = tex or r"\mathrm{%s}" % name
            if pos is None:
                pos = direc(cen, P) if math.dist(cen, P) > 1e-6 else 90
            w, h = self._labsize(tex, self.lpx)
            best = None
            for kk in (0, 20, -20, 40, -40, 60, -60, 90, -90, 120, -120, 150, -150, 180):
                for f in (1.0, 1.35):
                    r = dd * f + (0 if f == 1 else 4)
                    cx, cy = P[0] * u + r * math.cos(math.radians(pos + kk)), P[1] * u + r * math.sin(math.radians(pos + kk))
                    sc = score(cx, cy, w, h, abs(kk) * 0.12 + (6 if f > 1 else 0))
                    if best is None or sc < best[0]:
                        best = (sc, cx, cy)
            _, cx, cy = best
            boxes.append((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
            plabs.append((tex, cx / u, cy / u))
        verts = list({d[0] for k, d in self.ops if k == "ang"} | set(self.P.values()))
        angpos = {}
        for i, (k, d) in enumerate(self.ops):
            if k != "ang" or not d[3]:
                continue
            V, A, B, t, r, col, right, fill, lr, n, tcol, lpx = d
            px = lpx or self.lpx
            a0, a1 = direc(V, A), direc(V, B)
            if a1 < a0:
                a1 += 360
            m = (a0 + a1) / 2
            span = a1 - a0
            rr0 = _lrad(t, r, px, lr)
            w, h = self._labsize(t, px)
            best = None
            for dr in (0, 6, 12, 20, 30):
                for da in (0, 6, -6, 12, -12):
                    if abs(da) > span / 2 - 2 and da != 0:
                        continue
                    rr = rr0 + dr
                    cx, cy = V[0] * u + rr * math.cos(math.radians(m + da)), V[1] * u + rr * math.sin(math.radians(m + da))
                    pen = dr * 0.6 + abs(da) * 0.6
                    # etiket kendi köşesine, başka bir köşeden daha yakın kalmalı
                    own = math.hypot(cx - V[0] * u, cy - V[1] * u)
                    for W_ in verts:
                        if W_ != V and math.hypot(cx - W_[0] * u, cy - W_[1] * u) < own:
                            pen += 80
                    sc = score(cx, cy, w, h, pen)
                    if best is None or sc < best[0]:
                        best = (sc, cx, cy)
            _, cx, cy = best
            boxes.append((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
            angpos[i] = (cx / u, cy / u)
        return plabs, angpos

    # ---- denetim
    def _fix_labels(self, u, aria, check=True):
        """Uzunluk ve serbest etiketleri (side, txt) çizgilerle, noktalarla ve birbirleriyle çakışmaya karşı denetler.
        side() etiketleri için önce başka yerler denenir (öbür yan, kenar boyunca kaydırma, biraz uzaklaştırma);
        txt() etiketleri küçük adımlarla itilir. Çözülemeyen çakışma, kısa parça ve doğru dışında kalan nokta
        UYARILAR'a yazılır; çizim yine üretilir (yayımlamayı durdurmaz)."""
        segs = self._segs(u)
        dots = [(d[0][0] * u, d[0][1] * u) for k, d in self.ops if k == "dot"]
        pts = [(P[0] * u, P[1] * u) for P in self.P.values()]
        m = 4

        def box(x, y, dx, dy, w, h):
            cx, cy = x * u + dx, y * u - dy
            return (cx - w / 2 - m, cy - h / 2 - m, cx + w / 2 + m, cy + h / 2 + m)

        def cost(b, others):
            c = 0.0
            for P, Q in segs:
                c += _seg_in_rect(P, Q, *b)
            for D in dots + pts:
                if b[0] - 3 < D[0] < b[2] + 3 and b[1] - 3 < D[1] < b[3] + 3:
                    c += 40
            for o in others:
                c += _ov(b, o) * 0.5
            return c

        out = list(self.labs)
        placed = []
        for i, (tex, x, y, dx, dy, px, col) in enumerate(self.labs):
            w, h = self._labsize(tex, px)
            b0 = box(x, y, dx, dy, w, h)
            best = (cost(b0, placed), dx, dy)
            if best[0] > 0.5:
                cands = []
                if i in self._side:
                    A, B, d, n = self._side[i]
                    for sgn in (1, -1):
                        nn = (n[0] * sgn, n[1] * sgn)
                        for t in (0.5, 0.38, 0.62, 0.26, 0.74):
                            for extra in (0, 8, 16):
                                Mx, My = lerp(A, B, t)
                                dist = d + extra + 0.5 * (abs(nn[0]) * w + abs(nn[1]) * h)
                                cands.append((Mx, My, nn[0] * dist, -nn[1] * dist,
                                              (sgn < 0) * 2 + abs(t - 0.5) * 6 + extra * 0.1))
                else:
                    for r_ in (6, 12, 20, 28):
                        for a in range(0, 360, 45):
                            cands.append((x, y, dx + r_ * math.cos(math.radians(a)), dy - r_ * math.sin(math.radians(a)),
                                          r_ * 0.15))
                pick = None
                for (xx, yy, ddx, ddy, pen) in cands:
                    c = cost(box(xx, yy, ddx, ddy, w, h), placed)
                    if pick is None or c + pen * 0.01 < pick[0] + pick[1] * 0.01:
                        pick = (c, pen, ddx, ddy, xx, yy)
                if pick and pick[0] < best[0]:
                    best = (pick[0], pick[2], pick[3])
                    _, _, dx, dy, x, y = pick
                    out[i] = (tex, x, y, dx, dy, px, col)
            kisa = False
            if i in self._side:
                A, B, d, n = self._side[i]
                L = math.dist(A, B) * u
                g = math.radians(direc(A, B))
                kisa = L < abs(math.cos(g)) * w + abs(math.sin(g)) * h + 8
            if best[0] > 0.5 or kisa:
                if i in self._metinde:
                    # ilk geri dönüş: bilgi soru metninde var, etiket şekilden kaldırılır
                    out[i] = None
                    if check:
                        uyari(f"{aria}: '{tex}' etiketi yer bulamadığı için şekilden kaldırıldı (bilgi soru metninde).")
                    continue
                if check and best[0] > 0.5:
                    uyari(f"{aria}: '{tex}' etiketi çizgiye ya da başka bir etikete değiyor. Bilgi soru metninde "
                          f"varsa metinde=True ile işaretleyin; yoksa şekli büyütün, oranı değiştirin ya da etiketi taşıyın.")
                elif check:
                    uyari(f"{aria}: '{tex}' etiketi kısa bir parçaya yazıldı, parçaya sığmıyor. Bilgi soru metninde "
                          f"varsa metinde=True ile işaretleyin; yoksa şekli büyütün ya da oranı değiştirin.")
            placed.append(box(x, y, dx, dy, w, h))
        if check:
            for name, a, b in self._on:
                P, A0, B0 = self.P[name], self._q(a), self._q(b)
                ok = False
                for k, dd in self.ops:
                    if k != "line":
                        continue
                    S0, S1 = dd[0], dd[1]
                    if _uzak(S0, A0, B0) > 1e-6 or _uzak(S1, A0, B0) > 1e-6:
                        continue
                    L2 = (S1[0] - S0[0]) ** 2 + (S1[1] - S0[1]) ** 2
                    if L2 < 1e-12:
                        continue
                    t = ((P[0] - S0[0]) * (S1[0] - S0[0]) + (P[1] - S0[1]) * (S1[1] - S0[1])) / L2
                    if -1e-6 <= t <= 1 + 1e-6 and _uzak(P, A0, B0) < 1e-6:
                        ok = True
                        break
                if not ok:
                    uyari(f"{aria}: {name} noktası {a}{b} doğrusu üzerinde çizilmiş bir parçada değil.")
        return [o for o in out if o is not None]

    def _lab(self, tex, cx, cy, px, col):
        return texsvg.lab(tex, cx, cy, px, col)

    def _bbox_px(self):
        import re
        self._olcum = True
        try:
            out = self.svg()
        finally:
            self._olcum = False
        W, H = map(float, re.search(r'width="([\d.]+)" height="([\d.]+)"', out).groups())
        return W - 2 * self.pad, H - 2 * self.pad
