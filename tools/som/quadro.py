"""Desenha o espectro ao longo do tempo das passagens gravadas, lado a lado."""
import sys, glob, os, numpy as np; from scipy.io import wavfile; from scipy.signal import spectrogram; from PIL import Image, ImageDraw
D = "game/tests/out/som/"; fs = sys.argv[2:] or sorted(glob.glob(D + "*_volta.wav")); W, H = 760, 300; n = len(fs); im = Image.new("RGB", (W * 2 + 30, (H + 26) * ((n + 1) // 2)), "black"); d = ImageDraw.Draw(im)
for k, p in enumerate(fs):
    r, x = wavfile.read(p); f, t, S = spectrogram(x / 32700., 48000, nperseg=4096, noverlap=3400); S = 10 * np.log10(S + 1e-12); fr = np.geomspace(30, 14000, H); Y = np.array([np.interp(fr, f, S[:, int(i)]) for i in np.linspace(0, S.shape[1] - 1, W)]).T[::-1]; Y = np.clip((Y + 100) / 70, 0, 1); C = np.stack([np.clip(Y * 2.2 - .5, 0, 1), np.clip(Y * 2.4 - 1.2, 0, 1), np.clip(np.sin(Y * 3.1), 0, 1) * .8], -1); q = Image.fromarray((C * 255).astype(np.uint8)); ox, oy = (k % 2) * (W + 20), (k // 2) * (H + 26); im.paste(q, (ox, oy + 20)); d.text((ox + 4, oy + 4), os.path.basename(p)[:-10], fill="white")
    for h in (100, 1000, 10000): yy = oy + 20 + H - 1 - np.searchsorted(fr, h); d.text((ox + 2, yy - 6), str(h), fill="white")
im.save(sys.argv[1])
