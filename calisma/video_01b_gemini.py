"""Hikaye 01 (v2) — "Aklım yeni işlerde"
Görüntü: gemini_B (sokakta yürüyüş, ileri bakış, masada plan) 1080x1920'ye büyütülmüş.
Ses: klon_51 (0-15 sn) + videonun kendi ortam sesi alçak seviyede.
Altyazı: sesle eş zamanlı, kelime kelime (video_01'deki altyazı motoru).
"""
import os, subprocess, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import video_01_aklim_yeni_islerde as v1  # altyazi(), SATIRLAR

KOK = v1.KOK
VIDEO = os.path.join(KOK, "materyal", "eski_videolar", "gemini_B_15sn.mp4")
SES = os.path.join(KOK, "materyal", "ses", "klon_51.mp3")
CIKTI = os.path.join(KOK, "onizleme", "video", "01_aklim_yeni_islerde_v2.mp4")
G, Y, FPS, SURE = 1080, 1920, 30, 15.0

oku = subprocess.Popen([
    "ffmpeg", "-v", "error", "-ss", "2.9", "-i", VIDEO,
    "-vf", "setpts=PTS/0.809,fps=30,scale=1080:1920:flags=lanczos,unsharp=5:5:0.6:5:5:0.0,"
           "eq=saturation=0.92:contrast=1.04",
    "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)

yaz = subprocess.Popen([
    "ffmpeg", "-y", "-v", "error",
    "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{G}x{Y}", "-r", str(FPS), "-i", "-",
    "-t", str(SURE), "-i", SES, "-t", str(SURE), "-i", VIDEO,
    "-filter_complex",
    f"[1:a]afade=t=out:st={SURE-0.4}:d=0.4[v];[2:a]volume=0.18[o];[v][o]amix=inputs=2:duration=first:normalize=0[a]",
    "-map", "0:v", "-map", "[a]", "-t", str(SURE),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "slow",
    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", CIKTI,
], stdin=subprocess.PIPE)

# alt kısımda yazı okunsun diye hafif karartma
yy = np.mgrid[0:Y, 0:G][0]
ALT = (1 - np.clip((yy - Y * 0.55) / (Y * 0.35), 0, 1)[..., None] * 0.55).astype(np.float32)

n = 0
boyut = G * Y * 3
while True:
    b = oku.stdout.read(boyut)
    if len(b) < boyut or n >= int(SURE * FPS):
        break
    arr = np.frombuffer(b, np.uint8).reshape(Y, G, 3).astype(np.float32) * ALT
    kare = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    kare = v1.altyazi(kare, n / FPS)
    yaz.stdin.write(kare.tobytes())
    n += 1
yaz.stdin.close(); yaz.wait(); oku.wait()
print("tamam", n, "kare", CIKTI)
