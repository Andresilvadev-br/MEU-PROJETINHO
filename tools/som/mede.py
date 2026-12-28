"""Mede as gravações de game/tests/som_grava.gd: energia por faixa, semelhança de timbre entre carros, repetição de um ciclo para o outro e saltos.
  .tools/venv-studio/Scripts/python -X utf8 tools/som/mede.py [stage]"""
import sys, glob, os, numpy as np; from scipy.io import wavfile; from scipy.signal import welch, butter, sosfilt; HP = butter(4, 300, 'high', fs=48000, output='sos')
D = "D:/JOGO/game/tests/out/som/" if not os.path.exists("game/tests/out/som") else "game/tests/out/som/"; st = sys.argv[1] if len(sys.argv) > 1 else "stock"; RP = dict(lenta=780, leve=2000, p2000=2000, p3600=3600, p5500=5500, solta=4000); B = [(20, 80), (80, 250), (250, 800), (800, 2000), (2000, 5000), (5000, 12000)]
def le(p): r, x = wavfile.read(p); return x / 32700.
ids = sorted({os.path.basename(f).split("_" + st)[0] for f in glob.glob(D + f"*_{st}_p3600_escape.wav")}); T = {}
def PA(f): f2 = f * f + 1e-9; return (12194 ** 2 * f2 ** 2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2))) ** 2 * 1.585      # curva A: o quanto o ouvido percebe cada frequência
def terco(x):                                        # espectro em terços de oitava: como o ouvido junta as frequências
    f, p = welch(x, 48000, nperseg=8192); p = p * PA(f); c = 31.5 * 2 ** (np.arange(26) / 3); return 10 * np.log10(np.array([p[(f >= a / 2 ** (1 / 6)) & (f < a * 2 ** (1 / 6))].sum() for a in c]) + 1e-12)
for i in ids:
    print("==", i)
    for c in RP:
        for k in ("escape", "cofre"):
            x = le(D + f"{i}_{st}_{c}_{k}.wav"); f, p = welch(x, 48000, nperseg=8192); p = p * PA(f); e = np.array([p[(f >= a) & (f < b)].sum() for a, b in B]); e = 100 * e / e.sum(); cen = (p * f).sum() / p.sum(); T[i, c, k] = terco(x)
            n = 48000 * 120 / RP[c]; best = 0; y0 = x; x = sosfilt(HP, x)          # repetição medida acima de 300 Hz, onde o ouvido nota
            for d in np.linspace(.96, 1.04, 81):
                m = int(n * d); a, b = x[:-m], x[m:]; best = max(best, float((a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum() + 1e-12)))
            print(f"  {c:6s}{k:7s} rms {20*np.log10(y0.std()+1e-9):6.1f} dB pico {abs(y0).max():.2f}  faixas% " + " ".join(f"{v:5.1f}" for v in e) + f"  centro {cen:5.0f} Hz  ciclo igual ao outro {best:.2f}")
for f in sorted(glob.glob(D + "cam_*.wav")):
    x = le(f); q, p = welch(x, 48000, nperseg=8192); e = np.array([p[(q >= a) & (q < b)].sum() for a, b in B]); print(f"{os.path.basename(f)[4:-4]:48s} {20*np.log10(x.std()+1e-9):6.1f} dB  " + " ".join(f"{v:5.1f}" for v in 100 * e / e.sum()))
print("\ndistância de timbre entre carros, em dB por terço de oitava (acima de 3 dB já se percebe bem)")
for c in ("lenta", "leve", "p3600", "p5500"):
    for k in ("escape", "cofre"):
        M = np.array([T[i, c, k] - T[i, c, k].mean() for i in ids]); print(f"{c:6s}{k:7s} " + "  ".join(f"{ids[a].split('_')[1][:6]}x{ids[b].split('_')[1][:6]} {np.sqrt(((M[a] - M[b]) ** 2).mean()):.1f}" for a in range(len(ids)) for b in range(a)))
if glob.glob(D + "rod_*.wav"): print("\nrodagem, vento e chuva")
for f in sorted(glob.glob(D + "rod_*.wav")):
    x = le(f); q, p = welch(x[24000:], 48000, nperseg=4096); p = p * PA(q); e = np.array([p[(q >= a) & (q < b)].sum() for a, b in B]); lin = p[(q > 300) & (q < 4000)]; print(f"{os.path.basename(f)[4:-4]:22s} rms {20*np.log10(x.std()+1e-9):6.1f} dB pico {abs(x).max():.2f}  faixas% " + " ".join(f"{v:5.1f}" for v in 100 * e / e.sum()) + f"  centro {(p*q).sum()/p.sum():5.0f} Hz  nota {10*np.log10(lin.max()/np.median(lin)):4.0f} dB em {q[(q > 300) & (q < 4000)][lin.argmax()]:.0f} Hz")
