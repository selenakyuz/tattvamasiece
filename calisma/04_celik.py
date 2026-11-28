"""Hikaye 04 — "ÇELİK" (yazısız, sesli)

Görüntü: gemini_A'nın bıçak bileme bölümü (kaynak kare 120-211 = 5.00-8.79 sn),
  0.4x ağır çekim (minterpolate, hareket telafili ara kare), gömülü
  "Tezgahın başındayım..." yazısı (kaynakta y >= 946) hiç işlenmesin diye kaynak
  daha en başta y < 930'a kırpılır; ardından şapka + yüz + bıçak/çelik yakın planı
  (9:16, kayan kırpma) 1080x1920'ye büyütülür. Soğuk-nötr, kontrastlı renk;
  kırmızı (atkı, şapka bandı) korunur. Ekranda hiç yazı yok.
Ses: klon_17 37.17-41.55 sn ("Çelik yalan söylemez. Acele edeni de üşengeci de
  sesinden tanır." — konuşma 37.37-41.35, iki yanda 0.2 sn nefes payı).
  Bileme sesi: gemini_A'nın YALNIZCA konuşmasız anlarından (2.45-5.20 ve
  11.40-15.00 sn; yabancı konuşma 6.12-11.26 arasında) ayıklanan tek tek
  "şiing" taneleri, ağır çekimdeki bileme vuruşlarının üstüne yerleştirilir;
  altta aynı anlardan alınmış, alçak geçiren süzgeçten geçmiş oda tonu.
Çıktı: onizleme/video/04_celik.mp4 (1080x1920, 30 fps, H.264 + AAC).
"""
import os, subprocess, tempfile
import numpy as np
from PIL import Image, ImageFilter

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEO = os.path.join(KOK, "materyal", "eski_videolar", "gemini_A_15sn.mp4")
SES = os.path.join(KOK, "materyal", "ses", "klon_17_62sn.mp3")
CIKTI = os.path.join(KOK, "onizleme", "video", "04_celik.mp4")

G, Y, FPS = 1080, 1920, 30
HIZ = 0.4                      # ağır çekim oranı
KARE_BAS, KARE_SON = 120, 212  # kaynak kare aralığı (24 fps; 120 = kesmeden sonraki ilk kare)
N_KARE = 282                   # 92 kaynak kare / 24 / 0.4 * 30 ~ 9.4 sn
SURE = N_KARE / FPS
UST_KIRP = 930                 # gömülü yazı kaynakta y=946'da başlıyor; altı hiç okunmaz
SR = 48000

# Usta'nın sesi: klon_17 kelime sınırları (transkript.json + enerji ölçümü)
SES_BAS, SES_SON = 37.17, 41.55   # konuşma 37.37-41.35 + 0.2 sn pay; önceki/sonraki kelime dışarıda
SES_YER = 2.75                    # çıkışta klibin başladığı an (konuşma 2.95'te; ağızın kıpırdamaya başladığı yer)

# Bileme taneleri: (kaynak tepe anı sn, çıkıştaki tepe anı sn, tepe dBFS)
# Kaynak anları yalnızca konuşmasız bölgelerden; çıkış anları ağır çekimdeki vuruşlar.
TANELER = [
    (4.18, 0.42, -13.0),
    (12.01, 1.45, -14.0),
    (2.89, 2.52, -12.5),
    (13.88, 4.12, -18.0),   # iki cümle arasındaki boşluk: "Çelik yalan söylemez." ... şiing ... "Acele edeni..."
    (12.62, 7.20, -13.0),
    (4.79, 8.68, -11.0),
    (13.29, 9.20, -20.0),
]
KONUSMASIZ = [(2.45, 5.20), (11.40, 15.00)]   # gemini_A'da konuşma 6.12-11.26 arası; bunlar dışında


# ---------------------------------------------------------------- ses
def ses_oku(yol, t0=None, t1=None):
    k = ["ffmpeg", "-v", "error"]
    if t0 is not None:
        k += ["-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}"]
    k += ["-i", yol, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(k, capture_output=True, check=True).stdout, np.float32).copy()


def suz(x, alt=None, ust=None):
    """FFT ile sıfır fazlı yumuşak süzgeç (alt: yüksek geçiren köşe, ust: alçak geçiren köşe)."""
    n = len(x)
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(n, 1 / SR)
    m = np.ones_like(f)
    if alt:
        m *= np.clip((f - alt * 0.6) / (alt * 0.4), 0, 1)
    if ust:
        m *= np.clip((ust * 1.3 - f) / (ust * 0.3), 0, 1)
    return np.fft.irfft(X * m, n).astype(np.float32)


def yavaslat(x, oran):
    """Örnekleme hızını düşürerek ağırlaştır (perde de iner; ağır çekim sesi)."""
    n = int(len(x) / oran)
    return np.interp(np.arange(n) * oran, np.arange(len(x)), x).astype(np.float32)


def kenar(x, gir, cik):
    x = x.copy()
    a, b = int(gir * SR), int(cik * SR)
    if a:
        x[:a] *= np.linspace(0, 1, a)
    if b:
        x[-b:] *= np.linspace(1, 0, b)
    return x


def db(v):
    return 10 ** (v / 20)


def ses_kur(yol_wav):
    n = int(SURE * SR)
    mix = np.zeros(n, np.float32)
    gA = ses_oku(VIDEO)

    # 1) oda tonu: konuşmasız iki bölge, uç uca (çapraz geçiş), alçak geçiren (bileme çınlamaları ayrı gelecek), ağırlaştırılmış
    p1 = gA[int(KONUSMASIZ[0][0] * SR):int(KONUSMASIZ[0][1] * SR)]
    p2 = gA[int(KONUSMASIZ[1][0] * SR):int(KONUSMASIZ[1][1] * SR)]
    xf = int(0.25 * SR)
    yatak = np.concatenate([p1[:-xf], p1[-xf:] * np.linspace(1, 0, xf) + p2[:xf] * np.linspace(0, 1, xf), p2[xf:]])
    yatak = suz(yatak, alt=60, ust=1400)
    yatak = yavaslat(yatak, 0.64)[:n]
    yatak = np.pad(yatak, (0, n - len(yatak)))
    yatak *= db(-40) / (np.sqrt((yatak ** 2).mean()) + 1e-9)
    mix += kenar(yatak, 0.3, 0.7)

    # 2) bileme taneleri
    for kt, ct, tepe in TANELER:
        assert any(a <= kt - 0.07 and kt + 0.33 <= b for a, b in KONUSMASIZ), "tane konuşmalı bölgeden!"
        g = gA[int((kt - 0.07) * SR):int((kt + 0.33) * SR)]
        g = suz(g, alt=900)
        g = kenar(g, 0.008, 0.12)
        g = yavaslat(g, 0.8)                     # biraz ağır, biraz kalın: ağır çekime eş
        g *= db(tepe) / (np.abs(g).max() + 1e-9)
        bas = int((ct - 0.07 / 0.8) * SR)
        son = min(n, bas + len(g))
        mix[bas:son] += g[:son - bas]

    # 3) Usta'nın sesi
    v = ses_oku(SES, SES_BAS, SES_SON)
    v = kenar(v, 0.01, 0.01)
    v *= db(-3.0) / np.abs(v).max()
    bas = int(SES_YER * SR)
    mix[bas:bas + len(v)] += v[:n - bas]

    # sonda yumuşak kapanış, tepe sınırı
    mix = kenar(mix, 0.0, 0.5)
    tp = np.abs(mix).max()
    if tp > db(-1.0):
        mix *= db(-1.0) / tp
    st = (np.clip(np.stack([mix, mix], 1), -1, 1) * 32767).astype("<i2")
    import wave
    with wave.open(yol_wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(st.tobytes())


# ---------------------------------------------------------------- görüntü
def ss(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def kirp(f):
    """Kaynak kare f (ondalıklı) için kırpma dikdörtgeni. Kamera kaynakta ileri kayıyor;
    başta daha sıkı kadraj, sonra hafif açılarak şapka hep içeride. Alt kenar <= 930."""
    s = ss((f - 120) / 55)
    y0 = 110 - 60 * s
    h = 800 + 80 * s
    w = h * 9 / 16
    cx = 357
    assert y0 + h <= UST_KIRP + 1e-6
    return (cx - w / 2, y0, cx + w / 2, y0 + h)


yy, xx = np.mgrid[0:Y, 0:G].astype(np.float32)
_r = np.sqrt(((xx - G / 2) / (G * 0.62)) ** 2 + ((yy - Y * 0.40) / (Y * 0.62)) ** 2)
VIG = (1 - 0.42 * np.clip(_r - 0.35, 0, 1) ** 1.6)[..., None].astype(np.float32)
del yy, xx, _r
LUM = np.array([0.2126, 0.7152, 0.0722], np.float32)
DENGE = np.array([0.86, 0.97, 1.13], np.float32)      # sıcak kaynağı nötre, hafif soğuğa
GOLGE = np.array([-0.012, 0.0, 0.018], np.float32)    # gölgede çelik mavisi
RNG = np.random.default_rng(4)


def renk(rgb):
    x = rgb.astype(np.float32) / 255 * DENGE
    lum = (x * LUM).sum(-1, keepdims=True)
    R, Gc, B = x[..., 0], x[..., 1], x[..., 2]
    kirmizi = np.clip((R - np.maximum(Gc, B) * 1.35) / (R + 1e-3) * 3.0, 0, 1)[..., None]
    x = lum + (x - lum) * (0.56 + 0.42 * kirmizi)      # her şey sakin, kırmızı canlı
    x = np.clip(x, 0, 1)
    x = x + 0.55 * (ss(x) - x)                          # S-eğrisi: kontrast
    x = np.clip((x - 0.03) / 0.97, 0, 1) ** 1.08
    x = x + (1 - np.clip(lum * 2.2, 0, 1)) * GOLGE
    x = x * VIG
    x = x + RNG.normal(0, 0.008, (Y, G, 1)).astype(np.float32)   # ince tane (büyütmenin yumuşaklığına doku)
    return np.clip(x * 255 + 0.5, 0, 255).astype(np.uint8)


def main():
    gecici = tempfile.mkdtemp(prefix="celik_")
    wav = os.path.join(gecici, "ses.wav")
    ses_kur(wav)

    oku = subprocess.Popen([
        "ffmpeg", "-v", "error", "-i", VIDEO, "-an",
        "-vf", f"trim=start_frame={KARE_BAS}:end_frame={KARE_SON},setpts=(PTS-STARTPTS)/{HIZ},"
               f"crop=720:{UST_KIRP}:0:0,"
               "minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:me=umh:"
               "mb_size=8:search_param=48:vsbmc=1:scd=none",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)

    yaz = subprocess.Popen([
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{G}x{Y}", "-r", str(FPS), "-i", "-",
        "-i", wav,
        "-map", "0:v", "-map", "1:a", "-t", f"{SURE:.3f}",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "slow",
        "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
        "-movflags", "+faststart", CIKTI], stdin=subprocess.PIPE)

    boyut = 720 * UST_KIRP * 3
    son = None
    for n in range(N_KARE):
        b = oku.stdout.read(boyut)
        if len(b) == boyut:
            son = np.frombuffer(b, np.uint8).reshape(UST_KIRP, 720, 3)
        f = KARE_BAS + n * (24 * HIZ / FPS)
        im = Image.fromarray(son).transform((G, Y), Image.EXTENT, kirp(f), resample=Image.BICUBIC)
        im = im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=70, threshold=2))
        kare = renk(np.asarray(im))
        t = n / FPS
        k = min(1.0, t / 0.3, (SURE - t) / 0.5)          # siyahtan aç, siyaha kapan
        if k < 1:
            kare = (kare.astype(np.float32) * max(k, 0)).astype(np.uint8)
        yaz.stdin.write(kare.tobytes())
    oku.stdout.close(); oku.wait()
    yaz.stdin.close(); yaz.wait()
    print("tamam", CIKTI, f"{SURE:.2f} sn", os.path.getsize(CIKTI) / 1e6, "MB")


if __name__ == "__main__":
    main()
