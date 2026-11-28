"""Gercek fotograflar uzerine yazili hikaye kareleri (1080x1920)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOTO = os.path.join(KOK, "materyal", "fotograflar")
CIKTI = os.path.join(KOK, "onizleme", "gercek_foto")
os.makedirs(CIKTI, exist_ok=True)

G, Y = 1080, 1920
KIRMIZI = (179, 0, 27)
FD = "/usr/share/fonts/truetype/"
SANS_B = FD + "dejavu/DejaVuSans-Bold.ttf"
SANS = FD + "dejavu/DejaVuSans.ttf"
SERIF_B = FD + "liberation/LiberationSerif-Bold.ttf"


def f(yol, pt):
    return ImageFont.truetype(yol, pt)


def ton(im, soguk=0.06, doygunluk=0.9):
    """Hafif soguk-notr sinematik ton."""
    im = ImageEnhance.Color(im).enhance(doygunluk)
    r, g, b = im.split()
    r = r.point(lambda v: v * (1 - soguk))
    b = b.point(lambda v: min(255, v * (1 + soguk)))
    im = Image.merge("RGB", (r, g, b))
    im = ImageEnhance.Contrast(im).enhance(1.06)
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))


def yerlestir(foto, kirp=None, yama=None):
    """Fotoyu genislige oturt, ustten yerlestir; alti fotonun bulanik uzantisi + karartma."""
    im = Image.open(os.path.join(FOTO, foto)).convert("RGB")
    if yama:  # filigran/logo uzerini bulanik yama ile ort
        for kutu in yama:
            parca = im.crop(kutu).filter(ImageFilter.GaussianBlur(14))
            im.paste(parca, kutu[:2])
    if kirp:
        im = im.crop(kirp)
    im = ton(im)
    w, h = im.size
    yeni_h = int(h * G / w)
    on = im.resize((G, yeni_h), Image.LANCZOS)
    arka = im.resize((G, Y), Image.LANCZOS).filter(ImageFilter.GaussianBlur(40))
    arka = ImageEnhance.Brightness(arka).enhance(0.35)
    tuval = arka.copy()
    maske = Image.new("L", on.size, 255)
    md = ImageDraw.Draw(maske)
    sol = 260
    for i in range(sol):
        md.line([(0, on.size[1] - sol + i), (G, on.size[1] - sol + i)], fill=int(255 * (1 - i / sol) ** 1.4))
    if on.size[1] >= Y:
        maske = Image.new("L", on.size, 255)
    tuval.paste(on, (0, 0), maske)
    # alt geçis: foto altindan koyuya
    gec = Image.new("L", (G, Y), 0)
    gd = ImageDraw.Draw(gec)
    bas = int(min(yeni_h, Y) * 0.55)
    for yy in range(bas, Y):
        a = min(235, int(235 * (yy - bas) / max(1, (min(yeni_h, Y) - bas) + 160)))
        gd.line([(0, yy), (G, yy)], fill=a)
    tuval.paste(Image.new("RGB", (G, Y), (8, 8, 10)), (0, 0), gec)
    return tuval


def satirlar(d, y, liste, pt=78, x=80, aralik=1.22):
    """liste: [(metin, kirmizi_bant_mi)]"""
    fo = f(SANS_B, pt)
    for metin, vurgu in liste:
        if vurgu:
            w = d.textlength(metin, font=fo)
            d.rectangle([x - 18, y - 6, x + w + 18, y + pt * 1.08], fill=KIRMIZI)
        d.text((x, y), metin, font=fo, fill=(255, 255, 255))
        y += int(pt * aralik)
    return y


def imza(d, y, metin="— Cüneyt Asan", x=80):
    d.text((x, y), metin, font=f(SANS, 40), fill=(225, 225, 225))


def alt_kucuk(d, y, metin, x=80):
    d.text((x, y), metin, font=f(SANS, 34), fill=(170, 170, 170))


KARELER = []


def kare(fn):
    KARELER.append(fn)
    return fn


@kare
def k1_pirlanta():
    im = yerlestir("F05_celik_eldiven_et.jpg")
    d = ImageDraw.Draw(im)
    y = satirlar(d, 1390, [("Et benim için", False), ("pırlantaydı.", True)], pt=96)
    imza(d, y + 30)
    return "1_pirlanta_F05", im


@kare
def k2_kapici():
    im = yerlestir("F01_atki_cay_masa.webp")
    d = ImageDraw.Draw(im)
    y = satirlar(d, 1330, [("\"Okumazsan kapıcı", False), ("olursun\" dedi babam.", False)], pt=64)
    y = satirlar(d, y + 40, [("\"Okumayacağım, kapıcı", True), ("da olmayacağım\" dedim.", True)], pt=64)
    imza(d, y + 30)
    return "2_kapici_F01", im


@kare
def k3_olmaz():
    # sagdaki dikey filigran ve alttaki baslik bandi disarida kalsin
    im = yerlestir("F04_roportaj_kare_isaret.jpg", kirp=(0, 0, 392, 455))
    d = ImageDraw.Draw(im)
    y = satirlar(d, 1380, [("Kim demiş \"olmaz\"?", True), ("Getirin o kelimeyi", False), ("buraya:", False)], pt=84)
    alt_kucuk(d, y + 20, "Meydan")
    return "3_olmaz_F04", im


@kare
def k4_tezgah():
    # sol ustteki program logosu ve gogusteki isim yazisi yamalanir
    im = yerlestir("F03_tv_kare_usta_kasap.jpg", kirp=(100, 0, 415, 500))
    d = ImageDraw.Draw(im)
    satirlar(d, 1420, [("Tezgah kurulmaya", False), ("devam ediyor.", True)], pt=96)
    return "4_tezgah_F03", im


@kare
def k5_kok():
    # alt kisimdaki baston kadraj disinda
    im = yerlestir("F02_AI_erzincan_arkadan.webp", kirp=(0, 0, 941, 1250))
    d = ImageDraw.Draw(im)
    satirlar(d, 1430, [("Kökü Erzincan'da.", False), ("Dalı hala uzuyor.", True)], pt=88)
    return "5_kok_F02", im


if __name__ == "__main__":
    out = []
    for fn in KARELER:
        ad, im = fn()
        im.save(os.path.join(CIKTI, ad + ".png"))
        out.append(im)
    k = 0.3
    kw, kh = int(G * k), int(Y * k)
    bos = 30
    pano = Image.new("RGB", (bos + len(out) * (kw + bos), kh + 2 * bos), (30, 30, 32))
    for i, im in enumerate(out):
        pano.paste(im.resize((kw, kh), Image.LANCZOS), (bos + i * (kw + bos), bos))
    pano.save(os.path.join(CIKTI, "00_PANO.png"))
    print("tamam")
