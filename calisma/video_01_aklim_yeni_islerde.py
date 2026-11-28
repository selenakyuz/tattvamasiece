"""Hikaye 01 — "Aklım yeni işlerde"
Usta'nın gerçek fotoğrafları + klon_51 sesi (0-15 sn) + sesle eş zamanlı kelime kelime altyazı.
Çıktı: onizleme/video/01_aklim_yeni_islerde.mp4 (1080x1920, 30 fps, sesli)
"""
import os, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOTO = os.path.join(KOK, "materyal", "fotograflar")
SES = os.path.join(KOK, "materyal", "ses", "klon_51.mp3")
CIKTI_DIR = os.path.join(KOK, "onizleme", "video")
os.makedirs(CIKTI_DIR, exist_ok=True)
CIKTI = os.path.join(CIKTI_DIR, "01_aklim_yeni_islerde.mp4")

G, Y, FPS, SURE = 1080, 1920, 30, 15.0
KIRMIZI = (179, 0, 27)
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# ---------- çekimler: (foto, kırpma kutusu, başlangıç, bitiş, renk modu, hareket) ----------
# kırpmalar: üçüncü taraf logo/filigranlar ve baston kadraj dışında kalır
CEKIMLER = [
    ("F04_roportaj_kare_isaret.jpg", (130, 0, 386, 455), 0.00, 3.60, "sb",   ("in", 0.55, 0.40)),
    ("F05_celik_eldiven_et.jpg",     (60, 0, 420, 641),  3.60, 7.40, "renk", ("pan", 0.35, 0.65)),
    ("F03_tv_kare_usta_kasap.jpg",   (100, 0, 380, 498), 7.40, 12.90, "gecis", ("in", 0.5, 0.36)),
    ("F02_AI_erzincan_arkadan.webp", (120, 0, 823, 1250), 12.90, SURE, "renk", ("out", 0.5, 0.45)),
]
RENK_GECIS = 11.12  # "İşte o zaman gözüm parlar" — siyah-beyazdan renge geçiş

# ---------- altyazı: ses kaydındaki zamanlarla (faster-whisper kelime zamanları) ----------
SATIRLAR = [
    (0.00, 1.44, "Daha yapacak çok işim var.", {"çok", "işim", "var."}),
    (1.90, 3.36, "Bana ne başardığımı soruyorlar.", set()),
    (3.70, 4.22, "Anlatıyorum.", set()),
    (4.72, 6.04, "Nereden başladığımı soruyorlar.", set()),
    (6.32, 7.12, "Onu da anlatıyorum.", set()),
    (7.54, 8.84, "Ama bir şey daha sorun bana:", set()),
    (9.24, 10.64, "Şimdi ne yapacaksın usta?", {"Şimdi", "ne", "yapacaksın", "usta?"}),
    (11.12, 12.70, "İşte o zaman gözüm parlar.", {"gözüm", "parlar."}),
    (13.00, 15.00, "Çünkü benim aklım yeni işlerde.", {"yeni", "işlerde."}),
]


def ton(im, mod):
    im = ImageEnhance.Contrast(im).enhance(1.08)
    sb = ImageOps.grayscale(im).convert("RGB")
    sb = ImageEnhance.Contrast(sb).enhance(1.18)
    # hafif soğuk-nötr renk
    r, g, b = im.split()
    renk = Image.merge("RGB", (r.point(lambda v: v * 0.96), g, b.point(lambda v: min(255, v * 1.04))))
    renk = ImageEnhance.Color(renk).enhance(0.92)
    return sb, renk


def hazirla(foto, kutu):
    im = Image.open(os.path.join(FOTO, foto)).convert("RGB").crop(kutu)
    # 9:16 kaplama, %18 pay bırakarak (hareket için)
    w, h = im.size
    hedef = G / Y
    if w / h > hedef:
        nw = int(h * hedef); x0 = (w - nw) // 2; im = im.crop((x0, 0, x0 + nw, h))
    else:
        nh = int(w / hedef); y0 = (h - nh) // 2; im = im.crop((0, y0, w, y0 + nh))
    BW, BH = int(G * 1.18), int(Y * 1.18)
    im = im.resize((BW, BH), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=3, percent=90, threshold=2))
    return ton(im, None)


def kare_al(kaynak, p, hareket):
    tip, cx, cy = hareket
    BW, BH = kaynak.size
    e = 0.5 - 0.5 * math.cos(math.pi * p)  # yumuşak
    if tip == "in":
        olcek = 1.0 - 0.10 * e
    elif tip == "out":
        olcek = 0.86 + 0.14 * e
    else:
        olcek = 0.9
    cw, ch = BW * olcek, BH * olcek
    if tip == "pan":
        ccx = BW * (0.42 + 0.16 * e); ccy = BH * cy
    else:
        ccx = BW * cx; ccy = BH * cy
    x0 = max(0, min(BW - cw, ccx - cw / 2)); y0 = max(0, min(BH - ch, ccy - ch / 2))
    return kaynak.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((G, Y), Image.BILINEAR)


# ---------- vinyet ve alt karartma (bir kere hesapla) ----------
yy, xx = np.mgrid[0:Y, 0:G]
d = np.sqrt(((xx - G / 2) / (G * 0.75)) ** 2 + ((yy - Y / 2) / (Y * 0.75)) ** 2)
VINYET = np.clip(1.0 - 0.35 * d ** 2, 0.55, 1.0)[..., None]
ALT = np.clip((yy - Y * 0.52) / (Y * 0.40), 0, 1)[..., None] * 0.70
CARPAN = (VINYET * (1 - ALT)).astype(np.float32)
RNG = np.random.default_rng(7)

FO = ImageFont.truetype(FONT, 76)
FO_BUYUK = ImageFont.truetype(FONT, 104)


def satir_kir(kelimeler, fo, d, maks=G - 160):
    satirlar, cur = [], []
    for k in kelimeler:
        deneme = " ".join(cur + [k])
        if cur and d.textlength(deneme, font=fo) > maks:
            satirlar.append(cur); cur = [k]
        else:
            cur.append(k)
    if cur: satirlar.append(cur)
    return satirlar


def altyazi(im, t):
    d = ImageDraw.Draw(im)
    aktif = None
    for s in SATIRLAR:
        if s[0] - 0.15 <= t <= s[1] + 0.35:
            aktif = s
    if t >= 13.0:
        aktif = SATIRLAR[-1]
    if not aktif:
        return im
    bas, bit, metin, vurgu = aktif
    son = aktif is SATIRLAR[-1]
    fo = FO_BUYUK if son else FO
    kel = metin.split()
    adim = (bit - bas) / max(1, len(kel)) if not son else (14.62 - bas) / len(kel)
    satirlar = satir_kir(kel, fo, d)
    lh = int(fo.size * 1.28)
    y = int(Y * 0.70) - (len(satirlar) * lh) // 2 + (0 if not son else -40)
    i = 0
    for sat in satirlar:
        x = 80
        for k in sat:
            gorun = t >= bas + i * adim - 0.05
            if gorun:
                p = min(1.0, (t - (bas + i * adim)) / 0.18)
                dy = int((1 - p) * 18)
                w = d.textlength(k, font=fo)
                if k in vurgu:
                    d.rectangle([x - 10, y - 4 + dy, x + w + 10, y + fo.size * 1.12 + dy], fill=KIRMIZI)
                # ince gölge
                d.text((x + 3, y + 3 + dy), k, font=fo, fill=(0, 0, 0))
                d.text((x, y + dy), k, font=fo, fill=(255, 255, 255))
            x += d.textlength(k + " ", font=fo)
            i += 1
        y += lh
    return im


def main():
    kaynaklar = [hazirla(f, k) for f, k, *_ in CEKIMLER]
    ff = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{G}x{Y}", "-r", str(FPS), "-i", "-",
        "-ss", "0", "-t", str(SURE), "-i", SES,
        "-filter_complex", f"[1:a]afade=t=out:st={SURE-0.4}:d=0.4,apad[a]",
        "-map", "0:v", "-map", "[a]", "-shortest",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", CIKTI,
    ], stdin=subprocess.PIPE)
    N = int(SURE * FPS)
    for n in range(N):
        t = n / FPS
        idx = max(i for i, c in enumerate(CEKIMLER) if t >= c[2])
        foto, kutu, bas, bit, mod, hareket = CEKIMLER[idx]
        sb, renk = kaynaklar[idx]
        p = (t - bas) / (bit - bas)
        if mod == "sb":
            kare = kare_al(sb, p, hareket)
        elif mod == "renk":
            kare = kare_al(renk, p, hareket)
        else:  # siyah-beyazdan renge, "gözüm parlar" anında
            a = np.clip((t - RENK_GECIS) / 0.35, 0, 1)
            k1, k2 = kare_al(sb, p, hareket), kare_al(renk, p, hareket)
            kare = Image.blend(k1, k2, float(a))
        arr = np.asarray(kare).astype(np.float32) * CARPAN
        arr += RNG.normal(0, 5, (Y // 2, G // 2, 1)).repeat(2, 0).repeat(2, 1)  # film greni
        # çekim geçişlerinde kısa beyaz parlama
        for c in CEKIMLER[1:]:
            dt = t - c[2]
            if 0 <= dt < 0.12:
                arr = arr + (255 - arr) * (1 - dt / 0.12) * 0.55
        if abs(t - RENK_GECIS) < 0.10:
            arr = arr + (255 - arr) * 0.35
        kare = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
        kare = altyazi(kare, t)
        ff.stdin.write(kare.tobytes())
    ff.stdin.close(); ff.wait()
    print("tamam", CIKTI)


if __name__ == "__main__":
    main()
