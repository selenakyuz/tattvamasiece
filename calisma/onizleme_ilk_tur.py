"""Ilk tur: 5 ekibin en guclu fikrinden birer 1080x1920 onizleme karesi + yan yana pano."""
import math, os
from PIL import Image, ImageDraw, ImageFont

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIKTI = os.path.join(KOK, "onizleme", "ilk_tur")
os.makedirs(CIKTI, exist_ok=True)

G, Y = 1080, 1920
BEYAZ, SIYAH, KIRMIZI, GRI, HAT = "#FFFFFF", "#0A0A0A", "#B3001B", "#9A9A9A", "#DEDEDE"
FD = "/usr/share/fonts/truetype/"
SERIF = FD + "liberation/LiberationSerif-Regular.ttf"
SERIF_B = FD + "liberation/LiberationSerif-Bold.ttf"
SERIF_I = FD + "liberation/LiberationSerif-Italic.ttf"
SANS = FD + "dejavu/DejaVuSans.ttf"
SANS_B = FD + "dejavu/DejaVuSans-Bold.ttf"


def f(yol, pt):
    return ImageFont.truetype(yol, pt)


def tuval():
    im = Image.new("RGB", (G, Y), BEYAZ)
    return im, ImageDraw.Draw(im)


def egri(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in (i / n for i in range(n + 1))]


def sapka(d, cx, cy, g, renk=SIYAH, kalin=None, bant=KIRMIZI, dolu=False):
    """Ozgun cizgi fotr: kenar elipsi, kubbe, bant, tepe cukuru."""
    h = g * 0.60
    w = kalin or max(3, int(g * 0.032))
    kubbe = [(cx - g * .275, cy + h * .30), (cx - g * .25, cy - h * .28)]
    kubbe += egri((cx - g * .25, cy - h * .28), (cx, cy - h * .56), (cx + g * .25, cy - h * .28))
    kubbe += [(cx + g * .275, cy + h * .30)]
    kenar = [cx - g * .5, cy + h * .30 - g * .112, cx + g * .5, cy + h * .30 + g * .112]
    if dolu:
        d.ellipse(kenar, fill=renk)
        d.polygon(kubbe, fill=renk)
        d.line([(cx - g * .266, cy + h * .09), (cx + g * .266, cy + h * .09)], fill=bant, width=int(g * .05))
        d.line(egri((cx - g * .125, cy - h * .38), (cx, cy - h * .22), (cx + g * .125, cy - h * .38)), fill="#2A2A2A", width=w)
        return
    d.ellipse(kenar, outline=renk, width=w)
    d.line(kubbe, fill=renk, width=w, joint="curve")
    d.line([(cx - g * .266, cy + h * .09), (cx + g * .266, cy + h * .09)], fill=bant, width=w + 2)
    d.line(egri((cx - g * .125, cy - h * .38), (cx, cy - h * .22), (cx + g * .125, cy - h * .38)), fill=renk, width=w)


def orta(d, y, metin, font, renk=SIYAH):
    w = d.textlength(metin, font=font)
    d.text(((G - w) / 2, y), metin, font=font, fill=renk)


def kaldirim(d, y, renk=SIYAH, w=4, x0=140, x1=G - 140):
    d.line([(x0, y), (x1, y)], fill=renk, width=w)


def etiket(d, y, metin):
    fo = f(SANS_B, 30)
    aralik = " ".join(metin)
    orta(d, y, aralik, fo, GRI)


# ---------- A: OL ----------
def kare_a():
    im, d = tuval()
    # egik sapka (selam)
    s = Image.new("RGBA", (400, 300), (0, 0, 0, 0))
    sapka(ImageDraw.Draw(s), 200, 160, 220)
    s = s.rotate(-6, resample=Image.BICUBIC)
    im.paste(s, (G // 2 - 200, 170), s)
    kaldirim(d, 430, HAT, 4)
    dev = f(SERIF_B, 330)
    # OL yerinde
    ol_w = d.textlength("OL", font=dev)
    x0 = G / 2 - ol_w / 2 - 40
    d.text((x0, 700), "OL", font=dev, fill=SIYAH)
    # kesik cizgisi
    xk = x0 + ol_w + 18
    d.line([(xk, 640), (xk, 1110)], fill=KIRMIZI, width=10)
    # MAZ duser
    m = Image.new("RGBA", (900, 420), (0, 0, 0, 0))
    ImageDraw.Draw(m).text((10, 10), "MAZ", font=dev, fill=(10, 10, 10, 70))
    m = m.rotate(-14, resample=Image.BICUBIC, expand=True)
    im.paste(m, (int(xk) + 20, 900), m)
    fo = f(SANS, 54)
    orta(d, 1420, "Fireyi kes at.", fo)
    orta(d, 1500, "Geriye OL kalır.", f(SANS_B, 54), KIRMIZI)
    return im


# ---------- B: Dubai ----------
def kare_b():
    im, d = tuval()
    sapka(d, G // 2, 330, 230)
    etiket(d, 620, "BU HAFTA TARİHTE")
    orta(d, 760, "Aralık 2016.", f(SERIF, 150))
    orta(d, 960, "Dubai.", f(SERIF_B, 170), KIRMIZI)
    kaldirim(d, 1300, SIYAH, 4)
    orta(d, 1360, "1 / 5", f(SANS, 34), GRI)
    return im


# ---------- C: Getirin o kelimeyi ----------
def kare_c():
    im, d = tuval()
    orta(d, 300, "Kim demiş \"olmaz\"?", f(SERIF, 80))
    orta(d, 410, "Getirin o kelimeyi buraya:", f(SERIF, 64))
    dev = f(SERIF_B, 300)
    w = d.textlength("OLUR", font=dev)
    x0 = (G - w) / 2
    d.text((x0, 820), "OLUR", font=dev, fill=KIRMIZI)
    o_w = d.textlength("O", font=dev)
    sapka(d, x0 + o_w / 2, 760, 230)
    kaldirim(d, 1180, SIYAH, 5)
    orta(d, 1240, "Meydan", f(SANS, 36), GRI)
    # soru kutusu taklidi
    d.rounded_rectangle([170, 1420, G - 170, 1660], 36, fill="#F2F2F2")
    orta(d, 1465, "Senin \"olmaz\"ın ne? Buraya getir.", f(SANS_B, 38))
    d.rounded_rectangle([230, 1550, G - 230, 1620], 20, fill=BEYAZ)
    orta(d, 1565, "Yanıtını yaz...", f(SANS, 32), GRI)
    return im


# ---------- D: Olmaz Kapisi ----------
def kare_d():
    im, d = tuval()
    sapka(d, G // 2, 360, 230)
    kaldirim(d, 560, HAT, 4)
    orta(d, 760, "Bugün biri sana", f(SERIF, 100))
    orta(d, 900, "\"olmaz\" diyecek.", f(SERIF_B, 100), KIRMIZI)
    # emoji kaydirici taklidi
    d.rounded_rectangle([140, 1250, G - 140, 1560], 40, fill=BEYAZ, outline="#E2E2E2", width=3)
    orta(d, 1300, "Son duyduğun \"olmaz\" ne kadar ağırdı?", f(SANS_B, 34))
    d.rounded_rectangle([220, 1440, G - 220, 1456], 8, fill="#E6E6E6")
    d.rounded_rectangle([220, 1440, 640, 1456], 8, fill=KIRMIZI)
    d.ellipse([590, 1395, 700, 1505], fill=BEYAZ, outline="#E2E2E2", width=3)
    sapka(d, 645, 1452, 80, kalin=4)
    return im


# ---------- E: Saatin Sapkasi ----------
def kare_e():
    im = Image.new("RGB", (G, Y), "#F7F7F5")
    d = ImageDraw.Draw(im)
    saat = f(SERIF, 330)
    orta(d, 300, "06:30", saat, "#C9C9C9")
    s = Image.new("RGBA", (G, 700), (0, 0, 0, 0))
    sapka(ImageDraw.Draw(s), G // 2, 400, 620, dolu=True)
    s = s.rotate(-5, resample=Image.BICUBIC)
    im.paste(s, (0, 230), s)
    d.line([(G / 2 - 60, 1420), (G / 2 + 60, 1420)], fill=KIRMIZI, width=3)
    orta(d, 1460, "Saati kuran, günü kurar.", f(SERIF_I, 72), KIRMIZI)
    return im


KARELER = [
    ("A_Manifesto_OL", kare_a, "A · MANİFESTO", "\"OL\""),
    ("B_Arsiv_Dubai", kare_b, "B · ARŞİV VE AN", "Dubai'de Onuncu Kış"),
    ("C_Siir_Getirin", kare_c, "C · ŞİİR VE SES", "Getirin O Kelimeyi"),
    ("D_Meydan_Kapi", kare_d, "D · MEYDAN", "Olmaz Kapısı"),
    ("E_Surpriz_Saat", kare_e, "E · SÜRPRİZ", "Saatin Şapkası"),
]

if __name__ == "__main__":
    goruntuler = []
    for ad, fn, _, _ in KARELER:
        im = fn()
        im.save(os.path.join(CIKTI, ad + ".png"))
        goruntuler.append(im)
    # pano
    k = 0.3
    kw, kh = int(G * k), int(Y * k)
    bos, alt = 40, 150
    pano = Image.new("RGB", (bos + len(goruntuler) * (kw + bos), bos * 2 + kh + alt), "#EDEDED")
    pd = ImageDraw.Draw(pano)
    for i, (im, (_, _, ekip, baslik)) in enumerate(zip(goruntuler, KARELER)):
        x = bos + i * (kw + bos)
        pano.paste(im.resize((kw, kh), Image.LANCZOS), (x, bos))
        pd.text((x, bos + kh + 22), ekip, font=f(SANS_B, 26), fill=KIRMIZI)
        pd.text((x, bos + kh + 62), baslik, font=f(SANS, 26), fill=SIYAH)
    pano.save(os.path.join(CIKTI, "00_PANO_bes_ekip.png"))
    print("tamam", CIKTI)
