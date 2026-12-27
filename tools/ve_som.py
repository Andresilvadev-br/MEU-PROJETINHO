"""ve_som.py [fora|dentro]: espectrogramas e números das voltas gravadas por game/tests/som_volta.gd, para comparar os carros sem alto-falante."""
import json, sys, wave, pathlib, numpy as np
from PIL import Image, ImageDraw, ImageFont
D = pathlib.Path(__file__).parents[1] / "game/tests/out/som"; modo = sys.argv[1] if len(sys.argv) > 1 else "fora"
def le(p): w = wave.open(str(p)); return np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
def espec(a, n=8192, h=1024): j = np.hanning(n); return np.array([np.abs(np.fft.rfft(a[i:i + n] * j)) for i in range(0, len(a) - n, h)]).T / n * 4
BD = [(20, 60), (60, 120), (120, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 9000)]
im = []; ft = ImageFont.truetype("arial.ttf", 16)
for f in sorted(D.glob(f"volta_*_{modo}.wav")):
    a = le(f); M = json.load(open(f.with_suffix(".json"))); c = f.stem[6:-len(modo) - 1]; print("==", c); fr = np.fft.rfftfreq(8192, 1 / 48000)
    for k, (t0, t1) in M.items():
        x = a[int(t0 * 48000):int(t1 * 48000)]
        if len(x) < 9000: continue
        S = (espec(x)**2).mean(1); tot = S.sum(); b = [10 * np.log10(S[(fr >= l) & (fr < u)].sum() / tot + 1e-9) for l, u in BD]; q = (fr > 300) & (fr < 6000); apito = 10 * np.log10(S[q].max() / np.median(S[q])); r = np.array([np.sqrt((y**2).mean()) for y in np.array_split(x, max(len(x) // 1200, 1))])
        print(f"  {k:9s} {20*np.log10(np.sqrt((x**2).mean())+1e-9):6.1f} dB  bandas " + " ".join(f"{v:4.0f}" for v in b) + f"  apito {apito:3.0f} dB  oscila {20*np.log10(np.percentile(r,90)/max(np.percentile(r,10),1e-6)):3.0f} dB")
    E = espec(a, 8192, 1024); lf = np.geomspace(25, 9000, 260); I = np.array([np.interp(lf, fr, E[:, i]) for i in range(E.shape[1])]).T[::-1]; I = np.clip((20 * np.log10(I + 1e-7) + 84) / 66, 0, 1)
    g = np.stack([np.clip(I * 1.6, 0, 1), np.clip(I * 2 - .6, 0, 1), np.clip(np.sin(I * 3.14) * .7, 0, 1)], -1); p = Image.fromarray((g * 255).astype("uint8")).resize((1300, 260)); d = ImageDraw.Draw(p); d.text((4, 2), c, font=ft, fill="white")
    for k, (t0, t1) in M.items(): X = t0 / (len(a) / 48000) * 1300; d.line([(X, 0), (X, 260)], fill=(120, 200, 255)); d.text((X + 3, 240), k, font=ft, fill=(120, 200, 255))
    im.append(p)
o = Image.new("RGB", (1300, 264 * len(im))); [o.paste(p, (0, 264 * i)) for i, p in enumerate(im)]; o.save(D / f"volta_{modo}.png")
