"""Hikaye 03 — "TEK KELİME"
Usta'nın klon sesi (klon_47): "Kimse sana sandalyeni getirmez. / Masaya oturacaksan sandalyeni
kendin çekeceksin. İstemeyi bilmeyen hakkını da bilmez."  ("bunu yaz" kesildi.)
Görüntü: Usta'nın fotoğrafları (fotograflar_4x: F05, F01, F04 kırpılmış, F03 kırpılmış) siyah-beyaz,
sert yakın planlar; her vurguda kare değişir (vuruş kurgusu), her karede hafif zoom-in.
Yazı: altyazı değil. Vurgulu anlarda TEK dev kelime çakar (beyaz ya da #B3001B), cümlenin tamamı yazılmaz.
Son kare: renk gelir, Usta'nın şapkalı yüzü (F05) ~1.3 sn kalır.
Çıktı: onizleme/video/03_tek_kelime.mp4 (1080x1920, 30 fps, H.264 yuv420p, AAC, faststart)
"""
import os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance, ImageFilter

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOTO = os.path.join(KOK, "materyal", "fotograflar_4x")
SES = os.path.join(KOK, "materyal", "ses", "klon_47.mp3")
CIKTI = os.path.join(KOK, "onizleme", "video", "03_tek_kelime.mp4")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

G, Y, FPS = 1080, 1920, 30
TOPLAM_KARE = 240                      # 8.0 sn
BEYAZ, KIRMIZI = (255, 255, 255), (179, 0, 27)

# ---------- ses: klon_47 içinden iki parça ----------
# A: "Kimse sana sandalyeni getirmez," (kaynak 12.12-14.06; ardından gelen "bunu yaz." KULLANILMAZ)
# B: "Masaya oturacaksan sandalyeni kendin çekeceksin. İstemeyi bilmeyen hakkını da bilmez." (14.90-20.10)
# Video zamanı: A için t = kaynak - 12.12 ; B için t = kaynak - 12.71 (iki cümle arası 0.4 sn nefes)
SES_A = (12.12, 14.06)
SES_B = (14.90, 20.10)
B_GECIKME = SES_B[0] - 12.71           # 2.19 sn

# ---------- fotoğraflar ve kırpmalar ----------
# Kırpma kutusu (x0, y0, genişlik); yükseklik = genişlik * 16/9.
# F04: sağdaki dikey filigran x 1610-1690 / y 195-645, alttaki başlık bandı y >= 1815  -> x <= 1600, y <= 1790
# F03: sol üst TV logosu x 80-390 / y 230-605, göğüsteki isim yazısı y >= 2020   -> x >= 400, y <= 2010
FOTOLAR = {
    "F05": "F05_celik_eldiven_et.png",
    "F01": "F01_atki_cay_masa.png",
    "F04": "F04_roportaj_kare_isaret.png",
    "F03": "F03_tv_kare_usta_kasap.png",
}
GUVENLI = {  # kırpmanın asla taşmayacağı dikdörtgen (x0, y0, x1, y1)
    "F04": (0, 0, 1600, 1790),
    "F03": (400, 0, 1660, 2010),
}

# ---------- kurgu: (başlangıç karesi, foto, kırpma, kelime, renk, kelime merkezi y) ----------
# Kesmeler kelime başlangıçlarına (kaynak kayıttaki enerji + transkript zamanları) kilitli.
CEKIMLER = [
    (0,   "F05", (600, 100, 720),  "KİMSE",      BEYAZ,   1380),  # Kimse (0.09)
    (20,  "F01", (340, 10, 660),   "SANDALYENİ", BEYAZ,   1420),  # sandalyeni (0.68)
    (35,  "F04", (760, 60, 840),   "GETİRMEZ",   KIRMIZI, 1400),  # getirmez (1.18)
    (58,  None,  None,             None,         None,    0),     # siyah: cümle arası
    (69,  "F03", (400, 0, 1130),   "MASAYA",     BEYAZ,   1380),  # Masaya (2.30)
    (82,  "F05", (690, 300, 600),  None,         None,    0),     # oturacaksan (2.75)
    (102, "F01", (440, 40, 520),   None,         None,    0),     # sandalyeni (3.42)
    (119, "F03", (430, 100, 760),  "KENDİN",     KIRMIZI, 1400),  # kendin (3.96)
    (131, "F05", (380, 60, 1150),  "ÇEK",        BEYAZ,   1290),  # çekeceksin (4.37)
    (157, "F01", (380, 30, 600),   "İSTE",       BEYAZ,   1360),  # İstemeyi (5.26)
    (172, "F03", (480, 300, 560),  None,         None,    0),     # bilmeyen (5.76)
    (186, "F04", (700, 40, 900),   "HAKKINI",    KIRMIZI, 1420),  # hakkını (6.22)
    (202, "F05R", (500, 110, 920), None,         None,    0),     # bilmez (6.75) -> RENK, son kare
]
ZOOM = 0.045            # her çekimde hafif zoom-in (çekim boyunca %4.5)
SON_ZOOM = 0.04
RENK_GECIS = 6          # son karede siyah-beyazdan renge 6 karede (0.2 sn)

# ---------- yardımcılar ----------
_kaynak = {}


def kaynak(ad):
    """Fotoğrafı bir kez yükle: siyah-beyaz (sert kontrast) ve renkli (soğuk-nötr) sürüm."""
    if ad in _kaynak:
        return _kaynak[ad]
    im = Image.open(os.path.join(FOTO, FOTOLAR[ad])).convert("RGB")
    a = np.asarray(im).astype(np.float32) / 255.0
    # siyah-beyaz: kırmızıyı biraz öne alan kanal karışımı, sert S-eğrisi
    l = a[..., 0] * 0.40 + a[..., 1] * 0.45 + a[..., 2] * 0.15
    l = np.clip((l - 0.5) * 1.32 + 0.5, 0, 1)
    l = l * l * (3 - 2 * l) * 0.35 + l * 0.65            # hafif S
    sb = Image.fromarray((l * 255).round().astype(np.uint8), "L")
    sb = sb.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    # renkli: soğuk-nötr, hafif doygunluk düşüşü
    r = np.clip(a * np.array([0.97, 1.0, 1.04]), 0, 1)
    renk = Image.fromarray((r * 255).round().astype(np.uint8), "RGB")
    renk = ImageEnhance.Color(renk).enhance(0.9)
    renk = ImageEnhance.Contrast(renk).enhance(1.08)
    _kaynak[ad] = (sb, renk)
    return _kaynak[ad]


def kutu(ad, kirp, p, zoom):
    """Kırpma kutusu, p (0..1) ilerlemesinde merkezden zoom-in uygulanmış hali (float)."""
    x0, y0, w = kirp
    h = w * 16 / 9
    if ad in GUVENLI:
        gx0, gy0, gx1, gy1 = GUVENLI[ad]
        assert x0 >= gx0 and y0 >= gy0 and x0 + w <= gx1 and y0 + h <= gy1, (ad, kirp)
    e = 1 - (1 - p) ** 1.6                                # hızlı başla, yumuşak bit
    s = 1 - zoom * e
    cx, cy = x0 + w / 2, y0 + h / 2
    return (cx - w * s / 2, cy - h * s / 2, cx + w * s / 2, cy + h * s / 2)


_kelime = {}


def kelime_maskesi(k):
    """Dev tipografi: DejaVu Sans Bold, dikeyde 2.2 kat uzatılmış (yoğun poster harfi),
    genişliği ekranı doldurur, yüksekliği ekranın en fazla ~%42'si."""
    if k in _kelime:
        return _kelime[k]
    f = ImageFont.truetype(FONT, 700)
    b = f.getbbox(k)
    im = Image.new("L", (b[2] - b[0] + 80, b[3] - b[1] + 80), 0)
    ImageDraw.Draw(im).text((40 - b[0], 40 - b[1]), k, font=f, fill=255)
    im = im.crop(im.getbbox())
    w, h = im.size
    sx = 1010 / w
    sy = sx * 2.2
    if h * sy > 800:
        k2 = 800 / (h * sy)
        sx *= k2; sy *= k2
    m = np.asarray(im.resize((round(w * sx), round(h * sy)), Image.LANCZOS)).astype(np.float32) / 255
    _kelime[k] = m
    return m


def yapistir(rgb, m, renk, cy, olcek):
    if olcek != 1.0:
        h, w = m.shape
        m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize(
            (round(w * olcek), round(h * olcek)), Image.LANCZOS)).astype(np.float32) / 255
    h, w = m.shape
    x0, y0 = (G - w) // 2, int(round(cy - h / 2))
    # ekran dışına taşan kısmı kes
    mx0, my0 = max(0, -x0), max(0, -y0)
    mx1, my1 = w - max(0, x0 + w - G), h - max(0, y0 + h - Y)
    m = m[my0:my1, mx0:mx1]
    X0, Y0 = x0 + mx0, y0 + my0
    bol = rgb[Y0:Y0 + m.shape[0], X0:X0 + m.shape[1]]
    bol[:] = bol * (1 - m[..., None]) + np.array(renk, np.float32) * m[..., None]


yy = np.mgrid[0:Y, 0:G][0].astype(np.float32)
xx = np.mgrid[0:Y, 0:G][1].astype(np.float32)
# beyaz kelimeler için alt yarıyı karart (okunurluk); kırmızılar açık/orta tonun üstünde kalır
ALT_KARART = (1 - 0.50 * np.clip((yy - Y * 0.46) / (Y * 0.20), 0, 1))[..., None]
ALT_KIRMIZI = (1 - 0.12 * np.clip((yy - Y * 0.50) / (Y * 0.25), 0, 1))[..., None]
VINYET = (1 - 0.28 * np.clip(((xx - G / 2) / (G * 0.62)) ** 2 + ((yy - Y / 2) / (Y * 0.62)) ** 2, 0, 1))[..., None]


def kare_uret(n):
    # hangi çekim?
    i = max(j for j, c in enumerate(CEKIMLER) if c[0] <= n)
    bas, ad, kirp, kel, renk, cy = CEKIMLER[i]
    son = CEKIMLER[i + 1][0] if i + 1 < len(CEKIMLER) else TOPLAM_KARE
    yerel = n - bas
    p = yerel / max(1, son - bas - 1)

    if ad is None:
        return np.zeros((Y, G, 3), np.uint8)

    if ad == "F05R":  # son kare: renk gelir
        sb, rk = kaynak("F05")
        bx = kutu("F05", kirp, p, SON_ZOOM)
        s = np.asarray(sb.resize((G, Y), Image.LANCZOS, box=bx)).astype(np.float32)
        r = np.asarray(rk.resize((G, Y), Image.LANCZOS, box=bx)).astype(np.float32)
        a = min(1.0, yerel / RENK_GECIS)
        a = a * a * (3 - 2 * a)
        rgb = s[..., None] * (1 - a) + r * a
        rgb *= VINYET ** 0.6
        return np.clip(rgb, 0, 255).astype(np.uint8)

    sb, _ = kaynak(ad)
    bx = kutu(ad, kirp, p, ZOOM)
    l = np.asarray(sb.resize((G, Y), Image.LANCZOS, box=bx)).astype(np.float32)
    # vuruş: çekimin ilk karesinde kısa parlama, 2. karede söner
    vurus = {0: 1.10, 1: 1.04}.get(yerel, 1.0)
    rgb = np.repeat(l[..., None], 3, 2) * VINYET * vurus
    if kel is not None:
        rgb *= ALT_KARART if renk == BEYAZ else ALT_KIRMIZI
        olcek = {0: 1.12, 1: 1.035}.get(yerel, 1.0)   # kelime çakar: büyük gelir, oturur
        yapistir(rgb, kelime_maskesi(kel), renk, cy, olcek)
    return np.clip(rgb, 0, 255).astype(np.uint8)


def main():
    os.makedirs(os.path.dirname(CIKTI), exist_ok=True)
    sure = TOPLAM_KARE / FPS
    a0, a1 = SES_A
    b0, b1 = SES_B
    filtre = (
        f"[1:a]atrim={a0}:{a1},asetpts=PTS-STARTPTS,afade=t=out:st={a1 - a0 - 0.03}:d=0.03[a];"
        f"[1:a]atrim={b0}:{b1},asetpts=PTS-STARTPTS,adelay={int(B_GECIKME * 1000)}:all=1[b];"
        f"[a][b]amix=inputs=2:duration=longest:normalize=0,volume=4dB,"
        f"alimiter=limit=0.89:level=disabled,apad,atrim=0:{sure}[ses]"
    )
    yaz = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{G}x{Y}", "-r", str(FPS), "-i", "-",
        "-i", SES,
        "-filter_complex", filtre,
        "-map", "0:v", "-map", "[ses]", "-t", f"{sure}",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "slow",
        "-profile:v", "high", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart", CIKTI,
    ], stdin=subprocess.PIPE)
    for n in range(TOPLAM_KARE):
        yaz.stdin.write(kare_uret(n).tobytes())
    yaz.stdin.close()
    yaz.wait()
    print("tamam", TOPLAM_KARE, "kare", CIKTI)


if __name__ == "__main__":
    main()
