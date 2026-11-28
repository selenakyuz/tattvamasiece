"""Hikaye 02 — "Sessiz sabah"
Yazısız, konuşmasız bir sinema anı. Tek malzeme: gemini_A_15sn.mp4.

Kurgu (çıkış saniyesi → kaynak saniyesi):
  0.00-0.40  siyah; kepenk sesi görüntüden önce başlar (J-kesme)
  0.40-2.43  KEPENK   kaynak 0.45-2.48, siyah-beyaz, 1.0x, ses senkron
  2.43-4.57  ŞAPKA    kaynak 2.92-4.70, siyah-beyaz, ~0.83x, yavaş itme
  4.57-5.48  TEZGAH   kaynak 5.00-5.55, 0.6x; ilk çelik sürtme sesiyle siyah-beyazdan renge açılır
  5.48-6.21  ELLER    kaynak 5.55-5.98, 0.6x, bıçak-masat yakın plan
  6.21-7.00  BİLEME   kaynak 7.99-8.78, 1.0x, yalnız üst kadraj (gömülü yazı y>=940, kadraj dışı)
  7.00-10.60 BAKIŞ    kaynak 11.35-14.23, 0.8x, yalnız üst kadraj, ağız kapalı
  10.60-     siyah; son "şıng" ve sessizlik, küçük çizgi fötr ikonu

Gömülü yazı kaynakta 6.04-14.29 sn arasında, y=952-1053 bandında. O aralıktan alınan her
karede kırpma kutusunun alt kenarı y<=932.
Ses: yalnız gemini_A'nın konuşma olmayan bölümleri (kepenk 0.05-5.99, bileme 7.99-8.985,
dükkan ortamı 11.40-15.00, dolgu 8.50-8.76). Konuşma (6.1-7.9, 9.0-11.2) hiç kullanılmaz.
"""
import os, subprocess, threading
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEO = os.path.join(KOK, "materyal", "eski_videolar", "gemini_A_15sn.mp4")
CIKTI = os.path.join(KOK, "onizleme", "video", "02_sessiz_sabah.mp4")
G, Y, FPS = 1080, 1920, 30
SW, SH, SFPS = 720, 1280, 24          # kaynak
IFPS = 60                              # ara kare üretimi (minterpolate) hızı
SURE = 11.90
SR = 48000
YAZI_SINIRI = 932                      # gömülü yazının üst sınırı (952) - pay

AKSAN = np.array([0xB3, 0x00, 0x1B], np.float32) / 255

# ---------------------------------------------------------------- planlar
# kutu: (merkez_x, merkez_y, yukseklik) başta ve sonda; genişlik = yükseklik*9/16
PLANLAR = [
    dict(ad="kepenk", c0=0.40, c1=2.43, k0=0.45, hiz=1.0,
         bas=(360, 640, 1280), son=(360, 610, 1190), renk=(0, 0)),
    dict(ad="sapka", c0=2.43, c1=4.57, k0=2.92, hiz=(4.70 - 2.92) / (4.57 - 2.43),
         bas=(380, 545, 1090), son=(392, 515, 960), renk=(0, 0)),
    dict(ad="tezgah", c0=4.57, c1=5.48, k0=5.00, hiz=0.6,
         bas=(360, 640, 1280), son=(360, 655, 1200), renk="acilis"),
    dict(ad="eller", c0=5.48, c1=6.21, k0=5.546, hiz=0.6,
         bas=(352, 800, 720), son=(348, 790, 670), renk=(1, 1)),
    dict(ad="bileme", c0=6.21, c1=7.00, k0=7.99, hiz=1.0,
         bas=(360, 32 + 900 / 2, 900), son=(360, 52 + 880 / 2, 880), renk=(1, 1), ust=True),
    dict(ad="bakis", c0=7.00, c1=10.60, k0=11.35, hiz=0.8,
         bas=(360, 6 + 926 / 2, 926), son=(360, 6 + 862 / 2, 862), renk=(1, 1), ust=True),
]
RENK_ACILIS = (5.18, 5.48)   # çıkış zamanı: ilk sürtme sesi boyunca renge geçiş
IKON = (10.95, 11.35)        # ikon belirme aralığı


def kaynak_araligi(p):
    k1 = p["k0"] + (p["c1"] - p["c0"]) * p["hiz"]
    return p["k0"], k1


# ---------------------------------------------------------------- ara kare üretimi
def ara_kareler(k0, k1):
    """[k0,k1] aralığını 60 fps'e hareket telafili ara karelerle çıkarır."""
    n0 = max(0, int(np.floor(k0 * SFPS)) - 3)
    n1 = min(359, int(np.ceil(k1 * SFPS)) + 3)
    vf = (f"trim=start_frame={n0}:end_frame={n1 + 1},setpts=PTS-STARTPTS,"
          f"minterpolate=fps={IFPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1")
    out = subprocess.run(["ffmpeg", "-v", "error", "-i", VIDEO, "-an", "-vf", vf,
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                         capture_output=True, check=True).stdout
    kar = np.frombuffer(out, np.uint8).reshape(-1, SH, SW, 3)
    return n0 / SFPS, kar


KAYNAK = [None] * len(PLANLAR)


def _isci(i):
    KAYNAK[i] = ara_kareler(*kaynak_araligi(PLANLAR[i]))


iplikler = [threading.Thread(target=_isci, args=(i,)) for i in range(len(PLANLAR))]
for t in iplikler: t.start()
for t in iplikler: t.join()


# ---------------------------------------------------------------- renk ve doku
W_LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)
yy, xx = np.mgrid[0:Y, 0:G].astype(np.float32)
_r2 = ((xx - G / 2) / (G * 0.62)) ** 2 + ((yy - Y * 0.46) / (Y * 0.60)) ** 2
VINYET = np.clip(1 - 0.20 * _r2, 0.70, 1)[..., None].astype(np.float32)
RNG = np.random.default_rng(2)


def renklendir(a, oran):
    """oran 0: soğuk-nötr siyah-beyaz, 1: soğuk-nötr renk."""
    x = a.astype(np.float32) / 255
    lum = x @ W_LUM
    bw = lum[..., None] * np.array([0.985, 1.0, 1.02], np.float32)
    if oran > 0:
        c = x * np.array([0.93, 0.99, 1.09], np.float32)          # sıcak ışığı soğut
        lc = (c @ W_LUM)[..., None]
        c = lc + (c - lc) * 0.80                                   # hafif doygunluk düşür
        c = c + (1 - lc) ** 3 * np.array([-0.010, 0.002, 0.014], np.float32)  # gölgede soğuk
        x = bw + (c - bw) * oran
    else:
        x = bw
    x = np.clip(x, 0, 1)
    s = x * x * (3 - 2 * x)
    x = x * 0.78 + s * 0.22                                        # yumuşak S eğrisi
    x = x * VINYET
    x = x + RNG.normal(0, 0.0055, (Y, G, 1)).astype(np.float32)    # çok ince doku
    return np.clip(x * 255 + 0.5, 0, 255).astype(np.uint8)


def yumusak(p):
    p = min(max(p, 0.0), 1.0)
    return p * p * (3 - 2 * p)


def kutu(p, ilerleme):
    e = yumusak(ilerleme)
    cx, cy, h = [a + (b - a) * e for a, b in zip(p["bas"], p["son"])]
    w = h * 9 / 16
    x0 = min(max(cx - w / 2, 0), SW - w)
    y0 = min(max(cy - h / 2, 0), SH - h)
    if p.get("ust"):
        y0 = min(y0, YAZI_SINIRI - h)
        assert y0 + h <= YAZI_SINIRI + 1e-6
    return (x0, y0, x0 + w, y0 + h)


# ---------------------------------------------------------------- fötr ikonu
def ikon_katmani():
    """Referans sistemdeki çizgi fötr (sapkaCiz) — 4x çizip küçültülür."""
    K = 4
    g = 150 * K
    cx, cy = G * K / 2, Y * K / 2
    h = g * 0.60
    lw = int(round(g * 0.032))
    im = Image.new("L", (G * K, Y * K), 0)
    bant = Image.new("L", (G * K, Y * K), 0)
    d, db = ImageDraw.Draw(im), ImageDraw.Draw(bant)
    rx, ry = g * 0.50, g * 0.112
    by = cy + h * 0.30
    d.ellipse([cx - rx, by - ry, cx + rx, by + ry], outline=255, width=lw)

    def kuadratik(p0, p1, p2, n=60):
        t = np.linspace(0, 1, n)[:, None]
        pts = (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t ** 2 * np.array(p2)
        return [tuple(q) for q in pts]

    kubbe = [(cx - g * 0.275, by), (cx - g * 0.250, cy - h * 0.28)]
    kubbe += kuadratik((cx - g * 0.250, cy - h * 0.28), (cx, cy - h * 0.56), (cx + g * 0.250, cy - h * 0.28))
    kubbe += [(cx + g * 0.275, by)]
    d.line(kubbe, fill=255, width=lw, joint="curve")
    cukur = kuadratik((cx - g * 0.125, cy - h * 0.38), (cx, cy - h * 0.22), (cx + g * 0.125, cy - h * 0.38))
    d.line(cukur, fill=255, width=lw, joint="curve")
    for q in (kubbe[0], kubbe[-1], cukur[0], cukur[-1], kubbe[1]):
        d.ellipse([q[0] - lw / 2, q[1] - lw / 2, q[0] + lw / 2, q[1] + lw / 2], fill=255)
    db.line([(cx - g * 0.266, cy + h * 0.09), (cx + g * 0.266, cy + h * 0.09)], fill=255, width=int(lw * 1.6))
    im = np.asarray(im.resize((G, Y), Image.LANCZOS), np.float32) / 255
    bant = np.asarray(bant.resize((G, Y), Image.LANCZOS), np.float32) / 255
    return im[..., None], bant[..., None]


IKON_CIZGI, IKON_BANT = ikon_katmani()
BEYAZ = np.array([0.93, 0.93, 0.94], np.float32)


def son_kare(t):
    a = yumusak((t - IKON[0]) / (IKON[1] - IKON[0]))
    if a <= 0:
        return np.zeros((Y, G, 3), np.uint8)
    x = IKON_CIZGI * BEYAZ * a
    x = x * (1 - IKON_BANT * a) + IKON_BANT * a * AKSAN
    return np.clip(x * 255 + 0.5, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- görüntü akışı
yaz = subprocess.Popen([
    "ffmpeg", "-y", "-v", "error",
    "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{G}x{Y}", "-r", str(FPS), "-i", "-",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "slow",
    "-tune", "film", "-an", os.path.join(os.path.dirname(CIKTI), "_02_goruntu.mp4"),
], stdin=subprocess.PIPE)

KESKIN = ImageFilter.UnsharpMask(radius=1.8, percent=45, threshold=2)
toplam = int(round(SURE * FPS))
for n in range(toplam):
    t = (n + 0.5) / FPS
    plan = next((i for i, p in enumerate(PLANLAR) if p["c0"] <= t < p["c1"]), None)
    if plan is None:
        kare = son_kare(t) if t >= PLANLAR[-1]["c1"] else np.zeros((Y, G, 3), np.uint8)
        yaz.stdin.write(kare.tobytes())
        continue
    p = PLANLAR[plan]
    ks = p["k0"] + (t - p["c0"]) * p["hiz"]               # kaynak zamanı
    bas_t, kareler = KAYNAK[plan]
    idx = int(round((ks - bas_t) * IFPS))
    idx = min(max(idx, 0), len(kareler) - 1)
    # gömülü yazı güvenliği: yazının olduğu aralıktan alınan karede alt kenar sınırda mı
    ilerleme = (t - p["c0"]) / (p["c1"] - p["c0"])
    k = kutu(p, ilerleme)
    if 6.0 <= ks <= 14.32:
        assert k[3] <= YAZI_SINIRI + 1e-6, (p["ad"], ks, k)
    im = Image.fromarray(kareler[idx]).resize((G, Y), Image.LANCZOS, box=k).filter(KESKIN)
    if p["renk"] == "acilis":
        oran = yumusak((t - RENK_ACILIS[0]) / (RENK_ACILIS[1] - RENK_ACILIS[0]))
    else:
        oran = p["renk"][0]
    kare = renklendir(np.asarray(im), oran)
    if p["ad"] == "kepenk":                                 # karanlıktan açılış
        kare = (kare.astype(np.float32) * yumusak((t - 0.40) / 0.32)).astype(np.uint8)
    yaz.stdin.write(kare.tobytes())
yaz.stdin.close(); yaz.wait()

# ---------------------------------------------------------------- ses
ham = subprocess.run(["ffmpeg", "-v", "error", "-i", VIDEO, "-vn", "-ac", "2", "-ar", str(SR),
                      "-f", "f32le", "-"], capture_output=True, check=True).stdout
A = np.frombuffer(ham, np.float32).reshape(-1, 2)
ses = np.zeros((int(SURE * SR), 2), np.float32)


def yerlestir(k0, k1, c0, gir=0.01, cik=0.01, kazanc=1.0):
    parca = A[int(k0 * SR):int(k1 * SR)].copy() * kazanc
    n = len(parca)
    zarf = np.ones(n, np.float32)
    gi, ci = max(1, int(gir * SR)), max(1, int(cik * SR))
    zarf[:gi] *= np.linspace(0, 1, gi)
    zarf[-ci:] *= np.linspace(1, 0, ci)
    i0 = int(round(c0 * SR))
    i1 = min(i0 + n, len(ses))
    ses[i0:i1] += parca[:i1 - i0] * zarf[:i1 - i0, None]


# Konuşma: kaynakta 6.10-7.90, 9.00-11.25. Hiçbir parça bu aralıklara girmez.
YASAK = [(6.0, 7.985), (8.99, 11.38)]
PARCALAR = [
    # (kaynak başı, kaynak sonu, çıkış başı, giriş, çıkış)
    (0.05, 5.985, 0.00, 0.06, 0.04),    # kepenk + sokak sabahı + ilk sürtme + ilk tık
    (8.50, 8.76, 5.94, 0.04, 0.04),     # dolgu: tezgah oda tonu
    (7.99, 8.985, 6.21, 0.012, 0.025),  # bileme: tık, sürtme, çınlama, tık (görüntüyle senkron)
    (11.40, 15.00, 7.00, 0.12, 0.08),   # dükkan sabahı (kuş sesi, oda tonu)
    (8.00, 8.56, 10.58, 0.012, 0.12),   # son "şıng" siyah ekranda
]
for k0, k1, c0, gi, ci in PARCALAR:
    for y0, y1 in YASAK:
        assert k1 <= y0 or k0 >= y1, ("konuşma aralığı", k0, k1)
    yerlestir(k0, k1, c0, gi, ci)

tepe = np.abs(ses).max()
ses *= (10 ** (-1.5 / 20)) / tepe
gecici_ses = os.path.join(os.path.dirname(CIKTI), "_02_ses.wav")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                gecici_ses], input=ses.tobytes(), check=True)

# ---------------------------------------------------------------- birleştir
gecici_goruntu = os.path.join(os.path.dirname(CIKTI), "_02_goruntu.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", gecici_goruntu, "-i", gecici_ses,
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-t", f"{SURE:.3f}", "-movflags", "+faststart", CIKTI], check=True)
os.remove(gecici_goruntu); os.remove(gecici_ses)
print("tamam", toplam, "kare", CIKTI, f"ses kazanci {20*np.log10((10**(-1.5/20))/tepe):+.1f} dB")
