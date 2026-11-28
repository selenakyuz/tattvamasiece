"""4xNomosWebPhoto (ESRGAN, ONNX) ile fotoğrafları 4 kat netleştirerek büyütür."""
import sys, os, numpy as np, onnxruntime as ort
from PIL import Image
MODEL = sys.argv[1]; GIR = sys.argv[2]; CIK = sys.argv[3]
s = ort.InferenceSession(MODEL, providers=["CPUExecutionProvider"])
T, P = 160, 16
for ad in sorted(os.listdir(GIR)):
    if ad.startswith("F07"): continue
    im = np.asarray(Image.open(os.path.join(GIR, ad)).convert("RGB")).astype(np.float32) / 255.0
    H, W, _ = im.shape
    out = np.zeros((H * 4, W * 4, 3), np.float32)
    for y in range(0, H, T):
        for x in range(0, W, T):
            y0, x0 = max(0, y - P), max(0, x - P)
            y1, x1 = min(H, y + T + P), min(W, x + T + P)
            tile = im[y0:y1, x0:x1].transpose(2, 0, 1)[None]
            r = s.run(None, {"input": tile})[0][0].transpose(1, 2, 0)
            oy, ox = (y - y0) * 4, (x - x0) * 4
            hh, ww = min(T, H - y) * 4, min(T, W - x) * 4
            out[y * 4:y * 4 + hh, x * 4:x * 4 + ww] = r[oy:oy + hh, ox:ox + ww]
    Image.fromarray((np.clip(out, 0, 1) * 255).round().astype(np.uint8)).save(
        os.path.join(CIK, os.path.splitext(ad)[0] + ".png"))
    print(ad, W, H, "->", W * 4, H * 4, flush=True)
