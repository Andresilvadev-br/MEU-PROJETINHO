"""Efeitos e trilhas do jogo, sintetizados do zero (autoria do projeto, sem gravações de terceiros)."""
import numpy as np, wave, os, sys
SR = 44100; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../game/audio"); rng = np.random.default_rng(3)
def save(n, a, g=.8, st=False):
    a = np.asarray(a); a = a / max(abs(a).max(), 1e-9) * g; w = wave.open(f"{OUT}/{n}.wav", "wb"); w.setnchannels(2 if st else 1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype("<i2").tobytes()); w.close(); print(n, round(len(a) / SR, 2), "s")
T = lambda s: np.arange(int(s * SR)) / SR
def filt(x, lo=None, hi=None, sh=2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); g = np.ones(len(f))
    if hi: g /= 1 + (f / hi)**(2 * sh)
    if lo: g *= (f / lo)**(2 * sh) / (1 + (f / lo)**(2 * sh))
    return np.fft.irfft(X * g, len(x))
def noise(s, lo=None, hi=None): return filt(rng.normal(size=int(s * SR)), lo, hi)
def modes(s, fs, ds, am): t = T(s); return sum(a * np.sin(2 * np.pi * f * t + i) * np.exp(-t / d) for i, (f, d, a) in enumerate(zip(fs, ds, am)))
def at(parts, s):
    a = np.zeros(int(s * SR))
    for t0, x, g in parts: i = int(t0 * SR); n = min(len(x), len(a) - i); a[i:i + n] += x[:n] * g
    return a
def loop(x, f=.15): n = int(f * SR); w = np.linspace(0, 1, n); y = x[:-n].copy(); y[:n] = y[:n] * np.sqrt(w) + x[-n:] * np.sqrt(1 - w); return y
thud = lambda f, d, br=.4: modes(.5, [f, f * 1.7, f * 2.9], [d, d * .6, d * .3], [1, .5, .25]) + br * noise(.5, 60, 900) * np.exp(-T(.5) / (d * .5)); click = lambda f=2400, d=.004: noise(.08, f * .5, f * 1.8) * np.exp(-T(.08) / d)
def sfx():
    save("porta_abre", at([(0, click(1800, .006), 1.2), (.035, click(2600, .004), .8), (.05, thud(120, .03), .35)], .5), .6); save("porta_fecha", at([(0, thud(68, .075, .9), 1), (.012, thud(140, .04), .6), (.02, click(1500, .010), .7)], .6), .9)
    save("capo_abre", at([(0, click(1200, .010), 1), (.09, modes(.5, [310, 720, 1390], [.06, .04, .02], [1, .6, .3]), .4)], .7), .6); save("capo_fecha", at([(0, thud(82, .09, 1.1), 1), (.01, modes(.5, [205, 432, 810, 1540], [.12, .09, .05, .03], [1, .7, .5, .3]), .45)], .8), .95); save("mala_fecha", at([(0, thud(74, .10, 1), 1), (.015, thud(165, .05), .5)], .7), .9)
    save("seta_on", at([(0, click(2100, .0035), 1), (.004, modes(.1, [900, 1750], [.008, .005], [1, .5]), .6)], .1), .5); save("seta_off", at([(0, click(1500, .0035), 1), (.004, modes(.1, [700, 1300], [.008, .005], [1, .5]), .6)], .1), .45); save("botao", at([(0, click(3000, .003), 1), (.03, click(2200, .003), .5)], .12), .4); save("rele", at([(0, click(1700, .004), 1), (.02, thud(240, .01), .2)], .15), .5)
    t = T(1.4); save("vidro_loop", loop(sum(np.sin(2 * np.pi * f * t + 3 * np.sin(2 * np.pi * 7 * t)) * a for f, a in ((146, 1), (292, .6), (438, .35), (1168, .12))) + .5 * noise(1.4, 300, 2500)), .35); t = T(1.3); save("limpador", (noise(1.3, 200, 1400) * np.sin(np.pi * t / 1.3)**2 + .25 * np.sin(2 * np.pi * 118 * t) * np.sin(np.pi * t / 1.3)), .35); t = T(1.6); save("banco_loop", loop(np.sin(2 * np.pi * 210 * t) + .4 * np.sin(2 * np.pi * 630 * t) + .3 * noise(1.6, 200, 1500)), .3)
    save("cambio", at([(0, thud(150, .018), 1), (.03, click(1300, .006), .6)], .25), .55); save("freio_mao", at([(.0, noise(.55, 500, 3000) * np.sin(np.pi * T(.55) / .55), .35), (.0, np.sin(2 * np.pi * 330 * T(.55)) * np.sin(np.pi * T(.55) / .55), .7), (.52, click(1500, .006), 1)], .7), .4)
    p = [(i / 17 + .004 * rng.normal(), at([(0, modes(.12, [1450, 2900, 4300], [.012, .008, .005], [1, .7, .5]), 1), (0, click(3200, .005), .8)], .12), .7 + .3 * rng.random()) for i in range(16)]; p = [(max(a, 0), b, c) for a, b, c in p]; save("parafusadeira", at(p, 1.1) + .16 * noise(1.1, 900, 5000) * np.minimum(1, (1.1 - T(1.1)) * 6), .7); save("catraca", at([(i * .055, click(2700, .003), 1 - .03 * i) for i in range(11)], .75), .5); save("ferro", modes(1.1, [620, 1490, 2710, 4200], [.25, .16, .10, .05], [1, .8, .5, .3]), .4)
    t = T(4.0); save("elevador_loop", loop(sum(np.sin(2 * np.pi * f * t) * a for f, a in ((58, 1), (116, .7), (174, .35), (348, .3))) * (1 + .15 * np.sin(2 * np.pi * 3 * t)) + .8 * noise(4.0, 80, 700), .4), .5); t = T(3.4); save("ventilador_loop", loop(noise(3.4, 60, 1100) * (1 + .22 * np.sin(2 * np.pi * 96 / 3.4 * round(3.4) * t / 1)) + .35 * np.sin(2 * np.pi * 116 * t), .4), .6); save("oficina_loop", loop(noise(6.0, 40, 260) + .15 * np.sin(2 * np.pi * 120 * T(6.0)) + .06 * noise(6, 1500, 6000), .8), .22)
    save("ui_move", at([(0, modes(.09, [1320, 2640], [.02, .01], [1, .3]), 1)], .09), .22); save("ui_ok", at([(0, modes(.2, [660, 1320], [.05, .03], [1, .4]), 1), (.06, modes(.2, [990, 1980], [.07, .03], [1, .4]), 1)], .3), .32); save("ui_erro", at([(0, modes(.2, [220, 330], [.07, .05], [1, .6]), 1), (.1, modes(.2, [196, 294], [.09, .05], [1, .6]), 1)], .35), .35); save("aviso", at([(i * .42, modes(.35, [880, 1760], [.12, .06], [1, .3]), 1) for i in range(3)], 1.3), .35); save("concluido", at([(i * .11, modes(.6, [f, 2 * f], [.18, .09], [1, .35]), 1) for i, f in enumerate((523, 659, 784, 1046))], 1.0), .4); save("alarme_turbo", modes(.3, [2100], [.1], [1]), .2)
def rua():
    """Sons da rua. Sorteio próprio, para não mudar os outros sons."""
    global rng
    rng = np.random.default_rng(932); x = noise(5.0, 700, 9000) * .5 + noise(5.0, 150, 900) * .5
    for _ in range(420): i = int(rng.random() * 4.9 * SR); g = click(1500 + 3500 * rng.random(), .002 + .003 * rng.random()); x[i:i + len(g)] += g[:len(x) - i] * (.4 + 1.6 * rng.random())        # pingos na lata
    save("chuva_loop", loop(x, .5), .5)
    save("batida", at([(0, thud(58, .11, 1.4), 1), (.004, modes(.8, [173, 391, 742, 1310, 2150], [.16, .11, .08, .05, .03], [1, .8, .6, .4, .3]), .7), (.03, noise(.5, 1200, 7000) * np.exp(-T(.5) / .07), .5), (.12, noise(.6, 2500, 9000) * np.exp(-T(.6) / .16), .22)], 1.1), .95)
    t = T(1.2); save("buzina_loop", loop(sum(np.tanh(2.2 * np.sin(2 * np.pi * f * t)) + .35 * np.sin(2 * np.pi * 3 * f * t) for f in (415, 500)), .2), .6)
    t = T(5.5); x = noise(5.5, 28, 260) * (np.exp(-t / 1.5) * (.55 + .45 * np.sin(2 * np.pi * .9 * t + 1.1 * np.sin(2 * np.pi * .37 * t))**2)) * np.minimum(t / .06, 1); save("trovao", at([(0, x, 1), (.02, noise(.7, 120, 2400) * np.exp(-T(.7) / .13), .22), (.55, noise(3.0, 30, 170) * np.exp(-T(3.0) / .9), .7)], 5.6), .8)
# ---------- música original
N = lambda m: 440 * 2**((m - 69) / 12)
def osc(m, s, kind="saw", det=.0): t = T(s); f = N(m) * (1 + det); return sum(np.sin(2 * np.pi * f * k * t) / k for k in range(1, 14) if f * k < 9000) if kind == "saw" else np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)
def adsr(n, a=.01, r=.08, d=1.5): t = np.arange(n) / SR; return np.minimum(t / a, 1) * np.exp(-t / d) * np.minimum((n / SR - t) / r, 1)
def kick(): t = T(.32); return np.sin(2 * np.pi * (46 * t + 24 * (1 - np.exp(-t * 32)) / 10)) * np.exp(-t * 9)
def snare(): return noise(.22, 800, 7000) * np.exp(-T(.22) * 22) + .5 * np.sin(2 * np.pi * 190 * T(.22)) * np.exp(-T(.22) * 26)
def hat(d=60): return noise(.09, 6500) * np.exp(-T(.09) * d)
def track(name, bpm, bars, prog, style, seed):
    r = np.random.default_rng(seed); b = 60 / bpm; L = int(bars * 4 * b * SR) + SR; dry, bass, wet = np.zeros(L), np.zeros(L), np.zeros(L); K, S, H = kick(), snare(), hat()
    def put(buf, t, x, g): i = int(t * SR); n = min(len(x), L - i); buf[i:i + n] += x[:n] * g if n > 0 else 0
    scale = np.array([0, 3, 5, 7, 10, 12, 15])
    for bar in range(bars):
        t0 = bar * 4 * b; root, tri = prog[bar % len(prog)]; full = bar >= 4 and not (bars - 4 > bar >= bars - 8 and style != "bossa")
        for n in tri: x = osc(root + 24 + n, 4 * b, "saw", .003 * r.normal()) + osc(root + 24 + n, 4 * b, "saw", -.004); x = filt(x, 120, 1500 if style != "bossa" else 900); put(wet, t0, x * adsr(len(x), .25, .4, 9), .10)
        for q in range(16):
            tq = t0 + q * b / 4 + (b / 4 * .16 if q % 2 and style != "synth" else 0)
            if style == "synth": k_, s_, h_, bs = q % 4 == 0, q in (4, 12), q % 2 == 0, True
            elif style == "bossa": k_, s_, h_, bs = q in (0, 6, 8, 14), q in (0, 3, 6, 10, 13), True, q in (0, 6, 8, 14)
            else: k_, s_, h_, bs = q in (0, 3, 6, 10, 11), q in (3, 6, 12, 14), q % 2 == 0, q in (0, 3, 6, 11)
            if full and k_: put(dry, tq, K, 1.0 if style != "bossa" else .5)
            if full and s_: put(dry, tq, S if style != "bossa" else click(1900, .012), .55 if style != "bossa" else .5)
            if bar >= 2 and h_: put(dry, tq, H, .16 + .08 * r.random())
            if bs and bar >= 1: x = osc(root + (12 if style == "synth" and q % 4 == 2 else 0), b / 4 * (.9 if style == "synth" else 1.7)); put(bass, tq, filt(np.r_[x, np.zeros(200)], None, 420) * adsr(len(x) + 200, .005, .03, .5), .55)
        if bar >= 4:
            for q in range(0, 16, 2):
                if r.random() < (.62 if style == "synth" else .42): m = root + 36 + int(r.choice(scale[:6])); x = osc(m, b * .55, "saw" if style == "synth" else "sine"); put(wet, t0 + q * b / 4, filt(x, 200, 3200) * adsr(len(x), .008, .08, .35), .16)
    e = wet.copy()
    for k in range(1, 5): d = int(b * .75 * SR) * k; e[d:] += wet[:-d] * .42**k
    pump = np.ones(L)
    if style == "synth": tt = np.arange(L) / SR; pump = .45 + .55 * np.minimum((tt % b) / (b * .55), 1)
    l = dry + bass + e * pump; rr = dry + bass + np.r_[np.zeros(int(.011 * SR)), e][:L] * pump; n = int(1.2 * SR); m = np.stack([l, rr], 1); m[-n:] *= np.linspace(1, 0, n)[:, None]; save(name, np.tanh(m / np.abs(m).max() * 2.0), .75, True)
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); w = sys.argv[1]
    if w == "sfx": sfx()
    if w == "rua": rua()
    if w == "m1": track("musica_noite_na_marginal", 104, 32, [(33, (0, 3, 7, 10)), (29, (0, 4, 7, 11)), (36, (0, 4, 7)), (31, (0, 4, 7, 9))], "synth", 5)
    if w == "m2": track("musica_garagem_de_domingo", 84, 24, [(36, (0, 4, 7, 11)), (33, (0, 3, 7, 10)), (38, (0, 3, 7, 10)), (31, (0, 4, 7, 10))], "bossa", 9)
    if w == "m3": track("musica_rolo_e_turbina", 130, 36, [(33, (0, 3, 7)), (33, (0, 3, 7)), (36, (0, 4, 7)), (28, (0, 3, 7))], "baile", 12)
