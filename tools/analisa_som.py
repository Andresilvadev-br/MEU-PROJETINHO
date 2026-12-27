"""Confere o espectro dos WAVs de teste: ordem de ignição, brilho e diferença entre condições."""
import numpy as np, wave, glob, os, sys
D = os.path.join(os.path.dirname(__file__), "../game/tests/out"); R = {}
RPM = dict(lenta=830, meio=3000, pleno=5500, solta=5200, cabine=3000, falha=830)
for p in sorted(glob.glob(D + "/*.wav")):
    w = wave.open(p); a = np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768; n = os.path.basename(p)[:-4]; c = n.split("_")[-1]
    S = np.abs(np.fft.rfft(a * np.hanning(len(a)))); f = np.fft.rfftfreq(len(a), 1 / 48000); f0 = RPM[c] / 60 * 1.5; q = (f > f0 * .96) & (f < f0 * 1.04); band = (f > 4) & (f < f0 * .9)
    R[n] = dict(rms=20 * np.log10(np.sqrt((a**2).mean()) + 1e-9), pico=abs(a).max(), centro=(S**2 * f).sum() / (S**2).sum(), ordem=20 * np.log10(S[q].max() / max(np.median(S[(f > 20) & (f < 2000)]), 1e-9)), sub=S[band].max() / S[q].max())
    r = R[n]; print(f"{n:24s} rms {r['rms']:6.1f} dB  pico {r['pico']:.2f}  centro {r['centro']:6.0f} Hz  ignição {f0:6.1f} Hz +{r['ordem']:.0f} dB  sub-harm {r['sub']:.2f}")
ok = [("ordem de ignição domina", all(R[f"stock_escape_{c}"]["ordem"] > 20 for c in ("lenta", "meio", "pleno"))),
      ("escape aberto é mais brilhante", R["stage3_escape_pleno"]["centro"] > R["stock_escape_pleno"]["centro"] * 1.15), ("carga plena é mais forte que lenta", R["stock_escape_pleno"]["rms"] > R["stock_escape_lenta"]["rms"] + 6),
      ("cabine abafa agudos", R["stock_cofre_cabine"]["centro"] < R["stock_cofre_meio"]["centro"] * .7), ("falha de ignição cria irregularidade", R["stock_escape_falha"]["sub"] > R["stock_escape_lenta"]["sub"] * 1.5), ("sem estouro digital", all(r["pico"] < .95 for r in R.values()))]
for t, v in ok: print("OK " if v else "FALHA ", t)
sys.exit(not all(v for _, v in ok))
