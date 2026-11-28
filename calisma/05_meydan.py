"""Hikaye 05 — MEYDAN OKUMA (takipçiyle etkileşim)
Usta klon sesiyle takipçiye soru sorar, meydan okur; son 4 sn'de Instagram anket/emoji
kaydırıcı çıkartması için ekranın alt-ortasında boş, sakin bir alan bırakılır
(çıkartma videoya ÇİZİLMEZ, kullanıcı Instagram'da ekler).

Ses  : materyal/ses/klon_48.mp3 — iki parça, transkript.json kelime zamanlarıyla:
       A) "Kaybetmekten mi korkuyorsun?"                      (kaynak ~1.90-3.33 sn)
       B) "Cesaret yanlış yapmayacağına inanmak değildir.
           Yanlıştan sonra da karar verebilmektir."          (kaynak ~22.54-27.58 sn)
       Kesim noktaları kelime sınırından dışarı doğru ilk sessiz pencereye (< -70 dB)
       kadar genişletilir; aradaki fazla (kayıp/karar/mahkum vb.) atılır.
Görüntü: F01 (soru, çay masası) -> F05 (cevap + çıkartma alanı, çelik eldiven).
         Yavaş itme/kaydırma, soğuk-nötr ton.
Çıktı: onizleme/video/05_meydan.mp4 (1080x1920, 30 fps, H.264 yuv420p, AAC, 13.0 sn)

Kullanım: python3 calisma/05_meydan.py            -> videoyu üretir
          python3 calisma/05_meydan.py kare 1.5 9   -> yalnızca o anların PNG karelerini çıkarır
"""
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOTO = os.path.join(KOK, "materyal", "fotograflar_4x")
SES = os.path.join(KOK, "materyal", "ses", "klon_48.mp3")
TRANSKRIPT = os.path.join(KOK, "calisma", "transkript.json")
CIKTI_DIR = os.path.join(KOK, "onizleme", "video")
CIKTI = os.path.join(CIKTI_DIR, "05_meydan.mp4")

G, Y, FPS = 1080, 1920, 30
SURE = 13.0
SR = 44100
KIRMIZI = (179, 0, 27)          # #B3001B
KOYU = (10, 11, 13)
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"

# Instagram çıkartma alanı (alt-orta, ~700x260): boş bırakılır
ALAN = (190, 1345, 890, 1605)
ALAN_BAS = 9.0                  # alan görünür olmaya başlar (son 4 sn)

# ---------------------------------------------------------------- ses kurgusu
A_VIDEO = 0.50                  # "Kaybetmekten" bu anda başlar
B_VIDEO = 3.72                  # "Cesaret" bu anda başlar


def ses_oku():
    ham = subprocess.run(["ffmpeg", "-v", "error", "-i", SES, "-f", "f32le", "-ac", "1",
                          "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(ham, np.float32).copy()


def db(a, t):
    s = a[int(t * SR):int((t + 0.02) * SR)]
    return 20 * np.log10(np.sqrt(np.mean(s ** 2)) + 1e-9)


def sessize_genislet(a, bas, bit):
    """Kelime sınırlarından dışarı doğru ilk sessiz 20 ms pencereyi bul (+60 ms pay)."""
    t = bas
    while t > 0 and db(a, t - 0.02) > -70:
        t -= 0.01
    t0 = t - 0.06
    t = bit
    while t < len(a) / SR and db(a, t) > -70:
        t += 0.01
    t1 = t + 0.06
    return t0, t1


def kelimeler():
    seg = json.load(open(TRANSKRIPT, encoding="utf-8"))["klon_48.mp3"]
    w = [(s, e, k.strip()) for blok in seg for s, e, k in blok["w"]]
    # A: 3., 4., 5. kelime ("Kaybetmekten mi korkuyorsun?"); ilk "Kaybetmekten korkanlara." atılır
    A = [x for x in w if 1.8 <= x[0] < 3.3]
    B = [x for x in w if 22.5 <= x[0] < 27.6]
    assert [k for *_, k in A] == ["Kaybetmekten", "mi", "korkuyorsun?"], A
    assert B[0][2] == "Cesaret" and B[-1][2] == "verebilmektir.", B
    return A, B


A_KEL, B_KEL = kelimeler()
A_OFS = A_VIDEO - A_KEL[0][0]
B_OFS = B_VIDEO - B_KEL[0][0]
A_T = {k: s + A_OFS for s, e, k in A_KEL}          # video zamanında kelime başları
B_T = [(s + B_OFS, e + B_OFS, k) for s, e, k in B_KEL]


def bt(kelime, sira=0):
    return [s for s, e, k in B_T if k == kelime][sira]


def ses_kurgu():
    a = ses_oku()
    out = np.zeros(int(SURE * SR), np.float32)
    parcalar = []
    for kel, ofs in ((A_KEL, A_OFS), (B_KEL, B_OFS)):
        k0, k1 = sessize_genislet(a, kel[0][0], kel[-1][1])
        p = a[int(k0 * SR):int(k1 * SR)].copy()
        f = int(0.015 * SR)
        p[:f] *= np.linspace(0, 1, f); p[-f:] *= np.linspace(1, 0, f)
        i = int((k0 + ofs) * SR)
        out[i:i + len(p)] += p[:len(out) - i]
        parcalar.append((round(k0, 2), round(k1, 2), round(k0 + ofs, 2), round(k1 + ofs, 2)))
    # sabit kazanç: konuşma RMS ~ -18 dBFS, tepe <= -1.5 dBFS
    konusma = out[np.abs(out) > 1e-4]
    kazanc = 10 ** (-18 / 20) / (np.sqrt(np.mean(konusma ** 2)) + 1e-9)
    kazanc = min(kazanc, 10 ** (-1.5 / 20) / (np.abs(out).max() + 1e-9))
    out *= kazanc
    return out, parcalar


# ---------------------------------------------------------------- görüntü
def grade(im, doygunluk, serinlik, kontrast, parlaklik, turuncu_kis=0.0):
    a = np.asarray(im).astype(np.float32) / 255.0
    lum = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])[..., None]
    sat = np.full(lum.shape, doygunluk, np.float32)
    if turuncu_kis:
        # turuncu duvarı ayrıca söndür (kırmızı atkı daha az etkilenir)
        r, g, b = a[..., 0], a[..., 1], a[..., 2]
        turuncu = np.clip((g - b) * 3.0, 0, 1) * np.clip((r - g) * 3.0, 0, 1)
        sat = sat * (1 - turuncu_kis * turuncu[..., None])
    a = lum + (a - lum) * sat
    a = (a - 0.5) * kontrast + 0.5
    a *= parlaklik
    a[..., 0] *= 1 - serinlik
    a[..., 2] *= 1 + serinlik
    a[..., 2] += serinlik * 0.25 * (1 - lum[..., 0])     # gölgelerde hafif soğukluk
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


def pedli(im, ust, alt, ust_sol=0, alt_sol=0, zemin=KOYU):
    """Fotoğrafı üstten/alttan koyu zemine yumuşakça eriterek genişletir."""
    w, h = im.size
    tuval = Image.new("RGB", (w, h + ust + alt), zemin)
    tuval.paste(im, (0, ust))
    a = np.asarray(tuval).astype(np.float32)
    z = np.array(zemin, np.float32)
    if ust_sol:
        m = np.linspace(0, 1, ust_sol)[:, None, None] ** 1.6
        a[ust:ust + ust_sol] = z + (a[ust:ust + ust_sol] - z) * m
    if alt_sol:
        m = np.linspace(1, 0, alt_sol)[:, None, None] ** 1.6
        a[ust + h - alt_sol:ust + h] = z + (a[ust + h - alt_sol:ust + h] - z) * m
    return Image.fromarray(a.astype(np.uint8))


def kaynaklar():
    # F01: çay masası, siyah fötr. Turuncu duvar soğuk-nötre çekilir.
    f01 = Image.open(os.path.join(FOTO, "F01_atki_cay_masa.png")).convert("RGB")
    f01 = grade(f01, 0.42, 0.05, 1.10, 0.86, turuncu_kis=0.75)
    f01 = pedli(f01, 300, 300, ust_sol=230, alt_sol=200)
    # F05: siyah şapka, çelik eldiven. Üstte sade stüdyo fonu var; şapka IG üst çubuğundan
    # uzak dursun diye fon rengiyle üstten genişletilir.
    f05 = Image.open(os.path.join(FOTO, "F05_celik_eldiven_et.png")).convert("RGB")
    f05 = grade(f05, 0.72, 0.04, 1.06, 0.95)
    fon = tuple(int(v) for v in np.asarray(f05)[5:60, 20:-20].reshape(-1, 3).mean(0))
    f05 = pedli(f05, 260, 220, ust_sol=60, alt_sol=160, zemin=fon)
    return f01, f05


def yumusak(x):
    x = min(1.0, max(0.0, x))
    return 0.5 - 0.5 * math.cos(math.pi * x)


def yavaslayan(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 2.2


KESME = B_VIDEO - 0.22            # F01 -> F05 kesmesi, "Cesaret"ten hemen önce

# (kaynak, başlangıç, bitiş, odak_kaynak_bas, odak_kaynak_bit, odak_cikti, ölçek_bas, ölçek_bit, eğri)
# ölçek = 1 çıktı pikseline düşen kaynak piksel; küçüldükçe itme (zoom-in)
CEKIMLER = [
    ("f01", 0.0, KESME, (700, 550), (690, 545), (540, 480), 0.86, 0.86 / 1.07, yumusak),
    ("f05", KESME, SURE, (900, 874), (944, 874), (540, 551), 1.44, 1.44 / 1.065, yavaslayan),
]


def cekim_kare(src, c, t):
    ad, t0, t1, fb, fs, (ox, oy), k0, k1, egri = c
    p = egri((t - t0) / (t1 - t0))
    k = k0 + (k1 - k0) * p
    fx = fb[0] + (fs[0] - fb[0]) * p
    fy = fb[1] + (fs[1] - fb[1]) * p
    return src.transform((G, Y), Image.AFFINE, (k, 0, fx - ox * k, 0, k, fy - oy * k),
                         resample=Image.BICUBIC, fillcolor=KOYU)


# perde/karartma çarpanları (bir kez)
yy, xx = np.mgrid[0:Y, 0:G].astype(np.float32)
_d = np.sqrt(((xx - G / 2) / (G * 0.72)) ** 2 + ((yy - Y * 0.45) / (Y * 0.70)) ** 2)
VINYET = np.clip(1.0 - 0.42 * _d ** 2, 0.45, 1.0)
UST = 1 - 0.35 * np.clip(1 - yy / 260, 0, 1)                       # IG üst çubuğu için hafif
BANT1 = 1 - 0.52 * np.exp(-((yy - 1010) / 250) ** 2)                # soru yazısının arkası
BANT2 = 1 - 0.62 * np.clip((yy - 840) / 330, 0, 1) ** 1.2           # kapanış yazısı + alt


def _yumusak_kutu(v, a, b, kenar):
    u = np.clip((v - a) / kenar, 0, 1) * np.clip((b - v) / kenar, 0, 1)
    return u * u * (3 - 2 * u)


# kapanış yazısının arkasında yumuşak koyu perde (beyaz gömlek/papyon üstünde okunurluk)
PERDE2 = 1 - 0.62 * _yumusak_kutu(xx, 30, 1050, 170) * _yumusak_kutu(yy, 850, 1330, 110)
CARPAN1 = (VINYET * UST * BANT1)[..., None]
CARPAN2 = (VINYET * UST * BANT2 * PERDE2)[..., None]
# çıkartma alanı: alt bölge sakinleşir (bulanıklaşır + koyulaşır)
ALAN_MASKE = (np.clip((yy - 1250) / 140, 0, 1))[..., None]
ALAN_KOYU = 1 - 0.40 * ALAN_MASKE
RNG = np.random.default_rng(5)


# ---------------------------------------------------------------- yazı
def golgeli(metin, font, renk=(255, 255, 255), parcali=None, pad=40, golge=0.70):
    """Metni yumuşak gölgeli RGBA sprite olarak çizer. parcali: [(metin, renk), ...]"""
    parcali = parcali or [(metin, renk)]
    tum = "".join(m for m, _ in parcali)
    gecici = ImageDraw.Draw(Image.new("L", (1, 1)))
    x0, y0, x1, y1 = gecici.textbbox((0, 0), tum, font=font)
    w, h = x1 - x0 + 2 * pad, y1 - y0 + 2 * pad
    gol = Image.new("L", (w, h), 0)
    dg = ImageDraw.Draw(gol)
    dg.text((pad - x0, pad - y0 + 4), tum, font=font, fill=int(255 * golge))
    gol = gol.filter(ImageFilter.GaussianBlur(12))
    sp = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sp.putalpha(gol)
    d = ImageDraw.Draw(sp)
    x = pad - x0
    for m, r in parcali:
        d.text((x, pad - y0), m, font=font, fill=r + (255,))
        x += d.textlength(m, font=font)
    return sp, pad, (x1 - x0, y1 - y0), -y0


def yapistir(kare, sp, merkez_x, ust_y, opaklik=1.0, olcek=1.0):
    spr, pad, (tw, th), _ = sp
    if olcek != 1.0:
        spr = spr.resize((max(1, int(spr.width * olcek)), max(1, int(spr.height * olcek))), Image.BICUBIC)
    if opaklik < 1.0:
        a = np.asarray(spr.getchannel("A")).astype(np.float32) * opaklik
        spr = spr.copy(); spr.putalpha(Image.fromarray(a.astype(np.uint8)))
    x = int(round(merkez_x - spr.width / 2))
    y = int(round(ust_y + th / 2 - spr.height / 2))
    kare.alpha_composite(spr, (x, y))


F_SORU1 = ImageFont.truetype(SANS, 88)
F_SORU2 = ImageFont.truetype(SANS, 122)
F_K1 = ImageFont.truetype(SERIF, 64)
F_K2 = ImageFont.truetype(SERIF_B, 88)

_ol = ImageDraw.Draw(Image.new("L", (1, 1)))


def genislik(m, f):
    return _ol.textlength(m, font=f)


# --- soru: "Kaybetmekten mi / korkuyorsun?" — kelime kelime, sese oturur
S1_Y, S2_Y = 905, 1012
SORU = []
_bosluk = genislik(" ", F_SORU1)
_s1 = [("Kaybetmekten", A_T["Kaybetmekten"]), ("mi", A_T["mi"])]
_tw = sum(genislik(m, F_SORU1) for m, _ in _s1) + _bosluk
_x = G / 2 - _tw / 2
for m, t in _s1:
    w = genislik(m, F_SORU1)
    SORU.append((golgeli(m, F_SORU1), _x + w / 2, S1_Y, t))
    _x += w + _bosluk
_s2 = golgeli("", F_SORU2, parcali=[("korkuyorsun", (255, 255, 255)), ("?", KIRMIZI)])
SORU.append((_s2, G / 2, S2_Y, A_T["korkuyorsun?"]))
S2_GEN = _s2[2][0]
FITIL_Y = S2_Y + _s2[2][1] + 46
SORU_SON = A_T["korkuyorsun?"] + 0.62          # ses bitişi (~korkuyorsun? sonu)

# --- kapanış: iki cümle, serif; ikinci cümle büyük, "karar verebilmektir." altı kırmızı çizgi
K_SATIR = [
    # metin, font, üst_y, giriş zamanı, cümle no
    ("Cesaret yanlış yapmayacağına", F_K1, 905, bt("Cesaret"), 1),
    ("inanmak değildir.", F_K1, 983, bt("inanmak"), 1),
    ("Yanlıştan sonra da", F_K2, 1080, bt("Yanlıştan"), 2),
    ("karar verebilmektir.", F_K2, 1180, bt("karar") - 0.12, 2),
]
K_SP = [(golgeli(m, f), y, t, c) for m, f, y, t, c in K_SATIR]
_kv = K_SP[3][0]
CIZGI_Y = 1180 + _kv[2][1] + 26
CIZGI_X0 = G / 2 - _kv[2][0] / 2
CIZGI_X1 = G / 2 + _kv[2][0] / 2 - genislik(".", F_K2)
CIZGI_T0, CIZGI_T1 = bt("karar"), [e for s, e, k in B_T if k == "verebilmektir."][0] + 0.15
IKINCI_CUMLE = bt("Yanlıştan")


def yazi(kare, t):
    if t < KESME:
        for sp, cx, y, t0 in SORU:
            p = (t - t0) / 0.16
            if p <= 0:
                continue
            p = min(1.0, p)
            e = 1 - (1 - p) ** 3
            yapistir(kare, sp, cx, y, opaklik=min(1.0, p * 1.6), olcek=1.16 - 0.16 * e)
        # fitil: soru bittikten sonra ince kırmızı çizgi merkezden iki yana uzar (cevap süresi)
        if t > SORU_SON:
            p = yumusak((t - SORU_SON) / (KESME - SORU_SON - 0.05))
            yarim = S2_GEN / 2 * p
            d = ImageDraw.Draw(kare)
            d.rectangle([G / 2 - yarim, FITIL_Y, G / 2 + yarim, FITIL_Y + 6], fill=KIRMIZI + (255,))
        return
    for sp, y, t0, cumle in K_SP:
        p = (t - t0) / 0.38
        if p <= 0:
            continue
        e = yumusak(p)
        op = e
        if cumle == 1 and t > IKINCI_CUMLE:          # ilk cümle geri çekilir
            op *= 1 - 0.18 * yumusak((t - IKINCI_CUMLE) / 0.5)
        yapistir(kare, sp, G / 2, y + 12 * (1 - e), opaklik=op)
    if t > CIZGI_T0:
        p = yavaslayan((t - CIZGI_T0) / (CIZGI_T1 - CIZGI_T0))
        d = ImageDraw.Draw(kare)
        d.rectangle([CIZGI_X0, CIZGI_Y, CIZGI_X0 + (CIZGI_X1 - CIZGI_X0) * p, CIZGI_Y + 7],
                    fill=KIRMIZI + (255,))
    # çıkartma alanı: yalnızca ince, sakin bir çerçeve (çıkartma ÇİZİLMEZ)
    if t > ALAN_BAS:
        op = yumusak((t - ALAN_BAS) / 0.5)
        cer = Image.new("RGBA", (G, Y), (0, 0, 0, 0))
        dc = ImageDraw.Draw(cer)
        dc.rounded_rectangle(ALAN, radius=34, outline=(255, 255, 255, int(70 * op)), width=2)
        kare.alpha_composite(cer)


# ---------------------------------------------------------------- kare üretimi
def kare_uret(t, src):
    c = CEKIMLER[0] if t < KESME else CEKIMLER[1]
    im = cekim_kare(src[c[0]], c, t)
    arr = np.asarray(im).astype(np.float32)
    arr *= CARPAN1 if t < KESME else CARPAN2
    if t >= ALAN_BAS:
        a = yumusak((t - ALAN_BAS) / 0.5)
        alt = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(14))
        alt = np.asarray(alt).astype(np.float32) * ALAN_KOYU
        m = ALAN_MASKE * a
        arr = arr * (1 - m) + alt * m
    arr += RNG.normal(0, 1.3, (Y // 2, G // 2, 1)).repeat(2, 0).repeat(2, 1)  # bantlanmayı önler
    # açılış: koyudan aç; kesmede 3 karelik koyu nefes
    kat = yumusak(t / 0.30)
    if KESME - 0.07 <= t < KESME:
        kat *= 1 - (t - (KESME - 0.07)) / 0.07 * 0.85
    if KESME <= t < KESME + 0.12:
        kat *= 0.15 + 0.85 * yumusak((t - KESME) / 0.12)
    arr = np.array(KOYU, np.float32) + (arr - np.array(KOYU, np.float32)) * kat
    kare = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    yazi(kare, t)
    return kare.convert("RGB")


def main():
    f01, f05 = kaynaklar()
    src = {"f01": f01, "f05": f05}
    if len(sys.argv) > 1 and sys.argv[1] == "kare":
        zamanlar = [float(x) for x in sys.argv[2:] if x[0].isdigit()]
        cik = os.environ.get("KARE_DIR", CIKTI_DIR)
        for t in zamanlar:
            kare_uret(t, src).save(os.path.join(cik, f"05_kare_{t:05.2f}.png"))
        return
    ses, parcalar = ses_kurgu()
    print("ses parçaları (kaynak bas-bit -> video bas-bit):", parcalar)
    os.makedirs(CIKTI_DIR, exist_ok=True)
    wav = os.path.join(CIKTI_DIR, "_05_ses.f32")
    ses.astype(np.float32).tofile(wav)
    crf = os.environ.get("CRF", "19")
    ff = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{G}x{Y}", "-r", str(FPS), "-i", "-",
        "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", wav,
        "-map", "0:v", "-map", "1:a", "-t", str(SURE),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", crf, "-preset", "slow",
        "-profile:v", "high", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", CIKTI,
    ], stdin=subprocess.PIPE)
    N = int(round(SURE * FPS))
    for n in range(N):
        ff.stdin.write(kare_uret(n / FPS, src).tobytes())
    ff.stdin.close(); ff.wait()
    os.remove(wav)
    print("tamam", CIKTI)


if __name__ == "__main__":
    main()
