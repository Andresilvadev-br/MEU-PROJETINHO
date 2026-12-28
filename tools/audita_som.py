"""Mede os WAVs de tests/sound_audit.gd: a ordem de ignição de cada motor, o que cada peça e cada defeito muda no ouvido, e se os carros soam diferentes entre si.
Diferença audível = 1 dB ou mais em média nas bandas de terço de oitava, 3 dB numa banda só (assobio da turbina), ou modulação de ritmo nova."""
import glob, json, os, sys, wave, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/tests/out/som"); bad = 0
FC = 1000 * 2 ** (np.arange(-14, 13) / 3)
def le(p):
    w = wave.open(os.path.join(D, p)); return np.frombuffer(w.readframes(w.getnframes()), "<i2") / 32768
def mede(p, rpm, cil):
    a = le(p); n = 32768; S = np.mean([np.abs(np.fft.rfft(a[i:i + n] * np.hanning(n)))**2 for i in range(0, len(a) - n, n // 2)], 0); f = np.fft.rfftfreq(n, 1 / 48000)
    if rpm < 300: rpm = 800                                                                  # motor que não pegou: só o arranque e o silêncio
    b = np.array([S[(f >= c / 2**(1 / 6)) & (f < c * 2**(1 / 6))].sum() for c in FC]); f0 = rpm / 60 * cil / 2
    q = (f > f0 * .95) & (f < f0 * 1.05); sub = S[(f > 5) & (f < f0 * .90)].max() / max(S[q].max(), 1e-12)
    return dict(b=10 * np.log10(b + 1e-9), rms=20 * np.log10(np.sqrt((a**2).mean()) + 1e-9), pico=abs(a).max(), ordem=10 * np.log10(S[q].max() / np.median(S[(f > 20) & (f < 2000)])), sub=10 * np.log10(sub + 1e-9), cen=(S * f).sum() / S.sum())
base = {}
for j in sorted(glob.glob(D + "/*.json")):
    I = json.load(open(j, encoding="utf8"))
    if "itens" not in I: continue                                                            # volta_*.json é de outro teste
    M = {(q["nome"], q["cond"]): (mede(q["arq"], q["rpm"], I["cilindros"]), q) for q in I["itens"]}; print("==", I["id"], I["cilindros"], "cilindros", "aspirado" if I["aspirado"] else "turbo")
    for c in ("lenta", "carga"):
        m, q = M["original", c]; ok = m["ordem"] > 15 and m["pico"] < .97; bad += not ok
        print(f"{'[ok]   ' if ok else '[FALHA]'} original {c}: {q['rpm']:.0f} rpm, ignição +{m['ordem']:.0f} dB, {m['rms']:.1f} dB, pico {m['pico']:.2f}, centro {m['cen']:.0f} Hz")
    base[I["id"]] = M["original", "carga"][0]
    fora = {"frio_pistons_forged": "defeito_frio"}                                          # com quem cada um se compara, quando não é com o original quente
    for n in dict.fromkeys(k[0] for k in M if k[0] != "original"):
        t, best = [], 0
        for c in ("lenta", "carga", "solta"):
            if (n, c) not in M or (fora.get(n, "original"), c) not in M: continue
            m, q = M[n, c]; o = M[fora.get(n, "original"), c][0]
            if not q["ligado"]: t.append(f"{c}: motor não pega"); best = 9; continue
            d = m["b"] - o["b"]; w = np.maximum(m["b"], o["b"]) > max(m["b"].max(), o["b"].max()) - 45; dif = abs(d[w]).mean(); pior = abs(d[w]).max(); rit = m["sub"] - o["sub"]; best = max(best, dif, rit / 3, pior / 3)
            t.append(f"{c}: {dif:.1f} dB de diferença (até {pior:.0f}), volume {m['rms'] - o['rms']:+.1f} dB, centro {o['cen']:.0f}→{m['cen']:.0f} Hz, irregular {rit:+.0f} dB, pico {m['pico']:.2f}")
            if m["pico"] >= .97: bad += 1; t.append("[FALHA] estoura")
        ok = best >= 1; bad += not ok; print(f"{'[ok]   ' if ok else '[FALHA]'} {n:22s}", " | ".join(t))
ids = list(base)
for i, a in enumerate(ids):
    for b in ids[i + 1:]:
        x, y = base[a], base[b]; d = (x["b"] - x["rms"]) - (y["b"] - y["rms"]); w = np.maximum(x["b"], y["b"]) > max(x["b"].max(), y["b"].max()) - 45; v = abs(d[w]).mean(); ok = v >= 1.0; bad += not ok
        print(f"{'[ok]   ' if ok else '[FALHA]'} {a} x {b}: timbre difere {v:.1f} dB")
print("RESULTADO:", bad, "falha(s)"); sys.exit(bad > 0)
